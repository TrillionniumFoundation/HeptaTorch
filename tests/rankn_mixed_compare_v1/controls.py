"""Protocol, retained historical admission, rollback and real allocation failure."""
import copy
import importlib.util
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mixed_compare_control_native", HERE / "native.py")
n = importlib.util.module_from_spec(spec)
spec.loader.exec_module(n)
s, cases, operation = n.s, n.cases, n.operation


def controls(run, sample, reference):
    sources = [run.call([s.create(run.wire, recipe)], label=f"controls/create{index}")[0]["value"]
               for index, recipe in enumerate(sample["tensors"])]
    command = operation(*sources, 1)
    refusals = 0
    for field, values in ((1, (0, 2, s.MASK)), (2, (0, 7, s.MASK)),
                          (5, (1, s.MASK)), (6, (1, s.MASK)), (7, (1, s.MASK))):
        for value in values:
            bad = list(command); bad[field] = value
            run.call([bad], label=f"controls/field{field}-{value}", error=7)
            refusals += 1
        bad = list(operation(0, 0, 1)); bad[field] = values[0]
        run.call([bad], label=f"controls/options-before-handles{field}", error=7)
        refusals += 1
    memory = run.observer.Memory(run.owner("controls/input-identities")["bytes"])
    first = memory.tensor(sources[0])
    for field in (3, 4):
        for index, value in enumerate((0, s.MASK, first["storage"], first["version_handle"])):
            bad = list(command); bad[field] = value
            run.call([bad], label=f"controls/handle{field}-{index}", error=1)
            refusals += 1
    for action in range(1, 7):
        good = operation(*sources, action)
        run.call([good, (65535,)], label=f"controls/output-then-unknown{action}", error=4)
        run.call([(147, 1, 5, sources[1]), good], label=f"controls/release-right-then-use{action}", error=1)
        run.call([good, (147, 1, 5, run.wire.reference(1)), operation(0, sources[1], action)],
                 label=f"controls/release-output-then-invalid{action}", error=1)
        refusals += 3
    run.call([operation(run.wire.reference(1), sources[1], 1)], label="controls/forward-reference", error=1)
    refusals += 1
    bad_version = list(command); bad_version[1] = 0
    run.call([(12, sources[0], 0, run.wire.bits(17)), command, bad_version],
             label="controls/mutate-convert-output-then-bad-version", error=7)
    refusals += 1
    inherited_refusals = 0
    for rank in (0, 5, 64):
        shape = [1] * rank
        if rank:
            shape[-1] = 3
        recipe = cases.source(0, shape)
        leaf = run.call([s.create(run.wire, recipe)], label=f"controls/grad-r{rank}-create")[0]["value"]
        before = run.observer.Memory(run.owner(f"controls/grad-r{rank}-before")["bytes"])
        expected = copy.deepcopy(run.observer.source_witness(before, leaf))
        run.call([(202, 1, 1, leaf)], label=f"controls/grad-r{rank}-requires-grad")
        words = list(expected["node"]); words[4] = 1; expected["node"] = tuple(words)
        after = run.observer.Memory(run.owner(f"controls/grad-r{rank}-after")["bytes"])
        s.need(run.observer.source_witness(after, leaf) == expected,
               "requires_grad changes only its declared complete leaf flag")
        for dtype in (0, 1, 2, 4, 5, 6):
            run.call([(60018, 1, 1, leaf, dtype, 0, 0, 0)],
                label=f"controls/inherited-copy-grad-r{rank}-d{dtype}", error=7)
            inherited_refusals += 1
        for action in (1, 2):
            for position in (0, 1):
                operands = list(sources); operands[position] = leaf
                run.call([(60022, 1, action, *operands, 0, 0, 0)],
                    label=f"controls/inherited-minmax-grad-r{rank}-p{position}-a{action}", error=7)
                inherited_refusals += 1
        run.call([(147, 1, 5, leaf)], label=f"controls/grad-r{rank}-release")
        run.observer.Memory(run.owner(f"controls/grad-r{rank}-reclaimed")["bytes"]).population(sources, sources)
    values = run.call([s.create(run.wire, sample["tensors"][0]), s.create(run.wire, sample["tensors"][1]),
                       operation(run.wire.reference(1), run.wire.reference(2), 1),
                       (147, 1, 2, run.wire.reference(3)), (147, 1, 3, run.wire.reference(3))],
                      label="controls/request-local-success")
    left, right, result = [entry["value"] for entry in values[:3]]
    observed = run.observer.Memory(run.owner("controls/request-local-owner")["bytes"])
    expected = next(row["snapshot"] for row in reference["results"] if row["action"] == 1)
    s.observed_tensor(observed, result, expected, values[3], values[4], is_view=False, base_handle=0)
    observed.population([*sources, left, right, result], [*sources, left, right, result])
    run.call([(147, 1, 5, handle) for handle in [*sources, left, right, result]], label="controls/release-all")
    run.observer.Memory(run.owner("controls/reclaimed")["bytes"]).population([], [])
    return dict(protocol_refusals=refusals, inherited_gradient_domain_refusals=inherited_refusals,
                request_local_successes=1, inherited_60018_and_60022_admission_preserved=True)


