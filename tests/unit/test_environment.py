import os
import sys
import subprocess
from pathlib import Path


APP_DIR = Path(__file__).resolve().parents[2] / "app"

ENV_PREFIXES = (
    "POSTGRES_",
    "REDIS_",
    "JWT_",
    "RUSTFS_",
    "LLM_",
)


def test_environment_import_is_lazy(tmp_path: Path) -> None:
    """Импорт настроек не требует переменных окружения и не завершает
    процесс; ошибка возникает только при обращении к настройкам."""
    process_env = {
        key: value
        for key, value in os.environ.items()
        if not key.upper().startswith(ENV_PREFIXES)
    }
    process_env["PYTHONPATH"] = str(APP_DIR)

    script = (
        "import infrastructure.environment as environment\n"
        "print('imported')\n"
        "try:\n"
        "    environment.env.jwt\n"
        "except Exception as exc:\n"
        "    print(type(exc).__name__)\n"
    )

    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=tmp_path,
        env=process_env,
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    assert "imported" in result.stdout
    assert "ConfigurationException" in result.stdout
