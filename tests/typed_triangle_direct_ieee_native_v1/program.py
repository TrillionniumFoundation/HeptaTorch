"""All104 direct-only public graphs on2461, exact full Owner transitions and eight real triangular backwards."""
import collections
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REFERENCE_DIR = HERE.parent / "typed_triangle_direct_layout_v1"
CURRENT_REFERENCE_DIR = HERE.parent / "typed_triangle_direct_ieee_reference_v1"
COMMON = HERE.parent / "typed_triangle_direct_ieee_regression_v1"
_path = COMMON / "native_admission.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "800e11443227bca5ffbf0a8499be0d92b5cf565b3449c322b58d448fe3998ecb":
    raise ValueError("complete native2440 source/cold/transport admission")
_spec = importlib.util.spec_from_file_location("typed2440_complete_native_admission", _path)
admission = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("native admission changed during import")
need = admission.need
original_replay = admission.framework()
original, s = original_replay.native, original_replay.s
wire = s.wire
observer = admission.load(HERE / "observer.py", "typed2440_complete_physical_owner",
    "b10ecf64f090b0aa6887c4b517c95ad88678bf0f541efe7ff39d10467b2ca8f5")
fixtures = admission.load(REFERENCE_DIR / "cases.py", "typed2440_exact3104_cases",
    "6e973d1cac73c06bd9197a783e58a8892107bf4efb72fe80f0d94f2e732324e4")
reader = admission.load(CURRENT_REFERENCE_DIR / "reference_rows.py", "typed2440_complete_fresh_actual_reference",
    "fcfd5d2d08f0c59e8af691a7b318e7889d96dc88dca44c18a079e62b8f091f53")
predicates = admission.load(COMMON / "predicates.py", "typed2440_complete_actual_CodeType_values",
    "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2")
Runner, Replay = s.Runner, original_replay.Replay
MASK = (1 << 64) - 1
SUCCESS = "PASS_NATIVE_DIRECT_IEEE2462_TRIANGLE104_COMPLETE_LIFETIMES"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return s.sha(canonical(value).encode())


def ack(replies, value=1):
    need(len(replies) == 1 and replies[0]["value"] == value and not replies[0]["payload"],
         "one exact real native acknowledgement without a synthetic payload")


def invalid():
    return (221, 3, 99, 0, 0, 0, 0, 0)


def geometry(row, source):
    words = [row["dtype"], len(source["shape"]), source["offset"], row["input"]["storage_elements"],
             *source["shape"], *source["strides"]]
    return struct.pack("<" + "Q" * len(words), *words)


def new_state():
    return dict(records={}, public={}, binding=None)


def capture(run, state, label, owner=None):
    owner = run.owner(label) if owner is None else owner
    if owner["length"] == 0:
        need(owner["bytes"] == b"" and owner["pointer"] == 0 and owner["live"] == 1
             and not observer.owned_roles(state), "exact unmaterialized empty Owner")
        return dict(owner=owner, memory=None, seen={}, witnesses={}, audit=dict(owned_roles=[]))
    memory = observer.Memory(owner["bytes"])
    seen, audit = memory.inspect_state(state)
    return dict(owner=owner, memory=memory, seen=seen,
                witnesses={name: value["witness"] for name, value in seen.items()}, audit=audit)


def unchanged(left, right, reason):
    need(left["owner"] == right["owner"], reason)


def readonly(run, commands, label):
    before = run.owner(label + ":before-read")
    replies = run.call(commands, label)
    after = run.owner(label + ":after-read")
    need(set(before) == set(after)
         and all(after[key] == before[key] for key in before if key != "pointer")
         and after["pointer"] != 0 and after["live"] == 1,
         "complete original Owner bytes, length and live state unchanged across successful read clone commit")
    return replies


def late(run, state, commands, label, counts):
    before = capture(run, state, label + ":before-late")
    run.call([*commands, invalid()], label + ":late-invalid", status=7)
    after = capture(run, state, label + ":after-late")
    unchanged(before, after, "late failure preserves every byte, pointer and complete physical Owner predicate")
    counts["late_rollbacks"] += 1
    return before


