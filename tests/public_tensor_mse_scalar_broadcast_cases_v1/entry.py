#!/usr/bin/env python3
"""Fixed scalar-broadcast SOURCE entry; actual collectors require a new admitted image.

prepare only binds and compiles SOURCE. It cannot launch a process or grant
qualification. Pending image/profile values always refuse actual collection.
"""
import argparse
import hashlib
import json
import os
import stat
import traceback
import types
from pathlib import Path

SCHEMA = "heptatorch.f64-mse.scalar61.source-contract.v1"


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())


def error_record(error):
    return dict(type_module=type(error).__module__, type_name=type(error).__qualname__,
                message=str(error), repr=repr(error), notes=list(getattr(error, "__notes__", [])),
                complete_traceback="".join(traceback.format_exception(
                    type(error), error, error.__traceback__)))


def relative(root, name):
    need(type(name) is str and name and not name.startswith("/")
         and "\\" not in name and all(p not in ("", ".", "..") for p in name.split("/")),
         "exact relative repository source path")
    result = root
    for part in name.split("/"):
        result = result/part
        need(not result.is_symlink(), "source paths have no symlink components")
    need(result.resolve(strict=True).is_relative_to(root), "bound source remains inside repository")
    return result


def whole(path, pin):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_size == pin["bytes"]
         and before.st_size <= 900000, "bounded full physical SOURCE body")
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    try:
        opened = os.fstat(fd)
        need((opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns) ==
             (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns),
             "same regular input at open")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(pin["bytes"]+1)
            need(stream.read(1) == b"", "whole SOURCE EOF")
        after_fd = os.fstat(fd)
    finally:
        os.close(fd)
    after = path.lstat()
    for value in (after_fd, after):
        need((value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns) ==
             (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns),
             "whole input unchanged through readback")
    found = identity(raw)
    need(found == {key: pin[key] for key in ("bytes", "sha256", "blob_sha")},
         "all three full physical SOURCE identities")
    return raw


