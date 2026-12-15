#!/usr/bin/env python3
"""Run the entire frozen unfold population on an actual freshly compiled native image."""
import argparse
import importlib.util
import itertools
import json
from pathlib import Path
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


s = load(HERE.parent / "rankn_expand_v1/run.py", "unfold_support")
model = load(HERE / "model.py", "unfold_model")
cases = model.cases
MASK = (1 << 64) - 1


def command(source, dim, size, step):
    return (227, 1, 1, source, dim & MASK, size & MASK, step & MASK, 0)


def bind(binary, report_path):
    report = json.loads(report_path.read_text())
    source = (report_path.parent / "runtime.hepta").read_bytes()
    s.need(report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["functions"] >= 2044
           and not report["objects_reused"] and report["all_inputs_unchanged"], "whole fresh application build")
    s.need(report["native_sha256"] == s.sha(binary.read_bytes())
           and report["source_sha256"] == s.sha(source), "actual source/ELF equal build receipt")
    s.need(b"fn rankn_unfold227_tensor(" in source, "native unfold body included")
    return {key: report[key] for key in ("functions", "native_sha256", "source_sha256", "units_planned")}


def execute(run, row, expected):
    label = row["id"]
    root = run.call([s.create(row["input"])], label + ":create")[0]["value"]
    source = root
    if row["retained_view"]:
        source = run.call([s.expand(root, [-1] * len(row["input"]["shape"]))], label + ":alias")[0]["value"]
        run.call([(147, 1, 5, root)], label + ":release-root")
    owners = [root, source] if source != root else [root]
    before = run.memory(label + ":before")
    before.population(owners, [source])
    original = before.tensor(source)
    op = command(source, row["dimension"], row["size"], row["step"])
    if expected["outcome"]["status"] == "error":
        run.call([op], label + ":refusal", status=7)
        run.call([(147, 1, 5, source)], label + ":release")
        run.memory(label + ":reclaimed").population([], [])
        return dict(id=label, outcome="error", status="PASS", complete_owner_rollback=True)
    target = expected["outcome"]["result"]
    replies = run.call([op, (147, 1, 2, s.wire.reference(1)), (147, 1, 3, s.wire.reference(1))], label + ":unfold")
    output = replies[0]["value"]
    s.need(output not in owners and not replies[0]["payload"], "fresh public view")
    memory = run.memory(label + ":output")
    memory.population(owners + [output], [source, output])
    value = s.check_tensor(memory, output, target, replies[1], replies[2], root)
    s.need(value["storage"] == original["storage"] and value["version_handle"] == original["version_handle"]
           and value["physical_hex"] == row["input"]["physical_hex"], "actual shared Storage/Version")
    retained_input = memory.tensor(source)
    s.need(all(retained_input[key] == original[key] for key in (
        "dtype", "shape", "strides", "offset", "numel", "physical_hex", "logical_hex", "version")),
        "all source metadata and data unchanged")
    if value["rank"] > 4:
        s.need(value["geometry_hold"] != original["geometry_hold"], "independent private geometry")
    run.call([(147, 1, 5, source)], label + ":release-source")
    survived = run.memory(label + ":retained")
    survived.population([root, output], [output])
    queries = run.call([(147, 1, 2, output), (147, 1, 3, output)], label + ":surviving-view")
    s.check_tensor(survived, output, target, queries[0], queries[1], root)
    run.call([command(root, 0, 0, 1)], label + ":stale-root", status=1)
    run.call([(204, 1, 2, output, 2, 9, 0, 0)], label + ":mutate")
    changed = run.memory(label + ":changed")
    changed.population([root, output], [output])
    actual = changed.tensor(output)
    scalar = s.fixed.scalar9(actual["dtype"])
    physical = bytearray.fromhex(row["input"]["physical_hex"])
    for coordinate in itertools.product(*(range(n) for n in target["shape"])):
        index = target["offset"] + sum(i * stride for i, stride in zip(coordinate, target["strides"]))
        physical[index * target["width"]:(index + 1) * target["width"]] = scalar
    retained_root = changed.tensor(root, require_public=False)
    s.need(actual["physical_hex"] == retained_root["physical_hex"] == physical.hex(),
           "entire shared storage changes only at addressed window elements")
    s.need(actual["version"] == retained_root["version"] == original["version"] + 1,
           "single shared Version increment")
    s.need(actual["logical_hex"] == (scalar * target["numel"]).hex(), "exact values through overlapping windows")
    if expected.get("mutation") is not None:
        observed = expected["mutation"]["result"]
        s.need(expected["mutation"]["value"] == 9 and all(actual[key] == observed[key] for key in (
            "dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes", "version",
            "physical_hex", "logical_hex")), "whole native mutation equals separately observed actual Torch")
    run.call([(147, 1, 5, output)], label + ":release-output")
    run.memory(label + ":reclaimed").population([], [])
    return dict(id=label, outcome="success", status="PASS", root_retained=True,
                exact_storage_alias=True, complete_mutation_checked=True, all_owners_reclaimed=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    s.need(__debug__, "assertions enabled")
    binary, build_report = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build = bind(binary, build_report)
    recipes = cases.cases()
    predictions = [model.expected(row) for row in recipes]
    kinds = ["native_representation" if row["outcome"].get("exception_type") == "ImplementationBound"
             else "analytic_rule" for row in predictions]
    torch_outcomes = [None] * len(recipes)
    reference = None
    if args.reference:
        reader = load(HERE / "reference_rows.py", "unfold_reference_rows")
        predictions, kinds, torch_outcomes, reference = reader.read(
            args.reference, recipes, predictions, s, load, HERE, cases)
    controls = load(HERE / "controls.py", "unfold_controls")
    args.output.mkdir(parents=True, exist_ok=False)
    files = [Path(__file__).resolve(), HERE / "cases.py", HERE / "model.py", HERE / "controls.py",
             HERE / "reference.py", HERE / "reference_rows.py",
             HERE.parent / "rankn_expand_v1/run.py", HERE.parent / "rankn_expand_v1/fixed_cases.py",
             ROOT / "tests/rankn_views/observer.py", ROOT / "tests/differentiable_view_native_review/protocol.py"]
    sources = {str(path.relative_to(ROOT)): s.sha(path.read_bytes()) for path in files}
    for path in files:
        target = args.output / "producer" / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(path.read_bytes())
    active = None
    completed, sessions = [], []
    def finish():
        nonlocal active
        active.finish()
        sessions.append(dict(frames=active.calls, owners=active.owners, rollbacks=active.rollbacks,
                             exit_code=active.session.exit_code, stdout_EOF=True, stderr_EOF=True))
        active = None
    try:
        with (args.output / "cases.jsonl").open("x") as records:
            for index, (row, prediction) in enumerate(zip(recipes, predictions)):
                if active is None:
                    output = args.output / f"batch-{len(sessions):04d}"
                    output.mkdir()
                    active = s.Runner(binary, output)
                result = execute(active, row, prediction)
                result["session"] = active.output.name
                result["expectation_kind"] = kinds[index]
                result["actual_torch_outcome"] = torch_outcomes[index]
                records.write(json.dumps(result, sort_keys=True) + "\n")
                records.flush()
                completed.append(result)
                if len(completed) % 32 == 0 or index + 1 == len(recipes):
                    finish()
            output = args.output / "controls"
            output.mkdir()
            active = s.Runner(binary, output)
            control = controls.execute(active, s, cases, command)
            finish()
        s.need(bind(binary, build_report) == build, "whole selected build unchanged")
        s.need(all(s.sha((ROOT / path).read_bytes()) == digest for path, digest in sources.items()),
               "complete producer sources unchanged")
        report = dict(schema="heptatorch.rankn-unfold.native.v1",
                      status="PASS_NATIVE_UNFOLD_ACTUAL_DIFFERENTIAL" if reference else "PASS_NATIVE_UNFOLD_ANALYTIC_CASES",
                      cases=len(completed), successes=sum(r["outcome"] == "success" for r in completed),
                      refusals=sum(r["outcome"] == "error" for r in completed), controls=control,
                      argument_refusals=sum(r["outcome"] == "error" and r["expectation_kind"] != "native_representation"
                                            for r in completed),
                      population_representation_refusals=kinds.count("native_representation"),
                      separate_representation_controls=control["representability_refusals"],
                      actual_accepted_domain_comparisons=kinds.count("actual_torch"),
                      population_sha256=cases.digest(recipes), coverage=cases.coverage(recipes),
                      build=build, sources=sources, reference=reference,
                      frames=sum(r["frames"] for r in sessions), owner_observations=sum(r["owners"] for r in sessions),
                      rollback_frames=sum(r["rollbacks"] for r in sessions), sessions=sessions,
                      native_executed=True, actual_torch_comparison=bool(reference),
                      runtime_qualified=False, full_pytorch_rewrite_complete=False,
                      complete_original_regression_executed=False, native_oom_recovery_executed=False)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps({key: value for key, value in report.items() if key not in ("sessions", "sources")}, sort_keys=True))
    except BaseException:
        if active is not None:
            active.session.close_input()
        (args.output / "failure.json").write_text(json.dumps(dict(
            completed=len(completed), traceback=traceback.format_exc()), indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
