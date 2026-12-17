"""Exact independent raw16/permutation and whole lifetime validation for eight auxiliary observations."""
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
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


fixtures = load(HERE / "domain_cases.py", "typed_triangle_exact_complete_domain_cases",
                "230b360dd505d36eeafe4b4d9173581e6f9d1b50ca1a88f0a60a09fbbc3bdbaf")
IEEE = load(ROOT / "tests/typed_backward_ieee_v1/scenarios.py",
            "typed_triangle_entire_original_IEEE52_model", "2698e77d45afba1d9075064bab5001d5d9d1831560c5d7d84c43059e6f9c10df")


def logical(spec):
    raw = bytes.fromhex(spec["physical_hex"])
    need(spec["dtype"] in (5, 6) and spec["width"] == 2
         and len(raw) == 2 * spec["storage_elements"],
         "all physical source bytes and raw16 width")
    result = []
    for index in itertools.product(*(range(size) for size in spec["shape"])):
        position = spec["offset"] + sum(coordinate * stride for coordinate, stride in zip(index, spec["strides"]))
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
    strides = list(fixtures.contiguous(shape) if strides is None else strides)
    physical = [None] * len(words)
    for coordinate, word in zip(itertools.product(*(range(size) for size in shape)), words, strict=True):
        position = sum(index * step for index, step in zip(coordinate, strides, strict=True))
        need(0 <= position < len(physical) and physical[position] is None,
             "each complete logical result has one distinct in-range physical location")
        physical[position] = word
    need(all(value is not None for value in physical), "every physical raw16 element is initialized")
    spec = dict(dtype=dtype, width=2, shape=list(shape), strides=strides, offset=0,
                storage_elements=len(words), physical_hex=packed(physical))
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
    root = recipe["root"]
    return dict(root=snapshot(root), tril=owned(root["dtype"], root["shape"],
        mask(logical(root), root["shape"], 1, 0)), triu=owned(root["dtype"], root["shape"],
        mask(logical(root), root["shape"], 2, 0)))


def integer_value(word, dtype):
    need(type(word) is int and 0 <= word < 65536 and dtype in (5, 6), "one complete declared raw16 word")
    fraction_bits, bias = (10, 15) if dtype == 5 else (7, 127)
    sign = -1 if word & 0x8000 else 1
    exponent = (word & 0x7fff) >> fraction_bits
    fraction = word & ((1 << fraction_bits) - 1)
    if exponent == fraction == 0:
        return 0
    need(0 < exponent < ((1 << (15 - fraction_bits)) - 1), "all companion inputs are finite normalized integers")
    numerator = (1 << fraction_bits) + fraction
    shift = exponent - bias - fraction_bits
    if shift >= 0:
        result = numerator << shift
    else:
        need(numerator % (1 << -shift) == 0, "the finite companion is an exactly represented integer")
        result = numerator >> -shift
    need(-128 <= sign * result <= 128, "complete exact bounded integer control domain")
    return sign * result


def contribution(recipe, index):
    action = 1 if fixtures.target_name(recipe, index) == "tril" else 2
    seed = [integer_value(word, recipe["dtype"]) for word in logical(recipe["seed"])]
    result = mask(seed, recipe["root"]["shape"], action, 0)
    need(len(result) == 6, "all complete actual seed positions participate in the independent triangular VJP")
    return result


def gradients(recipe, first_versions):
    need(set(first_versions) == {"old", "new"} and
         all(type(value) is int and value >= 0 for value in first_versions.values()),
         "first Version words come from the complete independent actual observations")
    result, sums, version = {}, [0] * 6, None
    for index in fixtures.BACKWARD_INDICES:
        if index in (0, 4):
            sums = [0] * 6
            version = first_versions["old" if index == 0 else "new"]
        else:
            version += 1
        sums = [left + right for left, right in zip(sums, contribution(recipe, index), strict=True)]
        need(max(sums) <= 128, "all original and nonuniform sums are exact finite integers in both raw16 formats")
        result[index] = owned(recipe["dtype"], recipe["root"]["shape"],
            [fixtures.integer_word(value, recipe["dtype"]) for value in sums],
            version=version, strides=recipe["root"]["strides"])
    return result


