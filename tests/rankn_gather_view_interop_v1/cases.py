"""Finite genuine-view gather and fill_ interoperability scenarios.

The Cartesian model supplies byte-address expectations only. Actual fixed Torch
and the native image must independently execute every declared event.
"""
import copy
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_gather/cases.py"
ORIGINAL_SHA = "1d89f8dcdf185a6557f991379d5550127e2f17a72234e8bc95ce395dd264f96f"
raw = ORIGINAL.read_bytes()
assert hashlib.sha256(raw).hexdigest() == ORIGINAL_SHA
spec = importlib.util.spec_from_file_location("gather_view_fixed_cartesian", ORIGINAL)
old = importlib.util.module_from_spec(spec)
exec(compile(raw, str(ORIGINAL), "exec", dont_inherit=True), old.__dict__)
DTYPES = old.NAMES
WIDTHS = old.WIDTHS
SNAPSHOT_KEYS = ("dtype", "shape", "strides", "offset", "numel", "width",
                 "storage_bytes", "physical_hex", "logical_hex", "version", "is_view")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def snapshot(recipe, physical, version, is_view):
    width = WIDTHS[recipe["dtype"]]
    logical = bytearray()
    for point in itertools.product(*(range(size) for size in recipe["shape"])):
        at = width * (recipe["offset"] + sum(i * step for i, step in zip(point, recipe["strides"])))
        assert 0 <= at <= len(physical) - width
        logical.extend(physical[at:at + width])
    return dict(dtype="torch." + DTYPES[recipe["dtype"]], shape=list(recipe["shape"]),
                strides=list(recipe["strides"]), offset=recipe["offset"], numel=math.prod(recipe["shape"]),
                width=width, storage_bytes=len(physical), physical_hex=physical.hex(),
                logical_hex=logical.hex(), version=version, is_view=is_view)


def geometry_valid(recipe):
    shape, steps, offset = recipe["shape"], recipe["strides"], recipe["offset"]
    return 1 <= len(shape) <= 64 and offset >= 0 and all(s >= 0 for s in shape + steps) and (
        not math.prod(shape) or offset + sum((s - 1) * t for s, t in zip(shape, steps)) < recipe["storage_elements"])


def apply_view(recipe, operation):
    result = copy.deepcopy(recipe)
    opcode, action, dims = operation["opcode"], operation["action"], operation["dims"]
    if opcode == 159:
        assert action == 1
        first, second = [d % len(result["shape"]) for d in dims]
        for key in ("shape", "strides"):
            result[key][first], result[key][second] = result[key][second], result[key][first]
    elif opcode == 160:
        assert action == 2
        axis, start, length = dims
        axis %= len(result["shape"])
        assert 0 <= start <= result["shape"][axis] and 0 <= length <= result["shape"][axis] - start
        result["offset"] += start * result["strides"][axis]
        result["shape"][axis] = length
    else:
        assert opcode == 161 and action == 3 and len(dims) == 1
        axis = dims[0] % len(result["shape"])
        assert result["shape"][axis] == 1
        del result["shape"][axis], result["strides"][axis]
    return result


def chain(desired):
    rank = len(desired["shape"])
    root = None
    if rank and desired["layout"] in ("gapped", "broadcast", "expanded"):
        for axis in reversed(range(rank)):
            stride = desired["strides"][axis]
            if stride > desired["offset"]:
                continue
            candidate = copy.deepcopy(desired)
            candidate["shape"][axis] += 1
            candidate["offset"] -= stride
            if geometry_valid(candidate):
                root = candidate
                final = dict(opcode=160, action=2, dims=[axis, 1, desired["shape"][axis]])
                break
    if root is None:
        root = copy.deepcopy(desired)
        if rank >= 2:
            for key in ("shape", "strides"):
                root[key][0], root[key][-1] = root[key][-1], root[key][0]
            final = dict(opcode=159, action=1, dims=[0, rank - 1])
        else:
            root["shape"] = [1] + root["shape"]
            root["strides"] = [1 if not rank else max(desired["shape"][0], 1) * desired["strides"][0]] + root["strides"]
            final = dict(opcode=161, action=3, dims=[0])
    assert geometry_valid(root)
    first = dict(opcode=159, action=1, dims=[0, 0])
    restored = apply_view(apply_view(root, first), final)
    for key in ("dtype", "shape", "strides", "offset", "physical_hex", "storage_elements"):
        assert restored[key] == desired[key], ("full chain geometry inverse", key)
    return root, first, final


