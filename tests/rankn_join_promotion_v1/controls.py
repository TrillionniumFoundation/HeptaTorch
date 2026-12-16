"""Real lifetime, malformed-record, rollback and allocation controls for promotion."""
from pathlib import Path
import struct


def lifetime(run, d, sample):
    s, row, expected = d.s, sample["input"], sample["result"]
    label, count = "lifetime-" + row["id"], len(row["tensors"])
    commands = [d.create(run, source) for source in row["tensors"]]
    commands += [d.command(run, [run.wire.reference(i + 1) for i in range(count)], row["action"], row["dim"]),
                 (147, 1, 2, run.wire.reference(count + 1)), (147, 1, 3, run.wire.reference(count + 1))]
    records = run.call(commands, label=label + "-same-frame")
    handles, output = [r["value"] for r in records[:count]], records[count]["value"]
    q = s.metadata(records[count + 1], records[count + 2], output, expected)
    before = run.observe.Memory(run.owner(label + "-all-live", True)["bytes"])
    result = s.tensor(before, output, expected, q)
    for source, recipe in zip(handles, sample["tensors"]):
        actual = s.tensor(before, source, recipe)
        s.need(all(actual[field] != result[field] for field in ("token", "storage", "version_handle")),
               "independent promoted output ownership")
    run.call([(147, 1, 5, handle) for handle in handles], label=label + "-release-inputs")
    run.call([d.command(run, handles, row["action"], row["dim"])], label=label + "-stale-inputs", error=1)
    query, read = run.call([(147, 1, 2, output), (147, 1, 3, output)], label=label + "-output-survives", readonly=True)
    q = s.metadata(query, read, output, expected)
    surviving = run.observe.Memory(run.owner(label + "-surviving-output", True)["bytes"])
    s.tensor(surviving, output, expected, q)
    s.need(surviving.live_tensor_count() == 1, "only the independent output remains public")
    run.call([(147, 1, 5, output)], label=label + "-cleanup")
    s.empty(run.observe.Memory(run.owner(label + "-reclaimed", True)["bytes"]))


def protocol(run, d, fixtures):
    s, count = d.s, 0

    def reject(label, commands, status):
        nonlocal count
        run.call(commands, label=label, error=status)
        count += 1

    recipes = [fixtures.source(2, [2, 3], "gapped"), fixtures.source(4, [2, 3], "permuted")]
    handles = [value["value"] for value in run.call([d.create(run, recipe) for recipe in recipes], label="controls-create")]
    query = run.call([(147, 1, 2, handles[0])], label="controls-query")[0]
    words = struct.unpack("<" + "Q" * (len(query["payload"]) // 8), query["payload"])
    mask = (1 << 64) - 1
    for field, values in ((1, (0, 2, mask)), (2, (0, 3, mask)), (6, (1, mask)), (7, (1, mask))):
        for value in values:
            command = list(d.command(run, handles)); command[field] = value
            reject(f"controls-field{field}-{value}", [command], 7)
    for size in (0, 65537, mask):
        command = list(d.command(run, handles)); command[3] = size
        reject("controls-count-" + str(size), [command], 2)
    for pointer in (0, 32, 95, 97, mask):
        command = list(d.command(run, handles)); command[4] = pointer
        reject("controls-payload-" + str(pointer), [command], 7)
    for index, invalid in enumerate((0, mask, words[6], words[7], run.wire.reference(1))):
        reject(f"controls-handle-{index}", [d.command(run, [handles[0], invalid, handles[1]])], 1)
    for field in (1, 2, 6, 7):
        command = list(d.command(run, [0, 0])); command[field] = 0 if field < 3 else 1
        reject(f"controls-format-before-handle-{field}", [command], 7)
    scalar = run.call([d.create(run, fixtures.source(2, []))], label="controls-scalar")[0]["value"]
    reject("controls-scalar-before-later-bad-handle", [d.command(run, [scalar, 0])], 2)
    reject("controls-first-bad-handle-before-scalar", [d.command(run, [0, scalar])], 1)
    grad = run.call([run.wire.tensor((2, 3), (1, 2, 3, 4, 5, 6), requires=1)], label="controls-gradient-source")[0]["value"]
    reject("controls-noAD-refusal", [d.command(run, [handles[0], grad])], 7)
    invalid = list(d.command(run, handles)); invalid[1] = 0
    for label, commands, status in (
            ("join-then-version", [d.command(run, handles), invalid], 7),
            ("create-join-unknown", [d.create(run, recipes[0]), d.command(run, [run.wire.reference(1), handles[1]]), (65535,)], 4),
            ("join-release-invalid", [d.command(run, handles), (147, 1, 5, run.wire.reference(1)), d.command(run, [0])], 1),
            ("input-release-join", [(147, 1, 5, handles[0]), d.command(run, handles)], 1),
            ("gradient-mutation-join-refusal", [(12, grad, 0, run.wire.bits(17)), d.command(run, handles, dim=(1 << 63) - 1)], 2),
            ("forward-reference", [d.command(run, [run.wire.reference(2), handles[1]]), d.create(run, recipes[0])], 1)):
        reject("controls-rollback-" + label, commands, status)
    high = [x["value"] for x in run.call([d.create(run, fixtures.source(dtype, [1] * 64)) for dtype in (5, 6)],
                                        label="controls-rank64-create")]
    reject("controls-explicit-output-rank65-limit", [d.command(run, high, action=2)], 2)
    run.call([(147, 1, 5, handle) for handle in [*handles, scalar, grad, *high]], label="controls-cleanup")
    s.empty(run.observe.Memory(run.owner("controls-final", True)["bytes"]))
    return count


def resources(run, d, fixtures, samples):
    run.call([], label="resource-initialize")
    limits = Path(f"/proc/{run.session.pid}/limits").read_bytes()
    (run.path / "child-limits.txt").write_bytes(limits)
    line = next(value for value in limits.decode().splitlines() if value.startswith("Max address space"))
    d.s.need(line.split()[-3:-1] == [str(24 << 20)] * 2, "observed fixed 24 MiB child allocation limit")
    total = 0
    for left, right in ((2, 4), (5, 6), (1, 2)):
        for action in (1, 2):
            rank = 64 if action == 1 else 63
            recipes = [fixtures.source(dtype, [1] * rank) for dtype in (left, right)]
            for recipe in recipes:
                recipe.update(shape=[128, 65536] + [1] * (rank - 2), strides=[0] * rank)
            label = f"resources-d{left}-d{right}-a{action}"
            handles = [record["value"] for record in run.call([d.create(run, recipe) for recipe in recipes], label=label + "-create")]
            run.call([d.command(run, handles, action)], label=label + "-actual-allocation-refusal", error=3)
            run.call([(147, 1, 5, handle) for handle in handles], label=label + "-release")
            d.execute(run, samples[f"pair-d{left}-d{right}-dense"])
            total += 1
    d.s.empty(run.observe.Memory(run.owner("resources-final", True)["bytes"]))
    return total
