#!/usr/bin/env python3
"""Execute fixed3 data-alias lifetimes and exact Original35 alias slots on one image."""
import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from successor import CONTROLS, SLOTS, Current, Successor, need, sha


def original_entry(current, group, fallback):
    path = current.repository / "tools/current_runtime/rankn_original35_common_v1/original" / (group + "_controls.py")
    raw = current.read(path, CONTROLS[group][0])
    module = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    code, = [item for item in module.co_consts
             if isinstance(item, types.CodeType) and item.co_name == "entry_controls"]
    # Compilation preserves the entire original function. The focused gate
    # invokes its installed reject dispatcher only; it does not claim to have
    # executed the rest of either old entrance.
    return types.FunctionType(code, {"reject": fallback, "__builtins__": __builtins__}, "entry_controls")


def run_entry_group(out, group, current, successor, native_class, meta):
    library, support = current.library, current.support
    directory = out / ("entry-" + group)
    directory.mkdir()
    native = driver = receipt = None
    result = dict(group=group, status="FAIL", children=0, original_entire_entry_executed=False)
    errors = []
    with (directory / "checks.jsonl").open("x") as checks, (directory / "events.jsonl").open("x") as events:
        try:
            native = native_class(Path(meta["build_directory"]) / "heptatorch",
                Path(meta["source_directory"]) / "aggregate.hepta", current.owner,
                directory / "native", meta["native_sha256"])
            result.update(children=1, pid=native.s.pid, start_ticks=native.s.start_ticks,
                          actual_proc_exe_sha256=native.s.actual_image_sha256)
            driver = library.driver.Driver(native, current.owner, checks, events, group)
            driver.operations = []
            labels = [label for label, slot in SLOTS.items() if slot[2] == group]
            driver.live["unrelated-bool"] = native.create(1, [2], b"\1\0", False)
            for label in labels:
                dtype, role, _, literal = SLOTS[label]
                driver.live[role] = native.create(dtype, [2], bytes.fromhex(literal), False)
            before = {role: native.tensor(token) for role, token in driver.live.items()}
            delegated = []

            def fallback(*args, **kwargs):
                delegated.append((args, kwargs))
                return "UNCHANGED_PRIOR_DISPATCHER"

            original = original_entry(current, group, fallback)
            adapted, accepted = successor.prepare_entry(original, library.native.WIRE)
            need(adapted.__code__ is original.__code__, "entire original entry callable retained")
            dispatch = adapted.__globals__["reject"]
            # Prove that an unrelated old refusal still reaches the exact prior
            # function, with all arguments intact and no native request.
            marker = object()
            need(dispatch(driver, "unrelated-original-control", marker, 7, sentinel=marker)
                 == "UNCHANGED_PRIOR_DISPATCHER"
                 and delegated == [((driver, "unrelated-original-control", marker, 7), {"sentinel": marker})]
                 and accepted == [], "unrelated original controls are delegated unchanged")
            for label in labels:
                role = SLOTS[label][1]
                body = library.native.WIRE.packet([(55, driver.live[role])])
                need(dispatch(driver, label, body, 7) == 0, "exact original slot succeeds through installed hook")
                driver.record(dict(kind="original-alias-entry-successor",
                                   operation=driver.operations[-1]))
            need(accepted == labels and [row["label"] for row in driver.operations] == labels,
                 "all and only exact ordered alias slots, without changing original denominators")
            for role, prior in before.items():
                library.case.compare_unchanged(driver, driver.live[role], prior,
                                               "all-original-inputs-preserved/" + role)
            for role in list(driver.live):
                driver.drop(role)
            final, final_ref, _ = native.capture("focused-entry-all-public-roots-released")
            need(not driver.live
                 and sum(row[1] for row in final["tables"]["1"]) == 0
                 and sum(row[1] for row in final["tables"]["3"]) == 0
                 and sum(row[1] for row in final["tables"]["8"]) == 0
                 and all(current.owner.w(node, 304) == 0 for node in final["nodes"].values()),
                 "complete source/alias cleanup and no unrelated leaked public root")
            driver.check("focused-entry/final-native-owner-audit", native.one(53)["value"], 1)
            result.update(status="PASS", accepted=accepted, operations=driver.operations,
                          final_owner=final_ref, prior_refusal_dispatch_unchanged=True,
                          original_entry_bytecode_unchanged=True)
        except BaseException as error:
            errors.append(dict(stage="actual-original-alias-slots", type=type(error).__name__,
                               message=str(error), traceback=traceback.format_exc()))
        finally:
            if native is not None:
                try:
                    receipt = native.finish()
                except BaseException as error:
                    errors.append(dict(stage="own-child-finalization", type=type(error).__name__,
                                       message=str(error), traceback=traceback.format_exc()))
                    receipt = native.s.finish_receipt
            elif (directory / "native/raw/transport.json").is_file():
                receipt = support.document(support.read(directory / "native/raw/transport.json"))
            if driver is not None:
                result.update(check_count=driver.check_count, failed_checks=driver.failed_checks,
                              event_count=driver.event_count, public_roles_remaining=dict(driver.live))
    if receipt is not None:
        result["transport"] = receipt
        result["children"] = 1
        if "pid" not in result:
            result.update(pid=receipt["pid"], start_ticks=receipt["start_ticks"])
    if errors or receipt is None or receipt.get("status") != "PASS":
        result["status"] = "FAIL"
    result["errors"] = errors
    support.save(directory / "report.json", library.driver.serial(result))
    return result


