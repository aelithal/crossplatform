import re

PASS, FAIL, UNKNOWN = "PASS", "FAIL", "UNKNOWN"

_ARCH_ALIASES = {
    "amd64": "x86_64", "x86_64": "x86_64", "x86-64": "x86_64", "x64": "x86_64",
    "arm64": "arm64", "aarch64": "arm64", "armv8": "arm64", "armv8l": "arm64",
}


def normalize_architecture(value) -> str | None:
    """AMD64/x86_64 -> x86_64; ARM64/aarch64 -> arm64; прочее — в нижнем регистре."""
    if not isinstance(value, str) or not value.strip():
        return None
    key = value.strip().lower()
    return _ARCH_ALIASES.get(key, key)


def parse_version(value) -> tuple[int, ...] | None:
    """'3.11.3' -> (3, 11, 3). Сравнение по числам, а не по строкам ('3.9' < '3.10')."""
    if not isinstance(value, str):
        return None
    parts = re.match(r"\s*(\d+(?:\.\d+)*)", value)
    if not parts:
        return None
    return tuple(int(p) for p in parts.group(1).split("."))


def _version_at_least(actual: tuple[int, ...], minimum: tuple[int, ...]) -> bool:
    size = max(len(actual), len(minimum))
    pad = lambda v: v + (0,) * (size - len(v))
    return pad(actual) >= pad(minimum)


def _require(profile: dict, key: str):
    if key not in profile:
        raise ValueError(f"В профиле отсутствует обязательное поле '{key}'")
    return profile[key]


def _check(check_id: str, status: str, expected: str, actual, message: str) -> dict:
    return {"id": check_id, "status": status, "expected": expected,
            "actual": actual, "message": message}


def _diag(observations: dict, field: str, default: str) -> str:
    diagnostics = observations.get("diagnostics") or {}
    return diagnostics.get(field) or default


def _check_os(obs: dict, profile: dict) -> dict:
    supported = [str(x) for x in _require(profile, "supported_os")]
    expected = " или ".join(supported)
    family = obs.get("os_family")
    if not family:
        return _check("os", UNKNOWN, expected, None, "Семейство ОС определить не удалось.")
    if family.lower() in {s.lower() for s in supported}:
        return _check("os", PASS, expected, family, f"ОС {family} поддерживается.")
    return _check("os", FAIL, expected, family, f"ОС {family} не входит в список поддерживаемых.")


def _check_architecture(obs: dict, profile: dict) -> dict:
    raw_supported = _require(profile, "supported_architectures")
    supported = {normalize_architecture(a) for a in raw_supported} - {None}
    expected = " или ".join(sorted(supported))
    raw = obs.get("architecture")
    normalized = normalize_architecture(raw)
    if normalized is None:
        return _check("architecture", UNKNOWN, expected, None, "Архитектуру определить не удалось.")
    actual = raw if raw == normalized else f"{raw} ({normalized})"
    if normalized in supported:
        return _check("architecture", PASS, expected, actual, "Архитектура поддерживается.")
    return _check("architecture", FAIL, expected, actual, "Архитектура не входит в список поддерживаемых.")


def _check_python(obs: dict, profile: dict) -> dict:
    minimum_raw = str(_require(profile, "minimum_python"))
    minimum = parse_version(minimum_raw)
    if minimum is None:
        raise ValueError(f"Некорректная версия в профиле: {minimum_raw!r}")
    expected = f">= {minimum_raw}"
    raw = obs.get("python_version")
    actual = parse_version(raw)
    if actual is None:
        return _check("python_version", UNKNOWN, expected, raw, "Версию Python определить не удалось.")
    if _version_at_least(actual, minimum):
        return _check("python_version", PASS, expected, raw, f"Python {raw} удовлетворяет требованию.")
    return _check("python_version", FAIL, expected, raw, f"Python {raw} ниже минимально допустимой версии {minimum_raw}.")


def _check_disk(obs: dict, profile: dict) -> dict:
    minimum = _require(profile, "minimum_free_disk_mb")
    expected = f">= {minimum} МБ"
    free = obs.get("free_disk_mb")
    if free is None or isinstance(free, bool) or not isinstance(free, (int, float)):
        return _check("disk_space", UNKNOWN, expected, None,
                      "Свободное место определить не удалось: " + _diag(obs, "free_disk_mb", "нет данных") + ".")
    if free >= minimum:
        return _check("disk_space", PASS, expected, f"{free} МБ", "Свободного места достаточно.")
    return _check("disk_space", FAIL, expected, f"{free} МБ",
                  f"Свободного места недостаточно: нужно не менее {minimum} МБ.")


def _check_data_dir(obs: dict) -> dict:
    expected = "создание, чтение и удаление временного файла"
    writable = obs.get("data_dir_writable")
    directory = obs.get("data_directory")
    if writable is True:
        return _check("data_dir_access", PASS, expected, "доступен", f"Каталог данных доступен: {directory}.")
    if writable is False:
        reason = _diag(obs, "data_dir_writable", "проверка записи не пройдена")
        return _check("data_dir_access", FAIL, expected, "недоступен", f"Каталог данных недоступен: {reason}.")
    return _check("data_dir_access", UNKNOWN, expected, None,
                  "Доступ к каталогу данных определить не удалось: " + _diag(obs, "data_dir_writable", "нет данных") + ".")


def _check_command(obs: dict) -> dict:
    command = obs.get("required_command")
    expected = f"наличие {command}" if command else "наличие системной команды"
    present = obs.get("command_present")
    if present is True:
        return _check("command", PASS, expected, "найдена", f"Команда {command} найдена.")
    if present is False:
        return _check("command", FAIL, expected, "не найдена", f"Команда {command} не найдена.")
    return _check("command", UNKNOWN, expected, None,
                  "Наличие команды определить не удалось: " + _diag(obs, "command_present", "нет данных") + ".")


def evaluate_checks(observations: dict, profile: dict) -> list[dict]:
    """Вернуть 6 проверок с id, status, expected, actual, message.

    Идентификаторы: os, architecture, python_version, disk_space,
    data_dir_access, command. Статусы: PASS, FAIL, UNKNOWN.
    Архитектуры AMD64/x86_64 и ARM64/aarch64 нормализуются.
    """
    return [
        _check_os(observations, profile),
        _check_architecture(observations, profile),
        _check_python(observations, profile),
        _check_disk(observations, profile),
        _check_data_dir(observations),
        _check_command(observations),
    ]


def aggregate_conclusion(checks: list[dict]) -> str:
    """Приоритет: FAIL -> NOT_READY, затем UNKNOWN -> UNDETERMINED, иначе READY."""
    if not checks:
        return "UNDETERMINED"  # пустой набор проверок не может быть успехом
    statuses = [c.get("status") for c in checks]
    unexpected = set(statuses) - {PASS, FAIL, UNKNOWN}
    if unexpected:
        raise ValueError(f"Недопустимые статусы проверок: {', '.join(map(str, unexpected))}")
    if FAIL in statuses:
        return "NOT_READY"
    if UNKNOWN in statuses:
        return "UNDETERMINED"
    return "READY"
