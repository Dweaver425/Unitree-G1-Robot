# My G1 voice chatbot

I used this hands-free [Realtime script](realtime_chat.py) for my technology demo. I speak into my Mac microphone and hear replies through my Mac or the G1 speaker. The chatbot handles conversation and music playback. It has no motor controls.

## How I run it on my Mac

I start in the repository root with Python 3.10 or later. I give my terminal microphone access and set `OPENAI_API_KEY` in my shell. My microphone audio goes to OpenAI during the session, and API use may incur charges.

```zsh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r demo_v2/requirements.txt
python demo_v2/realtime_chat.py --list-devices
python demo_v2/realtime_chat.py --speaker mac
```

I wait for “Listening,” speak naturally and pause for a reply. I use Ctrl+C to quit. The microphone normally pauses during replies to prevent feedback. With headphones I can add `--barge-in` to interrupt. I can select device numbers with `--input-device` and `--output-device`.

I kept the demo defaults of `gpt-realtime` and `marin`. I can change them with `--model` and `--voice` according to my API access.

## How I use the robot speaker

Robot playback is the default. I use an SSH alias with key-based access and a working audio output on the G1. I use this command when the alias is `g1`.

```zsh
python demo_v2/realtime_chat.py --speaker robot --host g1
```

The script checks for a USB output using `pactl` and streams audio with `pacat`. I can specify a PulseAudio sink with `--sink` or use `--alsa-device` with `aplay`.

For optional music playback I install FFmpeg and put my own `CSSong_clean.mp3` at the repository root. I can ask the chatbot to play the CS song and say “stop” to end playback. This only stops music. I have tested cancellation offline and still need to confirm recognition over live music.

## How I check the conversation logic

I run these tests without a microphone, API key, song file or robot connection.

```sh
python -m unittest discover -s demo_v2/tests -v
```

I use simulated events to check interruptions, echo suppression, song controls, speaker retries and API errors. My [test history](../docs/TESTED_STATUS.md) covers the broader workspace.
