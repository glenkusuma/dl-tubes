from __future__ import annotations

import subprocess
import sys

from env_utils import (
    ensure_env_file,
    ensure_jupyter_token,
    ensure_value,
    get_project_root,
    read_env_file,
    require_command,
    write_env_file,
)


def main() -> int:
    root = get_project_root()
    env_example = root / ".env.example"
    env_file = root / ".env"

    try:
        require_command("uv", "Install uv first: https://docs.astral.sh/uv/")
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 2

    if not env_example.exists():
        print(f"Missing .env.example at {env_example}", file=sys.stderr)
        return 1

    created_env = ensure_env_file(env_file, env_example)
    values = read_env_file(env_file)
    changed = created_env
    changed = ensure_value(values, "JUPYTER_PORT", "8891") or changed
    generated_token = ensure_jupyter_token(values)
    changed = generated_token or changed

    if changed:
        write_env_file(env_file, values)

    print(f"Project root: {root}")
    print(f"Env file: {'created' if created_env else 'reused'} at {env_file}")
    print(f"Jupyter token: {'generated' if generated_token else 'already set'}")

    subprocess.run(["uv", "sync"], cwd=root, check=True)
    print("uv sync completed.")

    subprocess.run(["uv", "run", "python", "scripts/validate_env.py"], cwd=root, check=True)
    print("Local environment validation passed.")

    print("\nNext steps:")
    print("  1. Start Jupyter:")
    print("       uv run python scripts/start_jupyter_local.py")
    print("  2. Open the notebook:")
    print("       dl_tubes_car_state_classification.ipynb")
    return 0


if __name__ == "__main__":
    sys.exit(main())
