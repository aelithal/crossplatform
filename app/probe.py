from .platforms.base import PlatformAdapter


def collect_observations(adapter: PlatformAdapter) -> dict:
    """Безопасно собрать реальные измерения. Ничего не устанавливать и не менять в системе.

    Обязательные поля: python_version, free_disk_mb, data_dir_writable,
    data_directory, required_command, command_present.
    Если значение определить не удалось, использовать None и диагностическое
    описание, не подменяя результат успехом.
    """
    # TODO: sys.version_info, shutil.disk_usage, shutil.which,
    # временный файл (создать -> проверить -> удалить), исключения.
    raise NotImplementedError("Реализуйте сбор наблюдений")