def exact(actual, expected, validate_snapshot, reason):
    validate_snapshot(actual)
    need({key: actual[key] for key in CORE_FIELDS} == expected, reason)
    meta = actual["identity"]
    need(set(actual) == set(CORE_FIELDS) | {"torch_dtype", "shares_storage", "identity"}
         and actual["torch_dtype"] == ("torch.float16" if actual["dtype"] == 5 else "torch.bfloat16")
         and actual["shares_storage"] is True
         and set(meta) == {"tensor_impl", "storage_impl", "storage_data_ptr", "tensor_data_ptr",
                          "version", "is_view", "base_is_input", "requires_grad", "grad_fn", "is_leaf"}
         and meta["base_is_input"] is False
         and type(meta["storage_data_ptr"]) is int and type(meta["tensor_data_ptr"]) is int
         and meta["storage_data_ptr"] > 0 and meta["tensor_data_ptr"] == meta["storage_data_ptr"],
         "every actual snapshot field, public data pointer and complete identity field is checked")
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
    need(recipe in fixtures.cases() and row["id"] == recipe["id"] and row["recipe"] == recipe
         and row["recipe_sha256"] == fixtures.digest(recipe)
         and row["actual_torch_executed"] is True and row["native_executed"] is False,
         "one complete actual record for each retained original or separately counted companion input")
    outcome = row["outcome"]
    need(outcome["status"] == "success", "both real triangular outputs and every actual backward must succeed")
    expected_forward, initial = forward(recipe), outcome["initial_tensors"]
    need(set(initial) == set(expected_forward) == {"root", "tril", "triu"}
         and row["input_before"] == initial["root"] and len(row["seeds_before"]) == 1,
         "all three real public forward roles and the entire original seed")
    for name, expected in expected_forward.items():
        exact(initial[name], expected, validate_snapshot, "every complete forward raw16/layout/Version field")
        meta = initial[name]["identity"]
        need(meta["requires_grad"] is True and meta["is_view"] is False
             and meta["is_leaf"] is (name == "root")
             and (meta["grad_fn"] is None) is (name == "root"),
             "actual direct public graph identity without native private bridges")
    seed = row["seeds_before"][0]
    exact(seed, snapshot(recipe["seed"]), validate_snapshot, "entire declared guarded seed")
    need(seed["identity"]["requires_grad"] is False and seed["identity"]["is_leaf"] is True
         and seed["identity"]["is_view"] is False and seed["identity"]["grad_fn"] is None,
         "actual noAD independent seed")
    tensors = {value["identity"]["tensor_impl"] for value in (*initial.values(), seed)}
    storages = {value["identity"]["storage_impl"] for value in (*initial.values(), seed)}
    need(len(tensors) == len(storages) == 4, "all actual public forward Tensor and Storage identities are distinct")
    phases = outcome["phases"]
    need([value["label"] for value in phases] == fixtures.phase_names(recipe)
         and len(phases) == fixtures.PHASES == 16, "every complete actual lifetime phase in order")
    by_label = {value["label"]: value for value in phases}
    versions = dict(old=by_label["backward-0"]["gradient"]["version"],
                    new=by_label["backward-4"]["gradient"]["version"])
    expected_gradients = gradients(recipe, versions)
    attempts = outcome["backward"]
    need([value["index"] for value in attempts] == list(fixtures.BACKWARD_INDICES)
         and len(attempts) == outcome["successful_backward_calls"] == fixtures.BACKWARDS == 6,
         "all six actual committed backwards, including both privately retained-leaf operations")
    public, old_live, new_live, seed_live = {"root"}, False, False, True
    old_started = new_started = False
    current = None
    gradient_ids, latest = {}, {}
    phase_keys = {"label", "public_forward", "seeds", "gradient", "root_gradient_observer",
                  "old_public_gradient", "new_public_gradient", "old_public_retained", "new_public_retained",
                  "old_python_weak_alive", "new_python_weak_alive", "root_public", "public_terminal_graphs",
                  "source_external_hex", "seed_external_hex"}
    for phase in phases:
        need(set(phase) == phase_keys, "all fields in the complete actual lifetime record are declared")
        label = phase["label"]
        if label == "tril-forward":
            public.add("tril")
        elif label == "constructed":
            public.add("triu")
        elif label.startswith("backward-"):
            current = int(label.split("-")[1])
            need(current in fixtures.BACKWARD_INDICES, "one complete declared actual backward index")
            if current == 0:
                old_live = old_started = True
            if current == 4:
                new_live = new_started = True
        elif label == "cleared-root":
            current = None
        elif label == "old-gradient-release":
            old_live = False
        elif label == "root-public-release":
            public.remove("root")
        elif label == "tril-public-release":
            public.remove("tril")
        elif label == "triu-public-release":
            public.remove("triu")
        elif label == "new-gradient-release":
            new_live = False
        elif label == "seed-release":
            seed_live = False
        need(set(phase["public_forward"]) == public
             and all(phase["public_forward"][name] == initial[name] for name in public),
             "all surviving actual public forward values, layouts, Version and identities remain unchanged")
        need(phase["root_public"] is ("root" in public)
             and phase["public_terminal_graphs"] == [name for name in fixtures.terminal_names(recipe) if name in public]
             and phase["seeds"] == ([seed] if seed_live else [None]),
             "all complete public graph and seed lifetimes")
        need(phase["source_external_hex"] == recipe["root"]["physical_hex"]
             and phase["seed_external_hex"] == [recipe["seed"]["physical_hex"]],
             "all actual external backing bytes remain exact throughout every phase")
        need(phase["old_public_retained"] is old_live and phase["new_public_retained"] is new_live
             and type(phase["old_python_weak_alive"]) is bool and type(phase["new_python_weak_alive"]) is bool
             and phase["old_python_weak_alive"] is old_live
             and (not new_live or phase["new_python_weak_alive"] is True)
             and (new_started or phase["new_python_weak_alive"] is False)
             and (old_started or phase["old_python_weak_alive"] is False),
             "complete caller-held and Python weak-object lifetimes")
        observed_by = ("public-root-grad" if "root" in public else
                       "retained-public-gradient" if new_live else "unobservable-without-public-reference")
        need(phase["root_gradient_observer"] == observed_by, "literal actual gradient observation source")
        visible = current if ("root" in public or new_live) else None
        need((phase["gradient"] is not None) is (visible is not None), "every real visible gradient None state")
        if visible is not None:
            exact(phase["gradient"], expected_gradients[visible], validate_snapshot,
                  "all independently observed gradient bits, complete dense strides and Version")
            gradient_identity(phase["gradient"])
        for kind, alive in (("old", old_live), ("new", new_live)):
            value = phase[kind + "_public_gradient"]
            need((value is not None) is alive, "all complete caller-held gradient None states")
            if value is None:
                continue
            index = (0 if current == 0 else 1) if kind == "old" else current
            exact(value, expected_gradients[index], validate_snapshot,
                  "complete caller-held gradient storage and exact accumulated values")
            pair = gradient_identity(value)
            need(pair[0] not in tensors and pair[1] not in storages,
                 "every actual gradient independently owns its Tensor and Storage")
            if kind not in gradient_ids:
                gradient_ids[kind] = pair
            need(gradient_ids[kind] == pair and (len(gradient_ids) < 2 or
                 (gradient_ids["old"][0] != gradient_ids["new"][0] and
                  gradient_ids["old"][1] != gradient_ids["new"][1])),
                 "clear/rebind creates a distinct object and accumulation preserves its complete identity")
            if kind in latest:
                accumulating = label.startswith("backward-") and (
                    (kind == "old" and current in (0, 1)) or (kind == "new" and current in (4, 5, 6, 7)))
                if accumulating:
                    previous = latest[kind]
                    need({key:item for key,item in value.items() if key not in
                          ("physical_hex", "logical_hex", "version", "identity")} ==
                         {key:item for key,item in previous.items() if key not in
                          ("physical_hex", "logical_hex", "version", "identity")}
                         and {key:item for key,item in value["identity"].items() if key != "version"} ==
                             {key:item for key,item in previous["identity"].items() if key != "version"},
                         "actual accumulation preserves every other snapshot, pointer and object metadata field")
                else:
                    need(value == latest[kind], "all retained gradient fields stay frozen outside their own actual backward")
            latest[kind] = value
            if phase["gradient"] is not None and ((kind == "old" and current in (0, 1)) or
                                                 (kind == "new" and current in (4, 5, 6, 7))):
                need(phase["gradient"] == value, "visible and caller-held gradients are the same complete actual object")
    for value in attempts:
        index = value["index"]
        need(set(value) == {"index", "target", "retain_graph", "status", "phase", "gradient",
                           "root_gradient_observer", "public_root_released", "public_intermediates_released"}
             and value["target"] == fixtures.target_name(recipe, index)
             and value["retain_graph"] is True and value["status"] == "success"
             and value["phase"] == "backward-" + str(index)
             and value["gradient"] == by_label[value["phase"]]["gradient"]
             and value["root_gradient_observer"] == by_label[value["phase"]]["root_gradient_observer"]
             and value["public_root_released"] is (index >= 6)
             and value["public_intermediates_released"] is (index >= 7),
             "every whole actual backward response binds its real target and lifetime")
    need(not public and not old_live and not new_live and not seed_live
         and phases[-1]["old_python_weak_alive"] is False and phases[-1]["new_python_weak_alive"] is False,
         "complete actual graph, seed and both gradient object reclamation")
    need(row["external_input_after_hex"] == recipe["root"]["physical_hex"]
         and row["external_seeds_after_hex"] == [recipe["seed"]["physical_hex"]],
         "all original or companion physical input bytes remain unchanged after cleanup")
    need(outcome["view_sources"] == {} and all(outcome[key] is True for key in (
         "all_sixteen_lifetime_phases_observed", "old_gradient_weak_expired_after_public_release",
         "all_gradient_objects_expired_after_complete_cleanup", "actual_python_references_not_native_protocol_public_counts",
         "no_native_identity_added_to_actual_public_graph", "native_transaction_rollback_not_executed_by_Torch")),
         "public Tensor lifetimes are not replaced by native protocol or private-bridge observations")
    return dict(id=recipe["id"], category=recipe["category"], supported_forwards=2, backwards=6, phases=16,
        gradient_versions=[expected_gradients[index]["version"] for index in fixtures.BACKWARD_INDICES],
        first_binding_strides={"old":by_label["backward-0"]["gradient"]["strides"],
                               "new":by_label["backward-4"]["gradient"]["strides"]},
        all_actual_values_layouts_Versions_and_object_lifetimes_checked=True)


