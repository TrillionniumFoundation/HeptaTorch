"""Execute the entire original nine-build admission and the actual float cold admission."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("float_complete_admission_entry", HERE / "binding.py")
binding = importlib.util.module_from_spec(spec)
spec.loader.exec_module(binding)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    binding.arguments(parser)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    binding.c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "complete isolated admission")
    args.output.mkdir(parents=True, exist_ok=False)
    report = binding.bind(args)
    binding.c.save(args.output / "complete-readback.json", report)
    print(json.dumps({key: report[key] for key in ("schema", "candidate_kind", "source_sha256", "native_sha256", "total_actual_cold_builds")}, sort_keys=True))


if __name__ == "__main__":
    main()
