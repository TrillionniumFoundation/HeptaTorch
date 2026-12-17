"""All unsupported dtype pairs and every action's invalid/stale-handle rollback."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("bool_bitwise_domain_native", HERE / "native.py")
n = importlib.util.module_from_spec(spec); spec.loader.exec_module(n)
s, cases, operation = n.s, n.cases, n.operation


def controls(run):
    sources = {}
    for dtype in (0, 1, 2, 4, 5, 6):
        recipe = cases.source(dtype, [1, 1, 1, 1, 3])
        sources[dtype] = run.call([s.create(run.wire, recipe)], label=f"domain/create-d{dtype}")[0]["value"]
    memory = run.observer.Memory(run.owner("domain/all-source-identities")["bytes"])
    memory.population(list(sources.values()), list(sources.values()))
    tensors = {dtype: memory.tensor(token) for dtype, token in sources.items()}
    dtype_refusals = 0
    for left in sources:
        for right in sources:
            if left in (1, 2) and right in (1, 2): continue
            for action in (1, 2, 3):
                run.call([operation(sources[left], sources[right], action)],
                         label=f"domain/unsupported-d{left}-d{right}-a{action}", error=7)
                dtype_refusals += 1
    token_refusals = 0
    invalid = (0, s.MASK, tensors[1]["storage"], tensors[1]["version_handle"], run.wire.reference(1))
    for action in (1, 2, 3):
        for position in (0, 1):
            for index, token in enumerate(invalid):
                pair = [sources[1], sources[2]]; pair[position] = token
                run.call([operation(*pair, action)], label=f"domain/invalid-a{action}-p{position}-k{index}", error=1)
                token_refusals += 1
    late_refusals = 0
    for left, right in ((1, 1), (1, 2), (2, 1)):
        for action in (1, 2, 3):
            run.call([operation(sources[left], sources[right], action),
                      operation(sources[0], sources[right], action)],
                     label=f"domain/new-output-then-floating-d{left}-d{right}-a{action}", error=7)
            late_refusals += 1
    stale = sources[1]
    run.call([(147, 1, 5, stale)], label="domain/drop-Bool")
    for action in (1, 2, 3):
        for position in (0, 1):
            pair = [sources[2], sources[2]]; pair[position] = stale
            run.call([operation(*pair, action)], label=f"domain/stale-a{action}-p{position}", error=1)
            token_refusals += 1
    remaining = [token for dtype, token in sources.items() if dtype != 1]
    run.observer.Memory(run.owner("domain/stale-input-reclaimed")["bytes"]).population(remaining, remaining)
    run.call([(147, 1, 5, token) for token in remaining], label="domain/drop-rest")
    run.observer.Memory(run.owner("domain/all-reclaimed")["bytes"]).population([], [])
    s.need(dtype_refusals == 96 and token_refusals == 36 and late_refusals == 9,
           "complete all-action unsupported dtype/invalid/stale/late rollback populations")
    return dict(unsupported_dtype_pair_refusals=dtype_refusals,
                all_action_invalid_or_stale_refusals=token_refusals,
                new_result_then_dtype_refusals=late_refusals)
