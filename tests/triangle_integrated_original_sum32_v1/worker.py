#!/usr/bin/env python3
"""Run unchanged original Sum32 through the complete default-parent2322 admission."""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
COMMON = HERE.parent / "triangle_integrated_original35_v1"
sys.path.insert(0, str(COMMON))
import ci_admission


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config", type=Path, required=True)
    args, rest = parser.parse_known_args()
    admission = ci_admission.install(args.admission_config)
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                   and sys.flags.dont_write_bytecode, "isolated unchanged original Sum32 execution")
    config = admission.Profile(args.admission_config)
    path = HERE / "source.py"
    expected = config.config["producers"][str(path)]
    raw = admission.read(path, expected["sha256"])
    admission.need(admission.identity(raw) == expected, "whole original Sum32 admission producer")
    source = admission.module(raw, path, "original_sum32_integrated2322_sources")
    driver, profile = source.setup(args.admission_config)
    sys.argv = [str(profile.repository / "tests/current_runtime_legacy/sum32.py")] + rest
    return driver.main()


if __name__ == "__main__":
    raise SystemExit(main())