def entry_population(results, native_sha):
    need([row["group"] for row in results] == ["half", "f64"], "both exact original entry groups")
    for row in results:
        need(row["status"] == "PASS" and row["children"] == 1 and row["failed_checks"] == 0
             and row["public_roles_remaining"] == {} and not row["errors"]
             and row["actual_proc_exe_sha256"] == native_sha
             and row["transport"]["status"] == "PASS"
             and not row["original_entire_entry_executed"],
             "one complete clean actual entry-slot child")
    operations = [operation for row in results for operation in row["operations"]]
    need([row["label"] for row in operations] == list(SLOTS)
         and all(row["predecessor_expected_status"] == 7
                 and row["expected_status"] == row["actual_status"] == 0
                 and row["record_count"] == 1 for row in operations),
         "three exact explicit successor outcomes preserve original refusal history")
    return dict(children=2, original_alias_requests=3, temporary_aliases=3,
                temporary_alias_releases=3, stale_capability_refusals=6,
                frames=sum(row["transport"]["frames"] for row in results),
                checks=sum(row["check_count"] for row in results))


def journals_equal(support, first, second, names):
    for name in names:
        for relative in ("checks.jsonl", "events.jsonl", "native/owner-frames.jsonl",
                         "native/owner-blob-manifest.json"):
            need(support.read(first / name / relative) == support.read(second / name / relative),
                 "complete semantic and physical replay journal: " + name + "/" + relative)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "build-admission", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--build-admission-sha256", required=True)
    parser.add_argument("--repository", type=Path, default=HERE.parents[1])
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and __debug__ and not sys.flags.optimize,
         "isolated unoptimized CPython3.12 -I -S -B")
    os.umask(0o077)
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    current = None
    start = time.monotonic()
    report = dict(schema="heptatorch.original35.data-alias-focused.v1", status="FAIL",
        lifecycle_cases=[], entry_groups=[], replay_lifecycle_cases=[], replay_entry_groups=[],
        original_entire47_48_entrances_executed=False, original35_qualified=False,
        full_pytorch_rewrite_complete=False, replay_native_children=0)
    try:
        current = Current(args.repository, args.build_report, args.binary, args.reference,
                          args.build_admission, args.build_admission_sha256)
        support, library = current.support, current.library
        for path in sorted(HERE.iterdir()):
            if path.is_file():
                current.read(path)
        report.update(current=current.proof)
        selected = out / "admitted-source"
        selected.mkdir()
        with (selected / "aggregate.hepta").open("xb") as stream:
            stream.write(current.source)
        need(support.sha(support.read(selected / "aggregate.hepta")) == current.bound["source_sha256"],
             "complete currently admitted HIA source copy")
        need(current.binary.name == "heptatorch", "exact original selected executable basename")
        meta = dict(build_directory=str(current.binary.parent), source_directory=str(selected),
                    source_sha256=current.bound["source_sha256"], native_sha256=current.bound["native_sha256"])
        actual_lifetimes, actual_entries = out / "lifetimes-native", out / "entries-native"
        actual_lifetimes.mkdir()
        actual_entries.mkdir()
        runner, runner_sha = support.original_case_runner(library, library.native.Native)
        for index, row in enumerate(current.rows):
            result = runner(actual_lifetimes, index, row, current.recipe, current.owner, meta)
            report["lifecycle_cases"].append(result)
            print(json.dumps(dict(stage="unchanged-fixed3-lifetime", index=index, status=result["status"])), flush=True)
        lifetimes = current.modules.qualify.population(report["lifecycle_cases"], meta["native_sha256"])
        successor = Successor(current)
        for group in ("half", "f64"):
            result = run_entry_group(actual_entries, group, current, successor, library.native.Native, meta)
            report["entry_groups"].append(result)
            print(json.dumps(dict(stage="exact-original-alias-slots", group=group, status=result["status"])), flush=True)
        entries = entry_population(report["entry_groups"], meta["native_sha256"])
        all_children = report["lifecycle_cases"] + report["entry_groups"]
        need(len({(row["pid"], row["start_ticks"]) for row in all_children}) == 5,
             "all five actual child lifetimes are distinct")

        replay_lifetimes, replay_entries = out / "lifetimes-replay", out / "entries-replay"
        replay_lifetimes.mkdir()
        replay_entries.mkdir()
        life_names = ["case-%04d" % i for i in range(3)]
        replay_class = current.modules.replay.native_class(library.native.Native,
            {name: actual_lifetimes / name / "native" for name in life_names})
        replay_runner, replay_runner_sha = support.original_case_runner(library, replay_class)
        need(replay_runner_sha == runner_sha, "complete original lifecycle function in both passes")
        for index, row in enumerate(current.rows):
            report["replay_lifecycle_cases"].append(
                replay_runner(replay_lifetimes, index, row, current.recipe, current.owner, meta))
        need(report["replay_lifecycle_cases"] == report["lifecycle_cases"]
             and current.modules.qualify.population(report["replay_lifecycle_cases"], meta["native_sha256"]) == lifetimes,
             "every unchanged lifetime result reconstructed from complete recorded bytes")
        journals_equal(support, actual_lifetimes, replay_lifetimes, life_names)
        entry_names = ["entry-half", "entry-f64"]
        replay_class = current.modules.replay.native_class(library.native.Native,
            {name: actual_entries / name / "native" for name in entry_names})
        replay_successor = Successor(current)
        for group in ("half", "f64"):
            report["replay_entry_groups"].append(
                run_entry_group(replay_entries, group, current, replay_successor, replay_class, meta))
        need(report["replay_entry_groups"] == report["entry_groups"]
             and entry_population(report["replay_entry_groups"], meta["native_sha256"]) == entries
             and replay_successor.proof == successor.proof,
             "all original-slot outcomes and full physical predicates replay exactly")
        journals_equal(support, actual_entries, replay_entries, entry_names)

        # Alter only a fresh private copy; the actual reader must reject the
        # complete response-stream identity before a replay can obtain PASS.
        original_records = actual_entries / "entry-half/native"
        unchanged = current.modules.replay.inventory(original_records)
        private = out / "corruption-control"
        shutil.copytree(original_records, private)
        stream = private / "raw/responses.frames.bin"
        raw = bytearray(support.read(stream))
        need(len(raw) > 0, "actual retained response stream for corruption control")
        raw[-1] ^= 1
        stream.write_bytes(raw)
        refused = None
        try:
            current.modules.replay.ReplaySession(private, meta["native_sha256"])
        except (AssertionError, ValueError) as error:
            refused = dict(type=type(error).__name__, message=str(error))
        need(refused is not None and current.modules.replay.inventory(original_records) == unchanged,
             "actual replay reader rejects copied corruption and preserves original evidence")
        current.recheck()
        need("torch" not in sys.modules, "native and replay readers execute no Torch")
        report.update(status="PASS_CURRENT_ORIGINAL_ALIAS_SLOTS_AND_FIXED3_LIFETIMES",
            counts=dict(actual_native_children=5, original_alias_requests=3, lifecycle_cases=3,
                        lifetimes=lifetimes, entry_slots=entries),
            source_sha256=meta["source_sha256"], native_sha256=meta["native_sha256"],
            original_run_case_sha256=runner_sha, successor=successor.proof,
            complete_physical_replay=True, all_inputs_unchanged=True,
            corruption_control=dict(refused=refused, original_records_unchanged=True),
            inputs=current.inputs)
    except BaseException as error:
        report.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        print(report["traceback"], file=sys.stderr, flush=True)
    finally:
        report["seconds"] = time.monotonic() - start
        if current is not None:
            support = current.support
            inventory = current.modules.replay.inventory(out)
            support.save(out / "evidence-files.json", inventory)
            support.save(out / "report.json", current.library.driver.serial(report))
        else:
            with (out / "report.json").open("x") as stream:
                json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
                stream.write("\n")
        print(json.dumps(dict(status=report["status"], report=str(out / "report.json")), sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_CURRENT_ORIGINAL_ALIAS_SLOTS_AND_FIXED3_LIFETIMES" else 1


if __name__ == "__main__":
    raise SystemExit(main())
