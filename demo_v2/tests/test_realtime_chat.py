import asyncio
import base64
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import realtime_chat as chat


class QueueTests(unittest.TestCase):
    def test_interruption_reports_played_audio_and_discards_rest(self):
        q = chat.AudioQueue()
        q.put('item', bytes(4800))  # 100ms
        self.assertEqual(len(q.read(2400)), 2400)
        self.assertEqual(q.clear(), ('item', 50))
        self.assertEqual(q.read(10), bytes(10))

    def test_finished_audio_is_not_truncated_on_next_turn(self):
        q = chat.AudioQueue()
        q.put('item', b'\x01\x02' * 10)
        q.finish('item')
        q.read(20)
        self.assertEqual(q.clear(), (None, 0))

    def test_first_queued_item_can_be_interrupted_before_playback(self):
        q = chat.AudioQueue()
        q.put('item', b'\x01\x02')
        self.assertEqual(q.clear(), ('item', 0))


class EchoGuardTests(unittest.TestCase):
    def test_silences_mic_while_speaking_and_until_speaker_tail_passes(self):
        now = [10.0]
        guard = chat.EchoGuard(clock=lambda: now[0], tail_seconds=1.0)
        audio = b'\x01\x02' * 20
        self.assertEqual(guard.filter(audio, playing=False), audio)
        guard.generating = True
        self.assertEqual(guard.filter(audio, playing=False), bytes(len(audio)))
        guard.generating = False
        now[0] += 0.5
        self.assertEqual(guard.filter(audio, playing=True), bytes(len(audio)))
        now[0] += 0.9
        self.assertEqual(guard.filter(audio, playing=False), bytes(len(audio)))
        now[0] += 0.2
        self.assertEqual(guard.filter(audio, playing=False), audio)

    def test_barge_in_mode_does_not_mute_mic(self):
        guard = chat.EchoGuard(enabled=False)
        guard.generating = True
        self.assertEqual(guard.filter(b'1234', playing=True), b'1234')

    def test_music_keeps_microphone_open_for_stop(self):
        for enabled in (True, False):
            guard = chat.EchoGuard(enabled=enabled)
            guard.music = True
            self.assertEqual(guard.filter(b'1234', playing=True), b'1234')


class FakeSocket:
    def __init__(self, events):
        self.events = [json.dumps(e) for e in events]
        self.sent = []
    def __aiter__(self): return self
    async def __anext__(self):
        if not self.events: raise StopAsyncIteration
        return self.events.pop(0)
    async def send(self, message): self.sent.append(json.loads(message))


class FakePlayer:
    def __init__(self): self.received = []
    async def put(self, item, data): self.received.append((item, data))
    async def interrupt(self): return ('partly-played', 40)
    async def finish(self, item): pass


