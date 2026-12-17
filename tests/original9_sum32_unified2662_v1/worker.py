#!/usr/bin/env python3
"""Run unchanged original Sum32 through the complete default-parent2662 admission."""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
import importlib.util
_guard_path=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1/source_guard.py')
_guard_spec=importlib.util.spec_from_file_location('sum32_complete_current_source_guard',_guard_path)
SOURCE_GUARD=importlib.util.module_from_spec(_guard_spec);_guard_spec.loader.exec_module(SOURCE_GUARD)
SOURCE_GUARD.verify(HERE)
_image_path=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_original_groups_image_v1/image.py')
_image_spec=importlib.util.spec_from_file_location('sum32_actual_common2662_complete_image',_image_path)
ci_admission=importlib.util.module_from_spec(_image_spec);sys.modules[_image_spec.name]=ci_admission;_image_spec.loader.exec_module(ci_admission)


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
    source = admission.module(raw, path, "original_sum32_integrated2662_sources")
    driver, profile = source.setup(args.admission_config)
    sys.argv = [str(profile.repository / "tests/current_runtime_legacy/sum32.py")] + rest
    return driver.main()


if __name__ == "__main__":
    raise SystemExit(main())
