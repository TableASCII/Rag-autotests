from __future__ import annotations

import argparse
from pathlib import Path
from shutil import copy2


def main() -> None:
    parser = argparse.ArgumentParser(description="Copy original RAG notebook into the test project.")
    parser.add_argument("source", type=Path, help="Path to rag-system.ipynb")
    parser.add_argument(
        "--target",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "rag-system.ipynb",
    )
    args = parser.parse_args()

    if not args.source.exists():
        raise FileNotFoundError(args.source)

    copy2(args.source, args.target)
    print(f"Copied {args.source} -> {args.target}")


if __name__ == "__main__":
    main()
