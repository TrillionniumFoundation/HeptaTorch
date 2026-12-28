"""Run the unchanged thirteen-stage source CLI, then two bounded source increments.

This new CI does not invoke any compiler, linker, native image or Torch worker.
Its original thirteen-stage package and workflow are read and preserved byte for byte.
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
RULES = ("integer_pure_cse", "unused_scalar_constants",
         "integer_constant_return_sharing", "unused_nonentry_scalar_parameters")
SOURCE_ROOT = "tools/current_runtime/source/"
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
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

def local_pin(root, value):
    path = Path(value["path"])
    need(path.is_absolute() and root in path.parents, "artifact belongs to actual stage")
    return read(path, value)

def packed_json(root, value):
    raw = local_pin(root, value["file"])
    expected = ident(value["decoded"])
    need(type(expected["bytes"]) is int and 0 < expected["bytes"] <= 134217728,
         "bounded complete JSON proof")
    stream = zlib.decompressobj()
    decoded = stream.decompress(raw, expected["bytes"] + 1)
    need(not stream.unconsumed_tail, "decoded proof length")
    decoded += stream.flush()
    need(stream.eof and not stream.unused_data and pin(decoded) == expected,
         "one complete pinned proof stream")
    return parse(decoded)

def verify_package(repo, declaration):
    root = repo / relative(declaration["namespace"])
    table = declaration["files"]
    need(members(root) == set(table), "exact fixed package membership")
    bodies = {name: read(root / relative(name), expected)
              for name, expected in table.items()}
    lock = parse(bodies["LOCK.json"])
    manifest = parse(bodies["PACKAGE_MANIFEST.json"])
    need(lock["manifest"] == ident(table["PACKAGE_MANIFEST.json"])
         and manifest["files"] == {name: ident(value) for name, value in table.items()
                                   if name not in ("LOCK.json", "PACKAGE_MANIFEST.json")},
         "fixed package manifest and lock")
    return root, bodies

def verify_assembly(root, index, frozen, limits):
    need(set(index) == set(frozen), "whole source-index schema")
    projected = copy.deepcopy(index)
    result = {}
    for role, directory, count in GROUPS:
        need(len(index[role]) == count and set(index[role]) == set(frozen[role]),
             "complete indexed source/client population")
        folder = root / directory
        need(members(folder) == set(index[role]), "complete physical assembly members")
        result[role] = {}
        for name, value in index[role].items():
            fixed = frozen[role][name]
            path = folder / relative(name)
            need(set(value) == set(fixed) == {"path", "bytes", "sha256"}
                 and value["path"] == str(path) and ident(value) == ident(fixed),
                 "current physical path and fixed member identity")
            result[role][name] = read(path, value)
            projected[role][name]["path"] = fixed["path"]
    for key in ("parent_index", "frozen_parent_index"):
        if key not in frozen:
            continue
        need(set(index[key]) == set(frozen[key]) == {"path", "bytes", "sha256"}
             and Path(index[key]["path"]).is_absolute()
             and type(index[key]["bytes"]) is int and index[key]["bytes"] > 0
             and re.fullmatch("[0-9a-f]{64}", index[key]["sha256"]) is not None,
             "explicit parent index locator")
        if key == "frozen_parent_index":
            need(ident(index[key]) == ident(frozen[key]), "fixed frozen-parent bytes")
        projected[key] = frozen[key]
    need(projected == frozen and index["limits"] == limits
         and len(limits) == 14 and index["unit_count"] == 64,
         "all non-locator index fields and original64/14 unchanged")
    need(index["actual_cold"] is None and index["actual_native"] is None,
         "no inherited native or cold qualification")
    return result


def verify_receipt(receipt_pin, root, command, seconds, memory, repo, identity):
    raw = local_pin(root, receipt_pin)
    actual = parse(raw)
    need(actual["schema"] == "github-actions.actual-bounded-stage.r47.v1"
         and actual["command"] == command and actual["cwd"] == str(repo)
         and actual["timeout_seconds"] == seconds and actual["memory_max_bytes"] == memory
         and actual["stdin"] is None and actual["identity"] == identity,
         "exact new stage receipt")
    need(actual["exit_code"] == 0 and actual["output_complete"]
         and not actual["supervisor_timeout"] and actual["error"] is None
         and actual["new_CI_execution"] is True
         and actual["original_ai395_readback"] is False,
         "actual complete successful source stage")
    observed = parse(local_pin(root, actual["observed_cgroup"]))
    request_path = Path(receipt_pin["path"]).parent / "REQUEST.json"
    request_raw = read(request_path, observed["request"])
    request = parse(request_raw)
    need(request["command"] == command and request["cwd"] == str(repo)
         and request["timeout_seconds"] == seconds and request["memory_max_bytes"] == memory
         and request["env"] == {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8",
                                "PYTHONHASHSEED": "0"}
         and request["uid"] == os.getuid() and request["gid"] == os.getgid(),
         "exact source request and original environment")
    need(observed["unit"] == request["unit"] == actual["unit"]
         and observed["actual_command"] == command
         and observed["memory_max"] == str(memory)
         and observed["runtime_max_seconds"] == seconds
         and observed["cwd"] == str(repo)
         and observed["uid"] == request["uid"] and observed["gid"] == request["gid"],
         "actual pre-exec cgroup observation")
    properties = observed["systemd_properties"]
    need(properties["MemoryMax"] == str(memory)
         and properties["ControlGroup"] == observed["cgroup_path"]
         and properties["Nice"] == "0" and properties["CPUQuotaPerSecUSec"] == "infinity",
         "original observed memory, CPU and scheduling limits")
    launch = parse(local_pin(root, actual["launch"]))
    need(launch["stdin"] is None and launch["cwd"] == str(repo)
         and launch["identity"] == identity
         and launch["environment"] == {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8"},
         "original systemd launcher identity")
    local_pin(root, actual["stdout"])
    local_pin(root, actual["stderr"])
    return actual

def bind_arguments(stage, repo, output):
    command = ["/usr/bin/python3", "-I", "-S", "-B",
               str(repo / relative(stage["script"]))]
    for item in stage["arguments"]:
        if isinstance(item, str):
            need(item.startswith("--"), "literal option")
            command.append(item)
        elif set(item) == {"sha256_of_output"}:
            command.append(entry(output / relative(item["sha256_of_output"]))["sha256"])
        else:
            need(set(item) == {"root", "path"} and item["root"] in ("repository", "output"),
                 "explicit argument relocation")
            base = repo if item["root"] == "repository" else output
            command.append(str(base / relative(item["path"])))
    return command

def verify_artifacts(root, final):
    index_pin = final["artifacts"]
    need(index_pin["path"] == str(root / "ARTIFACT_INDEX.json"), "actual artifact index")
    index = parse(local_pin(root, index_pin))
    rows = index["files"]
    need(index["file_count"] == len(rows)
         and index["excludes"] == ["ARTIFACT_INDEX.json", "FINAL_REPORT.json"]
         and index["includes_failures"] is True and index["raw_outputs_preserved"] is True,
         "complete parent artifact index")
    names = [row["relative_path"] for row in rows]
    need(len(set(names)) == len(names)
         and set(names) == members(root) - {"ARTIFACT_INDEX.json", "FINAL_REPORT.json"},
         "exact complete parent output membership")
    for row in rows:
        path = root / relative(row["relative_path"])
        need(row["path"] == str(path), "parent artifact physical path")
        read(path, row)
    need(sum(row["bytes"] for row in rows) == index["total_bytes"],
         "parent artifact complete logical size")
    return dict(index=index_pin, file_count=len(rows),
                total_bytes=index["total_bytes"], complete_member_readback=True)

def verify_parent13(repo, out, cfg, parent_cfg, identity, process):
    root = out / "ci13"
    final_path = root / "FINAL_REPORT.json"
    result = parse(read(final_path))
    need(process["exit_code"] == 0 and process["output_complete"]
         and result["status"] == cfg["original_ci13"]["expected_status"]
         and result["identity"] == identity, "actual unchanged thirteen-stage CLI success")
    stages = result["stages"]
    need(len(stages) == len(parent_cfg["stages"]) == 13
         and [row["name"] for row in stages] ==
             [row["name"] for row in parent_cfg["stages"]]
         and all(row["status"] == "PASS" for row in stages),
         "all thirteen actual original stage results")
    for record, declaration in zip(stages, parent_cfg["stages"]):
        command = bind_arguments(declaration, repo, root)
        plan = parse(local_pin(root, record["control"]))
        need(plan["argv"] == command and plan["cwd"] == str(repo)
             and plan["timeout_seconds"] == declaration["timeout_seconds"]
             and plan["memory_max_bytes"] == declaration["memory_max_bytes"]
             and plan["dependencies"] == declaration["dependencies"]
             and plan["new_CI_execution"] is True
             and plan["original_job_restarted"] is False,
             "unchanged original stage command and resources")
        verify_receipt(record["receipt"], root, command,
                       declaration["timeout_seconds"], declaration["memory_max_bytes"],
                       repo, identity)
    need(result["compiler_executed"] is False and result["native_executed"] is False
         and result["Torch_executed"] is False and result["linker_executed"] is False
         and result["historical_qualification_transferred"] is False,
         "parent remains source-only")
    artifacts = verify_artifacts(root, result)
    return result, dict(report=entry(final_path), process=process, artifacts=artifacts,
                        original_stage_count=13, whole_program_unchanged=True,
                        old_workflow_unchanged=True)


def profiles(root, frozen, limits):
    index_path = root / "STATIC_SOURCE_INDEX.json"
    index = parse(read(index_path))
    groups = verify_assembly(root / "candidate", index, frozen, limits)
    return index, groups, entry(index_path)

def verify_leaf(repo, out, cfg):
    package = repo / relative(cfg["leaf"]["namespace"])
    frozen_parent = parse(read(package / "FROZEN_PARENT_INDEX.json",
                              cfg["leaf"]["files"]["FROZEN_PARENT_INDEX.json"]))
    frozen_child = parse(read(package / "FROZEN_CANDIDATE_INDEX.json",
                             cfg["leaf"]["files"]["FROZEN_CANDIDATE_INDEX.json"]))
    old_root, new_root = out / "ci13/generic-fill", out / "leaf"
    old, before, old_pin = profiles(old_root, frozen_parent, cfg["limits"])
    new, after, new_pin = profiles(new_root, frozen_child, cfg["limits"])
    report = parse(read(new_root / "REPORT.json"))
    handoff = parse(read(new_root / "HANDOFF.json"))
    need(new["parent_index"] == old_pin
         and report["status"] == "PASS_CURRENT_GENERIC_COMPLEX_LEAF_SOURCE_ONLY"
         and handoff["status"] == report["status"] and handoff["index"] == new_pin
         and report["index"] == new_pin and report["parent_index"] == old_pin,
         "leaf actual endpoint and exact current parent")
    need(report["complete82_forward_inverse"] is True
         and report["complete28_unchanged"] is True
         and report["all64_original14_passed"] is True
         and report["compiler_executed"] is False
         and report["native_executed"] is False and report["Torch_executed"] is False
         and report["old_native_qualification_transferred"] is False
         and report["actual_cold"] is None and report["actual_native"] is None,
         "leaf original gates and source-only scope")
    need(report["counts_before"] == {k: old[k] for k in COUNT_KEYS}
         and report["counts_after"] == {k: new[k] for k in COUNT_KEYS}
         and report["limits"] == cfg["limits"], "leaf exact source metrics")
    inverse = packed_json(new_root, report["inverse"])
    need(inverse["schema"] == "r47.current-generic.complex-leaf.complete82-client28.v1"
         and inverse["parent_index"] == old_pin and inverse["all28_unchanged"] is True,
         "leaf inverse schema and parent")
    changed = {name for name in before["source82"]
               if before["source82"][name] != after["source82"][name]}
    need(changed == set(inverse["changed"]) ==
         {RUNTIME, MANIFEST, SOURCE_ROOT + "units/complex_ad_high_r46_v1.hepta"}
         and changed == set(report["changed_files"]), "only exact leaf three-file increment")
    for role, _, _ in GROUPS:
        need(set(before[role]) == set(after[role]), "complete layer membership")
        if role != "source82":
            need(before[role] == after[role]
                 and inverse[role] == {n: pin(b) for n, b in before[role].items()},
                 "whole unchanged clients")
    need(inverse["before82"] == {n: pin(b) for n, b in before["source82"].items()}
         and inverse["after82"] == {n: pin(b) for n, b in after["source82"].items()},
         "whole leaf inverse source identities")
    forward, backward = dict(before["source82"]), dict(after["source82"])
    for name, row in inverse["changed"].items():
        old_body, new_body = row["before_utf8"].encode(), row["after_utf8"].encode()
        need(old_body == before["source82"][name] and new_body == after["source82"][name]
             and pin(old_body) == row["before"] and pin(new_body) == row["after"],
             "whole leaf inverse members")
        forward[name], backward[name] = new_body, old_body
    need(forward == after["source82"] and backward == before["source82"],
         "leaf all82 bidirectional byte equality")
    proof = parse(local_pin(new_root, report["proof"]))
    need(len(proof["negative_controls"]) == 4
         and all(row["rejected"] for row in proof["negative_controls"].values()),
         "four actual independent leaf mutation controls")
    return dict(parent_index=old_pin, source_index=new_pin,
                report=entry(new_root / "REPORT.json"), handoff=entry(new_root / "HANDOFF.json"),
                complete110_identity_equal_to_frozen=True, all82_inverse_replayed=True,
                all28_unchanged=True, counts={key: new[key] for key in COUNT_KEYS},
                actual_cold=None, actual_native=None)

def full_functions(raw):
    expression = re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\) -> "
                            rb"\([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",
                            re.M | re.S)
    rows = [(match[1].decode("ascii"), match[0]) for match in expression.finditer(raw)]
    need(len(rows) == len(dict(rows)) == 4453, "complete aggregate function bodies")
    return dict(rows)

def verify_capacity_layer(repo, out, cfg, code):
    parent_package = repo / relative(cfg["compression"]["namespace"])
    frozen_parent = parse(read(parent_package / "PARENT_SOURCE_INDEX.json",
                              cfg["compression"]["files"]["PARENT_SOURCE_INDEX.json"]))
    frozen_child = parse(read(code / "EXPECTED_CAPACITY_SOURCE_INDEX.json",
                             cfg["expected_capacity_index"]))
    old_root, new_root = out / "leaf", out / "capacity"
    old, before, old_pin = profiles(old_root, frozen_parent, cfg["limits"])
    new, after, new_pin = profiles(new_root, frozen_child, cfg["limits"])
    report = parse(read(new_root / "REPORT.json"))
    handoff = parse(read(new_root / "HANDOFF.json"))
    need(new["parent_index"] == old_pin
         and new["frozen_parent_index"] == entry(parent_package / "PARENT_SOURCE_INDEX.json")
         and report["status"] == handoff["status"] == "PASS_EXACT_FOUR_RULE_SOURCE_ONLY"
         and report["source_index"] == handoff["source_index"] == new_pin
         and report["parent_index"] == handoff["parent_index"] == old_pin,
         "capacity actual endpoint and original leaf parent")
    need(report["counts"] == {key: new[key] for key in COUNT_KEYS}
         and report["limits"] == cfg["limits"]
         and report["changed_functions"] == 1190 and len(report["changed_owners"]) == 59,
         "exact capacity projection statistics")
    need(report["compiler_executed"] is False and report["linker_executed"] is False
         and report["native_executed"] is False and report["runtime_qualified"] is False
         and report["all_inputs_unchanged"] is True
         and report["actual_native_image_bytes"] is None
         and report["image_limit_bytes"] == cfg["limits"]["image_bytes"] == 16777216,
         "capacity source-only and unchanged image limit")
    inverse = packed_json(new_root, report["full_source_inverse"])
    need(inverse["schema"] == "r47.leaf.capacity.complete82.client28.inverse.v1"
         and inverse["parent_index"] == old_pin
         and inverse["frozen_parent_index"] == new["frozen_parent_index"]
         and set(inverse["roles"]) == {row[0] for row in GROUPS},
         "capacity complete inverse schema")
    for role, _, _ in GROUPS:
        need(set(inverse["roles"][role]) == set(before[role]) == set(after[role]),
             "capacity whole role membership")
        forward, backward = dict(before[role]), dict(after[role])
        for name, row in inverse["roles"][role].items():
            old_body, new_body = row["whole_before_utf8"].encode(), row["whole_after_utf8"].encode()
            need(row["before"] == old[role][name] and row["after"] == new[role][name]
                 and old_body == before[role][name] and new_body == after[role][name],
                 "capacity complete inverse member bytes and paths")
            forward[name], backward[name] = new_body, old_body
        need(forward == after[role] and backward == before[role],
             "capacity complete110 forward/inverse equality")
        if role != "source82":
            need(before[role] == after[role], "capacity clients unchanged")
    old_bodies = full_functions(before["source82"][RUNTIME])
    new_bodies = full_functions(after["source82"][RUNTIME])
    changed = {name for name in old_bodies if old_bodies[name] != new_bodies[name]}
    functions = packed_json(new_root, report["complete_functions"])
    rows = functions["functions"]
    need(functions["schema"] == "r47.capacity.full-function-inverse.v1"
         and len(rows) == len(changed) == 1190
         and {row["function"] for row in rows} == changed, "all changed whole functions")
    for row in rows:
        name = row["function"]
        need(row["whole_before"].encode() == old_bodies[name]
             and row["whole_after"].encode() == new_bodies[name]
             and row["before"] == pin(old_bodies[name]) and row["after"] == pin(new_bodies[name]),
             "full-function preimage and inverse")
    projected = dict(old_bodies)
    inverse_edits = []
    need(set(report["four_rule_proofs"]) == set(RULES), "exact four source rules")
    for rule in RULES:
        proof = packed_json(new_root, report["four_rule_proofs"][rule])
        need(proof["schema"] == "r47.capacity.independent.rule-proof.v1"
             and proof["rule"] == rule and tuple(proof["rule_order"]) == RULES
             and proof["totals"] == report["totals"][rule], "independent rule proof identity")
        names = [row["function"] for row in proof["rows"]]
        need(len(set(names)) == len(names), "one function occurrence per rule")
        for row in proof["rows"]:
            name = row["function"]
            old_body, new_body = row["whole_before"].encode(), row["whole_after"].encode()
            need(projected[name] == old_body and row["rule"] == rule
                 and type(row["independent_proof"]) is dict and row["independent_proof"],
                 "exact ordered full-function rule preimage")
            projected[name] = new_body
            inverse_edits.append((name, old_body, new_body))
    need(projected == new_bodies, "four-rule complete forward equality")
    for name, old_body, new_body in reversed(inverse_edits):
        need(projected[name] == new_body, "four-rule inverse preimage")
        projected[name] = old_body
    need(projected == old_bodies, "four-rule complete reverse equality")
    ast_proof = parse(local_pin(new_root, report["complete_ast_abi_proof"]))
    function_rows = ast_proof["functions"]
    need(len(function_rows) == 4453
         and {row["function"] for row in function_rows} == set(old_bodies),
         "complete4453 function proof")
    for row in function_rows:
        name = row["function"]
        need(row["before"] == pin(old_bodies[name]) and row["after"] == pin(new_bodies[name])
             and row["four_independent_checks"] is True,
             "complete actual function AST checks")
    modules = ast_proof["module_comparisons"]
    need(len(modules) == len({row["unit"] for row in modules}) == 64,
         "all64 module proof population")
    for row in modules:
        need(row["signatures_before"] == row["signatures_after"]
             and row["imports_before"] == row["imports_after"]
             and row["exports_before"] == row["exports_after"]
             and row["ordered_call_targets_before"] == row["ordered_call_targets_after"]
             and row["external_calls_before"] == row["external_calls_after"],
             "whole module ABI, imports, exports and ordered calls")
        for table in (row["signatures_before"], row["imports_before"]):
            for signature in table.values():
                need(signature["type"] == "tuple[tuple[bytes],tuple[bytes],tuple[bytes]]"
                     and signature["encoding"] == "ascii"
                     and all(type(atom) is str and atom.encode("ascii").decode("ascii") == atom
                             for part in ("parameters", "results", "effects")
                             for atom in signature[part]), "lossless complete ABI proof encoding")
    negative = report["negative_controls"]
    need(negative == ast_proof["negative_controls"]
         and negative["status"] == "PASS_REJECTED_INVALID_SOURCE_TRANSFORMS"
         and negative["count"] == len(negative["controls"]) == 8,
         "eight actual original mutation controls")
    need(ast_proof["function_ownership_unchanged"] is True
         and ast_proof["all_import_export_ABIs_unchanged"] is True
         and ast_proof["all_call_targets_and_ordered_effects_preserved"] is True
         and ast_proof["branch_conditions_and_argument_values_preserved"] is True
         and report["total_aggregate_call_instructions"] == 52008
         and report["original_external_call_instructions"] ==
             report["final_external_call_instructions"] == 25222,
         "original whole source semantics and true imported-call count")
    return dict(parent_index=old_pin, source_index=new_pin,
                report=entry(new_root / "REPORT.json"), handoff=entry(new_root / "HANDOFF.json"),
                complete110_identity_equal_to_frozen=True, complete110_inverse_replayed=True,
                complete_four_rule_inverse_replayed=True, all28_unchanged=True,
                counts={key: new[key] for key in COUNT_KEYS},
                original14_limits=cfg["limits"], actual_cold=None, actual_native=None)


def run_parent(command, repo, out, identity):
    stdout_path, stderr_path = out / "CI13.stdout.log", out / "CI13.stderr.log"
    started = time.time_ns()
    plan = dict(argv=command, cwd=str(repo), stdin=None,
                environment_mode="inherit the actual GitHub Actions step environment",
                identity=identity, original_thirteen_stage_budgets_unchanged=True,
                coordinator_memory_limit_claimed=False,
                coordinator_timeout_is_workflow_only=True)
    plan_pin = put(out / "CI13_COORDINATOR_REQUEST.json", plan)
    with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
        process = subprocess.Popen(command, cwd=repo, stdin=subprocess.DEVNULL,
                                   stdout=stdout, stderr=stderr)
        process.wait()
        stdout.flush()
        stderr.flush()
        os.fsync(stdout.fileno())
        os.fsync(stderr.fileno())
    actual = dict(schema="r47.ci15.original-cli-coordinator.v1", request=plan_pin,
                  command=command, cwd=str(repo), identity=identity,
                  exit_code=process.returncode, started_time_ns=started,
                  finished_time_ns=time.time_ns(), output_complete=True,
                  stdout=entry(stdout_path), stderr=entry(stderr_path),
                  original_program_unchanged=True, stage_limits_replaced=False)
    actual["record"] = put(out / "CI13_COORDINATOR_ACTUAL.json", actual)
    return actual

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
         "fresh separate output outside checkout")
    out.mkdir(parents=True)
    result = dict(schema="r47.ci15.original13-plus-leaf-capacity.v1", status="PREPARING",
                  started_time_ns=time.time_ns(), initial_capacity=capacity(out), stages=[],
                  new_CI_execution=True, historical_qualification_transferred=False,
                  original_jobs_restarted=False, compiler_executed=False,
                  linker_executed=False, native_executed=False, Torch_executed=False,
                  actual_cold=None, actual_native=None, full_SOURCE_admission=None)
    fixed = {}
    try:
        lock_raw = read(code / "LOCK.json")
        lock = parse(lock_raw)
        manifest_raw = read(code / "PACKAGE_MANIFEST.json", lock["manifest"])
        manifest = parse(manifest_raw)
        need(members(code) == set(manifest["files"]) | {"PACKAGE_MANIFEST.json", "LOCK.json"},
             "exact new CI package membership")
        for name, expected in manifest["files"].items():
            body = read(code / relative(name), expected)
            fixed[str(code / name)] = pin(body)
            if name.endswith(".py"):
                ast.parse(body, filename=name)
        fixed[str(code / "LOCK.json")] = pin(lock_raw)
        fixed[str(code / "PACKAGE_MANIFEST.json")] = pin(manifest_raw)
        cfg = parse(read(code / "INPUTS.json"))
        need(cfg["schema"] == "r47.ci15.inputs.v1"
             and cfg["original_stage_count"] == 13 and cfg["stage_count"] == 15
             and len(cfg["stages"]) == 2 and len(cfg["limits"]) == 14,
             "exact fifteen-stage source-only contract")
        identity = {key: os.environ.get(name, "") for key, name in (
                    ("run_id", "GITHUB_RUN_ID"), ("run_attempt", "GITHUB_RUN_ATTEMPT"),
                    ("commit", "GITHUB_SHA"), ("workflow", "GITHUB_WORKFLOW"),
                    ("repository", "GITHUB_REPOSITORY"))}
        need(re.fullmatch("[0-9]+", identity["run_id"])
             and re.fullmatch("[0-9]+", identity["run_attempt"])
             and re.fullmatch("[0-9a-f]{40}", identity["commit"])
             and identity["repository"] == "TrillionniumFoundation/HeptaTorch",
             "actual GitHub run identity")
        head = subprocess.run(["/usr/bin/git", "-C", str(repo), "rev-parse", "HEAD"],
                              capture_output=True, timeout=15, check=True)
        need(not head.stderr and head.stdout.decode().strip() == identity["commit"],
             "actual checkout identity")
        need(Path("/sys/fs/cgroup/cgroup.controllers").is_file(), "cgroup v2 required")
        sudo = subprocess.run(["/usr/bin/sudo", "-n", "true"],
                              capture_output=True, timeout=10)
        need(sudo.returncode == 0, "passwordless bounded systemd supervisor required")
        result.update(identity=identity,
                      host=dict(uname=list(os.uname()), python=sys.version,
                                executable=sys.executable))
        parent_code, parent_files = verify_package(repo, cfg["original_ci13"])
        leaf_code, leaf_files = verify_package(repo, cfg["leaf"])
        capacity_code, capacity_files = verify_package(repo, cfg["compression"])
        for folder, bodies in ((parent_code, parent_files),
                               (leaf_code, leaf_files), (capacity_code, capacity_files)):
            for name, body in bodies.items():
                fixed[str(folder / name)] = pin(body)
        for declaration in (cfg["old_workflow"], cfg["workflow"]):
            path = repo / relative(declaration["path"])
            fixed[str(path)] = pin(read(path, declaration))
        preserved = parse(read(code / "PRESERVED_ORIGINAL13.json"))
        need(preserved["whole_run_utf8"].encode() == parent_files["RUN_CI.py"]
             and preserved["whole_inputs_utf8"].encode() == parent_files["INPUTS.json"]
             and preserved["whole_workflow_utf8"].encode() ==
                 read(repo / relative(cfg["old_workflow"]["path"]), cfg["old_workflow"])
             and preserved["all_original_files"] == cfg["original_ci13"]["files"]
             and preserved["old_file_edits"] == []
             and preserved["added_stages"] == cfg["stages"],
             "whole original control preservation and exact additive stages")
        parent_cfg = parse(parent_files["INPUTS.json"])
        need(len(parent_cfg["stages"]) == parent_cfg["stage_count"] == 13
             and sum(row["timeout_seconds"] for row in parent_cfg["stages"]) == 2640
             and parent_cfg["limits"] == cfg["limits"],
             "original13 population, command contract and resource sum")
        need([row["name"] for row in cfg["stages"]] ==
             ["complex-leaf-version", "leaf-four-rule-capacity"]
             and all((row["timeout_seconds"], row["memory_max_bytes"]) ==
                     (180, 2147483648) for row in cfg["stages"])
             and sum(row["timeout_seconds"] for row in cfg["stages"]) == 360
             and cfg["stage_budget_sum_seconds"] == 3000,
             "exact two new180s/2GiB stages")
        leaf_declaration = parse(leaf_files["DECLARED_CLI.json"])
        capacity_contract = parse(capacity_files["CONTROL_CONTRACT.json"])
        need((leaf_declaration["timeout_seconds"], leaf_declaration["memory_max_bytes"]) ==
             (capacity_contract["stage_budget"]["wall_seconds"],
              capacity_contract["stage_budget"]["memory_max_bytes"]) == (180, 2147483648),
             "unchanged package-declared source resources")
        need(parent_cfg["scripts"]["ORIGINAL_CGROUP_RUNNER.py"] == cfg["supervisor"]
             and parent_cfg["scripts"]["STAGE_ENTRY.py"] == cfg["observer"]
             and pin(parent_files["ORIGINAL_CGROUP_RUNNER.py"]) == cfg["supervisor"]
             and pin(parent_files["STAGE_ENTRY.py"]) == cfg["observer"],
             "whole original cgroup supervisor and pre-exec observer")
        helper = types.ModuleType("_ci15_preserved_stage_supervisor")
        helper.__file__ = str(parent_code / "ORIGINAL_CGROUP_RUNNER.py")
        sys.modules[helper.__name__] = helper
        exec(compile(parent_files["ORIGINAL_CGROUP_RUNNER.py"], helper.__file__, "exec"),
             helper.__dict__)
        need(callable(helper.run_bounded), "original bounded stage interface")
        resource_record = dict(original_thirteen=parent_cfg["stages"],
                               added_two=cfg["stages"], original_budget_sum_seconds=2640,
                               added_budget_sum_seconds=360, all_stage_budget_sum_seconds=3000,
                               original_workflow_unchanged=True,
                               new_workflow_timeout_minutes=cfg["workflow_timeout_minutes"])
        put(out / "RESOURCE_BINDINGS.json", resource_record)
        put(out / "INPUTS.json", read(code / "INPUTS.json"))
        put(out / "PRESERVED_ORIGINAL13.json", read(code / "PRESERVED_ORIGINAL13.json"))
        parent_pass = False
        try:
            command = ["/usr/bin/python3", "-I", "-S", "-B",
                       str(parent_code / "RUN_CI.py"),
                       "--repository", str(repo), "--output", str(out / "ci13")]
            actual = run_parent(command, repo, out, identity)
            parent_result, parent_binding = verify_parent13(
                repo, out, cfg, parent_cfg, identity, actual)
            result["original13"] = parent_binding
            result["stages"] = parent_result["stages"]
            parent_pass = True
        except BaseException as error:
            result["original13_control_error"] = dict(
                type=type(error).__name__, text=str(error), traceback=traceback.format_exc())
            parent_report = out / "ci13/FINAL_REPORT.json"
            if parent_report.is_file():
                result["unaccepted_original13_report"] = entry(parent_report)
            result["stages"] = [dict(name=row["name"], status="UNACCEPTED_PARENT_CHAIN",
                                      actual_stage_report_may_exist=True)
                                for row in parent_cfg["stages"]]
        states = {"original13": "PASS" if parent_pass else "FAIL"}
        for number, declaration in enumerate(cfg["stages"]):
            name = declaration["name"]
            record = dict(name=name, status="PREPARING", dependencies=declaration["dependencies"],
                          timeout_seconds=180, memory_max_bytes=2147483648,
                          initial_capacity=capacity(out), actual_execution=False)
            try:
                missing = [parent for parent in declaration["dependencies"]
                           if states.get(parent) != "PASS"]
                if missing:
                    record.update(status="SKIPPED_DEPENDENCY", failed_dependencies=missing)
                else:
                    command = bind_arguments(declaration, repo, out)
                    plan = dict(name=name, argv=command, stdin=None, cwd=str(repo),
                                timeout_seconds=180, memory_max_bytes=2147483648,
                                script=entry(repo / relative(declaration["script"])),
                                dependencies=declaration["dependencies"],
                                original_job_restarted=False, new_CI_execution=True)
                    record["control"] = put(out / "controls" / (name + ".json"), plan)
                    record["actual_execution"] = True
                    receipt, actual = helper.run_bounded(
                        name, command, None, 180, 2147483648,
                        repo, out, parent_code, identity)
                    record.update(receipt=receipt, exit_code=actual["exit_code"])
                    verify_receipt(receipt, out, command, 180, 2147483648, repo, identity)
                    record["integration"] = (verify_leaf(repo, out, cfg) if number == 0
                                             else verify_capacity_layer(repo, out, cfg, code))
                    record["status"] = "PASS"
            except BaseException as error:
                record.update(status="FAIL", error=dict(type=type(error).__name__,
                              text=str(error), traceback=traceback.format_exc()))
            finally:
                record.update(finished_time_ns=time.time_ns(), final_capacity=capacity(out))
                result["stages"].append(record)
                states[name] = record["status"]
                put(out / "stage-results" / (name + ".json"), record)
        need(len(result["stages"]) == 15, "complete fifteen stage dispositions")
        result["stage_states"] = states
        if all(state == "PASS" for state in states.values()):
            result["status"] = "PASS_NEW_CI_ORIGINAL13_AND_LEAF_CAPACITY_SOURCE_ONLY"
            result["source_index"] = result["stages"][-1]["integration"]["source_index"]
        else:
            result["status"] = "FAIL_NEW_CI_ORIGINAL13_OR_ADDED_SOURCE_STAGE"
        for path, expected in fixed.items():
            read(Path(path), expected)
        result["all_fixed_package_and_workflow_bytes_unchanged"] = True
        result["original_thirteen_stage_program_unmodified"] = True
        result["all_original14_limits_unchanged"] = True
    except BaseException as error:
        result.update(status="FAIL_NEW_CI_PREPARATION_OR_COLLECTION",
                      error=dict(type=type(error).__name__, text=str(error),
                                 traceback=traceback.format_exc()))
    finally:
        result.update(finished_time_ns=time.time_ns(), final_capacity=capacity(out))
        try:
            rows = []
            for name in sorted(members(out)):
                if name in ("FINAL_REPORT.json", "ARTIFACT_INDEX.json"):
                    continue
                rows.append(dict(relative_path=name, **entry(out / relative(name))))
            artifacts = dict(schema="r47.ci15.complete-output-index.v1", files=rows,
                             file_count=len(rows), total_bytes=sum(row["bytes"] for row in rows),
                             excludes=["ARTIFACT_INDEX.json", "FINAL_REPORT.json"],
                             includes_failures=True, raw_outputs_preserved=True)
            result["artifacts"] = put(out / "ARTIFACT_INDEX.json", artifacts)
        except BaseException as error:
            result.update(status="FAIL_NEW_CI_ARTIFACT_COLLECTION",
                          collection_error=dict(type=type(error).__name__, text=str(error),
                                                traceback=traceback.format_exc()))
        report = put(out / "FINAL_REPORT.json", result)
        print(json.dumps(dict(status=result["status"], report=report,
                              stage_dispositions=len(result["stages"]),
                              new_CI_execution=True, native_executed=False),
                         sort_keys=True), flush=True)
    return 0 if result["status"] == "PASS_NEW_CI_ORIGINAL13_AND_LEAF_CAPACITY_SOURCE_ONLY" else 1

if __name__ == "__main__":
    raise SystemExit(main())
