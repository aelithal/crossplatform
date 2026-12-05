import os
import platform
from pathlib import Path

from .base import PlatformAdapter

APP_DIR_NAME = "ReadinessAgent"


class WindowsAdapter(PlatformAdapter):
    """Адаптер Windows. Не использует winreg/ctypes.windll, поэтому безопасно
    импортируется и создаётся на любой ОС (нужно для открытых тестов)."""

    def describe_os(self) -> dict:
        release = platform.release()      # "10" или "11" (на старых Python Win11 может дать "10")
        build_str = platform.version()    # например "10.0.22631"
        version = release or "unknown"
        try:
            build = int(build_str.split(".")[-1])
            if release == "10" and build >= 22000:
                version = "11"            # Windows 11 имеет сборки с 22000
        except (ValueError, IndexError):
            pass
        if build_str:
            version = f"{version} ({build_str})"
        return {
            "os_family": "Windows",
            "os_version": version,
            # сырое значение (AMD64, ARM64 ...); нормализация — в evaluator
            "architecture": platform.machine() or None,
        }

    def get_user_data_directory(self) -> Path:
        # Пользовательский каталог без прав администратора: %LOCALAPPDATA%,
        # затем %APPDATA%, затем ~/AppData/Local. Каталог здесь не создаётся.
        base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
        base_path = Path(base) if base else Path.home() / "AppData" / "Local"
        return base_path / APP_DIR_NAME

    def required_command(self) -> str:
        return "cmd.exe"
