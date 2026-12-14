#!/usr/bin/env python3
"""Execute the original comparison matrix/resource gates on the new successor.

Only cold-build admission and the internal function count change. The complete
controller byte inverse is checked. Original numerical, layout, lifetime,
refusal and resource predicates, populations and budgets are preserved.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import traceback

REPO = Path(__file__).resolve().parents[2]
PARENT_SOURCE = "62a3b9733d927b96a67a3a3baf709598c0507403122547bac3a02374e8fd75e4"
PINS = {
    "tools/current_runtime/rankn_i64_compare_v1/compose.py": "07815931315a400e27f29db611b8163870e741a3a32a17580fcb15247fb2c541",
    "tests/rankn_i64_compare/qualify.py": "d5fa572d680e0265a933e8eb0ad6879517a68c0e87337bc9fb7be70b641e85fe",
    "tests/rankn_i64_compare/replay.py": "d38a14c43fc2982ad0add182fd47a76568830751c5ff8e5ed29da29d1b417fd2",
    "tests/rankn_i64_compare/resources.py": "03d16cbfb35ad9928dcf9d113e7af52fae2d502cf5d1c1a6351347997cba8e28",
    "tests/rankn_i64_compare/controls.py": "95587d9a03d169138afe00d7bfee12c60688fa93a9277288889e1ec18d36c894",
    "tests/rankn_i64_compare/replay_resources.py": "97254c9df9b8076e993cefeaa7bb0c66b2d029c8d4b85a73695905b93a69ddb6",
}
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    bodies = {m[1].decode(): m[0] for m in matches}
    need(len(bodies) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique functions")
    return bodies


def adapt(raw, mode):
    replacements = [
        (b'builder = module(HERE / "build_binding.py", "compare_cold_build_binder")', b'builder = SUCCESSOR_BINDER'),
        (b'need(build_binding["functions"] == 1421, "complete 1421-function candidate")',
         b'need(build_binding["functions"] == SUCCESSOR_FUNCTIONS, "complete index-select successor")'),
    ] if mode == "matrix" else [
        (b'binding = load(HERE / "build_binding.py", "comparison_resource_build").bind_build(args.build_report, args.binary)',
         b'binding = SUCCESSOR_BINDER.bind_build(args.build_report, args.binary)'),
    ]
    prepared = raw
    for before, after in replacements:
        need(prepared.count(before) == 1 and after not in prepared, "one exact admission replacement")
        prepared = prepared.replace(before, after, 1)
    inverse = prepared
    for before, after in reversed(replacements):
        need(inverse.count(after) == 1, "one exact inverse replacement")
        inverse = inverse.replace(after, before, 1)
    need(inverse == raw, "complete original controller inverse")
    return prepared, [{"before": a.decode(), "after": b.decode()} for a, b in replacements]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("matrix", "resources"), default="matrix")
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(not sys.flags.optimize, "unoptimized qualification required")
    for name in ("binary", "build_report", "reference", "output"):
        setattr(args, name, getattr(args, name).resolve())
    need(not args.output.exists(), "fresh output required")
    captured = {REPO / p: (REPO / p).read_bytes() for p in PINS}
    for path, expected in PINS.items():
        need(sha(captured[REPO / path]) == expected, "unchanged original source: " + path)
    original_qualifier = load(REPO / "tests/rankn_i64_compare/qualify.py", "inherited_original_qualifier")
    for path, expected in original_qualifier.PINS.items():
        raw = (REPO / path).read_bytes()
        need(sha(raw) == expected, "unchanged original observer dependency: " + path)
        captured[REPO / path] = raw
    for name in ("cases.py", "base_cases.py", "default_cases.py", "reference.py", "collect_reference.py"):
        path = REPO / "tests/rankn_i64_compare" / name
        captured[path] = path.read_bytes()
    _, reference_before = original_qualifier.bind_reference(args.reference)
    composer_path = REPO / "tools/current_runtime/rankn_index_select_v1/compose.py"
    binder_path = REPO / "tests/rankn_index_select/build_binding.py"
    for path in (Path(__file__).resolve(), composer_path, binder_path):
        captured[path] = path.read_bytes()
    parent, parent_admission = load(REPO / "tools/current_runtime/rankn_i64_compare_v1/compose.py", "compare_parent").compose()
    candidate, admission = load(composer_path, "index_select_source").compose()
    need(sha(parent) == PARENT_SOURCE and parent_admission["functions"] == 1421, "complete exact parent")
    need(admission["complete_parent_inverse"] and admission["parent_source_sha256"] == PARENT_SOURCE,
         "complete successor-to-parent inverse")
    old, new = functions(parent), functions(candidate)
    need(set(old) <= set(new) and [n for n in old if old[n] != new[n]] == ["command"],
         "all 1420 parent semantic bodies unchanged")
    need(admission["functions"] == len(new) and admission["source_sha256"] == sha(candidate), "complete source census")
    need((args.build_report.parent / "runtime.hepta").read_bytes() == candidate, "actual compiled complete source")
    binder = load(binder_path, "index_select_inherited_build_binding")
    build = binder.bind_build(args.build_report, args.binary)
    need(build["source_sha256"] == sha(candidate) and build["functions"] == len(new), "actual new cold build")
    original = REPO / "tests/rankn_i64_compare" / ("qualify.py" if args.mode == "matrix" else "resources.py")
    prepared, replacements = adapt(captured[original], args.mode)
    receipt = dict(schema="heptatorch.rankn-index-select.inherited-comparison.v1", status="PREPARED_NATIVE_NOT_RUN",
        mode=args.mode, source_sha256=sha(candidate), parent_source_sha256=PARENT_SOURCE,
        functions=len(new), unchanged_parent_functions=1420, complete_parent_inverse=True,
        original_controller_sha256=sha(captured[original]), executed_controller_sha256=sha(prepared),
        complete_controller_inverse=True, admission_only_replacements=replacements,
        original_semantic_tests_unchanged=True, original_case_population_unchanged=True,
        build=build, sources={str(p.relative_to(REPO)): sha(raw) for p, raw in captured.items()},
        reference_before=reference_before,
        full_pytorch_rewrite_complete=False)
    namespace = dict(__name__="inherited_comparison_successor", __file__=str(original),
                     SUCCESSOR_BINDER=binder, SUCCESSOR_FUNCTIONS=len(new))
    previous_argv = sys.argv
    sys.argv = [str(original), "--binary", str(args.binary), "--build-report", str(args.build_report),
                "--reference", str(args.reference), "--output", str(args.output)]
    try:
        exec(compile(prepared, str(original), "exec"), namespace)
        namespace["main"]()
        report_path = args.output / "report.json"
        report = json.loads(report_path.read_bytes())
        if args.mode == "matrix":
            need(report["status"] == "PASS_RANKN_I64_COMPARE_NATIVE_TORCH_AND_LIFECYCLE"
                 and report["full_matrix"] and report["cases"] == 2566
                 and report["calls"] == 15396 and report["lifecycle_cases"] == 12, "full comparison matrix passed")
        else:
            need(report["status"] == "PASS_NATIVE_BOOL_ALLOCATION_FAILURE_AND_RECOVERY"
                 and report["actual_address_limit_bytes"] == (24 << 20) and report["frames"] == 11
                 and report["failed_actions"] == list(range(1, 7)) and report["recovery_successes"] == 6,
                 "unchanged real allocation-refusal and recovery gate passed")
        for path, raw in captured.items():
            need(path.read_bytes() == raw, "bound source unchanged throughout execution")
        need(binder.bind_build(args.build_report, args.binary) == build,
             "complete actual build inputs and linked image unchanged after execution")
        _, reference_after = original_qualifier.bind_reference(args.reference)
        need(reference_after == reference_before, "complete fixed reference unchanged after execution")
        candidate_after, _ = load(composer_path, "index_select_source_after_run").compose()
        need(candidate_after == candidate, "complete source composition unchanged after execution")
        need(sha(args.binary.read_bytes()) == build["native_sha256"], "executed image unchanged")
        receipt.update(status="PASS_INHERITED_COMPARISON_NATIVE", native_executed_here=True,
                       original_report_sha256=sha(report_path.read_bytes()), original_frames=report["frames"])
    except BaseException:
        receipt.update(status="FAIL_INHERITED_COMPARISON_NATIVE", traceback=traceback.format_exc())
        raise
    finally:
        sys.argv = previous_argv
        if args.output.is_dir():
            (args.output / "controller.adapted.py").write_bytes(prepared)
            (args.output / "successor-admission.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    main()
