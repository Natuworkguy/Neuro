from __future__ import annotations

import socket
from dataclasses import dataclass
from typing import Any


@dataclass
class PrinterResult:
    printer_name: str
    ok: bool
    message: str


class PrinterManager:
    def __init__(self, printer_configs: list[dict[str, Any]], enabled: bool = True) -> None:
        self._configs = printer_configs
        self._enabled = enabled

    def enabled_printers(self) -> list[dict[str, Any]]:
        if not self._enabled:
            return []
        return [p for p in self._configs if p.get("enabled", False)]

    def ping_all(self) -> list[PrinterResult]:
        return [self._ping(p) for p in self.enabled_printers()]

    def send_gcode_all(self, command: str) -> list[PrinterResult]:
        return [self._send_gcode(p, command) for p in self.enabled_printers()]

    def _ping(self, printer: dict[str, Any]) -> PrinterResult:
        name = str(printer.get("name", "unknown"))
        ptype = printer.get("type")
        try:
            if ptype == "serial":
                port = str(printer["port"])
                baudrate = int(printer.get("baudrate", 115200))
                timeout = float(printer.get("timeout", 2.0))
                import serial  # pyserial

                with serial.Serial(port=port, baudrate=baudrate, timeout=timeout) as ser:
                    ser.write(b"M115\n")
                    response = ser.readline().decode(errors="ignore").strip()
                return PrinterResult(name, True, response or "Connected to serial printer")

            if ptype == "network":
                host = str(printer["host"])
                port = int(printer.get("port", 9100))
                timeout = float(printer.get("timeout", 2.0))
                with socket.create_connection((host, port), timeout=timeout):
                    pass
                return PrinterResult(name, True, f"Connected to {host}:{port}")

            return PrinterResult(name, False, f"Unsupported printer type: {ptype}")
        except Exception as e:
            return PrinterResult(name, False, f"Ping failed: {e}")

    def _send_gcode(self, printer: dict[str, Any], command: str) -> PrinterResult:
        name = str(printer.get("name", "unknown"))
        ptype = printer.get("type")
        try:
            if ptype == "serial":
                port = str(printer["port"])
                baudrate = int(printer.get("baudrate", 115200))
                timeout = float(printer.get("timeout", 2.0))
                import serial

                with serial.Serial(port=port, baudrate=baudrate, timeout=timeout) as ser:
                    ser.write((command.strip() + "\n").encode())
                    response = ser.readline().decode(errors="ignore").strip()
                return PrinterResult(name, True, response or "Command sent")

            if ptype == "network":
                host = str(printer["host"])
                port = int(printer.get("port", 9100))
                timeout = float(printer.get("timeout", 2.0))
                with socket.create_connection((host, port), timeout=timeout) as sock:
                    sock.sendall((command.strip() + "\n").encode())
                    sock.settimeout(timeout)
                    try:
                        response = sock.recv(1024).decode(errors="ignore").strip()
                    except socket.timeout:
                        response = "No response (command may still have been accepted)."
                return PrinterResult(name, True, response)

            return PrinterResult(name, False, f"Unsupported printer type: {ptype}")
        except Exception as e:
            return PrinterResult(name, False, f"Send failed: {e}")
