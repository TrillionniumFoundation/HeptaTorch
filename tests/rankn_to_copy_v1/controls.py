"""Exact rollback, stale identity, retained output and real allocation refusals."""
from pathlib import Path
import struct


def lifetime(run, d, sample):
    row, expected = sample["input"], sample["result"]
    label = "lifetime-" + row["id"]
    records = run.call([d.create(run, row["tensors"][0]),
        d.command(run, run.wire.reference(1), row["target"], row["memory_format"]),
        (147, 1, 2, run.wire.reference(2)), (147, 1, 3, run.wire.reference(2))], label=label + "-same-frame")
    source, output = records[0]["value"], records[1]["value"]
    q = d.s.metadata(records[2], records[3], output, expected)
    memory = run.observe.Memory(run.owner(label + "-both-live", True)["bytes"])
    original = d.s.tensor(memory, source, sample["tensors"][0])
    result = d.s.tensor(memory, output, expected, q)
    d.s.need(all(original[key] != result[key] for key in ("token", "storage", "version_handle")),
             "copy=True owns independent output even when dtype is unchanged")
    run.call([(147, 1, 5, source)], label=label + "-release-source")
    run.call([d.command(run, source, row["target"], row["memory_format"])], label=label + "-stale", error=1)
    query, read = run.call([(147, 1, 2, output), (147, 1, 3, output)], label=label + "-survives", readonly=True)
    q = d.s.metadata(query, read, output, expected)
    memory = run.observe.Memory(run.owner(label + "-surviving-output", True)["bytes"])
    d.s.tensor(memory, output, expected, q)
    d.s.need(memory.live_tensor_count() == 1, "only copied output remains live")
    run.call([(147, 1, 5, output)], label=label + "-cleanup")
    d.s.empty(run.observe.Memory(run.owner(label + "-reclaimed", True)["bytes"]))


def protocol(run, d, fixtures):
    count = 0

    def reject(label, commands, status):
        nonlocal count
        run.call(commands, label=label, error=status)
        count += 1

    recipe = fixtures.source(4, [2, 1, 1, 1, 3], "permuted", 2)
    source = run.call([d.create(run, recipe)], label="controls-create")[0]["value"]
    query = run.call([(147, 1, 2, source)], label="controls-query")[0]
    words = struct.unpack("<" + "Q" * (len(query["payload"]) // 8), query["payload"])
    mask = (1 << 64) - 1
    for field, values in ((1, (0, 2, mask)), (2, (0, 2, mask)), (4, (3, 7, mask)),
                          (5, (2, 3, mask)), (6, (1, mask)), (7, (1, mask))):
        for value in values:
            command = list(d.command(run, source)); command[field] = value
            reject(f"controls-field{field}-{value}", [command], 7)
    for index, invalid in enumerate((0, mask, words[6], words[7], words[12], run.wire.reference(1))):
        reject(f"controls-handle-{index}", [d.command(run, invalid)], 1)
    for field in (1, 2, 4, 5, 6, 7):
        command = list(d.command(run, 0)); command[field] = 0 if field in (1, 2) else 3
        reject(f"controls-format-before-handle-{field}", [command], 7)
    grad = run.call([run.wire.tensor((2, 3), (1, 2, 3, 4, 5, 6), requires=1)], label="controls-gradient-source")[0]["value"]
    for target in fixtures.DTYPES:
        reject(f"controls-noAD-target{target}", [d.command(run, grad, target)], 7)
    invalid = list(d.command(run, source)); invalid[1] = 0
    for label, commands, status in (
            ("copy-then-invalid-version", [d.command(run, source), invalid], 7),
            ("create-copy-unknown", [d.create(run, recipe), d.command(run, run.wire.reference(1)), (65535,)], 4),
            ("copy-release-invalid", [d.command(run, source), (147, 1, 5, run.wire.reference(1)), d.command(run, 0)], 1),
            ("input-release-copy", [(147, 1, 5, source), d.command(run, source)], 1),
            ("mutation-copy-format", [(12, grad, 0, run.wire.bits(17)), d.command(run, source), invalid], 7),
            ("forward-reference", [d.command(run, run.wire.reference(2)), d.create(run, recipe)], 1)):
        reject("controls-rollback-" + label, commands, status)
    legacy = []
    for source_dtype, target in ((5, 6), (6, 5), (5, 4), (4, 5), (6, 2), (1, 5)):
        handle = run.call([d.create(run, fixtures.source(source_dtype, [2, 3]))], label=f"controls-legacy-create{source_dtype}-{target}")[0]["value"]
        legacy.append(handle)
        reject(f"controls-retained108-refusal{source_dtype}-{target}", [(108, handle, target, 1, 0)], 7)
        reject(f"controls-retained109-refusal{source_dtype}-{target}", [(109, handle, target, 0)], 7)
    reject("controls-retained108-rank5-refusal", [(108, source, 4, 1, 0)], 7)
    reject("controls-retained109-rank5-refusal", [(109, source, 4, 0)], 7)
    run.call([(147, 1, 5, handle) for handle in [source, grad, *legacy]], label="controls-cleanup")
    d.s.empty(run.observe.Memory(run.owner("controls-final", True)["bytes"]))
    return count


def resources(run, d, fixtures, samples):
    run.call([], label="resource-initialize")
    limits = Path(f"/proc/{run.session.pid}/limits").read_bytes()
    (run.path / "child-limits.txt").write_bytes(limits)
    line = next(value for value in limits.decode().splitlines() if value.startswith("Max address space"))
    d.s.need(line.split()[-3:-1] == [str(24 << 20)] * 2, "actual fixed 24 MiB child address limit")
    count = 0
    for target in fixtures.DTYPES:
        recipe = fixtures.source(0, [1] * 64)
        recipe.update(shape=[256, 65536] + [1] * 62, strides=[0] * 64)
        handle = run.call([d.create(run, recipe)], label=f"resource-create-d{target}")[0]["value"]
        run.call([d.command(run, handle, target, target % 2)], label=f"resource-real-allocation-refusal-d{target}", error=3)
        run.call([(147, 1, 5, handle)], label=f"resource-release-d{target}")
        d.execute(run, samples[f"pair-d0-d{target}-dense-m0"])
        count += 1
    d.s.empty(run.observe.Memory(run.owner("resources-final", True)["bytes"]))
    return count
