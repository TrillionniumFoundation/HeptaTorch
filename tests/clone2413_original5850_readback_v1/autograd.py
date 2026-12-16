#!/usr/bin/env python3
"""Run the complete autograd consumer in an external real source file."""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
_path = HERE / "api.py"
_raw = _path.read_bytes()
assert len(_raw) == 17163 and hashlib.sha256(_raw).hexdigest() == "78ae28adcee56044e584f6f205ad88b45ffcba7acc5b3d6587364968b72f0b16"
_spec = importlib.util.spec_from_file_location("clone5850_actual_autograd_recovery_API", _path)
api = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), api.__dict__)
assert _path.read_bytes() == _raw


def main():
    api.sources.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                     and sys.flags.dont_write_bytecode, "host Python -I -S -B")
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    args, _ = parser.parse_known_args()
    recovery = api.RecoveryAPI(api.sources.external(args.output.absolute(), exists=False).parent)
    api.sources.need(list(sys.orig_argv) == recovery.argv("autograd"),
                     "exact actual new autograd final-reader argv")
    record = api.sources.execute("autograd", recovery.directory / "derived", {"RECOVERY_API": recovery})
    api.sources.dump(recovery.directory / "autograd-execution.json", record)


if __name__ == "__main__":
    main()
