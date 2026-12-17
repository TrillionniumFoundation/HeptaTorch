#!/usr/bin/env python3
"""Bind every original paired2449 product and complete source inverse for numerical gates."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = "76a718ad65646b20dc175be2cc4d06cfb8ad72046e9493123446ccb61499e211"
IMAGE = "e31b4c73f980315ad342a4a531d3c403f2c3e5d755dae843b2e315216a015697"
CONFIG_SCHEMA = "heptatorch.rankn-f64-transcendental-2449.admission.v1"
MODE = "provided_exact_2448"
STATUS = "PASS_COMPLETE_RANKN_F64_TRANSCENDENTAL_2449_BUILD_RECORD_RECHECK"

def need(value, message):
    if not value:
        raise RuntimeError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def derive():
    original_path = HERE / "basis-build-reader.py"
    original = original_path.read_bytes()
    edits_raw = (HERE / "build-reader-edits.json").read_bytes()
    plan = json.loads(edits_raw)
    need(identity(original)["sha256"] == plan["original_sha256"] ==
         "58970eb3579627f593f50917a94b549f597843b4b3354b4913347e4e393ccb4c",
         "whole original paired build reader")
    source = original.decode()
    for edit in plan["edits"]:
        need(source.count(edit["before"]) == edit["count"], "exact forward build reader edit: " + edit["name"])
        source = source.replace(edit["before"], edit["after"])
    restored = source
    for edit in reversed(plan["edits"]):
        need(restored.count(edit["after"]) == edit["count"], "exact inverse build reader edit: " + edit["name"])
        restored = restored.replace(edit["after"], edit["before"])
    need(restored.encode() == original and identity(source.encode())["sha256"] ==
         plan["derived_sha256"] == "34a03417cc715057969a693723a16491c48e33a4caef227dce24cd0d4b3e630c",
         "whole original reader inverse and exact derived2449 reader")
    namespace = dict(__name__="exact2449_derived_complete_build_reader", __file__=str(Path(__file__).resolve()),
                     ORIGINAL_READER_PATH=str(original_path))
    exec(compile(source, str(original_path), "exec"), namespace)
    return namespace["recheck"]

def recheck(build_report, source_package):
    return derive()(Path(build_report), Path(source_package))

class Profile:
    def __init__(self, config_path):
        self.config_path = Path(config_path).resolve(strict=True)
        self.config_raw = self.config_path.read_bytes()
        self.config = json.loads(self.config_raw)
        need(self.config["schema"] == CONFIG_SCHEMA, "explicit new2449 admission contract")
        self.repository = Path(self.config["repository"]).resolve(strict=True)
        self.build_directory = Path(self.config["build_directory"]).resolve(strict=True)
        self.paired = Path(self.config["paired_build_report"]).resolve(strict=True)
        self.source_package = Path(self.config["source_package"]).resolve(strict=True)
        pin = self.config["complete_build_before"]
        before_path = Path(pin["path"]).resolve(strict=True)
        raw = before_path.read_bytes()
        need(identity(raw) == {k: pin[k] for k in ("bytes", "sha256")}, "complete initial build readback identity")
        expected = json.loads(raw)
        need(expected["status"] == STATUS and expected["source_sha256"] == SOURCE and
             expected["native_sha256"] == IMAGE, "actual new2449 complete build qualification")
        actual = recheck(self.paired, self.source_package)
        need(actual == expected, "every complete paired build/source/process input unchanged")
        self.complete = actual
        top = json.loads(self.paired.read_bytes())
        need(self.build_directory == Path(top["builds"]["native-first"]["path"]).resolve(strict=True),
             "actual original first cold2449 build directory")

    def retain(self, name, raw):
        pin = self.config["executed_derivations"][name]
        path = Path(pin["path"]).resolve(strict=True)
        need(path == Path(self.config["derivations_directory"]).resolve(strict=True) / name and
             identity(raw) == {k: pin[k] for k in ("bytes", "sha256")} and path.read_bytes() == raw and
             self.config["producers"][str(path)] == identity(raw),
             "whole regenerated immutable gate derivation: " + name)

    def bind_producers(self, bind):
        need(self.config_path.read_bytes() == self.config_raw, "entire admission config unchanged")
        bind(self.config_path, identity(self.config_raw)["sha256"])
        for path, pin in self.config["producers"].items():
            need(identity(bind(path, pin["sha256"])) == {k: pin[k] for k in ("bytes", "sha256")},
                 "complete gate source producer unchanged")
        before = self.config["complete_build_before"]
        need(identity(bind(before["path"], before["sha256"])) ==
             {k: before[k] for k in ("bytes", "sha256")}, "full original complete build readback unchanged")

    def admit_build(self, build, bind, build_sha=None):
        directory = Path(build).resolve(strict=True)
        need(directory == self.build_directory, "only exact newly cold-built2449 image admitted")
        self.bind_producers(bind)
        for path, pin in self.complete["inputs"].items():
            need(identity(bind(path, pin["sha256"])) == {k: pin[k] for k in ("bytes", "sha256")},
                 "every original source, product and process input unchanged")
        raw = bind(directory / "build.json", build_sha)
        value = json.loads(raw)
        need(value["status"] == "PASS_NATIVE_BUILD_ONLY" and value["functions"] == 2449 and
             len(value["units"]) == 45 and value["source_sha256"] == SOURCE and
             value["native_sha256"] == IMAGE, "complete native2449 build admitted")
        return value

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--source-package", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original full predicates and isolated imports")
    value = recheck(args.build_report, args.source_package)
    with args.output.open("xb") as stream:
        stream.write(json_bytes(value))
    print(json.dumps({k: value[k] for k in ("status", "source_sha256", "native_sha256",
          "counts", "complete_files_rechecked", "complete_reports_rechecked")}), flush=True)

if __name__ == "__main__":
    main()