def created_transition(before, after, state):
    added = set(after["seen"]) - set(before["seen"])
    need(added and set(before["seen"]) <= set(after["seen"]), "constructor creates only the declared additional owned roles")
    for name, prior in before["witnesses"].items():
        expected = copy.deepcopy(prior)
        old = before["seen"][name]
        expected["data_row"][5] += sum(after["seen"][new]["storage"] == old["storage"] for new in added)
        expected["version_row"][3] += sum(after["seen"][new]["version_handle"] == old["version_handle"] for new in added)
        incoming = sum(state["records"][new].get("parent") == name for new in added
                       if state["records"][new]["kind"] in ("view", "bridge", "triangle"))
        retained_root = sum(state["records"][new].get("leaf") == name for new in added
                            if state["records"][new]["kind"] in ("view", "bridge"))
        expected["descriptor"][26] += incoming + retained_root
        if state["records"][name]["kind"] == "leaf":
            expected["descriptor"][11] += incoming
            expected["descriptor"][75] += retained_root
        need(after["witnesses"][name] == expected,
             (name, "every preexisting owned byte changes only by exact new graph/ViewInfo/Storage/Version owners"))


def create_view(run, row, state, name, parent, spec, depth, counts):
    raw = geometry(row, spec)
    engine = spec.get("engine", 221)
    scoped = spec.get("scoped", False)
    opcode = 2300 if scoped else engine
    action = (11 if engine == 217 else 7) if scoped else 7 if engine == 221 else 1
    request = (opcode, 1, action, state["public"][parent], wire.Payload(raw), len(raw), 0, 0)
    before = late(run, state, [request], row["id"] + ":create-" + name, counts)
    reply = run.call([request], row["id"] + ":create-" + name)[0]
    token = reply["value"]
    need(token and not reply["payload"] and token not in state["public"].values(),
         "one distinct actual original/scoped view handle")
    magic = observer.META217 if engine == 217 else observer.META221 if engine == 221 else None
    state["records"][name] = dict(kind="view", token=token, parent=parent, leaf="root", depth=depth,
                                  metadata_magic=magic, saved_version=0)
    state["public"][name] = token
    after = capture(run, state, row["id"] + ":created-" + name)
    created_transition(before, after, state)
    need(all(after["seen"][name][key] == spec[key] for key in ("shape", "strides", "offset")),
         "all native view geometry exactly equals its unmodified actual public recipe")
    counts["views_created"] += 1


def create_triangle(run, row, state, spec, parent, counts):
    name = spec["name"]
    request = (60011, 2, spec["action"], state["public"][parent], int(spec["diagonal"]) & MASK, 0, 0, 0)
    before = late(run, state, [request], row["id"] + ":create-" + name, counts)
    reply = run.call([request], row["id"] + ":create-" + name)[0]
    token = reply["value"]
    need(token and not reply["payload"] and token not in state["public"].values(),
         "one distinct actual new triangular Tensor")
    raw = run.owner(row["id"] + ":created-" + name)
    memory = observer.Memory(raw["bytes"])
    triangle = memory.layout(token)
    direct = state["records"][parent]["kind"] == "leaf"
    if direct:
        private = name + "-private-identity"
        node = memory.node(triangle["descriptor"][6])
        need(node[24] and node[25] == 0, "actual native private bridge has no public permission")
        state["records"][private] = dict(kind="bridge", token=node[24], parent=parent, leaf=parent,
            depth=1, metadata_magic=observer.META221, saved_version=0)
        parent = private
    state["records"][name] = dict(kind="triangle", token=token, parent=parent,
        action=spec["action"], diagonal=spec["diagonal"], direct_bridge=direct)
    state["public"][name] = token
    after = capture(run, state, row["id"] + ":created-" + name, owner=raw)
    created_transition(before, after, state)
    counts["triangles_created"] += 1
    counts["private_identity_bridges_created"] += int(direct)


def setup(run, row, counts):
    state = new_state()
    inputs = [row["input"], *row["seeds"], row["compat_seed"]]
    commands = [s.create(inputs[0]), (202, 1, 1, wire.reference(1), 0, 0, 0, 0)]
    commands.extend(s.create(value) for value in inputs[1:])
    late(run, state, commands, row["id"] + ":input-allocation", counts)
    replies = run.call(commands, row["id"] + ":create-inputs")
    root = replies[0]["value"]
    need(root and replies[1]["value"] == root and all(not value["payload"] for value in replies),
         "one real input becomes the same public requires-grad leaf")
    state["records"]["root"] = dict(kind="leaf", token=root)
    state["public"]["root"] = root
    for index in range(3):
        name, token = "seed" + str(index), replies[index + 2]["value"]
        need(token and token not in state["public"].values(), "three distinct real original guarded seeds")
        state["records"][name] = dict(kind="seed", token=token)
        state["public"][name] = token
    initial = capture(run, state, row["id"] + ":complete-input-owner")
    for name, expected in zip(("root", "seed0", "seed1", "seed2"), inputs):
        actual = initial["seen"][name]
        need(all(actual[key] == expected[key] for key in
                 ("dtype", "shape", "strides", "offset", "width", "physical_hex")),
             "every complete native source byte and geometry equals the actual original recipe")
    need(row["views"] == [] and "compat_view" not in row,
         "all104 actual successful user graphs contain only the original direct leaf and triangle")
    parent = "root"
    for index, view in enumerate(row["views"]):
        create_view(run, row, state, view["name"], parent, view, index + 1, counts)
        parent = view["name"]
    for triangle in row["triangles"]:
        create_triangle(run, row, state, triangle, parent, counts)
        parent = triangle["name"]
    if "compat_triangle" in row:
        create_triangle(run, row, state, row["compat_triangle"], "compat", counts)
    state["expected_gradients"] = {}
    return state


