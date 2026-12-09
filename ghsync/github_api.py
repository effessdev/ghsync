"""GitHub API access and repo clone/update helpers."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Callable

import requests

from .git_ops import run_git_command


class Repo(dict):
    """Keys: name, full_name, clone_url, path."""


def get_all_repos(pat: str, storage_path: str) -> list[Repo]:
    response = requests.get(
        "https://api.github.com/user/repos",
        params={"per_page": 100},
        headers={
            "Authorization": f"token {pat}",
            "X-GitHub-Api-Version": "2022-11-28",
        },
        timeout=30,
    )

    if not response.ok:
        if response.status_code == 401:
            raise RuntimeError(
                "Invalid Personal Access Token (PAT). Please ensure it is "
                "correct, not expired, and has the necessary permissions."
            )
        raise RuntimeError(f"{response.status_code} {response.reason}")

    repos_json = response.json()
    repos: list[Repo] = []
    for repo in repos_json:
        owner, name = repo["full_name"].split("/")
        repos.append(
            Repo(
                name=repo["name"],
                full_name=repo["full_name"],
                clone_url=repo["clone_url"],
                path=str(Path(storage_path) / owner / f"{name}.git"),
            )
        )
    return repos


def clone_repos(
    pat: str,
    all_repos: list[Repo],
    ignored_repos: list[str],
    progress_cb: Callable[[str], None],
) -> tuple[int, int, list[Repo]]:
    cloned = 0
    ignored = 0
    failed_to_clone: list[Repo] = []

    repos_to_clone = []
    for repo in all_repos:
        if os.path.exists(repo["path"]):
            continue
        if repo["full_name"] in ignored_repos:
            ignored += 1
            continue
        repos_to_clone.append(repo)

    total = len(repos_to_clone)
    for index, repo in enumerate(repos_to_clone):
        progress_cb(f"Cloning {index + 1}/{total}: {repo['full_name']}")
        try:
            run_git_command(
                ["clone", repo["clone_url"], repo["path"], "--mirror"],
                repo["path"],
                pat,
            )
        except Exception:
            failed_to_clone.append(repo)
        finally:
            cloned += 1

    return cloned, ignored, failed_to_clone


def update_repos(
    storage_path: str,
    pat: str,
    lfs: bool,
    progress_cb: Callable[[str], None],
) -> tuple[int, list[str]]:
    absolute_base = Path(storage_path).resolve()
    repo_abs_paths = []

    if absolute_base.exists():
        for parent in sorted(absolute_base.iterdir()):
            if not parent.is_dir():
                continue
            for child in sorted(parent.iterdir()):
                if child.is_dir():
                    repo_abs_paths.append(child)

    updated = 0
    failed_to_update: list[str] = []
    total = len(repo_abs_paths)

    for index, repo_abs_path in enumerate(repo_abs_paths):
        repo_full_name = "/".join(repo_abs_path.parts[-2:])
        if repo_full_name.endswith(".git"):
            repo_full_name = repo_full_name[: -len(".git")]

        progress_cb(
            f"Updating {'and fetching LFS files ' if lfs else ''}"
            f"{index + 1}/{total}: {repo_full_name}"
        )

        try:
            run_git_command(["fetch"], str(repo_abs_path), pat)
            if lfs:
                run_git_command(["lfs", "fetch", "--all"], str(repo_abs_path), pat)
            updated += 1
        except Exception:
            failed_to_update.append(repo_full_name)

    return updated, failed_to_update
