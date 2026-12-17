"""Unary protocol, complete rollback, lifetime and real allocator-refusal controls."""
import copy
from pathlib import Path
from types import SimpleNamespace


def controls(run, native, sample, reference):
    s, cases, operation = native.s, native.cases, native.operation
    source = run.call([s.create(run.wire, sample["tensors"][0])], label="controls/create")[0]["value"]
    command = operation(source, source, 4)
    refusals = 0
    fields = ((1, (0, 2, s.MASK)), (2, (0, 5, s.MASK)),
              (4, (1, s.MASK)), (5, (1, s.MASK)), (6, (1, s.MASK)), (7, (1, s.MASK)))
    for field, values in fields:
        for value in values:
            bad = list(command); bad[field] = value
            run.call([bad], label=f"controls/field{field}-{value}", error=7)
            refusals += 1
        bad = list(operation(0, 0, 4)); bad[field] = values[0]
        run.call([bad], label=f"controls/options-before-handle{field}", error=7)
        refusals += 1
    memory = run.observer.Memory(run.owner("controls/source-identities")["bytes"])
    tensor = memory.tensor(source)
    for index, handle in enumerate((0, s.MASK, tensor["storage"], tensor["version_handle"], run.wire.reference(1))):
        run.call([operation(handle, handle, 4)], label=f"controls/invalid-handle{index}", error=1)
        refusals += 1
    for action in (1, 2, 3):
        run.call([operation(source, source, action)], label=f"controls/Bool-old-I64-action{action}", error=7)
        refusals += 1
    run.call([command, (65535,)], label="controls/output-then-unknown", error=4)
    run.call([(147, 1, 5, source), command], label="controls/release-source-then-use", error=1)
    bad = list(command); bad[7] = 1
    run.call([command, bad], label="controls/output-then-reserved", error=7)
    run.call([command, (147, 1, 5, run.wire.reference(1)), operation(0, 0, 4)],
             label="controls/release-output-then-invalid", error=1)
    refusals += 4
    domain = 0
    for dtype in (0, 4, 5, 6):
        for rank in (0, 5, 64):
            shape = [1] * rank
            if rank: shape[-1] = 3
            leaf = run.call([s.create(run.wire, cases.source(dtype, shape))],
                            label=f"controls/d{dtype}-r{rank}-create")[0]["value"]
            run.call([operation(leaf, leaf, 4)], label=f"controls/d{dtype}-r{rank}-unsupported", error=7)
            domain += 1
            if dtype == 0:
                before = run.observer.Memory(run.owner(f"controls/grad-r{rank}-before")["bytes"])
                expected = copy.deepcopy(run.observer.source_witness(before, leaf))
                run.call([(202, 1, 1, leaf)], label=f"controls/grad-r{rank}-requires-grad")
                words = list(expected["node"]); words[4] = 1; expected["node"] = tuple(words)
                after = run.observer.Memory(run.owner(f"controls/grad-r{rank}-after")["bytes"])
                s.need(run.observer.source_witness(after, leaf) == expected,
                       "requires_grad changes only the complete declared leaf flag")
                run.call([operation(leaf, leaf, 4)], label=f"controls/grad-r{rank}-unsupported", error=7)
                domain += 1
            run.call([(147, 1, 5, leaf)], label=f"controls/d{dtype}-r{rank}-release")
            run.observer.Memory(run.owner(f"controls/d{dtype}-r{rank}-reclaimed")["bytes"]).population([source], [source])
    floating = run.call([s.create(run.wire, cases.source(0, [1]))], label="controls/mutable-F32-create")[0]["value"]
    bad = list(command); bad[1] = 0
    run.call([(12, floating, 0, run.wire.bits(17)), command, bad],
             label="controls/F32-write-Bool-output-late-version-rollback", error=7)
    refusals += 1
    run.call([(147, 1, 5, floating)], label="controls/mutable-F32-release")
    values = run.call([s.create(run.wire, sample["tensors"][0]),
                       operation(run.wire.reference(1), run.wire.reference(1), 4),
                       (147, 1, 2, run.wire.reference(2)), (147, 1, 3, run.wire.reference(2))],
                      label="controls/request-local-success")
    leaf, result = [entry["value"] for entry in values[:2]]
    observed = run.observer.Memory(run.owner("controls/request-local-owner")["bytes"])
    s.observed_tensor(observed, result, reference["results"][0]["snapshot"], values[2], values[3], is_view=False, base_handle=0)
    observed.population([source, leaf, result], [source, leaf, result])
    run.call([(147, 1, 5, handle) for handle in (source, leaf, result)], label="controls/release-all")
    run.observer.Memory(run.owner("controls/reclaimed")["bytes"]).population([], [])
    return dict(protocol_refusals=refusals, floating_and_AD_domain_refusals=domain, request_local_successes=1)


def resources(binary, path, cas, wire, observer, native, sample, reference, run_factory, *, replay=False):
    s, cases, operation = native.s, native.cases, native.operation
    limited = SimpleNamespace(**{name: getattr(wire, name) for name in ("packet", "parse", "Payload", "reference")},
        Session=lambda binary, directory: wire.Session(binary, directory=directory, address_limit=24 << 20))
    run = run_factory(binary, path, cas, limited, observer)
    failures, recoveries = [], []
    try:
        run.call([], label="initialize")
        limits = (path / "child-limits.txt").read_bytes() if replay else Path(f"/proc/{run.session.pid}/limits").read_bytes()
        if not replay: (path / "child-limits.txt").write_bytes(limits)
        line = next(row for row in limits.decode().splitlines() if row.startswith("Max address space"))
        s.need(line.split()[-3:-1] == [str(24 << 20)] * 2, "actual complete child allocation limit")
        for index, shape in enumerate(([4096, 4096], [1, 4096, 1, 4096, 1])):
            recipe = cases.custom(1, shape, [0] * len(shape), words=[255])
            source = run.call([s.create(wire, recipe)], label=f"resources/large{index}-create")[0]["value"]
            run.call([operation(source, source, 4)], label=f"resources/large{index}-Bool-output", error=3)
            failures.append(dict(shape=shape, status=3, action=4))
            run.call([(147, 1, 5, source)], label=f"resources/large{index}-release")
            recoveries.append(native.execute(run, sample, reference, -1))
        return dict(run.finish(), name=path.name), dict(failures=failures, recoveries=recoveries,
            identical_request_recovery=False, smaller_recovery_calls=sum(row["calls"] for row in recoveries))
    except BaseException:
        run.failure()
        raise