def check_wire(seen, opcode, query, data):
    words = s.query_words(query)
    node = seen["descriptor"]
    expected = (1, seen["dtype"], seen["rank"], seen["numel"], seen["offset"],
                seen["storage_bytes"] // 2, seen["storage"], seen["version_handle"],
                seen["version"], int(seen["requires_grad"]), int(seen["is_view"]),
                int(node[83] != 0), seen["geometry_hold"], seen["geometry_bytes"],
                *seen["shape"], *seen["strides"])
    value = seen["token"] if opcode == 147 else 1
    need(words == expected and query["opcode"] == data["opcode"] == opcode
         and query["value"] == data["value"] == value
         and data["payload"].hex() == seen["logical_hex"],
         "all actual wire words and complete raw16 data equal the independent full Owner projection")


def public_reads(run, state, physical, label, counts):
    groups = []
    for name, handle in state["public"].items():
        kind = state["records"][name]["kind"]
        operations = ((147, 1, 2, 3),) if kind == "seed" else (
            (217, 3, 4, 5), (221, 3, 4, 5)) if kind == "gradient" else (
            (217, 3, 8, 9), (221, 3, 8, 9))
        for opcode, version, query, data in operations:
            groups.append((name, opcode, [(opcode, version, query, handle, 0, 0, 0, 0),
                                          (opcode, version, data, handle, 0, 0, 0, 0)],
                           176 + 16 * physical[name]["rank"] + 2 * physical[name]["numel"]))
    batch, expected, size, number = [], [], 32, 0

    def flush():
        nonlocal batch, expected, size, number
        if not batch:
            return
        replies = readonly(run, batch, label + ":public-" + str(number))
        for index, (name, opcode) in enumerate(expected):
            check_wire(physical[name], opcode, *replies[2 * index:2 * index + 2])
        counts["public_snapshot_pairs"] += len(expected)
        number += 1
        batch, expected, size = [], [], 32

    for name, opcode, commands, response_bytes in groups:
        if size + response_bytes > 768 * 1024 or len(batch) + 2 > 8192:
            flush()
        need(response_bytes < 768 * 1024, "one complete declared public Tensor fits the original response frame")
        batch.extend(commands)
        expected.append((name, opcode))
        size += response_bytes
    flush()


