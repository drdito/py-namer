# src/rename_ocr_v2/cli.py
import argparse
import sys
from pathlib import Path

from .config import get_ffmpeg_path, load_config
from .media.clip import create_short_clip


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Rename TV rips using subtitle matching + inference",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument('--folder', default='./raw_files', type=Path,
                        help="Input folder with .mkv files")
    parser.add_argument('--output-folder', default=None, type=Path,
                        help="Where to place renamed files (default: same as input)")
    parser.add_argument('--show', help="Override show name")
    parser.add_argument('--season', type=int, help="Override season")
    parser.add_argument('--api-delay', type=int, help="Override API delay (seconds)")
    parser.add_argument('--ep_range', default='1-2', help="Episode range e.g. 1-24")
    parser.add_argument('--seek', default='00:02:00', help="Clip start time")
    parser.add_argument('--clip-duration', default='00:09:00', help="Clip length")
    parser.add_argument('--dry-run', action='store_true', help="Dry run — no renames/moves")
    parser.add_argument('--verbose', '-v', action='store_true', help="Show detailed logs")
    parser.add_argument('--table', '--show-table', '--summary-table', action='store_true',
                        help="Show colored table of all files: original → proposed, type & DCI")
    parser.add_argument('--check-key', type=Path, default=None,
                        help="Path to ground-truth key file (e.g. season6_key.txt) to evaluate accuracy")
    return parser.parse_args()


def main() -> None:
    args = parse_arguments()

    # Load config first (sets up .env, paths, etc.)
    load_config(verbose=args.verbose)

    # Startup banner
    print("rename-ocr-v2  —  subtitle fingerprint renamer")
    print(f"  Input folder  : {args.folder.resolve()}")
    if args.output_folder:
        print(f"  Output folder : {args.output_folder.resolve()}")
    else:
        print("  Output folder : (same as input)")

    if args.verbose:
        print("\n[VERBOSE] Startup details:")
        print(f"  FFmpeg path      : {get_ffmpeg_path()}")
        print(f"  Clip window      : {args.seek} + {args.clip_duration}")
        print(f"  Dry run          : {'ON' if args.dry_run else 'OFF'}")
        print(f"  Verbose          : ON")
        print(f"  Table output     : {'enabled' if args.table else 'disabled'}")
        print(f"  Accuracy check   : {args.check_key or 'none'}")
        print()

    if not args.folder.is_dir():
        print(f"Error: Not a directory → {args.folder}", file=sys.stderr)
        sys.exit(1)

    files = sorted(args.folder.glob("*.mkv"))
    if not files:
        print("No .mkv files found.")
        return

    print(f"Found {len(files)} file(s)\n")

    for idx, filepath in enumerate(files, 1):
        print(f"[{idx}/{len(files)}] {filepath.name}")

        clip_path, temp_dir = create_short_clip(
            filepath,
            args.seek,
            args.clip_duration,
            args
        )

        if clip_path:
            print(f"  → Clip created: {clip_path.name}")
        else:
            print("  → Clip creation failed")

        print()

    print("Done. (subtitle extraction & matching next)")


if __name__ == "__main__":
    main()