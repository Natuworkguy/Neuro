import subprocess
import os
import json
import shlex
import pathlib
import datetime
import platform

from colorama import Fore, Style

WORKSPACE_DIR = pathlib.Path.home() / "neuro_workspace"
WORKSPACE_DIR.mkdir(exist_ok=True)

ALLOWED_COMMANDS = {
    "ls", "pwd", "echo", "cat", "grep", "find", "date",
    "whoami", "uname", "df", "free", "du", "ps", "env",
    "python3", "head", "tail", "wc", "sort", "uniq", "cut",
    "tr", "mkdir", "touch", "cp", "mv", "which", "uptime",
    "hostname", "id", "printenv",
}

_TOOL_TIMEOUT = 10


def _safe_shell(command: str) -> str:
    try:
        parts = shlex.split(command)
    except ValueError as e:
        return f"Error parsing command: {e}"

    if not parts:
        return "Empty command."

    base_cmd = os.path.basename(parts[0])
    if base_cmd not in ALLOWED_COMMANDS:
        return (
            f"Command '{base_cmd}' is not allowed. "
            f"Allowed commands: {', '.join(sorted(ALLOWED_COMMANDS))}"
        )

    try:
        result = subprocess.run(
            parts,
            capture_output=True,
            text=True,
            timeout=_TOOL_TIMEOUT,
            cwd=str(WORKSPACE_DIR),
        )
        output = result.stdout
        if result.stderr:
            output += f"\nSTDERR: {result.stderr}"
        return output[:4000] if output else "(no output)"
    except subprocess.TimeoutExpired:
        return f"Command timed out after {_TOOL_TIMEOUT} seconds."
    except FileNotFoundError:
        return f"Command not found: {parts[0]}"
    except Exception as e:
        return f"Error: {e}"


def _read_file(path: str) -> str:
    p = pathlib.Path(path).expanduser().resolve()
    home = pathlib.Path.home().resolve()

    if not str(p).startswith(str(home)):
        return "Access denied: can only read files within the home directory."

    if not p.exists():
        return f"File not found: {path}"

    if not p.is_file():
        return f"Not a regular file: {path}"

    try:
        content = p.read_text(errors="replace")
        if len(content) > 8000:
            return content[:8000] + "\n... (truncated)"
        return content
    except Exception as e:
        return f"Error reading file: {e}"


def _write_file(filename: str, content: str) -> str:
    # Force all writes into the workspace directory.
    name = pathlib.Path(filename).name
    dest = WORKSPACE_DIR / name

    try:
        dest.write_text(content)
        return f"File written: {dest}"
    except Exception as e:
        return f"Error writing file: {e}"


def _take_screenshot() -> str:
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = WORKSPACE_DIR / f"screenshot_{ts}.png"

    for cmd in [["scrot", str(out_path)], ["import", "-window", "root", str(out_path)]]:
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if r.returncode == 0:
                return f"Screenshot saved: {out_path}"
        except FileNotFoundError:
            continue
        except Exception:
            continue

    # Fallback: try PIL
    try:
        from PIL import ImageGrab
        img = ImageGrab.grab()
        img.save(str(out_path))
        return f"Screenshot saved: {out_path}"
    except Exception:
        pass

    return "Screenshot failed. Install scrot or imagemagick to enable screen capture."


def _get_system_info() -> str:
    info = {
        "os": platform.system(),
        "os_release": platform.release(),
        "architecture": platform.machine(),
        "python_version": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "hostname": platform.node(),
        "user": os.environ.get("USER", "unknown"),
    }
    return json.dumps(info, indent=2)


TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "shell_exec",
            "description": (
                "Run a shell command with limited privileges. "
                "Only whitelisted, non-destructive commands are permitted."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Shell command to execute."}
                },
                "required": ["command"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a file from the filesystem (home directory only).",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Absolute or ~ path to the file."}
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file in the workspace (~/ neuro_workspace).",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "Filename (basename only)."},
                    "content": {"type": "string", "description": "Text content to write."},
                },
                "required": ["filename", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "take_screenshot",
            "description": "Capture the current screen and save it to the workspace.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_system_info",
            "description": "Return basic information about the host system (OS, CPU, memory, etc.).",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
]


def execute_tool(name: str, args: dict) -> str:
    print(f"{Fore.CYAN}[tool] {name}({args}){Style.RESET_ALL}")
    if name == "shell_exec":
        result = _safe_shell(args.get("command", ""))
    elif name == "read_file":
        result = _read_file(args.get("path", ""))
    elif name == "write_file":
        result = _write_file(args.get("filename", ""), args.get("content", ""))
    elif name == "take_screenshot":
        result = _take_screenshot()
    elif name == "get_system_info":
        result = _get_system_info()
    else:
        result = f"Unknown tool: {name}"

    preview = result[:200] + "..." if len(result) > 200 else result
    print(f"{Fore.CYAN}[tool result] {preview}{Style.RESET_ALL}")
    return result