def phase(run, row, state, observed, label, counts):
    captured = capture(run, state, row["id"] + ":phase-" + label)
    seen = captured["seen"]
    public_reads(run, state, seen, row["id"] + ":phase-" + label, counts)
    expected = next(value for value in observed["outcome"]["phases"] if value["label"] == label)
    names = set(expected["public_forward"])
    names.update("seed" + str(index) for index, value in enumerate(expected["seeds"]) if value is not None)
    if expected["old_public_retained"]:
        names.add("old_gradient")
    if expected["new_public_retained"]:
        names.add("new_gradient")
    need(set(state["public"]) == names,
         "every actual native public permission follows the exact observed graph, seed and retained-gradient lifetime")
    initial = observed["outcome"]["initial_tensors"]
    for name, value in seen.items():
        actual = observer.snapshot(value)
        kind = state["records"][name]["kind"]
        if name in initial:
            observer.compare(actual, initial[name], row["id"] + ":entire-forward:" + name)
        elif kind == "seed":
            observer.compare(actual, observed["seeds_before"][int(name[-1])], row["id"] + ":" + name)
        elif kind == "gradient":
            need(name in state["expected_gradients"], "every public or private gradient has a complete prior actual observation")
            observer.compare(actual, state["expected_gradients"][name], row["id"] + ":" + name)
        elif kind == "bridge":
            need(all(actual[key] == initial["root"][key] for key in observer.VALUES),
                 "the private native identity preserves every complete original leaf byte and layout")
        else:
            raise ValueError("undeclared actual owned role")
    for name, expected_tensor in expected["public_forward"].items():
        observer.compare(observer.snapshot(seen[name]), expected_tensor, row["id"] + ":public:" + name)
    for name, key in (("old_gradient", "old_public_gradient"), ("new_gradient", "new_public_gradient")):
        need((name in state["public"]) == (expected[key] is not None), "complete actual caller-held gradient None state")
        if expected[key] is not None:
            observer.compare(observer.snapshot(seen[name]), expected[key], row["id"] + ":" + key)
    if expected["gradient"] is not None:
        need(state["binding"] in seen, "the real visible bound/retained gradient exists")
        observer.compare(observer.snapshot(seen[state["binding"]]), expected["gradient"], row["id"] + ":visible-grad")
    if "root" in seen:
        need(bool(seen["root"]["descriptor"][45]) == (state["binding"] is not None),
             "complete actual private/public leaf gradient binding presence")
    controls = None
    if row["index"] == 0 and label in ("constructed", "backward-0"):
        controls = observer.corruption_controls(captured["owner"]["bytes"], state)
        need(controls["rejected"] == (49 if label == "constructed" else 53),
             "both complete actual structural and numerical byte-corruption populations")
        counts["actual_owner_byte_corruptions"] += controls["rejected"]
        counts["observer_corruption_phases"] += 1
    counts["lifetime_phases"] += 1
    counts["owned_tensor_observations"] += len(seen)
    return dict(label=label, actual_owner_byte_controls=controls, owner=dict(sha256=s.sha(captured["owner"]["bytes"]),
                bytes=captured["owner"]["length"]),
        complete_all_owned_values_sha256=digest({name:observer.snapshot(value) for name,value in seen.items()}),
        complete_all_owned_witnesses_sha256=digest(captured["witnesses"]),
        full_eight_table_reverse_ownership_sha256=digest(captured["audit"]),
        public_roles=sorted(state["public"]), owned_roles=sorted(seen),
        gradient_versions={name: value["version"] for name,value in seen.items()
                           if state["records"][name]["kind"] == "gradient"},
        all_complete_actual_reference_values_compared=True, no_public_response_projected=True)


def repeated_getters(run, state, expected, label):
    requests = [(opcode, version, 2, state["public"]["root"], 0, 0, 0, 0)
                for opcode,version in ((217,3),(221,3))]
    replies = readonly(run, requests, label)
    need(all(value["value"] == expected and not value["payload"] for value in replies),
         "both actual version3 entries expose the same real dense gradient with idempotent binary permission")


def publish_gradient(run, row, state, name, before, counts):
    opcode = 217 if row["index"] % 2 == 0 else 221
    replies = run.call([(opcode, 3, 2, state["public"]["root"], 0, 0, 0, 0)],
                       row["id"] + ":publish-" + name)
    token = replies[0]["value"]
    need(token and not replies[0]["payload"] and token not in state["public"].values(),
         "one distinct real native public gradient object")
    prior = before["seen"][name]
    old_token = state["records"][name]["token"]
    state["records"][name]["token"] = token
    state["public"][name] = token
    after = capture(run, state, row["id"] + ":published-" + name)
    expected = copy.deepcopy(before["witnesses"])
    expected[name]["descriptor"][24] = token
    expected[name]["descriptor"][25] = 1
    expected[name]["tensor_row"][0] = token >> 32
    need(after["witnesses"] == expected,
         "first publication changes only the real public Tensor generation and binary permission")
    actual = after["seen"][name]
    need(all(actual[key] == prior[key] for key in
             ("node", "incarnation", "storage", "version_handle", "physical_hex", "version", "shape", "strides")),
         "actual public export preserves the entire underlying private gradient")
    if token != old_token:
        slot = observer.raw_slot(after["memory"], 1, old_token)
        need(slot[1] == 0 or slot[0] != old_token >> 32, "old private Tensor generation is not public")
    repeated_getters(run, state, token, row["id"] + ":all-getters-" + name)
    counts["gradients_published"] += 1


