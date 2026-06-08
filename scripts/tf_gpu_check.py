"""Quick check that TensorFlow can see a GPU.

Usage:
    uv run --env-file .env python scripts/tf_gpu_check.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


def _parse(line: str) -> tuple[str, str] | None:
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    if "=" not in line:
        return None
    key, value = line.split("=", 1)
    key = key.strip()
    value = value.strip()
    if not key:
        return None
    if (len(value) >= 2) and ((value[0] == value[-1]) and value[0] in ("'", '"')):
        value = value[1:-1]
    return key, value


def _dedup(value: str) -> str:
    parts = [p for p in value.split(":") if p]
    seen: set[str] = set()
    out: list[str] = []
    for p in parts:
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return ":".join(out)


def _read(path: Path) -> dict[str, str] | None:
    if not path.exists():
        return None

    out: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        parsed = _parse(raw)
        if not parsed:
            continue
        key, value = parsed
        out[key] = value
    return out


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    dotenv = root / ".env"

    vals = _read(dotenv)
    if vals is None:
        print(
            "Warning: .env not found; GPU libs may be undiscoverable. "
            "Run: uv run python scripts/generate_dotenv.py",
            file=sys.stderr,
        )
    else:
        marker = "TF_GPU_CHECK_ENV_APPLIED"
        if os.environ.get(marker) != "1":
            env = dict(os.environ)
            env[marker] = "1"

            changed = False
            for key, value in vals.items():
                if key == "LD_LIBRARY_PATH":
                    cur = env.get("LD_LIBRARY_PATH", "")
                    path = value
                    if cur:
                        path = _dedup(f"{value}:{cur}")
                    if env.get("LD_LIBRARY_PATH") != path:
                        env["LD_LIBRARY_PATH"] = path
                        changed = True
                else:
                    if key not in env:
                        env[key] = value
                        changed = True

            if changed:
                script = str(Path(__file__).resolve())
                os.execve(
                    sys.executable,
                    [sys.executable, script, *sys.argv[1:]],
                    env,
                )

    import tensorflow as tf

    gpus = tf.config.list_physical_devices("GPU")
    print("tensorflow:", tf.__version__)
    print("built_with_cuda:", tf.test.is_built_with_cuda())
    print("gpus:", gpus)
    return 0 if gpus else 1


if __name__ == "__main__":
    raise SystemExit(main())
