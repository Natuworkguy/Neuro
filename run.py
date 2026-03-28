from __future__ import annotations

import argparse

from app.main import App


def main() -> None:
    parser = argparse.ArgumentParser(description="Neuro local voice assistant")
    parser.add_argument("--config", default=None, help="Path to config.toml")
    args = parser.parse_args()

    app = App(config_path=args.config)
    app.run()


if __name__ == "__main__":
    main()
