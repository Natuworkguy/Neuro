from __future__ import annotations

from app.printer import PrinterManager


def test_enabled_printers_filter() -> None:
    mgr = PrinterManager(
        [
            {"name": "a", "type": "serial", "enabled": True, "port": "COM3"},
            {"name": "b", "type": "network", "enabled": False, "host": "1.1.1.1", "port": 9100},
        ]
    )
    enabled = mgr.enabled_printers()
    assert len(enabled) == 1
    assert enabled[0]["name"] == "a"


def test_unsupported_type_returns_fail_result() -> None:
    mgr = PrinterManager([{"name": "x", "type": "usb", "enabled": True}])
    result = mgr.ping_all()[0]
    assert not result.ok
    assert "Unsupported" in result.message
