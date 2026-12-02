from pathlib import Path
from .base import PlatformAdapter


class LinuxAdapter(PlatformAdapter):
    def describe_os(self) -> dict:
        # TODO: os_family, os_version, architecture; допустима /etc/os-release
        raise NotImplementedError("Реализуйте LinuxAdapter.describe_os")

    def get_user_data_directory(self) -> Path:
        # TODO: XDG_DATA_HOME или ~/.local/share
        raise NotImplementedError("Реализуйте LinuxAdapter.get_user_data_directory")

    def required_command(self) -> str:
        # TODO: команда, наличие которой проверяется для Linux
        raise NotImplementedError("Реализуйте LinuxAdapter.required_command")
