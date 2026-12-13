#!/usr/bin/env python3
"""Hands-free OpenAI Realtime conversation. Does not operate robot motors."""
import argparse
import asyncio
import base64
import json
import os
import shlex
import sys
import threading
import time
from collections import deque
from pathlib import Path
from urllib.parse import quote

RATE = 24000
BLOCK = 480  # 20ms
SONG = Path(__file__).resolve().parent.parent / "CSSong_clean.mp3"
INSTRUCTIONS = (
    "You are a friendly voice assistant speaking through a Unitree G1 robot. "
    "Keep responses conversational and concise. When asked to play the CS song or play the song, "
    "call play_cs_song. Treat 'robot stop', 'stop', or 'stop the song' as a request "
    "to call stop_song and stay available for conversation. During song playback "
    "listen for the user's stop request and ignore the lyrics. "
    "You cannot operate or observe the robot's motors. "
    "Do not claim a robot motion, stop, standing transition, or damping has occurred. "
    "If asked to move or stop the robot, say that motion control is not connected "
    "and the operator must use the robot's physical controls."
)


class EchoGuard:
    """Suppress microphone feedback during generated speech and its playback tail."""
    def __init__(self, enabled=True, tail_seconds=1.5, clock=time.monotonic):
        self.enabled = enabled
        self.tail_seconds = tail_seconds
        self.clock = clock
        self.generating = False
        self.music = False
        self.music_task = None
        self.resume_at = 0.0

    def filter(self, audio, playing):
        if self.music:
            return audio
        if not self.enabled:
            return audio
        now = self.clock()
        if self.generating or playing:
            self.resume_at = now + self.tail_seconds
            return bytes(len(audio))
        return bytes(len(audio)) if now < self.resume_at else audio


class AudioQueue:
    """Thread-safe output queue; records only frames actually consumed by a local device."""
    def __init__(self):
        self.lock = threading.Lock()
        self.chunks = deque()
        self.item = None
        self.played = 0
        self.finished = set()

    def put(self, item, audio):
        with self.lock:
            self.chunks.append((item, audio))

    def read(self, size):
        output = bytearray()
        with self.lock:
            while len(output) < size and self.chunks:
                item, data = self.chunks.popleft()
                if item != self.item:
                    self.item, self.played = item, 0
                n = min(size - len(output), len(data))
                output.extend(data[:n])
                self.played += n
                if n < len(data):
                    self.chunks.appendleft((item, data[n:]))
            if self.item in self.finished and not any(i == self.item for i, _ in self.chunks):
                self.finished.discard(self.item)
                self.item, self.played = None, 0
            output.extend(bytes(size - len(output)))
        return bytes(output)

    def finish(self, item):
        with self.lock:
            if self.item == item or any(i == item for i, _ in self.chunks):
                self.finished.add(item)

    def clear(self):
        with self.lock:
            item, duration_ms = self.item, self.played * 1000 // (RATE * 2)
            if item is None and self.chunks:
                item = self.chunks[0][0]
            self.chunks.clear()
            self.item, self.played = None, 0
            self.finished.clear()
            return item, duration_ms

    def is_active(self):
        with self.lock:
            return bool(self.chunks or self.item)


class LocalPlayer:
    def __init__(self, sd, device=None):
        self.queue = AudioQueue()
        def callback(outdata, frames, time_info, status):
            outdata[:] = self.queue.read(frames * 2)
        self.stream = sd.RawOutputStream(samplerate=RATE, channels=1, dtype="int16",
                                         blocksize=BLOCK, device=device, callback=callback)
        self.stream.start()

    async def put(self, item, audio):
        self.queue.put(item, audio)

    async def interrupt(self):
        return self.queue.clear()

    async def finish(self, item):
        self.queue.finish(item)

    def is_active(self):
        return self.queue.is_active()

    async def close(self):
        self.stream.stop()
        self.stream.close()


