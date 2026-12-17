"""All original48 graphs, mutations, backward results and release checks over full Owner bytes."""
import hashlib
import struct
import binding
import model
import reference

UNKNOWN = ((1 << 64) - 1, 0, 0, 0, 0, 0, 0, 0)


def refusal(n, request, status, label, mappings=False):
    old_maps=n.s.maps() if mappings else None
    actual,records,before,after=n.issue(request)
    n.check(label+" status",actual,status)
    n.check(label+" empty response list",records,[])
    n.check(label+" complete Owner rollback",after,before)
    if mappings: n.check(label+" complete maps rollback",n.s.maps(),old_maps)
    return dict(label=label,status=actual,request_bytes=len(request),
        request_sha256=hashlib.sha256(request).hexdigest(),complete_owner_rollback=True,
        complete_mapping_rollback=mappings)


def factory(wire, snapshot):
    raw = bytes.fromhex(snapshot["physical_hex"])
    dtype = next(k for k in model.DTYPE if model.DTYPE[k] == snapshot["dtype"])
    words = [dtype, len(snapshot["shape"]), snapshot["offset"], len(raw) // model.WIDTH[dtype],
             *snapshot["shape"], *snapshot["strides"]]
    geometry = struct.pack("<" + "Q" * len(words), *words)
    return (147, 1, 1, wire.Payload(geometry), len(geometry), wire.Payload(raw), len(raw), 0)


def public(n, token, expected, label):
    actual, node = n.tensor(token)
    s, p = expected["snapshot"], expected["properties"]
    wanted = dict(dtype=s["dtype"], element_size=s["element_bytes"], shape=s["shape"], strides=s["strides"],
        numel=s["numel"], storage_bytes=len(bytes.fromhex(s["physical_hex"])), storage_offset=s["offset"],
        version=s["version"], requires_grad=s["requires_grad"], is_leaf=p["is_leaf"],
        is_view=False, history_present=s["grad_fn"] is not None, retains_grad=p["retains_grad"],
        logical=bytes.fromhex("".join(s["logical_words"])), storage=bytes.fromhex(s["physical_hex"]))
    # Native literal factories and detach19 have no native view edge. The old
    # Torch capture did not observe _is_view; no extra Torch view qualification
    # is inferred from this complete native descriptor invariant.
    n.check("whole actual public value and complete native metadata " + label, actual, wanted)
    return node


def state_value(state, name):
    return model.value(state[name], state[name + "_identity"], state[name + "_properties"])