def resources(binary, path, cas, wire, observer, sample, reference):
    limited = SimpleNamespace(**{name: getattr(wire, name) for name in ("packet", "parse", "Payload", "reference")},
                              Session=lambda binary, directory: wire.Session(binary, directory=directory, address_limit=24 << 20))
    run = s.Run(binary, path, cas, limited, observer)
    failures, recoveries = [], []
    try:
        run.call([], label="initialize")
        limits = Path(f"/proc/{run.session.pid}/limits").read_bytes()
        (path / "child-limits.txt").write_bytes(limits)
        line = next(row for row in limits.decode().splitlines() if row.startswith("Max address space"))
        s.need(line.split()[-3:-1] == [str(24 << 20)] * 2, "actual child allocation limit")
        large = [4096, 4096]
        populations = [
            ("left-conversion", cases.custom(5, large, [0, 0], words=[0x3c00]), cases.custom(0, large, [0, 0], words=[0x3f800000]), False),
            ("right-conversion-after-left", cases.source(5, [1, 1]), cases.custom(6, large, [0, 0], words=[0x3f80]), False),
            ("output-after-both-conversions", cases.source(5, [4096, 1]), cases.source(6, [1, 4096]), False),
            ("same-dtype-output", cases.custom(0, large, [0, 0], words=[0x3f800000]), cases.custom(0, large, [0, 0], words=[0x40000000]), False),
            ("differentiable-left-conversion", cases.custom(0, large, [0, 0], words=[0x3f800000]), cases.source(4, [1, 1]), True),
        ]
        for name, left, right, gradient in populations:
            sources = [run.call([s.create(wire, recipe)], label=f"resources/{name}-input{index}")[0]["value"]
                       for index, recipe in enumerate((left, right))]
            if gradient:
                run.call([(202, 1, 1, sources[0])], label=f"resources/{name}-requires-grad")
            for action in range(1, 7):
                run.call([operation(*sources, action)], label=f"resources/{name}-a{action}", error=3)
                failures.append(dict(stage=name, action=action, status=3, differentiable_input=gradient,
                    child_address_limit_bytes=24 << 20, requested_logical_shape=large))
            run.call([(147, 1, 5, handle) for handle in sources], label=f"resources/{name}-release-inputs")
            recovery = n.execute(run, sample, reference, -1)
            recoveries.append(recovery)
        s.save(path.parent / "resource-recoveries.json", recoveries)
        return dict(run.finish(), name=path.name), dict(failures=failures, recoveries=recoveries,
            identical_request_recovery=False, smaller_recovery_calls=sum(row["calls"] for row in recoveries))
    except BaseException:
        run.failure()
        raise
