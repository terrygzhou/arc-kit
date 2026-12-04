"""Allow `python -m arckit_cli` as an entry point alongside the `arckit` console script."""

from . import main

if __name__ == "__main__":
    main()
