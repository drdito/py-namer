# src/rename_ocr_v2/config.py
from pathlib import Path
import os
from typing import Optional

def get_ffmpeg_path() -> Path:
    env_path = os.getenv("FFMPEG_PATH")
    if env_path and Path(env_path).is_file():
        return Path(env_path)

    hardcoded = Path(r"C:\Users\didge\Desktop\Automation\ffmpeg-master-latest-win64-gpl-shared\bin\ffmpeg.exe")
    if hardcoded.is_file():
        return hardcoded

    return Path("ffmpeg")  # fallback to PATH


def load_config(verbose: bool = False) -> None:
    """
    One-time config setup.
    Currently just prints feedback; later can load .env, validate paths, etc.
    """
    if verbose:
        print("Config loaded")
        print(f"  FFmpeg path: {get_ffmpeg_path()}")
    # Future: load_dotenv(), check API keys, set global logging level, etc.