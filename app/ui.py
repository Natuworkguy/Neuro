from __future__ import annotations

import platform
import queue
import threading
import tkinter as tk
from tkinter import ttk
from typing import Callable


class NeuroWindow:
    def __init__(
        self,
        app_name: str,
        on_voice_input: Callable[[], None],
        on_send_gcode: Callable[[str], None],
        on_ping_printers: Callable[[], None],
    ) -> None:
        self.root = tk.Tk()
        self.root.title(app_name)
        self.root.geometry("900x620")

        if platform.system() == "Windows":
            self.root.tk.call("tk", "scaling", 1.1)

        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

        self.log = tk.Text(self.root, height=22, bg="#0a0f1f", fg="#9df7ff", insertbackground="#9df7ff")
        self.log.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        controls = ttk.Frame(self.root)
        controls.pack(fill=tk.X, padx=10, pady=6)

        self.listen_btn = ttk.Button(controls, text="🎙 Listen", style="Accent.TButton", command=on_voice_input)
        self.listen_btn.pack(side=tk.LEFT, padx=4)

        self.ping_btn = ttk.Button(controls, text="🔌 Ping Printers", command=on_ping_printers)
        self.ping_btn.pack(side=tk.LEFT, padx=4)

        self.gcode_entry = ttk.Entry(controls)
        self.gcode_entry.insert(0, "M105")
        self.gcode_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)

        self.send_btn = ttk.Button(
            controls,
            text="📤 Send G-code",
            command=lambda: on_send_gcode(self.gcode_entry.get()),
        )
        self.send_btn.pack(side=tk.LEFT, padx=4)

        self.status = ttk.Label(self.root, text="Ready")
        self.status.pack(fill=tk.X, padx=10, pady=4)

        self._queue: queue.Queue[str] = queue.Queue()
        self._poll_queue()

    def post(self, message: str) -> None:
        self._queue.put(message)

    def set_status(self, message: str) -> None:
        self.status.configure(text=message)

    def _poll_queue(self) -> None:
        while not self._queue.empty():
            line = self._queue.get_nowait()
            self.log.insert(tk.END, line + "\n")
            self.log.see(tk.END)
        self.root.after(120, self._poll_queue)

    def run_threaded(self, fn: Callable[[], None]) -> None:
        threading.Thread(target=fn, daemon=True).start()

    def run(self) -> None:
        self.root.mainloop()
