#!/usr/bin/env python3
"""Run a user script with this build's verified native HeptaTorch client."""
import hashlib
import os
from pathlib import Path
import runpy
import sys
import types


HELPER_SHA256 = "__HELPER_SHA256__"


def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        os.execv(sys.executable, [sys.executable, "-I", "-S", "-B", str(Path(__file__).resolve()), *sys.argv[1:]])
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("Usage: python3 python.py SCRIPT.py [arguments ...]\n"
              "       python3 python.py -c CODE [arguments ...]")
        return 0 if len(sys.argv) > 1 else 2
    root = Path(__file__).resolve().parent
    helper_path = root / "heptatorch_runtime.py"
    if helper_path.is_symlink():
        raise RuntimeError("runtime helper must be a regular file")
    raw = helper_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != HELPER_SHA256:
        raise RuntimeError("runtime helper differs from the installed launcher")
    helper = types.ModuleType("heptatorch_runtime")
    helper.__file__ = str(helper_path)
    helper.__package__ = ""
    sys.modules[helper.__name__] = helper
    exec(compile(raw, str(helper_path), "exec"), helper.__dict__)
    helper._prepare()
    if sys.argv[1] == "-c":
        if len(sys.argv) < 3:
            raise SystemExit("-c requires Python source text")
        source, arguments = sys.argv[2], sys.argv[3:]
        sys.argv = ["-c", *arguments]
        exec(compile(source, "<string>", "exec"), {"__name__": "__main__", "__package__": None})
    else:
        script, arguments = Path(sys.argv[1]).absolute(), sys.argv[2:]
        sys.argv = [str(script), *arguments]
        sys.path.insert(1, str(script.parent))
        runpy.run_path(str(script), run_name="__main__")
    return 0


if __name__ == "__main__":
    main()
