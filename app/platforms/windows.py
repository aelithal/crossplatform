from pathlib import Path
from .base import PlatformAdapter


class WindowsAdapter(PlatformAdapter):
    def describe_os(self) -> dict:
        # TODO: os_family, os_version, architecture
        raise NotImplementedError("Реализуйте WindowsAdapter.describe_os")

    def get_user_data_directory(self) -> Path:
        # TODO: пользовательский каталог данных (без прав администратора)
        raise NotImplementedError("Реализуйте WindowsAdapter.get_user_data_directory")

    def required_command(self) -> str:
        # TODO: команда, наличие которой проверяется для Windows
        raise NotImplementedError("Реализуйте WindowsAdapter.required_command")
