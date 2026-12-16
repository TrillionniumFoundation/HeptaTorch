#!/usr/bin/env python3
"""Bind every original paired2662 product and all twenty source layers for numerical gates."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
IMAGE = "631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de"
CONFIG_SCHEMA = "heptatorch.forward-families-unified2662.admission.v1"
MODE = "provided_exact_unified2662"
STATUS = "PASS_COMPLETE_UNIFIED_SQRT_L9_BUILD_RECORD_RECHECK"

def need(value, message):
    if not value:
        raise RuntimeError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def recheck(build_report,source_package):
    import importlib.util,os,tempfile
    scratch=HERE.parents[2]/'scratch-source-replay'
    need(str(scratch).startswith('/data/heptatorch-26f138-'),'task-specific data replay directory')
    scratch.mkdir(mode=0o700,exist_ok=True)
    need(scratch.is_dir() and not scratch.is_symlink() and scratch.resolve()==scratch
         and scratch.stat().st_uid==os.getuid(),'ordinary task-owned replay directory')
    space=os.statvfs(scratch)
    need(space.f_bavail*space.f_frsize>=2*1024**3 and space.f_favail>=10000,
         'reserved data bytes and inodes for complete source replay')
    path=HERE/'build-reader/recheck.py'
    spec=importlib.util.spec_from_file_location('whole_twenty_layer_exact2662_full_build_reader',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    previous=tempfile.tempdir
    tempfile.tempdir=str(scratch)
    try:return module.recheck(Path(build_report),Path(source_package))
    finally:tempfile.tempdir=previous

class Profile:
    def __init__(self, config_path):
        self.config_path = Path(config_path).resolve(strict=True)
        self.config_raw = self.config_path.read_bytes()
        self.config = json.loads(self.config_raw)
        need(self.config["schema"] == CONFIG_SCHEMA, "explicit new2662 admission contract")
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
             expected["native_sha256"] == IMAGE, "actual new2662 complete build qualification")
        actual = recheck(self.paired, self.source_package)
        need(actual == expected, "every complete paired build/source/process input unchanged")
        self.complete = actual
        top = json.loads(self.paired.read_bytes())
        need(self.build_directory == Path(top["builds"]["native-first"]["path"]).resolve(strict=True),
             "actual original first cold2662 build directory")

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
        need(directory == self.build_directory, "only exact newly cold-built2662 image admitted")
        self.bind_producers(bind)
        for path, pin in self.complete["inputs"].items():
            need(identity(bind(path, pin["sha256"])) == {k: pin[k] for k in ("bytes", "sha256")},
                 "every original source, product and process input unchanged")
        raw = bind(directory / "build.json", build_sha)
        value = json.loads(raw)
        need(value["status"] == "PASS_NATIVE_BUILD_ONLY" and value["functions"] == 2662 and
             len(value["units"]) == 51 and value["source_sha256"] == SOURCE and
             value["native_sha256"] == IMAGE, "complete native2662 build admitted")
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
