from __future__ import annotations

import sys

from env_utils import (
    get_project_root,
    read_env_file,
    validate_jupyter_token,
    validate_port,
)


def ok(message: str) -> None:
    print(f"[OK] {message}")


def warn(message: str) -> None:
    print(f"[WARN] {message}")


def fail(message: str) -> None:
    print(f"[FAIL] {message}")


def validate_local_env() -> tuple[bool, dict[str, str]]:
    root = get_project_root()
    env_path = root / ".env"
    if not env_path.exists():
        fail("Missing .env. Run: uv run python scripts/setup_local.py")
        return False, {}

    values = read_env_file(env_path)
    passed = True

    port_ok, port_message = validate_port(values.get("JUPYTER_PORT", ""))
    if port_ok:
        if "below 1024" in port_message:
            warn(port_message)
        else:
            ok(f"JUPYTER_PORT is set to {values.get('JUPYTER_PORT')}")
    else:
        fail(port_message)
        passed = False

    token = values.get("JUPYTER_TOKEN", "")
    token_ok, token_message = validate_jupyter_token(token)
    if token_ok:
        ok(f"JUPYTER_TOKEN is set (length: {len(token)})")
    else:
        fail(token_message)
        passed = False

    return passed, values


def main() -> int:
    local_ok, _values = validate_local_env()
    if not local_ok:
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
