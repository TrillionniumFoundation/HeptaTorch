#!/usr/bin/env python3
"""Build a fixed current HIA native runtime through its complete original controller."""
import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CATALOG_IDENTITY = {"bytes":58251,"sha256":"4e4e3c916fcb4ffa76b9650fb44d59b763244f349abf07b9e2f98f450baed5ac"}
PHASES = ("source", "linker-source", "toolchain", "streamed-a",
          "streamed-b", "linker-bind", "cold", "custody")
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns",
               "st_ctime_ns", "st_nlink")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def decode(raw):
    def pairs(values):
        out = {}
        for key, value in values:
            need(key not in out, "duplicate JSON key: " + key)
            out[key] = value
        return out
    def constant(value):
        raise ValueError("non-finite JSON value: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def read_file(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path,
         "canonical regular file required: " + str(path))
    def state(info):
        return tuple(getattr(info, key) for key in STAT_FIELDS)
    with path.open("rb") as stream:
        need(state(os.fstat(stream.fileno())) == state(before), "opened file changed")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    need(state(before) == state(after) == state(path.lstat())
         and len(raw) == before.st_size, "file changed while reading: " + str(path))
    if expected is not None:
        need(identity(raw) == expected, "whole file identity differs: " + str(path))
    return raw, {"identity": identity(raw), "physical": state(before)}


def relative(root, name):
    need(isinstance(name, str) and name and "\\" not in name, "relative file name")
    path = PurePosixPath(name)
    need(not path.is_absolute() and ".." not in path.parts
         and "." not in path.parts and str(path) == name, "canonical relative file name")
    return root.joinpath(*path.parts)


def catalog():
    raw, unused = read_file(HERE / "current-profiles.json", CATALOG_IDENTITY)
    value = decode(raw)
    need(value["schema"] == "heptatorch.public-current-native.profiles.v1"
         and value["default_profile"] is None and set(value["profiles"]) == {"main3777", "main3908", "main3908-exp"},
         "fixed explicit current runtime catalog")
    return value


