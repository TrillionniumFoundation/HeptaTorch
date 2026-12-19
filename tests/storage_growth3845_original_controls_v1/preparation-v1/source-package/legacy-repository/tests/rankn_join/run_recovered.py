#!/usr/bin/env python3
"""New post-reset native join qualification on all frozen actual Torch cases.

All numerical successes and failures now retain complete physical observations.
No claim is made that this new controller equals the lost controller bytes.
"""
import argparse
import json
from pathlib import Path
import struct
import traceback
import importlib.util

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("join_recovered_support", HERE / "recovered_support.py")
s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
wire = s.module(s.ROOT / "tests/differentiable_view_native_review/protocol.py", "join_recovered_wire")
base = s.module(s.ROOT / "tests/rankn_i64_reduce/qualify.py", "join_recovered_base")
observe = s.module(s.ROOT / "tests/rankn_tensor/observer.py", "join_recovered_observer")
binder = s.module(s.ROOT / "tests/rankn_kernels_v1/build_binding.py", "join_recovered_binding")


class Run(base.Run):
    def metadata(self, query, read, handle, expected, label=""):
        return s.metadata(query, read, handle, expected)


def create(run, source):
    geometry = s.inputs.geometry(source)
    data = bytes.fromhex(source["physical_hex"])
    return (147, 1, 1, run.wire.Payload(geometry), len(geometry), run.wire.Payload(data), len(data), 0)


def command(run, handles, action=1, dim=0):
    payload = struct.pack("<" + "Q" * len(handles), *handles)
    return (156, 1, action, len(handles), run.wire.Payload(payload), dim, 0, 0)


def execute(run, sample):
    row, label = sample["input"], sample["input"]["id"]
    sources = row["tensors"]
    commands = [create(run, source) for source in sources]
    count = len(commands)
    for i in range(count):
        commands += [(147, 1, 2, run.wire.reference(i + 1)), (147, 1, 3, run.wire.reference(i + 1))]
    records = run.call(commands, label=label + "-create")
    handles = [r["value"] for r in records[:count]]
    before = run.observe.Memory(run.owner(label + "-before", True)["bytes"])
    original, witnesses = [], []
    for i, (handle, expected) in enumerate(zip(handles, sample["tensors"])):
        q = s.metadata(records[count + 2 * i], records[count + 2 * i + 1], handle, expected)
        original.append(s.tensor(before, handle, expected, q)); witnesses.append(s.witness(before, handle))
    output = None
    if sample["status"] == "error":
        run.call([command(run, handles, row["action"], row["dim"])], label=label + "-refused", error=2)
    else:
        value, query, read = run.call([command(run, handles, row["action"], row["dim"]),
            (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=label + "-join")
        s.need(value["opcode"] == 156 and not value["payload"], "join returns a new Tensor identity")
        output = value["value"]
        q = s.metadata(query, read, output, sample["result"])
    after = run.observe.Memory(run.owner(label + "-after", True)["bytes"])
    s.need(witnesses == [s.witness(after, h) for h in handles], "every input-owned byte unchanged")
    if output is not None:
        actual = s.tensor(after, output, sample["result"], q)
        for field in ("token", "storage", "version_handle"):
            s.need(actual[field] not in {x[field] for x in original}, "fresh output " + field)
    run.call([(147, 1, 5, h) for h in handles + ([output] if output is not None else [])], label=label + "-release")
    s.empty(run.observe.Memory(run.owner(label + "-released", True)["bytes"]))
    return dict(id=label, reference_status=sample["status"], input_handles=handles, output=output,
                complete_physical_archive=True, end_frame=run.session.frames, status="PASS")


def save_producers(output):
    folder = output / "producer"; folder.mkdir()
    records = {}
    for name in ("run_recovered.py", "recovered_support.py", "cases.py", "reference.py", "collect_reference.py"):
        raw = (HERE / name).read_bytes(); (folder / name).write_bytes(raw); records[name] = s.sha(raw)
    return records


def main():
    parser = argparse.ArgumentParser()
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(); s.pin_helpers()
    bound = binder.bind_build(args.build_report, args.binary)
    reference, samples = s.reference(args.reference)
    args.output.mkdir(parents=True, exist_ok=False)
    producers = save_producers(args.output)
    report = dict(status="PREPARED_NEW_CONTROLLER_NOT_RUN", controller_provenance="new post-executor-reset controller",
                  former_controller_byte_equality=False, source_files=producers, build=bound,
                  reference_sha256=s.REFERENCE_SHA, full_pytorch_rewrite_complete=False)
    run = Run(wire, observe, args.binary, args.output / "numerical")
    cases = []
    try:
        for index, sample in enumerate(samples):
            cases.append(execute(run, sample))
            if (index + 1) % 250 == 0:
                print(json.dumps(dict(completed=index + 1, total=len(samples))), flush=True)
        run.finish()
        s.need(binder.bind_build(args.build_report, args.binary) == bound, "complete cold build unchanged")
        s.need(len(cases) == 3386 and run.session.frames == 10158, "complete three-frame case matrix")
        report.update(status="PASS_RECOVERED_JOIN_NATIVE_MATRIX", cases=3386, successes=2834, errors=552,
                      frames=run.session.frames, complete_owner_observations=len(run.owners),
                      rollback_bytes=run.rollback_bytes, native_executed=True, native_exit=run.session.exit_code)
    except BaseException:
        run.failure(); report.update(status="FAIL_RECOVERED_JOIN_NATIVE_MATRIX", completed=len(cases), traceback=traceback.format_exc())
        raise
    finally:
        (args.output / "cases.json").write_text(json.dumps(cases, sort_keys=True, indent=2) + "\n")
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
