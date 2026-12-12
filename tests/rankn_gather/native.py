#!/usr/bin/env python3
"""Run all fixed ordinary gather cases on the exact native HIA image.

Expected values use independent coordinate enumeration. This run does not load
Torch. Every request succeeds; no exceptional input or resource experiment is
part of this population.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import time
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gather_native_support", HERE / "support.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def execute(run, row, number):
    name, wire = row["id"], run.wire
    source_expected, index_expected = s.input_snapshot(row["source"]), s.input_snapshot(row["indices"])
    first = run.call([s.create(wire, row["source"]), (147, 1, 2, wire.reference(1)),
                      (147, 1, 3, wire.reference(1)), s.create(wire, row["indices"]),
                      (147, 1, 2, wire.reference(4)), (147, 1, 3, wire.reference(4))], label=name + "-create")
    source, indices = first[0]["value"], first[3]["value"]
    s.need(not first[0]["payload"] and not first[3]["payload"], "constructor identity responses")
    initial = run.observer.Memory(run.owner(name + "-created")["bytes"])
    source_tensor = s.observe(initial, source, source_expected, first[1], first[2])
    index_tensor = s.observe(initial, indices, index_expected, first[4], first[5])
    initial.population([source, indices], [source, indices])
    witnesses = [run.observer.source_witness(initial, token) for token in (source, indices)]
    expected = s.output_snapshot(row)
    results = run.call([(162, 1, 1, source, indices, row["dim"], 0, 0),
                        (147, 1, 2, wire.reference(1)), (147, 1, 3, wire.reference(1))], label=name + "-gather")
    output = results[0]["value"]
    s.need(results[0]["opcode"] == 162 and not results[0]["payload"], "gather identity response")
    live = run.observer.Memory(run.owner(name + "-gathered")["bytes"])
    output_tensor = s.observe(live, output, expected, results[1], results[2])
    live.population([source, indices, output], [source, indices, output])
    s.need(len({source, indices, output}) == 3, "three distinct public Tensor identities")
    for key in ("node", "storage", "version_handle"):
        s.need(len({tensor[key] for tensor in (source_tensor, index_tensor, output_tensor)}) == 3,
               "fresh independent output " + key)
    for token, before in zip((source, indices), witnesses):
        s.need(run.observer.source_witness(live, token) == before, "all input-owned bytes and Version unchanged")
    output_witness = run.observer.source_witness(live, output)
    commands = []
    for token in (source, indices, output):
        commands += [(147, 1, 2, token), (147, 1, 3, token)]
    readbacks = run.call(commands, label=name + "-readback", readonly=True)
    for i, (token, snapshot) in enumerate(zip((source, indices, output),
                                             (source_expected, index_expected, expected))):
        s.observe(live, token, snapshot, readbacks[2*i], readbacks[2*i+1])
    released = run.call([(147, 1, 5, source), (147, 1, 5, indices),
                         (147, 1, 2, output), (147, 1, 3, output)], label=name + "-release-inputs")
    s.need(all(reply["value"] == 1 and not reply["payload"] for reply in released[:2]), "both inputs released")
    survivor = run.observer.Memory(run.owner(name + "-output-survives")["bytes"])
    survivor.population([output], [output])
    s.observe(survivor, output, expected, released[2], released[3])
    s.need(run.observer.source_witness(survivor, output) == output_witness,
           "fresh output-owned bytes survive both input releases")
    final_reply = run.call([(147, 1, 5, output)], label=name + "-release-output")
    s.need(final_reply[0]["value"] == 1 and not final_reply[0]["payload"], "output released")
    final = run.observer.Memory(run.owner(name + "-reclaimed")["bytes"])
    final.population([], [])
    return dict(index=number, id=name, source=source, indices=indices, output=output,
                input_owned_bytes_unchanged=True, fresh_output_storage_and_version=True,
                output_survives_input_release=True, all_owners_reclaimed=True,
                end_frame=run.session.frames, status="PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    s.need(__debug__, "qualification requires assertions enabled")
    rows = s.inputs()
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "gather_wire")
    observer = s.load("tests/rankn_views/observer.py", "gather_physical_observer")
    cas_module = s.load("tests/rankn_views/owner_cas.py", "gather_whole_owners")
    binder = s.load("tests/rankn_gather/build_binding.py", "gather_strict_build")
    bound = binder.bind_build(args.build_report.resolve(), args.binary.resolve())
    args.output.mkdir(parents=True, exist_ok=False)
    sources = s.source_files()
    for relative, digest in sources.items():
        raw = (s.ROOT / relative).read_bytes()
        s.need(s.sha(raw) == digest, "source stable before retention")
        target = args.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    s.save(args.output / "inputs.json", dict(build=bound, sources=sources, cases=4710, batch_cases=64,
                                            population_sha256=s.POPULATION_SHA, literal_sha256=s.LITERAL_SHA,
                                            reference_kind="independent coordinate enumeration"))
    cas = cas_module.Writer(args.output / "owner-cas")
    active, completed, sessions = None, 0, []
    started = time.monotonic()
    try:
        with (args.output / "cases.jsonl").open("x") as records:
            for number, row in enumerate(rows):
                if active is None:
                    active = s.Run(args.binary.resolve(), args.output / f"batch-{len(sessions):04d}", cas, wire, observer)
                    active.call([], label="initialize")
                record = execute(active, row, number)
                record["session"] = active.path.name
                records.write(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n")
                records.flush()
                completed += 1
                if completed % 64 == 0 or completed == len(rows):
                    terminal = active.finish()
                    terminal["name"] = active.path.name
                    sessions.append(terminal)
                    active = None
                    print(json.dumps(dict(stage="native-ordinary-gather", completed=completed,
                                          total=len(rows), owner_cas=cas.report()), sort_keys=True), flush=True)
        s.need(completed == 4710 and len(sessions) == 74, "complete ordinary population and process partition")
        frames = sum(row["frames"] for row in sessions)
        observations = sum(row["owner_observations"] for row in sessions)
        s.need(frames == 23624 and observations == 28260, "all normal frames and whole Owner observations")
        s.need(all(row["rollback_bytes"] == 0 for row in sessions), "no rejected requests in ordinary run")
        s.need(binder.bind_build(args.build_report.resolve(), args.binary.resolve()) == bound, "complete cold records unchanged")
        s.need(s.source_files() == sources, "executed and retained producer sources unchanged")
        report = dict(schema="heptatorch.rankn-gather-native.v1", status="PASS_RANKN_GATHER_NATIVE_ORDINARY_MATRIX",
                      cases=completed, gather_calls=completed, successes=completed, errors=0,
                      native_children=len(sessions), frames=frames, owner_observations=observations,
                      readonly_bytes=sum(row["readonly_bytes"] for row in sessions), rollback_bytes=0,
                      input_owned_byte_checks=2*completed, fresh_output_checks=completed,
                      output_survival_checks=completed, complete_reclamation_checks=completed,
                      logical_output_reads=3*completed, build=bound, sessions=sessions, owner_cas=cas.report(),
                      population_sha256=s.POPULATION_SHA, literal_sha256=s.LITERAL_SHA,
                      reference_kind="independent coordinate enumeration", actual_torch_reference_compared=False,
                      native_executed=True, torch_executed=False, runtime_fallback_used=False,
                      full_pytorch_rewrite_complete=False, elapsed_seconds=time.monotonic()-started)
        s.save(args.output / "report.json", report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        if active is not None:
            active.failure()
        s.save(args.output / "failure.json", dict(status="FAIL_RANKN_GATHER_NATIVE_ORDINARY",
                                                 completed_cases=completed, owner_cas=cas.report(),
                                                 traceback=traceback.format_exc(),
                                                 elapsed_seconds=time.monotonic()-started))
        raise


if __name__ == "__main__":
    main()
