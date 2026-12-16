"""Full104 raw16 successor preserving the actual two-operand accumulation layout."""
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REFERENCE_DIR = HERE.parent / "typed_triangle_direct_layout_v1"
CORE_FIELDS = ("dtype", "shape", "strides", "offset", "numel", "width",
               "storage_bytes", "logical_hex", "physical_hex", "version")


def need(ok, reason):
    if not ok:
        raise ValueError("typed triangle reference model: " + reason)


def load(path, name, expected):
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == expected, "complete frozen independent producer")
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "complete independent producer unchanged after import")
    return value


fixtures = load(REFERENCE_DIR / "cases.py", "typed_triangle_exact3104_cases",
                "6e973d1cac73c06bd9197a783e58a8892107bf4efb72fe80f0d94f2e732324e4")
IEEE = load(ROOT / "tests/typed_backward_ieee_v1/scenarios.py",
            "typed_triangle_entire_original_IEEE52_model", "2698e77d45afba1d9075064bab5001d5d9d1831560c5d7d84c43059e6f9c10df")


def logical(spec):
    raw = bytes.fromhex(spec["physical_hex"])
    need(spec["dtype"] in (5, 6) and spec["width"] == 2
         and len(raw) == 2 * spec["storage_elements"],
         "all physical source bytes and raw16 width")
    result = []
    active = [(size, stride) for size, stride in zip(spec["shape"], spec["strides"]) if size != 1]
    for index in itertools.product(*(range(size) for size, stride in active)):
        position = spec["offset"] + sum(coordinate * item[1] for coordinate, item in zip(index, active))
        need(0 <= position < len(raw) // 2, "every exact source position is inside complete physical storage")
        result.append(int.from_bytes(raw[2 * position:2 * position + 2], "little"))
    need(len(result) == math.prod(spec["shape"]), "complete logical source projection")
    return result


def packed(words):
    return struct.pack("<" + "H" * len(words), *words).hex()


def snapshot(spec, version=0):
    return dict(dtype=spec["dtype"], width=2, shape=list(spec["shape"]),
        strides=list(spec["strides"]), offset=spec["offset"], numel=math.prod(spec["shape"]),
        storage_bytes=2 * spec["storage_elements"], physical_hex=spec["physical_hex"],
        logical_hex=packed(logical(spec)), version=version)


def owned(dtype, shape, words, *, version=0, strides=None):
    need(len(words) == math.prod(shape), "complete independently owned numerical Tensor")
    spec = dict(dtype=dtype, width=2, shape=list(shape), strides=list(fixtures.contiguous(shape) if strides is None else strides),
                offset=0, storage_elements=len(words), physical_hex=packed(words))
    return snapshot(spec, version)


def mask(words, shape, action, diagonal):
    need(action in (1, 2) and len(shape) >= 2 and len(words) == math.prod(shape),
         "complete triangular linear-map domain")
    rows, columns = shape[-2:]
    result = []
    for index, word in enumerate(words):
        row, column = (index // columns) % rows, index % columns
        selected = column - row <= diagonal if action == 1 else column - row >= diagonal
        result.append(word if selected else 0)
    return result


def forward(recipe):
    need(recipe["kind"] == "leaf" and recipe["views"] == [] and "compat_view" not in recipe,
         "complete direct-only public graph without an inserted view")
    result = {"root": snapshot(recipe["input"])}
    shape, words = recipe["input"]["shape"], logical(recipe["input"])
    for triangle in recipe["triangles"]:
        words = mask(words, shape, triangle["action"], int(triangle["diagonal"]))
        result[triangle["name"]] = owned(recipe["dtype"], shape, words)
    need(list(result) == fixtures.graph_names(recipe), "all declared direct forward roles")
    return result

def contribution(recipe, index):
    target = recipe["backward_targets"][index]
    seed = (*recipe["seeds"], recipe["compat_seed"])[recipe["seed_indices"][index]]
    words = logical(seed)
    if target == "compat":
        need(seed["shape"] == recipe["input"]["shape"], "complete compatibility identity contribution")
        return words
    if target == "view_triangle":
        triangle = recipe["compat_triangle"]
        return mask(words, recipe["input"]["shape"], triangle["action"], int(triangle["diagonal"]))
    need(target == "result", "one declared public backward target")
    shape = recipe["views"][-1]["shape"] if recipe["views"] else recipe["input"]["shape"]
    for triangle in reversed(recipe["triangles"]):
        words = mask(words, shape, triangle["action"], int(triangle["diagonal"]))
    for position in range(len(recipe["views"]) - 1, -1, -1):
        child = recipe["views"][position]
        parent = recipe["input"] if position == 0 else recipe["views"][position - 1]
        for geometry in (parent, child):
            need(len(geometry["shape"]) == len(geometry["strides"])
                 and all(stride > 0 for stride in geometry["strides"]),
                 "entire positive-stride parent and child geometries")
            expected = fixtures.contiguous(geometry["shape"])
            need(all(size == 1 or stride == canonical for size, stride, canonical in
                     zip(geometry["shape"], geometry["strides"], expected)),
                 "every complete old native view edge is an injective C-contiguous interval")
        delta = child["offset"] - parent["offset"]
        size = math.prod(parent["shape"])
        need(len(words) == math.prod(child["shape"]) and 0 <= delta <= size - len(words),
             "full immediate parent interval contains its entire child")
        parent_words = [0] * size
        parent_words[delta:delta + len(words)] = words
        words = parent_words
    need(len(words) == math.prod(recipe["input"]["shape"]), "complete root VJP contribution")
    return words


def dense_layout(spec):
    count = math.prod(spec["shape"])
    active = [(size, step) for size, step in zip(spec["shape"], spec["strides"]) if size != 1]
    addresses = [sum(index * item[1] for index, item in zip(indices, active))
                 for indices in itertools.product(*(range(size) for size, step in active))]
    return len(addresses) == count and set(addresses) == set(range(count))


def physical_order(words, shape, strides):
    need(len(words) == math.prod(shape), "all logical contribution words")
    result, addresses = [None] * len(words), set()
    active = [(size, step) for size, step in zip(shape, strides) if size != 1]
    for index, coordinates in enumerate(itertools.product(*(range(size) for size, step in active))):
        at = sum(value * item[1] for value, item in zip(coordinates, active))
        need(0 <= at < len(words) and at not in addresses, "complete nonoverlapping dense gradient layout")
        addresses.add(at)
        result[at] = words[index]
    need(addresses == set(range(len(words))) and all(value is not None for value in result),
         "every actual physical raw16 gradient position filled exactly once")
    return result


def accumulation_inner(shape, result_strides, left_strides, right_strides):
    """Fixed TensorIterator inner geometry before any implementation-only copy."""
    need(len(shape) == len(result_strides) == len(left_strides) == len(right_strides)
         and all(type(n) is int and n >= 0 for n in shape)
         and all(type(n) is int and n >= 0 for strides in
                 (result_strides, left_strides, right_strides) for n in strides),
         "entire actual equal-shape raw16 operand geometry")
    extent, left_inner, right_inner = 1, 0, 0
    visited = set()
    while True:
        axes = [axis for axis, (size, step) in enumerate(zip(shape, result_strides))
                if size > 1 and step == extent]
        need(len(axes) <= 1, "result gradient has one actual dense physical axis at each extent")
        if not axes:
            return extent
        axis = axes[0]
        need(axis not in visited, "actual dense inner axes advance without repetition")
        visited.add(axis)
        left, right = left_strides[axis], right_strides[axis]
        if extent == 1:
            if not (left <= 1 and right <= 1 and left + right != 0):
                return 1
            left_inner, right_inner = left, right
        elif left != left_inner * extent or right != right_inner * extent:
            return extent
        extent *= shape[axis]


def gradients(recipe):
    root = recipe["input"]
    canonical_stride = fixtures.contiguous(root["shape"])
    c_contiguous = all(size == 1 or step == expected for size, step, expected in
                       zip(root["shape"], root["strides"], canonical_stride))
    copied = dense_layout(root) and not c_contiguous
    stride = root["strides"] if copied else canonical_stride
    inner = accumulation_inner(root["shape"], stride, stride, canonical_stride)
    result, words, version = [], None, None
    for index in range(fixtures.BACKWARDS):
        current = physical_order(contribution(recipe, index), root["shape"], stride)
        if index in (0, 4):
            words, version = current, int(copied)
        else:
            words = [IEEE.add(left, right, recipe["dtype"], at % inner, inner)
                     for at, (left, right) in enumerate(zip(words, current))]
            version += 1
        result.append(owned(recipe["dtype"], root["shape"], words, version=version, strides=stride))
    return result

def exact(actual, expected, validate_snapshot, reason):
    validate_snapshot(actual)
    need({key: actual[key] for key in CORE_FIELDS} == expected, reason)
    meta = actual["identity"]
    need(all(type(meta[name]) is int and meta[name] > 0 for name in ("tensor_impl", "storage_impl"))
         and all(type(meta[name]) is bool for name in ("is_leaf", "is_view", "base_is_input", "requires_grad"))
         and meta["version"] == actual["version"]
         and (meta["grad_fn"] is None or isinstance(meta["grad_fn"], str)),
         "all actual Tensor/Storage identities, graph flags and Version metadata")


def gradient_identity(value):
    meta = value["identity"]
    need(meta["requires_grad"] is False and meta["is_leaf"] is True
         and meta["is_view"] is False and meta["grad_fn"] is None,
         "entire actual first-order independently owned leaf-gradient identity")
    return meta["tensor_impl"], meta["storage_impl"]


def validate_row(recipe, row, validate_snapshot):
    need(row["id"] == recipe["id"] and row["recipe"] == recipe
         and row["recipe_sha256"] == fixtures.digest(recipe)
         and row["actual_torch_executed"] is True and row["native_executed"] is False,
         "entire actual independent recipe, source identity and declared execution")
    need(row["outcome"]["status"] == "success", "all declared supported actual public graphs succeed")
    outcome = row["outcome"]
    expected_forward = forward(recipe)
    expected_seeds = [snapshot(value) for value in (*recipe["seeds"], recipe["compat_seed"])]
    expected_gradients = gradients(recipe)
    exact(row["input_before"], expected_forward["root"], validate_snapshot, "whole original public input")
    need(len(row["seeds_before"]) == 3, "all three complete actual seeds")
    for actual, expected in zip(row["seeds_before"], expected_seeds):
        exact(actual, expected, validate_snapshot, "complete independent seed bytes and layout")
        gradient_identity(actual)
    initial = outcome["initial_tensors"]
    names = fixtures.graph_names(recipe)
    need(set(initial) == set(names),
         "all and only the declared complete graph roles")
    need(initial["root"] == row["input_before"]
         and len({value["identity"]["tensor_impl"] for value in initial.values()}) == len(names),
         "original unchanged public leaf and distinct actual graph Tensor identities")
    views = {value["name"]: value for value in recipe["views"]}
    expected_views = {}
    for name in names:
        value = initial[name]
        exact(value, expected_forward[name], validate_snapshot, "every complete forward value and raw16 bit")
        meta = value["identity"]
        need(meta["requires_grad"] is True, "every actual forward node participates in the public graph")
        if name in views:
            index = next((i for i, v in enumerate(recipe["views"]) if v["name"] == name), None)
            immediate = "root" if index is None or index == 0 else recipe["views"][index - 1]["name"]
            expected_views[name] = dict(immediate=immediate, ultimate="root")
            need(meta["is_view"] is True and meta["is_leaf"] is False and meta["grad_fn"] is not None
                 and meta["storage_impl"] == initial["root"]["identity"]["storage_impl"],
                 "entire actual view chain shares the one physical root and Version")
        else:
            need(meta["is_view"] is False and meta["is_leaf"] == (name == "root")
                 and (meta["grad_fn"] is None) == (name == "root"),
                 "the original actual leaf and independent nonleaf triangle nodes")
    independent = [initial[name]["identity"]["storage_impl"] for name in names if name not in views]
    seed_storage = [value["identity"]["storage_impl"] for value in row["seeds_before"]]
    need(outcome["actual_forward_calls"] == [dict(
        operation="tril" if value["action"] == 1 else "triu", diagonal=int(value["diagonal"]),
        source_role="root", target_role=value["name"], actual_source=initial["root"],
        actual_output=initial[value["name"]], source_is_actual_leaf=True,
        hidden_identity_or_user_view_inserted=False) for value in recipe["triangles"]],
        "every actual direct forward invocation carries complete source/output bytes, layout and identities")
    need(len(independent) == len(set(independent)) and len(seed_storage) == len(set(seed_storage)) == 3
         and not set(independent).intersection(seed_storage) and outcome["view_sources"] == expected_views,
         "all independent data Storages and exact immediate/ultimate view parents")

    phases = outcome["phases"]
    need([phase["label"] for phase in phases] == fixtures.phase_names(recipe) and len(phases) == 16,
         "entire ordered sixteen-phase actual lifetime")
    by_label = {phase["label"]: phase for phase in phases}
    public, old_live, new_live, seed_live = set(names), False, False, True
    old_started = new_started = False
    old_identity = new_identity = None
    current = None
    for phase in phases:
        label = phase["label"]
        if label.startswith("backward-"):
            current = int(label.rsplit("-", 1)[1])
            if current == 0:
                old_live = old_started = True
            if current == 4:
                new_live = new_started = True
        elif label == "cleared-root":
            current = None
        elif label == "old-gradient-release":
            old_live = False
        elif label == "new-gradient-release":
            new_live = False
        elif label == "root-public-release":
            public.remove("root")
        elif label == "intermediate-public-release":
            public = set(fixtures.terminal_names(recipe))
        elif label == "graph-public-release":
            public = set()
        elif label == "seeds-release":
            seed_live = False
        need(set(phase["public_forward"]) == public
             and all(phase["public_forward"][name] == initial[name] for name in public),
             "every complete surviving forward snapshot and actual identity stays unchanged")
        need(phase["root_public"] == ("root" in public)
             and phase["public_terminal_graphs"] == [name for name in fixtures.terminal_names(recipe) if name in public]
             and phase["seeds"] == (row["seeds_before"] if seed_live else [None, None, None]),
             "all declared actual public graph and seed lifetimes")
        need(phase["source_external_hex"] == recipe["input"]["physical_hex"]
             and phase["seed_external_hex"] == [value["physical_hex"] for value in (*recipe["seeds"], recipe["compat_seed"])],
             "every complete external backing byte retained throughout the actual lifetime")
        need(phase["old_public_retained"] is old_live and phase["new_public_retained"] is new_live
             and type(phase["old_python_weak_alive"]) is bool and type(phase["new_python_weak_alive"]) is bool
             and phase["old_python_weak_alive"] is old_live,
             "actual old caller export and weak-object lifetime match their complete release sequence")
        need((not new_live or phase["new_python_weak_alive"] is True)
             and (new_started or phase["new_python_weak_alive"] is False)
             and (old_started or phase["old_python_weak_alive"] is False),
             "actual new export holds the object; no invented objects before creation")
        observed_by = ("public-root-grad" if "root" in public else
                       "retained-public-gradient" if new_live else "unobservable-without-public-reference")
        need(phase["root_gradient_observer"] == observed_by,
             "private root values use a real caller-retained gradient instead of fabricated public Tensor access")
        visible = current is not None and observed_by != "unobservable-without-public-reference"
        need((phase["gradient"] is not None) == visible,
             "literal complete actual None/bound observable gradient state")
        if visible:
            exact(phase["gradient"], expected_gradients[current], validate_snapshot,
                  "every actual backward, clear/rebind, IEEE bit, first layout and Version matches the independent model")
            gradient_identity(phase["gradient"])
        for kind, alive in (("old", old_live), ("new", new_live)):
            value = phase[kind + "_public_gradient"]
            need((value is not None) == alive, "all actual caller-held gradient None states")
            if value is None:
                continue
            gradient_index = min(current if current is not None else 3, 3) if kind == "old" else current
            exact(value, expected_gradients[gradient_index], validate_snapshot,
                  "entire retained gradient physical bytes, geometry, logical map and Version")
            pair = gradient_identity(value)
            if kind == "old":
                if old_identity is None:
                    old_identity = pair
                need(pair == old_identity, "one unchanged old actual Tensor and Storage across all observed phases")
                if label not in ("backward-0", "backward-1", "backward-2"):
                    need(value == by_label["backward-3"]["old_public_gradient"],
                         "the complete old public gradient freezes before clear and survives unchanged")
            else:
                if new_identity is None:
                    new_identity = pair
                need(pair == new_identity and all(a != b for a, b in zip(pair, old_identity)),
                     "clear creates a distinct actual Tensor and Storage while the old public object remains live")
                need(value == phase["gradient"],
                     "the actual public/retained gradient observer sees the same new object")
            need(pair[1] not in independent + seed_storage,
                 "every actual bound gradient Storage is independent from all forward and seed Storages")
        if old_live and not new_started and label != "cleared-root":
            need(phase["gradient"] == phase["old_public_gradient"], "initial binding and actual export are the same object")

    need(not public and not old_live and not new_live and not seed_live
         and phases[-1]["old_python_weak_alive"] is False and phases[-1]["new_python_weak_alive"] is False,
         "complete actual caller graph, seeds and both gradient-object cleanup")
    attempts = outcome["backward"]
    need(len(attempts) == outcome["successful_backward_calls"] == fixtures.BACKWARDS == 8,
         "all eight actual first-binding or accumulation calls")
    for index, attempt in enumerate(attempts):
        label = f"backward-{index}"
        call = dict(operation="Tensor.backward", actual_target=initial[fixtures.target_name(recipe, index)],
            actual_seed=row["seeds_before"][recipe["seed_indices"][index]],
            target_role=fixtures.target_name(recipe, index), seed_index=recipe["seed_indices"][index],
            retain_graph=True, create_graph=False, direct_only=True, user_public_view_target=False)
        need(attempt == dict(index=index, target=fixtures.target_name(recipe, index), retain_graph=True, actual_call=call,
             status="success", phase=label, gradient=by_label[label]["gradient"],
             root_gradient_observer=by_label[label]["root_gradient_observer"],
             public_root_released=index >= 6, public_intermediates_released=index >= 7),
             "entire real backward record exactly matches the corresponding complete actual phase")
    need(row["external_input_after_hex"] == recipe["input"]["physical_hex"]
         and row["external_seeds_after_hex"] == [value["physical_hex"] for value in (*recipe["seeds"], recipe["compat_seed"])],
         "all complete external input bytes still equal the original recipes after cleanup")
    need(all(outcome[key] is True for key in (
         "all_sixteen_lifetime_phases_observed", "old_gradient_weak_expired_after_public_release",
         "all_gradient_objects_expired_after_complete_cleanup",
         "actual_python_references_not_native_protocol_public_counts",
         "no_native_identity_added_to_actual_public_graph",
         "native_transaction_rollback_not_executed_by_Torch")),
         "entire actual object-lifetime and no-native-execution scope")
    return dict(id=recipe["id"], phases=len(phases), backwards=len(attempts),
                gradient_versions=[value["version"] for value in expected_gradients],
                original_public_graph_preserved=True, all_physical_and_logical_bits_compared=True,
                first_binding_strides=[expected_gradients[index]["strides"] for index in (0, 4)])


def controls(validate_snapshot):
    """Keep the original raw16 IEEE helpers and test full independent direct-layout mathematics."""
    need(IEEE.is_nan(0x7c01, 5) and IEEE.is_nan(0x7f81, 6), "both complete original IEEE formats")
    rows = fixtures.cases()
    need(len(rows) == 104 and sum(value["category"] == "all65536" for value in rows) == 32,
         "all96 main graphs and eight exact prior-refusal companions")
    for row in rows:
        if row["category"] == "all65536":
            need(all(len(set(logical(value))) == 65536 for value in (*row["seeds"], row["compat_seed"])),
                 "complete full-pattern inputs retained; actual reader validates all eight full gradients")
            continue
        copied = row["layout"] in ("dense_permuted", "dense_permuted_offset")
        expected = gradients(row)
        first = int(copied)
        need([value["version"] for value in expected] == list(range(first, first+4))*2,
             "actual copy Version1 versus actual adoption Version0, with no Version reset")
        need(all(value["strides"] == (row["input"]["strides"] if copied else
                     fixtures.contiguous(row["input"]["shape"])) for value in expected),
             "every first/rebound and accumulated complete gradient stride vector")
    return dict(status="PASS_PURE_DIRECT_LAYOUT104_MODEL_SOURCE_CONTROLS", cases=104,
        main_cases=96, migration_cases=8, all65536_cases=32,
        actual_Torch_executed=False, native_executed=False)
