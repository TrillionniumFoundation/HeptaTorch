"""Actual60025 retention and60026 coexistence; no Tensor result/gradient model."""
import ast
import importlib.util
import json
from pathlib import Path
import struct
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("retained_unary_engine_support", HERE / "support.py")
support = importlib.util.module_from_spec(spec)
spec.loader.exec_module(support)
s, owner, need = support.s, support.owner, support.need


def command(action, handle=0, second=0, third=0):
    return (60025, 1, action, handle, second, third, 0, 0)


def logical(handle):
    return (60026, 1, 1, handle, 0, 0, 0, 0)


def malformed(handle):
    return (60026, 2, 1, handle, 0, 0, 0, 0)


def acknowledge(replies):
    need(all(row["value"] == 1 and row["payload"] == b"" for row in replies),
         "literal complete successful mutation acknowledgements")


def query_words(reply):
    raw = reply["payload"]
    need(len(raw) % 8 == 0, "whole metadata words")
    return struct.unpack("<" + "Q"*(len(raw)//8), raw)


wire_original = ROOT / "tests/rankn_strided_autograd_v1/native.py"
wire_raw = wire_original.read_bytes()
wire_pin = json.loads((HERE / "source-lock.json").read_bytes())["fixed_sources"][str(wire_original.relative_to(ROOT))]
need(len(wire_raw) == wire_pin["bytes"] and support.sha(wire_raw) == wire_pin["sha256"],
     "complete original public-metadata comparison source")
wire_source = wire_raw.decode()
wire_node = next(node for node in ast.parse(wire_source).body if isinstance(node, ast.FunctionDef) and node.name == "check_wire")
wire_body = ast.get_source_segment(wire_source, wire_node)
wire_scope = dict(s=SimpleNamespace(need=need, query_words=query_words))
exec(compile(wire_body, str(HERE / "unchanged-original-check-wire.py"), "exec"), wire_scope)
check_wire = wire_scope["check_wire"]


def compare_tensor(value, expected, label):
    snapshot, identity = expected["snapshot"], expected["identity"]
    need(value["dtype"] == {"torch.float32": 0, "torch.bool": 1}[snapshot["dtype"]], (label, "actual dtype"))
    for key in ("shape", "strides", "offset", "numel", "width", "storage_bytes", "physical_hex", "logical_hex", "version", "is_view"):
        need(value[key] == snapshot[key], (label, "complete actual Tensor value", key))
    grad_fn = "CloneBackward0" if value.get("is_clone") else "AsStridedBackward0" if value["is_view"] else None
    flags = dict(requires_grad=value["requires_grad"], is_view=value["is_view"],
                 is_leaf=not value["requires_grad"] or grad_fn is None,
                 grad_fn=grad_fn if value["requires_grad"] else None, retains_grad=value["retains_grad"])
    need(all(identity[key] == flag for key, flag in flags.items()), (label, "every actual graph/retention identity"))


def observed_state(memory, leaf, target, owned, public, expected, label):
    tensors = memory.population(owned, public, include_gradients=True)
    answer = {}
    for name, token in (("leaf", leaf), ("target", target)):
        if token is None:
            need(expected[name] is None and expected[name + "_gradient"] is None, (label, "absent original target"))
            answer[name] = answer[name + "_gradient"] = None
            continue
        value = tensors[token]
        compare_tensor(value, expected[name], label + ":" + name)
        answer[name] = memory.snapshot(token, leaf, require_public=token in public)
        node = value["bound_gradient_node"]
        if not node:
            need(expected[name + "_gradient"] is None, (label, "actual nullable gradient", name))
            answer[name + "_gradient"] = None
        else:
            gradient = memory.node(node)[24]
            need(gradient in tensors and expected[name + "_gradient"] is not None, (label, "entire actual gradient row", name))
            compare_tensor(tensors[gradient], expected[name + "_gradient"], label + ":" + name + "-gradient")
            answer[name + "_gradient"] = memory.snapshot(gradient, leaf, require_public=gradient in public)
    roles = [name for name in answer if answer[name] is not None]
    for left in roles:
        for right in roles:
            for key in ("tensor_impl", "storage_impl"):
                need((answer[left]["identity"][key] == answer[right]["identity"][key])
                     == (expected[left]["identity"][key] == expected[right]["identity"][key]),
                     (label, "complete actual Tensor/Storage alias relationship", left, right, key))
    return answer, tensors


def observe(run, label, leaf, target, owned, public, expected):
    memory = owner.Memory(run.owner(label)["bytes"])
    state, tensors = observed_state(memory, leaf, target, owned, public, expected, label)
    return memory, state, tensors


def check_public(run, token, leaf, owned, public, label):
    memory = owner.Memory(run.owner(label + ":before")["bytes"])
    memory.population(owned, public, include_gradients=True)
    value = memory.snapshot(token, leaf, require_public=True)
    query, data = run.call([command(5, token), command(6, token)], label=label, readonly=True)
    check_wire(value, token, query, data)
    return value


def getter(run, target, leaf, owned, public, expected, label):
    memory = owner.Memory(run.owner(label + ":bound")["bytes"])
    values = memory.population(owned, public, include_gradients=True)
    node = values[target]["bound_gradient_node"]
    replies = run.call([command(3, target)], label=label + ":publish")
    need(len(replies) == 1 and replies[0]["payload"] == b"", "complete nullable retained gradient getter response")
    token = replies[0]["value"]
    need(token != 0 and node != 0 and expected is not None, "every actual backward yields its complete bound first-order gradient")
    memory = owner.Memory(run.owner(label + ":published")["bytes"])
    current = memory.population([*owned, token], [*public, token], include_gradients=True)
    need(current[token]["node"] == node and current[token]["gradient_references"] == 1,
         "public gradient is the same actual privately retained descriptor")
    compare_tensor(current[token], expected, label + ":actual-values")
    published = check_public(run, token, leaf, [*owned, token], [*public, token], label + ":query-values")
    run.call([command(7, token)], label=label + ":drop-public")
    run.call([command(5, token)], label=label + ":stale-public-query", error=1)
    after = owner.Memory(run.owner(label + ":still-private")["bytes"])
    after_values = after.population(owned, public, include_gradients=True)
    need(token in after_values and after_values[token]["public_count"] == 0 and after_values[token]["node"] == node,
         "private gradient remains after its public capability is dropped")
    return dict(token=token, actual=published, complete_private_gradient_preserved=True, stale_refusals=1)


def execute(run, sample, actual, index):
    """The same complete implementation is replayed on recorded wire/Owner bytes."""
    label = sample["id"]
    need(actual["id"] == label and actual["input_sha256"] == support.cases.digest(sample), "exact actual focused recipe")
    leaf_rows = run.call([s.create(run.wire, sample["leaf"]),
                         (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=label + ":factory")
    leaf = leaf_rows[0]["value"]
    memory = owner.Memory(run.owner(label + ":factory-owner")["bytes"])
    memory.population([leaf], [leaf])
    s.observed_tensor(memory, leaf, actual["factory"]["snapshot"], leaf_rows[1], leaf_rows[2], is_view=False, base_handle=0)
    run.call([(202, 1, 1, leaf)], label=label + ":requires-grad")
    seeds = [row["value"] for row in run.call([s.create(run.wire, recipe) for recipe in sample["seeds"]], label=label + ":seeds")]
    owned, public = [leaf, *seeds], [leaf, *seeds]
    memory, initial, values = observe(run, label + ":initial", leaf, None, owned, public, actual["initial"])
    seed_witnesses = {}
    for seed, expected in zip(seeds, actual["seeds_before"]):
        compare_tensor(values[seed], expected, label + ":literal-seed")
        seed_witnesses[seed] = values[seed]
    need(len({values[token]["storage"] for token in owned}) == len(owned)
         and len({values[token]["version_handle"] for token in owned}) == len(owned),
         "all independent literal factory inputs have distinct complete Storage and Version owners")
    if sample["kind"] == "view":
        geometry = sample["view"]
        words = [0, len(geometry["shape"]), geometry["offset"], geometry["storage_elements"], *geometry["shape"], *geometry["strides"]]
        payload = struct.pack("<" + "Q"*len(words), *words)
        create = command(1, leaf, run.wire.Payload(payload), len(payload))
    else:
        create = (60020, 1, 1, leaf, sample["clone_mode"], 0, 0, 0)
    run.call([create, malformed(leaf)], label=label + ":construct-prefix-rollback", error=7)
    rows = run.call([create, command(5, run.wire.reference(1)), command(6, run.wire.reference(1))], label=label + ":construct")
    target = rows[0]["value"]
    need(target not in owned, "fresh target Tensor handle")
    owned.append(target)
    public.append(target)
    memory, constructed, values = observe(run, label + ":constructed", leaf, target, owned, public, actual["constructed"])
    check_wire(constructed["target"], target, rows[1], rows[2])
    query = run.call([command(9, leaf), command(9, target)], label=label + ":initial-retains-query", readonly=True)
    need([row["value"] for row in query] == [0, 0] and all(row["payload"] == b"" for row in query), "actual initial leaf/nonleaf retention flags")
    run.call([(60025, 2, 9, target, 0, 0, 0, 0)], label=label + ":retained-version-refusal", error=7)
    outputs, logical_results, retention_results, backward_results = [], [], [], []

    def logical_step(position):
        expected = actual["results"][position]
        step = label + ":logical-" + expected["action"]
        before_memory, before, before_values = observe(run, step + ":before", leaf, target, owned, public, expected["before"])
        rows = run.call([logical(target), (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=step + ":execute")
        token = rows[0]["value"]
        need(token not in owned, "each actual logical_not output is a fresh handle")
        owned.append(token)
        public.append(token)
        outputs.append(token)
        after_memory, after, after_values = observe(run, step + ":after", leaf, target, owned, public, expected["after"])
        value = s.observed_tensor(after_memory, token, expected["output"]["snapshot"], rows[1], rows[2], is_view=False, base_handle=0)
        compare_tensor(value, expected["output"], step + ":actual-bool")
        need(all(after_values[h] == old for h, old in before_values.items()) and before == after,
             "every retained source, prior output, seed and private-gradient physical row remains byte-identical")
        need(all(value["storage"] != old["storage"] and value["version_handle"] != old["version_handle"] for old in before_values.values()),
             "Bool result owns independent actual Storage and Version")
        run.call([(173, 1, 3, target, 0, 0, 0, 0)], label=step + ":old-classification-refusal", error=7)
        logical_results.append(dict(action=expected["action"], before=before, after=after, output=value,
                                    complete_source_and_gradient_bytes_unchanged=True, old_F32_AD_refusal=7))

    logical_step(0)
    for event in actual["retention"]:
        token = leaf if event["target"] == "leaf" else target
        step = label + ":retain-" + event["target"] + "-" + str(event["repetition"])
        before_memory, before, unused = observe(run, step + ":before", leaf, target, owned, public, event["before"])
        run.call([command(8, token), malformed(target)], label=step + ":prefix-rollback", error=7)
        acknowledge(run.call([command(8, token)], label=step + ":enable"))
        query = run.call([command(9, token)], label=step + ":query", readonly=True)[0]
        need(query["value"] == int(event["retains_grad"]) and query["payload"] == b"", "actual retain_grad query equals complete Tensor row flag")
        after_memory, after, unused = observe(run, step + ":after", leaf, target, owned, public, event["after"])
        retention_results.append(dict(target=event["target"], repetition=event["repetition"], before=before, after=after, retains_grad=bool(query["value"])))
    logical_step(1)
    for position, (seed, event) in enumerate(zip(seeds, actual["backwards"])):
        step = label + ":backward-" + str(position)
        before_memory, before, unused = observe(run, step + ":before", leaf, target, owned, public, event["before"])
        request = command(2, target, seed, int(sample["retain_graph"][position]))
        run.call([request, malformed(target)], label=step + ":prefix-rollback", error=7)
        acknowledge(run.call([request], label=step + ":execute"))
        after_memory, after, unused = observe(run, step + ":after", leaf, target, owned, public, event["after"])
        getters = [getter(run, leaf, leaf, owned, public, event["after"]["leaf_gradient"], step + ":leaf-gradient"),
                   getter(run, target, leaf, owned, public, event["after"]["target_gradient"], step + ":target-gradient")]
        backward_results.append(dict(index=position, before=before, after=after, gradients=getters))
        logical_step(position + 2)
    clear = actual["clear"]
    before_memory, clear_before, unused = observe(run, label + ":clear-before", leaf, target, owned, public, clear["before"])
    clear_requests = [command(4, leaf), command(4, target)]
    run.call([*clear_requests, malformed(target)], label=label + ":clear-prefix-rollback", error=7)
    acknowledge(run.call(clear_requests, label=label + ":clear"))
    after_memory, clear_after, unused = observe(run, label + ":clear-after", leaf, target, owned, public, clear["after"])
    logical_step(4)
    memory, final, final_values = observe(run, label + ":final", leaf, target, owned, public, actual["final"])
    need(all(final_values[seed] == seed_witnesses[seed] for seed in seeds), "all complete seed bytes and physical identities unchanged")
    first, second = (leaf, target) if (index//2) % 2 == 0 else (target, leaf)
    run.call([command(7, first)], label=label + ":drop-first")
    public.remove(first)
    if first == target:
        owned.remove(target)
    owner.Memory(run.owner(label + ":first-drop-owner")["bytes"]).population(owned, public, include_gradients=True)
    check_public(run, second, leaf, owned, public, label + ":surviving-graph-query")
    run.call([logical(first)], label=label + ":stale-first-logical", error=1)
    run.call([command(9, first)], label=label + ":stale-first-retain-query", error=1)
    run.call([command(7, second)], label=label + ":drop-second")
    owned = [token for token in owned if token not in (leaf, target)]
    public = [token for token in public if token not in (leaf, target)]
    memory = owner.Memory(run.owner(label + ":bools-survive-graph")["bytes"])
    memory.population(owned, public, include_gradients=True)
    replies = run.call([request for token in outputs for request in ((147, 1, 2, token), (147, 1, 3, token))],
                       label=label + ":read-bools-after-graph", readonly=True)
    for number, (token, expected) in enumerate(zip(outputs, actual["outputs_after_inputs_release"])):
        value = s.observed_tensor(memory, token, expected["snapshot"], replies[2*number], replies[2*number+1], is_view=False, base_handle=0)
        compare_tensor(value, expected, label + ":surviving-bool")
    run.call([(147, 1, 5, token) for token in owned], label=label + ":release-seeds-and-bools")
    owner.Memory(run.owner(label + ":complete-reclamation")["bytes"]).population([], [])
    run.call([command(5, second)], label=label + ":final-stale-retained", error=1)
    run.call([logical(second)], label=label + ":final-stale-logical", error=1)
    return dict(id=label, status="PASS", initial=initial, constructed=constructed,
                logical_results=logical_results, retention=retention_results, backwards=backward_results,
                clear=dict(before=clear_before, after=clear_after), final=final,
                logical_calls=5, retention_calls=4, backward_calls=2, gradient_getters=4,
                complete_prefix_rollbacks=8, old_F32_AD_refusals=5, malformed_retained_refusals=1,
                stale_capability_refusals=8, source_release_order="leaf-first" if first == leaf else "target-first",
                all_owners_reclaimed=True, actual_Torch_values_and_gradients_compared=True,
                complete_F32_and_Bool_decoders_and_unmodified_population_used=True,
                end_frame=run.session.frames)
