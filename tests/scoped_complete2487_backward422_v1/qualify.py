#!/usr/bin/env python3
"""Independently reread every original backward422 record on the same scoped_complete2487 cold pair."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok, message):
    if not ok:
        raise AssertionError("complete scoped_complete2487 backward422 readback: " + message)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ordinary complete retained record")
    raw = path.read_bytes()
    result = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    need(path.read_bytes() == raw, "whole record remains stable")
    return result


def read(path):
    path = Path(path)
    before = identity(path)
    raw = path.read_bytes()
    need(before == dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == identity(path),
         "stable complete JSON record")
    return json.loads(raw)


def dump(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def load(name):
    path = HERE / (name + ".py")
    spec = importlib.util.spec_from_file_location("scoped_complete2487_backward422_final_" + name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = value
    spec.loader.exec_module(value)
    return value


def inventory(directory):
    directory = Path(directory).resolve(strict=True)
    result = {}
    for path in sorted(directory.rglob("*")):
        need(not path.is_symlink(), "whole evidence tree has ordinary retained paths")
        if path.is_file():
            result[path.relative_to(directory).as_posix()] = identity(path)
    need(result, "nonempty complete retained evidence population")
    return result


def process(directory, label, value):
    for stream in ("stdout", "stderr"):
        path = directory / (label + "." + stream + ".bin")
        need(identity(path) == value[stream], "complete original process stream: " + label)
    need(value["exit_code"] == 0 and value["stdout_EOF"] is value["stderr_EOF"] is True
         and value["stderr"]["bytes"] == 0
         and read(directory / (label + ".process.json")) == value,
         "every original supervisor result, stream and EOF remains exact")


def native44_rollback_extent(records):
    """Independently derive the rollback extent from each retained failed frame and both whole Owners."""
    root = Path(records).resolve(strict=True) / "native"
    complete = read(root / "report.json")
    need(complete["status"] == "PASS_NEW_NATIVE44_AGAINST_FRESH_TORCH30"
         and complete["children"] == len(complete["cases"]) == 44,
         "complete original native44 case population for physical rollback accounting")
    totals = dict(cases=0, frames=0, rollback_frames=0, rollback_bytes=0)
    cases = []
    seen = set()
    for declared in complete["cases"]:
        name = declared["case_id"]
        need(type(name) is str and Path(name).name == name and name not in ("", ".", "..")
             and name not in seen, "one ordinary exact native44 case directory")
        seen.add(name)
        folder = root / name
        observation = read(folder / "observations.json")
        events = read(folder / "events.json")
        objects = read(folder / "owner-objects.json")
        exchanges = [(index, event) for index, event in enumerate(events) if event["kind"] == "exchange"]
        frames = observation["frames"]
        need(len(exchanges) == len(frames) == declared["result"]["frames"],
             "every complete physical frame participates in rollback accounting")
        decoded = {}
        def owner_bytes(event):
            digest = event["sha256"]
            need(type(digest) is str and len(digest) == 64
                 and all(letter in "0123456789abcdef" for letter in digest),
                 "one complete lowercase content-addressed Owner hash")
            fact = objects[digest]
            relative = "owners/" + digest + ".bin.gz"
            need(event["file"] == fact["file"] == relative and fact["sha256"] == digest,
                 "before and after witnesses bind the original complete Owner object")
            if digest not in decoded:
                physical = folder / relative
                compressed_pin = identity(physical)
                compressed = physical.read_bytes()
                need(compressed_pin == dict(bytes=len(compressed), sha256=hashlib.sha256(compressed).hexdigest())
                     == dict(bytes=fact["compressed_bytes"], sha256=fact["compressed_sha256"])
                     == identity(physical), "all compressed Owner bytes and their stable exact identity")
                raw = gzip.decompress(compressed)
                need(len(raw) == fact["bytes"] and hashlib.sha256(raw).hexdigest() == digest,
                     "complete gzip EOF, decoded Owner extent and every original decoded byte")
                decoded[digest] = raw
            raw = decoded[digest]
            need(type(event["length"]) is int and len(raw) == event["length"]
                 and event["live"] == 1, "entire live Owner extent matches its original witness")
            return raw
        rows = []
        for ordinal, (frame, exchange_row) in enumerate(zip(frames, exchanges), 1):
            at, exchange = exchange_row
            need(frame["frame"] == exchange["frame"] == ordinal
                 and frame["request_sha256"] == exchange["request_sha256"]
                 and frame["response_sha256"] == exchange["response_sha256"]
                 and type(frame["expected_status"]) is int
                 and frame["observed_status"] == frame["expected_status"],
                 "the exact original frame, status and exchange are accounted in order")
            if frame["expected_status"] == 0:
                continue
            need(0 < at < len(events) - 1, "failed exchange has both recorded Owner witnesses")
            before, after = events[at - 1], events[at + 1]
            need(before["kind"] == after["kind"] == "owner"
                 and before["frame"] == ordinal - 1 and after["frame"] == ordinal
                 and before["label"] == frame["label"] + "-before"
                 and after["label"] == frame["label"] + "-after",
                 "exact adjacent pre- and post-refusal Owner events")
            need({key: value for key, value in before.items() if key not in ("frame", "label")}
                 == {key: value for key, value in after.items() if key not in ("frame", "label")},
                 "complete original Owner pointer, lifetime, extent, object identity and bytes remain equal")
            left, right = owner_bytes(before), owner_bytes(after)
            need(left == right, "every decoded pre- and post-refusal Owner byte is equal")
            if "owner_length" in frame:
                need(frame["owner_length"] == len(left)
                     and frame["owner_before_sha256"] == frame["owner_after_sha256"] == before["sha256"]
                     and frame["rollback"] is True,
                     "the retained non-raw refusal fields bind the same whole Owner")
            rows.append(dict(frame=ordinal, label=frame["label"], status=frame["expected_status"],
                owner_bytes=len(left), owner_sha256=before["sha256"],
                before=before, after=after, complete_decoded_Owner_equal=True))
        amount = sum(row["owner_bytes"] for row in rows)
        need(type(observation["rollback_bytes"]) is int and amount == observation["rollback_bytes"],
             "per-case rollback total derives from every actual complete failed-frame Owner")
        totals["cases"] += 1
        totals["frames"] += len(frames)
        totals["rollback_frames"] += len(rows)
        totals["rollback_bytes"] += amount
        cases.append(dict(case_id=name, frames=len(frames), rollback_frames=len(rows),
            rollback_bytes=amount, complete_original_failed_frames=rows,
            observation=identity(folder / "observations.json"), events=identity(folder / "events.json"),
            owner_objects=identity(folder / "owner-objects.json")))
    need(totals["cases"] == 44 and totals["frames"] == 736 and totals["rollback_frames"] > 0,
         "all original44 complete cases and all736 frames with their nonempty refusal population")
    return dict(schema="heptatorch.legacy-session2487.native44.rollback-extent.v1",
        status="PASS_COMPLETE_PHYSICAL_ROLLBACK_EXTENT_READBACK", counts=totals, cases=cases,
        original_capture="Run.call and CapturedRun.raw_refusal add each complete pre-refusal Owner length",
        whole_pre_post_pointer_and_decoded_bytes_equal=True, original_failed_frames_filtered=False,
        historical_image_total_not_transferred=True, native_executed=False, Torch_executed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "prepared", "finite284", "family94", "native44", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "original isolated unoptimized pure Python -I -S -B")
    application = args.application.resolve(strict=True)
    preparation = args.prepared.resolve(strict=True)
    folders = {name: getattr(args, name).resolve(strict=True) for name in ("finite284", "family94", "native44")}
    output = args.output.absolute()
    need(all(not output.is_relative_to(folder) and not folder.is_relative_to(output)
             for folder in (*folders.values(), preparation, application)),
         "fresh final receipt directory distinct from every original evidence tree")
    output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.scoped_complete2487.backward422.independent-final-readback.v1",
        status="RUNNING", native_executed=False, actual_Torch_executed=False,
        old_numerical_qualification_transferred=False, general_autograd_qualified=False,
        original_OPEN_obligations_unchanged=True, full_pytorch_rewrite_complete=False)
    try:
        binding = load("binding")
        before, inputs = binding.bind_application(application, ROOT, output / "build-before.json")
        prepare = load("prepare")
        prepared = prepare.prepared(preparation)
        need(prepared == read(preparation / "complete-input-readback.json"),
             "every complete original source and historical actual reference admitted again")
        snapshots = {name: inventory(folder) for name, folder in folders.items()}
        reports = {name: read(folder / "report.json") for name, folder in folders.items()}
        for name, folder in folders.items():
            row = reports[name]
            need(row["status"] == {
                "finite284": "PASS_ORIGINAL_FINITE284_ON_SCOPED_COMPLETE2487",
                "family94": "PASS_ORIGINAL_FAMILY94_ON_SCOPED_COMPLETE2487",
                "native44": "PASS_ORIGINAL_NATIVE44_ON_SCOPED_COMPLETE2487"}[name]
                 and row["functions"] == 2487 and row["source"] == binding.SOURCE
                 and row["binary"] == before["native"] and row["complete_build_rechecks_equal"]
                 and row["all_complete_inputs_unchanged"] and row["earlier_image_pass_transferred"] is False
                 and row["actual_native_executed"] is True and row["actual_torch_executed_this_run"] is False,
                 "all three complete original populations ran on this exact current source and native image")
            need(read(folder / "build-before.json") == read(folder / "build-after.json") == before
                 and identity(folder / "build-before.json") == row["build_before"]
                 and identity(folder / "build-after.json") == row["build_after"],
                 "all producers and this independent reader bind the same whole two-cold application")
            for path, pin in row["qualification_producers"].items():
                need(identity(path) == pin, "every original comparison producer and input remains complete")
            lock, native_binding = binding.bind_inputs(HERE / (name + "-inputs.json"), before)
            need(read(folder / "bound-inputs.json") == row["complete_native_input_binding"] == native_binding
                 and identity(folder / "bound-inputs.json") == row["bound_inputs"]
                 and native_binding["complete_field_inverse"] is True
                 and native_binding["original_numerical_inputs_changed"] is False,
                 "every complete input lock independently binds only the newly admitted actual native identity")
            copied = folder / "original-repository"
            need(inventory(copied) == lock["original_sources"], "exact complete original source-copy population")
            if name != "finite284":
                references = folder / ("actual-reference" if name == "family94" else "actual-reference30")
                need(inventory(references) == lock["actual_reference_files"],
                     "exact complete historical actual-reference copy population")

        finite = load("finite284")
        folder = folders["finite284"]
        native = read(folder / "native/report.json")
        row = reports["finite284"]
        process(folder, "native", row["process"])
        need(native["complete284"] and native["cases_executed"] == native["final_reclaimed_cases"] == 284
             and len(native["cases"]) == 284
             and native["counts"] == read(HERE / "finite284-inputs.json")["expected_counts"]
             and native["backwards"] == 1174 and native["transaction_rollbacks"] == 2026
             and native["frames"] == 12362 and native["full17_images"] == 17428
             and native["binary"]["sha256"] == before["native"]["sha256"]
             and not native["actual_torch_executed"] and not native["original_results_modified"],
             "every original finite case, backward, rollback, full tensor image and refusal is unchanged")
        owner, files = finite.read_owners(folder / "native", native)
        need(read(folder / "raw-files.json") == files, "all finite original raw records match their complete saved inventory")
        owner["raw_inventory"] = identity(folder / "raw-files.json")
        owner["native_report"] = identity(folder / "native/report.json")
        need(owner == row["owner_readback"] == read(folder / "owner-readback.json")
             and row["original_native_report"] == identity(folder / "native/report.json"),
             "complete original finite Owner reader independently repeated")
        dump(output / "finite284-owner-readback.json", owner)

        family = load("family94")
        folder = folders["family94"]
        copied = folder / "original-repository"
        wire = family.load(copied / "tests/typed_view_vjp_common_v1/original/wire/protocol.py",
                           "scoped_complete2487_backward422_final_original_wire")
        finite_transport, finite_files = family.read_raw(folders["finite284"] / "native", wire,
                                                         before["native"]["sha256"])
        need(finite_transport["transport_sessions"] == 284
             and finite_transport["complete_frames"] == 12362
             and finite_transport["owner_observations"] == owner["owner_observations"]
             and finite_transport["cumulative_owner_bytes"] == owner["cumulative_raw_bytes"]
             and finite_transport["physical_owner_files"] == owner["physical_owner_files"]
             and finite_files == read(folders["finite284"] / "raw-files.json"),
             "every original finite child and complete request/response frame independently read through EOF")
        dump(output / "finite284-complete-transport-readback.json", finite_transport)
        lock = read(HERE / "family94-inputs.json")
        family_reports, comparisons = {}, {}
        totals = dict(cases=0, actual_reference_cases=0, owner_observations=0, cumulative_owner_bytes=0,
                      complete_frames=0, transport_sessions=0, complete_raw_files=0)
        need(set(reports["family94"]["gates"]) == set(family.GATES), "every original family gate is present")
        for label, configuration in family.GATES.items():
            report = read(folder / label / "report.json")
            gate = reports["family94"]["gates"][label]
            process(folder, label, gate["process"])
            need(report["status"] == configuration[2] and len(report["cases"]) == configuration[4]
                 and report["binary"]["sha256"] == before["native"]["sha256"]
                 and not report["actual_torch_executed"]
                 and gate["original_native_report"] == identity(folder / label / "report.json"),
                 "each unchanged original family native gate and complete ordered case count")
            raw, files = family.read_raw(folder / label, wire, before["native"]["sha256"])
            need(read(folder / (label + ".raw-files.json")) == files, "every original family raw record rehashed")
            raw["inventory"] = identity(folder / (label + ".raw-files.json"))
            need(raw == gate["complete_raw_readback"] == read(folder / (label + ".raw-readback.json")),
                 "whole original Owner, gzip, frame, child and EOF predicates reexecuted")
            if label in ("branching12", "ieee52"):
                comparison, fragment = family.compare_retained(label, report, copied, folder / "actual-reference", lock)
                fragment_path = folder / (label + ".original-comparison.py")
                need(fragment_path.read_text() == fragment, "whole original actual-reference comparison fragment")
                comparison["retained_executed_original_fragment"] = identity(fragment_path)
                need(comparison == gate["retained_actual_reference_comparison"]
                     == read(folder / (label + ".actual-comparison.json")),
                     "all original historical actual-reference predicates reexecuted unchanged")
                comparisons[label] = comparison
                totals["actual_reference_cases"] += configuration[4]
            totals["cases"] += configuration[4]
            for key in totals.keys() - {"cases", "actual_reference_cases"}:
                totals[key] += raw[key]
            family_reports[label] = report
        need(totals == reports["family94"]["totals"] and totals["cases"] == 94
             and totals["actual_reference_cases"] == 64 and totals["transport_sessions"] == 96,
             "all original family primary cases and both extra original empty refusal sessions")
        b, i, s, l, e = [family_reports[key] for key in
                         ("branching12", "ieee52", "isolation8", "interleaving6", "empty16")]
        need(b["complete12"] and b["backward_calls"] == 84 and b["transaction_rollbacks"] == 108
             and i["backward_calls"] == 208 and i["all65536_patterns_each_opcode_dtype"]
             and s["complete8"] and s["cases_executed"] == 8 and s["exact_owner_refusals"] == 200
             and s["neutral_no_binding_checks"] == 48
             and all(case["mode_preserved_after_complete_tensor_reclamation"]
                     and case["exact_owner_refusals"] == 25 for case in s["cases"]),
             "all original branching/IEEE/isolation outcomes and persistent family selection")
        need(l["backward_calls"] == l["layout_successes"] == l["layout_complete_rollbacks"] == 42
             and e["leaf_cases"] == 4 and e["chain_cases"] == 12 and e["backwards"] == 100
             and e["original_negative_cases"] == 2 and e["all_eight_table_reclamation_checks_passed"]
             and e["empty_gradient_never_substituted_with_none"] and not e["actual_torch_comparison"],
             "every original layout transaction, empty gradient lifetime and retained refusal")
        dump(output / "family94-complete-readback.json", dict(totals=totals, actual_comparisons=comparisons))

        folder = folders["native44"]
        row = reports["native44"]
        need(row["native_cases"] == 44 and row["actual_reference_cases"] == 30
             and len(row["processes"]) == 2, "whole original native44 and original pure read process population")
        for receipt in row["processes"]:
            process(folder, receipt["stage"], receipt)
        replay = load("native44_replay")
        previous = list(sys.argv)
        try:
            sys.argv = [str(HERE / "native44_replay.py"), "--records", str(folder),
                        "--application", str(application), "--repository", str(ROOT),
                        "--output", str(output / "native44-complete-semantic-replay")]
            replay.main()
        finally:
            sys.argv = previous
        repeated = read(output / "native44-complete-semantic-replay/report.json")
        old_replay = read(folder / "pure-replay/report.json")
        native_lock, native_lock_proof = binding.bind_inputs(HERE / "native44-inputs.json", before)
        need(repeated["complete_native_input_binding"] == old_replay["complete_native_input_binding"] == native_lock_proof
             and read(output / "native44-complete-semantic-replay/bound-inputs.json") == native_lock_proof
             and read(folder / "pure-replay/bound-inputs.json") == native_lock_proof,
             "the complete original semantic reader uses the same independently admitted native identity")
        rollback_extent = native44_rollback_extent(folder)
        dump(output / "native44-complete-rollback-extents.json", rollback_extent)
        need(repeated["status"] == old_replay["status"] == "PASS_FULL_RECORD_REPLAY"
             and repeated["counts"] == old_replay["counts"] == row["replay_counts"]
             and repeated["counts"]["children"] == repeated["counts"]["complete_gate_replays"] == 44
             and repeated["counts"]["frames"] == 736 and repeated["counts"]["owners"] == 2554
             and repeated["counts"]["snapshots"] == 688 and repeated["counts"]["owner_unique"] == 734
             and repeated["counts"]["rollback_bytes"] == rollback_extent["counts"]["rollback_bytes"] == 20096480
             and repeated["complete_original_inverse"] == old_replay["complete_original_inverse"]
             and repeated["elf"] == before["native"] and repeated["source"] == binding.SOURCE["sha256"]
             and not repeated["native_executed"] and not repeated["Torch_executed"],
             "every whole original native44 semantic, Owner, rollback and lifetime comparison independently replayed")
        after, _ = binding.bind_application(application, ROOT, output / "build-after.json")
        need(after == before and prepare.prepared(preparation) == prepared,
             "whole current source, both colds and all historical actual-reference bytes unchanged")
        for name, folder in folders.items():
            need(inventory(folder) == snapshots[name], "every original retained evidence file unchanged after full reread")
        inputs.recheck()
        result.update(status="PASS_COMPLETE_ORIGINAL_BACKWARD_FAMILY422_ON_SCOPED_COMPLETE2487",
            source=binding.SOURCE, native=before["native"], functions=2487, cold_images=2,
            parent_cold_images=2, complete_cold_images=4, native_tool_processes=90,
            complete_native_tool_processes=180, original_failed_run=49930625347,
            original_failure_reclassified=False, new_explicit_routes_regression_qualified=False,
            all_complete_build_rechecks_identical=True,
            primary_native_cases=422, finite_cases=284, family_primary_cases=94, native44_cases=44,
            additional_original_empty_refusal_sessions=2, actual_native_sessions=424,
            historical_actual_reference_cases=dict(branching=12, ieee=52, native44=30),
            original_finite_retained_refusals=24, original_finite_declared_nonfinite_migrations=8,
            original_native44_supported_lifetimes=26, original_native44_domain_refusals=4,
            original_native44_controls=14, native44_refusals_are_not_claimed_as_Torch_refusals=True,
            all_original_recipe_numeric_Owner_version_error_and_resource_predicates_unchanged=True,
            complete_finite_Owner_readback=owner, complete_finite_transport_readback=finite_transport,
            complete_family_readback=totals,
            complete_original_native44_semantic_replay=repeated["counts"],
            complete_native44_rollback_extent=rollback_extent,
            complete_prepared_input_readback=prepared, complete_evidence_file_inventory=snapshots,
            original_gate_reports={name: identity(folder / "report.json") for name, folder in folders.items()},
            complete_source_proof=before["complete_receiving_source_proof"],
            complete_current_build=before,
            qualification_boundary="Complete finite native regression and unchanged historical actual-reference comparisons; no fresh Torch, general-autograd or public API qualification.")
    except BaseException as error:
        result.update(status="FAIL_SCOPED_COMPLETE2487_ORIGINAL_BACKWARD422_READBACK",
            error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", result)
    print(json.dumps({key: result[key] for key in
        ("status", "primary_native_cases", "actual_native_sessions", "finite_cases",
         "family_primary_cases", "native44_cases", "native_executed", "actual_Torch_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
