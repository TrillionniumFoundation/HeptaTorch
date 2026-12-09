#!/usr/bin/env python3
"""Run the original9,680 Threshold matrix with one explicit two-slot tail successor."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import textwrap
import time
import traceback

HERE = Path(__file__).resolve().parent
COMPONENT = HERE.parent
REPOSITORY = COMPONENT.parents[2]
B = REPOSITORY.parent
ORIGINAL = REPOSITORY / "tools/current_runtime/parameterized_threshold_f32/qualify.py"
CONTRACT = HERE / "threshold_successor_contract_v2.json"
HELPER = HERE / "threshold_tail_v2.py"
CLEANUP = HERE / "descriptor_page_cleanup.py"
FUNCTIONS = ("native_f32_empty_byte_offset_live", "so_saved_live",
    "native_parameterized_threshold_unary", "native_parameterized_threshold",
    "native_parameterized_threshold_word", "native_parameterized_threshold_backward",
    "parameterized_threshold_previous_apply_node")
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(value, message):
    if not value:
        raise AssertionError(message)

def read(path, expected=None):
    path = Path(path)
    need(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1,
         "single-link regular input required: " + str(path))
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "input digest changed: " + str(path))
    return raw

def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")

def load(path, name, expected=None):
    raw = read(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def derive(original, contract):
    need(len(original) == contract["original_observer_bytes"]
         and sha(original) == contract["original_observer_sha256"], "complete original observer pin")
    result = original
    for item in contract["changes"]:
        before, after = item["before"].encode(), item["after"].encode()
        need(result.count(before) == 1, "one exact derivation site: " + item["label"])
        result = result.replace(before, after, 1)
    inverse = result
    for item in reversed(contract["changes"]):
        before, after = item["before"].encode(), item["after"].encode()
        need(inverse.count(after) == 1, "one exact inverse site")
        inverse = inverse.replace(after, before, 1)
    need(inverse == original, "whole-file inverse restores every original observer byte")
    old_tree, new_tree = ast.parse(original), ast.parse(result)
    def function_source(raw, tree, name):
        node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
        return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    for name in ("matrix", "geometries", "make_command", "activation", "overflow", "run"):
        need(function_source(original, old_tree, name) == function_source(result, new_tree, name),
             "unchanged original function: " + name)
    def assignment(raw, tree, name):
        n = next(n for n in tree.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))
        return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
    preserved = {}
    for name in ("PAIRS", "KINDS", "EXPECTED_CASES", "EXPECTED_CONTROLS", "ORACLE_CHECKS"):
        a, b = assignment(original, old_tree, name), assignment(result, new_tree, name)
        need(a == b, "unchanged original denominator and oracle declarations")
        preserved[name] = sha(a)
    report = dict(schema="heptatorch.threshold-empty-observer-derivation.v1",
        original_bytes=len(original), original_sha256=sha(original),
        derived_bytes=len(result), derived_sha256=sha(result), edits=contract["changes"],
        whole_file_inverse_exact=True, original_matrix_cases=9680, original_controls=158,
        original_control_slots_replaced=2, assertions_outside_replaced_tail_byte_identical=True,
        preserved_declaration_sha256=preserved,
        existing_source_admission_API_unchanged=True, original_failure_reclassified=False,
        original_path_used_for_dependency_resolution=str(ORIGINAL),
        compiled_code_path_is_recorded_separately=True)
    return result, report

def verify_tail_helper(contract):
    lineage = contract["tail_predecessor"]
    old = read(HERE / "threshold_tail.py", lineage["sha256"])
    need(len(old) == lineage["bytes"], "full original failed tail bytes")
    candidate = old
    for item in lineage["changes"]:
        before, after = item["before"].encode(), item["after"].encode()
        need(candidate.count(before) == 1, "one explicit tail successor site")
        candidate = candidate.replace(before, after, 1)
    need(candidate == read(HELPER, contract["helper_sha256"]), "entire declared tail successor")
    inverse = candidate
    for item in reversed(lineage["changes"]):
        before, after = item["before"].encode(), item["after"].encode()
        need(inverse.count(after) == 1, "one explicit tail inverse site")
        inverse = inverse.replace(after, before, 1)
    need(inverse == old, "complete failed predecessor tail restored byte for byte")
    read(CLEANUP, contract["cleanup_sha256"])
    return dict(schema="heptatorch.threshold-tail-page-cleanup-derivation.v1",
        original_tail_sha256=sha(old), successor_tail_sha256=sha(candidate),
        original_tail_bytes=len(old), successor_tail_bytes=len(candidate),
        edits=lineage["changes"], whole_file_inverse_exact=True,
        original_full_failure_reclassified=False, native_source_changed=False,
        full9680_matrix_and_other_original_assertions_unchanged=True,
        original_tail_expected_denominators_unchanged=True,
        cleanup_sha256=contract["cleanup_sha256"])


def native_admission(parent, candidate, supplied=None):
    contract = json.loads(read(CONTRACT))
    project = load(COMPONENT / "project.py", "threshold_saved_lifetime_project",
                   contract["native_project_sha256"])
    frozen = project.project(parent)
    need(sha(frozen) == contract["default_native_source_sha256"], "complete3508 predecessor source")
    fixed_bodies, actual_bodies = project.bodies(frozen), project.bodies(candidate)
    for name in FUNCTIONS:
        need(name in actual_bodies and actual_bodies[name] == fixed_bodies[name],
             "complete SavedTensor/Threshold body must survive: " + name)
    if supplied is None:
        need(candidate == frozen, "default exact3508 source")
        proof = project.verify(parent, candidate)
    else:
        proof = supplied(parent, candidate)
        need(isinstance(proof, dict) and proof["source_sha256"] == sha(candidate),
             "supplied complete candidate source proof binds the actual source")
        need(proof.get("complete_source_inverse_chain_verified") is True
             or proof.get("whole_source_inverse_verified") is True,
             "supplied callback must prove the whole-source inverse")
    return dict(schema="heptatorch.threshold-empty-observer-native-admission.v1",
        actual_source_sha256=sha(candidate), source_sha256=sha(candidate),
        default3508_source_sha256=sha(frozen), supplied_callback_used=supplied is not None,
        fixed_native_body_sha256={name:sha(fixed_bodies[name]) for name in FUNCTIONS},
        native_execution_performed=False, qualification_transferred=False, source_proof=proof)

def freeze_sources(args, contract):
    paths = [Path(__file__).resolve(), CONTRACT, HELPER, CLEANUP, ORIGINAL,
             HERE / "threshold_tail.py", HERE / "threshold_successor.py",
             HERE / "threshold_successor_contract.json",
             ORIGINAL.with_name("ci.py"), COMPONENT / "project.py",
             COMPONENT / "saved_live.hepta", COMPONENT / "source-contract.json",
             COMPONENT / "source-review.json", args.parent_source, args.install_report,
             args.build / "runtime.hepta", args.build / "build.json",
             args.second_build / "runtime.hepta", args.second_build / "build.json",
             args.predecessor_build / "runtime.hepta", args.predecessor_build / "build.json",
             args.repository / "tests/pinned_reference_custody.py",
             args.repository / "tests/pytorch_oracle.py"]
    project = load(COMPONENT / "project.py", "threshold_saved_source_inventory",
                   contract["native_project_sha256"])
    watched = dict(project.verify_inputs(args.repository))
    watched.update({p:read(p) for p in paths})
    directory = args.output / "successor-source-inputs"
    directory.mkdir()
    entries = []
    for path, raw in sorted(watched.items(), key=lambda item:str(item[0])):
        digest = sha(raw)
        saved = directory / (digest + ".bin")
        if saved.exists():
            need(saved.read_bytes() == raw, "duplicate source digest exact bytes")
        else:
            saved.write_bytes(raw)
        entries.append(dict(path=str(path), bytes=len(raw), sha256=digest,
            snapshot=str(saved.relative_to(args.output))))
    save(args.output / "successor-source-input-manifest.json", entries)
    return watched

def module_for(args, contract, derived):
    target = args.output / "derived-qualify.py"
    target.write_bytes(derived)
    helper = load(HELPER, "threshold_explicit_empty_tail", contract["helper_sha256"])
    namespace = dict(__name__="threshold_original_with_explicit_empty_tail",
        __file__=str(ORIGINAL), _empty_tail_successor=helper.run)
    exec(compile(derived, str(target), "exec", dont_inherit=True, optimize=0), namespace)
    need(namespace["HERE"] == ORIGINAL.parent, "original dependency closure is unchanged")
    return namespace, helper

def nested_helpers(original, namespace):
    tree = ast.parse(original)
    qualify = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "qualify")
    names = ("capture", "create", "release", "empty_owners", "get", "torch_root",
             "assert_output", "assert_retained")
    proof = {}
    for name in names:
        n = next(n for n in qualify.body if isinstance(n, ast.FunctionDef) and n.name == name)
        segment = "".join(original.decode().splitlines(keepends=True)[n.lineno-1:n.end_lineno])
        src = textwrap.dedent(segment)
        exec(compile(src, str(ORIGINAL) + "::unchanged-nested-" + name,
                     "exec", dont_inherit=True, optimize=0), namespace)
        proof[name] = dict(original_segment_sha256=sha(segment.encode()),
                          dedented_executed_sha256=sha(src.encode()))
    return proof

def tail_only(args, namespace, helper, admission):
    q = namespace
    runtime = args.repository / "tools/current_runtime"
    layout = q["load"](runtime / "opt_in_round_strided/qualify.py", "threshold_tail_dependencies")
    modules = layout.dependencies(args.repository)
    common, prod, count, life, old = (modules[n] for n in ("common", "prod", "count", "life", "round"))
    built, _ = common.admit_build(args.repository, args.build)
    second, _ = common.admit_build(args.repository, args.second_build)
    need(built["source_sha256"] == second["source_sha256"] == admission["source_sha256"],
         "two real source-identical cold builds")
    need(built["native_sha256"] == second["native_sha256"]
         and [(u["name"],u["object_sha256"]) for u in built["units"]]
             == [(u["name"],u["object_sha256"]) for u in second["units"]],
         "two cold images and every object agree")
    need(read(args.build / "heptatorch") == read(args.second_build / "heptatorch"),
         "both ELF bytes identical")
    (args.output / "oracle").mkdir()
    _, provenance = prod.observe(args.repository, args.output / "oracle", args.install_report, [])
    need(set(provenance) == q["ORACLE_CHECKS"] and all(v is True for v in provenance.values()),
         "all unchanged11 strict reference checks")
    import torch
    need(torch.__version__ == "2.15.0+cpu"
         and torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and torch.backends.cpu.get_cpu_capability() == "AVX2"
         and torch.get_num_threads() == 1, "fixed actual CPU Torch")
    wire = prod.load(args.repository / "tests/integer_tensor_review/wire/protocol.py",
                     "threshold_empty_tail_wire", prod.WIRE)
    prod.bind(args.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(args.repository / "tests"))
    from half_logical.native import Memory
    expected_dir = args.output / "expected"
    expected_dir.mkdir()
    expected_frames = []
    actual = wire.Session(args.build / "heptatorch", directory=args.output / "native")
    q.update(args=args, actual=actual, torch=torch, prod=prod, wire=wire, count=count,
             life=life, old=old, Memory=Memory, expected_dir=expected_dir,
             expected_frames=expected_frames)
    methods = nested_helpers(read(ORIGINAL), q)
    try:
        count.initialize(prod, wire, actual, Memory, life)
        initial_owner = actual.owner()
        need(Memory(initial_owner["bytes"]).q(8) == 2, "fixed original initializer high-water mark")
        warmup = helper.CaptureWindow(actual, args.output / "page-boundary-prewarm")
        warmup.phase = "legal-public-empty-create-release-to-boundary"
        warmup.start()
        warmup_creates = warmup_releases = 0
        try:
            while Memory(actual.owner()["bytes"]).q(8) < 254:
                token = prod.create(wire, actual, 0, (0,), b"", 0)
                warmup_creates += 1
                need(actual.run([(41, token)])[0]["value"] == 1, "successful public prewarm release")
                warmup_releases += 1
                need(warmup_creates <= 252, "bounded legal page-boundary prewarm")
        finally:
            warmup_capture = warmup.finish()
        warmup_cleanup = helper.cleanup_module().check(initial_owner, actual.owner(), life, Memory)
        need(warmup_creates == warmup_releases == 252
             and warmup_cleanup["terminal_highwater"] == 254
             and warmup_cleanup["added_pages"] == 0, "tail starts two descriptor slots before a real page boundary")
        save(args.output / "page-boundary-prewarm.json", dict(
            public_creates=warmup_creates, successful_public_releases=warmup_releases,
            capture=warmup_capture, cleanup=warmup_cleanup,
            applies_only_to_tail_only_phase=True, added_to_full9680=False))
        controls = helper.run(q)
        terminal = old.finish(actual, life, Memory)
    finally:
        if actual.poll() is None:
            actual.finish()
        q["save"](expected_dir / "index.json", expected_frames)
    transport = json.loads(read(args.output / "native/transport.json"))
    need(transport["exit_code"] == 0 and transport["executable_sha256"] == built["native_sha256"],
         "actual native successful terminal")
    report = dict(schema="heptatorch.threshold-empty-tail-only.v1",
        status="PASS_TAIL_ONLY_ORIGINAL9680_NOT_RUN",
        original9680_executed=False, original158_controls_executed=False,
        tail_control_slots=2, controls=controls, source=admission,
        source_sha256=built["source_sha256"], native_sha256=built["native_sha256"],
        oracle_checks=provenance, expected_frames=len(expected_frames),
        expected_index_sha256=sha(read(expected_dir / "index.json")),
        actual_pid=actual.pid, native_frames=transport["frames"],
        both_native_stdout_stderr_EOF_asserted_by_original_finish=True,
        frozen_original_nested_helpers=methods, terminal_counts=terminal,
        complete_source_inverse_verified=True, full_pytorch_rewrite_complete=False)
    save(args.output / "report.json", report)
    return report

def run(args, source_admission=None):
    need(__debug__ and not sys.flags.optimize, "assertions enabled")
    need(args.repository == REPOSITORY, "exact repository root")
    contract = json.loads(read(CONTRACT))
    original = read(ORIGINAL, contract["original_observer_sha256"])
    read(HELPER, contract["helper_sha256"])
    tail_derivation = verify_tail_helper(contract)
    save(args.output / "tail-whole-file-derivation.json", tail_derivation)
    read(ORIGINAL.with_name("ci.py"), contract["original_ci_sha256"])
    derived, derivation = derive(original, contract)
    save(args.output / "whole-file-derivation.json", derivation)
    watched = freeze_sources(args, contract)
    source = read(args.build / "runtime.hepta")
    admission = native_admission(read(args.parent_source), source, source_admission)
    save(args.output / "native-source-admission.json", admission)
    q, helper = module_for(args, contract, derived)
    phase = getattr(args, "phase", "full")
    if phase == "tail-only":
        report = tail_only(args, q, helper, admission)
    else:
        need(phase == "full", "explicit known qualification phase")
        report = q["run"](args, source_admission=lambda parent, candidate:
            native_admission(parent, candidate, source_admission))
        need(report["status"] == "PASS" and report["cases"] == 9680
             and sum(report["control_counts"].values()) == 158
             and report["resource_controls"] == 8 and report["predecessor_refusals"] == 16
             and report["inherited_empty_high_offset_boundary_closed"] is True,
             "complete original9680/158 exact mandatory scope")
    need(all(read(p) == raw for p,raw in watched.items()), "all executed successor inputs unchanged")
    tail = json.loads(read(args.output / "empty-tail/report.json"))
    need(tail["status"] == "PASS_TWO_EMPTY_TAIL_CONTROLS"
         and tail["totals"] == contract["additional_tail"], "complete actual added tail scope")
    summary = dict(schema="heptatorch.threshold-empty-observer-successor-run.v1",
        status="PASS_TAIL_ONLY" if phase == "tail-only" else "PASS_ORIGINAL9680_WITH_EMPTY_TAIL_SUCCESSOR",
        phase=phase, original9680_executed=phase=="full",
        report_sha256=sha(read(args.output / "report.json")),
        source_sha256=sha(source), native_sha256=report["native_sha256"],
        observer_original_sha256=sha(original), observer_derived_sha256=sha(derived),
        whole_file_inverse_exact=True, original_matrix_and_other_assertions_preserved=True,
        tail=tail["totals"], tail_report_sha256=sha(read(args.output / "empty-tail/report.json")),
        tail_whole_file_inverse_exact=True,
        tail_derivation_sha256=sha(read(args.output / "tail-whole-file-derivation.json")),
        cleanup_sha256=contract["cleanup_sha256"],
        source_inputs=len(watched), all_inputs_unchanged=True,
        original_formal_failure_reclassified=False, complete_archive_verified=False,
        full_pytorch_rewrite_complete=False)
    save(args.output / "successor-report.json", summary)
    return summary

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "second-build", "parent-source", "install-report",
                 "output", "predecessor-build"):
        p.add_argument("--" + name, required=True, type=lambda s:Path(s).absolute())
    p.add_argument("--phase", choices=("tail-only","full"), required=True)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    try:
        report = run(a)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        save(a.output / "failure.json", dict(status="FAIL", phase=a.phase,
             traceback=traceback.format_exc(), full_matrix_qualified=False))
        raise

if __name__ == "__main__":
    main()
