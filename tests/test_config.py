from __future__ import annotations

from pathlib import Path

from app.config_loader import DEFAULT_CONFIG, load_config, write_default_config_if_missing


def test_load_config_returns_defaults_when_missing(tmp_path: Path) -> None:
    cfg = load_config(str(tmp_path / "missing.toml"))
    assert cfg["OLLAMA_BASE_URL"] == DEFAULT_CONFIG["OLLAMA_BASE_URL"]
    assert "PRINTERS" in cfg


def test_write_default_and_load(tmp_path: Path) -> None:
    config_path = tmp_path / "config.toml"
    write_default_config_if_missing(str(config_path))
    cfg = load_config(str(config_path))
    assert cfg["APP_NAME"] == "Neuro Local Assistant"
    assert isinstance(cfg["PRINTERS"], list)
