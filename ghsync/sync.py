"""Sync orchestration (intended to run on a background thread)."""

from __future__ import annotations

import os
from typing import Callable

import requests

from .git_ops import run_git_command
from .github_api import clone_repos, get_all_repos, update_repos


def run_sync(
    config: dict,
    progress_cb: Callable[[str], None],
    error_cb: Callable[[str, str], None],
) -> None:
    storage_path = config.get("storagePath", "")
    pat = config.get("pat", "")
    ignored_repos = config.get("ignoredRepos", [])
    lfs = config.get("lfs", False)

    progress_cb("")

    if not storage_path:
        error_cb("Configuration Error", "Path to the backup folder is not configured.")
        return
    if not pat:
        error_cb("Configuration Error", "Personal Access Token (PAT) is not configured.")
        return

    try:
        run_git_command(["version"], os.getcwd())
    except Exception:
        error_cb("Git not installed", "Please ensure git is installed and added to PATH.")
        return

    if lfs:
        try:
            run_git_command(["lfs", "version"], os.getcwd())
        except Exception:
            error_cb("LFS not installed", "Please install LFS and try again.")
            return
        try:
            run_git_command(["lfs", "install"], os.getcwd())
        except Exception as e:
            error_cb(
                "Failed to initialize LFS",
                "We tried to run `git lfs install` but failed with the "
                f"following error message: {e}",
            )
            return

    try:
        all_repos = get_all_repos(pat, storage_path)
    except requests.exceptions.ConnectionError:
        error_cb("Failed to fetch repos", "Please check your internet connection and try again.")
        return
    except Exception as e:
        error_cb("Failed to fetch repos", str(e))
        return

    try:
        cloned, ignored, failed_to_clone = clone_repos(pat, all_repos, ignored_repos, progress_cb)
    except Exception as e:
        error_cb("Failed to clone repos", str(e))
        return

    updated, failed_to_update = update_repos(storage_path, pat, lfs, progress_cb)

    if failed_to_clone:
        names = " ".join(r["full_name"] for r in failed_to_clone)
        error_cb(
            f"Failed to clone {'' if cloned == 0 else 'some '}repositories",
            "The following repositories could not be cloned:\n\n"
            f"{names}\n\n"
            "Please check your internet connection or PAT (make sure it is "
            "not expired) and try again.",
        )

    if failed_to_update:
        names = " ".join(failed_to_update)
        error_cb(
            f"Failed to update {'' if updated == 0 else 'some '}repositories",
            "The following repositories could not be updated:\n\n"
            f"{names}\n\n"
            "Please check your internet connection or PAT (make sure it is "
            "not expired) and try again. If the issue persists, consider "
            "moving the above repositories outside the backup folder to "
            "trigger a re-clone (this could fix many issues due to "
            "corrupted local repositories).",
        )

    has_errors = bool(failed_to_clone or failed_to_update)
    summary = ", ".join(
        [
            f"{cloned} cloned",
            f"{ignored} ignored",
            f"{len(failed_to_clone)} failed to clone",
            f"{updated} updated",
            f"{len(failed_to_update)} failed to update",
        ]
    )
    progress_cb(f"Finished{' with ERRORS' if has_errors else ''}. Summary: {summary}.")
