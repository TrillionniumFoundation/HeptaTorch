"""Bounded native protocol, admission, representation and rollback controls."""
def execute(run, s, cases, command):
    maximum = (1 << 64) - 1
    root = run.call([s.create(cases.source(0, [3], [1]))], "controls:create")[0]["value"]
    good = command(root, 0, 2, 1)
    count = 0
    for field, values in ((1, (0, 2, maximum)), (2, (0, 2, maximum)), (7, (1, maximum))):
        for value in values:
            malformed = list(good)
            malformed[field] = value
            run.call([tuple(malformed)], f"controls:field:{field}:{value}", status=7)
            count += 1
    tensor = run.memory("controls:source-owner").tensor(root)
    for index, handle in enumerate((0, maximum, tensor["storage"], tensor["version_handle"], s.wire.reference(1))):
        run.call([command(handle, 0, 1, 1)], "controls:handle:" + str(index), status=1)
        count += 1
    run.call([good, command(s.wire.reference(1), 0, 9, 1)], "controls:late-view-error", status=7)
    run.call([(147, 1, 5, root), good], "controls:late-release-error", status=1)
    run.call([(147, 1, 5, root)], "controls:release")
    run.memory("controls:reclaimed").population([], [])
    ad = 0
    for dtype in (0, 4, 5, 6):
        for rank in (0, 1, 5, 63, 64):
            leaf = run.call([s.create(cases.source(dtype, [1] * rank, [1] * rank)),
                             (202, 1, 1, s.wire.reference(1))], f"ad:{dtype}:{rank}:leaf")[0]["value"]
            run.call([command(leaf, 0, 1, 1)], f"ad:{dtype}:{rank}:refusal", status=7)
            run.call([(202, 1, 4, leaf)], f"ad:{dtype}:{rank}:release")
            run.memory(f"ad:{dtype}:{rank}:reclaimed").population([], [])
            ad += 1
    boundaries = (
        ("rank65", cases.source(0, [1] * 64, [1] * 64), 0, 1, 1),
        ("stride-overflow", cases.source(0, [1], [(1 << 63) - 1]), 0, 1, 2),
        ("dimension-limit", cases.source(0, [262144], [0]), 0, 0, 1),
        ("work-limit", cases.source(0, [8192], [0]), 0, 4096, 1),
        ("empty-prefix-overflow", cases.source(0, [0] + [262144] * 4, [0] * 5), 0, 0, 1),
    )
    for label, row, dim, size, step in boundaries:
        source = run.call([s.create(row)], label + ":create")[0]["value"]
        run.call([command(source, dim, size, step)], label + ":refusal", status=7)
        run.call([(147, 1, 5, source)], label + ":release")
        run.memory(label + ":reclaimed").population([], [])
    source = run.call([s.create(cases.source(0, [262143], [0]))], "boundary:create")[0]["value"]
    output = run.call([command(source, 0, 0, 1)], "boundary:unfold")[0]["value"]
    value = run.memory("boundary:owner").tensor(output)
    s.need(value["shape"] == [262144, 0] and value["strides"] == [0, 0] and value["numel"] == 0,
           "exact maximum new empty dimension")
    run.call([(147, 1, 5, source), (147, 1, 5, output)], "boundary:release")
    run.memory("boundary:reclaimed").population([], [])
    return dict(header_and_handle_refusals=count, late_error_rollbacks=2,
                explicit_ad_refusals=ad, representability_refusals=len(boundaries), empty_boundary_successes=1)
