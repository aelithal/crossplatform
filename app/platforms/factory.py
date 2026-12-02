from .base import PlatformAdapter


def get_adapter(system_name: str | None = None) -> PlatformAdapter:
    """Выбрать подходящий адаптер. При None определить текущую ОС."""
    # TODO: Windows -> WindowsAdapter; Linux -> LinuxAdapter.
    # Для прочих семейств завершить работу с понятной ошибкой.
    raise NotImplementedError("Реализуйте выбор платформенного адаптера")
