import os
import platform
from pathlib import Path

from .base import PlatformAdapter

APP_DIR_NAME = "ReadinessAgent"


class WindowsAdapter(PlatformAdapter):
    """Адаптер Windows. Не использует winreg/ctypes.windll, поэтому безопасно
    импортируется и создаётся на любой ОС (нужно для открытых тестов)."""

    def describe_os(self) -> dict:
        release = platform.release()
        build_str = platform.version()
        version = release or "unknown"
        try:
            build = int(build_str.split(".")[-1])
            if release == "10" and build >= 22000:
                version = "11"
        except (ValueError, IndexError):
            pass
        if build_str:
            version = f"{version} ({build_str})"
        return {
            "os_family": "Windows",
            "os_version": version,
            "architecture": platform.machine() or None,
        }

    def get_user_data_directory(self) -> Path:
        base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
        base_path = Path(base) if base else Path.home() / "AppData" / "Local"
        return base_path / APP_DIR_NAME

    def required_command(self) -> str:
        return "cmd.exe"
