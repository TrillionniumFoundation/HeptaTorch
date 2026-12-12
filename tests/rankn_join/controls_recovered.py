#!/usr/bin/env python3
"""New post-reset lifetime, protocol and actual allocation-failure controls."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("recovered_join_driver", HERE / "run_recovered.py")
d = importlib.util.module_from_spec(spec); spec.loader.exec_module(d)
s = d.s


def lifetime(run, sample):
    row, expected = sample["input"], sample["result"]
    label = "lifetime-" + row["id"]
    count = len(row["tensors"])
    commands = [d.create(run, value) for value in row["tensors"]]
    commands += [d.command(run, [run.wire.reference(i + 1) for i in range(count)], row["action"], row["dim"]),
                 (147, 1, 2, run.wire.reference(count + 1)), (147, 1, 3, run.wire.reference(count + 1))]
    records = run.call(commands, label=label + "-same-frame")
    handles, output = [r["value"] for r in records[:count]], records[count]["value"]
    query = s.metadata(records[count + 1], records[count + 2], output, expected)
    alias_row = dict(dtype=row["tensors"][0]["dtype"], shape=expected["shape"], strides=expected["strides"],
                     offset=0, storage_elements=expected["numel"])
    alias = run.call([run.alias(output, alias_row)], label=label + "-alias")[0]["value"]
    memory = run.observe.Memory(run.owner(label + "-all-live", True)["bytes"])
    source, view = s.tensor(memory, output, expected, query), s.tensor(memory, alias, expected)
    inputs = [s.tensor(memory, h, x) for h, x in zip(handles, sample["tensors"])]
    s.need(source["storage"] == view["storage"] and source["version_handle"] == view["version_handle"]
           and output != alias and source["geometry_hold"] != view["geometry_hold"]
           and source["storage_references"] == view["storage_references"] == 2,
           "output alias shares Storage/Version with private descriptor/geometry")
    for field in ("token", "storage", "version_handle"):
        s.need(source[field] not in {x[field] for x in inputs}, "output owns fresh " + field)
    run.call([(147, 1, 5, h) for h in handles + [output]], label=label + "-release-bases")
    run.call([d.command(run, handles, row["action"], row["dim"])], label=label + "-stale", error=1)
    query, read = run.call([(147, 1, 2, alias), (147, 1, 3, alias)], label=label + "-survive", readonly=True)
    q = s.metadata(query, read, alias, expected)
    memory = run.observe.Memory(run.owner(label + "-survivor", True)["bytes"])
    s.tensor(memory, alias, expected, q)
    s.need(memory.live_tensor_count() == len(memory.geometry_holds()) == 1, "only alias geometry remains live")
    run.call([(147, 1, 5, alias)], label=label + "-release-alias")
    s.empty(run.observe.Memory(run.owner(label + "-final", True)["bytes"]))


def protocol(run):
    row = s.inputs.source(2, [2, 3], "gapped")
    handle = run.call([d.create(run, row)], label="protocol-source")[0]["value"]
    query = run.call([(147, 1, 2, handle)], label="protocol-query")[0]
    words = struct.unpack("<" + "Q" * (len(query["payload"]) // 8), query["payload"])
    for field, values in ((1, (0, 2, s.inputs.MASK)), (2, (0, 3, s.inputs.MASK)),
                          (6, (1, s.inputs.MASK)), (7, (1, s.inputs.MASK))):
        for value in values:
            bad = list(d.command(run, [handle, handle])); bad[field] = value
            run.call([bad], label=f"protocol-field{field}-{value}", error=7)
    for count in (0, 65537, s.inputs.MASK):
        bad = list(d.command(run, [handle])); bad[3] = count
        run.call([bad], label=f"protocol-count-{count}", error=2)
    for pointer in (0, 32, 95, 97, s.inputs.MASK):
        bad = list(d.command(run, [handle])); bad[4] = pointer
        run.call([bad], label=f"protocol-payload-{pointer}", error=7)
    for i, wrong in enumerate((0, s.inputs.MASK, words[6], words[7], run.wire.reference(1))):
        run.call([d.command(run, [handle, wrong, handle])], label=f"protocol-handle-{i}", error=1)
    other = run.call([d.create(run, s.inputs.source(0, [2, 3]))], label="protocol-other-dtype")[0]["value"]
    run.call([d.command(run, [handle, other])], label="protocol-mixed-dtype", error=7)
    grad = run.call([run.wire.tensor((2, 3), (1, 2, 3, 4, 5, 6), requires=1)], label="protocol-grad-input")[0]["value"]
    run.call([d.command(run, [grad])], label="protocol-grad-refusal", error=7)
    invalid = list(d.command(run, [handle])); invalid[1] = 0
    for name, commands, expected in (
        ("join-then-version", [d.command(run, [handle, handle]), invalid], 7),
        ("create-join-version", [d.create(run, row), d.command(run, [run.wire.reference(1), handle]), invalid], 7),
        ("release-join", [(147, 1, 5, handle), d.command(run, [handle])], 1),
        ("join-drop-stale", [d.command(run, [handle, handle]), (147, 1, 5, run.wire.reference(1)), d.command(run, [0])], 1),
        ("mutate-bad-dim", [(12, grad, 0, run.wire.bits(17)), d.command(run, [handle], dim=s.inputs.MAX)], 2),
        ("forward-reference", [d.command(run, [run.wire.reference(2)]), d.create(run, row)], 1),
    ):
        run.call(commands, label="rollback-" + name, error=expected)
    run.call([(147, 1, 5, h) for h in (handle, other, grad)], label="protocol-cleanup")
    s.empty(run.observe.Memory(run.owner("protocol-final", True)["bytes"]))


def resources(run, samples):
    run.call([], label="resource-initialize")
    limits = Path(f"/proc/{run.session.pid}/limits").read_bytes()
    (run.path / "child-limits.txt").write_bytes(limits)
    line = next(x for x in limits.decode().splitlines() if x.startswith("Max address space"))
    s.need(line.split()[-3:-1] == [str(24 << 20)] * 2, "observed child soft/hard24 MiB RLIMIT_AS")
    (run.path / "child-maps.txt").write_bytes(Path(f"/proc/{run.session.pid}/maps").read_bytes())
    for dtype in s.inputs.DTYPES:
        for action in (1, 2):
            rank = 64 if action == 1 else 63
            row = s.inputs.source(dtype, [1] * rank)
            row.update(shape=[128, 65536] + [1] * (rank - 2), strides=[0] * rank)
            label = f"resource-d{dtype}-a{action}"
            handle = run.call([d.create(run, row)], label=label + "-create")[0]["value"]
            run.call([d.command(run, [handle, handle], action)], label=label + "-actual-allocation-failure", error=3)
            run.call([(147, 1, 5, handle)], label=label + "-release")
            d.execute(run, samples[f"d{dtype}-r05-a{action}-dense"])
    s.empty(run.observe.Memory(run.owner("resource-final", True)["bytes"]))


def main():
    parser = argparse.ArgumentParser()
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(); s.pin_helpers()
    bound = d.binder.bind_build(args.build_report, args.binary)
    _, rows = s.reference(args.reference); samples = {r["input"]["id"]: r for r in rows}
    args.output.mkdir(parents=True, exist_ok=False)
    producers = d.save_producers(args.output)
    raw = Path(__file__).read_bytes(); (args.output / "producer/controls_recovered.py").write_bytes(raw)
    producers["controls_recovered.py"] = s.sha(raw)
    report = dict(status="PREPARED_NEW_CONTROLS_NOT_RUN", build=bound, reference_sha256=s.REFERENCE_SHA,
                  source_files=producers, controller_provenance="new post-executor-reset controller",
                  former_controller_byte_equality=False, full_pytorch_rewrite_complete=False)
    run = d.Run(d.wire, d.observe, args.binary, args.output / "controls")
    try:
        run.call([], label="initialize")
        for dtype in s.inputs.DTYPES:
            for action in (1, 2):lifetime(run, samples[f"d{dtype}-r05-a{action}-dense"])
        protocol(run); run.finish()
        regular = dict(frames=run.session.frames, rollback_bytes=run.rollback_bytes, readonly_bytes=run.readonly_bytes,
                       complete_owner_observations=len(run.owners))
        limited = SimpleNamespace(packet=d.wire.packet, parse=d.wire.parse, Payload=d.wire.Payload,
                                  reference=d.wire.reference,
                                  Session=lambda binary, directory: d.wire.Session(binary, directory=directory, address_limit=24 << 20))
        run = d.Run(limited, d.observe, args.binary, args.output / "resources")
        resources(run, samples); run.finish()
        s.need(regular["frames"] == 109 and run.session.frames == 73, "complete original bounded control transactions")
        s.need(d.binder.bind_build(args.build_report, args.binary) == bound, "complete cold image unchanged")
        report.update(status="PASS_RECOVERED_JOIN_NATIVE_CONTROLS", lifetime_cases=12, address_limit_bytes=24 << 20,
                      actual_allocation_failures=12, recovery_cases=12, regular=regular,
                      resources=dict(frames=run.session.frames, rollback_bytes=run.rollback_bytes,
                                     complete_owner_observations=len(run.owners)), native_executed=True)
    except BaseException:
        run.failure(); report.update(status="FAIL_RECOVERED_JOIN_NATIVE_CONTROLS", traceback=traceback.format_exc())
        raise
    finally:
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
