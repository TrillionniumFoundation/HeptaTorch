#!/usr/bin/env python3
"""Bind every original paired2448 product and complete source inverse for numerical gates."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = "d7665cd46ac8cc62f1296e0647e5306de8dae781e3d9331dae49e6fa0effc0fb"
IMAGE = "43770d3b1df4b9a6a4d652019cf11d729fca4443ad5fb300fec74df67bf55fe0"
CONFIG_SCHEMA = "heptatorch.f64-transcendental-2448.relu776.admission.v1"
MODE = "provided_exact_2436"
STATUS = "PASS_COMPLETE_F64_TRANSCENDENTAL_2448_BUILD_RECORD_RECHECK"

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
         plan["derived_sha256"] == "e20dbd8d46dd2481eeced7a1da9f5439a7bdb149bd02a957fea36f3cabbd1375",
         "whole original reader inverse and exact derived2448 reader")
    namespace = dict(__name__="exact2448_derived_complete_build_reader", __file__=str(Path(__file__).resolve()),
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
        need(self.config["schema"] == CONFIG_SCHEMA, "explicit new2448 admission contract")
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
             expected["native_sha256"] == IMAGE, "actual new2448 complete build qualification")
        actual = recheck(self.paired, self.source_package)
        need(actual == expected, "every complete paired build/source/process input unchanged")
        self.complete = actual
        top = json.loads(self.paired.read_bytes())
        need(self.build_directory == Path(top["builds"]["native-first"]["path"]).resolve(strict=True),
             "actual original first cold2448 build directory")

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
        need(directory == self.build_directory, "only exact newly cold-built2448 image admitted")
        self.bind_producers(bind)
        for path, pin in self.complete["inputs"].items():
            need(identity(bind(path, pin["sha256"])) == {k: pin[k] for k in ("bytes", "sha256")},
                 "every original source, product and process input unchanged")
        raw = bind(directory / "build.json", build_sha)
        value = json.loads(raw)
        need(value["status"] == "PASS_NATIVE_BUILD_ONLY" and value["functions"] == 2448 and
             len(value["units"]) == 45 and value["source_sha256"] == SOURCE and
             value["native_sha256"] == IMAGE, "complete native2448 build admitted")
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
