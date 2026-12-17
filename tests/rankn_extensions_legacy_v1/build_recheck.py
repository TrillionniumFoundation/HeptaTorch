#!/usr/bin/env python3
"""Execute the unchanged exact2506 complete build reader for a legacy gate."""
import argparse
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import image


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    image.base.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                    and sys.flags.dont_write_bytecode, "isolated original assertions enabled")
    image.base.need((args.source_sha256, args.native_sha256) == (image.SOURCE, image.IMAGE),
                    "one explicit complete source and ELF")
    image.base.read(image.CHECKER, image.CHECKER_SHA)
    spec = importlib.util.spec_from_file_location("legacy2506_original_complete_build_rechecker", image.CHECKER)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    outer = args.build_report.resolve(strict=True)
    proof = checker.recheck(outer.parent / "native", image.ROOT,
                            outer.parent / "readonly_validation/source-admission.json", outer)
    with args.output.open("xb") as stream:
        stream.write(image.json_bytes(proof))
    print({key: proof[key] for key in ("status", "functions", "units", "complete_files_rechecked")})


if __name__ == "__main__":
    main()
