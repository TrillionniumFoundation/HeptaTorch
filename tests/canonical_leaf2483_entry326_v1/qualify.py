#!/usr/bin/env python3
"""Execute all original87+239 entry requests and replay every retained predicate."""
import argparse
import contextlib
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREPARATION = "d645ce047e0c65b79a9c42cecd6126fdad3f02daffeb7ed142d6707f3ae0f7d5"
EXPECTED = {"f64": (87, 58, 29, 1, 1), "half": (239, 141, 98, 2, 2)}
SOURCE = "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"
IMAGE = "acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd"


def need(value, message):
    if not value:
        raise ValueError("complete original326 entry gate: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def load(path, name):
    path = Path(path).resolve(strict=True)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ordinary(value):
    return json.loads(json.dumps(value, allow_nan=False))


def inventory(directory):
    root = Path(directory).resolve(strict=True)
    result = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink() and (path.is_file() or path.is_dir()), "ordinary retained evidence tree")
        if path.is_file():
            raw = path.read_bytes()
            result[path.relative_to(root).as_posix()] = dict(bytes=len(raw), sha256=sha(raw),
                                                            mode=path.stat().st_mode & 0o777)
    return result


def bind_preparation(path, current, inputs):
    path = Path(path).resolve(strict=True)
    value = json.loads(inputs.bind(path))
    need(value["status"] == "PASS_COMPLETE_ORIGINAL326_SOURCE_AND_REFERENCE_PREPARATION_ONLY"
         and value["original_requests"] == 326 and value["complete_original_package_members"] == 580
         and value["complete_original_producer_inputs"] == 242
         and value["all_inputs_unchanged"] is True
         and value["native_executed"] is value["Torch_executed"] is value["compiler_executed"] is False,
         "complete original source/reference preparation with no inherited native qualification")
    inputs.bind(ROOT / "tests/original35_entry326_v1/prepare.py", PREPARATION)
    for spelling, pin in value["inputs"].items():
        inputs.bind(spelling, pin["sha256"], pin["bytes"], pin["mode"])
    for kind in ("f64", "half"):
        fixture = current.module(ROOT / ("tests/current_runtime_" + kind + "_fixtures.py"), inputs)
        row = value["kinds"][kind]
        fixture.bind_reference(ROOT, Path(row["reference"]), Path(row["source"]), inputs)
    return value


@contextlib.contextmanager
def original_context(kind, preparation, current, inputs):
    """All original packages, source predicates, comparisons and references."""
    source = Path(preparation["kinds"][kind]["source"]).resolve(strict=True)
    reference_directory = Path(preparation["kinds"][kind]["reference"]).resolve(strict=True)
    fixture = current.module(ROOT / ("tests/current_runtime_" + kind + "_fixtures.py"), inputs)
    common_fixture = current.module(ROOT / "tests/current_runtime_f64_fixtures.py", inputs)
    bridge = current.module(source / "bridge.py", inputs)
    if kind == "f64":
        entry = current.module(source / "current48.py", inputs)
        adapter_type = common_fixture.current_adapter_type(entry.adapter_type(bridge), bridge, ROOT,
                                                           (ROOT / "tests/current_runtime_f64_fixtures.py",), kind)
    else:
        adapter_type = common_fixture.current_adapter_type(bridge.Adapter, bridge, ROOT,
            (ROOT / "tests/current_runtime_f64_fixtures.py", ROOT / "tests/current_runtime_half_fixtures.py"), kind)
    with bridge.original_modules() as (originals, old_run, startup):
        adapter = adapter_type(originals, old_run, startup)
        manifest = adapter.bind_package(inputs)
        # The original physical qualifiers compare JSON-shaped complete proof
        # records. Preserve every field while admitting the tuple/list encoding
        # of the retained preparation report through the same ordinary() ABI.
        source_proof = ordinary(adapter.candidate_admission(ROOT, inputs))
        need(manifest == fixture.READER
             and source_proof == preparation["kinds"][kind]["historical_source_admission"],
             "complete identical original historical source predicates and reader package")
        if kind == "f64":
            mapping = json.loads(inputs.bind(source / "frozen-candidate719/original55-mapping.json", old_run.MAPPING))
            plan = old_run.groups(inputs, mapping)
            compare, comparison = old_run.comparator(inputs)
            reference = adapter.reference(reference_directory / "report.json", fixture.REFERENCE,
                                          inputs, plan, bridge.PRODUCER)
            controls = adapter.current_controls
        else:
            plan = adapter.groups(ROOT, inputs)
            compare, comparison = adapter.comparisons(ROOT, inputs)
            reference = old_run.Reference(reference_directory / "report.json", fixture.REFERENCE, inputs,
                                          plan, bridge.PRODUCER_MANIFEST, comparison)
            controls = originals["controls"]
        need(old_run.Reference.__init__.__globals__["SOURCE"] == bridge.PRODUCER_SOURCE,
             "the complete original Torch reference namespace remains historical")
        yield types.SimpleNamespace(source=source, reference=reference, reference_directory=reference_directory,
            original=originals, old_run=old_run, adapter=adapter, controls=controls,
            compare=compare, comparison=comparison, source_proof=source_proof,
            original_producer_source=bridge.PRODUCER_SOURCE)