class RealtimeTests(unittest.IsolatedAsyncioTestCase):
    async def test_busy_speaker_retries_on_next_reply(self):
        player = chat.RobotPlayer('g1', None)
        retried = asyncio.Event()
        async def stream(chunk):
            if chunk == b'first':
                raise BrokenPipeError('busy')
            retried.set()
        with patch.object(player, '_stream', stream):
            try:
                await player.put('one', b'first')
                await asyncio.sleep(0)
                self.assertFalse(player.is_active())
                await player.put('one', b'discard')
                self.assertTrue(player.queue.empty())
                await player.put('two', b'retry')
                await asyncio.wait_for(retried.wait(), 1)
            finally:
                await player.close()

    async def test_stop_song_discards_playback_then_accepts_next_reply(self):
        guard = chat.EchoGuard()
        guard.music = True
        song = guard.music_task = asyncio.create_task(asyncio.sleep(60))
        player = FakePlayer()
        ws = FakeSocket([
            {'type': 'input_audio_buffer.speech_started'},
            {'type': 'response.done', 'response': {'status': 'completed', 'output': [
                {'type': 'function_call', 'name': 'stop_song', 'call_id': 'stop1'}]}},
            {'type': 'response.output_audio.delta', 'response_id': 'next',
             'item_id': 'reply', 'delta': 'MTIzNA=='},
        ])
        with patch.object(player, 'interrupt', wraps=player.interrupt) as interrupt:
            await chat.receive(ws, player, guard)
            interrupt.assert_awaited_once()
        self.assertTrue(song.cancelled())
        self.assertFalse(guard.music)
        self.assertEqual(player.received, [('reply', b'1234')])
        self.assertEqual(json.loads(ws.sent[0]['item']['output'])['status'], 'stopped')

    async def test_song_tool_starts_once_and_returns_call_result(self):
        guard = chat.EchoGuard()
        ws = FakeSocket([{'type': 'response.done', 'response': {
            'id': 'r', 'status': 'completed', 'output': [
                {'type': 'function_call', 'name': 'play_cs_song', 'call_id': 'c1', 'arguments': '{}'}]}}])
        async def fake_song(player, guard):
            self.assertTrue(guard.music)
        with patch.object(chat, 'SONG', Path(__file__)), patch.object(chat, 'play_song', fake_song):
            await chat.receive(ws, FakePlayer(), guard)
            await guard.music_task
        self.assertEqual(ws.sent[0]['item']['call_id'], 'c1')
        self.assertEqual(json.loads(ws.sent[0]['item']['output'])['status'], 'starting')

    async def test_cancelled_robot_playback_does_not_cancel_microphone_loop(self):
        player = chat.RobotPlayer('g1', 'test')
        player.task = asyncio.create_task(asyncio.sleep(30))
        player.task.cancel()
        await asyncio.gather(player.task, return_exceptions=True)
        self.assertFalse(player.is_active())
        await player.interrupt()

    async def test_robot_playback_failure_is_still_reported(self):
        player = chat.RobotPlayer('g1', 'test')
        async def fail():
            raise OSError('speaker connection lost')
        player.task = asyncio.create_task(fail())
        await asyncio.gather(player.task, return_exceptions=True)
        with self.assertRaisesRegex(OSError, 'speaker connection lost'):
            player.is_active()

    async def test_guard_tracks_response_lifecycle(self):
        guard = chat.EchoGuard(clock=lambda: 10.0)
        class InspectingPlayer(FakePlayer):
            async def put(self, item, data):
                self.silenced = guard.filter(b'abcd', playing=False) == bytes(4)
        audio = base64.b64encode(b'1234').decode()
        ws = FakeSocket([
            {'type':'response.created', 'response':{'id':'r1'}},
            {'type':'response.output_audio.delta', 'response_id':'r1', 'item_id':'i', 'delta':audio},
            {'type':'response.done', 'response':{'id':'r1', 'status':'completed'}},
        ])
        player = InspectingPlayer()
        await chat.receive(ws, player, guard)
        self.assertTrue(player.silenced)
        self.assertFalse(guard.generating)

    async def test_interrupt_clears_audio_and_discards_late_chunks(self):
        audio = base64.b64encode(b'1234').decode()
        ws = FakeSocket([
            {'type':'response.created', 'response':{'id':'r1'}},
            {'type':'response.output_audio.delta', 'response_id':'r1', 'item_id':'i', 'delta':audio},
            {'type':'input_audio_buffer.speech_started'},
            {'type':'response.output_audio.delta', 'response_id':'r1', 'item_id':'i', 'delta':audio},
            {'type':'response.done', 'response':{'id':'r1', 'status':'cancelled'}},
        ])
        player = FakePlayer()
        await chat.receive(ws, player)
        self.assertEqual(player.received, [('i', b'1234')])
        self.assertEqual(ws.sent[0]['type'], 'conversation.item.truncate')
        self.assertEqual(ws.sent[0]['audio_end_ms'], 40)

    async def test_server_error_is_not_silently_ignored(self):
        ws = FakeSocket([{'type':'error','error':{'message':'bad session'}}])
        with self.assertRaisesRegex(RuntimeError, 'bad session'):
            await chat.receive(ws, FakePlayer())