def backward(run, row, state, observed, index, counts):
    target = fixtures.target_name(row, index)
    command = (row["backward_opcodes"][index], row["backward_versions"][index], 1,
               state["public"][target], state["public"]["seed" + str(row["seed_indices"][index])],
               row["keeps"][index], 0, 0)
    label = row["id"] + ":backward-" + str(index)
    before = late(run, state, [command], label, counts)
    actual_call = observed["outcome"]["backward"][index]["actual_call"]
    need(command[:3] == (row["backward_opcodes"][index], 3, 1)
         and target == fixtures.result_name(row)
         and actual_call["operation"] == "Tensor.backward"
         and actual_call["target_role"] == target
         and actual_call["seed_index"] == row["seed_indices"][index]
         and actual_call["retain_graph"] is True and actual_call["create_graph"] is False
         and actual_call["direct_only"] is True and actual_call["user_public_view_target"] is False,
         "every real native command follows the separately observed direct-only public call trajectory")
    observer.compare(observer.snapshot(before["seen"][target]), actual_call["actual_target"],
                     label + ":complete-actual-call-target")
    seed_name = "seed" + str(row["seed_indices"][index])
    observer.compare(observer.snapshot(before["seen"][seed_name]), actual_call["actual_seed"],
                     label + ":complete-actual-call-seed")
    state.setdefault("actual_direct_requests", []).append(dict(
        index=index, command=list(command), target_role=target, seed_role=seed_name,
        actual_target_token=before["seen"][target]["token"],
        actual_seed_token=before["seen"][seed_name]["token"],
        complete_observed_actual_call_sha256=digest(actual_call),
        complete_target_sha256=digest(observer.snapshot(before["seen"][target])),
        complete_seed_sha256=digest(observer.snapshot(before["seen"][seed_name]))))
    ack(run.call([command], label))
    raw = run.owner(label + ":committed-owner")
    expected_value = observed["outcome"]["backward"][index]["gradient"]
    need(expected_value is not None, "entire original actual first/accumulated gradient observation")
    first = index in (0, 4)
    name = "old_gradient" if index < 4 else "new_gradient"
    if first:
        need(state["binding"] is None and name not in state["records"],
             "actual first binding follows the original empty or cleared leaf")
        memory = observer.Memory(raw["bytes"])
        node = memory.node(before["seen"]["root"]["node"])
        gradient = memory.node(node[48])
        need(node[45] == 1 and node[49] == gradient[40] and gradient[24] and gradient[25] == 0,
             "first backward commits an actual private gradient with a complete real binding")
        state["records"][name] = dict(kind="gradient", token=gradient[24])
        state["binding"] = name
    else:
        need(state["binding"] == name and name in state["public"],
             "actual later backward accumulates into the existing exported gradient")
    state["expected_gradients"][name] = expected_value
    after = capture(run, state, label + ":committed-owner", owner=raw)
    actual = after["seen"][name]
    observer.compare(observer.snapshot(actual), expected_value, label + ":complete-gradient")
    expected = copy.deepcopy(before["witnesses"])
    if first:
        need(set(after["witnesses"]) == set(expected) | {name}
             and actual["gradient_references"] == 1 and actual["public_count"] == 0,
             "first binding creates exactly one complete privately owned gradient")
        expected["root"]["descriptor"][45] = 1
        expected["root"]["descriptor"][48] = actual["node"]
        expected["root"]["descriptor"][49] = actual["incarnation"]
        need({key:value for key,value in after["witnesses"].items() if key != name} == expected,
             "first binding preserves every old owned byte except exactly three leaf binding words")
        need(all(actual["storage"] != value["storage"] and actual["version_handle"] != value["version_handle"]
                 for value in before["seen"].values()), "first gradient independently owns its entire Storage and Version")
        publish_gradient(run, row, state, name, after, counts)
    else:
        expected[name]["data_hex"] = expected_value["physical_hex"]
        expected[name]["version_row"][2] += 1
        need(after["witnesses"] == expected,
             "accumulation changes only the complete actual gradient bits and its single Version word")
        if "root" in state["public"]:
            repeated_getters(run, state, state["public"][name], label + ":same-real-gradient")
    counts["backwards"] += 1
    counts["new_typed_backwards" if row["backward_versions"][index] == 3 else "original221_backwards"] += 1
    counts["private_leaf_backwards"] += int(index >= 6)
    counts["private_intermediate_backwards"] += int(index >= 7)


def clear(run, row, state, counts):
    name = state["binding"]
    need(name == "old_gradient" and name in state["public"], "clear the actual first exported gradient")
    opcode = 221 if row["index"] % 2 == 0 else 217
    command = (opcode, 3, 3, state["public"]["root"], 0, 0, 0, 0)
    label = row["id"] + ":clear-real-binding"
    before = late(run, state, [command], label, counts)
    ack(run.call([command], label))
    state["binding"] = None
    after = capture(run, state, label + ":after")
    expected = copy.deepcopy(before["witnesses"])
    for field in (45, 48, 49):
        expected["root"]["descriptor"][field] = 0
    for field in (26, 50):
        expected[name]["descriptor"][field] -= 1
    need(after["witnesses"] == expected,
         "clear removes exactly three leaf binding words and one private gradient owner without changing held bytes")
    repeated_getters(run, state, 0, label + ":literal-None")
    counts["clears"] += 1


