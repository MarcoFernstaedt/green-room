"""Text-to-speech generation using Edge TTS."""
import asyncio
import os
import subprocess
from pathlib import Path

CACHE_DIR = Path(os.environ.get("GREEN_ROOM_CACHE", "/tmp/green-room-cache"))
CACHE_DIR.mkdir(parents=True, exist_ok=True)


async def generate_audio(text: str, briefing_id: str) -> str:
    """Generate MP3 from text using edge-tts CLI. Returns file path."""
    out_path = CACHE_DIR / f"{briefing_id}.mp3"
    if out_path.exists():
        return str(out_path)

    # edge-tts writes to file; we wrap it in asyncio
    proc = await asyncio.create_subprocess_exec(
        "edge-tts",
        "--text", text,
        "--write-media", str(out_path),
        "--voice", "en-US-GuyNeural",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await proc.communicate()
    if proc.returncode != 0:
        raise RuntimeError(f"edge-tts failed: {stderr.decode()}")

    return str(out_path)


async def generate_audio_subprocess(text: str, briefing_id: str) -> str:
    """Alternative: use subprocess directly if edge-tts not available."""
    out_path = CACHE_DIR / f"{briefing_id}.mp3"
    if out_path.exists():
        return str(out_path)

    # Try using the system edge-tts Python package if installed
    try:
        return await generate_audio(text, briefing_id)
    except Exception:
        # If edge-tts is unavailable, we return an empty string and let frontend handle fallback
        return ""