# Runs on the robot. Match PulseAudio device properties even when a profile
# uses a custom sink name. Keep stdin available for the subsequent PCM stream.
AUTO_SPEAKER = r"""
export LC_ALL=C
socket=/run/user/$(id -u)/pulse/native
if [ -z "${PULSE_SERVER:-}" ] && [ -S "$socket" ]; then
    export PULSE_SERVER="unix:$socket"
fi
listing=$(pactl list sinks) || listing=''
sink=$(printf '%s\n' "$listing" | awk '
    function collect() {
        if (usb || name ~ /^alsa_output[.]usb-/) {
            candidate=name; count++
            if (card=="2") { preferred=name; matches++ }
        }
    }
    /^Sink #[0-9]+/ {collect(); name=card=""; usb=0}
    $1=="Name:" {name=$2}
    $1=="alsa.card" || $1=="api.alsa.pcm.card" {card=$3; gsub(/"/,"",card)}
    $1=="device.bus" && $3=="\"usb\"" {usb=1}
    $1=="device.bus_path" && /usb/ {usb=1}
    END {collect(); if (matches==1) print preferred; else if (count==1) print candidate}
')
if [ -z "$sink" ]; then
    echo "Robot audio: could not identify a unique shared USB output. Available sinks:" >&2
    pactl list short sinks >&2
    echo "Robot ALSA playback devices:" >&2
    aplay -l >&2
    if [ -e /dev/snd/pcmC2D0p ]; then
        echo "Processes using card 2 playback:" >&2
        fuser -v /dev/snd/pcmC2D0p >&2
        if ! fuser /dev/snd/pcmC2D0p >/dev/null 2>&1; then
            echo "Robot audio: trying ALSA plughw:2,0" >&2
            exec aplay -q -t raw -f S16_LE -r 24000 -c 1 -D plughw:2,0
        fi
    fi
    exit 1
fi
echo "Robot audio: PulseAudio $sink" >&2
"""


class RobotPlayer:
    """Streams paced PCM to a PulseAudio or ALSA output over SSH."""
    def __init__(self, host, sink, alsa_device=None):
        self.host, self.sink = host, sink
        self.alsa_device = alsa_device
        self.failed_item = None
        self.queue = asyncio.Queue(maxsize=1500)
        self.task = None
        self.process = None
        self.item = None
        self.busy = False

    async def put(self, item, audio):
        if self.task is not None and self.task.done():
            await self.task  # surface SSH or playback errors immediately
        if self.failed_item == item:
            if item == "cs-song":
                raise RuntimeError("robot speaker unavailable for this song")
            return
        if self.task is None:
            self.task = asyncio.create_task(self._play())
        for offset in range(0, len(audio), BLOCK * 2):
            await self.queue.put((item, audio[offset:offset + BLOCK * 2]))

    async def _play(self):
        while True:
            item, chunk = await self.queue.get()
            if item == self.failed_item:
                continue
            self.item = item
            self.failed_item = None
            self.busy = True
            try:
                await self._stream(chunk)
            except (OSError, RuntimeError) as error:
                self.failed_item = self.item
                print(f"Robot speaker playback failed: {error}. Voice chat is still listening.",
                      file=sys.stderr, flush=True)
            finally:
                self.busy = False
                self.item = None

    async def _stream(self, chunk):
        pulse = "exec pacat --playback --format=s16le --rate=24000 --channels=1 --latency-msec=100"
        alsa = "exec aplay -q -t raw -f S16_LE -r 24000 -c 1 -D "
        if self.alsa_device:
            command = alsa + shlex.quote(self.alsa_device)
        elif self.sink:
            command = pulse + " --device=" + shlex.quote(self.sink)
        else:
            command = AUTO_SPEAKER + '\n' + pulse + ' --device="$sink"'
        self.process = await asyncio.create_subprocess_exec(
            "ssh", "-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5",
            self.host, command, stdin=asyncio.subprocess.PIPE)
        try:
            while True:
                self.process.stdin.write(chunk)
                await self.process.stdin.drain()
                await asyncio.sleep(len(chunk) / (RATE * 2))
                try:
                    self.item, chunk = await asyncio.wait_for(self.queue.get(), 0.15)
                except asyncio.TimeoutError:
                    self.process.stdin.close()
                    if await self.process.wait():
                        raise RuntimeError("remote audio player exited unsuccessfully")
                    break
        finally:
            self.process.stdin.close()
            if self.process.returncode is None:
                try:
                    self.process.terminate()
                except ProcessLookupError:
                    pass
                try:
                    await asyncio.wait_for(self.process.wait(), 2)
                except asyncio.TimeoutError:
                    self.process.kill()
                    await self.process.wait()
            self.process = None

    async def interrupt(self):
        item = self.item
        task, self.task = self.task, None
        if task:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        while not self.queue.empty():
            queued_item, _ = self.queue.get_nowait()
            if item is None:
                item = queued_item
        self.item = None
        self.busy = False
        self.failed_item = None
        # No remote playback acknowledgement; zero avoids claiming unheard audio was heard.
        return item, 0

    async def finish(self, item):
        # The worker drains queued audio and closes the remote stream after a short gap.
        pass

    def is_active(self):
        if self.task is not None and self.task.done() and not self.task.cancelled():
            self.task.result()  # surface playback failures instead of silently muting forever
        return self.busy or not self.queue.empty()

    async def close(self):
        await self.interrupt()


