def controls(run, sample, reference):
    sources = [run.call([s.create(run.wire, recipe)], label=f"controls/create{index}")[0]["value"]
               for index, recipe in enumerate(sample["tensors"])]
    command = operation(*sources, 1)
    refusals = 0
    for field, values in ((1, (0, 2, s.MASK)), (2, (0, 2, 7, s.MASK)),
                          (4, (1, s.MASK)), (5, (1, s.MASK)), (6, (1, s.MASK)), (7, (1, s.MASK))):
        for value in values:
            bad = list(command); bad[field] = value
            run.call([bad], label=f"controls/field{field}-{value}", error=7)
            refusals += 1
        bad = list(operation(0, 0, 1)); bad[field] = values[0]
        run.call([bad], label=f"controls/options-before-handles{field}", error=7)
        refusals += 1
    memory = run.observer.Memory(run.owner("controls/input-identities")["bytes"])
    first = memory.tensor(sources[0])
    for field in (3,):
        for index, value in enumerate((0, s.MASK, first["storage"], first["version_handle"])):
            bad = list(command); bad[field] = value
            run.call([bad], label=f"controls/handle{field}-{index}", error=1)
            refusals += 1
    for action in range(1, 2):
        good = operation(*sources, action)
        run.call([good, (65535,)], label=f"controls/output-then-unknown{action}", error=4)
        run.call([(147, 1, 5, sources[0]), good], label=f"controls/release-unary-input-then-use{action}", error=1)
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
                request_local_successes=1, inherited_60018_and_60022_executed=False)

