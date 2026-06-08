from __future__ import annotations

import os
import secrets
import shutil
from pathlib import Path


ENV_KEYS = ("JUPYTER_PORT", "JUPYTER_TOKEN")


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def require_command(command: str, install_hint: str | None = None) -> None:
    if shutil.which(command):
        return

    message = f"Missing required command: {command}"
    if install_hint:
        message = f"{message}\n{install_hint}"
    raise RuntimeError(message)


def read_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def write_env_file(path: Path, values: dict[str, str]) -> None:
    ordered_keys = [*ENV_KEYS]
    ordered_keys.extend(key for key in values if key not in ENV_KEYS)
    lines = [f"{key}={values.get(key, '')}" for key in ordered_keys]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def ensure_env_file(env_path: Path, example_path: Path) -> bool:
    if env_path.exists():
        return False
    shutil.copyfile(example_path, env_path)
    return True


def ensure_value(values: dict[str, str], key: str, default: str) -> bool:
    if values.get(key, ""):
        return False
    values[key] = default
    return True


def ensure_jupyter_token(values: dict[str, str]) -> bool:
    if values.get("JUPYTER_TOKEN", ""):
        return False
    values["JUPYTER_TOKEN"] = secrets.token_hex(24)
    return True


def validate_port(value: str) -> tuple[bool, str]:
    if not value:
        return False, "JUPYTER_PORT is empty."
    try:
        port = int(value)
    except ValueError:
        return False, "JUPYTER_PORT must be an integer."
    if not 1 <= port <= 65535:
        return False, "JUPYTER_PORT must be between 1 and 65535."
    if port < 1024:
        return True, "JUPYTER_PORT is valid, but ports below 1024 may require elevated permissions."
    return True, "JUPYTER_PORT is valid."


def validate_jupyter_token(value: str) -> tuple[bool, str]:
    if not value:
        return False, "JUPYTER_TOKEN is empty."
    if len(value) != 48:
        return False, "JUPYTER_TOKEN must be 48 hex characters."
    if any(character not in "0123456789abcdef" for character in value):
        return False, "JUPYTER_TOKEN must contain lowercase hex characters only."
    return True, "JUPYTER_TOKEN is valid."


def load_env_for_subprocess(env_path: Path) -> dict[str, str]:
    env = os.environ.copy()
    env.update(read_env_file(env_path))
    return env