def methods(context, owner, components, typed, alias, physical, bound):
    bindings = {}
    selected = {
        "Driver.__init__": context.old_run.Driver.__init__,
        "Driver.check": context.old_run.Driver.check,
        "Driver.observe": context.old_run.Driver.observe,
        "Driver.mark": context.old_run.Driver.mark,
        "Driver.cleanup": context.old_run.Driver.cleanup,
        "run_child": context.old_run.run_child,
        "Native.capture": context.original["native"].Native.capture,
        "Native.exchange": context.original["native"].Native.exchange,
        "Native.one": context.original["native"].Native.one,
        "Native.tensor": context.original["native"].Native.tensor,
        "Native.create": context.original["native"].Native.create,
        "Native.view": context.original["native"].Native.view,
        "Native.finish": context.original["native"].Native.finish,
        "owner.verify_snapshot": owner.verify_snapshot,
        "owner.verify_frame_boundary": owner.verify_frame_boundary,
        "controls.entry_controls": context.controls.entry_controls,
        "controls.reject": context.controls.reject,
        "typed.prepare_entry": typed.prepare_entry,
        "typed.success": typed.success,
        "typed.observe": typed.observe,
        "typed.companion": typed.companion,
        "typed.frame": typed.frame,
        "alias.prepare_entry": alias.prepare_entry,
        "alias.request": alias.request,
        "alias.success": alias.success,
        "alias.observe": alias.observe,
        "alias.frame": alias.frame,
    }
    boundary = alias.current.library.physical
    for name in ("decode", "data_aliased", "released", "dense", "recheck"):
        selected["alias_owner_boundary." + name] = getattr(boundary, name)
    for name in ("data_aliased", "released", "dense"):
        selected["original_alias_physical." + name] = getattr(boundary.physical, name)
    selected["fixed3_owner.decode_owner"] = boundary.owner.decode_owner
    selected["fixed3_owner.verify_snapshot"] = boundary.owner.verify_snapshot
    for label, component in components.items():
        if hasattr(component, "fe_owner"):
            selected[label + ".fe_owner.verify_fe_promotion_tombstone"] = component.fe_owner.verify_fe_promotion_tombstone
        for name in ("observe", "prepare_entry", "wrap_entry", "exchange", "exchange_fe",
                     "single_success", "fe_success", "success", "unary", "view"):
            function = getattr(component, name, None)
            if isinstance(function, (types.FunctionType, types.MethodType)):
                selected[label + "." + name] = function
    for label, function in selected.items():
        bindings[label] = physical.method_binding(function, bound)
    return bindings


