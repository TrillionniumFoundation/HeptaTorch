#!/usr/bin/env python3
"""Explicit main3908 build admission for inherited application qualifications.

This module reads an existing complete double-cold workspace. It starts no
compiler, linker, runtime or Torch process. The canonical800 provider is not
modified. admit_build returns the exact decoded original candidate build.json.
"""
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
PROFILE_IDENTITY = {"bytes":12224,"sha256":"34c980643aecd4181bc9ab025be435bb12891010b16186f778e284a69b55502d"}
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size",
               "st_mtime_ns", "st_ctime_ns", "st_nlink")
CONTEXT_FIELDS = {"schema", "profile", "repository", "baseline", "upstream",
                  "build_root", "side", "python"}
CONTEXT_SCHEMA = "heptatorch.original35.candidate-context.v1"
ADMISSION_SCHEMA = "heptatorch.original35.candidate-build-admission.v1"


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def json_import_abi(imports):
    """Convert only the fixed parser's three bytes-tuples to the published JSON ABI."""
    need(type(imports) is dict, "complete parsed import mapping")
    result = {}
    for name, signature in imports.items():
        need(type(name) is str and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name),
             "complete import name")
        need(type(signature) is tuple and len(signature) == 3
             and all(type(part) is tuple for part in signature),
             "exact parameter/result/effect tuple ABI")
        converted = []
        for part in signature:
            words = []
            for token in part:
                need(type(token) is bytes, "original parser ABI token is bytes")
                word = token.decode("ascii", "strict")
                need(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", word),
                     "original ABI token is one complete ASCII name")
                words.append(word)
            converted.append(words)
        result[name] = converted
    return result