def require_exp_activation(profile):
    """New Exp source never inherits an old source or image qualification."""
    if profile["name"] != "main3908-exp":
        return
    q = profile.get("source_preflight_actual_receipt")
    image = profile.get("native")
    need(profile.get("native_execution_enabled") is True
         and profile.get("old_image_qualification_transferred") is False
         and isinstance(image, dict) and set(image) == {"bytes", "sha256"}
         and type(image["bytes"]) is int and 0 < image["bytes"] <= profile["limits"]["image_bytes"]
         and isinstance(image["sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", image["sha256"])
         and isinstance(profile.get("native_evidence_publication"), str)
         and re.fullmatch(r"[0-9a-f]{40}", profile["native_evidence_publication"])
         and type(profile.get("native_evidence_run")) is int and profile["native_evidence_run"] > 0
         and type(profile.get("native_evidence_job")) is int and profile["native_evidence_job"] > 0
         and profile["native_evidence_run"] != 50545500536
         and isinstance(q, dict)
         and q.get("schema") == "heptatorch.main3908.exp.fixed-complete-actual-source-preflight-qualification.v1"
         and q.get("status") == "PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_EXP_SOURCE_REPORTS_ONLY"
         and q.get("source") == profile["source"]
         and q.get("actual_CPython_source_report_qualification") is True
         and q.get("complete_reports_independently_received") is True
         and q.get("old_image_qualification_transferred") is False
         and isinstance(q.get("publication"), str)
         and re.fullmatch(r"[0-9a-f]{40}", q["publication"])
         and isinstance(q.get("source_publication"), str)
         and re.fullmatch(r"[0-9a-f]{40}", q["source_publication"]),
         "new Exp runtime requires its complete actual source and independent native image qualification")


def parser():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--list", "--list-profiles", action="store_true", dest="list_profiles")
    p.add_argument("--profile", choices=("main3777", "main3908", "main3908-exp"))
    p.add_argument("--baseline-root", type=Path,
                   help="Complete original HeptaTorch baseline checkout.")
    p.add_argument("--upstream-root", type=Path,
                   help="Complete fixed Hepta compiler checkout.")
    p.add_argument("--output", type=Path, help="Fresh output directory.")
    p.add_argument("--repo-root", type=Path, help="Producer checkout; defaults to this checkout.")
    p.add_argument("--python", type=Path, help="CPython 3.12 interpreter; symlink spelling retained.")
    p.add_argument("--dry-run", action="store_true",
                   help="Print all eight commands without reading build inputs or creating output.")
    return p


def absolute(path, caller):
    path = Path(path).expanduser()
    return Path(os.path.abspath(path if path.is_absolute() else caller / path))


@dataclass(frozen=True)
class Plan:
    profile: dict
    repository: Path
    baseline: Path
    upstream: Path
    output: Path
    python: Path

    def command(self, phase):
        need(phase in PHASES, "known original phase")
        return [str(self.python), "-I", "-S", "-B",
                str(relative(self.repository, self.profile["controller"])),
                "--phase", phase, "--root", str(self.output),
                "--base", str(self.baseline), "--upstream", str(self.upstream)]

    def describe(self):
        return {
            "schema": "heptatorch.public-current-native.plan.v1",
            "status": "PLAN_ONLY", "profile": self.profile["name"],
            "functions": self.profile["functions"], "units": self.profile["units"],
            "source": self.profile["source"], "recorded_native": self.profile["native"],
            "baseline_reference": self.profile["baseline_commit"],
            "upstream_reference": self.profile["upstream_commit"],
            "repository": str(self.repository), "baseline": str(self.baseline),
            "upstream": str(self.upstream), "output": str(self.output),
            "cwd": str(self.baseline),
            "commands": [{"phase": phase, "argv": self.command(phase),
                          "always_after_attempt": phase == "custody"} for phase in PHASES],
            "source_path": str(self.output / "admission/complete-source/composed.hepta"),
            "executables": [str(self.output / "cold" / side / "native/heptatorch")
                            for side in ("a", "b")],
            "original_run_record": str(self.output / "run.json"),
            "launcher_record": str(self.output / "public-cli.json"),
            "input_bytes_verified": False, "builder_executed": False,
            "runtime_qualified": False, "canonical_default_changed": False,
        }


def make_plan(args, profiles, caller=None):
    caller = Path.cwd() if caller is None else Path(caller)
    need(args.profile in profiles, "select an explicit --profile")
    for name in ("baseline_root", "upstream_root", "output"):
        need(getattr(args, name) is not None, "--" + name.replace("_", "-") + " is required")
    profile = profiles[args.profile]
    need(tuple(row["name"] for row in profile["phases"]) == PHASES,
         "complete original phase order")
    return Plan(profile, absolute(args.repo_root or ROOT, caller),
                absolute(args.baseline_root, caller), absolute(args.upstream_root, caller),
                absolute(args.output, caller), absolute(args.python or sys.executable, caller))


def check_inputs(plan):
    require_exp_activation(plan.profile)
    for path in (plan.repository, plan.baseline, plan.upstream):
        need(path.is_dir() and path.resolve(strict=True) == path,
             "canonical existing source checkout required: " + str(path))
    need(not plan.output.exists() and not plan.output.is_symlink()
         and plan.output.resolve(strict=False) == plan.output,
         "fresh canonical output path required")
    need(plan.python.is_file() and os.access(plan.python, os.X_OK),
         "executable CPython interpreter required")
    snapshots = {}
    for name, expected in plan.profile["fixed_controller_inputs"].items():
        raw, physical = read_file(relative(plan.repository, name), expected)
        snapshots[name] = physical
    contract = decode(read_file(relative(plan.repository, plan.profile["contract"]))[0])
    need(contract["native_execution_enabled"] is True
         and contract["candidate"] == plan.profile["source"]
         and contract["functions"] == plan.profile["functions"]
         and contract["units"] == plan.profile["units"]
         and contract["cold_builds"] == 2
         and contract["expected_application_compiler_linker_children"] == 2 * (plan.profile["units"] + 1)
         and contract["limits"] == plan.profile["limits"]
         and contract["outer_phase_timeout_seconds"] == 1800
         and contract["original_toolchain_phase_timeout_seconds"] == 600
         and contract["native_tool_timeout_seconds"] == 120,
         "exact activated controller and unchanged original limits")
    return snapshots


def check_unchanged(plan, snapshots):
    for name, before in snapshots.items():
        unused, after = read_file(relative(plan.repository, name),
                                 plan.profile["fixed_controller_inputs"][name])
        need(after == before, "controller input changed during build: " + name)


def exit_status(returncode):
    return returncode if returncode >= 0 else 128 - returncode


def run_phases(plan, runner=None):
    runner = subprocess.run if runner is None else runner
    rows, primary = [], 0
    for phase in PHASES:
        if phase == "custody":
            if not plan.output.is_dir():
                rows.append({"phase": phase, "status": "NOT_ATTEMPTED",
                             "reason": "original controller created no output"})
                continue
        elif primary:
            rows.append({"phase": phase, "status": "NOT_ATTEMPTED",
                         "reason": "an earlier original phase failed"})
            continue
        argv = plan.command(phase)
        row = {"phase": phase, "argv": argv, "cwd": str(plan.baseline)}
        try:
            completed = runner(argv, cwd=plan.baseline, stdin=subprocess.DEVNULL, check=False)
            code = exit_status(completed.returncode)
            row.update(returncode=completed.returncode, exit_status=code,
                       status="PASS" if code == 0 else "FAIL")
        except KeyboardInterrupt:
            code = 130
            row.update(status="INTERRUPTED", exit_status=code)
        except OSError as error:
            code = 1
            row.update(status="COULD_NOT_START", exit_status=code,
                       error={"type": type(error).__name__, "message": str(error)})
        rows.append(row)
        if code and not primary:
            primary = code
    return primary, rows


def verify_relocations(plan, cold, builds):
    """Reread the whole original actual3908 audit through its unchanged fixed reader."""
    p = plan.profile
    if "relocation_reader" not in p:
        return {}
    expectation = p["relocation_expectation"]
    contract_path = relative(plan.repository, p["contract"])
    contract_raw, contract_fact = read_file(contract_path, p["fixed_controller_inputs"][p["contract"]])
    contract = decode(contract_raw)
    need(contract["original_global_source_prediction"] == {
             "accepted": True, "external_calls": expectation["external_calls"],
             "predicate": "external_calls < 32768", "threshold": expectation["strict_limit"]}
         and cold["predicted_external_source_calls"] == expectation["external_calls"]
         and cold["actual_ELF_relocation_rows_independently_counted_here"] is True
         and cold["actual_ELF_relocation_rows_per_cold"] == expectation["external_calls"]
         and cold["unchanged_strict_global_relocation_limit"] == expectation["strict_limit"]
         and cold["parent_original_global_source_prediction_accepted"]
         is p.get("parent_original_global_source_prediction_accepted", False)
         and (p["name"] != "main3908-exp" or
              (contract["parent_original_global_source_prediction"]["accepted"] is True
               and contract["parent_original_global_source_prediction"]["external_calls"] == 32732
               and contract["historical3884_original_global_source_prediction"]["accepted"] is False
               and cold["historical3884_original_global_source_prediction_accepted"] is False)),
         "original strict actual relocation admission and unchanged parent conclusion")
    source_path = relative(plan.repository, contract["source_plan_path"])
    source_raw, source_fact = read_file(source_path, contract["repository_inputs"][contract["source_plan_path"]])
    source_plan = decode(source_raw)
    reader_path = relative(plan.repository, p["relocation_reader"])
    reader_raw, reader_fact = read_file(reader_path, p["fixed_controller_inputs"][p["relocation_reader"]])
    reader = types.ModuleType("heptatorch_current_fixed_relocation_reader")
    reader.__file__ = str(reader_path)
    exec(compile(reader_raw, str(reader_path), "exec", dont_inherit=True, optimize=0), reader.__dict__)
    audits = {}
    for side in ("a", "b"):
        audits[side] = reader.readback(plan.output / "cold" / side / "native",
            contract, source_plan, builds[side], cold["complete_actual_ELF_and_stack_audits"][side])
        need(audits[side]["status"] == "PASS_COMPLETE_ACTUAL_ELF_ROWS_AND_ORIGINAL_MACHINE_STACK"
             and audits[side]["actual_ELF_relocation_rows"] == expectation["external_calls"]
             and audits[side]["all_source_calls"] == expectation["all_source_calls"]
             and audits[side]["strict_limit"] == expectation["strict_limit"]
             and audits[side]["actual_ELF_relocation_rows"] < audits[side]["strict_limit"],
             "complete original actual relocation row population under the same strict limit")
    for key in ("original_machine_stack", "complete_forwarder_frame_records"):
        need(audits["a"][key] == audits["b"][key], "both original complete cold audits: " + key)
    for path, original, fact in ((contract_path, contract_raw, contract_fact),
                                 (source_path, source_raw, source_fact),
                                 (reader_path, reader_raw, reader_fact)):
        need(read_file(path, fact["identity"]) == (original, fact),
             "whole fixed relocation reader inputs unchanged: " + str(path))
    return {"actual_ELF_relocation_rows_per_cold": expectation["external_calls"],
            "original_strict_global_relocation_limit": expectation["strict_limit"],
            "all_source_call_sites": expectation["all_source_calls"],
            "complete_original_relocation_readbacks": audits}


def verify_completed(plan):
    p, root = plan.profile, plan.output
    require_exp_activation(p)
    registry = decode(read_file(root / "run.json")[0])
    need(registry["schema"] == p["run_schema"] and registry["status"] == p["run_status"]
         and registry["source"] == p["source"] and registry["failed_phases"] == []
         and registry["runtime_qualified"] is False
         and registry["full_pytorch_rewrite_complete"] is False
         and registry["application_executed"] is False and registry["Torch_executed"] is False,
         "complete original build-only conclusion")
    rows = registry["phases"]
    need([row["phase"] for row in rows] == list(PHASES), "all eight actual phase records")
    for row, expected in zip(rows, p["phases"]):
        need(row["status"] == "PASS" and row["report_path"] == expected["path"]
             and row["producer_status"] == expected["status"]
             and row["all_fixed_inputs_unchanged"] is True,
             "successful original phase: " + expected["name"])
        raw, unused = read_file(relative(root, row["report_path"]), row["complete_producer_report"])
        need(decode(raw)["status"] == expected["status"], "whole original phase report")
    cold = decode(read_file(root / "cold/result.json")[0])
    units = p["units"]
    need(cold["native"] == p["native"] and cold["source"] == p["source"]
         and cold["functions"] == p["functions"] and cold["units_per_cold"] == units
         and cold["independently_produced_objects"] == 2 * units
         and cold["application_compiler_linker_children"] == 2 * (units + 1)
         and cold["separately_recorded_fresh_linker_children"] == 8
         and cold["original_global_source_prediction_accepted"]
         is p.get("original_global_source_prediction_accepted", False)
         and cold["application_executed"] is False and cold["Torch_executed"] is False
         and cold["runtime_qualified"] is False,
         "complete original current native build population")
    read_file(root / "admission/complete-source/composed.hepta", p["source"])
    builds = {}
    for side in ("a", "b"):
        raw, unused = read_file(root / "cold" / side / "native/build.json",
                                cold["original_build_reports"][side])
        builds[side] = decode(raw)
        need(len(builds[side]["processes"]) == units + 1
             and builds[side]["units_planned"] == units
             and builds[side]["complete_core_bodies_matched"] == p["functions"]
             and builds[side]["limits"] == p["limits"]
             and builds[side]["native_bytes"] == p["native"]["bytes"]
             and builds[side]["native_sha256"] == p["native"]["sha256"],
             "all native records, complete core, fixed image and original limits")
    fields = ("units", "source_sha256", "functions", "blocks", "instructions", "units_planned",
              "complete_core_bodies_matched", "global_exports", "module_dependencies", "limits",
              "native_sha256", "native_bytes", "stack", "linker_image16_derivation",
              "qualified_streamed_linker_derivation")
    for key in fields:
        need(builds["a"][key] == builds["b"][key], "unchanged double-cold field: " + key)
    names = [row["name"] for row in builds["a"]["units"]]
    need(len(names) == len(set(names)) == units
         and all(isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_-]+", name)
                 for name in names), "complete distinct native unit names")
    expected_names = ["heptatorch", "runtime.hepta", "manifest.json", "link.request.bin"]
    expected_names += [name + suffix for name in names for suffix in (".hepta", ".o")]
    products = cold["complete_compared_files"]
    need(len(products) == len(expected_names)
         and [row["path"] for row in products] == expected_names,
         "complete original cold product sequence")
    image_facts = {}
    for row in products:
        need(row["distinct_inodes"] is True, "original products have distinct physical files")
        a, af = read_file(relative(root / "cold/a/native", row["path"]), row["identity"])
        b, bf = read_file(relative(root / "cold/b/native", row["path"]), row["identity"])
        need(a == b and af["physical"][:2] != bf["physical"][:2],
             "complete equal cold products from distinct files: " + row["path"])
        if row["path"] == "heptatorch":
            need(identity(a) == p["native"] and a.startswith(b"\x7fELF")
                 and af["physical"][2] & 0o111 and bf["physical"][2] & 0o111,
                 "both complete recorded executable images")
            image_facts = {"a": af, "b": bf}
    relocation_result = verify_relocations(plan, cold, builds)
    return {
        **relocation_result,
        "status": p.get("public_build_status", "PASS_CURRENT3777_PUBLIC_DOUBLE_COLD_BUILD_ONLY"),
        "profile": p["name"], "source": p["source"], "native": p["native"],
        "units_per_cold": units, "fresh_runtime_children": 2 * (units + 1),
        "fresh_linker_children": 8, "whole_cold_products_compared": len(products),
        "executables": [str(root / "cold" / side / "native/heptatorch") for side in ("a", "b")],
        "image_physical_facts": image_facts,
        "runtime_qualified": False, "application_executed": False,
        "Torch_executed": False, "full_pytorch_rewrite_complete": False,
        "canonical_default_changed": False,
    }


