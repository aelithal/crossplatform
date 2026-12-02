from pathlib import Path


def save_reports(report: dict, output_dir: Path) -> tuple[Path, Path]:
    """Записать summary.json и summary.txt в UTF-8; вернуть оба пути.

    JSON: сохранить все поля report без потери кириллицы.
    TXT: название, среда, режим REAL/SIMULATION, результаты 6 проверок,
    итоговое заключение. Каталог создать при необходимости.
    """
    # TODO: pathlib + json.dumps(..., ensure_ascii=False)
    raise NotImplementedError("Реализуйте сохранение отчётов")
