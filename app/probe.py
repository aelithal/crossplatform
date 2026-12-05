import errno
import shutil
import sys
import tempfile
from pathlib import Path

from .platforms.base import PlatformAdapter

_MB = 1024 * 1024
# Ошибки, однозначно означающие «записывать нельзя» (это FAIL, а не UNKNOWN).
_DENIED_ERRNOS = {errno.EACCES, errno.EPERM, errno.EROFS}


def _nearest_existing(path: Path) -> Path:
    """Ближайший существующий каталог вверх по дереву (сам каталог данных может ещё не существовать)."""
    current = path
    while not current.exists():
        if current.parent == current:
            break
        current = current.parent
    return current


def _measure_free_disk_mb(data_dir: Path | None, diagnostics: dict) -> int | None:
    if data_dir is None:
        diagnostics["free_disk_mb"] = "каталог данных не определён"
        return None
    try:
        usage = shutil.disk_usage(_nearest_existing(data_dir))
        return int(usage.free // _MB)
    except (OSError, ValueError) as error:
        diagnostics["free_disk_mb"] = f"не удалось получить свободное место: {error}"
        return None


def _check_dir_writable(data_dir: Path | None, diagnostics: dict) -> bool | None:
    """Создать -> прочитать -> удалить временный файл.

    Если каталога нет, он создаётся на время проверки, затем удаляются
    только созданные нами (пустые) каталоги: состояние системы не меняется.
    True возвращается только после успешного цикла; при неопределённой
    ошибке — None, при явном запрете — False.
    """
    if data_dir is None:
        diagnostics["data_dir_writable"] = "каталог данных не определён"
        return None

    created: list[Path] = []
    result: bool | None = None
    try:
        missing = []
        probe_path = data_dir
        while not probe_path.exists() and probe_path.parent != probe_path:
            missing.append(probe_path)
            probe_path = probe_path.parent
        for directory in reversed(missing):
            directory.mkdir()
            created.append(directory)

        payload = b"readiness-agent-probe"
        with tempfile.NamedTemporaryFile(dir=data_dir, prefix=".probe_", delete=False) as tmp:
            tmp_path = Path(tmp.name)
            tmp.write(payload)
        try:
            if tmp_path.read_bytes() == payload:
                result = True
            else:
                result = False
                diagnostics["data_dir_writable"] = "содержимое временного файла не совпало с записанным"
        finally:
            tmp_path.unlink()
    except OSError as error:
        if error.errno in _DENIED_ERRNOS:
            result = False
            diagnostics["data_dir_writable"] = f"доступ запрещён: {error}"
        else:
            result = None
            diagnostics["data_dir_writable"] = f"не удалось определить: {error}"
    finally:
        for directory in reversed(created):
            try:
                directory.rmdir()
            except OSError:
                pass
    return result


def collect_observations(adapter: PlatformAdapter) -> dict:
    """Безопасно собрать реальные измерения. Ничего не устанавливать и не менять в системе.

    Обязательные поля: python_version, free_disk_mb, data_dir_writable,
    data_directory, required_command, command_present.
    Если значение определить не удалось, использовать None и диагностическое
    описание, не подменяя результат успехом.
    """
    diagnostics: dict[str, str] = {}

    version = sys.version_info
    python_version = f"{version.major}.{version.minor}.{version.micro}"

    try:
        data_dir: Path | None = Path(adapter.get_user_data_directory())
    except Exception as error:  # адаптер не должен ронять весь сбор данных
        data_dir = None
        diagnostics["data_directory"] = f"не удалось определить каталог данных: {error}"

    try:
        command: str | None = adapter.required_command()
    except Exception as error:
        command = None
        diagnostics["required_command"] = f"не удалось определить команду: {error}"

    command_present: bool | None
    if not command:
        command_present = None
        diagnostics.setdefault("command_present", "команда для проверки не определена")
    else:
        try:
            command_present = shutil.which(command) is not None
        except (OSError, ValueError) as error:
            command_present = None
            diagnostics["command_present"] = f"не удалось выполнить поиск команды: {error}"

    return {
        "python_version": python_version,
        "free_disk_mb": _measure_free_disk_mb(data_dir, diagnostics),
        "data_dir_writable": _check_dir_writable(data_dir, diagnostics),
        "data_directory": str(data_dir) if data_dir is not None else None,
        "required_command": command,
        "command_present": command_present,
        "diagnostics": diagnostics,
    }
