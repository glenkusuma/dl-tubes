from __future__ import annotations

import os
import sys

from env_utils import (
    ensure_jupyter_token,
    ensure_value,
    get_project_root,
    read_env_file,
    require_command,
    validate_jupyter_token,
    validate_port,
    write_env_file,
)


def main() -> int:
    root = get_project_root()
    env_file = root / ".env"

    try:
        require_command("uv", "Install uv first: https://docs.astral.sh/uv/")
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 2

    if not env_file.exists():
        print("Missing .env. Run: uv run python scripts/setup_local.py", file=sys.stderr)
        return 1

    values = read_env_file(env_file)
    changed = ensure_value(values, "JUPYTER_PORT", "8891")
    changed = ensure_jupyter_token(values) or changed
    if changed:
        write_env_file(env_file, values)

    port = values.get("JUPYTER_PORT", "")
    token = values.get("JUPYTER_TOKEN", "")
    port_ok, port_message = validate_port(port)
    token_ok, token_message = validate_jupyter_token(token)
    if not port_ok:
        print(port_message, file=sys.stderr)
        return 1
    if not token_ok:
        print(token_message, file=sys.stderr)
        return 1

    print(f"Project root: {root}")
    print(f"Using Jupyter port: {port}")
    print(f"Using env file: {env_file}")
    print(f"Jupyter URL: http://localhost:{port}/lab")

    os.chdir(root)
    os.environ.update(read_env_file(env_file))
    os.execvp("uv", [
        "uv",
        "run",
        "--env-file",
        str(env_file),
        "jupyter",
        "lab",
        "--no-browser",
        "--port",
        port,
        "--IdentityProvider.token",
        token,
    ])


if __name__ == "__main__":
    sys.exit(main())
