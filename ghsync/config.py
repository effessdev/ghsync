"""Configuration storage (equivalent of electron-store)."""

from __future__ import annotations

import json
from pathlib import Path

import keyring
import keyring.errors

CONFIG_DIR = Path.home() / ".ghsync-gui"
CONFIG_FILE = CONFIG_DIR / "config.json"

SERVICE_NAME = "ghsync-gui"
PAT_USERNAME = "pat"

DEFAULT_CONFIG = {
    "storagePath": "",
    "ignoredRepos": [],
    "lfs": False,
}


def get_pat() -> str:
    """Retrieve the GitHub PAT from the OS keychain (empty string if unset)."""
    try:
        return keyring.get_password(SERVICE_NAME, PAT_USERNAME) or ""
    except keyring.errors.KeyringError:
        return ""


def set_pat(pat: str) -> None:
    """Store the GitHub PAT in the OS keychain, or remove it if blank."""
    if pat:
        keyring.set_password(SERVICE_NAME, PAT_USERNAME, pat)
    else:
        delete_pat()


def delete_pat() -> None:
    """Remove the GitHub PAT from the OS keychain, if present."""
    try:
        keyring.delete_password(SERVICE_NAME, PAT_USERNAME)
    except keyring.errors.PasswordDeleteError:
        pass
    except keyring.errors.KeyringError:
        pass


def load_config() -> dict:
    data = {}
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError):
            data = {}

    legacy_pat = data.pop("pat", None)
    if legacy_pat:
        # Found a PAT in plaintext from an older version of this app: move it
        # into the OS keychain and rewrite config.json without it.
        set_pat(legacy_pat)
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    config = dict(DEFAULT_CONFIG)
    config.update(data)
    config["pat"] = get_pat()
    return config


def save_config(config: dict) -> None:
    config = dict(config)
    pat = config.pop("pat", "")
    set_pat(pat)

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)

    print("Saved configuration:", json.dumps(config))