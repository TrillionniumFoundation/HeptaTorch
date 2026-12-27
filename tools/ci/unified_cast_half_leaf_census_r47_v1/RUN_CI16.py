"""Run the unchanged fifteen-stage source CLI, then one bounded leaf-census increment.

This separate execution preserves the original CI15 program, workflow and all
fifteen stage budgets. It executes no compiler, linker, native image or Torch.
"""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time
import traceback
import types
import zlib

GROUPS = (("source82", "source82", 82), ("client14", "client14", 14),
          ("canonical_client14", "canonical-client14", 14))
COUNT_KEYS = ("functions", "blocks", "instructions", "external_calls", "unit_count")
SOURCE_ROOT = "tools/current_runtime/source/"
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
OWNER = SOURCE_ROOT + "units/alpha_f64_partition_r39_v1.hepta"
BUILDER = "tools/current_runtime/build.py"

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def ident(value):
    return {key: value[key] for key in ("bytes", "sha256")}

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON member")
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def absolute(value):
    return Path(os.path.abspath(os.fspath(value)))

def relative(name):
    need(type(name) is str, "relative name type")
    path = Path(name)
    need(bool(name) and not path.is_absolute() and ".." not in path.parts
         and "\\" not in name and path.as_posix() == name, "normalized relative path")
    return path

def no_links(path):
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
         "absolute non-symlink path")

