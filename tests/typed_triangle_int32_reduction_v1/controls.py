"""Complete 60016 header, precedence, dtype, old-entry and late-rollback controls."""
import hashlib
import struct

MASK = (1 << 64) - 1
EXPECTED = dict(frames=255, refusals=215, late_transactions=9, wrong_dtype_inputs=18,
                wrong_dtype_requests=72, actual_unsupported_overloads=39, successful_outputs=2)


def run_controls(run, rows, support, inputs):
    selected = {row["input"]["id"]: row for row in rows}
    sample = selected["all-r05-dense-mixed"]
    scalar = selected["all-r00-dense-mixed"]
    empty = selected["all-r64-empty-extrema"]
    wire = run.wire
    first = run.call([run.create(sample["input"]), (147, 1, 2, wire.reference(1)),
                      (147, 1, 3, wire.reference(1))], label="control-source-create")
    original = first[0]["value"]
    initial = run.metadata(first[1], first[2], original, sample["source"], "control-source")
    source = run.call([run.alias(original, sample["input"])], label="control-source-alias")[0]["value"]
    q, r = run.call([(147, 1, 2, source), (147, 1, 3, source)],
                    label="control-input-alias-before-release", readonly=True)
    alias_query = run.metadata(q, r, source, sample["source"], "control-shared-input")
    support.need(initial[6:8] == alias_query[6:8], "input alias preserves Storage and Version")
    run.call([(147, 1, 5, original)], label="control-release-source-base")
    q, r = run.call([(147, 1, 2, source), (147, 1, 3, source)],
                    label="control-surviving-input", readonly=True)
    run.metadata(q, r, source, sample["source"], "control-surviving-input-value")
    before = run.owner("control-input-before", True)
    witness = support.input_witness(run.observe.Memory(before["bytes"]), source)
    request = next(item for item in sample["reductions"]
                   if item["action"] == 1 and item["dims"] is None and not item["keepdim"] and item["dtype"] == 0)
    valid = list(inputs.command(wire, source, request))
    bad = []
    for field, values, status in (
            (1, (0, 2, MASK), 7), (2, (0, 5, MASK), 7),
            (4, (1, 3, 4, 5, 6, 8, MASK), 7), (7, (2, MASK), 7),
            (5, (65, MASK - 1), 2), (6, (1, 8, MASK), 7)):
        for value in values:
            command = valid.copy()
            command[field] = value
            bad.append((f"field-{field}-{value}", command, status))
    for offset in (0, 97, 104, MASK):
        command = valid.copy()
        command[5], command[6] = 1, offset
        bad.append((f"span-{offset}", command, 7))
    for count in (2, 64):
        command = valid.copy()
        command[5], command[6] = count, wire.Payload(struct.pack("<q", 0))
        bad.append((f"short-payload-{count}", command, 7))
    support.need(len(bad) == 26, "all malformed header and payload variants")
    for stale in (False, True):
        for label, command, status in bad:
            actual = list(command)
            if stale:
                actual[3] = 0
            run.call([actual], label=f"header-{int(stale)}-{label}", error=status)
    for dtype in (0, 2, 7):
        for dims, keep in (([], False), ([0, 1], False), ([0] * 64, False), (None, True)):
            run.call([inputs.command(wire, source, dict(action=2, dtype=dtype, dims=dims, keepdim=keep))],
                     label=f"prod-header-{dtype}-{0 if dims is None else len(dims)}-{int(keep)}", error=7)
    for action in (3, 4):
        for dtype in (2, 7):
            run.call([inputs.command(wire, source, dict(request, action=action, dtype=dtype))],
                     label=f"extrema-output-dtype-{action}-{dtype}", error=7)
    for action in inputs.ACTIONS:
        for handle in (0, MASK, wire.reference(1)):
            run.call([inputs.command(wire, handle, dict(request, action=action))],
                     label=f"stale-handle-{action}-{handle}", error=1)
    wrong = []
    dtype_specs = {0: (4, 0x3f800000), 1: (1, 1), 2: (8, 1),
                   4: (8, 0x3ff0000000000000), 5: (2, 0x3c00), 6: (2, 0x3f80)}
    for rank in (0, 5, 64):
        for dtype, (width, word) in dtype_specs.items():
            row = inputs.base.recipe(rank, "dense", "mixed")
            row.update(dtype=dtype, width=width,
                       physical_hex=(word.to_bytes(width, "little") * row["storage_elements"]).hex())
            handle = run.call([run.create(row)], label=f"wrong-input-create-{rank}-{dtype}")[0]["value"]
            wrong.append(handle)
            for action in inputs.ACTIONS:
                run.call([inputs.command(wire, handle, dict(request, action=action, dims=[(1 << 63) - 1]))],
                         label=f"input-dtype-before-axis-{rank}-{dtype}-{action}", error=7)
    legacy = run.call([wire.tensor((2,), (2, -3), requires=1)], label="control-legacy-grad")[0]["value"]
    for action in inputs.ACTIONS:
        run.call([inputs.command(wire, legacy, dict(request, action=action))],
                 label=f"gradient-input-refusal-{action}", error=7)
    empty_handle = run.call([run.create(empty["input"])], label="control-empty-input")[0]["value"]
    scalar_handle = run.call([run.create(scalar["input"])], label="control-scalar-input")[0]["value"]
    q, r = run.call([(147, 1, 2, scalar_handle), (147, 1, 3, scalar_handle)],
                    label="control-scalar-preserved", readonly=True)
    run.metadata(q, r, scalar_handle, scalar["source"], "control-scalar-value")
    for code, actions in ((148, (1, 2, 3, 4)), (151, (1, 2, 3, 4)), (152, (1, 3, 4))):
        for action in actions:
            run.call([(code, 1, action, source, 0, 0, 0, 0)],
                     label=f"unchanged-I64-domain-{code}-{action}", error=7)
    overload64 = selected["all-r64-dense-mixed"]
    got64 = run.call([run.create(overload64["input"]), (147, 1, 2, wire.reference(1)),
                      (147, 1, 3, wire.reference(1))], label="actual-overload-rank64-input")
    handle64 = got64[0]["value"]
    run.metadata(got64[1], got64[2], handle64, overload64["source"], "actual-overload-rank64-value")
    handles_by_rank = {0: scalar_handle, 5: source, 64: handle64}
    overloads = inputs.unsupported_requests()
    for index, item in enumerate(overloads):
        rank = len(selected[item["input_id"]]["input"]["shape"])
        run.call([inputs.command(wire, handles_by_rank[rank], item["request"])],
                 label=f"actual-Torch-overload-refusal-{index}", error=7)
    p64 = selected["all-r64-permuted-wrap"]["input"]
    late = [
        ("new-geometry", [run.create(p64), inputs.command(wire, wire.reference(1), request),
                         (60016, 1, 0, source, 0, MASK, 0, 0)], 7),
        ("alias-result", [run.alias(source, sample["input"]),
                          inputs.command(wire, wire.reference(1), dict(request, action=2)),
                          (60016, 2, 1, source, 0, MASK, 0, 0)], 7),
        ("result-release-type", [valid, (147, 1, 5, wire.reference(1)),
                                 inputs.command(wire, wrong[0], request)], 7),
        ("legacy-mutation", [(12, legacy, 0, wire.bits(9)), valid,
                             (60016, 1, 0, source, 0, MASK, 0, 0)], 7),
        ("empty-extrema", [valid, inputs.command(wire, empty_handle, dict(request, action=3))], 2),
        ("stale", [inputs.command(wire, source, dict(request, action=2)),
                    inputs.command(wire, 0, request)], 1),
        ("release-use", [(147, 1, 5, source), valid], 1),
        ("duplicate-axis", [valid, inputs.command(wire, source, dict(request, dims=[0, -5]))], 2),
        ("two-output-dtypes", [inputs.command(wire, source, dict(request, dtype=7)),
                               inputs.command(wire, source, dict(request, dtype=1))], 7),
    ]
    for label, commands, status in late:
        run.call(commands, label="late-rollback-" + label, error=status)
    for dtype in (2, 7):
        expected = next(item for item in sample["reductions"] if item["action"] == 1
                        and item["dtype"] == dtype and item["dims"] is None and not item["keepdim"])
        got = run.call([run.create(sample["input"]), inputs.command(wire, wire.reference(1), expected),
                        (147, 1, 2, wire.reference(2)), (147, 1, 3, wire.reference(2))],
                       label=f"positive-local-result-{dtype}")
        base_handle, result_handle = got[0]["value"], got[1]["value"]
        meta = run.metadata(got[2], got[3], result_handle, expected["result"], "positive-output")
        state = run.owner(f"positive-output-physical-{dtype}", True)
        actual = run.observe.Memory(state["bytes"]).tensor(result_handle)
        for field in ("shape", "strides", "offset", "physical_hex", "logical_hex", "storage_bytes", "version"):
            support.need(actual[field] == expected["result"][field], ("positive physical result", dtype, field))
        result = expected["result"]
        alias = run.call([run.alias(result_handle, dict(dtype=dtype, shape=result["shape"],
            strides=result["strides"], offset=0, storage_elements=result["numel"]))],
            label=f"positive-output-alias-{dtype}")[0]["value"]
        run.call([(147, 1, 5, result_handle)], label=f"positive-output-base-release-{dtype}")
        q, r = run.call([(147, 1, 2, alias), (147, 1, 3, alias)],
                        label=f"positive-output-alias-survives-{dtype}", readonly=True)
        after = run.metadata(q, r, alias, result, "positive alias value")
        support.need(after[6:8] == meta[6:8], "surviving output alias retains Storage and Version")
        run.call([(147, 1, 5, base_handle), (147, 1, 5, alias)], label=f"positive-output-release-{dtype}")
    q, r = run.call([(147, 1, 2, source), (147, 1, 3, source)], label="control-final-input", readonly=True)
    run.metadata(q, r, source, sample["source"], "control-final-input-value")
    after = run.owner("control-input-after", True)
    support.need(support.input_witness(run.observe.Memory(after["bytes"]), source) == witness,
                 "whole input ownership survives every header, rollback and allocation")
    run.call([(147, 1, 5, handle) for handle in wrong + [source, scalar_handle, empty_handle, legacy, handle64]],
             label="control-release-all")
    memory = run.observe.Memory(run.owner("control-released", True)["bytes"])
    support.need(memory.live_tensor_count() == 0 and not memory.geometry_holds(), "all control ownership reclaimed")
    actual = dict(frames=run.session.frames, refusals=sum(bool(frame["observed_status"]) for frame in run.frames),
                  late_transactions=len(late), wrong_dtype_inputs=len(wrong),
                  wrong_dtype_requests=len(wrong) * 4, actual_unsupported_overloads=len(overloads), successful_outputs=2)
    support.need(actual == EXPECTED, ("complete protocol population", actual, EXPECTED))
    run.structural.append(dict(kind="protocol-controls", input_handle=source,
        input_before_sha256=hashlib.sha256(before["bytes"]).hexdigest(),
        input_after_sha256=hashlib.sha256(after["bytes"]).hexdigest(), population=actual))
    return actual
