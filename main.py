#!/usr/bin/env python3
"""Entry point for ghsync."""

from ghsync.ui import App


def main() -> None:
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