def entry_census(kind, row):
    requests, refusals, successes, detaches, aliases = EXPECTED[kind]
    need(row["status"] == "PASS" and row["native_started"] is True and row["error"] is None
         and "EOF_error" not in row, "actual original entry child completed successfully")
    details, operations = row["details"], row["operations"]
    need(details["original_entry_requests"] == len(operations) == requests
         and details["actual_refusals"] == refusals
         and details["actual_successful_detaches"] == detaches
         and details["actual_successful_data_aliases"] == aliases,
         "complete original entry denominator and explicit current partition")
    need(sum(item["expected_status"] == 0 for item in operations) == successes
         and sum(item["expected_status"] != 0 for item in operations) == refusals
         and all(item["actual_status"] == item["expected_status"] for item in operations),
         "every original refusal or explicit success has its actual expected status")
    transport = row["transport"]
    need(transport["status"] == "PASS" and transport["exit_code"] == 0
         and transport["stdout_EOF"] is True and transport["stderr_EOF"] is True
         and transport["forced_cleanup"] is False and transport["errors"] == []
         and transport["actual_proc_exe_sha256"] == transport["selected_native_sha256"] == IMAGE,
         "actual selected executable and both completed physical EOFs")
    return dict(requests=requests, refusals=refusals, successes=successes, detaches=detaches,
                data_aliases=aliases, pid=transport["pid"], start_ticks=transport["start_ticks"],
                frames=row["frames"], checks=len(row["checks"]), marks=len(row["observations"]))


def view_companions(build, references, output, current, inputs):
    """Execute unchanged full lifetime comparators for all three required old views."""
    run = current.imported("f64_view.run", inputs)
    native = current.imported("f64_view.native", inputs)
    evidence = current.module(ROOT / "tests/original35_entry326_v1/references.py", inputs)
    pair = current.reference_pair(references, "f64_view")
    observed, families, view_role = evidence.read_view(pair["root"], pair["execution"], inputs)
    need(observed["strict_reference_qualified"] is True, "complete original188 actual view reference")
    wire = native.load_wire(ROOT, inputs.bind)
    output.mkdir(parents=True, exist_ok=False)
    results, replayed = [], []
    for index in (174, 175, 176):
        row = observed["report"]["rows"][index]
        need(row["index"] == index and row["accepted"] is True, "exact original view companion")
        plan = ("case-%03d" % index, native.compare, (row,), observed)
        saved = run.execute_plan(build, output, plan, wire, inputs, False)
        results.append(saved)
        need(saved["status"] == "PASS", "complete actual original view companion lifetime")
        fresh = run.execute_plan(build, output, plan, wire, inputs, True)
        replayed.append(fresh)
        need(fresh == saved, "every original view numerical/metadata/lifetime predicate replays")
    need(results == replayed, "complete required view companions and full physical replay")
    return dict(original_indices=[174, 175, 176], original188_reference_sha256=observed["report_sha256"],
        actual_native_children=3, complete_physical_replay=True,
        complete_original_family_reference_predicates=True, explicit_actual_reference_role=view_role,
        complete_original_companions_executed=True, entire1124_or1175_gate_claimed=False,
        results=results, frames=sum(row["finish"]["frames"] for row in results),
        checks=sum(row["checks"] for row in results),
        owner_reads=sum(row["finish"]["owner_reads"] for row in results))