def release(run, row, state, name, counts):
    need(name in state["public"], "release one actual live native public permission")
    token = state["public"][name]
    kind = state["records"][name]["kind"]
    opcode, version, action = (147, 1, 5) if kind == "seed" else (
        217 if (row["index"] + len(name)) % 2 == 0 else 221, 3, 6 if kind == "gradient" else 10)
    request = (opcode, version, action, token, 0, 0, 0, 0)
    label = row["id"] + ":release-" + name
    before = late(run, state, [request], label, counts)
    ack(run.call([request], label))
    del state["public"][name]
    after = capture(run, state, label + ":after")
    retired = set(before["seen"]) - set(after["seen"])
    need(set(after["seen"]) <= set(before["seen"]), "release cannot create an unrequested live Tensor")
    for other, actual in after["witnesses"].items():
        prior = before["seen"][other]
        expected = copy.deepcopy(before["witnesses"][other])
        expected["data_row"][5] -= sum(before["seen"][dead]["storage"] == prior["storage"] for dead in retired)
        expected["version_row"][3] -= sum(before["seen"][dead]["version_handle"] == prior["version_handle"]
                                             for dead in retired)
        if other == name:
            expected["descriptor"][25] = 0
        incoming = sum(state["records"][dead].get("parent") == other for dead in retired
                       if state["records"][dead]["kind"] in ("view", "bridge", "triangle"))
        viewinfo = sum(state["records"][dead].get("leaf") == other for dead in retired
                       if state["records"][dead]["kind"] in ("view", "bridge"))
        binding = int("root" in retired and state["binding"] == other)
        expected["descriptor"][26] -= incoming + viewinfo + binding
        if state["records"][other]["kind"] == "leaf":
            expected["descriptor"][11] -= incoming
            expected["descriptor"][75] -= viewinfo
        if state["records"][other]["kind"] == "gradient":
            expected["descriptor"][50] -= binding
        need(actual == expected,
             (name, other, "every surviving owned byte changes only by exact released public/graph/binding/data owners"))

    memory = after["memory"]
    checked_shared = set()
    for dead in sorted(retired):
        value, witness = before["seen"][dead], before["witnesses"][dead]
        node = memory.node(value["node"])
        need(observer.raw_slot(memory, 1, value["token"])[1] == 0
             and all(node[field] == 0 for field in (25, 26, 30, 38, 39)),
             "every retired public/private Tensor row, descriptor and incoming owner is dead")
        geometry = value["geometry_hold"]
        geometry_storage = witness["geometry_hold"][2]
        need(observer.raw_slot(memory, 6, geometry)[1] == 0
             and observer.raw_slot(memory, 2, geometry_storage)[1] == 0,
             "the last real Tensor owner reclaims its complete private geometry Hold and Storage")
        if value["metadata"] is not None:
            need(observer.raw_slot(memory, 6, value["metadata"]["hold"])[1] == 0
                 and observer.raw_slot(memory, 2, value["metadata"]["storage"])[1] == 0,
                 "the exact native provenance Hold and all64 bytes of its Storage are reclaimed")
        if state["records"][dead]["kind"] in ("view", "bridge"):
            need(tuple(node[80:84]) == (0, 0, 0, 0), "all retired ViewInfo edges and saved incarnations cleared")
        if state["records"][dead]["kind"] == "leaf":
            need(all(node[field] == 0 for field in (11, 45, 48, 49, 75)),
                 "the last leaf owner releases every graph, ViewInfo and gradient binding")
        if state["records"][dead]["kind"] == "gradient":
            need(node[50] == 0, "retired gradient retains no private binding")
        for table_kind, field, key, rowkey in ((2, 5, "storage", "data_row"),
                                        (3, 3, "version_handle", "version_row")):
            shared = value[key]
            if (table_kind, shared) in checked_shared:
                continue
            checked_shared.add((table_kind, shared))
            removed = sum(before["seen"][other][key] == shared for other in retired)
            old, now = witness[rowkey], observer.raw_slot(memory, table_kind, shared)
            need(old[field] >= removed > 0, "exact nonnegative released shared owner population")
            if old[field] == removed:
                need(now[1] == 0, "last data Storage or Version owner reclaims the real row")
            else:
                expected = old.copy()
                expected[field] -= removed
                need(now == expected, "every surviving shared Storage/Version row word preserves exact ownership")
    counts["public_releases"] += 1
    counts["tensors_retired"] += len(retired)
    counts["private_intermediates_retained"] += int(name in after["seen"])
    query_action = 2 if state["records"][name]["kind"] == "seed" else 4 if state["records"][name]["kind"] == "gradient" else 8
    # The old caller permission is invalid even when the graph still retains its real private Tensor.
    run.call([(opcode, version, query_action, token, 0, 0, 0, 0)], label + ":released-permission", status=1)
    counts["released_permission_refusals"] += 1



