from .base import PlatformAdapter
from .linux import LinuxAdapter
from .windows import WindowsAdapter

_ADAPTERS: dict[str, type[PlatformAdapter]] = {
    "windows": WindowsAdapter,
    "linux": LinuxAdapter,
}

def get_adapter(system_name: str | None = None) -> PlatformAdapter:
    """Выбрать подходящий адаптер. При None определить текущую ОС."""
    name = system_name if system_name is not None else platform.system()
    adapter_class = _ADAPTERS.get((name or "").strip().lower())
    if adapter_class is None:
        supported = ", ".join(sorted(cls.__name__ for cls in _ADAPTERS.values()))
        raise ValueError(
            f"Неподдерживаемая операционная система: {name!r}. "
            f"Поддерживаются: Windows, Linux ({supported})."
        )
    return adapter_class()aise NotImplementedError("Реализуйте выбор платформенного адаптера")
