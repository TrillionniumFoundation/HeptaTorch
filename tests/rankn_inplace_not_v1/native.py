"""Execute literal in-place observations and decode every complete native Owner."""
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("inplace_native_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
ACTION = {"logical_not_": 1, "bitwise_not_": 2}
WIDTH = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
DTYPE = {"torch.float32": 0, "torch.bool": 1, "torch.int64": 2, "torch.float64": 4, "torch.float16": 5, "torch.bfloat16": 6}


def command(handle, action):
    return (60028, 1, action, handle, 0, 0, 0, 0)


def creation(wire, recipe):
    raw = bytes.fromhex(recipe["physical_hex"])
    width = WIDTH[recipe["dtype"]]
    c.need(len(raw) % width == 0, "whole source elements")
    words = [recipe["dtype"], len(recipe["shape"]), recipe["offset"], len(raw) // width,
             *recipe["shape"], *recipe["strides"]]
    geometry = struct.pack("<" + "Q" * len(words), *words)
    return (147, 1, 1, wire.Payload(geometry), len(geometry), wire.Payload(raw), len(raw), 0)


def alias(wire, handle, rank):
    axes = struct.pack("<" + "Q" * rank, *range(rank))
    return (159, 1, 2, handle, wire.Payload(axes), rank, 0, 0)


def inspect(memory, handle, expected, query, logical, *, is_view, base_handle):
    value = memory.tensor(handle)
    mapping = dict(dtype=DTYPE[expected["dtype"]], shape=expected["shape"], strides=expected["strides"],
        offset=expected["offset"], numel=expected["numel"], width=expected["element_bytes"],
        logical_hex="".join(expected["logical_words"]), physical_hex=expected["physical_hex"],
        storage_bytes=len(bytes.fromhex(expected["physical_hex"])), version=expected["version"],
        requires_grad=False, is_view=is_view, base_handle=base_handle)
    for name, wanted in mapping.items():
        c.need(value[name] == wanted, (handle, name, "complete literal actual Torch observation", value[name], wanted))
    raw = query["payload"]
    c.need(len(raw) % 8 == 0, "whole query words")
    words = struct.unpack("<" + "Q" * (len(raw) // 8), raw)
    wanted = (1, value["dtype"], value["rank"], value["numel"], value["offset"],
        value["storage_bytes"] // value["width"], value["storage"], value["version_handle"],
        value["version"], 0, int(is_view), base_handle, value["geometry_hold"], value["geometry_bytes"],
        *value["shape"], *value["strides"])
    c.need(words == wanted and query["opcode"] == logical["opcode"] == 147
           and query["value"] == logical["value"] == handle,
           "every public query field binds the complete physical Tensor, Storage, Version and geometry")
    c.need(logical["payload"].hex() == mapping["logical_hex"], "every logical result byte equals the actual recorded observation")
    return value


def observe(run, handles, expected, *, root, alias_handle, label, root_public=True):
    commands = []
    for token in handles:
        commands.extend(((147, 1, 2, token), (147, 1, 3, token)))
    replies = run.call(commands, label=label + "-query", readonly=True)
    state = run.owner(label + "-whole-owner")
    memory = run.observer.Memory(state["bytes"])
    population = memory.population([root, alias_handle], [root, alias_handle] if root_public else [alias_handle])
    tensors = {}
    for number, token in enumerate(handles):
        tensors[token] = inspect(memory, token, expected, *replies[2 * number:2 * number + 2],
            is_view=token == alias_handle, base_handle=root if token == alias_handle else 0)
    c.need(population[root]["storage"] == population[alias_handle]["storage"]
           and population[root]["version_handle"] == population[alias_handle]["version_handle"]
           and population[root]["physical_hex"] == population[alias_handle]["physical_hex"] == expected["physical_hex"]
           and population[root]["version"] == population[alias_handle]["version"] == expected["version"],
           "both public or privately retained real aliases see one complete Storage and Version")
    return state, population


def mutation(before, after, observer, source, expected, success, *, increments=1):
    """Only full target Storage bytes and the one Version word may change."""
    c.need(before["length"] == after["length"] and before["live"] == after["live"] == 1,
           "same complete live Owner extent; operation creates no Tensor or Storage")
    memory = observer.Memory(before["bytes"])
    value = memory.tensor(source)
    projected = bytearray(before["bytes"])
    if success:
        storage = memory.row(2, value["storage"])
        physical = bytes.fromhex(expected["physical_hex"])
        c.need(len(physical) == storage[3], "complete target Storage extent")
        first = memory.start + storage[2]
        projected[first:first + storage[3]] = physical
        version_offset = observer.base.BASE + 128 + ((3 - 1) * memory.slots + (value["version_handle"] & 0xffffff) - 1) * 64 + 16
        c.need(type(increments) is int and increments > 0 and memory.q(version_offset) == value["version"]
               and expected["version"] == value["version"] + increments,
               "one exact existing Version word and the exact number of successful invocations")
        struct.pack_into("<Q", projected, version_offset, expected["version"])
    c.need(bytes(projected) == after["bytes"],
           "all complete Owner bytes equal the original with only literal full Storage/Version changes; every other field unchanged")
    return dict(complete_owner_bytes=len(projected), target_storage_bytes=value["storage_bytes"],
        original_owner_sha256=c.sha(before["bytes"]), actual_owner_sha256=c.sha(after["bytes"]),
        expected_owner_sha256=c.sha(projected), complete_owner_equal=True,
        source_handle=source, storage_handle=value["storage"], version_handle=value["version_handle"],
        version_before=value["version"], version_after=expected["version"], success=success,
        successful_invocations=increments if success else 0)


def execute(run, row, *, source_kind):
    c.need(source_kind in ("root", "view"), "explicit source shape ownership form")
    recipe, expected = row["original_recipe"], row["initial"]
    created = run.call([creation(run.wire, recipe), alias(run.wire, run.wire.reference(1), len(recipe["shape"]))], label="create-root-and-real-alias")
    root, alias_handle = (entry["value"] for entry in created)
    c.need(root != alias_handle and all(not value["payload"] for value in created), "separate real Tensor handles and no hidden results")
    source = root if source_kind == "root" else alias_handle
    before, population = observe(run, [root, alias_handle], expected, root=root, alias_handle=alias_handle, label="initial")
    identity = {h: {key: tensor[key] for key in ("token", "node", "incarnation", "storage", "version_handle", "geometry_hold", "geometry_storage", "base_handle")}
                for h, tensor in population.items()}
    events = []
    for event in row["events"]:
        success = event["status"] == "success"
        label = "iteration-" + str(event["iteration"])
        results = run.call([command(source, ACTION[row["operator"]])], label=label + "-inplace", error=0 if success else 7)
        if success:
            c.need(results == [dict(opcode=60028, value=source, payload=b"")],
                   "successful in-place command returns the same canonical public Tensor and nothing else")
        after, population = observe(run, [root, alias_handle], event["after"], root=root, alias_handle=alias_handle, label=label)
        current_identity = {h: {key: tensor[key] for key in identity[h]} for h, tensor in population.items()}
        c.need(current_identity == identity, "both exact Tensor, Storage, Version, geometry and alias identities stay unchanged")
        events.append(dict(iteration=event["iteration"], reference_status=event["status"],
            expected_status=0 if success else 7, complete_mutation=mutation(before, after, run.observer, source, event["after"], success)))
        before, expected = after, event["after"]
    run.call([(147, 1, 5, root)], label="release-original-public-root")
    run.call([command(root, ACTION[row["operator"]])], label="released-root-is-inaccessible", error=1)
    final, population = observe(run, [alias_handle], row["alias_after_parent_release"], root=root,
        alias_handle=alias_handle, label="retained-alias", root_public=False)
    c.need(population[root]["public_count"] == 0 and population[root]["view_children"] == 1
           and population[alias_handle]["public_count"] == 1, "real private root edge retains all shared data after public release")
    run.call([(147, 1, 5, alias_handle)], label="release-final-alias")
    empty = run.owner("all-descriptors-storage-version-and-edges-reclaimed")
    run.observer.Memory(empty["bytes"]).population([], [])
    return dict(id=row["id"], operator=row["operator"], source_kind=source_kind,
        complete_reference_sha256=c.sha(json.dumps(row, sort_keys=True, separators=(",", ":")).encode()),
        events=events, actual_matching_calls=len(events),
        identity=identity, shared_alias_survives_root_release=True, all_live_rows_reclaimed=True,
        complete_initial_owner_sha256=events[0]["complete_mutation"]["original_owner_sha256"],
        complete_retained_owner_sha256=c.sha(final["bytes"]), complete_final_owner_sha256=c.sha(empty["bytes"]),
        status="PASS_LITERAL_ACTUAL_INPLACE_AND_ALL_OWNER_FIELDS")


def population(rows):
    c.need(len(rows) == 578, "all original actual records")
    result = [(row, "root") for row in rows]
    result += [(row, "view") for row in rows if row["id"].startswith("d") or row["id"] in ("bool-scalar-000", "bool-scalar-255")]
    c.need(len(result) == 630 and sum(kind == "view" for _, kind in result) == 52,
           "all 578 original root sessions and 52 explicit real-view source sessions")
    return result
