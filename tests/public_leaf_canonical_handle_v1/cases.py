"""One unchanged success contract for the original and corrected native leaf images."""
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "88a50503bdc7c8e224d932347b695557f57d982c33a0c9d02e83205903ba7777":
    raise AssertionError("complete paired common source")
_spec = importlib.util.spec_from_file_location("leaf_paired_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
need = common.need
wire, observer, cas = common.framework()
WIDTH = {0:4, 4:8, 5:2, 6:2, 1:1, 2:8}
SCENARIOS = ("direct", "same_frame_ref1", "repeated_ref1", "chain_ref2",
             "nonfirst_ordinal", "existing_chain", "fresh_rollback", "existing_rollback")


def recipes():
    shapes = [
        ("scalar", [], [], 0, 1),
        ("contiguous", [2,3], [3,1], 0, 6),
        ("noncontiguous_offset", [2,3], [4,1], 1, 8),
        ("rank5", [1,1,1,2,2], [4,4,4,2,1], 0, 4),
        ("rank64", [1] * 64, [1] * 64, 0, 1),
    ]
    result = []
    for dtype in (0,4,5,6):
        for name, shape, strides, offset, count in shapes:
            chunks = []
            for number in range(1, count + 1):
                if dtype == 6:
                    chunks.append(struct.pack("<f", float(number))[2:])
                else:
                    chunks.append(struct.pack({0:"<f",4:"<d",5:"<e"}[dtype], float(number)))
            result.append(dict(id=str(dtype) + ":" + name, dtype=dtype, shape=shape,
                strides=strides, offset=offset, storage_elements=count,
                physical_hex=b"".join(chunks).hex()))
    need(len(result) == 20 and len({row["id"] for row in result}) == 20, "entire fixed20 recipe population")
    return result


def logical(row):
    raw = bytes.fromhex(row["physical_hex"])
    width = WIDTH[row["dtype"]]
    need(len(raw) == width * row["storage_elements"], "complete physical input bytes")
    chunks = []
    for coordinates in itertools.product(*(range(size) for size in row["shape"])):
        at = width * (row["offset"] + sum(index * stride for index, stride in zip(coordinates, row["strides"])))
        need(0 <= at <= len(raw) - width, "independent input address bound")
        chunks.append(raw[at:at+width])
    return b"".join(chunks)


def create(row):
    words = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
             *row["shape"], *row["strides"]]
    geometry = struct.pack("<" + "Q" * len(words), *words)
    raw = bytes.fromhex(row["physical_hex"])
    return (147,1,1,wire.Payload(geometry),len(geometry),wire.Payload(raw),len(raw),0)


def enable(handle):
    return (202,1,1,handle,0,0,0,0)


def invalid():
    return (202,2,1,0,0,0,0,0)


def successful(frame):
    return frame["actual_status"] == 0


def canonical_token(handle):
    return type(handle) is int and handle >> 32 > 0 and (handle >> 24 & 255) == 1 and handle & 0xffffff != 0


def state(owner, owned):
    memory = observer.Memory(owner["bytes"])
    actual = memory.population(list(owned), list(owned))
    for handle, (row, requires) in owned.items():
        tensor = actual[handle]
        need(canonical_token(handle), "real canonical Tensor token, not a request-local marker")
        for key, expected in dict(dtype=row["dtype"], shape=row["shape"], strides=row["strides"],
                offset=row["offset"], numel=math.prod(row["shape"]), width=WIDTH[row["dtype"]],
                storage_bytes=WIDTH[row["dtype"]] * row["storage_elements"],
                physical_hex=row["physical_hex"], logical_hex=logical(row).hex(),
                version=0, requires_grad=requires, is_view=False, base_handle=0).items():
            need(tensor[key] == expected, (row["id"], key, tensor[key], expected))
    return memory, actual


def observe(run, handle, row, requires, label, owned=None):
    owned = {handle:(row,requires)} if owned is None else owned
    frame = run.call([(202 if requires else 147,1,2,handle),
                      (202 if requires else 147,1,3,handle)], label)
    before, after = frame["before"], frame["after"]
    need(before["bytes"] == after["bytes"] and before["length"] == after["length"]
         and before["live"] == after["live"] == 1 and after["pointer"] != 0,
         "successful query/read preserves every Owner byte and live extent across clone commit")
    memory, actual = state(after, owned)
    tensor = actual[handle]
    words = [1,tensor["dtype"],tensor["rank"],tensor["numel"],tensor["offset"],
             tensor["storage_bytes"] // tensor["width"],tensor["storage"],tensor["version_handle"],
             tensor["version"],int(tensor["requires_grad"]),int(tensor["is_view"]),
             tensor["base_handle"],tensor["geometry_hold"],tensor["geometry_bytes"],
             *tensor["shape"],*tensor["strides"]]
    query, read = frame["replies"]
    need(query["value"] == read["value"] == handle
         and query["payload"] == struct.pack("<" + "Q" * len(words), *words)
         and read["payload"] == logical(row),
         "all public metadata and logical bytes equal complete independent physical leaf evidence")
    return memory, actual


