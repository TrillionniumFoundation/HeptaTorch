#!/usr/bin/env python3
"""Read all exact2504 cold-build products and regenerate both full source inverses."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = "f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b"
NATIVE = "f89333f1401a157f4fba33255eae9202096dcddce50376d26705be0f108ec386"
STATUS = "PASS_COMPLETE_F64_AUTOGRAD_RETAINED2504_BUILD_RECORD_RECHECK"
ORIGINAL_SHA = "58970eb3579627f593f50917a94b549f597843b4b3354b4913347e4e393ccb4c"


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def derive():
    original_path = HERE / "basis-build-reader.py"
    edits_path = HERE / "build-reader-edits.json"
    original, edits = original_path.read_bytes(), edits_path.read_bytes()
    plan = json.loads(edits)
    need(identity(original)["sha256"] == plan["original_sha256"] == ORIGINAL_SHA,
         "whole unchanged original complete build reader")
    source = original.decode()
    for edit in plan["edits"]:
        need(source.count(edit["before"]) == edit["count"], "whole counted forward edit: " + edit["name"])
        source = source.replace(edit["before"], edit["after"])
    restored = source
    for edit in reversed(plan["edits"]):
        need(restored.count(edit["after"]) == edit["count"], "whole counted inverse edit: " + edit["name"])
        restored = restored.replace(edit["after"], edit["before"])
    need(restored.encode() == original and identity(source.encode())["sha256"] == plan["derived_sha256"],
         "complete original reader inverse and exact new derived reader")
    namespace = dict(__name__="exact2504_complete_original_build_reader", __file__=str(Path(__file__).resolve()),
                     ORIGINAL_READER_PATH=str(original_path), READER_EDITS_PATH=str(edits_path))
    exec(compile(source, str(original_path), "exec"), namespace)
    need(original_path.read_bytes() == original and edits_path.read_bytes() == edits,
         "complete derivation inputs unchanged")
    return namespace["recheck"], dict(complete_original_reader_inverse=True,
        original=identity(original), derived=identity(source.encode()), edits=identity(edits))


def recheck(build_report, source_package):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete reader with all assertions enabled")
    original, proof = derive()
    result = original(Path(build_report), Path(source_package))
    need(result["status"] == STATUS and result["source_sha256"] == SOURCE and
         result["native_sha256"] == NATIVE and result["parent_mode"] == "provided_exact_2479",
         "only the actual complete exact2504 cold image")
    need(result["counts"] == dict(native_products=290, native_processes=94, coordinator_processes=4),
         "counts measured from both actual46-unit/145-product cold builds")
    need(result["complete_files_rechecked"] == len(result["inputs"]) and
         result["complete_reports_rechecked"] == len(result["reports"]) == 9,
         "complete actual file and report census")
    result["reader_derivation"] = proof
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--source-package", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    value = recheck(args.build_report, args.source_package)
    with args.output.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k:value[k] for k in ("status","source_sha256","native_sha256","counts",
          "complete_files_rechecked","complete_reports_rechecked")}), flush=True)


if __name__ == "__main__":
    main()