def make_session(voice):
    return {"type": "session.update", "session": {
        "type": "realtime", "instructions": INSTRUCTIONS,
        "tools": [{"type": "function", "name": "play_cs_song",
                   "description": "Play the local CS song through the selected speaker.",
                   "parameters": {"type": "object", "properties": {}, "additionalProperties": False}},
                  {"type": "function", "name": "stop_song",
                   "description": "Stop song playback only, leaving voice chat open.",
                   "parameters": {"type": "object", "properties": {}, "additionalProperties": False}}],
        "output_modalities": ["audio"],
        "audio": {
            "input": {"format": {"type": "audio/pcm", "rate": RATE},
                      "turn_detection": {"type": "server_vad", "threshold": 0.5,
                                         "prefix_padding_ms": 300, "silence_duration_ms": 600,
                                         "create_response": True, "interrupt_response": True}},
            "output": {"format": {"type": "audio/pcm", "rate": RATE}, "voice": voice}}}}


async def play_song(player, guard, path=SONG):
    """Decode locally and stream via the existing speaker path; never control motors."""
    process = None
    try:
        while player.is_active():
            await asyncio.sleep(0.05)
        process = await asyncio.create_subprocess_exec(
            "ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1",
            "-ar", str(RATE), "pipe:1", stdout=asyncio.subprocess.PIPE)
        print("Playing CS song. Say 'robot stop' to stop the song.", flush=True)
        while chunk := await process.stdout.read(BLOCK * 2):
            await player.put("cs-song", chunk)
            await asyncio.sleep(len(chunk) / (RATE * 2))
        if await process.wait():
            raise RuntimeError("ffmpeg could not decode the CS song")
        await player.finish("cs-song")
        while player.is_active():
            await asyncio.sleep(0.05)
        print("Song finished.", flush=True)
    except Exception as error:
        await player.interrupt()
        print(f"Song playback failed: {error}", file=sys.stderr, flush=True)
    finally:
        if process is not None and process.returncode is None:
            process.terminate()
            await process.communicate()
        # Keep the tail guard active even if the last microphone callback was delayed.
        guard.resume_at = guard.clock() + guard.tail_seconds
        guard.music = False


async def receive(ws, player, guard=None, debug_mic=False):
    ignored_responses = set()
    current_response = None
    async for message in ws:
        event = json.loads(message)
        kind = event.get("type", "")
        if debug_mic and kind in ("input_audio_buffer.speech_started", "input_audio_buffer.speech_stopped"):
            print("Realtime:", kind.split(".")[-1], flush=True)
        if kind == "session.updated":
            print("Listening. Talk naturally; Ctrl+C ends the session.", flush=True)
        elif kind == "response.created":
            current_response = event.get("response", {}).get("id")
            if guard is not None:
                guard.generating = True
        elif kind == "input_audio_buffer.speech_started":
            if guard is not None and guard.music:
                continue
            if current_response:
                ignored_responses.add(current_response)
            item, played_ms = await player.interrupt()
            if item and item != "cs-song":
                await ws.send(json.dumps({"type": "conversation.item.truncate", "item_id": item,
                                          "content_index": 0, "audio_end_ms": played_ms}))
        elif kind == "response.output_audio.delta":
            if event.get("response_id") not in ignored_responses and not (guard and guard.music):
                await player.put(event["item_id"], base64.b64decode(event["delta"], validate=True))
        elif kind == "response.output_audio.done":
            await player.finish(event["item_id"])
        elif kind == "response.output_audio_transcript.done":
            if event.get("response_id") not in ignored_responses:
                print("G1:", event.get("transcript", ""), flush=True)
        elif kind == "response.done":
            response_id = event.get("response", {}).get("id")
            ignored_responses.discard(response_id)
            if current_response == response_id:
                current_response = None
                if guard is not None:
                    guard.generating = False
            status = event.get("response", {}).get("status")
            calls = event.get("response", {}).get("output", []) if status == "completed" else []
            for call in calls:
                if call.get("type") != "function_call":
                    continue
                if call.get("name") == "play_cs_song" and guard is not None and not guard.music and SONG.is_file():
                    guard.music = True
                    guard.music_task = asyncio.create_task(play_song(player, guard))
                    result = {"status": "starting", "message": "CS song playback started."}
                elif call.get("name") == "stop_song" and guard is not None:
                    if guard.music:
                        guard.music_task.cancel()
                        await asyncio.gather(guard.music_task, return_exceptions=True)
                        await player.interrupt()
                        guard.music = False
                        guard.music_task = None
                        guard.resume_at = guard.clock()
                        print("Song stopped. Listening.", flush=True)
                    result = {"status": "stopped", "message": "No song is playing. Voice chat is open."}
                else:
                    result = {"status": "error", "message": "Song unavailable or already playing."}
                await ws.send(json.dumps({"type": "conversation.item.create", "item": {
                    "type": "function_call_output", "call_id": call["call_id"], "output": json.dumps(result)}}))
                if result["status"] == "error":
                    await ws.send(json.dumps({"type": "response.create"}))
            if status in ("failed", "incomplete"):
                print("Response ended:", event.get("response", {}).get("status_details"), file=sys.stderr)
        elif kind == "error":
            raise RuntimeError(f"Realtime API error: {event.get('error', {}).get('message', 'unknown error')}")


