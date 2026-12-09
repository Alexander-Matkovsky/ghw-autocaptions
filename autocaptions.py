"""Auto-captions: video in, vertical short with word-by-word captions out.

Usage:
    python autocaptions.py sample.mp4                 # writes sample.srt and sample_short.mp4
    python autocaptions.py sample.mp4 --model small.en --words 3
"""
import argparse
import subprocess
from pathlib import Path

import whisper

CAPTION_STYLE = (
    "FontName=Arial Black,FontSize=16,PrimaryColour=&H00FFFFFF,"
    "OutlineColour=&H00000000,BorderStyle=1,Outline=3,Shadow=0,"
    "Alignment=2,MarginV=60"
)


def transcribe(video: Path, model_name: str) -> list[dict]:
    """Return every spoken word with its start and end time in seconds."""
    model = whisper.load_model(model_name)
    result = model.transcribe(str(video), word_timestamps=True)
    return [w for seg in result["segments"] for w in seg["words"]]


def group_words(words: list[dict], per_caption: int) -> list[dict]:
    """Bundle words into short captions that are easy to read on a phone."""
    groups = [words[i:i + per_caption] for i in range(0, len(words), per_caption)]
    return [
        {"start": g[0]["start"], "end": g[-1]["end"],
         "text": " ".join(w["word"].strip() for w in g).upper()}
        for g in groups
    ]


def srt_time(seconds: float) -> str:
    """12.5 -> '00:00:12,500' (SRT wants a comma before the milliseconds)."""
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def write_srt(captions: list[dict], path: Path) -> None:
    lines = []
    for i, c in enumerate(captions, start=1):   # SRT numbering starts at 1, not 0
        lines += [str(i), f"{srt_time(c['start'])} --> {srt_time(c['end'])}", c["text"], ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def burn_short(video: Path, srt: Path, out: Path) -> None:
    """Crop the centre to 9:16, scale to 1080x1920 and burn the captions in."""
    vf = (f"crop=ih*9/16:ih,scale=1080:1920,"
          f"subtitles={srt.name}:force_style='{CAPTION_STYLE}'")
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", video.name, "-vf", vf,
         "-c:a", "copy", out.name],
        check=True, cwd=video.parent,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Make a captioned vertical short.")
    parser.add_argument("video", type=Path)
    parser.add_argument("--model", default="tiny.en", help="tiny.en, base.en, small.en ...")
    parser.add_argument("--words", type=int, default=3, help="words per caption")
    args = parser.parse_args()

    video = args.video.resolve()
    if not video.exists():
        raise SystemExit(f"No such file: {video}")
    srt = video.with_suffix(".srt")
    short = video.with_name(f"{video.stem}_short.mp4")

    captions = group_words(transcribe(video, args.model), args.words)
    write_srt(captions, srt)
    print(f"Wrote {len(captions)} captions to {srt.name}")
    burn_short(video, srt, short)
    print(f"Done: {short.name}")


if __name__ == "__main__":
    main()