def seeds():
    result = []
    for item in old.population():
        name = item["id"]
        rank = len(item["source"]["shape"])
        if name.startswith("d"):
            parts = name.split("-")
            variant, axis = int(parts[2][1:]), int(parts[3][1:])
            axes = [0] if rank <= 1 else sorted({0, 1, rank - 1})
            selected = rank in (0, 1, 2, 3, 63, 64) and axis == axes[variant % len(axes)]
        elif name.startswith("empty-"):
            selected = rank in (1, 2, 64)
        elif name.startswith("expanded-"):
            selected = rank in (1, 2, 63, 64)
        else:
            selected = name.startswith(("scalar-vector-", "vector-scalar-"))
        if selected:
            item = copy.deepcopy(item)
            extent = item["source"]["shape"][item["dim"] % max(rank, 1)] if rank else 1
            row = item["indices"]
            row["physical_hex"] = b"".join(((i + 1) % extent if extent else 0).to_bytes(8, "little")
                                         for i in range(row["storage_elements"])).hex()
            old.literal(item)
            result.append(item)
    assert len(result) == 216
    return result


def sample(seed, role, policy, *, shared=False, input_order=None):
    events, roots, views, parents = [], {}, {}, []
    if shared:
        desired = seed["source"]
        assert seed["indices"] == desired and desired["dtype"] == 2
        root, first, final = chain(desired)
        roots["shared_root"] = root
        for name in ("source", "indices"):
            middle = name + "_mid"
            views[middle] = dict(parent="shared_root", root="shared_root", operation=first)
            views[name] = dict(parent=middle, root="shared_root", operation=final)
        parents = ["shared_root", "source_mid", "indices_mid"] if policy == 0 else ["indices_mid", "source_mid", "shared_root"]
    else:
        for name in ("source", "indices"):
            if role == "both" or role == name:
                root, first, final = chain(seed[name])
                root_name, middle = name + "_root", name + "_mid"
                roots[root_name] = root
                views[middle] = dict(parent=root_name, root=root_name, operation=first)
                views[name] = dict(parent=middle, root=root_name, operation=final)
                parents += [root_name, middle] if policy == 0 else [middle, root_name]
            else:
                roots[name] = copy.deepcopy(seed[name])
    for name, recipe in roots.items():
        events.append(dict(op="create", name=name, recipe=recipe))
    for name, view in views.items():
        events.append(dict(op="view", name=name, **view))
    for name in parents:
        events.append(dict(op="release", name=name))
    extent = seed["source"]["shape"][seed["dim"] % max(len(seed["source"]["shape"]), 1)] if seed["source"]["shape"] else 1
    index_word = min(1, max(extent - 1, 0))
    source_words = (2, 1) if shared else (old.WORDS[seed["source"]["dtype"]][4], old.WORDS[seed["source"]["dtype"]][3])
    if seed["source"]["dtype"] == 1:
        source_words = (1, 0)
    for output_index, mutation in enumerate((None, ("indices", 0), ("indices", index_word), ("source", source_words[0]))):
        if mutation is not None:
            events.append(dict(op="fill", name=mutation[0], word=mutation[1]))
        events.append(dict(op="gather", name="output" + str(output_index), dim=seed["dim"]))
    events += [dict(op="fill", name="indices", word=0),
               dict(op="fill", name="source", word=source_words[1])]
    release_inputs = ["source", "indices"] if (policy if input_order is None else input_order) == 0 else ["indices", "source"]
    events += [dict(op="release", name=name) for name in release_inputs]
    events.append(dict(op="fill", name="output0", word=source_words[0]))
    events += [dict(op="release", name="output" + str(i)) for i in (range(4) if policy == 0 else reversed(range(4)))]
    name = seed["id"] + "-" + ("shared" if shared else role) + "-p" + str(policy)
    if shared:
        name += "-i" + str(input_order)
    return dict(id=name, seed=seed, role="shared" if shared else role, parent_release_policy=policy,
                input_release_order=release_inputs, shared_root=shared, events=events)


