#!/usr/bin/env python3
"""Select the proved default-chain admission before loading an unchanged driver."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ci_admission

DRIVERS = {"native": "legacy76_explicit.py", "readback": "legacy76_read.py"}


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--driver", choices=tuple(DRIVERS), required=True)
    parser.add_argument("--admission-config", type=Path, required=True)
    args, rest = parser.parse_known_args()
    admission = ci_admission.install(args.admission_config)
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                   and sys.flags.dont_write_bytecode, "isolated full default-chain qualification")
    config = json.loads(admission.read(args.admission_config))
    script = Path(__file__).resolve().with_name(DRIVERS[args.driver])
    expected = config["producers"][str(script)]
    raw = admission.read(script, expected["sha256"])
    admission.need(admission.identity(raw) == expected, "whole selected driver producer")
    if args.driver == "native":
        admission.need(expected["sha256"] ==
            "1ced35371cf8743bf359098524ce52abf9c1eebe417f03e85c8fa66a44fe0773",
            "unchanged actually executed original76 getter-mode driver")
    module = admission.module(raw, script, "original76_default_ci_" + args.driver)
    sys.argv = [str(script), "--admission-config", str(args.admission_config)] + rest
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
