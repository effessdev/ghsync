"""customtkinter UI for ghsync-gui."""

from __future__ import annotations

import queue
import threading
import webbrowser
from tkinter import messagebox

import customtkinter as ctk

from .config import load_config, save_config
from .sync import run_sync

ctk.set_appearance_mode("system")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("ghsync-gui")
        self.geometry("560x580")
        self.minsize(420, 500)

        self._progress_queue: "queue.Queue[tuple]" = queue.Queue()

        self._build_ui()
        self._load_config_into_form()
        self.after(100, self._poll_queue)

    # -- UI construction ---------------------------------------------------

    def _build_ui(self):
        pad = {"padx": 20, "pady": (6, 0)}

        header = ctk.CTkLabel(self, text="Configuration", font=ctk.CTkFont(size=20, weight="bold"))
        header.pack(anchor="w", **pad)

        ctk.CTkLabel(self, text="Folder to backup your repositories to").pack(anchor="w", **pad)
        self.storage_path_entry = ctk.CTkEntry(
            self, placeholder_text=r"e.g., C:\Users\username\backups"
        )
        self.storage_path_entry.pack(fill="x", padx=20, pady=(2, 0))

        pat_label_frame = ctk.CTkFrame(self, fg_color="transparent")
        pat_label_frame.pack(fill="x", **pad)
        ctk.CTkLabel(pat_label_frame, text="Your GitHub PAT (classic)").pack(side="left")
        link = ctk.CTkLabel(
            pat_label_frame, text="Learn more", text_color=("blue", "#4ea1ff"), cursor="hand2"
        )
        link.pack(side="left", padx=(6, 0))
        link.bind(
            "<Button-1>",
            lambda e: webbrowser.open(
                "https://github.com/effessdev/ghsync-gui#pat-configuration"
            ),
        )

        self.pat_entry = ctk.CTkEntry(self, placeholder_text="e.g., ghp_...", show="*")
        self.pat_entry.pack(fill="x", padx=20, pady=(2, 0))

        ctk.CTkLabel(self, text="Ignored repositories (full name, separated by spaces)").pack(
            anchor="w", **pad
        )
        self.ignored_repos_entry = ctk.CTkEntry(self, placeholder_text="e.g., torvalds/linux")
        self.ignored_repos_entry.pack(fill="x", padx=20, pady=(2, 0))

        self.lfs_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            self,
            text="Enable Git LFS (leave it off if you are unsure)",
            variable=self.lfs_var,
        ).pack(anchor="w", padx=20, pady=(10, 0))

        self.save_config_btn = ctk.CTkButton(
            self, text="Save Configuration", command=self._on_save_config
        )
        self.save_config_btn.pack(fill="x", padx=20, pady=(14, 0))

        sep = ctk.CTkFrame(self, height=2, fg_color=("gray80", "gray25"))
        sep.pack(fill="x", padx=20, pady=16)

        ctk.CTkLabel(
            self,
            text=(
                "Before syncing, ensure that Git (and Git LFS if it is turned on)\n"
                "is installed in your system and is connected to the internet."
            ),
            justify="left",
        ).pack(anchor="w", padx=20)

        self.sync_btn = ctk.CTkButton(self, text="Sync Now!", command=self._on_sync)
        self.sync_btn.pack(fill="x", padx=20, pady=(12, 8))

        self.progress_label = ctk.CTkLabel(
            self, text="", justify="left", anchor="w", wraplength=500
        )
        self.progress_label.pack(fill="x", padx=20, pady=(0, 16))

    # -- Config persistence --------------------------------------------------

    def _load_config_into_form(self):
        config = load_config()
        self.storage_path_entry.delete(0, "end")
        self.storage_path_entry.insert(0, config.get("storagePath", ""))

        self.pat_entry.delete(0, "end")
        self.pat_entry.insert(0, config.get("pat", ""))

        self.ignored_repos_entry.delete(0, "end")
        self.ignored_repos_entry.insert(0, " ".join(config.get("ignoredRepos", [])))

        self.lfs_var.set(bool(config.get("lfs", False)))

    def _collect_config_from_form(self) -> dict:
        return {
            "storagePath": self.storage_path_entry.get(),
            "pat": self.pat_entry.get(),
            "ignoredRepos": self.ignored_repos_entry.get().split(),
            "lfs": bool(self.lfs_var.get()),
        }

    def _on_save_config(self):
        save_config(self._collect_config_from_form())
        original = self.save_config_btn.cget("text")
        self.save_config_btn.configure(text="Saved")
        self.after(2000, lambda: self.save_config_btn.configure(text=original))

    # -- Sync ------------------------------------------------------------

    def _on_sync(self):
        self.sync_btn.configure(state="disabled", text="Syncing (do not close the app)...")
        self.save_config_btn.configure(state="disabled")

        config = load_config()

        def progress_cb(message: str):
            self._progress_queue.put(("progress", message))

        def error_cb(title: str, message: str):
            self._progress_queue.put(("error", title, message))

        def worker():
            try:
                run_sync(config, progress_cb, error_cb)
            finally:
                self._progress_queue.put(("done", None))

        threading.Thread(target=worker, daemon=True).start()

    def _poll_queue(self):
        try:
            while True:
                item = self._progress_queue.get_nowait()
                kind = item[0]
                if kind == "progress":
                    self.progress_label.configure(text=item[1])
                elif kind == "error":
                    messagebox.showerror(item[1], item[2])
                elif kind == "done":
                    self.sync_btn.configure(state="normal", text="Sync Again")
                    self.save_config_btn.configure(state="normal")
        except queue.Empty:
            pass
        finally:
            self.after(100, self._poll_queue)
