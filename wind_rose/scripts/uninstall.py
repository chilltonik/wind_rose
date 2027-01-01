"""Remove the project's local uv environment."""

from pathlib import Path
from shutil import rmtree


def main() -> None:
    environment = Path.cwd().resolve() / ".venv"
    if environment.is_symlink() or environment.resolve() != environment:
        raise SystemExit(
            f"Refusing to remove a linked environment: {environment}"
        )
    if not environment.exists():
        return
    if not (environment / "pyvenv.cfg").is_file():
        raise SystemExit(f"Not a Python virtual environment: {environment}")
    rmtree(environment)


if __name__ == "__main__":
    main()