def write_result(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)


def execute(plan, snapshots, runner=None, verifier=None):
    verifier = verify_completed if verifier is None else verifier
    code, rows = run_phases(plan, runner)
    result = {"schema": "heptatorch.public-current-native.result.v1",
              "status": "FAIL_ORIGINAL_CURRENT_NATIVE_BUILD", "profile": plan.profile["name"],
              "phases": rows, "exit_status": code, "output": str(plan.output),
              "runtime_qualified": False, "canonical_default_changed": False}
    try:
        check_unchanged(plan, snapshots)
        if code == 0:
            result.update(verifier(plan))
    except (OSError, ValueError, KeyError, TypeError) as error:
        if code == 0:
            code = 1
        result.update(status="FAIL_CURRENT_NATIVE_RESULT_READBACK", exit_status=code,
                      error={"type": type(error).__name__, "message": str(error)})
    result["exit_status"] = code
    if plan.output.is_dir():
        write_result(plan.output / "public-cli.json", result)
    return code, result


def main(argv=None):
    p = parser()
    args = p.parse_args(argv)
    try:
        values = catalog()
        if args.list_profiles:
            flags = (args.profile, args.baseline_root, args.upstream_root, args.output,
                     args.repo_root, args.python, args.dry_run)
            need(not any(value is not None and value is not False for value in flags),
                 "--list cannot be combined with build arguments")
            print(json.dumps(values, sort_keys=True, indent=2))
            return 0
        plan = make_plan(args, values["profiles"])
        if args.dry_run:
            print(json.dumps(plan.describe(), sort_keys=True, indent=2))
            return 0
        snapshots = check_inputs(plan)
    except (OSError, ValueError, KeyError, TypeError) as error:
        p.error(str(error))
    try:
        code, result = execute(plan, snapshots)
    except OSError as error:
        print("could not preserve public launcher result: " + str(error), file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
