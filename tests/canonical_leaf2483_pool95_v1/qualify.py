#!/usr/bin/env python3
"""Run all original F64/Half groups and replay every original physical predicate.

The two complete entry children are read from this same workflow's exact-image
entry326 gate. Their entire current successor chains are replayed again here.
The other 93 children execute the unchanged original numerical, boundary and
resource recipes. The two reused entry children retain their complete historical
Owner observer. The other93 use its explicitly derived current allocator pool
profile, preserving every other Owner, numerical and resource predicate.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ENTRY = ROOT / "tests/canonical_leaf2483_entry326_v1"
BASELINE = ROOT / "tests/canonical_leaf2483_original95_v1"
PINS = {
    "admission.py": "3e1789686e1bf7be99ce48eb75ca6823ec9bf569fec88693294fb7c922c9c0e6",
    "qualify.py": "da2ec937d3f33c4d3d48bfcd8e8286047f91eeeabb201be7c49d1a559fa48db1",
}
CATEGORIES = ("numeric_groups", "boundary_cases", "entry_groups", "allocation_controls")
COUNTS = {"f64": (33, 12, 1, 2), "half": (26, 16, 1, 4)}
SOURCE = "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"
IMAGE = "acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd"


def need(value, message):
    if not value:
        raise ValueError("complete original95: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def ordinary(value):
    return json.loads(json.dumps(value, allow_nan=False))


def dump(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def load(path, name, expected=None):
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "complete fixed helper source: " + str(path))
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def dependencies():
    current = load(ENTRY / "admission.py", "full95_current_admission", PINS["admission.py"])
    inputs = current.Inputs()
    for path in (Path(__file__).resolve(), BASELINE / "plan.py", HERE / "pool_policy.py",
                 HERE / "pool-source-contract.json", HERE / "sources.py", HERE / "source-edits.json"):
        inputs.bind(path)
    for relative, expected in PINS.items():
        inputs.bind(ENTRY / relative, expected)
    entry = current.module(ENTRY / "qualify.py", inputs, PINS["qualify.py"], "full95_complete_entry_reader")
    plans = current.module(BASELINE / "plan.py", inputs, name="full95_original_plan_reader")
    return current, inputs, entry, plans


def pool_module(current, inputs):
    return current.module(HERE / "pool_policy.py", inputs,
        "94694fa70fad87fba3dd4d83c5e5ae2c13edb0beba80b1647251a7f71c47cf33", "full95_current_pool_policy")


def original_plan(kind, context, current, inputs):
    bridge = current.module(context.source / "bridge.py", inputs)
    if kind == "f64":
        mapping = json.loads(inputs.bind(context.source / "frozen-candidate719/original55-mapping.json",
                                        context.old_run.MAPPING))
        plan = context.old_run.groups(inputs, mapping)
    else:
        plan = context.adapter.groups(ROOT, inputs)
    return bridge, plan


def header(kind, context, bridge, plan, current, inputs):
    fixture = current.module(ROOT / ("tests/current_runtime_" + kind + "_fixtures.py"), inputs)
    result = dict(kind=kind, reference_sha256=fixture.REFERENCE,
        source_sha256=SOURCE, native_sha256=IMAGE,
        boundary_contract=context.old_run.BOUNDARY_CONTRACT,
        original_comparison_inverse=context.comparison,
        original_source_admission=context.source_proof,
        original_reference_producer_source=context.original_producer_source,
        full_dtype_gate_closed=False, full_transition_recomputed=False,
        native_children=sum(COUNTS[kind]), frames=0)
    result.update({category: [None] * count for category, count in zip(CATEGORIES, COUNTS[kind])})
    if kind == "f64":
        result.update(case_plan=[{key: value for key, value in group.items() if key != "pairs"} for group in plan],
            expected_numeric_groups=33, expected_boundary_cases=12,
            expected_entry_groups=1, expected_allocation_controls=2,
            original_strict55_modified=False, original_strict55_failed_groups=4,
            original_strict55_mismatches=4008, original_sqrt_groups_not_exposed=6,
            original_standalone_refusals_not_transferred=16)
    else:
        result.update(reference_producer_manifest_sha256=bridge.PRODUCER_MANIFEST,
            reference_producer_source_sha256=bridge.PRODUCER_SOURCE,
            expected_counts=context.old_run.TASK_COUNTS,
            case_plan=[context.old_run.public_plan(group) for group in plan],
            original_numeric_groups=26, original_input_values=908216,
            original_comparison_predicates_modified=False,
            original_standalone_refusals_not_transferred=12,
            ordinary_half_AD_supported=False)
    return result


def complete_methods(context, owner, physical, bound, pure):
    selected = {
        "Driver.__init__": context.old_run.Driver.__init__,
        "Driver.check": context.old_run.Driver.check,
        "Driver.observe": context.old_run.Driver.observe,
        "Driver.mark": context.old_run.Driver.mark,
        "Driver.cleanup": context.old_run.Driver.cleanup,
        "run_child": context.old_run.run_child,
        "numeric_case": context.old_run.numeric_case,
        "boundary_case": context.old_run.boundary_case,
        "Native.capture": context.original["native"].Native.capture,
        "Native.exchange": context.original["native"].Native.exchange,
        "Native.one": context.original["native"].Native.one,
        "Native.factory_packet": context.original["native"].Native.factory_packet,
        "Native.create": context.original["native"].Native.create,
        "Native.view": context.original["native"].Native.view,
        "Native.tensor": context.original["native"].Native.tensor,
        "Native.finish": context.original["native"].Native.finish,
        "transport.exchange": context.original["native"].CapturingSession.exchange,
        "transport.finish": context.original["native"].CapturingSession.finish,
        "owner.verify_snapshot": owner.verify_snapshot,
        "owner.verify_frame_boundary": owner.verify_frame_boundary,
        "controls.reject": context.controls.reject,
        "controls.entry_controls": context.controls.entry_controls,
        "controls.resources": context.controls.resources,
        "controls.allocation_control": context.controls.allocation_control,
        "Reference.__init__": context.old_run.Reference.__init__,
        "RecordedCase.__init__": physical.RecordedCase.__init__,
        "driver_for": physical.driver_for,
        "SavedIO.controls": physical.SavedIO.controls,
        "SavedIO.prlimit": physical.SavedIO.prlimit,
    }
    for name in ("original_census", "original_jobs", "original_name", "original_child_identity",
                 "original_final_census", "original_replay_comparison", "original_resource_recovery",
                 "original_numeric_terminal", "original_numeric_output", "original_nonnumeric_output"):
        if hasattr(pure, name):
            selected["plan." + name] = getattr(pure, name)
    return {name: physical.method_binding(function, bound) for name, function in selected.items()}


def bind_entries(path, qualification_path, entry, current, inputs):
    path = Path(path).resolve(strict=True)
    qualification_path = Path(qualification_path).resolve(strict=True)
    actual = json.loads(inputs.bind(path))
    qualified = json.loads(inputs.bind(qualification_path))
    need(actual["status"] == "PASS_CANONICAL2483_COMPLETE_ORIGINAL326_AND_PHYSICAL_REPLAY"
         and actual["source_sha256"] == SOURCE and actual["native_sha256"] == IMAGE
         and actual["all_inputs_unchanged"] is actual["complete_physical_replay"] is True
         and actual["actual_entry_native_children"] == 2 and actual["actual_view_companion_children"] == 3
         and actual["replay_native_children"] == 0 and actual["failures"] == [],
         "two actual complete original entries from the exact selected image")
    need(qualified["status"] == "PASS_CANONICAL2483_COMPLETE_ORIGINAL326_WITH_ALL_REQUIRED_LIFETIMES"
         and qualified["source_sha256"] == SOURCE and qualified["native_sha256"] == IMAGE
         and qualified["original_requests"] == 326 and qualified["original_refusals"] == 199
         and qualified["explicit_successors"] == 127 and qualified["actual_native_children"] == 10
         and qualified["complete_physical_replay"] is qualified["all_inputs_unchanged"] is True,
         "complete fresh required views and every fixed3 alias lifetime")
    for value in (actual, qualified):
        for spelling, pin in value["inputs"].items():
            inputs.bind(spelling, pin["sha256"], pin["bytes"], pin.get("mode"))
    for kind in ("f64", "half"):
        row = actual["entries"][kind]
        need(entry.entry_census(kind, row["actual"]) == row["counts"],
             "complete original entry partition and actual transport identity")
        directory = path.parent / ("entry-" + kind)
        need(entry.inventory(directory) == row["actual_evidence_inventory"],
             "entire original entry evidence unchanged before full-matrix replay")
    return actual, qualified, path.parent


def callback(kind, category, spec, wanted, context):
    if category == "numeric_groups":
        return lambda driver: context.old_run.numeric_case(driver, spec, wanted)
    if category == "boundary_cases":
        return lambda driver: context.old_run.boundary_case(driver, spec, wanted)
    need(category == "allocation_controls", "all entries use actual retained complete successors")
    if kind == "f64":
        return lambda driver: context.controls.allocation_control(driver, spec)
    return lambda driver: context.controls.allocation_control(driver, spec, wanted)


def replay(kind, category, folder, row, spec, wanted, context, owner, physical, pure, args,
           current, inputs, build, built, references, alias_reference, parents, integration, bound, entry):
    case = physical.RecordedCase(folder, row, context.original["native"], owner, bound)
    driver = physical.driver_for(case, context.old_run, args, context.reference, context.compare)
    saved = physical.SavedIO(case, driver)
    controls = saved.controls(context.controls)
    successor = None
    if category == "numeric_groups":
        details = context.old_run.numeric_case(driver, spec, wanted)
        if kind == "f64":
            pure.original_numeric_output(case, details)
    elif category == "boundary_cases":
        details = context.old_run.boundary_case(driver, spec, wanted)
    elif category == "entry_groups":
        successor = current.successors(kind, context.source, controls["entry_controls"], build, built,
            references, alias_reference, parents, integration, inputs, original_owner=owner)
        details = successor.execute(driver)
        entry.entry_census(kind, row)
    else:
        details = (controls["allocation_control"](driver, spec) if kind == "f64"
                   else controls["allocation_control"](driver, spec, wanted))
        pure.original_resource_recovery(saved, details)
    if kind == "f64":
        pure.original_nonnumeric_output(category, case)
    else:
        need(not hasattr(case.directory, "appends"), "unchanged Half physical-directory ABI")
    cleanup = driver.cleanup()
    transport = driver.n.finish()
    pure.original_replay_comparison(details, cleanup, driver, row)
    need(transport == row["transport"], "same actual complete transport and EOF receipt after full replay")
    successor_proof = None
    if successor is not None:
        successor.typed_admission.recheck(successor.typed)
        successor.current.recheck()
        successor.alias_physical.recheck()
        successor_proof = dict(construction=successor.construction,
            typed=successor.typed.proof, alias=successor.alias.proof,
            methods=entry.methods(context, owner, successor.components, successor.typed,
                                  successor.alias, physical, bound))
    return dict(category=category, directory=str(folder), name=row["name"], pid=case.receipt["pid"],
        start_ticks=case.receipt["start_ticks"], frames=case.s.frames, checks=len(driver.checks),
        tensor_public_storage_reconstructions=case.tensor_calls, owner_blobs=len(case.blob_bytes),
        complete_snapshot_predicate_calls=case.snapshot_calls, frame_predicates=len(case.boundaries),
        original_details=details,
        numeric_progress_bytes=(sum(len(item["raw"]) for item in case.directory.appends.values()) if kind == "f64" else 0),
        resource_readback=dict(reads=saved.reads, existing_output_comparisons=saved.writes,
            original_recorded_prlimit_sequence=saved.limit_calls, new_prlimit_or_proc_read_executed=False),
        entry_successor=successor_proof, complete_original_predicates_replayed=(category == "entry_groups"),
        current_pool_owner_profile=(category != "entry_groups"),
        all_other_original_predicates_replayed=True,
        all_blob_bytes_consumed=True, replay_native_children=0)


def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated complete-matrix process")
    current, inputs, entry, plans = dependencies()
    pool = pool_module(current, inputs)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    build = args.build.resolve(strict=True)
    old_path = list(sys.path)
    sys.path.insert(0, str(ROOT / "tests"))
    started = time.monotonic()
    report = dict(schema="heptatorch.canonical2483.original95-current-pool.v1", status="FAIL",
        source_sha256=SOURCE, native_sha256=IMAGE, matrices={}, failures=[],
        additional_actual_native_children=0, reused_actual_entry_children=2,
        replay_native_children=0, Torch_executed_by_native_reader=False,
        original35_qualified=False, full_pytorch_rewrite_complete=False)
    try:
        selected_python = Path(sys.executable).resolve(strict=True)
        actual_python = Path("/proc/self/exe").resolve(strict=True)
        need(actual_python == selected_python, "actual worker executable equals the selected observer interpreter")
        inputs.bind(selected_python)
        proc_stat = Path("/proc/self/stat").read_bytes()
        stat_path = output / "observer.proc.stat"
        with stat_path.open("xb") as stream:
            stream.write(proc_stat)
        inputs.bind(stat_path)
        fields = proc_stat.decode().rsplit(")", 1)[1].split()
        report["actual_observer"] = dict(pid=os.getpid(), start_ticks=int(fields[19]),
            python=dict(path=str(selected_python), **inputs.rows[str(selected_python)]),
            proc_executable=str(actual_python), actual_python_matches_selected=True,
            proc_stat_file=str(stat_path), original_worker_identity_inferred=False)
        preparation = entry.bind_preparation(args.preparation, current, inputs)
        references = json.loads(inputs.bind(args.references))
        need(references["status"] == "PASS_COMPLETE_ORIGINAL_ENTRY_SHARED_REFERENCES"
             and references["all_inputs_unchanged"] is references["fresh_Torch_observations"] is True,
             "same complete fresh original shared references")
        for spelling, pin in references["inputs"].items():
            inputs.bind(spelling, pin["sha256"], pin["bytes"], pin["mode"])
        entries, qualified_entries, entry_output = bind_entries(
            args.entries, args.entry_qualification, entry, current, inputs)
        built = current.bind_current(build, inputs, entry_output / "admission")
        need(ordinary(built) == entries["complete_current_build"], "same complete source and cold artifacts as actual entry children")
        integration, parents, parent_proof = current.parent_wrappers(entry_output / "observers", inputs)
        need(ordinary(parent_proof) == entries["entry_source_inverses"], "same whole entry successor source inverses")
        report["complete_current_build"] = built
        report["current_pool_allocator"] = pool.bind_allocator(build, inputs)
        report["entry_report"] = dict(path=str(args.entries.resolve(strict=True)),
            sha256=sha(inputs.bind(args.entries)), qualification_path=str(args.entry_qualification.resolve(strict=True)),
            qualification_sha256=sha(inputs.bind(args.entry_qualification)))
        all_children = []
        for kind in ("f64", "half"):
            # The unchanged Native constructor creates only its immediate child directory.
            (output / kind).mkdir(exist_ok=False)
            with entry.original_context(kind, preparation, current, inputs) as context:
                bridge, original_groups = original_plan(kind, context, current, inputs)
                matrix = header(kind, context, bridge, original_groups, current, inputs)
                matrix["entry_groups"][0] = entries["entries"][kind]["actual"]
                report["matrices"][kind] = dict(stage="prepared", actual=matrix)
                owner, owner_proof = current.owner(kind, context.source, entry_output / "observers", inputs)
                current_owner, pool_proof = pool.adapt(kind, owner, current, inputs, output / "current-owners")
                physical, physical_proof = current.readback(kind, entry_output / "observers", inputs)
                pure, source_proof = plans.bind(kind, output / "original-plans", current, inputs)
                pure.original_census(matrix, context.old_run, original_groups, bridge)
                jobs = pure.original_jobs(original_groups, context.reference, context.old_run, matrix)
                need(len(jobs) == sum(COUNTS[kind]), "complete original job population before execution")
                bound = physical.Bound(inputs)
                method_bindings = complete_methods(context, owner, physical, bound, pure)
                current_method_bindings = complete_methods(context, current_owner, physical, bound, pure)
                native_args = types.SimpleNamespace(build_directory=build, expected_native_sha256=IMAGE)
                results, retained = [], {}
                positions = dict.fromkeys(CATEGORIES, 0)
                for category, name, existing, spec, wanted in jobs:
                    index = positions[category]
                    positions[category] += 1
                    selected_owner = owner if category == "entry_groups" else current_owner
                    if category == "entry_groups":
                        folder = entry_output / ("entry-" + kind)
                        row = existing
                        need(entry.inventory(folder) == entries["entries"][kind]["actual_evidence_inventory"],
                             "same complete earlier native entry evidence")
                    else:
                        folder = output / kind / name
                        # The original physical qualifier receives the complete JSON report.
                        # Preserve that exact ABI without dropping or selecting any field.
                        row = ordinary(context.old_run.run_child(native_args, selected_owner, folder, context.reference,
                            context.compare, pure.original_name(category, spec),
                            callback(kind, category, spec, wanted, context)))
                        report["additional_actual_native_children"] += int(row["native_started"] is True)
                        matrix[category][index] = row
                    if row.get("status") != "PASS":
                        print(json.dumps(dict(stage=kind + "/" + name, actual_child_failure=row), sort_keys=True), flush=True)
                    need(row["status"] == "PASS" and row["error"] is None and not row.get("EOF_error"),
                         "complete actual original child succeeded: " + kind + "/" + name)
                    pure.original_child_identity(category, spec, row)
                    before = entry.inventory(folder)
                    result = replay(kind, category, folder, row, spec, wanted, context, selected_owner, physical, pure,
                        native_args, current, inputs, build, built, references, args.alias_reference,
                        parents, integration, bound, entry)
                    if category == "entry_groups":
                        original = entries["entries"][kind]
                        need(ordinary(result["entry_successor"]["construction"]) == original["current_construction"]
                             and result["entry_successor"]["methods"] == original["original_method_bindings"],
                             "identical complete current entry construction and callable sources")
                    need(entry.inventory(folder) == before, "all actual evidence bytes and modes unchanged after full replay")
                    retained[name] = dict(path=str(folder), files=before)
                    results.append(result)
                    all_children.append((result["pid"], result["start_ticks"]))
                    print(json.dumps(dict(stage=kind + "/" + name, status="PASS_ORIGINAL_CHILD_AND_FULL_REPLAY",
                        frames=result["frames"], checks=result["checks"],
                        actual_child_reused=(category == "entry_groups"))), flush=True)
                matrix["frames"] = sum(row["frames"] for row in results)
                pure.original_census(matrix, context.old_run, original_groups, bridge)
                pure.original_final_census(matrix, results)
                if kind == "f64":
                    pure.original_numeric_terminal(results)
                need(tuple(positions[key] for key in CATEGORIES) == COUNTS[kind],
                     "every complete original category exhausted exactly")
                need(complete_methods(context, owner, physical, bound, pure) == method_bindings,
                     "every original callable remains the same complete physical source")
                need(complete_methods(context, current_owner, physical, bound, pure) == current_method_bindings,
                     "every current-profile callable remains the same complete physical source")
                bound.recheck()
                report["matrices"][kind] = dict(status="PASS_COMPLETE_ORIGINAL_MATRIX_AND_REPLAY",
                    actual=matrix, children=results,
                    original_input_values=plans.SUBJECTS[kind]["input_values"],
                    exact_original_plan_derivation=source_proof,
                    original_method_bindings=method_bindings,
                    current_pool_method_bindings=current_method_bindings, current_pool_owner_inverse=pool_proof,
                    owner_identity_inverse=owner_proof, physical_reader_identity_inverse=physical_proof,
                    complete_original_reference_provenance=preparation["kinds"][kind],
                    actual_evidence=retained, complete_physical_replay=True,
                    replay_native_children=0, physical_inputs=bound.rows)
                dump(output / kind / "matrix.json", ordinary(report["matrices"][kind]))
        need(len(all_children) == len(set(all_children)) == len({pid for pid, _ in all_children}) == 95
             and report["additional_actual_native_children"] == 93,
             "all95 distinct actual children, exactly93 new plus two actual complete entry children")
        need(current.bind_current(build, inputs, entry_output / "admission") == built,
             "complete current build unchanged after the entire original95 population")
        inputs.recheck()
        need("torch" not in sys.modules, "native and physical readers import no reference runtime")
        children = [row for matrix in report["matrices"].values() for row in matrix["children"]]
        report.update(status="PASS_CANONICAL2483_ORIGINAL95_CURRENT_POOL_AND_PHYSICAL_REPLAY",
            complete_original_children=95, original_numeric_groups=59, original_boundary_cases=28,
            original_entry_groups=2, original_allocation_controls=6,
            original_numeric_input_values=2706390, original_entry_requests=326,
            original_entry_refusals=199, explicit_entry_successors=127,
            frames=sum(row["frames"] for row in children), checks=sum(row["checks"] for row in children),
            complete_snapshot_predicate_calls=sum(row["complete_snapshot_predicate_calls"] for row in children),
            tensor_public_storage_reconstructions=sum(row["tensor_public_storage_reconstructions"] for row in children),
            owner_blobs=sum(row["owner_blobs"] for row in children), native_child_EOFs=190,
            complete_original47_48=True, complete_physical_replay=True,
            all_original_numerical_predicates_unchanged=True, all_original_reference_bytes_retained=True,
            all_original_resource_predicates_unchanged=True, all_other_original_Owner_predicates_unchanged=True,
            current_pool_profile_children=93, original_power_of_two_profile_children=2,
            historical_pool_failure_reclassified=False,
            old_native_PASS_transferred=False, historical_reference_process_identity_inferred=False,
            all_inputs_unchanged=True, inputs=inputs.rows)
    except BaseException as error:
        report["failures"].append(dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        print(report["failures"][-1]["traceback"], file=sys.stderr, flush=True)
    finally:
        sys.path[:] = old_path
        report["seconds"] = time.monotonic() - started
        report["inputs"] = inputs.rows
        dump(output / "report.json", ordinary(report))
    print(json.dumps({key: report[key] for key in (
        "status", "additional_actual_native_children", "complete_original_children",
        "original_numeric_input_values", "frames", "checks") if key in report}), flush=True)
    return 0 if report["status"] == "PASS_CANONICAL2483_ORIGINAL95_CURRENT_POOL_AND_PHYSICAL_REPLAY" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "preparation", "references", "alias-reference",
                 "entries", "entry-qualification", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    return run(parser.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
