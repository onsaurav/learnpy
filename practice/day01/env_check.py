"""Day 01, Drill 1: show which Python is running and whether it is inside a venv."""

import sys


def main() -> None:
    # In a venv, sys.prefix points to .venv; sys.base_prefix points to the base install.
    in_venv = sys.prefix != sys.base_prefix

    print(f"Python version: {sys.version}")
    print(f"Executable: {sys.executable}")
    print(f"Inside a virtual environment: {in_venv}")


if __name__ == "__main__":
    main()
