import os
import platform
from pathlib import Path

from .base import PlatformAdapter

APP_DIR_NAME = "readiness-agent"

class LinuxAdapter(PlatformAdapter):
    def describe_os(self) -> dict:
        return {
            "os_family": "Linux",
            "os_version": self._distribution_name(),
            # сырое значение (x86_64, aarch64 ...); нормализация — в evaluator
            "architecture": platform.machine() or None,
        }

    @staticmethod
    def _distribution_name() -> str:
        # 1) /etc/os-release (или /usr/lib/os-release) через стандартную библиотеку
        try:
            info = platform.freedesktop_os_release()  # Python 3.10+
            name = info.get("PRETTY_NAME")
            if not name:
                name = " ".join(p for p in (info.get("NAME"), info.get("VERSION_ID")) if p)
            if name:
                return name
        except (OSError, AttributeError):
            pass
        # 2) резерв: версия ядра
        release = platform.release()
        return f"Linux (kernel {release})" if release else "Linux (дистрибутив не определён)"

    def get_user_data_directory(self) -> Path:
        # Спецификация XDG: относительный XDG_DATA_HOME игнорируется.
        xdg = os.environ.get("XDG_DATA_HOME")
        if xdg and Path(xdg).is_absolute():
            base = Path(xdg)
        else:
            base = Path.home() / ".local" / "share"
        return base / APP_DIR_NAME

    def required_command(self) -> str:
        return "sh"