def controls(validate_snapshot):
    need(IEEE.is_nan(0x7c01, 5) and IEEE.is_nan(0x7f81, 6), "whole original raw16 helper remains bound")
    rows = fixtures.cases()
    need(len(rows) == 8 and fixtures.coverage(rows)["original_command_inputs"] == 24
         and [row["original"] for row in rows[:4]] == fixtures.population(),
         "all original inputs remain complete beside the separately counted nonuniform companions")
    for row in rows:
        values = gradients(row, {"old":1, "new":1})
        need(set(values) == set(fixtures.BACKWARD_INDICES)
             and [values[index]["version"] for index in fixtures.BACKWARD_INDICES] == [1, 2, 1, 2, 3, 4],
             "exact Version increments are separate from the first independently observed Version")
        for value in (*forward(row).values(), *values.values()):
            validate_snapshot(value)
        if row["category"] == "nonuniform-companion":
            need(logical(row["root"]) != list(struct.unpack("<6H", bytes.fromhex(row["root"]["physical_hex"])))
                 and values[0]["logical_hex"] != values[0]["physical_hex"],
                 "nonuniform companions detect a contiguous-layout substitution in forward and VJP data")
    return dict(status="PASS_PURE_CURRENT_NONCONTIGUOUS_DOMAIN_MODEL_SOURCE_CONTROLS",
        original_inputs=4, original_commands=24, original_supported_forwards=8, original_refusals=16,
        companion_inputs=4, companion_supported_forwards=8, actual_Torch_executed=False, native_executed=False)
