"""Pure source proof for one additive parser-registration export.

Expected registration order is extracted from the complete frozen upstream
declaration by compose.py. This model is never an actual reference collector.
"""
U64 = (1 << 64) - 1
NAME = "heptatorch_device_registration"


def need(ok, message):
    if not ok:
        raise ValueError("device frontend metadata source: " + message)


def prove(source, model, registration):
    _, functions, facts = model.parse(source)
    evaluator = model.Model(functions)
    observations = []
    indices = tuple(range(22)) + (63, 255, 2**32-1, 2**32, 2**63, U64)
    operations = (0, 1, 2, 3, 255, 2**32, U64)
    for operation in operations:
        for index in indices:
            expected = (len(registration) if operation == 0 else
                        registration[index]["type"] if operation == 1 and index < len(registration) else
                        12 << 32 if operation == 1 else 11 << 32)
            actual = evaluator.call(NAME, [operation, index])
            need(actual == expected, "complete scalar call " + repr((operation, index)))
            observations.append([operation, index, actual])
    blocks = {NAME + "/" + block for block in functions[NAME]["blocks"]}
    edges = {NAME + "/" + block_name + "->" + arm["target"]
             for block_name, block in functions[NAME]["blocks"].items()
             for arm in block["terminator"]["arms"]}
    need(blocks <= evaluator.blocks and edges <= evaluator.edges,
         "all added blocks and edges reached")
    need(len(functions) == 48 and facts["instructions"] < 8192
         and len(source) < 1 << 20 and not evaluator.shifts,
         "complete original compiler limits and no added shift")
    return dict(source_model_calls=len(observations), observations=observations,
                complete_new_blocks=len(blocks), complete_new_edges=len(edges),
                all_new_blocks_and_edges_reached=True, static_hia=facts,
                source_model_only=True, HIA_compiled=False, HIA_executed=False)


def controls(source, model, registration):
    edits = (
        (b'total:u64 = const() {"value":20}', b'total:u64 = const() {"value":19}'),
        (b'limit:u64 = const() {"value":20}', b'limit:u64 = const() {"value":21}'),
        (b'type2:u64 = const() {"value":18}', b'type2:u64 = const() {"value":11}'),
        (b'operation_error:u64 = const() {"value":47244640256}',
         b'operation_error:u64 = const() {"value":51539607552}'),
    )
    results = []
    for index, (before, after) in enumerate(edits):
        need(source.count(before) == 1 and before != after, "one whole changed-source control")
        try:
            prove(source.replace(before, after), model, registration)
        except ValueError as error:
            results.append(dict(index=index, rejected=True, reason=str(error)))
        else:
            raise ValueError("changed source admitted: " + str(index))
    need(len(results) == 4, "all four changed-source controls rejected")
    return results
