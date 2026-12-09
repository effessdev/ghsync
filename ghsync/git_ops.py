"""Low-level git command execution helpers."""

from __future__ import annotations

import base64
import os
import subprocess
import sys
from typing import Optional

_NO_WINDOW_FLAGS = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0


def run_git_command(args: list[str], cwd: str, pat: Optional[str] = None) -> str:
    """Run a git command, optionally authenticated with a PAT. Returns stdout."""
    os.makedirs(cwd, exist_ok=True)

    cmd = ["git"]
    if pat:
        basic_auth = base64.b64encode(f"x-access-token:{pat}".encode()).decode()
        cmd += ["-c", f"http.extraHeader=Authorization: Basic {basic_auth}"]
    cmd += args

    result = subprocess.run(
        cmd, cwd=cwd, capture_output=True, text=True, creationflags=_NO_WINDOW_FLAGS
    )

    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.strip()
            or f"Git command failed with exit code {result.returncode}"
        )

    return result.stdout.strip()
