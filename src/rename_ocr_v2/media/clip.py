# src/rename_ocr_v2/media/clip.py
from pathlib import Path
import re
import shutil
import tempfile
from typing import Optional, Tuple

from ..config import get_ffmpeg_path
from ..utils.subprocess import run_subprocess
from rename_ocr_v2.utils import subprocess


def create_short_clip(
    input_mkv: Path,
    seek: str,
    duration: str,
    args,
) -> Tuple[Optional[Path], Optional[Path]]:
    """
    Creates a short clip of the input .mkv for faster subtitle extraction.
    Returns (clip_path, temp_dir) or (None, None) on failure.
    """
    temp_base = Path("./temp_clips").expanduser().resolve()
    temp_base.mkdir(parents=True, exist_ok=True)

    temp_dir = Path(tempfile.mkdtemp(dir=temp_base))

    safe_base = re.sub(r'[^a-zA-Z0-9._-]', '_', input_mkv.name)
    seek_clean = seek.replace(":", "").replace(".", "_")
    dur_clean = duration.replace(":", "").replace(".", "_")
    clip_name = f"{safe_base}_clip_{seek_clean}-{dur_clean}.mkv"
    clip_path = temp_dir / clip_name

    if args.verbose:
        print(f"  Creating clip: {clip_path.name}")
        print(f"    from {seek} + {duration}")

    ffmpeg = get_ffmpeg_path()

    cmd = [
        str(ffmpeg),
        "-y",
        "-ss", seek,
        "-i", str(input_mkv),
        "-t", duration,
        "-map", "0:v?",
        "-map", "0:a?",
        "-map", "0:s?",
        "-c", "copy",
        str(clip_path),
    ]

    try:
        run_subprocess(
            cmd,
            check=True,
            capture_output=True,
            text=True,
            verbose=args.verbose,
            prefix="ffmpeg clip: "
        )

        if clip_path.is_file() and clip_path.stat().st_size > 5_000_000:
            if args.verbose:
                size_mb = clip_path.stat().st_size / 1024 / 1024
                print(f"  Clip ready: {clip_path.name} ({size_mb:.1f} MB)")
            return clip_path, temp_dir
        else:
            print(f"  Clip too small or not created: {clip_path}")
            return None, None

    except subprocess.CalledProcessError as exc:
        msg = f"ffmpeg failed (code {exc.returncode})"
        if args.verbose and exc.stderr:
            msg += f"\n{exc.stderr.strip()}"
        print(msg)
        return None, None

    except Exception as exc:
        print(f"Clip creation exception: {exc}")
        return None, None

    finally:
        # Clean up only if clip is useless (keep for debug if verbose?)
        if not clip_path.is_file() or clip_path.stat().st_size < 1_000_000:
            try:
                shutil.rmtree(temp_dir, ignore_errors=True)
            except:
                pass