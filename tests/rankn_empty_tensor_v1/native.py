#!/usr/bin/env python3
"""Execute/review empty construction, views, original unary cases and refusals."""
import argparse
import importlib.util
import json
from pathlib import Path
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


original = load(HERE.parent / "rankn_float_unary_v1/native.py", "empty_original_unary_native")
s = original.s


def construct(run, sample, reference):
    name, recipe = sample["id"], sample["input"]
    rows = run.call([s.create(run.wire, recipe), (147, 1, 2, run.wire.reference(1)),
                     (147, 1, 3, run.wire.reference(1))], label=name + "/create")
    root = rows[0]["value"]
    memory = run.observer.Memory(run.owner(name + "/created")["bytes"])
    memory.population([root], [root])
    input_tensor = s.observed_tensor(memory, root, reference["snapshot"], rows[1], rows[2], is_view=False, base_handle=0)
    rows = run.call([(159, 1, 1, root, 0, 0, 0, 0),
                     (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=name + "/view")
    view = rows[0]["value"]
    memory = run.observer.Memory(run.owner(name + "/view-created")["bytes"])
    memory.population([root, view], [root, view])
    viewed = s.observed_tensor(memory, view, reference["view_snapshot"], rows[1], rows[2], is_view=True, base_handle=root)
    s.need(view != root and viewed["storage"] == input_tensor["storage"]
           and viewed["version_handle"] == input_tensor["version_handle"], "view shares exact live Storage/Version")
    run.call([(147, 1, 5, root)], label=name + "/release-public-root")
    rows = run.call([(147, 1, 2, view), (147, 1, 3, view)], label=name + "/view-survives", readonly=True)
    memory = run.observer.Memory(run.owner(name + "/retained-root")["bytes"])
    memory.population([root, view], [view])
    s.observed_tensor(memory, view, reference["view_after_root_release"], *rows, is_view=True, base_handle=root)
    run.call([(147, 1, 5, view)], label=name + "/release-last-view")
    run.observer.Memory(run.owner(name + "/all-reclaimed")["bytes"]).population([], [])
    return dict(id=name, status="PASS", constructor=True, retained_root_view=True,
                compared_fields=11, all_owners_reclaimed=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    fixture = load(HERE / "cases.py", "empty_native_fixtures")
    binder = load(HERE / "build_binding.py", "empty_complete_build_binding")
    bound = binder.bind_build(args.build_report, args.binary)
    s.pin_helpers()
    cases = fixture.cases()
    reference_report = json.loads((args.reference / "report.json").read_text())
    reference_raw = (args.reference / "observations.json").read_bytes()
    reference_rows = json.loads(reference_raw)
    reference = {row["id"]: row for row in reference_rows}
    s.need(reference_report["status"] == "PASS_PINNED_TORCH_EMPTY_REFERENCE"
           and reference_report["cases_sha256"] == fixture.digest(cases)
           and reference_report["observations_sha256"] == s.sha(reference_raw)
           and len(reference) == len(reference_rows) == len(cases), "complete same-case actual Torch reference")
    s.need(reference_report["torch_version"] == "2.15.0+cpu"
           and reference_report["cpu_capability"] == "AVX2"
           and reference_report["threads"] == reference_report["interop_threads"] == 1, "fixed reference profile")
    for row in cases:
        s.need(reference[row["id"]]["input_sha256"] == fixture.digest(row), "complete literal reference recipe")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "empty_wire")
    observer = s.load("tests/rankn_views/observer.py", "empty_owner_reader")
    cas_module = s.load("tests/rankn_views/owner_cas.py", "empty_owner_cas")
    cas = cas_module.Writer(output / "owner-cas")
    sources = {str(path.relative_to(ROOT)): s.sha(path.read_bytes()) for path in
               (HERE / "cases.py", HERE / "native.py", HERE / "build_binding.py")}
    sources.update(s.PINS)
    s.save(output / "inputs.json", dict(build=bound, source_files=sources, cases_sha256=fixture.digest(cases),
                                       reference_report_sha256=s.sha((args.reference / "report.json").read_bytes())))
    run, results = None, []
    try:
        run = s.Run(args.binary.resolve(), output / "native", cas, wire, observer)
        run.call([], label="initialize")
        accepted = refused = unary_calls = 0
        for sample in cases:
            ref = reference[sample["id"]]
            if sample["status"]:
                # A valid first constructor is rolled back with the invalid
                # second one; failures must preserve every committed Owner byte.
                anchor = fixture.recipe(0, [0, fixture.MAX])
                run.call([s.create(run.wire, anchor), s.create(run.wire, sample["input"])],
                         label=sample["id"] + "/rollback", error=sample["status"])
                refused += 1
                result = dict(id=sample["id"], status="PASS", expected_refusal=sample["status"],
                              actual_torch_status=ref["status"], committed_owner_unchanged=True)
            elif "original_unary" in sample:
                result = original.execute(run, sample["original_unary"], len(results))
                s.need(result["outputs"] == ref["unary"], "all eleven original unary output fields equal actual Torch")
                accepted += 1
                unary_calls += result["operations"]
            else:
                result = construct(run, sample, ref)
                accepted += 1
            results.append(result)
        session = run.finish()
        run = None
        s.need(accepted == 90 and refused == 60 and unary_calls == 18, "complete independent fixed boundary population")
        s.need(binder.bind_build(args.build_report, args.binary) == bound, "complete source/objects/image unchanged")
        for relative, digest in sources.items():
            s.need(s.sha((ROOT / relative).read_bytes()) == digest, "test source unchanged: " + relative)
        s.save(output / "cases.json", results)
        report = dict(schema="heptatorch.rankn-empty-tensor.native.v1", status="PASS_EMPTY_TENSOR_NATIVE_AND_TORCH",
            cases=len(results), accepted_constructors=accepted, rejected_transactions=refused,
            original_constructor_differences_closed=6, original_unary_calls=unary_calls,
            retained_root_views=84, all_eleven_output_fields_compared=True, actual_torch_comparison=True,
            native_executed=True, inherited_nonempty_bounds_preserved=True, build=bound,
            session=session, owner_cas=cas.report(), full_pytorch_rewrite_complete=False)
        s.save(output / "report.json", report)
        print(json.dumps({k: v for k, v in report.items() if k not in ("session", "owner_cas", "build")}, sort_keys=True))
    except BaseException:
        if run is not None:
            run.failure()
        s.save(output / "failure.json", dict(completed=len(results), traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    main()
