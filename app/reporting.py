import json
from pathlib import Path

_CONCLUSIONS = {
    "READY": "READY — все проверки пройдены",
    "NOT_READY": "NOT_READY — выявлено несоответствие требованиям",
    "UNDETERMINED": "UNDETERMINED — несоответствий нет, но часть проверок выполнить не удалось",
}


def _format_text(report: dict) -> str:
    env = report.get("environment") or {}
    mode = report.get("mode")
    lines = [
        str(report.get("product", "Отчёт о готовности")),
        "=" * 60,
        f"Профиль: {report.get('profile')}",
        f"Время проверки (UTC): {report.get('generated_at_utc')}",
        f"Режим: {mode}",
    ]
    if mode == "SIMULATION":
        lines.append(f"Сценарий: {report.get('scenario')}")
        lines.append("ВНИМАНИЕ: часть измерений подменена сценарием; это не фактическое испытание.")
    lines += [
        "",
        "Среда:",
        f"  ОС: {env.get('os_family')} {env.get('os_version')}",
        f"  Архитектура: {env.get('architecture')}",
        f"  Python: {env.get('python_version')}",
        f"  Каталог данных: {env.get('data_directory')}",
        "",
        "Проверки:",
    ]
    for check in report.get("checks", []):
        lines.append(f"  [{check.get('status')}] {check.get('id')}")
        lines.append(f"      ожидалось: {check.get('expected')}")
        lines.append(f"      фактически: {check.get('actual')}")
        lines.append(f"      пояснение: {check.get('message')}")
    conclusion = report.get("conclusion")
    lines += ["", f"Итоговое заключение: {_CONCLUSIONS.get(conclusion, conclusion)}", ""]
    return "\n".join(lines)


def save_reports(report: dict, output_dir: Path) -> tuple[Path, Path]:
    """Записать summary.json и summary.txt в UTF-8; вернуть оба пути.

    JSON: сохранить все поля report без потери кириллицы.
    TXT: название, среда, режим REAL/SIMULATION, результаты 6 проверок,
    итоговое заключение. Каталог создать при необходимости.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "summary.json"
    text_path = output_dir / "summary.txt"
    json_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, default=str) + "\n",
        encoding="utf-8",
    )
    text_path.write_text(_format_text(report), encoding="utf-8")
    return json_path, text_path
