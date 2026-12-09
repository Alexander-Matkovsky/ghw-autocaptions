"""Checkpoint 1: turn a video into text with Whisper (the live-coded part)."""
import sys

import whisper

video = sys.argv[1] if len(sys.argv) > 1 else "sample.mp4"
model = whisper.load_model("tiny.en")          # try "small.en" next: slower, more accurate
result = model.transcribe(video, word_timestamps=True)

print(result["text"].strip())
for seg in result["segments"]:
    print(f"{seg['start']:6.2f} -> {seg['end']:6.2f}  {seg['text'].strip()}")
