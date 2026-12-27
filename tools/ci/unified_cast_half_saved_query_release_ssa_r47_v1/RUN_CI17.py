"""Run unchanged sixteen source stages and one bounded query/release/SSA increment.

Every earlier source stage and resource limit remains fixed. The added stage
checks complete HIA changes, compiler slot capacity and models. This source
pipeline executes no compiler, linker, native image or Torch.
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

QUERY_OWNER = SOURCE_ROOT + "units/scan3920v1_27.hepta"
SOURCE_STATUS = "PASS_HALF_SAVED_QUERY_AND_VIEW_RELEASE_SOURCE_ONLY"
PASS_STATUS = "PASS_NEW_CI_ORIGINAL16_AND_HALF_SAVED_QUERY_RELEASE_SSA_SOURCE_ONLY"

def verify_parent16(P16, P, repo, out, cfg, cfg16, cfg15, cfg13, identity, process):
    root = out / "ci16"
    report = parse(read(root / "FINAL_REPORT.json"))
    command = ["/usr/bin/python3", "-I", "-S", "-B",
               str(repo / relative(cfg["original_ci16"]["namespace"]) / "RUN_CI16.py"),
               "--repository", str(repo), "--output", str(root)]
    need(process["command"] == command and process["exit_code"] == 0
         and process["output_complete"] and process["identity"] == identity
         and process["cwd"] == str(repo), "actual complete unchanged CI16 process")
    actual = parse(P.local_pin(out, process["record"]))
    need(actual == {k: v for k, v in process.items() if k != "record"},
         "actual current CI16 coordinator record")
    request = parse(P.local_pin(out, actual["request"]))
    need(request["argv"] == command and request["identity"] == identity
         and request["cwd"] == str(repo) and request["stdin"] is None
         and request["all_sixteen_stage_budgets_unchanged"] is True,
         "original16 coordinator request")
    P.local_pin(out, actual["stdout"])
    P.local_pin(out, actual["stderr"])
    need(report["status"] == cfg["original_ci16"]["expected_status"]
         and report["identity"] == identity, "current original16 outcome and identity")
    names = [x["name"] for x in cfg13["stages"] + cfg15["stages"] + cfg16["stages"]]
    stages = report["stages"]
    need(len(stages) == len(names) == 16
         and [x["name"] for x in stages] == names
         and all(x["status"] == "PASS" for x in stages), "all sixteen actual stage results")
    previous, binding = P16.verify_parent15(
        P, repo, root, cfg16, cfg15, cfg13, identity, report["original15"]["process"])
    need(binding == report["original15"] and previous["stages"] == stages[:15],
         "complete original15 receipt and proof replay")
    declaration, row = cfg16["stages"][0], stages[15]
    argv = P.bind_arguments(declaration, repo, root)
    control = parse(P.local_pin(root, row["control"]))
    need(control["argv"] == argv and control["cwd"] == str(repo)
         and control["timeout_seconds"] == 180
         and control["memory_max_bytes"] == 2147483648
         and control["dependencies"] == declaration["dependencies"]
         and control["new_CI_execution"] is True
         and control["original_job_restarted"] is False
         and row["actual_execution"] is True, "unchanged actual census source command")
    P.verify_receipt(row["receipt"], root, argv, 180, 2147483648, repo, identity)
    _, census_files = P.verify_package(repo, cfg16["census"])
    current = P16.verify_census(P, repo, root, cfg16, census_files)
    need(current == row["integration"] and report["source_index"] == current["source_index"],
         "complete original16 census proof replay")
    need(report["stage_states"] == {"original15": "PASS", declaration["name"]: "PASS"}
         and report["original_fifteen_stage_program_unmodified"] is True
         and report["all_original14_limits_unchanged"] is True
         and report["all_fixed_package_and_workflow_bytes_unchanged"] is True,
         "preserved complete original16 contract")
    for name in ("compiler_executed", "linker_executed", "native_executed",
                 "Torch_executed", "historical_qualification_transferred",
                 "original_jobs_restarted"):
        need(report[name] is False, "parent source-only scope " + name)
    need(report["actual_cold"] is None and report["actual_native"] is None
         and report["full_SOURCE_admission"] is None, "no transferred native admission")
    artifacts = P.verify_artifacts(root, report)
    return report, dict(report=entry(root / "FINAL_REPORT.json"), process=process,
                        artifacts=artifacts, original_stage_count=16,
                        original_program_unchanged=True, original_workflows_unchanged=True,
                        all_sixteen_original_receipts_reverified=True)

def whole_edit(before, after, edits):
    text = before.decode()
    for row in edits:
        need(text.count(row["before"]) == 1, "unique complete source forward edit")
        text = text.replace(row["before"], row["after"], 1)
    need(text.encode() == after, "whole source forward equality")
    for row in reversed(edits):
        need(text.count(row["after"]) == 1, "unique complete source inverse edit")
        text = text.replace(row["after"], row["before"], 1)
    need(text.encode() == before, "whole source inverse equality")

def endpoint(row, field="text"):
    raw = row[field].encode()
    need(pin(raw) == ident(row), "complete function endpoint identity")
    return raw

def complete_inverse(P, root, declaration, old_index, new_index, before, after, schema):
    inverse = P.packed_json(root, declaration)
    need(inverse["schema"] == schema and inverse["before_index"] == old_index
         and inverse["after_index"] == new_index and inverse["whole_forward_inverse"] is True,
         "complete inverse index binding")
    for role, _, size in GROUPS:
        rows = inverse["groups"][role]
        need(len(rows) == size and set(rows) == set(before[role]) == set(after[role]),
             "complete110 inverse membership")
        for name, row in rows.items():
            b, a = row["before_utf8"].encode(), row["after_utf8"].encode()
            need(b == before[role][name] and a == after[role][name]
                 and pin(b) == row["before"] and pin(a) == row["after"],
                 "whole inverse original/current member")
    return inverse

def source_units(builder, source, virtual_root):
    manifest = parse(source[MANIFEST])
    def read_member(path, expected_sha=None):
        path = Path(path)
        need(path.is_absolute() and virtual_root in path.parents, "bounded virtual source path")
        name = path.relative_to(virtual_root).as_posix()
        need(name in source, "declared complete source member")
        raw = source[name]
        need(expected_sha is None or pin(raw)["sha256"] == expected_sha,
             "complete unit expected identity")
        return raw
    return builder.check_sources(manifest, virtual_root / SOURCE_ROOT, read_member)

def verify_combined_at(P, repo, old_root, new_root, cfg, files):
    package = repo / relative(cfg["source"]["namespace"])
    frozen_parent = parse(files["EXPECTED_PARENT_INDEX.json"])
    frozen_child = parse(files["EXPECTED_SOURCE_INDEX.json"])
    frozen_failed = parse(files["FAILED5C2_SOURCE_INDEX.json"])
    old, before, old_pin = P.profiles(old_root, frozen_parent, cfg["limits"])
    new, after, new_pin = P.profiles(new_root, frozen_child, cfg["limits"])
    report, handoff = (parse(read(new_root / name)) for name in ("REPORT.json", "HANDOFF.json"))
    need(new["parent_index"] == old_pin and report["parent_index"] == old_pin
         and report["status"] == handoff["status"] == SOURCE_STATUS
         and report["index"] == report["source_index"] == handoff["source_index"] == new_pin
         and report["assembly"] == handoff["assembly"] == str(new_root / "candidate"),
         "exact current combined source endpoints")
    for name in ("complete82_forward_inverse", "complete28_unchanged",
                 "all64_original14_passed", "all_inputs_unchanged",
                 "other4451_functions_unchanged", "two_application_orders_identical",
                 "all4453_and64_native_ssa_passed", "failed5c2_and_failed_cold_preserved"):
        need(report[name] is True, "original combined source invariant " + name)
    for name in ("compiler_executed", "native_executed", "Torch_executed",
                 "old_native_qualification_transferred"):
        need(report[name] is False, "combined source-only scope " + name)
    for document in (report, handoff):
        need(document["actual_cold"] is None and document["actual_native"] is None
             and document["full_SOURCE_admission"] is None, "no native/full contract transfer")
    need(report["counts_before"] == {k: old[k] for k in COUNT_KEYS}
         and report["counts_after"] == {k: new[k] for k in COUNT_KEYS}
         and report["limits"] == cfg["limits"] and report["original_native_ssa_limit"] == 2047
         and new["functions"] == old["functions"] == 4453
         and new["blocks"] == old["blocks"] + 4
         and new["instructions"] == old["instructions"] + 46
         and new["external_calls"] == old["external_calls"] + 4
         and new["unit_count"] == old["unit_count"] == 64,
         "fixed two-function HIA increment and unchanged original limits")
    view, query, ssa = (parse(files[n]) for n in ("VIEW_SPEC.json", "QUERY_SPEC.json", "SSA_SPEC.json"))
    vb, va = view["before_utf8"].encode(), view["after_utf8"].encode()
    need(pin(vb) == view["before"] and pin(va) == view["after"], "whole view endpoints")
    whole_edit(vb, va, view["edits"])
    qb, qi, qa = endpoint(query["whole_before"]), endpoint(query["whole_after"]), endpoint(ssa["whole_after"])
    need(endpoint(ssa["whole_before"]) == qi, "exact original-query/SSA join")
    whole_edit(qb, qi, query["exact_edits"])
    whole_edit(qi, qa, ssa["exact_edits"])
    transforms = [(view["function"], OWNER, vb, va), (query["function"], QUERY_OWNER, qb, qa)]
    expected_changed = {RUNTIME, MANIFEST, OWNER, QUERY_OWNER}
    changed = {n for n in before["source82"] if before["source82"][n] != after["source82"][n]}
    need(changed == expected_changed == set(report["changed_files"])
         and report["changed_functions"] == [view["function"], query["function"]],
         "exact four physical files and two functions")
    for path in (RUNTIME, OWNER, QUERY_OWNER):
        forward = before["source82"][path]
        for name, owner, b, a in transforms:
            if path in (RUNTIME, owner):
                need(forward.count(b) == 1, "unique complete source preimage")
                forward = forward.replace(b, a, 1)
        need(forward == after["source82"][path], "complete combined source forward")
        reverse = after["source82"][path]
        for name, owner, b, a in reversed(transforms):
            if path in (RUNTIME, owner):
                need(reverse.count(a) == 1, "unique complete source postimage")
                reverse = reverse.replace(a, b, 1)
        need(reverse == before["source82"][path], "complete combined source inverse")
    reverse_order = before["source82"][RUNTIME]
    for name, owner, b, a in reversed(transforms):
        need(reverse_order.count(b) == 1, "independent transform order")
        reverse_order = reverse_order.replace(b, a, 1)
    need(reverse_order == after["source82"][RUNTIME], "both complete application orders")
    bf, af = P.full_functions(before["source82"][RUNTIME]), P.full_functions(after["source82"][RUNTIME])
    overrides = {name: a for name, owner, b, a in transforms}
    need(set(bf) == set(af) and all(af[n] == overrides.get(n, b) for n, b in bf.items()),
         "all other4451 whole functions unchanged")
    for role, _, _ in GROUPS:
        if role != "source82":
            need(before[role] == after[role], "all28 complete clients unchanged")
    complete_inverse(P, new_root, report["full_source_inverse"], old, new, before, after,
                     "r47.half-saved-query-and-view-release.complete-source82-client28-inverse.v1")
    need(report["inverse"] == handoff["full_source_inverse"] == report["full_source_inverse"],
         "original inverse reference")
    final_spec = parse(P.local_pin(new_root, report["query_final_spec"]))
    need(final_spec["schema"] == "r47.half-saved-query.original-and-ssa-composition.v1"
         and final_spec["function"] == query["function"] and final_spec["owner"] == QUERY_OWNER
         and final_spec["parent_index"] == old_pin and final_spec["whole_forward_inverse"] is True
         and endpoint(final_spec["whole_before"]) == qb
         and endpoint(final_spec["whole_intermediate"]) == qi
         and endpoint(final_spec["whole_after"]) == qa
         and final_spec["original_edits"] == query["exact_edits"]
         and final_spec["ssa_edits"] == ssa["exact_edits"], "complete final query composition")
    need(pin(before["source82"][BUILDER]) == cfg["builder"]
         and before["source82"][BUILDER] == after["source82"][BUILDER],
         "unchanged complete original builder")
    builder = module("_ci17_original64_source_parser", before["source82"][BUILDER],
                     old_root / "candidate/source82" / BUILDER)
    need(builder.LIMITS == cfg["limits"], "all original14 limits")
    failed = {role: dict(values) for role, values in after.items()}
    for path in (RUNTIME, QUERY_OWNER):
        need(failed["source82"][path].count(qa) == 1, "final query in physical member")
        failed["source82"][path] = failed["source82"][path].replace(qa, qi, 1)
    def projected_manifest(source):
        m = copy.deepcopy(parse(before["source82"][MANIFEST]))
        m["name"] = "current96_half_saved_query_and_view_release_r47_v1"
        parsed = builder.parse_source(source[RUNTIME])
        m["runtime"].update(sha256=pin(source[RUNTIME])["sha256"],
                            **{k: parsed[k] for k in ("functions", "blocks", "instructions")})
        m.pop("expected_native_sha256", None)
        changed_units = []
        for row in m["units"]:
            path = SOURCE_ROOT + row["path"]
            if path in (OWNER, QUERY_OWNER):
                row["sha256"] = pin(source[path])["sha256"]
                row.pop("expected_object_sha256", None)
                changed_units.append(path)
        need(set(changed_units) == {OWNER, QUERY_OWNER}, "two original owner manifest entries")
        return encode(m)
    need(projected_manifest(after["source82"]) == after["source82"][MANIFEST],
         "exact current manifest projection")
    failed["source82"][MANIFEST] = projected_manifest(failed["source82"])
    for role, _, size in GROUPS:
        need(len(failed[role]) == size and set(failed[role]) == set(frozen_failed[role]),
             "all110 reconstructed original failed members")
        for name, body in failed[role].items():
            need(pin(body) == ident(frozen_failed[role][name]), "whole original failed-source pin")
    failed_inverse = complete_inverse(
        P, new_root, report["failed5c2_inverse"], frozen_failed, new, failed, after,
        "r47.failed5c2-to-ssa-corrected-source.complete110-inverse.v1")
    need(failed_inverse["failed_cold"] == ssa["failed_cold"]
         and failed_inverse["old_cold_qualification_transferred"] is False
         and {n for n in failed["source82"] if failed["source82"][n] != after["source82"][n]}
             == {RUNTIME, MANIFEST, QUERY_OWNER},
         "exact three-file failed-source/SSA repair delta")
    old_raw, old_units, old_summary = source_units(
        builder, before["source82"], old_root / "candidate/source82")
    new_raw, new_units, new_summary = source_units(
        builder, after["source82"], new_root / "candidate/source82")
    failed_raw, failed_units, failed_summary = source_units(
        builder, failed["source82"], new_root / "reconstructed-failed/source82")
    need(old_summary["module_dependencies"] == new_summary["module_dependencies"]
         == failed_summary["module_dependencies"], "complete original64 dependency graph")
    original_parsed, current_parsed = builder.parse_source(old_raw), builder.parse_source(new_raw)
    need(original_parsed["signatures"] == current_parsed["signatures"]
         and len(original_parsed["definitions"]) == len(current_parsed["definitions"]) == 4453,
         "all aggregate function ABIs")
    proof = parse(P.local_pin(new_root, report["unit_proof"]))
    need(proof["limits"] == cfg["limits"] and proof["before"] == old_summary
         and proof["after"] == new_summary and len(proof["units"]) == 64,
         "current whole original64 unit proof")
    old_calls = new_calls = 0
    for (be, bb, bp), (ae, ab, ap), row in zip(old_units, new_units, proof["units"]):
        need(be["name"] == ae["name"] == row["name"] and be["path"] == ae["path"],
             "complete original64 unit order")
        need(bp["signatures"] == ap["signatures"] and bp["imports"] == ap["imports"]
             and bp["exports"] == ap["exports"] and set(bp["definitions"]) == set(ap["definitions"]),
             "all64 complete ABI/import/export identities")
        need(row["before"] == pin(bb) and row["after"] == pin(ab)
             and row["functions"] == ap["functions"] and row["signatures"] == len(ap["signatures"])
             and row["blocks"] == ap["blocks"] and row["instructions"] == ap["instructions"]
             and row["imports_exports_ABIs_identical"] is True,
             "unit proof agrees with actual full parser")
        old_calls += sum(x.decode() in bp["imports"] for x in builder.CALL.findall(bb))
        new_calls += sum(x.decode() in ap["imports"] for x in builder.CALL.findall(ab))
        if SOURCE_ROOT + be["path"] not in (OWNER, QUERY_OWNER):
            need(bb == ab, "other62 complete units unchanged")
    need((old_calls, new_calls) == (old["external_calls"], new["external_calls"]),
         "actual complete external-call counts")
    guard = module("_ci17_original_native_ssa_supplement",
                   files["NATIVE_SSA_CAPACITY_GUARD.py"], package / "NATIVE_SSA_CAPACITY_GUARD.py")
    ssa_rows = P.packed_json(new_root, report["native_ssa_proof"])
    need(set(ssa_rows) == {"parent", "failed5c2", "candidate"}, "all three original SSA populations")
    expected_ssa = {}
    for name, raw, units in (("parent", old_raw, old_units),
                             ("failed5c2", failed_raw, failed_units),
                             ("candidate", new_raw, new_units)):
        actual = guard.verify(builder, raw, units, files["SSA_CHECK.original.py"], files["SSA_PROFILE.json"])
        need(actual == ssa_rows[name], "all original-checker and independent SSA counts: " + name)
        need(actual["aggregate_functions"] == 4453 and actual["unit_function_instances"] == 4481
             and actual["units"] == 64 and actual["limit_highest_slot"] == 2047,
             "every aggregate and unit definition accounted")
        expected_ssa[name] = actual
    need(expected_ssa["parent"]["status"] == expected_ssa["candidate"]["status"]
         == "PASS_ORIGINAL_NATIVE_SSA_CAPACITY"
         and expected_ssa["parent"]["maximum_highest_slot"] == 1969
         and expected_ssa["candidate"]["maximum_highest_slot"] == 2047
         and expected_ssa["failed5c2"]["status"] == "FAIL_ORIGINAL_NATIVE_SSA_CAPACITY"
         and expected_ssa["failed5c2"]["maximum_highest_slot"] == 2055,
         "preserved original failure and corrected compiler capacity")
    rejected = expected_ssa["failed5c2"]["violations"]
    need(len(rejected) == 2
         and {x["scope"] for x in rejected} == {"aggregate", "unit"}
         and all(x["function"] == query["function"] and x["highest_slot"] == 2055 for x in rejected),
         "exact original failed query in aggregate and owning unit")
    counts = dict(parent_max=1969, failed5c2_max=2055, candidate_max=2047,
                  aggregate_functions=4453, unit_function_instances=4481)
    need(report["native_ssa_counts"] == handoff["native_ssa_counts"] == counts,
         "actual complete SSA summary")
    equivalence = module("_ci17_exact_query_ssa_equivalence",
                         files["SSA_VERIFY.py"], package / "SSA_VERIFY.py")
    actual_equivalence = equivalence.verify(qi, qa, ssa, files["SSA_CHECK.original.py"], files["SSA_PROFILE.json"])
    need(actual_equivalence == parse(P.local_pin(new_root, report["query_ssa_equivalence"])),
         "complete query predicate/edge/call equivalence")
    for name, expected in cfg["recorded_proofs"].items():
        need(pin(P.local_pin(new_root, report[name])) == expected,
             "complete unchanged deterministic source proof " + name)
    view_proof = parse(P.local_pin(new_root, report["proof"]))
    query_proof = parse(P.local_pin(new_root, report["query_model_proof"]))
    need(view_proof["status"] == "PASS_ACTUAL_CASE400_RAW_SOURCE_MODEL"
         and view_proof["control_count"] == 177 and view_proof["negative_controls"] == 165
         and view_proof["all_raw_tables_and_descriptors_exact"] is True
         and view_proof["original_structure_result"] == 0
         and view_proof["candidate_structure_result"] == 1
         and view_proof["native_executed"] is False, "actual raw-owner model and177 controls")
    need(query_proof["status"] == "PASS_BOUNDED_QUERY_AND_UNCHANGED_HOLD_READER_SOURCE_MODEL_ONLY"
         and query_proof["constructed_control_count"] == 201
         and query_proof["old_f32_f64_complete_result_and_primitive_trace_equal"] == 132
         and query_proof["named_positive"] == 60 and query_proof["named_negative"] == 56
         and query_proof["original397_before_status"] == 7
         and query_proof["original397_after_modeled_payload"] == [1, 1, 0, 6, 2]
         and query_proof["native_executed"] is False,
         "unchanged original query model related by exact SSA equivalence")
    need(pin(files["FAILED_COLD_BUILD.original.json"]) == ident(ssa["failed_cold"]["build"]),
         "whole original failed compiler report")
    failed_build = parse(files["FAILED_COLD_BUILD.original.json"])
    need(failed_build["status"] == "FAIL"
         and failed_build["error"] == "native tool refused: scan3920v1_27"
         and len(failed_build["processes"]) == 29 and len(failed_build["units"]) == 28
         and failed_build["processes"][-1] == ssa["failed_cold"]["process"]
         and failed_build["processes"][-1]["exit_code"] == 2,
         "unchanged actual cold rejection remains a failure")
    for name in ("full_source_inverse", "proof", "query_model_proof", "query_structure_proof",
                 "release_lifecycle_binding", "unit_proof", "native_ssa_proof",
                 "query_ssa_equivalence", "query_final_spec", "failed5c2_inverse"):
        need(handoff[name] == report[name], "all report/handoff proof identities " + name)
    lifecycle = parse(files["RELEASE_LIFECYCLE.json"])
    evidence = parse(files["QUERY_EVIDENCE.json"])
    need(ident(lifecycle["runtime"]) == pin(old_raw)
         and ident(evidence["runtime"]) == pin(old_raw), "original complete dependency runtime")
    for rows, field in ((lifecycle["functions"], "whole_utf8"), (evidence["functions"], "text")):
        for name, row in rows.items():
            body = endpoint(row, field)
            need(bf[name] == af[name] == body, "whole unchanged dependency function " + name)
    for row in (view["validator"], view["release_existing"]):
        need(bf[row["name"]] == af[row["name"]] == endpoint(row, "whole_utf8"),
             "unchanged original saved-holder validator and release")
    release = parse(P.local_pin(new_root, report["release_lifecycle_binding"]))
    need(release["complete_runtime"] == pin(old_raw)
         and ident(release["complete_contracts"]) == pin(files["RELEASE_LIFECYCLE.json"])
         and ident(release["original_readonly_route"]) == pin(files["GC_ROUTE.json"])
         and release["recorded_route"] == parse(files["GC_ROUTE.json"])
         and release["all_contract_bodies_equal_original_runtime"] is True
         and release["all_lifecycle_bodies_unchanged_in_candidate"] is True
         and release["actual_final_hold_drop_qualified"] is False
         and release["native_executed"] is False, "unaltered release lifecycle model scope")
    portable = module("_ci17_exact_portable_source_projection", files["materialize.py"],
                      package / "materialize.py")
    relocation = parse(P.local_pin(new_root, report["portable_index_binding"]))
    labels = cfg["portable_projection_labels"]
    need(handoff["portable_index_binding"] == report["portable_index_binding"]
         and relocation["actual_parent_index"] == old_pin
         and relocation["actual_parent_assembly"] == str(old_root / "candidate")
         and relocation["parent_projection"] == portable.portable_index(old, frozen_parent, labels["parent"])
         and relocation["output_projection"] == portable.portable_index(new, frozen_child, labels["output"])
         and relocation["original_indexes_rewritten"] is False
         and relocation["all110_parent_bytes_read"] is True
         and relocation["all110_result_bytes_read"] is True,
         "explicit complete source locator projection")
    virtual = parse(P.local_pin(new_root, report["virtual_failed_inputs"]))
    need(handoff["virtual_failed_inputs"] == relocation["virtual_failed_inputs"]
         == report["virtual_failed_inputs"]
         and virtual["schema"] == "r47.portable-failed5c2-input-reconstruction.v1"
         and virtual["original_indexes_rewritten"] is False
         and virtual["exact110_content_identities_rebuilt"] is True
         and virtual["original_cold_record_copied_byte_exact"] is True
         and virtual["compiler_executed"] is False and virtual["native_executed"] is False
         and relocation["all_inputs_are_real_physical_paths"] is True
         and report["all_inputs_are_real_physical_paths"] is True,
         "explicit historical inputs and genuine current physical reads")
    need(virtual["failed_source_index"] == dict(path=str(package / "FAILED5C2_SOURCE_INDEX.json"),
                                               **pin(files["FAILED5C2_SOURCE_INDEX.json"])),
         "complete unchanged failed index file")
    mapping = virtual["mapping"]
    expected_keys = {e["path"] for role, _, _ in GROUPS for e in frozen_failed[role].values()}
    expected_keys.add(ssa["failed_cold"]["build"]["path"])
    need(len(mapping) == 111 and set(mapping) == expected_keys, "exact111 historical input mapping")
    for role, directory, _ in GROUPS:
        for name, record in frozen_failed[role].items():
            row = mapping[record["path"]]
            path = new_root / "reconstructed-failed5c2-inputs" / directory / relative(name)
            need(row["recorded"] == record and row["group"] == role and row["name"] == name
                 and row["reconstructed"] == dict(path=str(path), **pin(failed[role][name]))
                 and read(path, record) == failed[role][name],
                 "every reconstructed original input is exact and actually read")
    build_row = mapping[ssa["failed_cold"]["build"]["path"]]
    need(build_row["recorded"] == ssa["failed_cold"]["build"]
         and build_row["group"] == "historical_cold_metadata" and build_row["name"] == "build.json"
         and build_row["reconstructed"] == dict(path=str(package / "FAILED_COLD_BUILD.original.json"),
                                                 **pin(files["FAILED_COLD_BUILD.original.json"])),
         "byte-exact historical failed build copy")
    for name, expected in report["all_inputs"].items():
        path = Path(name)
        need(any(root == path or root in path.parents for root in (package, old_root, new_root)),
             "current source input confined to package/parent/output")
        read(path, expected)
    need(report["all_inputs"][str(old_root / "STATIC_SOURCE_INDEX.json")] == ident(old_pin)
         and all(report["all_inputs"][row["reconstructed"]["path"]] == ident(row["recorded"])
                 for row in mapping.values()),
         "all original111 reconstructed inputs retained as real physical reads")
    return dict(parent_index=old_pin, source_index=new_pin,
                report=entry(new_root / "REPORT.json"), handoff=entry(new_root / "HANDOFF.json"),
                portable_index_binding=report["portable_index_binding"],
                virtual_failed_inputs=report["virtual_failed_inputs"],
                inverse=report["full_source_inverse"], failed_source_inverse=report["failed5c2_inverse"],
                original64_abi_dag=report["unit_proof"], native_ssa_proof=report["native_ssa_proof"],
                query_ssa_equivalence=report["query_ssa_equivalence"],
                complete110_identity_equal_to_recorded=True, both_complete110_inverses_replayed=True,
                all28_clients_unchanged=True, other62_units_unchanged=True,
                all4453_function_ABIs_unchanged=True, native_ssa_counts=counts,
                query_model_controls=201, old_float_trace_equivalences=132,
                view_model_controls=177, view_expected_zero_results=165,
                counts={key: new[key] for key in COUNT_KEYS}, actual_cold=None, actual_native=None)

def verify_combined(P, repo, out, cfg, files):
    return verify_combined_at(P, repo, out / "ci16/census", out / "repair", cfg, files)

def run_parent16(command, repo, out, identity):
    stdout_path, stderr_path = out / "CI16.stdout.log", out / "CI16.stderr.log"
    started = time.time_ns()
    request = put(out / "CI16_COORDINATOR_REQUEST.json",
                  dict(argv=command, cwd=str(repo), stdin=None, identity=identity,
                       environment_mode="inherit actual GitHub Actions step environment",
                       all_sixteen_stage_budgets_unchanged=True,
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
    result = dict(schema="r47.ci17.unchanged-ci16-coordinator.v1", request=request,
                  command=command, cwd=str(repo), identity=identity,
                  started_time_ns=started, finished_time_ns=time.time_ns(),
                  exit_code=process.returncode, output_complete=True,
                  stdout=entry(stdout_path), stderr=entry(stderr_path),
                  original_program_unchanged=True, stage_limits_replaced=False)
    result["record"] = put(out / "CI16_COORDINATOR_ACTUAL.json", result)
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
         and repo not in out.parents and out not in repo.parents, "fresh output outside checkout")
    out.mkdir(parents=True)
    result = dict(schema="r47.ci17.original16-plus-half-saved-query-release-ssa.v1",
                  status="PREPARING", stages=[], started_time_ns=time.time_ns(),
                  initial_capacity=capacity(out), new_CI_execution=True,
                  historical_qualification_transferred=False, original_jobs_restarted=False,
                  compiler_executed=False, linker_executed=False, native_executed=False,
                  Torch_executed=False, actual_cold=None, actual_native=None, full_SOURCE_admission=None)
    fixed = {}
    try:
        lock_raw = read(code / "LOCK.json")
        manifest_raw = read(code / "PACKAGE_MANIFEST.json", parse(lock_raw)["manifest"])
        manifest = parse(manifest_raw)
        need(members(code) == set(manifest["files"]) | {"PACKAGE_MANIFEST.json", "LOCK.json"},
             "exact new CI17 package membership")
        for name, expected in manifest["files"].items():
            raw = read(code / relative(name), expected)
            fixed[str(code / name)] = pin(raw)
            if name.endswith(".py"):
                ast.parse(raw, filename=name)
        fixed[str(code / "LOCK.json")] = pin(lock_raw)
        fixed[str(code / "PACKAGE_MANIFEST.json")] = pin(manifest_raw)
        cfg = parse(read(code / "INPUTS.json"))
        need(cfg["schema"] == "r47.ci17.inputs.v1" and cfg["original_stage_count"] == 16
             and cfg["stage_count"] == 17 and len(cfg["stages"]) == 1
             and len(cfg["limits"]) == 14, "exact additive17-stage source contract")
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
        sudo = subprocess.run(["/usr/bin/sudo", "-n", "true"], capture_output=True, timeout=10)
        need(sudo.returncode == 0, "real bounded transient systemd execution required")
        result.update(identity=identity, host=dict(uname=list(os.uname()), python=sys.version,
                                                   executable=sys.executable))
        parent_code = repo / relative(cfg["original_ci16"]["namespace"])
        parent_raw = read(parent_code / "RUN_CI16.py", cfg["original_ci16"]["files"]["RUN_CI16.py"])
        P16 = module("_ci17_frozen_original16_readers", parent_raw, parent_code / "RUN_CI16.py")
        cfg16 = parse(read(parent_code / "INPUTS.json", cfg["original_ci16"]["files"]["INPUTS.json"]))
        p15_code = repo / relative(cfg16["original_ci15"]["namespace"])
        P = module("_ci17_frozen_original15_readers",
                   read(p15_code / "RUN_CI15.py", cfg16["original_ci15"]["files"]["RUN_CI15.py"]),
                   p15_code / "RUN_CI15.py")
        parent_code, parent_files = P.verify_package(repo, cfg["original_ci16"])
        source_code, source_files = P.verify_package(repo, cfg["source"])
        p15_code, p15_files = P.verify_package(repo, cfg16["original_ci15"])
        cfg15 = parse(p15_files["INPUTS.json"])
        p13_code, p13_files = P.verify_package(repo, cfg15["original_ci13"])
        cfg13 = parse(p13_files["INPUTS.json"])
        for folder, bodies in ((parent_code, parent_files), (source_code, source_files),
                               (p15_code, p15_files), (p13_code, p13_files)):
            for name, raw in bodies.items():
                fixed[str(folder / name)] = pin(raw)
        for declaration in cfg["preserved_workflows"] + [cfg["workflow"]]:
            path = repo / relative(declaration["path"])
            fixed[str(path)] = pin(read(path, declaration))
        preserved = parse(read(code / "PRESERVED_ORIGINAL16.json"))
        need(preserved["whole_run_utf8"].encode() == parent_files["RUN_CI16.py"]
             and preserved["whole_inputs_utf8"].encode() == parent_files["INPUTS.json"]
             and preserved["whole_workflow_utf8"].encode()
                 == read(repo / relative(cfg16["workflow"]["path"]), cfg16["workflow"])
             and preserved["all_original_files"] == cfg["original_ci16"]["files"]
             and preserved["old_file_edits"] == [] and preserved["added_stage"] == cfg["stages"][0],
             "complete original16 source/workflow preservation")
        need(cfg16["original_stage_count"] == 15 and cfg16["stage_count"] == 16
             and cfg15["stage_count"] == 15 and cfg15["original_stage_count"] == 13
             and len(cfg13["stages"]) == 13 and len(cfg15["stages"]) == 2
             and len(cfg16["stages"]) == 1
             and cfg16["stage_budget_sum_seconds"] == 3180
             and sum(x["timeout_seconds"] for x in cfg13["stages"] + cfg15["stages"] + cfg16["stages"]) == 3180
             and cfg["limits"] == cfg16["limits"] == cfg15["limits"] == cfg13["limits"],
             "all original16 stage budgets and14 limits unchanged")
        declaration = cfg["stages"][0]
        need(declaration["name"] == "half-saved-query-release-ssa"
             and declaration["dependencies"] == ["original16"]
             and declaration["timeout_seconds"] == 180
             and declaration["memory_max_bytes"] == 2147483648
             and declaration["output"] == "repair"
             and declaration["expected_status"] == SOURCE_STATUS
             and cfg["stage_budget_sum_seconds"] == 3360
             and cfg["workflow_timeout_minutes"] == cfg16["workflow_timeout_minutes"] == 60,
             "one additional180s/2GiB source stage and original60-minute job ceiling")
        need(pin(source_files["EXPECTED_PARENT_INDEX.json"]) == cfg["expected_parent_index"]
             and pin(source_files["EXPECTED_SOURCE_INDEX.json"]) == cfg["expected_source_index"],
             "exact published source endpoints")
        original = source_files[cfg["controller_preimage_file"]]
        revision = parse(source_files["PORTABLE_ENTRY_INVERSE.json"])
        need(pin(original) == cfg["original_source_controller"]
             and revision["before"]["whole_utf8"].encode() == original
             and ident(revision["before"]) == pin(original)
             and revision["after"]["whole_utf8"].encode() == source_files["materialize.py"]
             and ident(revision["after"]) == pin(source_files["materialize.py"]),
             "whole original/portable source controller endpoints")
        whole_edit(original, source_files["materialize.py"], revision["edits"])
        need(pin(p13_files["ORIGINAL_CGROUP_RUNNER.py"]) == cfg["supervisor"]
             and pin(p13_files["STAGE_ENTRY.py"]) == cfg["observer"]
             and cfg16["supervisor"] == cfg["supervisor"]
             and cfg16["observer"] == cfg["observer"], "unchanged real cgroup supervisor/observer")
        helper = module("_ci17_original_cgroup_supervisor", p13_files["ORIGINAL_CGROUP_RUNNER.py"],
                        p13_code / "ORIGINAL_CGROUP_RUNNER.py")
        need(callable(helper.run_bounded), "original bounded stage interface")
        put(out / "INPUTS.json", read(code / "INPUTS.json"))
        put(out / "PRESERVED_ORIGINAL16.json", read(code / "PRESERVED_ORIGINAL16.json"))
        put(out / "RESOURCE_BINDINGS.json",
            dict(original_sixteen=cfg13["stages"] + cfg15["stages"] + cfg16["stages"],
                 added_stage=declaration, original_budget_sum_seconds=3180,
                 added_budget_seconds=180, all_stage_budget_sum_seconds=3360,
                 old_workflows_unchanged=True, workflow_timeout_minutes=60,
                 no_stage_budget_replaced_by_job_timeout=True))
        parent_pass = False
        try:
            command = ["/usr/bin/python3", "-I", "-S", "-B",
                       str(parent_code / "RUN_CI16.py"), "--repository", str(repo),
                       "--output", str(out / "ci16")]
            actual = run_parent16(command, repo, out, identity)
            parent_result, binding = verify_parent16(
                P16, P, repo, out, cfg, cfg16, cfg15, cfg13, identity, actual)
            result["original16"] = binding
            result["stages"] = parent_result["stages"]
            parent_pass = True
        except BaseException as error:
            result["original16_control_error"] = dict(
                type=type(error).__name__, text=str(error), traceback=traceback.format_exc())
            path = out / "ci16/FINAL_REPORT.json"
            if path.is_file():
                result["unaccepted_original16_report"] = entry(path)
            result["stages"] = [dict(name=row["name"], status="UNACCEPTED_PARENT_CHAIN",
                                     actual_stage_report_may_exist=True)
                                for row in cfg13["stages"] + cfg15["stages"] + cfg16["stages"]]
        states = {"original16": "PASS" if parent_pass else "FAIL"}
        name = declaration["name"]
        row = dict(name=name, status="PREPARING", dependencies=declaration["dependencies"],
                   timeout_seconds=180, memory_max_bytes=2147483648,
                   initial_capacity=capacity(out), actual_execution=False)
        try:
            if not parent_pass:
                row.update(status="SKIPPED_DEPENDENCY", failed_dependencies=["original16"])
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
                    name, command, None, 180, 2147483648, repo, out, p13_code, identity)
                row.update(receipt=receipt, exit_code=actual["exit_code"])
                P.verify_receipt(receipt, out, command, 180, 2147483648, repo, identity)
                row["integration"] = verify_combined(P, repo, out, cfg, source_files)
                row["status"] = "PASS"
        except BaseException as error:
            row.update(status="FAIL", error=dict(type=type(error).__name__,
                       text=str(error), traceback=traceback.format_exc()))
        finally:
            row.update(finished_time_ns=time.time_ns(), final_capacity=capacity(out))
            result["stages"].append(row)
            states[name] = row["status"]
            put(out / "stage-results" / (name + ".json"), row)
        need(len(result["stages"]) == 17, "all17 actual stage dispositions")
        result["stage_states"] = states
        if all(state == "PASS" for state in states.values()):
            result["status"] = PASS_STATUS
            result["source_index"] = row["integration"]["source_index"]
        else:
            result["status"] = "FAIL_NEW_CI_ORIGINAL16_OR_HALF_SAVED_QUERY_RELEASE_SSA"
        for path, expected in fixed.items():
            read(Path(path), expected)
        result["all_fixed_package_and_workflow_bytes_unchanged"] = True
        result["original_sixteen_stage_program_unmodified"] = True
        result["all_original14_limits_unchanged"] = True
        result["original_native_ssa_limit"] = 2047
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
                dict(schema="r47.ci17.complete-output-index.v1", files=rows,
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
    return 0 if result["status"] == PASS_STATUS else 1

if __name__ == "__main__":
    raise SystemExit(main())
