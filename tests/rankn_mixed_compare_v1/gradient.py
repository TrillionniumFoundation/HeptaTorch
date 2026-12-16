"""Actual comparisons of retained F32 leaves, views and independent clones."""
import copy
import hashlib
import inspect
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent


def load(path, name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


n = load(HERE / "native.py", "mixed_compare_gradient_native")
observer = load(HERE / "observer.py", "mixed_compare_gradient_union")
s, cases = n.s, n.cases
SUPPORT_SHA256 = "5532413f1e3121e76a9786c2fdbab23385b9e4d98c3e924bf1738deb48c8b98c"
s.need(s.sha(Path(s.__file__).read_bytes()) == SUPPORT_SHA256, "complete original metadata reader source")
original = inspect.getsource(s.observed_tensor)
before = "0, 0, int(is_view), base_handle, tensor[\"geometry_hold\"]"
after = "0, int(tensor[\"requires_grad\"]), int(is_view), base_handle, tensor[\"geometry_hold\"]"
s.need(original.count(before) == 1 and after not in original, "one public requires_grad metadata specialization")
derived = original.replace(before, after)
s.need(derived.replace(after, before) == original, "complete original metadata/bytes predicate inverse")
namespace = dict(need=s.need, DTYPE=s.DTYPE, struct=struct)
exec(compile(derived, str(HERE / "derived-observed-tensor.py"), "exec"), namespace)
observed_tensor = namespace["observed_tensor"]
DERIVATION = dict(original_support_sha256=SUPPORT_SHA256,
    original_function_sha256=hashlib.sha256(original.encode()).hexdigest(),
    derived_function_sha256=hashlib.sha256(derived.encode()).hexdigest(),
    complete_original_function_inverse=True, only_change="public requires_grad word equals actual fully decoded descriptor")


def view_command(wire, handle, geometry):
    words = [0, len(geometry["shape"]), geometry["offset"], geometry["storage_elements"],
             *geometry["shape"], *geometry["strides"]]
    raw = struct.pack("<" + "Q" * len(words), *words)
    return (60016, 1, 1, handle, wire.Payload(raw), len(raw), 0, 0)


def checked_input(memory, handle, state, query, read):
    identity = state["identity"]
    tensor = memory.tensor(handle)
    observed_tensor(memory, handle, state["snapshot"], query, read,
                    is_view=identity["is_view"], base_handle=tensor["base_handle"])
    s.need(tensor["requires_grad"] is identity["requires_grad"], "literal actual input requires_grad")
    if identity["requires_grad"]:
        s.need(tensor["dtype"] == 0 and tensor["bound_gradient_node"] == 0
               and tensor["gradient_references"] == 0, "unmodified F32 graph without an invented gradient")
        expected_grad_fn = "CloneBackward0" if tensor["is_copy"] else "AsStridedBackward0" if tensor["is_view"] else None
        s.need(identity["grad_fn"] == expected_grad_fn and identity["is_leaf"] is (expected_grad_fn is None),
               "literal actual leaf/view/clone graph kind")
    return tensor


def execute(run, sample, reference, number):
    name, config = sample["id"], sample["gradient"]
    s.need(reference["gradient_input"] and reference["input_gradients_unchanged"], "complete actual gradient-input observation")
    owned, public, sources, source_tensors, inline = [], [], [], [], {}
    memory = lambda raw: observer.Memory(raw, inline)
    gradient_leaf = None
    for index, recipe in enumerate(sample["tensors"]):
        if index and sample.get("same_input"):
            s.need(config["position"] == 0 and recipe == sample["tensors"][0], "exact same retained gradient source")
            sources.append(sources[0]); source_tensors.append(source_tensors[0])
            continue
        label = name + f"/input{index}"
        replies = run.call([s.create(run.wire, recipe), (147, 1, 2, run.wire.reference(1)),
                            (147, 1, 3, run.wire.reference(1))], label=label + "/create")
        root = source = replies[0]["value"]
        raw = run.owner(label + "/factory")["bytes"]
        plain = run.observer.Memory(raw)
        factory = s.observed_tensor(plain, root, cases.snapshot(recipe), replies[1], replies[2], is_view=False, base_handle=0)
        owned.append(root); public.append(root)
        if index == config["position"]:
            gradient_leaf = root
            expected = copy.deepcopy(observer.source_witness(plain, root))
            words = list(expected["node"]); words[4] = 1; expected["node"] = tuple(words)
            run.call([(202, 1, 1, root)], label=label + "/requires-grad")
            raw = run.owner(label + "/gradient-leaf")["bytes"]
            s.need(observer.source_witness(observer.Memory(raw), root) == expected,
                   "only the declared complete factory leaf requires_grad word changed")
            if len(recipe["shape"]) <= 4:
                inline[root] = dict(witness=expected, tensor=factory)
            current = memory(raw); current.population(owned, public)
            replies = run.call([(147, 1, 2, root), (147, 1, 3, root)], label=label + "/read-leaf", readonly=True)
            checked_input(current, root, reference["gradient_states"]["leaf"], *replies)
            ancestors = []
            if "view" in config["mode"]:
                geometry = dict(config["view"], storage_elements=factory["storage_bytes"] // factory["width"])
                replies = run.call([view_command(run.wire, root, geometry),
                    (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=label + "/view")
                source = replies[0]["value"]
                owned.append(source); public.append(source); ancestors.append(root)
                current = memory(run.owner(label + "/view-owner")["bytes"])
                current.population(owned, public)
                checked_input(current, source, reference["gradient_states"]["view"], replies[1], replies[2])
            if "clone" in config["mode"]:
                parent = source
                replies = run.call([(60020, 1, 1, parent, 0, 0, 0, 0),
                    (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=label + "/clone")
                source = replies[0]["value"]
                owned.append(source); public.append(source); ancestors.append(parent)
                current = memory(run.owner(label + "/clone-owner")["bytes"])
                current.population(owned, public)
                checked_input(current, source, reference["gradient_states"]["source"], replies[1], replies[2])
            if ancestors:
                s.need(len(set(ancestors)) == len(ancestors), "distinct retained graph ancestors")
                run.call([(147, 1, 5, handle) for handle in reversed(ancestors)], label=label + "/hide-graph-parents")
                public = [handle for handle in public if handle not in ancestors]
        current = memory(run.owner(label + "/ready")["bytes"])
        current.population(owned, public)
        replies = run.call([(147, 1, 2, source), (147, 1, 3, source)], label=label + "/read-source", readonly=True)
        observed = checked_input(current, source,
            dict(snapshot=reference["sources"][index], identity=reference["source_identities"][index]), *replies)
        sources.append(source); source_tensors.append(observed)
    current = memory(run.owner(name + "/both-inputs")["bytes"])
    current.population(owned, public)
    witnesses = {handle: observer.source_witness(current, handle) for handle in owned}
    outputs, output_tensors, successes = [], [], []
    for index, entry in enumerate(reference["results"]):
        s.need(entry["status"] == "success", "every declared gradient-input comparison succeeds")
        label = name + f"/query{index}"
        replies = run.call([n.operation(*sources, entry["action"]), (147, 1, 2, run.wire.reference(1)),
                            (147, 1, 3, run.wire.reference(1))], label=label)
        handle = replies[0]["value"]
        s.need(replies[0]["opcode"] == 60023 and replies[0]["payload"] == b""
               and handle not in [*owned, *outputs], "fresh independent comparison handle")
        after = memory(run.owner(label + "/owner")["bytes"])
        result = s.observed_tensor(after, handle, entry["snapshot"], replies[1], replies[2], is_view=False, base_handle=0)
        others = [*source_tensors, *output_tensors]
        s.need(result["dtype"] == 1 and not result["requires_grad"] and not result["is_copy"]
               and result["graph_parent_node"] == result["graph_references"] == result["gradient_references"] == 0
               and all(result["storage"] != other["storage"] for other in others)
               and all(result["version_handle"] != other["version_handle"] for other in others),
               "fresh Bool Storage and Version without any graph or gradient edge")
        for previous in [*owned, *outputs]:
            s.need(observer.source_witness(after, previous) == observer.source_witness(current, previous),
                   "all input leaves, hidden graph parents, views, clones and prior Bool outputs remain byte-identical")
        outputs.append(handle); output_tensors.append(result); successes.append(entry)
        after.population([*owned, *outputs], [*public, *outputs]); current = after
    output_first_calls = 0
    if sample.get("same_input"):
        for entry in successes:
            label = name + f"/output-first{entry['action']}"
            replies = run.call([n.operation(*sources, entry["action"]), (147, 1, 2, run.wire.reference(1)),
                (147, 1, 3, run.wire.reference(1))], label=label)
            handle = replies[0]["value"]
            after = memory(run.owner(label + "/live")["bytes"])
            s.observed_tensor(after, handle, entry["snapshot"], replies[1], replies[2], is_view=False, base_handle=0)
            after.population([*owned, *outputs, handle], [*public, *outputs, handle])
            run.call([(147, 1, 5, handle)], label=label + "/drop-bool-first")
            after = memory(run.owner(label + "/dropped")["bytes"])
            after.population([*owned, *outputs], [*public, *outputs])
            for previous in [*owned, *outputs]:
                s.need(observer.source_witness(after, previous) == observer.source_witness(current, previous),
                       "dropping Bool output preserves every original graph, gradient, Version and Storage word")
            current = after; output_first_calls += 1
    for handle, witness in witnesses.items():
        s.need(observer.source_witness(current, handle) == witness, "complete original graph source witness unchanged")
    run.call([(147, 1, 5, handle) for handle in public], label=name + "/release-inputs")
    after = memory(run.owner(name + "/outputs-survive")["bytes"])
    after.population(outputs, outputs)
    replies = run.call([command for handle in outputs for command in ((147, 1, 2, handle), (147, 1, 3, handle))],
                       label=name + "/read-survivors", readonly=True)
    for index, (handle, entry) in enumerate(zip(outputs, successes)):
        s.observed_tensor(after, handle, entry["snapshot"], replies[2 * index], replies[2 * index + 1], is_view=False, base_handle=0)
    run.call([n.operation(*sources, 1)], label=name + "/stale-input", error=1)
    run.call([(147, 1, 5, handle) for handle in outputs], label=name + "/release-results")
    memory(run.owner(name + "/reclaimed")["bytes"]).population([], [])
    common = s.DTYPE[reference["common_dtype"]]
    return dict(index=number, id=name, input_sha256=cases.digest(sample), calls=len(reference["results"]),
        success_calls=len(outputs), error_calls=0, compared_elements=sum(row["snapshot"]["numel"] for row in successes),
        retained_views=int("view" in config["mode"]), same_input=bool(sample.get("same_input")),
        conversion_candidate_operands=sum(recipe["dtype"] != common for recipe in sample["tensors"]),
        converted_operands=len(outputs) * sum(recipe["dtype"] != common for recipe in sample["tensors"]),
        inputs_unchanged=True, outputs_survive_inputs=True, all_owners_reclaimed=True, no_temporary_owner_leak=True,
        gradient_input=True, gradient_mode=config["mode"], inline_gradient_leaves=len(inline),
        gradient_leaf=gradient_leaf, output_first_calls=output_first_calls, all_graph_sources_unchanged=True,
        end_frame=run.session.frames, status="PASS")
