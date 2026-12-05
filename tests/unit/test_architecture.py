"""Архитектурные инварианты: внутренние слои не зависят от инфраструктуры."""

import re
from pathlib import Path


APP_DIR = Path(__file__).resolve().parents[2] / "app"
INNER_LAYERS = ("domain", "application")
INFRASTRUCTURE_IMPORT = re.compile(r"^\s*(?:from|import)\s+infrastructure\b")


def test_inner_layers_do_not_import_infrastructure() -> None:
    offenders: list[str] = []

    for layer in INNER_LAYERS:
        for path in (APP_DIR / layer).rglob("*.py"):
            if "__pycache__" in path.parts:
                continue

            for number, line in enumerate(
                path.read_text().splitlines(), start=1
            ):
                if INFRASTRUCTURE_IMPORT.match(line):
                    relative = path.relative_to(APP_DIR)
                    offenders.append(f"{relative}:{number}: {line.strip()}")

    assert not offenders, (
        "Внутренние слои импортируют инфраструктуру:\n" + "\n".join(offenders)
    )
