# Auto-captions with Python and Whisper

Turn any video into a vertical short with bold word-by-word captions. Built live for MLH Global Hack Week.

## Setup

1. Python 3.10 or newer, and FFmpeg:
   - macOS: `brew install ffmpeg`
   - Windows: `winget install ffmpeg`
   - Linux: `sudo apt install ffmpeg`
2. A virtual environment and Whisper:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install openai-whisper
```

## Use it

```bash
python step1_transcribe.py sample.mp4      # checkpoint 1: video -> text with timestamps
python autocaptions.py sample.mp4          # the full tool: sample.srt + sample_short.mp4
python autocaptions.py my_clip.mp4 --model small.en --words 2
```

| Model | Speed | Accuracy |
|---|---|---|
| `tiny.en` | fastest | good enough to start |
| `small.en` | about 4x slower | much better on names and fast speech |

## How it works

1. **Transcribe**: Whisper returns every word with a start and end time.
2. **Group**: words are bundled 3 at a time so captions are readable on a phone.
3. **Write an SRT**: the standard caption format (`00:00:01,260 --> 00:00:02,140`).
4. **Burn in**: FFmpeg crops the centre to 9:16, scales to 1080x1920 and draws the captions.

## Ideas to keep hacking

- Translate the captions (`model.transcribe(..., task="translate")`).
- Highlight the word being spoken in a different colour.
- Let an LLM pick the most interesting 30 seconds.
- Add a small web UI to drop a file in.