def population():
    result = [sample(seed, role, policy) for seed in seeds() for role in ("source", "indices", "both") for policy in (0, 1)]
    for layout in ("dense", "gapped", "permuted", "broadcast"):
        row = old.tensor(2, [2, 3], layout, extent=3)
        row["physical_hex"] = b"".join(((i + 1) % 3).to_bytes(8, "little") for i in range(row["storage_elements"])).hex()
        seed = dict(id="same-root-" + layout, source=row, indices=copy.deepcopy(row), dim=1)
        for policy in (0, 1):
            for order in (0, 1):
                result.append(sample(seed, "both", policy, shared=True, input_order=order))
    assert len(result) == 1312 and len({row["id"] for row in result}) == len(result)
    return result


def stages(sample):
    nodes, public, groups, watched, input_groups = {}, set(), {}, set(), set()
    result = []
    for index, event in enumerate(sample["events"]):
        op, name = event["op"], event["name"]
        if op == "create":
            recipe = copy.deepcopy(event["recipe"])
            nodes[name] = dict(recipe=recipe, root=None, group=name, version_snapshot=0)
            groups[name] = dict(physical=bytearray.fromhex(recipe["physical_hex"]), version=0)
            input_groups.add(name)
            public.add(name); watched.update((name, name + "_backing"))
        elif op == "view":
            parent = nodes[event["parent"]]
            nodes[name] = dict(recipe=apply_view(parent["recipe"], event["operation"]), root=event["root"],
                               group=parent["group"], version_snapshot=groups[parent["group"]]["version"])
            public.add(name); watched.add(name)
        elif op == "fill":
            target = nodes[name]; group = groups[target["group"]]; recipe = target["recipe"]
            word = event["word"].to_bytes(WIDTHS[recipe["dtype"]], "little")
            for point in itertools.product(*(range(size) for size in recipe["shape"])):
                at = WIDTHS[recipe["dtype"]] * (recipe["offset"] + sum(i * s for i, s in zip(point, recipe["strides"])))
                group["physical"][at:at + len(word)] = word
            group["version"] += 1
        elif op == "gather":
            source, indices = (copy.deepcopy(nodes[n]["recipe"]) for n in ("source", "indices"))
            source["physical_hex"] = groups[nodes["source"]["group"]]["physical"].hex()
            indices["physical_hex"] = groups[nodes["indices"]["group"]]["physical"].hex()
            recipe = old.literal(dict(source=source, indices=indices, dim=event["dim"]))
            nodes[name] = dict(recipe=recipe, root=None, group=name, version_snapshot=0)
            groups[name] = dict(physical=bytearray.fromhex(recipe["physical_hex"]), version=0)
            public.add(name); watched.add(name)
        else:
            assert op == "release" and name in public
            public.remove(name)
            if nodes[name]["root"] is not None:
                del nodes[name]
            active_roots = {node["root"] for node in nodes.values() if node["root"] is not None}
            for root in list(nodes):
                if root not in public and root not in active_roots:
                    del nodes[root]
            for group in list(groups):
                if not any(node["group"] == group for node in nodes.values()):
                    del groups[group]
        snapshots = {key: snapshot(node["recipe"], groups[node["group"]]["physical"],
                                   groups[node["group"]]["version"], node["root"] is not None)
                     for key, node in sorted(nodes.items())}
        metadata = {key: dict(root=node["root"], group=node["group"], version_snapshot=node["version_snapshot"],
                             view_children=sum(other["root"] == key for other in nodes.values()))
                    for key, node in sorted(nodes.items())}
        alive = {key: (key[:-8] in groups if key.endswith("_backing") else key in nodes)
                 for key in sorted(watched)}
        result.append(dict(index=index, name=f"{index:02d}-{op}-{name}", event=copy.deepcopy(event),
                           public=sorted(public), owned=sorted(nodes), snapshots=snapshots, metadata=metadata,
                           weak_alive=alive, input_groups=sorted(input_groups)))
    assert not result[-1]["owned"] and not any(result[-1]["weak_alive"].values())
    return result


def census(samples=None):
    samples = population() if samples is None else samples
    operations = {name: sum(event["op"] == name for row in samples for event in row["events"])
                  for name in ("create", "view", "gather", "fill", "release")}
    return dict(cases=len(samples), operations=operations, events=sum(operations.values()),
                frames_without_initialization=sum(operations.values()) + operations["release"],
                owner_observations=sum(operations.values()) + 2 * operations["release"],
                shared_root_cases=sum(row["shared_root"] for row in samples), population_sha256=digest(samples))