def delta(frame, handle, row, before_requires):
    memory, actual = state(frame["before"], {handle:(row,before_requires)})
    expected = bytearray(frame["before"]["bytes"])
    node = actual[handle]["node"]
    page = memory.q(4096 + (node >> 8) * 8)
    offset = memory.start + (page & ((1 << 63) - 1)) + (node & 255) * 672 + 32
    struct.pack_into("<Q", expected, offset, 1)
    need(bytes(expected) == frame["after"]["bytes"]
         and frame["before"]["length"] == frame["after"]["length"],
         "every Owner byte unchanged except the original requires-grad word")
    state(frame["after"], {handle:(row,True)})


def new(run, row, label):
    frame = run.call([create(row)], label)
    handle = frame["replies"][0]["value"]
    need(canonical_token(handle) and not frame["replies"][0]["payload"], "actual constructor canonical token")
    state(frame["after"], {handle:(row,False)})
    return handle


def literal(run, handle, row, before_requires, label):
    frame = run.call([enable(handle)], label)
    need(frame["replies"][0]["value"] == handle and frame["replies"][0]["payload"] == b"",
         "literal requires-grad success returns exactly its original token")
    delta(frame, handle, row, before_requires)
    return frame


def release(run, owned, label):
    frame = run.call([(202,1,4,h) if requires else (147,1,5,h)
                      for h, (_,requires) in owned.items()], label)
    need(all(reply["value"] == 1 and reply["payload"] == b"" for reply in frame["replies"]),
         "all exact native release acknowledgements")
    observer.Memory(frame["after"]["bytes"]).population([], [])
    for handle in owned:
        run.call([enable(handle)], label + ":stale:" + str(handle), expected=1)


def contract(frame, expected_values):
    actual = frame["replies"]
    value_ok = successful(frame) and expected_values is not None and [x["value"] for x in actual] == expected_values
    payload_ok = successful(frame) and all(x["payload"] == b"" for x in actual)
    return dict(required_status=0, actual_status=frame["actual_status"],
        expected_values=expected_values, actual_values=[x["value"] for x in actual],
        actual_payload_hex=[x["payload"].hex() for x in actual],
        canonical_values=bool(value_ok), empty_payloads=bool(payload_ok),
        contract_satisfied=bool(value_ok and payload_ok), native_frame=frame["frame"],
        host_projection_used=False)

def execute(run, row, scenario):
    label = row["id"] + ":" + scenario
    result = None
    if scenario == "direct":
        handle = new(run, row, label + ":create")
        observe(run, handle, row, False, label + ":plain")
        frame = literal(run, handle, row, False, label + ":enable")
        result = contract(frame, [handle])
        repeat = literal(run, handle, row, True, label + ":repeat")
        result["repeated_literal"] = contract(repeat, [handle])
        observe(run, handle, row, True, label + ":leaf")
        release(run, {handle:(row,True)}, label + ":release")
    elif scenario in ("same_frame_ref1", "repeated_ref1", "chain_ref2", "nonfirst_ordinal"):
        if scenario == "same_frame_ref1":
            commands = [create(row), enable(wire.reference(1))]
        elif scenario == "repeated_ref1":
            commands = [create(row), enable(wire.reference(1)), enable(wire.reference(1))]
        elif scenario == "chain_ref2":
            commands = [create(row), enable(wire.reference(1)), enable(wire.reference(2))]
        else:
            commands = [create(row), create(row), enable(wire.reference(2)), enable(wire.reference(3))]
        frame = run.call(commands, label + ":target", observe=True)
        need(frame["actual_status"] in (0,1), "recorded canonical-return contract or missing-reference counterexample")
        if successful(frame):
            if scenario == "nonfirst_ordinal":
                other, handle = [reply["value"] for reply in frame["replies"][:2]]
                need(other != handle, "two separately owned public Tensor identities")
                owned = {other:(row,False), handle:(row,True)}
                expected = [other,handle,handle,handle]
                observe(run, other, row, False, label + ":other", owned)
            else:
                handle = frame["replies"][0]["value"]
                owned = {handle:(row,True)}
                expected = [handle] * len(commands)
            result = contract(frame, expected)
            state(frame["after"], owned)
            observe(run, handle, row, True, label + ":leaf", owned)
            release(run, owned, label + ":release")
        else:
            result = contract(frame, None)
            need(frame["before"] == frame["after"], "actual failed reference chain fully rolls back")
            handle = new(run, row, label + ":recovery-create")
            literal(run, handle, row, False, label + ":recovery-enable")
            observe(run, handle, row, True, label + ":recovery-leaf")
            release(run, {handle:(row,True)}, label + ":recovery-release")
    elif scenario == "existing_chain":
        handle = new(run, row, label + ":create")
        literal(run, handle, row, False, label + ":first-enable")
        frame = run.call([enable(handle),enable(wire.reference(1)),enable(wire.reference(2))],
                         label + ":target", observe=True)
        need(frame["actual_status"] in (0,1), "actual existing-leaf result chain")
        result = contract(frame, [handle,handle,handle])
        if successful(frame):
            delta(frame, handle, row, True)
        else:
            need(frame["before"] == frame["after"], "failed existing reference chain preserves all Owner state")
        literal(run, handle, row, True, label + ":recovery-repeat")
        observe(run, handle, row, True, label + ":leaf")
        release(run, {handle:(row,True)}, label + ":release")
    elif scenario == "fresh_rollback":
        frame = run.call([create(row),enable(wire.reference(1)),invalid()],
                         label + ":late-invalid", expected=7)
        need(frame["before"] == frame["after"], "fresh tensor and requires-grad publication fully rolled back")
        handle = new(run, row, label + ":recovery-create")
        enabled = literal(run, handle, row, False, label + ":recovery-enable")
        result = contract(enabled, [handle])
        result["actual_late_failure_status"] = frame["actual_status"]
        observe(run, handle, row, True, label + ":leaf")
        release(run, {handle:(row,True)}, label + ":release")
    elif scenario == "existing_rollback":
        handle = new(run, row, label + ":create")
        frame = run.call([enable(handle),invalid()], label + ":late-invalid", expected=7)
        need(frame["before"] == frame["after"], "preexisting plain tensor's requires-grad mutation rolled back")
        observe(run, handle, row, False, label + ":still-plain")
        enabled = literal(run, handle, row, False, label + ":recovery-enable")
        literal(run, handle, row, True, label + ":recovery-repeat")
        result = contract(enabled, [handle])
        result["actual_late_failure_status"] = frame["actual_status"]
        observe(run, handle, row, True, label + ":leaf")
        release(run, {handle:(row,True)}, label + ":release")
    else:
        raise AssertionError("unknown exact scenario")
    return dict(id=label, recipe=row, scenario=scenario, **result)


