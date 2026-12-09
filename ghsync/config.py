"""Configuration storage (equivalent of electron-store)."""

from __future__ import annotations

import json
from pathlib import Path

CONFIG_DIR = Path.home() / ".ghsync-gui"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "storagePath": "",
    "pat": "",
    "ignoredRepos": [],
    "lfs": False,
}


def load_config() -> dict:
    if not CONFIG_FILE.exists():
        return dict(DEFAULT_CONFIG)
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return dict(DEFAULT_CONFIG)
    config = dict(DEFAULT_CONFIG)
    config.update(data)
    return config


def save_config(config: dict) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)

    masked = dict(config)
    if masked.get("pat"):
        masked["pat"] = "*" * len(masked["pat"])
    print("Saved configuration:", json.dumps(masked))
