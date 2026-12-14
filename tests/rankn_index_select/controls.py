#!/usr/bin/env python3
"""Native malformed-input, atomic rollback, ownership and allocation controls."""
import argparse
import importlib.util
import json
from pathlib import Path
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


driver = load(HERE / "run.py", "index_select_native_driver")
need, inputs, sha = driver.need, driver.inputs, driver.sha


def lifetime(run, reference):
    row, label = reference["input"], "lifetime-" + reference["input"]["id"]
    records = run.call([driver.create(run, row["source"]), driver.create(run, row["index"]),
                       (154, 1, 1, run.wire.reference(1), run.wire.reference(2), row["dim"]),
                       (147, 1, 2, run.wire.reference(3)), (147, 1, 3, run.wire.reference(3))], label=label + "-same-frame")
    source, index, output = [r["value"] for r in records[:3]]
    run.metadata(records[3], records[4], output, reference["result"], label)
    expected = reference["result"]
    row_alias = dict(dtype=row["source"]["dtype"], width=expected["width"], shape=expected["shape"],
                     strides=expected["strides"], offset=0, storage_elements=expected["numel"])
    alias = run.call([run.alias(output, row_alias)], label=label + "-alias")[0]["value"]
    memory = run.observe.Memory(run.owner(label + "-all-live", True)["bytes"])
    a, b = memory.tensor(output), memory.tensor(alias)
    need(a["storage"] == b["storage"] and a["version_handle"] == b["version_handle"] and output != alias,
         "result alias shares only Storage and Version")
    run.call([(147, 1, 5, h) for h in (source, index, output)], label=label + "-release-bases")
    run.call([(154, 1, 1, source, index, row["dim"])], label=label + "-stale", error=1)
    query, read = run.call([(147, 1, 2, alias), (147, 1, 3, alias)], label=label + "-survive", readonly=True)
    run.metadata(query, read, alias, expected, label + "-survive")
    run.call([(147, 1, 5, alias)], label=label + "-release-alias")
    final = run.observe.Memory(run.owner(label + "-final", True)["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), "lifetime geometry and public owners reclaimed")


def protocol(run, sample):
    row = sample["input"]
    records = run.call([driver.create(run, row["source"]), driver.create(run, row["index"]),
                       (147, 1, 2, run.wire.reference(1))], label="control-inputs")
    source, index = [r["value"] for r in records[:2]]
    query = driver.support.words(records[2]["payload"])
    for version in (0, 2, inputs.MASK):
        run.call([(154, version, 1, source, index, row["dim"])], label=f"bad-version-{version}", error=7)
    for action in (0, 2, inputs.MASK):
        run.call([(154, 1, action, source, index, row["dim"])], label=f"bad-action-{action}", error=7)
    for field in (6, 7):
        for value in (1, inputs.MASK):
            command = [154, 1, 1, source, index, row["dim"], 0, 0]
            command[field] = value
            run.call([command], label=f"bad-reserved-{field}-{value}", error=7)
    for position in (3, 4):
        for n, bad in enumerate((0, inputs.MASK, query[6], query[7], query[12], run.wire.reference(1))):
            command = [154, 1, 1, source, index, row["dim"]]
            command[position] = bad
            run.call([command], label=f"bad-handle-{position}-{n}", error=1)
    for dtype in (0, 1, 4, 5, 6):
        bad = run.call([driver.create(run, inputs.source(dtype, [1]))], label=f"index-dtype-{dtype}-create")[0]["value"]
        run.call([(154, 1, 1, source, bad, row["dim"])], label=f"index-dtype-{dtype}-refuse", error=7)
        run.call([(147, 1, 5, bad)], label=f"index-dtype-{dtype}-release")
    legacy = run.call([run.wire.tensor((2,), (1, 2), requires=1)], label="requires-grad-source")[0]["value"]
    run.call([(154, 1, 1, legacy, index, 0)], label="requires-grad-refusal", error=7)
    for name, commands, status in (
        ("create-select-then-version", [driver.create(run, row["source"]), (154, 1, 1, run.wire.reference(1), index, row["dim"]), (154, 0, 1, source, index, 0)], 7),
        ("select-release-then-stale", [(154, 1, 1, source, index, row["dim"]), (147, 1, 5, run.wire.reference(1)), (154, 1, 1, 0, index, 0)], 1),
        ("release-input-then-select", [(147, 1, 5, source), (154, 1, 1, source, index, row["dim"])], 1),
        ("legacy-mutate-then-dim", [(12, legacy, 0, run.wire.bits(17)), (154, 1, 1, source, index, inputs.MAX)], 2),
        ("forward-reference", [(154, 1, 1, run.wire.reference(2), index, row["dim"]), driver.create(run, row["source"])], 1),
    ):
        run.call(commands, label="late-rollback-" + name, error=status)
    run.call([(147, 1, 5, h) for h in (source, index, legacy)], label="protocol-release")
    final = run.observe.Memory(run.owner("protocol-final", True)["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), "protocol controls reclaim every owner")


def resources(run, samples):
    expected_limit = 24 << 20
    run.call([], label="resource-initialize")
    limits = Path(f"/proc/{run.session.pid}/limits").read_bytes()
    (run.path / "child-limits.txt").write_bytes(limits)
    line = next(line for line in limits.decode().splitlines() if line.startswith("Max address space"))
    need(line.split()[-3:-1] == [str(expected_limit)] * 2, "actual post-exec address-space limit")
    (run.path / "child-maps.txt").write_bytes(Path(f"/proc/{run.session.pid}/maps").read_bytes())
    for dtype in inputs.DTYPES:
        source = inputs.source(dtype, [1] * 64)
        source.update(shape=[1, 64] + [1] * 62, strides=[0] * 64)
        index = inputs.index([0], "zero")
        index.update(shape=[262144], strides=[0])
        values = run.call([driver.create(run, source), driver.create(run, index)], label=f"resource-d{dtype}-create")
        handles = [r["value"] for r in values]
        run.call([(154, 1, 1, *handles, 0)], label=f"resource-d{dtype}-actual-allocation-failure", error=3)
        run.call([(147, 1, 5, h) for h in handles], label=f"resource-d{dtype}-release")
        driver.execute_case(run, samples[f"d{dtype}-r64-dense"])
    final = run.observe.Memory(run.owner("resource-final", True)["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), "allocation failure and recovery leave no owners")


def main():
    parser = argparse.ArgumentParser()
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    bound = driver.binding.bind_build(args.build_report, args.binary)
    reference, rows = driver.read_reference(args.reference)
    samples = {row["input"]["id"]: row for row in rows}
    wire = driver.module(driver.REPO / "tests/differentiable_view_native_review/protocol.py", "index_control_wire")
    observe = driver.module(driver.REPO / "tests/rankn_tensor/observer.py", "index_control_observer")
    args.output.mkdir(parents=True, exist_ok=False)
    run = driver.Run(wire, observe, args.binary, args.output / "controls")
    try:
        run.call([], label="initialize")
        for dtype in inputs.DTYPES:
            for rank in (5, 64):
                lifetime(run, samples[f"d{dtype}-r{rank:02d}-dense"])
        protocol(run, samples["d2-r05-dense"])
        run.finish()
        regular = dict(frames=run.session.frames, rollback_bytes=run.rollback_bytes, readonly_bytes=run.readonly_bytes)
        limited = SimpleNamespace(packet=wire.packet, parse=wire.parse, Payload=wire.Payload, reference=wire.reference,
            Session=lambda binary, directory: wire.Session(binary, directory=directory, address_limit=24 << 20))
        run = driver.Run(limited, observe, args.binary, args.output / "resources")
        resources(run, samples)
        run.finish()
        report = dict(status="PASS_RANKN_INDEX_SELECT_CONTROLS", build=bound, reference_sha256=reference["observations_sha256"],
                      lifetime_cases=12, address_limit_bytes=24 << 20, actual_allocation_failures=6, recovery_cases=6,
                      regular=regular, resources=dict(frames=run.session.frames, rollback_bytes=run.rollback_bytes),
                      full_pytorch_rewrite_complete=False)
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps(report, sort_keys=True))
    except BaseException:
        run.failure()
        (args.output / "failure.txt").write_text(traceback.format_exc())
        raise


if __name__ == "__main__":
    main()