def controls(run):
    records = []
    def refused(label, command, status):
        frame = run.call([command], "guard:" + label, expected=status)
        need(frame["before"] == frame["after"], "complete guard Owner/pointer rollback")
        records.append(dict(id=label, expected_status=status, actual_status=frame["actual_status"],
                            frame=frame["frame"], complete_owner_rollback=True))
    for label, command, status in (
        ("version0", (202,0,1,0),7), ("version2", (202,2,1,0),7),
        ("action0", (202,1,0,0),7), ("action6", (202,1,6,0),7),
        ("reserved4", (202,1,1,0,1,0,0,0),7),
        ("reserved5", (202,1,1,0,0,1,0,0),7),
        ("reserved6", (202,1,1,0,0,0,1,0),7),
        ("reserved7", (202,1,1,0,0,0,0,1),7),
        ("missing0", enable(0),1), ("unbound-reference1", enable(wire.reference(1)),1),
    ):
        refused(label, command, status)
    for dtype in (1,2):
        raw = bytes([1]) * 3 if dtype == 1 else struct.pack("<3q",1,2,3)
        row = dict(id="guard-dtype-" + str(dtype), dtype=dtype, shape=[3], strides=[1],
                   offset=0, storage_elements=3, physical_hex=raw.hex())
        handle = new(run, row, row["id"] + ":create")
        refused(row["id"], enable(handle), 5)
        observe(run, handle, row, False, row["id"] + ":unchanged")
        release(run, {handle:(row,False)}, row["id"] + ":release")
    for row in [item for item in recipes() if item["id"].endswith(":contiguous")]:
        label = "guard-view-" + str(row["dtype"])
        root = new(run, row, label + ":root")
        sizes = struct.pack("<2q",*row["shape"])
        frame = run.call([(225,1,1,root,wire.Payload(sizes),2,0,0)], label + ":create")
        view = frame["replies"][0]["value"]
        need(canonical_token(view) and view != root, "actual separately owned true view")
        memory = observer.Memory(frame["after"]["bytes"])
        tensors = memory.population([root,view],[root,view])
        need(tensors[view]["is_view"] is True and tensors[view]["base_handle"] == root,
             "guard targets a real nonleaf view of the original public root")
        refused(label, enable(view), 5)
        observer.Memory(run.owner(label + ":unchanged")["bytes"]).population([root,view],[root,view])
        release(run, {view:(row,False),root:(row,False)}, label + ":release")
    need(len(records) == 16, "entire exact16 fixed native admission guards")
    return records


def run_all(run):
    rows = [execute(run,row,scenario) for row in recipes() for scenario in SCENARIOS]
    guards = controls(run)
    need(len(rows) == 160 and len({row["id"] for row in rows}) == 160,
         "complete20 recipes by8 actual native scenarios")
    return dict(recipes=recipes(), cases=rows, controls=guards,
        primary_cases=160, fixed_admission_controls=16,
        contract_passes=sum(row["contract_satisfied"] for row in rows),
        contract_counterexamples=[row["id"] for row in rows if not row["contract_satisfied"]])
