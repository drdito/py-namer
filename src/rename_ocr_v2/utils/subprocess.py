# src/utils/subprocess.py
import subprocess
from typing import Any

def run_subprocess(
    cmd: list[str],
    verbose: bool = False,
    prefix: str = "",
    **kwargs: Any
) -> subprocess.CompletedProcess:
    if verbose:
        print(f"{prefix}Running: {' '.join(cmd)}")

    result = subprocess.run(cmd, **kwargs)

    if verbose and result.stderr:
        print(f"{prefix}stderr:\n{result.stderr.strip()}")

    return result