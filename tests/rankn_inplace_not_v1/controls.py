"""Actual protocol, transactional mutation and bounded allocator-failure controls."""
import importlib.util
import json
from pathlib import Path
import resource
import struct

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("inplace_controls_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
n = c.load(HERE / "native.py", "inplace_controls_literal_native")


def selected(rows, identifier, action):
    matches = [row for row in rows if row["id"] == identifier and n.ACTION[row["operator"]] == action]
    c.need(len(matches) == 1, "one complete actual reference for each recovery")
    return matches[0]


def protocol(run, rows):
    source = selected(rows, "bool-scalar-002", 1)
    root, alias_handle = [r["value"] for r in run.call([n.creation(run.wire, source["original_recipe"]),
        n.alias(run.wire, run.wire.reference(1), 0)], label="protocol-live-source-and-alias")]
    _, tensors = n.observe(run, [root, alias_handle], source["initial"], root=root, alias_handle=alias_handle, label="protocol-baseline")
    refusals = []

    def reject(words, status, label):
        run.call([tuple(words)], label=label, error=status)
        refusals.append(dict(label=label, request_words=list(words), status=status))

    for action in (1, 2):
        good = list(n.command(root, action))
        for value in (0, 2, c.MASK):
            words = good.copy(); words[1] = value
            reject(words, 7, f"version-{action}-{value}")
        for value in (0, 3, c.MASK):
            words = good.copy(); words[2] = value
            reject(words, 7, f"action-{action}-{value}")
        for field in (4, 5, 6, 7):
            for value in (1, c.MASK):
                words = good.copy(); words[field] = value
                reject(words, 7, f"reserved-{action}-{field}-{value}")
        for handle in (0, c.MASK, tensors[root]["storage"], tensors[root]["version_handle"], run.wire.reference(7)):
            reject(n.command(handle, action), 1, f"invalid-handle-{action}-{handle}")
        words = list(n.command(c.MASK, action)); words[6] = 1
        reject(words, 7, f"format-before-invalid-handle-{action}")
        for dtype in (0, 4, 5, 6):
            recipe = dict(dtype=dtype, shape=[2], strides=[1], offset=0, physical_hex=(b"\0" * (2 * n.WIDTH[dtype])).hex())
            handle = run.call([n.creation(run.wire, recipe)], label=f"unsupported-create-{action}-{dtype}")[0]["value"]
            memory = run.observer.Memory(run.owner(f"unsupported-{action}-{dtype}-whole")['bytes'])
            memory.population([root, alias_handle, handle], [root, alias_handle, handle])
            reject(n.command(handle, action), 7, f"unsupported-dtype-{action}-{dtype}")
            run.call([(147, 1, 5, handle)], label=f"unsupported-release-{action}-{dtype}")
            reject(n.command(handle, action), 1, f"released-handle-{action}-{dtype}")
    # Enabling requires_grad changes only the documented flag. Compare every
    # descriptor/Owner byte instead of projecting AD into a noAD reader.
    f32 = dict(dtype=0, shape=[1, 1, 1, 1, 2], strides=[2, 2, 2, 2, 1], offset=0,
               physical_hex=struct.pack("<2f", 1.0, -2.0).hex())
    leaf = run.call([n.creation(run.wire, f32)], label="AD-factory")[0]["value"]
    before = run.owner("AD-complete-before-enable")
    memory = run.observer.Memory(before["bytes"])
    all_tensors = memory.population([root, alias_handle, leaf], [root, alias_handle, leaf])
    node = all_tensors[leaf]["node"]
    run.call([(202, 1, 1, leaf)], label="AD-enable-original-leaf")
    after = run.owner("AD-complete-after-enable")
    wanted = bytearray(before["bytes"])
    page = memory.q(4096 + (node >> 8) * 8) & ((1 << 63) - 1)
    flag = memory.start + page + (node & 255) * 672 + 4 * 8
    c.need(memory.q(flag) == 0, "original complete noAD descriptor requires_grad flag")
    struct.pack_into("<Q", wanted, flag, 1)
    c.need(after["bytes"] == bytes(wanted) and before["length"] == after["length"],
           "every one of 84 leaf words and all eight tables unchanged except the original requires_grad flag")
    for action in (1, 2):
        reject(n.command(leaf, action), 7, f"unsupported-F32-grad-dtype-{action}")
    run.call([(147, 1, 5, leaf)], label="AD-release-original-leaf")
    run.observer.Memory(run.owner("AD-complete-reclaimed")["bytes"]).population([root, alias_handle], [root, alias_handle])
    for action in (1, 2):
        run.call([n.command(root, action), (65535,)], label=f"rollback-earlier-mutation-unknown-{action}", error=4)
        bad = list(n.command(alias_handle, action)); bad[1] = 0
        run.call([n.command(root, action), tuple(bad)], label=f"rollback-earlier-mutation-format-{action}", error=7)
        run.call([(147, 1, 5, alias_handle), n.command(alias_handle, action)],
                 label=f"rollback-earlier-release-{action}", error=1)
    n.observe(run, [root, alias_handle], source["initial"], root=root, alias_handle=alias_handle, label="all-protocol-rollbacks-retained")
    run.call([(147, 1, 5, root), (147, 1, 5, alias_handle)], label="protocol-final-release")
    run.observer.Memory(run.owner("protocol-all-empty")["bytes"]).population([], [])
    local = selected(rows, "i64-scalar-05", 2)
    result = run.call([n.creation(run.wire, local["original_recipe"]), n.command(run.wire.reference(1), 2)], label="request-local-factory-and-mutation")
    handle = result[0]["value"]
    c.need(result[1] == dict(opcode=60028, value=handle, payload=b""), "request-local operand returns its canonical generation-tagged handle")
    queried = run.call([(147, 1, 2, handle), (147, 1, 3, handle)], label="request-local-read", readonly=True)
    memory = run.observer.Memory(run.owner("request-local-whole")["bytes"])
    memory.population([handle], [handle])
    n.inspect(memory, handle, local["events"][0]["after"], *queried, is_view=False, base_handle=0)
    run.call([(147, 1, 5, handle)], label="request-local-release")
    run.call([n.creation(run.wire, local["original_recipe"]), n.command(run.wire.reference(1), 2), (65535,)],
             label="factory-and-inplace-full-rollback", error=4)
    created = run.call([n.creation(run.wire, local["original_recipe"]), n.alias(run.wire, run.wire.reference(1), 0)], label="two-step-create")
    root, alias_handle = (r["value"] for r in created)
    before, _ = n.observe(run, [root, alias_handle], local["initial"], root=root, alias_handle=alias_handle, label="two-step-before")
    result = run.call([n.command(root, 2), n.command(alias_handle, 2)], label="two-successful-mutations-one-transaction")
    c.need(result == [dict(opcode=60028, value=h, payload=b"") for h in (root, alias_handle)], "both returns are their exact self handles")
    after, _ = n.observe(run, [root, alias_handle], local["events"][1]["after"], root=root, alias_handle=alias_handle, label="two-step-after")
    double = n.mutation(before, after, run.observer, root, local["events"][1]["after"], True, increments=2)
    run.call([(147, 1, 5, root), (147, 1, 5, alias_handle)], label="two-step-release")
    run.observer.Memory(run.owner("controls-final-whole-empty")["bytes"]).population([], [])
    return dict(status="PASS_COMPLETE_PROTOCOL_AND_MUTATION_ROLLBACK_CONTROLS", individual_refusals=refusals,
        earlier_mutation_rollback_requests=4, earlier_release_rollback_requests=2,
        request_local_factory_rollback_requests=1, request_local_canonical_result=True,
        complete_F32_AD_flag_witness=True, unsupported_F32_dtype_precedes_AD_check=True,
        Bool_I64_requires_grad_status5_branch_exercised=False, double_mutation=double, all_eight_Owner_tables_reclaimed=True)


def proc(run, label, *, replay=False):
    output = {}
    for name in ("limits", "status", "maps"):
        path = run.path / ("resource-" + label + "-" + name + ".txt")
        if replay:
            raw = path.read_bytes()
        else:
            raw = Path(f"/proc/{run.session.pid}/{name}").read_bytes()
            c.need(not path.exists(), "fresh complete actual proc observation")
            path.write_bytes(raw)
        output[name] = dict(file=path.name, bytes=len(raw), sha256=c.sha(raw))
    return output


def resource_case(run, rows, action, pure, *, replay=False):
    """An allocation after an in-place write must roll the entire transaction back."""
    row = selected(rows, "i64-scalar-05", action)
    created = run.call([n.creation(run.wire, row["original_recipe"]), n.alias(run.wire, run.wire.reference(1), 0)], label="oom-source-and-alias")
    root, alias_handle = (r["value"] for r in created)
    n.observe(run, [root, alias_handle], row["initial"], root=root, alias_handle=alias_handle, label="oom-literal-before")
    large = dict(dtype=2, shape=[2048, 2048], strides=[0, 0], offset=0, physical_hex=struct.pack("<q", 7).hex())
    big = run.call([n.creation(run.wire, large)], label="oom-valid-large-expanded-source")[0]["value"]
    memory = run.observer.Memory(run.owner("oom-all-live-rows-before-pressure")["bytes"])
    memory.population([root, alias_handle, big], [root, alias_handle, big])
    observations = {"before": proc(run, "before", replay=replay)}
    before_limits = (run.path / observations["before"]["limits"]["file"]).read_bytes()
    original = pure.limit_values(before_limits)
    limited = 24 << 20
    vm = pure.vm_size((run.path / observations["before"]["status"]["file"]).read_bytes(), run.session.pid)
    c.need(vm + (4 << 20) < limited and (original[0] == -1 or limited < original[0])
           and (original[1] == -1 or limited <= original[1]), "actual child has headroom for small requests under a strictly lower 24 MiB limit")
    if not replay:
        previous = resource.prlimit(run.session.pid, resource.RLIMIT_AS, (limited, original[1]))
        c.need(list(previous) == original, "lower only the exact observed child's real soft limit")
    observations["limited"] = proc(run, "limited", replay=replay)
    c.need(pure.limit_values((run.path / observations["limited"]["limits"]["file"]).read_bytes()) == [limited, original[1]],
           "actual 24 MiB pressure and original hard limit")
    run.call([(147, 1, 2, big)], label="oom-limited-readonly-baseline", readonly=True)
    # The identical two-command transaction shape must first succeed under
    # the same limit. This rejects frontend/transaction-clone OOM as evidence
    # for a failure in the later, deliberately larger output allocator.
    positive = run.call([n.command(root, action), (60022, 1, 1, root, root, 0, 0, 0)],
                       label="oom-same-pressure-small-two-command-positive-control")
    c.need(positive[0] == dict(opcode=60028, value=root, payload=b"")
           and positive[1]["opcode"] == 60022 and not positive[1]["payload"],
           "same two-command frontend and both operators really succeed under the unchanged limit")
    small = positive[1]["value"]
    c.need(small not in (root, alias_handle, big), "later small allocator returns a separate real Tensor")
    positive_query = run.call([(147, 1, 2, root), (147, 1, 3, root),
        (147, 1, 2, alias_handle), (147, 1, 3, alias_handle), (147, 1, 2, small), (147, 1, 3, small)],
        label="oom-positive-complete-query", readonly=True)
    positive_owner = run.owner("oom-positive-complete-owner")
    positive_memory = run.observer.Memory(positive_owner["bytes"])
    positive_population = positive_memory.population([root, alias_handle, big, small], [root, alias_handle, big, small])
    for index, handle in enumerate((root, alias_handle)):
        n.inspect(positive_memory, handle, row["events"][0]["after"], *positive_query[2 * index:2 * index + 2],
                  is_view=handle == alias_handle, base_handle=root if handle == alias_handle else 0)
    small_expected = dict(row["events"][0]["after"], physical_hex="".join(row["events"][0]["after"]["logical_words"]),
                          offset=0, version=0)
    n.inspect(positive_memory, small, small_expected, *positive_query[4:6], is_view=False, base_handle=0)
    observations["positive"] = proc(run, "positive", replay=replay)
    c.need(pure.limit_values((run.path / observations["positive"]["limits"]["file"]).read_bytes()) == [limited, original[1]],
           "full successful two-command control ran under the same actual 24 MiB soft limit")
    run.call([(147, 1, 5, small)], label="oom-positive-output-release")
    small_control = dict(status="PASS_SAME_PRESSURE_IDENTICAL_TWO_COMMAND_FRONTEND", output_handle=small,
        output_tensor=positive_population[small], complete_owner_sha256=c.sha(positive_owner["bytes"]),
        literal_inplace_event=1, version_after_inplace=1, soft_limit=limited,
        complete_all_four_tensor_population=True)
    # A valid 32 MiB output cannot fit the real 24 MiB address-space limit.
    # The first command is deliberately in-place; the second must undo it.
    commands = [n.command(root, action), (60022, 1, 1, big, big, 0, 0, 0)]
    run.call(commands, label="oom-allocator-after-mutation-full-rollback", error=3)
    observations["refused"] = proc(run, "refused", replay=replay)
    c.need(pure.limit_values((run.path / observations["refused"]["limits"]["file"]).read_bytes()) == [limited, original[1]],
           "allocation refusal occurred while actual pressure was active")
    result = run.call([n.command(root, action)], label="oom-small-inplace-recovery")
    c.need(result == [dict(opcode=60028, value=root, payload=b"")], "same-process smaller recovery is the identical in-place operator")
    observations["recovered"] = proc(run, "recovered", replay=replay)
    queried = run.call([(147, 1, 2, root), (147, 1, 3, root), (147, 1, 2, alias_handle), (147, 1, 3, alias_handle)],
                       label="oom-recovered-query", readonly=True)
    recovered = run.owner("oom-recovered-whole-owner")
    memory = run.observer.Memory(recovered["bytes"])
    memory.population([root, alias_handle, big], [root, alias_handle, big])
    for index, handle in enumerate((root, alias_handle)):
        n.inspect(memory, handle, row["events"][1]["after"], *queried[2 * index:2 * index + 2],
                  is_view=handle == alias_handle, base_handle=root if handle == alias_handle else 0)
    c.need(pure.limit_values((run.path / observations["recovered"]["limits"]["file"]).read_bytes()) == [limited, original[1]],
           "smaller recovery succeeded without relaxing the pressure")
    if not replay:
        c.need(list(resource.prlimit(run.session.pid, resource.RLIMIT_AS, tuple(original))) == [limited, original[1]],
               "restore the exact child's original soft/hard limits")
    observations["restored"] = proc(run, "restored", replay=replay)
    c.need(pure.limit_values((run.path / observations["restored"]["limits"]["file"]).read_bytes()) == original,
           "full original limits restored")
    for stage, files in observations.items():
        pure.vm_size((run.path / files["status"]["file"]).read_bytes(), run.session.pid)
        maps = (run.path / files["maps"]["file"]).read_bytes()
        c.need(maps and b"heptatorch" in maps, (stage, "actual complete native mappings"))
    run.call([(147, 1, 5, root), (147, 1, 5, alias_handle), (147, 1, 5, big)], label="oom-all-release")
    run.observer.Memory(run.owner("oom-all-empty")["bytes"]).population([], [])
    return dict(status="PASS_REAL_LATER_ALLOCATION_FAILURE_ROLLS_BACK_EARLIER_INPLACE_WRITE",
        action=action, source=root, alias=alias_handle, large_source=big, pid=run.session.pid,
        original_limit=original, restricted_soft_limit=limited, vm_size_before=vm,
        valid_later_output_bytes=2048 * 2048 * 8, actual_allocation_status=3,
        failed_request_sha256=c.sha(run.wire.packet(commands)), proc_observations=observations,
        same_pressure_two_command_positive_control=small_control,
        failure_occurs_in_later_allocator_not_inplace_allocation=True, actual_inplace_smaller_recovery_under_same_pressure=True,
        complete_transaction_Owner_rollback=True, all_eight_Owner_tables_reclaimed=True)


def allocator_domain(source):
    """Bind the large control to complete actual supported allocator bodies."""
    source = Path(source)
    lock_path = HERE / "allocator-inputs.json"
    lock = c.read(lock_path)
    c.need(lock["schema"] == "heptatorch.inplace-not.actual-allocator-source-domain.v1",
           "explicit complete allocator support proof")
    raw = source.read_bytes()
    c.need(c.sha(raw) == "a260dead4cf21196c1badbc7e080c33c835e5250692ad7256f9605d52d0b5d7d",
           "actual whole nine-cold candidate source, not an older assumed allocator")
    evidence = {}
    for name, row in lock["functions"].items():
        body = row["complete_body"].encode()
        c.need(len(body) == row["bytes"] and c.sha(body) == row["sha256"]
               and body.startswith(("fn " + name + "(").encode()) and body.endswith(b"\nend\n")
               and raw.count(body) == 1, (name, "complete exact body occurs in the actual candidate"))
        evidence[name] = {key: row[key] for key in ("bytes", "sha256", "upstream_path", "upstream_commit")}
    c.need('limit:u64 = const() {"value":16777216}' in lock["functions"]["rankn_i64_binary_count"]["complete_body"]
           and '"function":"rankn_i64_binary_count"' in lock["functions"]["rankn_minmax_common_tensor"]["complete_body"]
           and '"function":"rankn_make_descriptor"' in lock["functions"]["rankn_minmax_common_tensor"]["complete_body"],
           "complete minmax path uses the original 16M count guard and original real Storage constructor")
    c.need(2048 * 2048 <= 16777216 and 2048 * 2048 * 8 > 24 << 20,
           "large request lies in the real declared count domain and exceeds the separate test limit")
    return dict(status="PASS_COMPLETE_ACTUAL_ALLOCATOR_SOURCE_DOMAIN",
        actual_source=dict(path=str(source), **c.identity(source)),
        complete_allocator_lock=dict(path=str(lock_path), **c.identity(lock_path)),
        whole_functions=evidence, logical_shape=[2048, 2048], logical_count=4194304,
        original_count_limit=16777216, dtype=2, element_bytes=8, requested_output_bytes=33554432,
        runtime_allocation_not_executed_by_this_source_check=True,
        actual_status3_and_whole_transaction_rollback_still_required=True)