def execute(n, native, sample, row):
    original, _ = reference.model_module()
    original.check_row(row, sample)
    generator, rng = n.begin()
    state = model.Model(n.s.owner()["bytes"], native.Memory)
    controls, events, tokens, aliases, graphs, constants = [], [], {}, {}, {}, []

    def check(label):
        return state.observe(n, label)

    def prefix(commands, label, observe=True):
        controls.append(refusal(n, n.wire.packet([*commands, UNKNOWN]), 4, label + " complete prefix", True))
        if observe:
            check(label + " rollback")

    def create(name, expected, requires=False):
        commands = [factory(n.wire, expected["snapshot"])]
        if requires:
            commands.append((202, 1, 1, n.wire.reference(1), 0, 0, 0, 0))
        prefix(commands, name + " factory/grad")
        status, records, _, after = n.issue(n.wire.packet(commands))
        n.check("complete actual literal factory", status, 0)
        n.check("all original factory records", [r["opcode"] for r in records], [147] + ([202] if requires else []))
        token = records[0]["value"]
        tokens[name] = token
        state.register(after["bytes"], name, expected, token=token)
        if requires:
            state.bind(name, None)
        public(n, token, expected, name)
        check("created " + name)
        return token

    def drop(name, label):
        token = tokens[name]
        prefix([(41, token)], label)
        n.one(41, token)
        state.drop(name)
        check(label + " reclaimed or privately retained")
        controls.append(refusal(n, n.wire.packet([(96, token, 0)]), 1, label + " stale public capability"))

    initial = row["initial"]
    leaf = create("leaf", state_value(initial, "leaf"), True)
    aliases["leaf"] = "leaf"
    mode = sample["mode"]
    if mode == "nonleaf-neg":
        prefix([(3, 6, leaf)], "nonleaf NegBackward construction")
        token = n.one(3, 6, leaf)["value"]
        prefix([(93, token)], "nonleaf retain_grad", observe=False)
        n.one(93, token)
        n.check("actual retained nonleaf flag", n.one(94, token)["value"], 1)
        tokens["value"] = token
        state.register(n.s.owner()["bytes"], "value", state_value(initial, "value"), token=token, operation=6, parents=("leaf",))
        state.bind("value", None)
        aliases["value"] = aliases["subject"] = "value"
        check("whole retained NegBackward graph")
    elif mode == "detached-leaf":
        prefix([(19, leaf)], "value detach")
        record = n.one(19, leaf)
        n.check("detach result empty payload", record["payload"], b"")
        tokens["value"] = record["value"]
        state.register(n.s.owner()["bytes"], "value", state_value(initial, "value"), token=record["value"], detached_from="leaf")
        aliases["value"], aliases["subject"] = "value", "leaf"
        check("value detach full84 and shared resources")
    else:
        aliases["value"] = aliases["subject"] = "leaf"
    value_name, subject_name = aliases["value"], aliases["subject"]
    prefix([(19, tokens[value_name])], "surviving alias detach")
    record = n.one(19, tokens[value_name])
    n.check("alias response has no payload", record["payload"], b"")
    tokens["alias"] = record["value"]
    state.register(n.s.owner()["bytes"], "alias", state_value(initial, "alias"), token=record["value"], detached_from=value_name)
    aliases["alias"] = "alias"
    check("alias complete shared resource contract")
    create("seed", state_value(initial, "seed"))
    aliases["seed"] = "seed"

    def compare_state(actual, label, update=False):
        seen = {}
        for role in original.NAMES:
            name = aliases[role]
            expected = state_value(actual, role)
            if name in seen:
                n.check("all same-Tensor role fields " + label, expected, seen[name])
            seen[name] = expected
            if update:
                state.update(name, expected)
            else:
                n.check("entire original role observation " + label + "/" + role, state.known[name]["expected"], expected)
            public(n, tokens[name], expected, label + "/" + role)
        for role in ("leaf", "subject"):
            owner = aliases[role]
            expected = actual[role + "_gradient"]
            gradient = state.bindings.get(owner)
            if expected is None:
                n.check("complete absent gradient " + label + "/" + role, gradient, None)
            else:
                binding.need(gradient is not None, "actual gradient relation exists")
                wanted = model.value(expected["snapshot"], expected["identity"])
                n.check("whole original gradient observation " + label + "/" + role, state.known[gradient]["expected"], wanted)
        check(label)

    compare_state(initial, "complete initial original state")
    for stage, phase in enumerate(("before", "after-first", "after-second")):
        for offset, kind in enumerate(("constant", "saved")):
            event = row["graph_events"][2 * stage + offset]
            label = phase + "-" + kind
            n.check("complete graph event order", event["label"], label)
            compare_state(event["before"], label + " before")
            if kind == "constant":
                word = original.word(sample["dtype"], event["coefficient"])
                snapshot = dict(dtype=model.DTYPE[sample["dtype"]], element_bytes=model.WIDTH[sample["dtype"]],
                    shape=[], strides=[], offset=0, numel=1, logical_words=[word], physical_hex=word,
                    version=0, requires_grad=False, grad_fn=None)
                expected = dict(snapshot=snapshot, identity=None,
                    properties=dict(is_leaf=True, retains_grad=False, requires_grad=False, grad_fn=None),
                    properties_observed_by_original_capture=False, literal_protocol_auxiliary=True)
                constant = "constant-" + phase
                create(constant, expected)
                constants.append(constant)
                command = (2, 3, tokens[subject_name], tokens[constant], 0, 0, 0, 0)
                operation, parents, saved = 3, (subject_name, constant), constant
            else:
                command = (3, 16, tokens[subject_name], 0, 0, 0, 0, 0)
                operation, parents, saved = 51, (subject_name,), subject_name
            prefix([command], label + " allocated forward")
            token = n.one(*command)["value"]
            expected = model.value(event["target"], event["target_identity"], event["target_properties"])
            tokens[label] = graphs[label] = token
            state.register(n.s.owner()["bytes"], label, expected, token=token, operation=operation, parents=parents, save_parent=saved)
            public(n, token, expected, label + " whole graph result")
            compare_state(event["after"], label + " after")
            events.append(dict(kind="graph", label=label, operation=operation, complete_actual_reference=True))
        if stage < 2:
            event = row["mutations"][stage]
            compare_state(event["before"], phase + " mutation before")
            command = (60028, 1, 1, tokens[value_name], 0, 0, 0, 0)
            prefix([command], phase + " logical_not_")
            status, records, before, after = n.issue(n.wire.packet([command]))
            n.check("actual original inplace success", status, 0)
            n.check("exact same canonical public handle and empty payload", records,
                    [dict(opcode=60028, value=tokens[value_name], payload=b"")])
            memory = native.Memory(before["bytes"])
            node = model.indexed(memory, state.known[value_name]["index"])
            storage = memory.row(2, node[27])
            wanted = bytearray(before["bytes"])
            physical = bytes.fromhex(event["after"]["value"]["physical_hex"])
            n.check("same complete physical Storage size", len(physical), storage[3])
            n.check("same actual Owner length/live on committed trial", {k: before[k] for k in ("length", "live")}, {k: after[k] for k in ("length", "live")})
            binding.need(before["pointer"] > 0 and after["pointer"] > 0,
                         "both real committed Owner endpoint addresses recorded")
            start = memory.start + storage[2]
            wanted[start:start + storage[3]] = physical
            at = 139264 + 128 + (2 * memory.slots + (node[28] & 0xffffff) - 1) * 64 + 16
            struct.pack_into("<Q", wanted, at, event["after"]["value"]["version"])
            n.check("whole Owner unchanged except exact actual backing and single Version word", after["bytes"], bytes(wanted))
            compare_state(event["after"], phase + " mutation after", update=True)
            n.check("entire inplace returned value", state.known[value_name]["expected"]["snapshot"], event["result"])
            n.check("entire original return identity", state.known[value_name]["expected"]["identity"], event["result_identity"])
            events.append(dict(kind="mutation", iteration=stage + 1, complete_whole_Owner_mutation_predicate=True,
                               original_owner_pointer_before=before["pointer"],
                               original_owner_pointer_after=after["pointer"],
                               original_grad_enabled_during_call=event["grad_enabled_during_call"]))

    owners = list(dict.fromkeys(("leaf", subject_name)))
    def synchronize(event, index):
        raw = n.s.owner()["bytes"]
        memory = native.Memory(raw)
        for owner in owners:
            role = "leaf" if owner == "leaf" else "subject"
            observed = event["after"][role + "_gradient"]
            node = model.indexed(memory, state.known[owner]["index"])
            if observed is None:
                n.check("all absent private gradient fields " + owner, [node[45], node[48], node[49]], [0, 0, 0])
                state.bind(owner, None)
                continue
            expected = model.value(observed["snapshot"], observed["identity"])
            previous = state.bindings.get(owner)
            if previous is not None and state.known[previous]["expected"]["identity"] == expected["identity"]:
                item = state.known[previous]
                n.check("complete same accumulated native Tensor identity " + owner, [node[48], node[49]], [item["index"], item["incarnation"]])
                name = previous
                state.update(name, expected)
            else:
                name = owner + "-gradient-event%d" % index
                state.register(raw, name, expected, index=node[48])
                n.check("entire private gradient incarnation", node[49], state.known[name]["incarnation"])
            state.bind(owner, name)
        check("every private gradient before publication event%d" % index)
        for owner in owners:
            name = state.bindings.get(owner)
            if name is None:
                n.check("no public gradient when reference is absent", n.one(91, tokens[owner])["value"], 0)
                continue
            prefix([(91, tokens[owner])], "private gradient publication")
            token = n.one(91, tokens[owner])["value"]
            state.publish(name, token)
            tokens[name] = token
            public(n, token, state.known[name]["expected"], "entire published gradient")
            check("full public gradient event%d" % index)
            drop(name, "temporary public gradient; original private binding remains")

    for index, event in enumerate(row["backwards"]):
        label = event["label"]
        n.check("every original backward in order", label, original.LABELS[index])
        if index != 7:
            commands = [(92, tokens[owner], 0) for owner in owners]
            prefix(commands, label + " complete clear")
            status, records, _, _ = n.issue(n.wire.packet(commands))
            n.check("all actual gradient clear commands", status, 0)
            n.check("all clear records", [r["opcode"] for r in records], [92] * len(owners))
            for owner in owners:
                state.bind(owner, None)
            check(label + " all gradients cleared")
        compare_state(event["before"], label + " before backward")
        name = subject_name if index >= 6 else label
        token = tokens[name]
        public(n, token, state.known[name]["expected"], label + " target before")
        n.check("entire actual target snapshot", state.known[name]["expected"]["snapshot"], event["target_before"])
        n.check("entire actual target identity", state.known[name]["expected"]["identity"], event["target_identity_before"])
        command = (57, token, tokens["seed"], 1)
        if event["status"] == "error":
            controls.append(refusal(n, n.wire.packet([command]), 6, label + " genuine Saved-version mismatch", True))
            check(label + " entire error rollback")
        else:
            prefix([command], label + " backward allocated prefix")
            n.one(*command)
            state.after_backward(name)
        synchronize(event, index)
        compare_state(event["after"], label + " after backward")
        n.check("entire retained target data after backward", state.known[name]["expected"]["snapshot"], event["target_after"])
        n.check("entire retained target identity after backward", state.known[name]["expected"]["identity"], event["target_identity_after"])
        events.append(dict(kind="backward", label=label, reference_status=event["status"], native_status=6 if event["status"] == "error" else 0,
            complete_error_type=event.get("error_type"), complete_error_message=event.get("message"), retain_graph=True))

    compare_state(row["final"], "entire final original state")
    n.check("entire alias before parent release", state.known["alias"]["expected"]["snapshot"], row["alias_before_parent_release"])
    n.check("all four alias identities before release", state.known["alias"]["expected"]["identity"], row["alias_identity_before_release"])
    for name in reversed(list(graphs)):
        drop(name, "final graph release " + name)
    for name in constants:
        drop(name, "final held literal constant release " + name)
    for name in list(dict.fromkeys(("seed", value_name, "leaf"))):
        drop(name, "final source release " + name)
    public(n, tokens["alias"], state.known["alias"]["expected"], "alias after all parents and gradients released")
    n.check("complete alias survives every parent release", state.known["alias"]["expected"]["snapshot"], row["alias_after_parent_release"])
    n.check("all four alias identities survive", state.known["alias"]["expected"]["identity"], row["alias_identity_after_release"])
    check("only detached alias survives original lifetime")
    drop("alias", "final detached alias")
    n.check("whole unchanged original generator", n.one(63, generator)["payload"], rng)
    n.end(generator, rng)
    final = state.finish(n)
    n.check("all six graph plus two mutation plus eight backward events", len(events), 16)
    n.check("both original genuine Saved-version refusals", sum(c["status"] == 6 for c in controls), 2)
    return dict(id=sample["id"], status="PASS_COMPLETE_ORIGINAL_AD48_CASE", events=events,
        actual_graph_constructions=6, actual_inplace_calls=2, actual_backward_calls=8, genuine_Saved_errors=2,
        controls=controls, complete_owner_contract=final, checks=n.checks,
        expected_numerical_values_copied_from_actual_reference=True,
        all_original_observed_fields_retained=True, unobserved_Torch_view_metadata_not_claimed=True,
        right_constant_early_drop_not_claimed=True)
