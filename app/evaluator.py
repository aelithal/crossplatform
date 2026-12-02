def evaluate_checks(observations: dict, profile: dict) -> list[dict]:
    """Вернуть 6 проверок с id, status, expected, actual, message.

    Идентификаторы: os, architecture, python_version, disk_space,
    data_dir_access, command. Статусы: PASS, FAIL, UNKNOWN.
    Архитектуры AMD64/x86_64 и ARM64/aarch64 нормализуются.
    """
    # TODO: сравнение фактов с требованиями; None -> UNKNOWN.
    raise NotImplementedError("Реализуйте оценку соответствия")


def aggregate_conclusion(checks: list[dict]) -> str:
    """Приоритет: FAIL -> NOT_READY, затем UNKNOWN -> UNDETERMINED, иначе READY."""
    # TODO: не трактовать UNKNOWN как PASS.
    raise NotImplementedError("Реализуйте итоговое заключение")
