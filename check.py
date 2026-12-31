# coding: utf-8
"""
Runs the tests of both packages, and compares their results. It works on Windows, macOS and Linux.

    python check.py [python] [dart] [cross]

Without arguments, it runs everything. The Python package and pytest must be installed in the venv in use
(pip install -e "python[dev]"), and the flutter command must be on PATH.
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def run(name, command):
    """Runs the command in the directory of the package, and returns whether it succeeded."""
    print(f"--- {name}", flush=True)
    return subprocess.run(command, cwd=os.path.join(ROOT, name)).returncode == 0


def main(parts):
    """Runs the tests of the specified packages, and returns the exit code."""
    parts = parts or {"python", "dart", "cross"}
    if parts - {"python", "dart", "cross"}:
        sys.exit(__doc__)
    results = {}
    if "python" in parts:
        results["python"] = run("python", [sys.executable, "-X", "utf8", "-m", "pytest", "-q", "tests"])
    if "dart" in parts:
        flutter = shutil.which("flutter")
        if flutter is None:
            sys.exit("The flutter command was not found.")
        results["dart"] = run("dart", [flutter, "test"])
    if "cross" in parts:
        results["cross"] = run("cross", [sys.executable, "-X", "utf8", "compare.py"])
    print("\n".join(f"{'OK    ' if ok else 'FAILED'} {name}" for name, ok in results.items()))
    return int(not all(results.values()))


if __name__ == "__main__":
    sys.exit(main(set(sys.argv[1:])))