class Prepared:
    def __init__(self, repository, contract_path, contract_sha256):
        self.root = Path(repository).resolve(strict=True)
        contract_file = relative(self.root, contract_path)
        declaration_stat = contract_file.lstat()
        need(stat.S_ISREG(declaration_stat.st_mode) and declaration_stat.st_size <= 900000,
             "bounded regular source contract before reading")
        with contract_file.open("rb") as stream:
            contract_raw = stream.read(900001)
        need(len(contract_raw) <= 900000 and hashlib.sha256(contract_raw).hexdigest() == contract_sha256,
             "explicit complete source contract identity")
        self.contract_identity = identity(contract_raw)
        # Read again through the same strict bounded path protocol.
        need(whole(contract_file, self.contract_identity) == contract_raw, "complete contract readback")
        self.contract_path = contract_path
        self.contract = json.loads(contract_raw)
        C = self.contract
        need(C["schema"] == SCHEMA and C["status"] == "SOURCE_ONLY_ACTUAL_GATE_PENDING"
             and C["actual_native_qualified"] is False and C["actual_Torch_qualified"] is False
             and C["old_population_replaced"] is False, "honest separate source declaration")
        self.raw, self.modules = {}, {}
        for group in ("production_files", "basis_files"):
            for role, pin in C[group].items():
                need(role not in self.raw, "unique source role")
                self.raw[role] = whole(relative(self.root, pin["path"]), pin)
        self.population = json.loads(self.raw["population"])
        self.profile_template = json.loads(self.raw["image_profile"])
        for role in ("scenario", "native_observer", "torch_reference", "reference_profile", "readback", "controls",
                     "base_native", "base_reference", "base_shared", "base_wire", "base_original_reader"):
            pin = C["production_files"].get(role, C["basis_files"].get(role))
            raw = self.raw[role]
            module = types.ModuleType("scalar61_"+role)
            module.__file__ = str(relative(self.root, pin["path"]))
            exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
            self.modules[role] = module
        for role, raw in self.raw.items():
            pin = C["production_files"].get(role, C["basis_files"].get(role))
            if pin["path"].endswith(".py"):
                compile(raw, str(relative(self.root, pin["path"])), "exec", dont_inherit=True, optimize=0)
        self.modules["scenario"].check_population(self.population)
        need(self.modules["native_observer"].COMPONENT == C["function_component"]
             == self.profile_template["function_component"]
             and self.profile_template["source"] is None
             and self.profile_template["schema"] == "heptatorch.f64-mse.scalar-broadcast-profile.v1",
             "exact scalar arithmetic component and deliberately pending image template")
        self.complete_inputs = self.recheck()

    def recheck(self):
        rows = {self.contract_path: self.contract_identity}
        whole(relative(self.root, self.contract_path), self.contract_identity)
        for group in ("production_files", "basis_files"):
            for role, pin in self.contract[group].items():
                raw = whole(relative(self.root, pin["path"]), pin)
                need(raw == self.raw[role], "exact source text unchanged after preparation")
                rows[pin["path"]] = identity(raw)
        return rows

    def _binding(self, binding):
        need(type(binding) is dict and set(binding) == {"source", "native", "runtime_profile"}
             and type(binding["source"]) is dict and type(binding["native"]) is dict
             and type(binding["runtime_profile"]) is dict,
             "three complete actual image/source/profile bindings; pending null refuses")
        for role in ("source", "native"):
            value = binding[role]
            need(type(value.get("bytes")) is int and value["bytes"] > 0
                 and type(value.get("sha256")) is str and len(value["sha256"]) == 64
                 and all(c in "0123456789abcdef" for c in value["sha256"]),
                 "complete positive-size physical identity for " + role)
        need(binding["runtime_profile"] == dict(self.profile_template, source=binding["source"]),
             "every exact new-image scalar-broadcast profile field")
        return dict(binding, complete_population=self.population)

    def _call(self, callback, retained):
        need(type(retained) is dict and not retained, "fresh parent-owned complete entry retention")
        retained.update(status="ENTERED", primary_present=False, component={},
                        complete_original_return=None, complete_inputs_before=None)
        try:
            retained["complete_inputs_before"] = self.recheck()
            value = callback(retained["component"])
            retained["complete_original_return"] = value
            retained["complete_inputs_after"] = self.recheck()
            need(retained["complete_inputs_after"] == retained["complete_inputs_before"],
                 "all sources unchanged after the real observation")
            retained["status"] = "COMPLETE"
            return value
        except BaseException as error:
            retained.update(status="FAILED", primary_present=True, complete_primary=error_record(error))
            raise

    def collect_native(self, api, runtime, provenance, binding, retained):
        bound = self._binding(binding)
        need(runtime._proof["source"] == bound["source"] and runtime._proof["native"] == bound["native"]
             and runtime._spec["f64_mse_scalar_broadcast"] == bound["runtime_profile"],
             "the supplied real Runtime is exactly this admitted new image")
        M = self.modules
        return self._call(lambda keep: M["native_observer"].collect_native_scalar(
            api, runtime, self.population, provenance, M["base_native"], M["base_shared"],
            M["scenario"], keep, self.profile_template), retained)

    def collect_reference(self, torch, provenance, retained):
        M = self.modules
        return self._call(lambda keep: M["torch_reference"].collect_profiled_torch_scalar(
            torch, self.population, provenance, M["base_reference"], M["base_shared"],
            M["scenario"], M["reference_profile"], keep), retained)

    def read_native(self, C, inputs, J, W, owner_root, complete, binding):
        M = self.modules
        return M["readback"].read_native(C, inputs, M["base_original_reader"], M["base_wire"],
            J, W, owner_root, complete, self._binding(binding), M["scenario"])

    def compare(self, reference, cold_a, cold_b, binding, retained):
        M = self.modules
        return M["readback"].compare_scalar(reference, cold_a, cold_b,
            self._binding(binding), M["scenario"], retained)


def prepare(repository, contract_path, contract_sha256):
    return Prepared(repository, contract_path, contract_sha256)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--contract", required=True)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    report = dict(schema="heptatorch.f64-mse.scalar61.source-preparation.v1", status="FAIL",
                  actual_native=False, actual_Torch=False, numeric_qualification=False)
    primary = None
    try:
        prepared = prepare(args.repository, args.contract, args.contract_sha256)
        controls = prepared.modules["controls"].run(prepared)
        report["complete_NON_NATIVE_control_return"] = controls
        report.update(status="PASS_SOURCE_PREPARATION_ONLY", complete_inputs=prepared.recheck(),
                      case_count=61, comparison_cases_planned=122, original_populations_changed=False)
    except BaseException as error:
        primary = error
        report["complete_primary"] = error_record(error)
        raise
    finally:
        try:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            with args.report.open("x", encoding="utf-8") as stream:
                json.dump(report, stream, sort_keys=True, indent=2)
                stream.write("\n")
        except BaseException as persistence:
            if primary is not None:
                primary.add_note("source report persistence also failed: "+repr(persistence))
            else:
                raise
    print(report["status"], flush=True)


if __name__ == "__main__":
    main()