def read(path, expected=None):
    path = Path(path)
    no_links(path)
    with path.open("rb") as source:
        before = os.fstat(source.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "regular single-link input")
        raw = source.read()
        after = os.fstat(source.fileno())
    current = path.lstat()
    need(all(getattr(before, field) == getattr(after, field) == getattr(current, field)
             for field in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete read")
    if expected is not None:
        need(pin(raw) == ident(expected), "whole file identity: " + str(path))
    return raw

def entry(path):
    return dict(path=str(path), **pin(read(path)))

def put(path, value):
    raw = value if isinstance(value, bytes) else encode(value)
    no_links(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as target:
        target.write(raw)
        target.flush()
        os.fsync(target.fileno())
    need(read(path) == raw, "complete output readback")
    return dict(path=str(path), **pin(raw))

def members(root):
    no_links(root)
    need(root.is_dir(), "member directory")
    result = set()
    for path in root.rglob("*"):
        no_links(path)
        mode = path.lstat().st_mode
        need(stat.S_ISDIR(mode) or stat.S_ISREG(mode), "ordinary member")
        if stat.S_ISREG(mode):
            result.add(path.relative_to(root).as_posix())
    return result

def capacity(root):
    value = os.statvfs(root)
    return dict(available_bytes=value.f_bavail * value.f_frsize,
                available_inodes=value.f_favail)

def module(name, body, path):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(body, str(path), "exec"), result.__dict__)
    return result

def verify_parent15(P, repo, out, cfg, previous, first13, identity, process):
    root = out / "ci15"
    report = parse(read(root / "FINAL_REPORT.json"))
    command = ["/usr/bin/python3", "-I", "-S", "-B",
               str(repo / relative(cfg["original_ci15"]["namespace"]) / "RUN_CI15.py"),
               "--repository", str(repo), "--output", str(root)]
    need(process["command"] == command and process["exit_code"] == 0
         and process["output_complete"]
         and report["status"] == cfg["original_ci15"]["expected_status"]
         and report["identity"] == identity, "actual complete unchanged CI15 execution")
    stages = report["stages"]
    names = [row["name"] for row in first13["stages"] + previous["stages"]]
    need(len(stages) == len(names) == 15
         and [row["name"] for row in stages] == names
         and all(row["status"] == "PASS" for row in stages),
         "all fifteen actual original stage results")
    original, binding = P.verify_parent13(
        repo, root, previous, first13, identity, report["original13"]["process"])
    need(binding == report["original13"] and original["stages"] == stages[:13],
         "whole original thirteen-stage result and receipt binding")
    parent_code = repo / relative(cfg["original_ci15"]["namespace"])
    for number, declaration in enumerate(previous["stages"]):
        row = stages[13 + number]
        argv = P.bind_arguments(declaration, repo, root)
        control = parse(P.local_pin(root, row["control"]))
        need(control["argv"] == argv and control["cwd"] == str(repo)
             and control["timeout_seconds"] == declaration["timeout_seconds"]
             and control["memory_max_bytes"] == declaration["memory_max_bytes"]
             and control["dependencies"] == declaration["dependencies"]
             and control["new_CI_execution"] is True
             and control["original_job_restarted"] is False,
             "unchanged leaf/capacity commands and limits")
        P.verify_receipt(row["receipt"], root, argv,
                         declaration["timeout_seconds"], declaration["memory_max_bytes"],
                         repo, identity)
        current = (P.verify_leaf(repo, root, previous) if number == 0
                   else P.verify_capacity_layer(repo, root, previous, parent_code))
        need(current == row["integration"], "complete prior source-layer proof replay")
    need(report["source_index"] == stages[-1]["integration"]["source_index"]
         and report["original_thirteen_stage_program_unmodified"] is True
         and report["all_original14_limits_unchanged"] is True
         and report["all_fixed_package_and_workflow_bytes_unchanged"] is True,
         "original full source endpoint and preservation")
    for name in ("compiler_executed", "linker_executed", "native_executed",
                 "Torch_executed", "historical_qualification_transferred",
                 "original_jobs_restarted"):
        need(report[name] is False, "parent source-only scope " + name)
    need(report["actual_cold"] is None and report["actual_native"] is None,
         "no parent native qualification")
    artifacts = P.verify_artifacts(root, report)
    return report, dict(report=entry(root / "FINAL_REPORT.json"), process=process,
                        artifacts=artifacts, original_stage_count=15,
                        original_program_unchanged=True, original_workflow_unchanged=True,
                        all_fifteen_original_receipts_reverified=True)

def verify_census(P, repo, out, cfg, package_files):
    package = repo / relative(cfg["census"]["namespace"])
    frozen_parent = parse(package_files["EXPECTED_PARENT_INDEX.json"])
    frozen_child = parse(package_files["EXPECTED_SOURCE_INDEX.json"])
    old_root, new_root = out / "ci15/capacity", out / "census"
    old, before, old_pin = P.profiles(old_root, frozen_parent, cfg["limits"])
    new, after, new_pin = P.profiles(new_root, frozen_child, cfg["limits"])
    report = parse(read(new_root / "REPORT.json"))
    handoff = parse(read(new_root / "HANDOFF.json"))
    expected_status = "PASS_TYPED_HALF_LEAF_ACCUMULATEGRAD_CENSUS_SOURCE_ONLY"
    need(new["parent_index"] == old_pin
         and report["status"] == handoff["status"] == expected_status
         and report["index"] == report["source_index"] == handoff["source_index"] == new_pin
         and report["parent_index"] == old_pin
         and report["assembly"] == handoff["assembly"] == str(new_root / "candidate"),
         "exact actual census endpoint and physical parent")
    need(report["complete82_forward_inverse"] is True
         and report["complete28_unchanged"] is True
         and report["all64_original14_passed"] is True
         and report["all_inputs_unchanged"] is True
         and report["original_source_model_unchanged"] is True
         and report["original_single_function_spec_unchanged"] is True,
         "all unchanged original source checks")
    for name in ("compiler_executed", "native_executed", "Torch_executed",
                 "old_native_qualification_transferred"):
        need(report[name] is False, "census source-only scope " + name)
    need(report["actual_cold"] is None and report["actual_native"] is None
         and handoff["actual_cold"] is None and handoff["actual_native"] is None
         and report["full_SOURCE_admission"] is None
         and handoff["full_SOURCE_admission"] is None, "no transferred native or full contract")
    need(report["counts_before"] == {k: old[k] for k in COUNT_KEYS}
         and report["counts_after"] == {k: new[k] for k in COUNT_KEYS}
         and report["limits"] == cfg["limits"]
         and new["functions"] == old["functions"] == 4453
         and new["blocks"] == old["blocks"] + 22
         and new["instructions"] == old["instructions"] + 244
         and new["external_calls"] == old["external_calls"] + 28
         and new["unit_count"] == old["unit_count"] == 64,
         "one fixed 244-instruction/22-block/28-call increment")
    spec = parse(package_files["SPEC.json"])
    need(P.local_pin(new_root, entry(new_root / "COMPLETE_FUNCTION_SPEC.json"))
         == package_files["SPEC.json"], "whole copied HIA spec")
    old_function, new_function = (spec["before"]["whole_utf8"].encode(),
                                  spec["after"]["whole_utf8"].encode())
    need(pin(old_function) == ident(spec["before"])
         and pin(new_function) == ident(spec["after"]),
         "whole HIA function endpoint identities")
    text = old_function.decode()
    for edit in spec["edits"]:
        need(text.count(edit["before"]) == 1, "unique forward HIA splice")
        text = text.replace(edit["before"], edit["after"], 1)
    need(text.encode() == new_function, "complete function forward")
    for edit in reversed(spec["edits"]):
        need(text.count(edit["after"]) == 1, "unique reverse HIA splice")
        text = text.replace(edit["after"], edit["before"], 1)
    need(text.encode() == old_function, "complete function inverse")
    changed = {name for name in before["source82"]
               if before["source82"][name] != after["source82"][name]}
    need(changed == {RUNTIME, MANIFEST, OWNER} == set(report["changed_files"])
         and report["changed_functions"] == [spec["function"]],
         "only the fixed single-function owner/runtime/manifest change")
    for name in (RUNTIME, OWNER):
        need(before["source82"][name].count(old_function) == 1
             and after["source82"][name].count(new_function) == 1
             and before["source82"][name].replace(old_function, new_function, 1)
                 == after["source82"][name]
             and after["source82"][name].replace(new_function, old_function, 1)
                 == before["source82"][name], "whole physical source bidirectional equality")
    before_functions = P.full_functions(before["source82"][RUNTIME])
    after_functions = P.full_functions(after["source82"][RUNTIME])
    need(set(before_functions) == set(after_functions)
         and before_functions[spec["function"]] == old_function
         and after_functions[spec["function"]] == new_function,
         "all4453 functions and exact target")
    for name, body in before_functions.items():
        need(after_functions[name] == (new_function if name == spec["function"] else body),
             "all other complete functions unchanged")
    inverse = P.packed_json(new_root, report["full_source_inverse"])
    need(report["inverse"] == handoff["full_source_inverse"] == report["full_source_inverse"]
         and inverse["schema"] == "r47.half-leaf-census.complete-source82-client28-inverse.v1"
         and inverse["before_index"] == old and inverse["after_index"] == new
         and inverse["whole_forward_inverse"] is True,
         "complete current index and inverse binding")
    for role, _, population in GROUPS:
        rows = inverse["groups"][role]
        need(len(rows) == population and set(rows) == set(before[role]) == set(after[role]),
             "all110 inverse membership")
        for name, row in rows.items():
            b, a = row["before_utf8"].encode(), row["after_utf8"].encode()
            need(b == before[role][name] and a == after[role][name]
                 and pin(b) == row["before"] and pin(a) == row["after"],
                 "full byte-level inverse member")
            if role != "source82" or name not in changed:
                need(b == a, "all unchanged clients and source files")
    Pinned = module("_ci16_original_runtime_parser", before["source82"][BUILDER],
                    old_root / "candidate/source82" / BUILDER)
    need(pin(before["source82"][BUILDER]) == cfg["builder"]
         and Pinned.LIMITS == cfg["limits"], "original18797 builder and all14 limits")
    old_parsed = Pinned.parse_source(before["source82"][RUNTIME])
    new_parsed = Pinned.parse_source(after["source82"][RUNTIME])
    need(old_parsed["signatures"] == new_parsed["signatures"]
         and len(old_parsed["definitions"]) == len(new_parsed["definitions"]) == 4453,
         "complete aggregate ABI unchanged")
    before_manifest, after_manifest = (parse(before["source82"][MANIFEST]),
                                       parse(after["source82"][MANIFEST]))
    projected = copy.deepcopy(before_manifest)
    projected["name"] = "current96_half_leaf_accumulategrad_census_r47_v1"
    projected["runtime"].update(sha256=pin(after["source82"][RUNTIME])["sha256"],
                               **{k: new_parsed[k] for k in ("functions", "blocks", "instructions")})
    projected.pop("expected_native_sha256", None)
    affected = []
    for row in projected["units"]:
        if SOURCE_ROOT + row["path"] == OWNER:
            row["sha256"] = pin(after["source82"][OWNER])["sha256"]
            row.pop("expected_object_sha256", None)
            affected.append(row["name"])
    need(projected == after_manifest and affected == ["alpha_f64_partition_r39_v1"],
         "exact manifest forward with only affected expected-object removal")
    units_proof = parse(P.local_pin(new_root, report["unit_proof"]))
    need(handoff["unit_proof"] == report["unit_proof"]
         and units_proof["limits"] == cfg["limits"]
         and len(units_proof["units"]) == len(after_manifest["units"]) == 64
         and units_proof["before"]["module_dependencies"]
             == units_proof["after"]["module_dependencies"],
         "all64 original ABI/DAG evidence")
    external_before = external_after = 0
    for be, ae, row in zip(before_manifest["units"], after_manifest["units"],
                           units_proof["units"]):
        need(be["name"] == ae["name"] == row["name"] and be["path"] == ae["path"],
             "original64 unit order")
        name = SOURCE_ROOT + be["path"]
        bb, ab = before["source82"][name], after["source82"][name]
        bp, ap = Pinned.parse_source(bb, unit=True), Pinned.parse_source(ab, unit=True)
        need(bp["signatures"] == ap["signatures"]
             and bp["imports"] == ap["imports"] and bp["exports"] == ap["exports"]
             and set(bp["definitions"]) == set(ap["definitions"]),
             "every real unit ABI/import/export preserved")
        need(row["before"] == pin(bb) and row["after"] == pin(ab)
             and row["functions"] == ap["functions"]
             and row["signatures"] == len(ap["signatures"])
             and row["blocks"] == ap["blocks"]
             and row["instructions"] == ap["instructions"]
             and row["imports_exports_ABIs_identical"] is True,
             "complete unit proof agrees with actual parsed unit")
        external_before += sum(target.decode() in bp["imports"]
                               for target in Pinned.CALL.findall(bb))
        external_after += sum(target.decode() in ap["imports"]
                              for target in Pinned.CALL.findall(ab))
        if name != OWNER:
            need(bb == ab, "other63 whole units unchanged")
    need((external_before, external_after) == (old["external_calls"], new["external_calls"]),
         "original definition of external-call counts")
    model_raw = P.local_pin(new_root, report["proof"])
    need(handoff["proof"] == report["proof"]
         and pin(model_raw) == cfg["recorded_model_proof"],
         "complete unchanged deterministic191-control model proof")
    model = parse(model_raw)
    need(model["status"] == "PASS_SOURCE_HIA_MODEL_AND_NEGATIVE_CONTROLS"
         and model["control_count"] == len(model["controls"]) == 191
         and model["negative_controls"] == sum(r["expected"] == 0 for r in model["controls"]) == 174
         and all(row["expected"] == row["actual"] for row in model["controls"])
         and model["old_actual_result"] == 0 and model["new_actual_descriptor_model_result"] == 1
         and model["original_census"] == cfg["census"]["files"]["ACTUAL_CASE397_CENSUS.json"]
         and model["model_clock_parameter_not_original_header"] is True
         and model["native_executed"] is False and model["compiler_executed"] is False
         and model["qualification"] is None, "unaltered bounded source-model contract")
    for name, row in model["executed_real_helper_bodies"].items():
        body = row["whole_utf8"].encode()
        need(body == before_functions[name] and pin(body) == ident(row),
             "executed model helper is the complete original HIA body")
    portable = module("_ci16_readonly_portable_projection", package_files["materialize.py"],
                      package / "materialize.py")
    relocation = parse(P.local_pin(new_root, report["portable_index_binding"]))
    need(handoff["portable_index_binding"] == report["portable_index_binding"]
         and relocation["actual_parent_index"] == old_pin
         and relocation["actual_parent_assembly"] == str(old_root / "candidate")
         and relocation["parent_projection"] ==
             portable.portable_index(old, frozen_parent, "capacity parent")
         and relocation["output_projection"] ==
             portable.portable_index(new, frozen_child, "recorded single-function result")
         and relocation["original_indexes_rewritten"] is False
         and relocation["all110_parent_bytes_read"] is True
         and relocation["all110_result_bytes_read"] is True,
         "explicit complete locator projection with unchanged raw indexes")
    for path, expected in report["all_inputs"].items():
        read(Path(path), expected)
    need(report["all_inputs"][str(old_root / "STATIC_SOURCE_INDEX.json")] == ident(old_pin),
         "actual supplied parent index is retained as an original input")
    return dict(parent_index=old_pin, source_index=new_pin,
                report=entry(new_root / "REPORT.json"), handoff=entry(new_root / "HANDOFF.json"),
                portable_index_binding=report["portable_index_binding"],
                inverse=report["full_source_inverse"], source_model=report["proof"],
                original64_abi_dag=report["unit_proof"],
                complete110_identity_equal_to_recorded=True, all110_inverse_replayed=True,
                unchanged_other63_units=True, all28_clients_unchanged=True,
                all4453_function_ABIs_unchanged=True, model_controls=191, model_rejections=174,
                counts={key: new[key] for key in COUNT_KEYS}, actual_cold=None, actual_native=None)

def run_parent15(command, repo, out, identity):
    stdout_path, stderr_path = out / "CI15.stdout.log", out / "CI15.stderr.log"
    started = time.time_ns()
    request = put(out / "CI15_COORDINATOR_REQUEST.json",
                  dict(argv=command, cwd=str(repo), stdin=None, identity=identity,
                       environment_mode="inherit actual GitHub Actions step environment",
                       all_fifteen_stage_budgets_unchanged=True,
                       coordinator_memory_limit_claimed=False,
                       coordinator_timeout_is_workflow_only=True))
    with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
        process = subprocess.Popen(command, cwd=repo, stdin=subprocess.DEVNULL,
                                   stdout=stdout, stderr=stderr)
        process.wait()
        stdout.flush()
        stderr.flush()
        os.fsync(stdout.fileno())
        os.fsync(stderr.fileno())
    result = dict(schema="r47.ci16.unchanged-ci15-coordinator.v1", request=request,
                  command=command, cwd=str(repo), identity=identity,
                  started_time_ns=started, finished_time_ns=time.time_ns(),
                  exit_code=process.returncode, output_complete=True,
                  stdout=entry(stdout_path), stderr=entry(stderr_path),
                  original_program_unchanged=True, stage_limits_replaced=False)
    result["record"] = put(out / "CI15_COORDINATOR_ACTUAL.json", result)
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, "invoke /usr/bin/python3 -I -S -B")
    repo, out, code = absolute(args.repository), absolute(args.output), absolute(__file__).parent
    for path in (repo, out, code):
        no_links(path)
    need(repo.is_dir() and not out.exists() and out != repo
         and repo not in out.parents and out not in repo.parents,
         "fresh output outside checkout")
    out.mkdir(parents=True)
    result = dict(schema="r47.ci16.original15-plus-typed-half-leaf-census.v1",
                  status="PREPARING", stages=[], started_time_ns=time.time_ns(),
                  initial_capacity=capacity(out), new_CI_execution=True,
                  historical_qualification_transferred=False, original_jobs_restarted=False,
                  compiler_executed=False, linker_executed=False, native_executed=False,
                  Torch_executed=False, actual_cold=None, actual_native=None,
                  full_SOURCE_admission=None)
    fixed = {}
    try:
        lock_raw = read(code / "LOCK.json")
        manifest_raw = read(code / "PACKAGE_MANIFEST.json", parse(lock_raw)["manifest"])
        manifest = parse(manifest_raw)
        need(members(code) == set(manifest["files"]) | {"PACKAGE_MANIFEST.json", "LOCK.json"},
             "exact new CI16 package membership")
        for name, expected in manifest["files"].items():
            body = read(code / relative(name), expected)
            fixed[str(code / name)] = pin(body)
            if name.endswith(".py"):
                ast.parse(body, filename=name)
        fixed[str(code / "LOCK.json")] = pin(lock_raw)
        fixed[str(code / "PACKAGE_MANIFEST.json")] = pin(manifest_raw)
        cfg = parse(read(code / "INPUTS.json"))
        need(cfg["schema"] == "r47.ci16.inputs.v1" and cfg["original_stage_count"] == 15
             and cfg["stage_count"] == 16 and len(cfg["stages"]) == 1
             and len(cfg["limits"]) == 14, "exact additive16-stage source contract")
        identity = {key: os.environ.get(name, "") for key, name in (
                    ("run_id", "GITHUB_RUN_ID"), ("run_attempt", "GITHUB_RUN_ATTEMPT"),
                    ("commit", "GITHUB_SHA"), ("workflow", "GITHUB_WORKFLOW"),
                    ("repository", "GITHUB_REPOSITORY"))}
        need(re.fullmatch("[0-9]+", identity["run_id"])
             and re.fullmatch("[0-9]+", identity["run_attempt"])
             and re.fullmatch("[0-9a-f]{40}", identity["commit"])
             and identity["repository"] == "TrillionniumFoundation/HeptaTorch",
             "actual GitHub execution identity")
        head = subprocess.run(["/usr/bin/git", "-C", str(repo), "rev-parse", "HEAD"],
                              capture_output=True, timeout=15, check=True)
        need(not head.stderr and head.stdout.decode().strip() == identity["commit"],
             "actual checkout commit")
        need(Path("/sys/fs/cgroup/cgroup.controllers").is_file(), "cgroup v2 required")
        sudo = subprocess.run(["/usr/bin/sudo", "-n", "true"],
                              capture_output=True, timeout=10)
        need(sudo.returncode == 0, "real bounded transient systemd execution required")
        result.update(identity=identity,
                      host=dict(uname=list(os.uname()), python=sys.version,
                                executable=sys.executable))
        previous_code = repo / relative(cfg["original_ci15"]["namespace"])
        previous_raw = read(previous_code / "RUN_CI15.py",
                            cfg["original_ci15"]["files"]["RUN_CI15.py"])
        P = module("_ci16_frozen_original15_readers", previous_raw,
                   previous_code / "RUN_CI15.py")
        previous_code, previous_files = P.verify_package(repo, cfg["original_ci15"])
        census_code, census_files = P.verify_package(repo, cfg["census"])
        published_code, published_files = P.verify_package(repo, cfg["published_increment"])
        same_files = (("SPEC.json", "SPEC.json"), ("SOURCE_MODEL.py", "SOURCE_MODEL.py"),
                      ("ACTUAL_CASE397_CENSUS.json", "ACTUAL_CASE397_CENSUS.json"),
                      ("APPLY_SOURCE.py", "APPLY_SOURCE.original.py"),
                      ("CONTROL_REVISION_V1_TO_V2.json", "CONTROL_UPGRADE.original.json"),
                      ("PARENT_SOURCE_INDEX.json", "EXPECTED_PARENT_INDEX.json"),
                      ("RECORDED_SOURCE_INDEX.json", "EXPECTED_SOURCE_INDEX.json"))
        for old_name, new_name in same_files:
            need(published_files[old_name] == census_files[new_name],
                 "exact actual published source contract " + old_name)
        revision = parse(census_files["PORTABLE_ENTRY_INVERSE.json"])
        control = published_files["APPLY_SOURCE.py"].decode()
        need(revision["before"]["whole_utf8"] == control
             and ident(revision["before"]) == pin(control.encode()),
             "complete original published controller preimage")
        for edit in revision["edits"]:
            need(control.count(edit["before"]) == 1, "unique portable control forward")
            control = control.replace(edit["before"], edit["after"], 1)
        need(control.encode() == census_files["materialize.py"]
             and control == revision["after"]["whole_utf8"]
             and pin(control.encode()) == ident(revision["after"]),
             "whole portable entry after")
        for edit in reversed(revision["edits"]):
            need(control.count(edit["after"]) == 1, "unique portable control reverse")
            control = control.replace(edit["after"], edit["before"], 1)
        need(control.encode() == published_files["APPLY_SOURCE.py"],
             "whole original control reverse")
        need(pin(published_files["RECORDED_SOURCE_MODEL_PROOF.json"])
             == cfg["recorded_model_proof"], "actual published bounded model proof")
        previous = parse(previous_files["INPUTS.json"])
        first13_code, first13_files = P.verify_package(repo, previous["original_ci13"])
        first13 = parse(first13_files["INPUTS.json"])
        for folder, bodies in ((previous_code, previous_files),
                               (census_code, census_files), (first13_code, first13_files),
                               (published_code, published_files)):
            for name, body in bodies.items():
                fixed[str(folder / name)] = pin(body)
        for declaration in cfg["preserved_workflows"] + [cfg["workflow"]]:
            path = repo / relative(declaration["path"])
            fixed[str(path)] = pin(read(path, declaration))
        preserved = parse(read(code / "PRESERVED_ORIGINAL15.json"))
        need(preserved["whole_run_utf8"].encode() == previous_files["RUN_CI15.py"]
             and preserved["whole_inputs_utf8"].encode() == previous_files["INPUTS.json"]
             and preserved["whole_workflow_utf8"].encode()
                 == read(repo / relative(previous["workflow"]["path"]), previous["workflow"])
             and preserved["all_original_files"] == cfg["original_ci15"]["files"]
             and preserved["old_file_edits"] == []
             and preserved["added_stage"] == cfg["stages"][0],
             "complete original15 source/workflow preservation and explicit addition")
        need(previous["stage_count"] == 15 and previous["original_stage_count"] == 13
             and len(first13["stages"]) == 13 and len(previous["stages"]) == 2
             and previous["stage_budget_sum_seconds"] == 3000
             and sum(r["timeout_seconds"] for r in first13["stages"] + previous["stages"]) == 3000
             and previous["limits"] == first13["limits"] == cfg["limits"],
             "all original15 budgets and14 limits unchanged")
        declaration = cfg["stages"][0]
        need(declaration["name"] == "typed-half-leaf-accumulategrad-census"
             and declaration["dependencies"] == ["original15"]
             and declaration["timeout_seconds"] == 180
             and declaration["memory_max_bytes"] == 2147483648
             and cfg["stage_budget_sum_seconds"] == 3180
             and cfg["workflow_timeout_minutes"] == 60,
             "one added180s/2GiB stage and unchanged60-minute job ceiling")
        original_declaration = parse(published_files["DECLARED_CLI.json"])
        need((original_declaration["timeout_seconds"],
              original_declaration["memory_max_bytes"]) == (180, 2147483648),
             "unchanged actual source stage resource contract")
        contract = parse(census_files["ENTRY_CONTRACT.json"])
        need(contract["resource"] == {"timeout_seconds": 180, "memory_max_bytes": 2147483648}
             and contract["parent"]["index"] == cfg["expected_parent_index"]
             and contract["result"]["index"] == cfg["expected_source_index"]
             and contract["product"]["spec"] == cfg["census"]["files"]["SPEC.json"],
             "exact published source increment contract")
        need(pin(first13_files["ORIGINAL_CGROUP_RUNNER.py"]) == cfg["supervisor"]
             and pin(first13_files["STAGE_ENTRY.py"]) == cfg["observer"]
             and first13["scripts"]["ORIGINAL_CGROUP_RUNNER.py"] == cfg["supervisor"]
             and first13["scripts"]["STAGE_ENTRY.py"] == cfg["observer"],
             "unchanged real cgroup supervisor and observer")
        helper = module("_ci16_original_cgroup_supervisor",
                        first13_files["ORIGINAL_CGROUP_RUNNER.py"],
                        first13_code / "ORIGINAL_CGROUP_RUNNER.py")
        need(callable(helper.run_bounded), "original bounded-stage interface")
        put(out / "INPUTS.json", read(code / "INPUTS.json"))
        put(out / "PRESERVED_ORIGINAL15.json", read(code / "PRESERVED_ORIGINAL15.json"))
        put(out / "RESOURCE_BINDINGS.json",
            dict(original_fifteen=first13["stages"] + previous["stages"],
                 added_stage=declaration, original_budget_sum_seconds=3000,
                 added_budget_seconds=180, all_stage_budget_sum_seconds=3180,
                 old_workflows_unchanged=True, workflow_timeout_minutes=60,
                 no_stage_budget_replaced_by_job_timeout=True))
        parent_pass = False
        try:
            command = ["/usr/bin/python3", "-I", "-S", "-B",
                       str(previous_code / "RUN_CI15.py"), "--repository", str(repo),
                       "--output", str(out / "ci15")]
            actual = run_parent15(command, repo, out, identity)
            parent_result, binding = verify_parent15(
                P, repo, out, cfg, previous, first13, identity, actual)
            result["original15"] = binding
            result["stages"] = parent_result["stages"]
            parent_pass = True
        except BaseException as error:
            result["original15_control_error"] = dict(
                type=type(error).__name__, text=str(error), traceback=traceback.format_exc())
            path = out / "ci15/FINAL_REPORT.json"
            if path.is_file():
                result["unaccepted_original15_report"] = entry(path)
            result["stages"] = [dict(name=row["name"], status="UNACCEPTED_PARENT_CHAIN",
                                     actual_stage_report_may_exist=True)
                                for row in first13["stages"] + previous["stages"]]
        states = {"original15": "PASS" if parent_pass else "FAIL"}
        name = declaration["name"]
        row = dict(name=name, status="PREPARING", dependencies=declaration["dependencies"],
                   timeout_seconds=180, memory_max_bytes=2147483648,
                   initial_capacity=capacity(out), actual_execution=False)
        try:
            if not parent_pass:
                row.update(status="SKIPPED_DEPENDENCY", failed_dependencies=["original15"])
            else:
                command = P.bind_arguments(declaration, repo, out)
                control = dict(name=name, argv=command, stdin=None, cwd=str(repo),
                               timeout_seconds=180, memory_max_bytes=2147483648,
                               script=entry(repo / relative(declaration["script"])),
                               dependencies=declaration["dependencies"],
                               original_job_restarted=False, new_CI_execution=True)
                row["control"] = put(out / "controls" / (name + ".json"), control)
                row["actual_execution"] = True
                receipt, actual = helper.run_bounded(
                    name, command, None, 180, 2147483648,
                    repo, out, first13_code, identity)
                row.update(receipt=receipt, exit_code=actual["exit_code"])
                P.verify_receipt(receipt, out, command, 180, 2147483648, repo, identity)
                row["integration"] = verify_census(P, repo, out, cfg, census_files)
                row["status"] = "PASS"
        except BaseException as error:
            row.update(status="FAIL", error=dict(type=type(error).__name__,
                       text=str(error), traceback=traceback.format_exc()))
        finally:
            row.update(finished_time_ns=time.time_ns(), final_capacity=capacity(out))
            result["stages"].append(row)
            states[name] = row["status"]
            put(out / "stage-results" / (name + ".json"), row)
        need(len(result["stages"]) == 16, "all16 actual stage dispositions")
        result["stage_states"] = states
        if all(state == "PASS" for state in states.values()):
            result["status"] = "PASS_NEW_CI_ORIGINAL15_AND_TYPED_HALF_LEAF_CENSUS_SOURCE_ONLY"
            result["source_index"] = row["integration"]["source_index"]
        else:
            result["status"] = "FAIL_NEW_CI_ORIGINAL15_OR_TYPED_HALF_LEAF_CENSUS"
        for path, expected in fixed.items():
            read(Path(path), expected)
        result["all_fixed_package_and_workflow_bytes_unchanged"] = True
        result["original_fifteen_stage_program_unmodified"] = True
        result["all_original14_limits_unchanged"] = True
    except BaseException as error:
        result.update(status="FAIL_NEW_CI_PREPARATION_OR_COLLECTION",
                      error=dict(type=type(error).__name__, text=str(error),
                                 traceback=traceback.format_exc()))
    finally:
        result.update(finished_time_ns=time.time_ns(), final_capacity=capacity(out))
        try:
            rows = [dict(relative_path=name, **entry(out / relative(name)))
                    for name in sorted(members(out))
                    if name not in ("FINAL_REPORT.json", "ARTIFACT_INDEX.json")]
            result["artifacts"] = put(
                out / "ARTIFACT_INDEX.json",
                dict(schema="r47.ci16.complete-output-index.v1", files=rows,
                     file_count=len(rows), total_bytes=sum(r["bytes"] for r in rows),
                     excludes=["ARTIFACT_INDEX.json", "FINAL_REPORT.json"],
                     includes_failures=True, raw_outputs_preserved=True))
        except BaseException as error:
            result.update(status="FAIL_NEW_CI_ARTIFACT_COLLECTION",
                          collection_error=dict(type=type(error).__name__, text=str(error),
                                                traceback=traceback.format_exc()))
        report = put(out / "FINAL_REPORT.json", result)
        print(json.dumps(dict(status=result["status"], report=report,
                              stage_dispositions=len(result["stages"]),
                              new_CI_execution=True, native_executed=False),
                         sort_keys=True), flush=True)
    return 0 if result["status"] == "PASS_NEW_CI_ORIGINAL15_AND_TYPED_HALF_LEAF_CENSUS_SOURCE_ONLY" else 1

if __name__ == "__main__":
    raise SystemExit(main())