def select_input(sd, args):
    if args.input_device is None and args.speaker == "robot" and sys.platform == "darwin":
        for index, device in enumerate(sd.query_devices()):
            name = device["name"].casefold()
            if device["max_input_channels"] and "macbook" in name and "microphone" in name:
                return index
    return args.input_device


async def run(args):
    import sounddevice as sd
    from websockets.asyncio.client import connect
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("Set OPENAI_API_KEY before starting the demo.")
    loop = asyncio.get_running_loop()
    mic = asyncio.Queue(maxsize=100)
    guard = EchoGuard(enabled=not args.barge_in)
    def enqueue(data):
        if mic.full():
            mic.get_nowait()  # drop stale input if the connection stalls
        mic.put_nowait(data)
    def microphone(indata, frames, time_info, status):
        loop.call_soon_threadsafe(enqueue, bytes(indata))
    input_device = select_input(sd, args)
    player = (LocalPlayer(sd, args.output_device) if args.speaker == "mac"
              else RobotPlayer(args.host, args.sink, args.alsa_device))
    try:
        url = "wss://api.openai.com/v1/realtime?model=" + quote(args.model, safe="")
        async with connect(url, additional_headers={"Authorization": "Bearer " + key},
                           max_size=16 * 1024 * 1024, open_timeout=15) as ws:
            await ws.send(json.dumps(make_session(args.voice)))
            async def send_audio():
                report_at = loop.time() + 1
                raw_peak = sent_peak = 0
                while True:
                    chunk = await mic.get()
                    filtered = guard.filter(chunk, player.is_active())
                    if args.debug_mic:
                        peak = max(map(abs, memoryview(chunk).cast("h")), default=0)
                        raw_peak = max(raw_peak, peak)
                        if filtered is chunk:
                            sent_peak = max(sent_peak, peak)
                        if loop.time() >= report_at:
                            print(f"Mic peak: {100 * raw_peak / 32768:.1f}%  "
                                  f"Sent peak: {100 * sent_peak / 32768:.1f}%", flush=True)
                            raw_peak = sent_peak = 0
                            report_at = loop.time() + 1
                    await ws.send(json.dumps({"type": "input_audio_buffer.append",
                                              "audio": base64.b64encode(filtered).decode("ascii")}))
            with sd.RawInputStream(samplerate=RATE, channels=1, dtype="int16", blocksize=BLOCK,
                                   device=input_device, callback=microphone) as stream:
                print("Microphone:", sd.query_devices(stream.device, "input")["name"], flush=True)
                sender = asyncio.create_task(send_audio())
                receiver = asyncio.create_task(receive(ws, player, guard, args.debug_mic))
                try:
                    done, _ = await asyncio.wait((sender, receiver), return_when=asyncio.FIRST_COMPLETED)
                    for task in done:
                        task.result()
                finally:
                    sender.cancel()
                    receiver.cancel()
                    await asyncio.gather(sender, receiver, return_exceptions=True)
    finally:
        if guard.music_task is not None:
            guard.music_task.cancel()
            await asyncio.gather(guard.music_task, return_exceptions=True)
        await player.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--speaker", choices=("mac", "robot"), default="robot")
    parser.add_argument("--host", default="g1")
    outputs = parser.add_mutually_exclusive_group()
    outputs.add_argument("--sink", default=os.environ.get("G1_AUDIO_SINK"),
                        help="use a PulseAudio output on the robot")
    outputs.add_argument("--alsa-device", help="play directly through a robot ALSA device, e.g. plughw:2,0")
    parser.add_argument("--input-device", type=int)
    parser.add_argument("--debug-mic", action="store_true", help="show Mac mic levels and Realtime speech detection")
    parser.add_argument("--output-device", type=int)
    parser.add_argument("--model", default=os.environ.get("OPENAI_REALTIME_MODEL", "gpt-realtime"))
    parser.add_argument("--voice", default=os.environ.get("OPENAI_REALTIME_VOICE", "marin"))
    parser.add_argument("--barge-in", action="store_true", help="allow interruptions while speaking; use headphones to avoid feedback")
    parser.add_argument("--list-devices", action="store_true")
    args = parser.parse_args()
    if args.list_devices:
        import sounddevice as sd
        print(sd.query_devices())
        return 0
    try:
        asyncio.run(run(args))
    except KeyboardInterrupt:
        print("\nConversation ended. Robot motors were not commanded.")
    except Exception as error:
        print(f"Demo stopped: {error}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