def domain_controls(run, row, state, counts):
    target, seed = state["public"][fixtures.result_name(row)], state["public"]["seed0"]
    original = [(221, 1, 1, target, seed, 1, 0, 0),
                (60011, 1, 1, state["public"]["root"], 0, 0, 0, 0)]
    before = capture(run, state, row["id"] + ":old-domain-before")
    for index, command in enumerate(original):
        run.call([command], row["id"] + ":old-domain-" + str(index), status=7)
        counts["old_domain_refusals"] += 1
    # Original217 version1 has no keep field: word40 remains reserved zero.
    # This is an original format refusal, separately counted from unsupported graph domains.
    run.call([(217, 1, 1, target, seed, 1, 0, 0)], row["id"] + ":original217-reserved40", status=7)
    counts["original217_format_refusals"] += 1
    if row["index"] in {indices[0] for indices in fixtures.session_plan()}:
        controls = []
        for opcode in (217, 221):
            for keep in (0, 2):
                controls.append((opcode, 3, 1, target, seed, keep, 0, 0))
            controls.extend(((opcode, 3, 1, target, seed, 1, 1, 0),
                             (opcode, 3, 1, target, seed, 1, 0, 1),
                             (opcode, 4, 1, target, seed, 1, 0, 0)))
            dimensions = row["seeds"][0]["shape"]
            words = [row["dtype"], len(dimensions), 0, fixtures.math.prod(dimensions),
                     *dimensions, *fixtures.contiguous(dimensions)]
            raw = struct.pack("<" + "Q" * len(words), *words)
            controls.append((opcode, 3, 7, target, wire.Payload(raw), len(raw), 0, 0))
        for word in (5, 6, 7):
            command = [60011, 2, 1, state["public"]["root"], 0, 0, 0, 0]
            command[word] = 1
            controls.append(tuple(command))
        need(len(controls) == 15, "all retained-format, version, reserved and unsupported output-view controls")
        for index, command in enumerate(controls):
            run.call([command], row["id"] + ":new-format-" + str(index), status=7)
            counts["format_and_output_view_refusals"] += 1
    after = capture(run, state, row["id"] + ":old-domain-after")
    unchanged(before, after, "every original refusal and new format control preserves the entire Owner and all edges")


def direct_public_view_controls(run, row, state, counts):
    if row["layout"] in ("contiguous_exact", "contiguous_offset"):
        return
    need(row["views"] == [] and "compat_view" not in row,
         "no public view is inserted into any successful direct-only graph")
    raw = geometry(row, row["input"])
    before = capture(run, state, row["id"] + ":non-C-public-view-before")
    routes = ((221,1,7,7),(218,1,1,9),(2300,1,11,7),(2300,1,7,7),(217,3,7,7),(221,3,7,7))
    for opcode, version, action, status in routes:
        request = (opcode, version, action, state["public"]["root"], wire.Payload(raw), len(raw), 0, 0)
        run.call([request], row["id"] + ":non-C-public-view-" + str(opcode) + "-" + str(version) + "-" + str(action),
                 status=status)
        state.setdefault("noncontiguous_public_view_requests", []).append(dict(
            opcode=opcode, version=version, action=action, status=status,
            actual_source_token=state["public"]["root"], complete_geometry=admission.reference.byte_identity(raw),
            complete_wire_packet=admission.reference.byte_identity(wire.packet([request]))))
        counts["noncontiguous_public_view_refusals"] += 1
    after = capture(run, state, row["id"] + ":non-C-public-view-after")
    unchanged(before, after,
        "all six unchanged public view constructors preserve complete pointer/Owner on each declared non-C refusal")


