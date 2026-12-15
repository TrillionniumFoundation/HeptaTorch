"""Bounded protocol, AD, representation and actual allocation failure controls."""


def execute(run, s, cases, command):
    maximum = (1 << 64) - 1
    protocol, late = 0, 0
    for dtype in cases.DTYPES:
        source = run.call([s.create(cases.source(dtype, [2, 3], [3, 1]))], f"controls:{dtype}:create")[0]["value"]
        good = command(source, [1], [0])
        for field, values in ((1, (0, 2, maximum)), (2, (0, 2, maximum)), (7, (1, maximum)),
                              (4, (0, 32, 95, 97, 104, maximum)), (5, (0, 65, maximum)),
                              (6, (2, 65, maximum))):
            for value in values:
                malformed = list(good)
                malformed[field] = value
                run.call([tuple(malformed)], f"controls:{dtype}:field:{field}:{value}", status=7)
                protocol += 1
        value = run.memory(f"controls:{dtype}:source").tensor(source)
        for i, handle in enumerate((0, maximum, value["storage"], value["version_handle"], s.wire.reference(1))):
            run.call([command(handle, [1], [0])], f"controls:{dtype}:handle:{i}", status=1)
            protocol += 1
        run.call([command(source, [1], []), command(s.wire.reference(1), [], [])],
                 f"controls:{dtype}:late-flatten-error", status=7)
        run.call([(147, 1, 5, source), good], f"controls:{dtype}:late-release-error", status=1)
        late += 2
        run.call([(147, 1, 5, source)], f"controls:{dtype}:release")
        run.memory(f"controls:{dtype}:reclaimed").population([], [])
    ad = 0
    for dtype in (0, 4, 5, 6):
        for rank in (0, 1, 5, 64):
            leaf = run.call([s.create(cases.source(dtype, [1] * rank, [1] * rank)),
                             (202, 1, 1, s.wire.reference(1))], f"ad:{dtype}:{rank}:leaf")[0]["value"]
            for dims in ([], [0]):
                run.call([command(leaf, [1], dims)], f"ad:{dtype}:{rank}:{dims}:refused", status=7)
                ad += 1
            run.call([(202, 1, 4, leaf)], f"ad:{dtype}:{rank}:release")
            run.memory(f"ad:{dtype}:{rank}:reclaimed").population([], [])
    profile = (
        ("flatten-dimension", cases.source(0, [512, 513], [0, 0]), [1], []),
        ("aggregate-copy-work", cases.source(0, [4096, 4096], [0, 0]), [1, 1], [0, 1]),
        ("empty-output-stride", cases.source(0, [0] + [262144] * 4, [0] * 5), [1], []),
    )
    for label, source_row, shifts, dims in profile:
        source = run.call([s.create(source_row)], label + ":create")[0]["value"]
        run.call([command(source, shifts, dims)], label + ":refused", status=7)
        run.call([(147, 1, 5, source)], label + ":release")
        run.memory(label + ":reclaimed").population([], [])
    # Bool keeps the entire exact-dimension result below the 1 MiB wire cap.
    # F32 at this dimension has 1 MiB of values before response headers.
    source = run.call([s.create(cases.source(1, [262144], [0]))], "flatten-cap:create")[0]["value"]
    replies = run.call([command(source, [1], []), (147, 1, 2, s.wire.reference(1)),
                       (147, 1, 3, s.wire.reference(1))], "flatten-cap:copy")
    output = replies[0]["value"]
    memory = run.memory("flatten-cap:owner")
    result = memory.tensor(output)
    base = memory.tensor(result["base_handle"], require_public=False)
    s.need(result["shape"] == base["shape"] == [262144] and result["strides"] == base["strides"] == [1]
           and result["numel"] == 262144 and result["is_view"] and not base["is_view"]
           and result["offset"] == result["version"] == 0
           and result["dtype"] == base["dtype"] == 1
           and result["physical_hex"] == result["logical_hex"] == bytes(262144).hex()
           and replies[2]["payload"] == bytes(262144), "entire exact flatten dimension boundary copy")
    memory.population([source, result["base_handle"], output], [source, output])
    run.call([(147, 1, 5, source), (147, 1, 5, output)], "flatten-cap:release")
    run.memory("flatten-cap:reclaimed").population([], [])
    s.need(protocol == 150 and late == 12 and ad == 32, "complete native control counts")
    return dict(protocol_and_handle_refusals=protocol, late_error_rollbacks=late, explicit_ad_refusals=ad,
        separate_profile_refusals=len(profile), exact_flatten_dimension_successes=1)


