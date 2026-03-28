import os
import tomllib
import pathlib

from typing import Optional

def get_config_dir() -> str:
    return os.path.join(str(pathlib.Path(__file__).resolve().parent.parent), 'config.toml')

def load_config(path: Optional[str] = None) -> dict:
    if path is None:
        path = get_config_dir()

    config_path = pathlib.Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    with open(config_path, "rb") as f:
        return tomllib.load(f)
