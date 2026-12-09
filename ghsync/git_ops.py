"""Low-level git command execution helpers."""

from __future__ import annotations

import base64
import os
import subprocess
from typing import Optional


def run_git_command(args: list[str], cwd: str, pat: Optional[str] = None) -> str:
    """Run a git command, optionally authenticated with a PAT. Returns stdout."""
    os.makedirs(cwd, exist_ok=True)

    cmd = ["git"]
    if pat:
        basic_auth = base64.b64encode(f"x-access-token:{pat}".encode()).decode()
        cmd += ["-c", f"http.extraHeader=Authorization: Basic {basic_auth}"]
    cmd += args

    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.strip()
            or f"Git command failed with exit code {result.returncode}"
        )

    return result.stdout.strip()