def execute(run, row, observed):
    need(observed["id"] == row["id"] and observed["outcome"]["status"] == "success",
         "one complete original actual public-graph record is required for every native case")
    counts = collections.Counter()
    state = setup(run, row, counts)
    domain_controls(run, row, state, counts)
    direct_public_view_controls(run, row, state, counts)
    phases = []

    def observe(label):
        phases.append(phase(run, row, state, observed, label, counts))

    observe("constructed")
    for index in range(4):
        backward(run, row, state, observed, index, counts)
        observe("backward-" + str(index))
    clear(run, row, state, counts)
    observe("cleared-root")
    for index in (4, 5):
        backward(run, row, state, observed, index, counts)
        observe("backward-" + str(index))
    release(run, row, state, "old_gradient", counts)
    observe("old-gradient-release")
    release(run, row, state, "root", counts)
    observe("root-public-release")
    backward(run, row, state, observed, 6, counts)
    observe("backward-6")
    intermediates = [name for name in state["public"] if name in fixtures.graph_names(row)
                     and name not in fixtures.terminal_names(row)]
    if row["reverse_intermediates"]:
        intermediates.reverse()
    for name in intermediates:
        release(run, row, state, name, counts)
    observe("intermediate-public-release")
    backward(run, row, state, observed, 7, counts)
    observe("backward-7")
    order = ("new", "graph") if row["lifetime"] == "gradient_first" else ("graph", "new")
    for action in order:
        if action == "new":
            release(run, row, state, "new_gradient", counts)
            observe("new-gradient-release")
        else:
            for name in fixtures.terminal_names(row):
                release(run, row, state, name, counts)
            observe("graph-public-release")
    for name in ("seed0", "seed1", "seed2"):
        release(run, row, state, name, counts)
    observe("seeds-release")
    need(not state["public"] and not observer.owned_roles(state)
         and [value["label"] for value in phases] == fixtures.phase_names(row),
         "all sixteen original phases and complete public/private graph, gradient and seed reclamation")


    expected = dict(lifetime_phases=16, backwards=8, new_typed_backwards=8,
        original221_backwards=0, private_leaf_backwards=2, private_intermediate_backwards=1,
        clears=1, gradients_published=2,
        actual_owner_byte_corruptions=102 if row["index"] == 0 else 0,
        observer_corruption_phases=2 if row["index"] == 0 else 0, old_domain_refusals=2, original217_format_refusals=1,
        format_and_output_view_refusals=15 if row["index"] in {indices[0] for indices in fixtures.session_plan()} else 0,
        views_created=len(row["views"]),
        noncontiguous_public_view_refusals=6 if row["layout"] not in ("contiguous_exact", "contiguous_offset") else 0,
        triangles_created=len(row["triangles"]) + int("compat_triangle" in row),
        private_identity_bridges_created=int(not row["views"]),
        public_releases=len(fixtures.graph_names(row)) + 5,
        released_permission_refusals=len(fixtures.graph_names(row)) + 5,
        tensors_retired=len(fixtures.graph_names(row)) + 5 + int(not row["views"]),
        late_rollbacks=2 * len(fixtures.graph_names(row)) + 14)
    need(all(counts[name] == value for name, value in expected.items()),
         ("complete exact native numerical, allocation, late-transaction and original refusal population",
          dict(counts), expected))
    need(len(state["actual_direct_requests"]) == 8, "all eight actual direct-only target and seed requests retained")
    return dict(id=row["id"], index=row["index"], status="PASS",
        actual_direct_requests=state["actual_direct_requests"],
        noncontiguous_public_view_requests=state.get("noncontiguous_public_view_requests", []),
        real_user_public_views_created=False, original192_probe_qualification_transferred=False,
        recipe_sha256=fixtures.digest(row), actual_reference_row_sha256=digest(observed),
        counts={name: counts[name] for name in sorted(set(counts) | set(expected))},
        phases=phases, native_public_graph_preserved=True,
        current_direct_request_versions_unchanged=True,
        complete_raw16_math_layout_Version_compared=True,
        actual_same_leaf_order=row.get("first_binding_order"),
        actual_singleton_layout=row.get("singleton_layout"),
        all84_descriptor_words_and_all8_tables_checked=True,
        all_public_and_private_tensor_owners_reclaimed=True,
        all_actual_response_bytes_retained_without_projection=True,
        complete_physical_replay_required=True)


def predicate_modules(current_module):
    need(current_module.execute is execute and current_module.__file__ == __file__,
         "actual imported program module and its real source, without a surrogate namespace")
    return dict(program=current_module, observer=observer,
        predicates=predicates, fixtures=fixtures, reference_reader=reader,
        current_reference_admission=reader.receiver,
        frozen104_reference_admission=reader.receiver.original,
        current_reference_CodeType_predicates=reader.receiver.predicates,
        complete_original_fixture_parent=fixtures.original, complete_original192_probe=fixtures.probe,
        native_admission=admission, reference_admission=admission.reference,
        original_replay=original_replay, original_native=original,
        original_transport=s, original_wire=wire, original_child_transport=wire.transport,
        original_owner=s.observer, typed_owner_parent=observer.old, typed_owner_base=observer.base,
        original_base_owner=s.observer.base)


def predicate_census(current_module):
    result = {name: predicates.assert_actual_module(module)
              for name, module in predicate_modules(current_module).items()}
    result["current_complete_binding"] = admission.binding_census(predicates)
    return result
