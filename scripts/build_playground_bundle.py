"""Rebuild the browser playground's copy of the calculator, ``docs/playground/equity_calculator.zip``.

The playground (``docs/playground/``) runs the calculator in the browser with Pyodide, from this zip. It holds every
module of ``equity_calculator/src/equity_calculator`` except the three whose imports reach a library Pyodide does not
load: ``__main__`` (the command line, which imports the workbook writer), ``workbook`` (the Excel library, openpyxl)
and ``mcp_server`` (the MCP SDK). The page imports the scenarios, the layout and the printed report only.

Run it after any change under ``equity_calculator/src``::

    python scripts/build_playground_bundle.py           # rewrite the zip
    python scripts/build_playground_bundle.py --check   # exit 1, naming each file, when the zip differs from src

``scripts/test_playground.py`` runs the same check, so a calculator change without a rebuild fails CI. The zip is
written the same way every time (members in sorted order, one fixed timestamp, fixed permissions), so a rebuild with
no source change, on the same Python, leaves the file as it was.
"""

from __future__ import annotations

import argparse
import sys
import zipfile
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "equity_calculator" / "src" / "equity_calculator"
BUNDLE = ROOT / "docs" / "playground" / "equity_calculator.zip"
# The modules left out, each with the library it reaches. Pyodide loads neither library, and the page needs neither.
EXCLUDED = {
    "__main__.py": "the command line, which imports the workbook writer (openpyxl)",
    "workbook.py": "the Excel workbook (openpyxl)",
    "mcp_server.py": "the MCP server (the mcp SDK)",
}
_SUFFIX = ".py"
_CACHE = "__pycache__"
# 1980-01-01, the earliest time a zip can carry: a fixed stamp keeps a rebuild identical to the last one.
_STAMP = (1980, 1, 1, 0, 0, 0)
_FILE_MODE = 0o100644
_MODE_SHIFT = 16
_COMPRESS_LEVEL = 9


def bundled_files(package: Path = PACKAGE) -> dict[str, bytes]:
    """Every module the zip holds, by its name in the zip (``equity_calculator/...``), in sorted order."""
    files = {
        f"{package.name}/{path.relative_to(package).as_posix()}": path.read_bytes()
        for path in package.rglob(f"*{_SUFFIX}")
        if _CACHE not in path.parts and path.relative_to(package).as_posix() not in EXCLUDED
    }

    return dict(sorted(files.items()))


def build(bundle: Path = BUNDLE, package: Path = PACKAGE) -> None:
    """Write ``bundle`` from ``package``: the modules of ``bundled_files``, deflated, with fixed stamps."""
    bundle.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(bundle, "w") as archive:
        for name, data in bundled_files(package).items():
            info = zipfile.ZipInfo(name, date_time=_STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = _FILE_MODE << _MODE_SHIFT
            archive.writestr(info, data, compresslevel=_COMPRESS_LEVEL)


def differences(bundle: Path = BUNDLE, package: Path = PACKAGE) -> list[str]:
    """One line per file where ``bundle`` and ``package`` differ: missing from the zip, extra in it, or changed."""
    expected = bundled_files(package)
    if not bundle.is_file():
        return [f"{bundle.name} is missing: run python scripts/build_playground_bundle.py"]

    with zipfile.ZipFile(bundle) as archive:
        shipped = {name: archive.read(name) for name in archive.namelist()}
    missing = [f"not in the zip: {name}" for name in expected if name not in shipped]
    extra = [f"in the zip but not in src: {name}" for name in shipped if name not in expected]
    changed = [f"differs from src: {name}" for name in expected if name in shipped and shipped[name] != expected[name]]

    return missing + extra + changed


def main(argv: Sequence[str] | None = None) -> int:
    """Rebuild the zip, or with ``--check`` report each difference and return 1 when there is one."""
    parser = argparse.ArgumentParser(description="Rebuild docs/playground/equity_calculator.zip from src.")
    parser.add_argument("--check", action="store_true", help="Report differences instead of rebuilding.")
    args = parser.parse_args(argv)
    if args.check:
        problems = differences()
        for problem in problems:
            print(problem)
        if problems:
            print("Rebuild it: python scripts/build_playground_bundle.py")
            return 1
        print(f"{BUNDLE.relative_to(ROOT)} matches equity_calculator/src")
        return 0

    build()
    print(f"wrote {BUNDLE.relative_to(ROOT)}: {len(bundled_files())} modules")
    return 0


if __name__ == "__main__":
    sys.exit(main())