def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key: " + key)
            result[key] = value
        return result

    def constant(value):
        raise ValueError("non-finite JSON: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def relative(root, name):
    need(isinstance(name, str) and name and "\\" not in name, "relative input path")
    path = PurePosixPath(name)
    need(not path.is_absolute() and ".." not in path.parts and "." not in path.parts
         and str(path) == name, "canonical relative input path")
    return Path(root).joinpath(*path.parts)


def absolute(value, directory=False):
    need(isinstance(value, str) and value and Path(value).is_absolute(), "explicit absolute path")
    path = Path(value)
    need(path.resolve(strict=True) == path, "canonical existing physical path: " + value)
    need(path.is_dir() if directory else path.is_file(), "physical path kind: " + value)
    return path


def physical_read(path, expected=None, maximum=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path,
         "canonical physical file: " + str(path))
    before = path.lstat()
    state = lambda info: {name: getattr(info, name) for name in STAT_FIELDS}
    need(stat.S_ISREG(before.st_mode), "regular file: " + str(path))
    need(maximum is None or before.st_size <= maximum, "complete file exceeds original limit")
    if expected is not None:
        need(set(expected) == {"bytes", "sha256"} and type(expected["bytes"]) is int
             and expected["bytes"] >= 0 and re.fullmatch(r"[0-9a-f]{64}", expected["sha256"])
             and before.st_size == expected["bytes"], "whole expected input identity")
    with path.open("rb") as stream:
        need(state(os.fstat(stream.fileno())) == state(before), "same opened physical file")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    need(state(before) == state(after) == state(path.lstat())
         and len(raw) == before.st_size, "input changed during complete read")
    fact = {"identity": identity(raw), "stat": state(before)}
    if expected is not None:
        need(fact["identity"] == expected, "whole input identity: " + str(path))
    return raw, fact


def load_module(path, raw, name):
    """Normal isolated module loading; no canonical profile or imported test is patched."""
    need(name not in sys.modules, "candidate module name is already in use")
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    finally:
        need(sys.modules.get(name) is result, "candidate module registration changed")
        del sys.modules[name]
    return result


class Candidate:
    def __init__(self, context, bind):
        need(__debug__ and not sys.flags.optimize, "all original assertions remain enabled")
        need(type(context) is dict and set(context) == CONTEXT_FIELDS
             and context["schema"] == CONTEXT_SCHEMA
             and context["profile"] == "main3908" and context["side"] in ("a", "b"),
             "explicit fixed main3908 candidate context")
        self.context = decode(canonical(context))
        self.external_bind = bind
        self.records = {}
        self.proof = None
        self.repository = absolute(context["repository"], True)
        self.baseline = absolute(context["baseline"], True)
        self.upstream = absolute(context["upstream"], True)
        self.root = absolute(context["build_root"], True)
        self.python = Path(context["python"])
        need(self.python.is_absolute() and self.python.is_file(), "explicit actual interpreter path")
        self.side = context["side"]
        self.build = self.root / "cold" / self.side / "native"
        self.source_root = self.root / "cold" / self.side / "source"
        need(self.build.resolve(strict=True) == self.build and self.build.is_dir()
             and self.source_root.resolve(strict=True) == self.source_root
             and self.source_root.is_dir(), "same original cold workspace paths")
        self.read(Path(__file__).resolve())
        self.read(self.python.resolve(strict=True))
        self.profile_document = decode(self.read(HERE / "profile.json", PROFILE_IDENTITY))
        need(self.profile_document["schema"] == "heptatorch.original35.candidate-build-profile.v1"
             and self.profile_document["name"] == context["profile"]
             and self.profile_document["canonical_default_changed"] is False
             and self.profile_document["candidate_admission_only"] is True,
             "complete fixed candidate provider profile")
        self.profile = self.profile_document["candidate"]
        need(self.profile["name"] == "main3908" and self.profile["functions"] == 3908
             and self.profile["units"] == 64
             and self.profile["source"] == {
                 "bytes": 12839315,
                 "sha256": "b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"}
             and self.profile["native"] == {
                 "bytes": 14401536,
                 "sha256": "29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166"}
             and self.profile["relocation_expectation"] == {
                 "all_source_calls": 43583, "external_calls": 32732, "strict_limit": 32768},
             "original3908 source/image/64 units; another candidate requires another explicit profile")
        self.public = self.module(self.profile_document["public_provider"], "candidate3908_public_cli")
        catalog_raw = self.fixed(self.profile_document["public_catalog"])
        catalog = decode(catalog_raw)
        need(self.public.CATALOG_IDENTITY == identity(catalog_raw)
             and catalog["schema"] == "heptatorch.public-current-native.profiles.v1"
             and catalog["default_profile"] is None
             and catalog["profiles"]["main3908"] == self.profile,
             "entire original public profile, with no default replacement")
        for name, expected in self.profile["fixed_controller_inputs"].items():
            self.read(relative(self.repository, name), expected)
        self.contract = decode(self.fixed(self.profile_document["candidate_contract"]))
        need(self.contract["native_execution_enabled"] is True
             and self.contract["candidate"] == self.profile["source"]
             and self.contract["functions"] == 3908 and self.contract["units"] == 64
             and self.contract["cold_builds"] == 2
             and self.contract["expected_application_compiler_linker_children"] == 130
             and self.contract["limits"] == self.profile["limits"],
             "complete actual activated original3908 native contract")
        self.plan = self.public.Plan(self.profile, self.repository, self.baseline,
                                     self.upstream, self.root, self.python)

    def read(self, path, expected=None, maximum=None):
        path = Path(path)
        raw, fact = physical_read(path, expected, maximum)
        other = self.external_bind(path, None if expected is None else expected["sha256"])
        need(type(other) is bytes and other == raw, "complete caller custody binding")
        key = str(path)
        need(key not in self.records or self.records[key] == fact,
             "previous complete physical input changed: " + key)
        self.records[key] = fact
        return raw

    def bind(self, path, expected=None):
        """Original check_sources callback takes the original optional SHA string."""
        raw = self.read(path)
        need(expected is None or identity(raw)["sha256"] == expected, "original source bind SHA")
        return raw

    def fixed(self, row):
        need(set(row) == {"path", "blob_sha", "bytes", "sha256"}
             and re.fullmatch(r"[0-9a-f]{40}", row["blob_sha"]), "complete immutable source locator")
        return self.read(relative(self.repository, row["path"]),
                         {"bytes": row["bytes"], "sha256": row["sha256"]})

    def module(self, row, name):
        raw = self.fixed(row)
        path = relative(self.repository, row["path"])
        result = load_module(path, raw, name)
        need(self.fixed(row) == raw, "complete source unchanged during module load")
        return result

    def recheck(self):
        for name, before in tuple(self.records.items()):
            raw, fact = physical_read(Path(name), before["identity"])
            need(fact == before and self.external_bind(Path(name), before["identity"]["sha256"]) == raw,
                 "complete candidate input changed after admission: " + name)

    def admit_build(self, directory, expected=None):
        directory = Path(directory)
        need(directory == self.build and directory.resolve(strict=True) == directory,
             "selected original cold side; no relocated or synthetic build envelope")
        if expected is not None:
            need(type(expected) is str and re.fullmatch(r"[0-9a-f]{64}", expected),
                 "whole actual build report SHA")
        # The original public verifier checks all eight phases, both full cold
        # populations, distinct files, actual ELF audit and original machine stack.
        public_proof = self.public.verify_completed(self.plan)
        need(public_proof["profile"] == "main3908"
             and public_proof["source"] == self.profile["source"]
             and public_proof["native"] == self.profile["native"]
             and public_proof["whole_cold_products_compared"] == 132
             and public_proof["fresh_runtime_children"] == 130
             and public_proof["fresh_linker_children"] == 8
             and public_proof["actual_ELF_relocation_rows_per_cold"] == 32732
             and public_proof["original_strict_global_relocation_limit"] == 32768
             and public_proof["all_source_call_sites"] == 43583
             and public_proof["runtime_qualified"] is False,
             "complete unchanged original public build readback")
        public_raw = self.read(self.root / "public-cli.json")
        public_record = decode(public_raw)
        need(public_record["schema"] == "heptatorch.public-current-native.result.v1"
             and public_record["exit_status"] == 0
             and len(public_record["phases"]) == len(self.public.PHASES)
             and [row["phase"] for row in public_record["phases"]] == list(self.public.PHASES)
             and all(row["status"] == "PASS" and row["exit_status"] == 0
                     and row["returncode"] == 0 and row["argv"] == self.plan.command(row["phase"])
                     and row["cwd"] == str(self.baseline) for row in public_record["phases"])
             and all(key in public_record and canonical(public_record[key]) == canonical(value)
                     for key, value in public_proof.items()),
             "entire actual public record with exact JSON representation at its disk boundary")
        registry_raw = self.read(self.root / "run.json")
        registry = decode(registry_raw)
        for phase in registry["phases"]:
            self.read(relative(self.root, phase["report_path"]), phase["complete_producer_report"])
        cold_raw = self.read(self.root / "cold/result.json")
        cold = decode(cold_raw)
        build_raw = self.read(directory / "build.json", cold["original_build_reports"][self.side])
        need(expected is None or identity(build_raw)["sha256"] == expected, "same actual build report")
        built = decode(build_raw)
        need(built["schema"] == "heptatorch.complete-runtime-build.v1"
             and built["status"] == "PASS_NATIVE_BUILD_ONLY"
             and built["source_sha256"] == self.profile["source"]["sha256"]
             and built["native_sha256"] == self.profile["native"]["sha256"]
             and built["native_bytes"] == self.profile["native"]["bytes"]
             and built["objects_reused"] is False and built["all_inputs_unchanged"] is True
             and built["historical_runtime_executed"] is False
             and built["result_executable_executed"] is False
             and built["torch_executed"] is False and built["runtime_qualified"] is False
             and built["full_pytorch_rewrite_complete"] is False
             and built["link_exit"] == 0 and built["limits"] == self.contract["limits"]
             and built["compiler_sha256"] == self.contract["compiler"]["sha256"]
             and built["linker_sha256"] == self.contract["linker"]["sha256"],
             "untouched complete original candidate build and all original native scope predicates")
        plan_path = self.contract["source_plan_path"]
        plan_raw = self.read(relative(self.repository, plan_path), self.contract["repository_inputs"][plan_path])
        source_plan = decode(plan_raw)
        need(source_plan["source"] == self.profile["source"]
             and source_plan["units_planned"] == len(source_plan["unit_roster"]) == 64
             and source_plan["total_native_defined_functions"] == 3936
             and source_plan["total_call_sites"] == 43583
             and source_plan["predicted_external_call_sites"] == 32732,
             "fixed complete64 source plan")
        manifest_raw = self.read(self.source_root / "manifest.json", source_plan["manifest_identity"])
        need(type(source_plan["manifest_raw"]) is str
             and source_plan["manifest_raw"].encode("ascii", "strict") == manifest_raw
             and decode(manifest_raw) == source_plan["manifest"]
             and self.read(directory / "manifest.json", source_plan["manifest_identity"]) == manifest_raw
             and built["manifest_sha256"] == identity(manifest_raw)["sha256"],
             "whole actual source/native manifests equal the published complete plan")
        builder = self.module(self.profile_document["candidate_source_builder"], "candidate3908_source_builder")
        inspector = self.module(self.profile_document["original_stack_inspector"], "candidate3908_stack_inspector")
        relocations = self.module(self.profile_document["candidate_relocation_reader"], "candidate3908_relocations")
        cold_reader = self.module(self.profile_document["candidate_cold_reader"], "candidate3908_cold_arguments")
        need(builder.COMPILER == self.contract["compiler"]["sha256"]
             and builder.SUPPORT["owners"] == self.contract["Owner_source"]["sha256"]
             and builder.SUPPORT["rng03"] == self.contract["RNG_source"]["sha256"]
             and builder.LIMITS == self.contract["source_partition_limits"]
             and built["stack_inspector_sha256"] == builder.INSPECTOR
             and builder.INSPECTOR == self.profile_document["original_stack_inspector"]["sha256"],
             "unchanged original source limits and independently fixed current support/stack source")
        source, units, summary = builder.check_sources(source_plan["manifest"], self.source_root, self.bind)
        need(identity(source) == self.profile["source"]
             and self.read(directory / "runtime.hepta", self.profile["source"]) == source
             and self.read(self.root / "admission/complete-source/composed.hepta", self.profile["source"]) == source
             and all(canonical(built[key]) == canonical(value) for key, value in summary.items())
             and summary["functions"] == summary["complete_core_bodies_matched"] == 3908
             and summary["units_planned"] == len(units) == 64,
             "all current core bodies, ABIs, unit dependencies and actual build summaries")
        cold_reader.check_native_arguments(directory, built, self.contract)
        recorded_raw = self.read(directory / "complete-recorded-image16-builder.py",
                                 self.contract["recorded_builder"])
        need(built["actual_process_recording_derivation"]["current"] == identity(recorded_raw)
             and built["actual_process_recording_derivation"]["complete_original_source_inverse"] is True
             and built["actual_process_recording_derivation"]["all_original_native_acceptance_predicates_preserved"] is True,
             "complete actual builder derivation is retained, without inventing an800 build")
        for tool, expected_tool in (("stack-module-compiler", self.contract["compiler"]),
                                    ("stack-linker-session", self.contract["linker"])):
            self.read(directory / "toolchain" / tool, expected_tool)
        processes = built["processes"]
        need(len(built["units"]) == len(units) and len(processes) == len(units) + 1
             and [row["name"] for row in processes] == [entry["name"] for entry, unused, parsed in units] + ["link"],
             "every original compile and link process in exact order")
        audit_raw = self.read(directory / "relocation-audit.json",
                              cold["complete_actual_ELF_and_stack_audits"][self.side]["report"])
        audit = decode(audit_raw)
        need(len(audit["complete_objects"]) == len(units), "complete original audited objects")
        metrics = {row["name"]: row for row in source_plan["complete_unit_call_metrics"]}
        need(len(metrics) == len(units), "complete distinct source call metrics")
        objects, inspected, unit_proofs = [], [], []
        all_calls = external_calls = 0
        for ordinal, ((entry, unit_raw, parsed), actual, process, planned, old_audit) in enumerate(
                zip(units, built["units"], processes[:-1], source_plan["unit_roster"], audit["complete_objects"])):
            name = entry["name"]
            need(name == actual["name"] == process["name"] == planned["name"] == old_audit["name"]
                 and identity(unit_raw) == planned["source"]
                 and actual["source_sha256"] == entry["sha256"] == identity(unit_raw)["sha256"]
                 and actual["compiler_exit"] == 0 and actual["compiler_stderr_bytes"] == 0
                 and all(actual[key] == parsed[key] == planned[key] for key in ("functions", "blocks", "instructions"))
                 and canonical(json_import_abi(parsed["imports"])) == canonical(planned["imports"])
                 and len(parsed["signatures"]) == planned["signatures"]
                 and list(parsed["definitions"]) == planned["complete_defined_function_order"]
                 and parsed["exports"] == planned["exports"],
                 "entire published unit ABI/source and actual compile record")
            need(self.read(directory / (name + ".hepta"), planned["source"]) == unit_raw,
                 "exact source compiled into the actual object")
            obj = self.read(directory / (name + ".o"),
                            {"bytes": actual["object_bytes"], "sha256": actual["object_sha256"]},
                            self.contract["limits"]["object_bytes"])
            need(obj[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<HH", obj, 16) == (1, 62),
                 "original complete x86-64 relocatable object")
            if "expected_object_sha256" in entry:
                need(identity(obj)["sha256"] == entry["expected_object_sha256"], "optional original fixed object")
            need(process["input_sha256"] == identity(unit_raw)["sha256"]
                 and process["input_bytes"] == len(unit_raw)
                 and process["stdout_sha256"] == identity(obj)["sha256"]
                 and process["stdout_bytes"] == len(obj)
                 and self.read(directory / (name + ".stderr")) == b"",
                 "whole original compiler input/stdout/stderr")
            expected_calls = collections.Counter()
            calls = 0
            for body in parsed["definitions"].values():
                for target_raw in builder.CALL.findall(body):
                    target = target_raw.decode("ascii")
                    calls += 1
                    if target in parsed["imports"]:
                        expected_calls[target] += 1
                    else:
                        need(target in parsed["definitions"], "every locally resolved source call")
            need(calls == metrics[name]["all_call_sites"]
                 and sum(expected_calls.values()) == metrics[name]["predicted_external_call_sites"],
                 "every source call occurrence, including repeats")
            actual_elf = relocations.audit_object(obj, parsed, expected_calls)
            view = inspector.inspect(unit_raw, obj)
            need(canonical(actual_elf) == canonical(old_audit["complete_ELF_relocations"])
                 and canonical(view) == canonical(old_audit["complete_original_machine_frame_inspection"]),
                 "independent full ELF rows and machine-frame decode equal the original audit")
            all_calls += calls
            external_calls += actual_elf["actual_relocation_count"]
            inspected.append(view)
            objects.append(obj)
            unit_proofs.append({"ordinal": ordinal, "name": name, "source": identity(unit_raw),
                                "object": identity(obj), "calls": calls,
                                "external_calls": actual_elf["actual_relocation_count"],
                                "complete_original_ELF_and_stack_recomputed": True})
        need(all_calls == 43583 and external_calls == 32732 < 32768,
             "unchanged strict original global relocation gate")
        stack = inspector.longest(inspected)
        need(canonical({key: value for key, value in stack.items() if key != "per_function_path_bytes"})
             == canonical(built["stack"])
             and canonical(stack) == canonical(audit["complete_original_stack"])
             and stack["maximum_path_bytes"] <= self.contract["limits"]["stack_path_bytes"]
             and stack["required_stack_bytes"] <= self.contract["limits"]["stack_bytes"]
             and stack["reserved_helper_and_startup_bytes"] == self.contract["limits"]["stack_reserve_bytes"],
             "entire recomputed original stack path and exact reserve limits")
        for process in processes:
            link = process["name"] == "link"
            tool = directory / "toolchain" / ("stack-linker-session" if link else "stack-module-compiler")
            need(process["started"] is True and process["exit_code"] == 0
                 and process["stdout_EOF"] is True and process["stderr_EOF"] is True
                 and process["stderr_bytes"] == 0 and process["stderr_sha256"] == identity(b"")["sha256"]
                 and not process.get("timed_out") and not process.get("forced_cleanup")
                 and not process.get("execution_error") and not process.get("error")
                 and not process.get("cleanup_errors") and not process.get("running_descendants_after_cleanup")
                 and process["argv"] == [str(tool)] and process["cwd"] == str(directory)
                 and process["environment"] == {"PATH": ""} and process["timeout_seconds"] == 120
                 and process["tool_identity"] == self.contract["linker" if link else "compiler"],
                 "all original process/EOF/cleanup/argv/cwd/environment/timeout predicates")
        request = b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"
        request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
        need(len(request) <= self.contract["limits"]["link_bytes"]
             and self.read(directory / "link.request.bin", identity(request),
                           self.contract["limits"]["link_bytes"]) == request,
             "entire original ordered linker request and original candidate linker input bound")
        image = self.read(directory / "heptatorch", self.profile["native"],
                          self.contract["limits"]["image_bytes"])
        link = processes[-1]
        need(built["native_basename"] == "heptatorch" and image[:6] == b"\x7fELF\x02\x01"
             and struct.unpack_from("<HH", image, 16) == (2, 62)
             and link["input_sha256"] == identity(request)["sha256"]
             and link["input_bytes"] == len(request)
             and link["stdout_sha256"] == identity(image)["sha256"] and link["stdout_bytes"] == len(image)
             and self.read(directory / "link.stderr") == b"",
             "whole original executable, linker I/O and image bound")
        # Re-reading uses the physical originals. No image or object is written,
        # relocated, compiled, executed, substituted or copied by this provider.
        self.recheck()
        need(self.read(directory / "build.json", identity(build_raw)) == build_raw,
             "the returned build remains the entire original raw report")
        self.proof = {
            "schema": ADMISSION_SCHEMA,
            "status": "PASS_CANDIDATE_BUILD_IDENTITY_ONLY",
            "profile": self.profile["name"], "side": self.side,
            "source": self.profile["source"], "native": self.profile["native"],
            "actual_build": {"path": str(directory / "build.json"), **identity(build_raw)},
            "manifest": identity(manifest_raw), "source_plan": identity(plan_raw),
            "original_public_report": identity(public_raw), "original_registry": identity(registry_raw),
            "original_cold_report": identity(cold_raw), "original_relocation_audit": identity(audit_raw),
            "functions": 3908, "units": 64, "original_compile_link_processes": 65,
            "whole_cold_products_compared": 132, "fresh_runtime_children": 130,
            "fresh_linker_children": 8, "actual_all_call_sites": all_calls,
            "actual_external_call_sites": external_calls, "strict_global_limit": 32768,
            "complete_original_public_build_readback": public_proof,
            "complete_unit_checks": unit_proofs, "complete_original_stack": stack,
            "original_source_partition_limits": builder.LIMITS,
            "original_candidate_native_limits": self.contract["limits"],
            "returned_original_build_unmodified": True, "canonical800_build_envelope_created": False,
            "canonical_default_changed": False, "application_executed": False, "Torch_executed": False,
            "compiler_executed": False, "linker_executed": False, "runtime_qualified": False,
            "full_project_status": "HOLD", "checked_inputs": self.records,
        }
        return built


def from_context(path, bind):
    raw, unused = physical_read(Path(path))
    need(bind(Path(path), identity(raw)["sha256"]) == raw, "whole explicit candidate context")
    candidate = Candidate(decode(raw), bind)
    candidate.read(Path(path), identity(raw))
    return candidate


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--context", type=Path, required=True)
    parser.add_argument("--expected-build-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    need(args.context.is_absolute() and args.output.is_absolute(), "explicit absolute paths")
    need(not args.output.exists() and not args.output.is_symlink(), "fresh admission output")

    def bind(path, expected=None):
        raw, unused = physical_read(Path(path))
        need(expected is None or identity(raw)["sha256"] == expected, "caller input SHA")
        return raw

    result = {"schema": ADMISSION_SCHEMA, "status": "FAIL_CANDIDATE_BUILD_IDENTITY",
              "runtime_qualified": False, "application_executed": False, "Torch_executed": False,
              "compiler_executed": False, "linker_executed": False,
              "canonical_default_changed": False, "full_project_status": "HOLD"}
    candidate = None
    try:
        candidate = from_context(args.context, bind)
        need(not args.output.is_relative_to(candidate.root),
             "candidate admission output is separate from the original build workspace")
        candidate.admit_build(candidate.build, args.expected_build_sha256)
        need(identity(candidate.read(candidate.build / "build.json"))["sha256"]
             == candidate.proof["actual_build"]["sha256"], "whole original build remains unchanged")
        result = candidate.proof
    except Exception as error:
        result.update(error={"type": type(error).__name__, "message": str(error),
                             "traceback": traceback.format_exc()},
                      checked_inputs={} if candidate is None else candidate.records)
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with args.output.open("xb") as stream:
        stream.write(raw)
    need(physical_read(args.output, identity(raw))[0] == raw, "complete candidate admission report readback")
    print(json.dumps({"status": result["status"], "profile": result.get("profile"),
                      "side": result.get("side"), "runtime_qualified": False}))
    return 0 if result["status"] == "PASS_CANDIDATE_BUILD_IDENTITY_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
