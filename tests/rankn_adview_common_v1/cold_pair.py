#!/usr/bin/env python3
"""Compare two complete fresh common1972 images and recheck all external inputs."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("common1972_build_binding", HERE / "build_binding.py")
binding = importlib.util.module_from_spec(spec)
spec.loader.exec_module(binding)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
                 "isolated complete cold-pair reader with assertions enabled")
    first, second = args.first.resolve(strict=True), args.second.resolve(strict=True)
    bindings = [binding.bind_current(p / "build.json", p / "heptatorch") for p in (first, second)]
    checker = binding.load(binding.ARTIFACTS, "common1972_original_artifact_comparator")
    result = checker.check(first, second, 1972, "hiadview211")
    binding.need(bindings == [binding.bind_current(p / "build.json", p / "heptatorch")
                             for p in (first, second)], "both complete build ancestries remain unchanged")
    result.update(schema="heptatorch.common-adview.cold-pair.v1", profile="common1972",
                  complete_external_build_input_custody_rechecked=True, complete_build_bindings=bindings)
    binding.save(args.output, result)
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("compared_artifacts", "complete_build_bindings")}, sort_keys=True))


if __name__ == "__main__":
    main()