def resources(run, s, cases, command, dtype):
    width = cases.DTYPES[dtype][1]
    word = {0: 0x3f800000, 1: 1, 2: 1, 4: 0x3ff0000000000000, 5: 0x3c00, 6: 0x3f80}[dtype]
    raw = word.to_bytes(width, "little")
    template = dict(dtype=dtype, strides=[0, 0], offset=0, storage_elements=1, physical_hex=raw.hex())
    handles = [r["value"] for r in run.call([
        s.create(dict(template, shape=[4096, 4096])), s.create(dict(template, shape=[4096, 1]))],
        f"resources:{dtype}:inputs")]
    def physical_population(memory, tokens):
        # The large zero-stride source has one physical element. Inspect all
        # physical ownership rows without materializing 16777216 host values.
        s.need(set(memory.owned_tokens()) == set(tokens), "entire resource Tensor population")
        values = {h: s.observer.source_witness(memory, h) for h in tokens}
        storages = {v["node"][27] for v in values.values()}
        versions = {v["node"][28] for v in values.values()}
        page_storages, page_buffers = memory.descriptor_pages()
        s.need(len(storages) == len(versions) == len(tokens)
            and set(memory.live_rows(2)) == storages | page_storages
            and set(memory.live_rows(3)) == versions
            and set(memory.live_rows(6)) == page_buffers
            and all(not memory.live_rows(kind) for kind in (4, 5, 7, 8)),
            "every resource Storage, Version and Buffer has its exact owner")
        s.need(all(v["node"][0] == 2 and v["node"][25] == 1
            and v["node"][26] == v["node"][51] == v["node"][75] == 0
            and v["node"][80:84] == (0, 0, 0, 0)
            and v["storage"][5] == v["version"][3] == 1 and v["geometry"] is None
            for v in values.values()), "all resource roots have exact public and internal ownership")
        return values
    before = run.memory(f"resources:{dtype}:before")
    witnesses = physical_population(before, handles)
    s.need(all(v["node"][12:14] == shape and v["node"][16:18] == (0, 0)
               and v["node"][1] == 4096 * shape[1] and v["physical"] == raw
               for v, shape in zip(witnesses.values(), ((4096, 4096), (4096, 1)))),
           "complete resource source geometry and sole physical element")
    run.call([command(handles[0], [1], [0])], f"resources:{dtype}:actual-allocation-failure", status=3)
    replies = run.call([command(handles[1], [1], [0]), (147, 1, 2, s.wire.reference(1)),
                       (147, 1, 3, s.wire.reference(1))], f"resources:{dtype}:same-child-recovery")
    output = replies[0]["value"]
    memory = run.memory(f"resources:{dtype}:recovered-owner")
    value = memory.tensor(output)
    population = physical_population(memory, [*handles, output])
    s.need(value["dtype"] == dtype and value["shape"] == [4096, 1] and value["strides"] == [1, 1]
           and value["offset"] == value["version"] == 0 and value["numel"] == 4096 and not value["is_view"]
           and value["storage_bytes"] == 4096 * width
           and value["physical_hex"] == value["logical_hex"] == (raw * 4096).hex()
           and replies[2]["payload"] == raw * 4096, "entire same-process recovered native copy")
    s.need(all(population[h] == w for h, w in witnesses.items()),
           "real allocator refusal and recovery preserve all original sources")
    s.need(all(value["storage"] != w["node"][27] and
               value["version_handle"] != w["node"][28] for w in witnesses.values()),
           "recovery creates independent Storage and Version")
    run.call([(147, 1, 5, h) for h in [*handles, output]], f"resources:{dtype}:release")
    run.memory(f"resources:{dtype}:reclaimed").population([], [])
    return dict(real_allocation_failures=1, same_child_recoveries=1, complete_owner_rollback=True,
                all_owners_reclaimed=True)