def run(build, preparation_path, collection_path, alias_reference, output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized Python -I -S -B")
    current = load(HERE / "admission.py", "entry326_current_admission")
    inputs = current.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(HERE / "admission.py")
    build = Path(build).resolve(strict=True)
    output = Path(output).absolute()
    output.mkdir(parents=True, exist_ok=False)
    saved_path = list(sys.path)
    sys.path.insert(0, str(ROOT / "tests"))
    start = time.monotonic()
    report = dict(schema="heptatorch.canonical2483.complete-original326-entry.v1",
        status="FAIL", source_sha256=SOURCE, native_sha256=IMAGE, entries={}, failures=[],
        original47_48_complete=False, original35_qualified=False, full_pytorch_rewrite_complete=False,
        replay_native_children=0, Torch_executed_by_native_reader=False)
    try:
        preparation = bind_preparation(preparation_path, current, inputs)
        references = json.loads(inputs.bind(collection_path))
        need(references["status"] == "PASS_COMPLETE_ORIGINAL_ENTRY_SHARED_REFERENCES"
             and references["all_inputs_unchanged"] is True and references["fresh_Torch_observations"] is True,
             "complete fresh shared references, never manufactured expected values")
        for spelling, pin in references["inputs"].items():
            inputs.bind(spelling, pin["sha256"], pin["bytes"], pin["mode"])
        built = current.bind_current(build, inputs, output / "admission")
        report["complete_current_build"] = built
        entry_integration, parents, parent_proof = current.parent_wrappers(output / "observers", inputs)
        report["entry_source_inverses"] = parent_proof
        report["view_companions"] = view_companions(build, references, output / "view-companions", current, inputs)
        for kind in ("f64", "half"):
            directory = output / ("entry-" + kind)
            with original_context(kind, preparation, current, inputs) as context:
                owner, owner_proof = current.owner(kind, context.source, output / "observers", inputs)
                physical, physical_proof = current.readback(kind, output / "observers", inputs)
                bound = physical.Bound(inputs)
                live = current.successors(kind, context.source, context.controls.entry_controls, build, built,
                    references, alias_reference, parents, entry_integration, inputs, original_owner=owner)
                bindings = methods(context, owner, live.components, live.typed, live.alias, physical, bound)
                args = types.SimpleNamespace(build_directory=build, expected_native_sha256=IMAGE)
                name = ("explicit-dtype-raw-and-noAD-boundaries" if kind == "f64"
                        else "public5-6-private3-and-noAD-refusals")
                row = context.old_run.run_child(args, owner, directory, context.reference,
                                               context.compare, name, live.execute)
                report["entries"][kind] = dict(stage="actual-child-complete", actual=row)
                if row.get("status") != "PASS":
                    print(json.dumps(dict(stage=kind, actual_child_failure=row), sort_keys=True), flush=True)
                counts = entry_census(kind, row)
                print(json.dumps(dict(stage=kind, status="PASS_ACTUAL_ORIGINAL_ENTRY_REPLAY_PENDING", **counts)),
                      flush=True)
                live.typed_admission.recheck(live.typed)
                live.current.recheck()
                live.alias_physical.recheck()
                original_inventory = inventory(directory)

                recorded = physical.RecordedCase(directory, row, context.original["native"], owner, bound)
                driver = physical.driver_for(recorded, context.old_run, args, context.reference, context.compare)
                saved = physical.SavedIO(recorded, driver)
                controls = saved.controls(context.controls)
                replay = current.successors(kind, context.source, controls["entry_controls"], build, built,
                    references, alias_reference, parents, entry_integration, inputs, original_owner=owner)
                replay_bindings = methods(context, owner, replay.components, replay.typed, replay.alias, physical, bound)
                need(bindings == replay_bindings, "identical complete original callable sources in both passes")
                details = replay.execute(driver)
                cleanup = driver.cleanup()
                transport = driver.n.finish()
                need(ordinary(details) == row["details"] and ordinary(cleanup) == row["cleanup_owner"]
                     and ordinary(driver.checks) == row["checks"] and ordinary(driver.marks) == row["observations"]
                     and ordinary(driver.operations) == row["operations"] and transport == row["transport"],
                     "all original operations numeric/Owner checks mappings and actual EOF replay exactly")
                need(live.construction == replay.construction
                     and live.typed.proof == replay.typed.proof and live.alias.proof == replay.alias.proof,
                     "complete current construction and typed/alias observations and shared lifetimes replay exactly")
                if kind == "f64":
                    need(recorded.directory.appends == {}, "original F64 entry has no numeric-progress appends")
                else:
                    need(not hasattr(recorded.directory, "appends"),
                         "retain the actual original Half physical-directory interface")
                replay.typed_admission.recheck(replay.typed)
                replay.current.recheck()
                replay.alias_physical.recheck()
                bound.recheck()
                need(inventory(directory) == original_inventory, "every retained actual evidence byte and mode unchanged")

                # Corrupt a complete independent copy. The actual full physical
                # reader must reject it before any entry replay can obtain PASS.
                private = output / ("corruption-" + kind)
                shutil.copytree(directory, private)
                path = private / "raw/responses.frames.bin"
                damaged = bytearray(path.read_bytes())
                need(damaged, "actual complete response stream")
                damaged[-1] ^= 1
                path.write_bytes(damaged)
                failure = None
                try:
                    physical.RecordedCase(private, row, context.original["native"], owner,
                                          physical.Bound(current.Inputs()))
                except (AssertionError, ValueError) as error:
                    failure = dict(type=type(error).__name__, message=str(error))
                need(failure is not None and inventory(directory) == original_inventory,
                     "actual reader rejects private corruption without changing actual evidence")
                report["entries"][kind] = dict(counts=counts, actual=row,
                    historical_source_admission=context.source_proof, original_comparison_inverse=context.comparison,
                    original_reference_report_sha256=sha(inputs.bind(context.reference_directory / "report.json")),
                    original_reference_producer_source=context.original_producer_source,
                    current_construction=live.construction,
                    owner_identity_inverse=owner_proof, physical_reader_identity_inverse=physical_proof,
                    original_method_bindings=bindings,
                    physical=dict(frames=recorded.s.frames, owner_blobs=len(recorded.blob_bytes),
                        complete_snapshot_predicate_calls=recorded.snapshot_calls,
                        tensor_public_storage_reconstructions=recorded.tensor_calls,
                        frame_predicates=len(recorded.boundaries), all_blob_bytes_consumed=True,
                        original_resource_reads=saved.reads, original_output_comparisons=saved.writes,
                        actual_native_children=0, new_proc_reads_or_prlimit_calls=False),
                    corruption_control=failure, actual_evidence_inventory=original_inventory,
                    complete_original_predicates_replayed=True, all_inputs_unchanged=True)
                print(json.dumps(dict(stage=kind, status="PASS_COMPLETE_ORIGINAL_ENTRY_AND_REPLAY", **counts)),
                      flush=True)
        need(set(report["entries"]) == {"f64", "half"}, "both complete original entrances")
        totals = {key: sum(row["counts"][key] for row in report["entries"].values())
                  for key in ("requests", "refusals", "successes", "detaches", "data_aliases", "frames", "checks", "marks")}
        need((totals["requests"], totals["refusals"], totals["successes"], totals["detaches"], totals["data_aliases"])
             == (326, 199, 127, 3, 3), "complete original326/199/127 partition")
        children = {(row["counts"]["pid"], row["counts"]["start_ticks"]) for row in report["entries"].values()}
        need(len(children) == 2, "two distinct actual complete entry children")
        need(current.bind_current(build, inputs, output / "admission") == built,
             "complete actual source, tools, build processes and ELF remain unchanged")
        inputs.recheck()
        need("torch" not in sys.modules, "native/replay coordinator imports no Torch")
        report.update(status="PASS_CANONICAL2483_COMPLETE_ORIGINAL326_AND_PHYSICAL_REPLAY",
            counts=totals, actual_entry_native_children=2, actual_view_companion_children=3,
            all_inputs_unchanged=True, complete_physical_replay=True, original_request_recipes_unchanged=True,
            complete_old_reference_provenance_retained=True,
            separate_complete_alias3_lifetimes_required=True, inputs=inputs.rows)
    except BaseException as error:
        report["failures"].append(dict(type=type(error).__name__, message=str(error),
                                      traceback=traceback.format_exc()))
        print(report["failures"][-1]["traceback"], file=sys.stderr, flush=True)
    finally:
        sys.path[:] = saved_path
        report["seconds"] = time.monotonic() - start
        report["inputs"] = inputs.rows
        dump(output / "report.json", ordinary(report))
    print(json.dumps(dict(status=report["status"], output=str(output)), sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_CANONICAL2483_COMPLETE_ORIGINAL326_AND_PHYSICAL_REPLAY" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--preparation", type=Path, required=True)
    parser.add_argument("--references", type=Path, required=True)
    parser.add_argument("--alias-reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    return run(args.build, args.preparation, args.references, args.alias_reference, args.output)


if __name__ == "__main__":
    raise SystemExit(main())
