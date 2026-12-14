#!/usr/bin/env python3
"""Execute every frozen actual Torch select/narrow/slice request on native HIA.

All successful views remain live together, retain the real root after its public
handle is released, and are read again before final reclamation. All failures
preserve complete before/after Owner bytes. This gate contains no Torch import.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import time
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("index_views_native_support", HERE / "support.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def execute(run, sample, number):
    row, label = sample["input"], sample["input"]["id"]
    first = run.call([s.create(run.wire, row), (147, 1, 2, run.wire.reference(1)),
                      (147, 1, 3, run.wire.reference(1))], label=label + "-create")
    source = first[0]["value"]
    s.need(first[0]["payload"] == b"", "creation returns only Tensor identity")
    created = run.observer.Memory(run.owner(label + "-created")["bytes"])
    root = s.observed_tensor(created, source, sample["source"], first[1], first[2], is_view=False, base_handle=0)
    created.population([source], [source])
    before = run.observer.source_witness(created, source)
    successes = []
    reference_errors = anomaly_refusals = 0
    for operation_index, result in enumerate(sample["results"]):
        status = s.refusal(result)
        if status:
            reference_errors += int(result["status"] == "error")
            anomaly_refusals += int(result["status"] == "success")
            run.call([s.operation(run.wire, source, result)],
                     label=label + f"-domain-{operation_index:03d}", error=status)
        else:
            successes.append((operation_index, result))
    commands = []
    for _, result in successes:
        ordinal = len(commands) + 1
        commands += [s.operation(run.wire, source, result), (147, 1, 2, run.wire.reference(ordinal)),
                     (147, 1, 3, run.wire.reference(ordinal))]
    replies = run.call(commands, label=label + "-views")
    observed = run.observer.Memory(run.owner(label + "-views-live")["bytes"])
    handles = []
    for index, (_, result) in enumerate(successes):
        value, query, read = replies[index * 3:index * 3 + 3]
        s.need(value["opcode"] == 160 and value["payload"] == b"", "view returns only a Tensor identity")
        handle = value["value"]
        actual = s.observed_tensor(observed, handle, result["result"], query, read,
                                   is_view=True, base_handle=source)
        s.need(actual["node"] != root["node"] and actual["storage"] == root["storage"]
               and actual["version_handle"] == root["version_handle"] and actual["base_node"] == root["node"]
               and actual["base_incarnation"] == root["incarnation"], "fresh view retains the exact physical root")
        handles.append(handle)
    s.need(len(set(handles + [source])) == len(handles) + 1, "every successful view has a distinct identity")
    observed.population([source] + handles, [source] + handles)
    run.observer.unchanged_source(before, run.observer.source_witness(observed, source), len(handles))
    commands = [(147, 1, 5, source)]
    for handle in handles:
        commands += [(147, 1, 2, handle), (147, 1, 3, handle)]
    survivor_replies = run.call(commands, label=label + "-release-source")
    s.need(survivor_replies[0]["value"] == 1 and survivor_replies[0]["payload"] == b"", "source public release")
    surviving = run.observer.Memory(run.owner(label + "-root-retained")["bytes"])
    if handles:
        population = surviving.population([source] + handles, handles)
        retained = population[source]
        for key in ("node", "incarnation", "shape", "strides", "offset", "physical_hex", "logical_hex", "storage",
                    "version_handle", "version", "geometry_hold", "geometry_bytes", "geometry_storage"):
            s.need(retained[key] == root[key], "privately retained root keeps original " + key)
        s.need(retained["public_count"] == 0 and retained["view_children"] == len(handles),
               "released public source retained by exactly its successful views")
    else:
        surviving.population([], [])
    for index, (handle, (_, result)) in enumerate(zip(handles, successes)):
        s.observed_tensor(surviving, handle, result["result"], survivor_replies[1 + 2 * index],
                          survivor_replies[2 + 2 * index], is_view=True, base_handle=source)
    run.call([(160, 1, 1, source, 0, 0, 0, 0)], label=label + "-stale-public-source", error=1)
    released = run.call([(147, 1, 5, handle) for handle in handles], label=label + "-release-views")
    s.need(all(reply["value"] == 1 and reply["payload"] == b"" for reply in released), "all views released")
    final = run.observer.Memory(run.owner(label + "-reclaimed")["bytes"])
    final.population([], [])
    for kind, token in ((2, root["storage"]), (3, root["version_handle"])):
        slot = token & 0xffffff
        at = run.observer.base.BASE + 128 + ((kind - 1) * final.slots + slot - 1) * 64
        s.need(final.q(at) != token >> 32 or final.q(at + 8) != 1,
               "final release reclaims former shared data Storage and Version")
    return dict(index=number, id=label, source=source, outputs=handles,
                success_operation_indices=[index for index, _ in successes],
                reference_calls=len(sample["results"]), reference_successes=len(successes) + anomaly_refusals,
                reference_errors=reference_errors, valid_successes=len(successes),
                upstream_anomaly_refusals=anomaly_refusals, native_domain_refusals=reference_errors + anomaly_refusals,
                source_public_released=True, root_retained_after_public_release=bool(handles),
                stale_public_source_rejected=True,
                all_owners_reclaimed=True, end_frame=run.session.frames, status="PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--case-id", action="append", default=[])
    args = parser.parse_args()
    s.need(__debug__, "qualification requires assertions enabled")
    s.pin_helpers()
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "views_frozen_wire")
    observer = s.load("tests/rankn_views/observer.py", "views_physical_decoder")
    cas_module = s.load("tests/rankn_views/owner_cas.py", "views_owner_cas")
    reference_reader = s.load("tests/rankn_index_views/verify_reference.py", "views_frozen_reference_reader")
    binding = s.load("tests/rankn_index_views/build_binding.py", "views_complete_build_binding")
    bound = binding.bind_build(args.build_report.resolve(), args.binary.resolve())
    reference_audit = reference_reader.verify(args.reference.resolve(), args.reference.resolve().parent / "tests")
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {}
    owned = ["native.py", "native_replay.py", "support.py", "build_binding.py", "verify_reference.py",
             "reference.py", "reference_identity.py", "collect_reference.py", "cases.py"]
    for relative in sorted(set(s.PINS) | {"tests/rankn_index_views/" + name for name in owned}):
        raw = (s.REPO / relative).read_bytes()
        target = args.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        sources[relative] = s.sha(raw)
    s.save(args.output / "inputs.json", dict(build=bound, sources=sources, reference_audit=reference_audit,
                                            selected_case_ids=args.case_id, batch_cases=16))
    cas = cas_module.Writer(args.output / "owner-cas")
    active, completed, calls, successes, errors, anomalies, lifetimes, sessions = None, 0, 0, 0, 0, 0, 0, []
    started = time.monotonic()
    try:
        with (args.output / "cases.jsonl").open("x") as records:
            for number, sample in enumerate(s.references(args.reference)):
                if args.case_id and sample["input"]["id"] not in args.case_id:
                    continue
                if active is None:
                    active = s.Run(args.binary.resolve(), args.output / f"batch-{len(sessions):04d}", cas, wire, observer)
                    active.call([], label="initialize")
                result = execute(active, sample, number)
                result["session"] = active.path.name
                records.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
                records.flush()
                completed += 1
                calls += result["reference_calls"]
                successes += result["valid_successes"]
                errors += result["reference_errors"]
                anomalies += result["upstream_anomaly_refusals"]
                lifetimes += int(result["root_retained_after_public_release"])
                if completed % 16 == 0:
                    terminal = active.finish()
                    terminal["name"] = active.path.name
                    sessions.append(terminal)
                    active = None
                    print(json.dumps(dict(stage="native-select-narrow-slice", completed=completed, calls=calls,
                                          successes=successes, errors=errors, owner_cas=cas.report())), flush=True)
            if active is not None:
                terminal = active.finish()
                terminal["name"] = active.path.name
                sessions.append(terminal)
                active = None
        complete = not args.case_id
        if complete:
            s.need((completed, calls, successes, errors, anomalies, lifetimes) ==
                   (1732, 180510, 98759, 81703, 48, 1706), "entire frozen population including explicit upstream anomalies")
        else:
            s.need(completed == len(set(args.case_id)), "every explicit smoke case was found")
        s.need(binding.bind_build(args.build_report.resolve(), args.binary.resolve()) == bound, "cold image/build unchanged")
        for name, digest in sources.items():
            s.need(s.sha((s.REPO / name).read_bytes()) == digest, "executed producer changed: " + name)
        report = dict(schema="heptatorch.rankn-index-views-native.v1", status="PASS_RANKN_INDEX_VIEWS_BOUNDED_MATRIX_WITH_RETAINED_UPSTREAM_ANOMALIES" if complete else "PASS_RANKN_INDEX_VIEWS_NATIVE_SMOKE",
                      cases=completed, actual_reference_calls=calls, successes=successes, domain_errors=errors,
                      reference_reported_successes=successes + anomalies, upstream_anomaly_refusals=anomalies,
                      native_domain_refusals=errors + anomalies, complete_torch_semantic_match=False,
                      public_lifetime_cases=lifetimes, source_release_cases=completed, stale_public_refusals=completed,
                      logical_output_reads=2 * successes, frames=sum(row["frames"] for row in sessions),
                      owner_observations=sum(row["owner_observations"] for row in sessions),
                      rollback_bytes=sum(row["rollback_bytes"] for row in sessions), sessions=sessions,
                      build=bound, owner_cas=cas.report(), complete_reference_matrix=complete, native_executed=True,
                      torch_executed=False, model_execution_used=False, full_pytorch_rewrite_complete=False,
                      elapsed_seconds=time.monotonic() - started)
        s.save(args.output / "report.json", report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        if active is not None:
            active.failure()
        s.save(args.output / "failure.json", dict(status="FAIL_RANKN_INDEX_VIEWS_NATIVE", cases_completed=completed,
                                                 actual_reference_calls=calls, successes=successes, errors=errors,
                                                 owner_cas=cas.report(), traceback=traceback.format_exc(),
                                                 elapsed_seconds=time.monotonic() - started))
        raise


if __name__ == "__main__":
    main()
