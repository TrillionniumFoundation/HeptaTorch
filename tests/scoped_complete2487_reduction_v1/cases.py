"""Complete original geometries, explicit Int32 data and independent 60016 requests."""
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
MASK = (1 << 64) - 1
ACTIONS = {1: "sum", 2: "prod", 3: "amin", 4: "amax"}
POPULATION = dict(cases=3086, regular_calls=325275, original_selections=306330,
                  omitted_and_empty_tuple_calls=18945, invalid_axis_calls=2060,
                  unsupported_overloads=39, successes=321811, empty_errors=3464)


def module(name):
    spec = importlib.util.spec_from_file_location("int32_reduction_" + name, HERE / (name + ".py"))
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


base, dim, multi = (module(name) for name in ("base_cases", "dim_cases", "multi_cases"))
geometry, data, digest, alias_recipe = base.geometry, base.data, base.digest, base.alias_recipe


def cases():
    rows = []
    for family, source in (("all", base), ("dim", dim), ("multi", multi)):
        for row in source.cases():
            rows.append(dict(row, original_id=row["id"], id=family + "-" + row["id"], family=family))
    if len(rows) != 3086 or len({r["id"] for r in rows}) != 3086:
        raise AssertionError("all three complete original geometry populations")
    return rows


def expand(action, dims, keepdim):
    return [dict(action=action, name=ACTIONS[action], dims=dims, keepdim=bool(keepdim), dtype=dtype)
            for dtype in ((0, 2, 7) if action in (1, 2) else (0,))]


def requests(row):
    family = row["family"]
    result = []
    if family == "all":
        for action in ACTIONS:
            result.extend(expand(action, None, False))
        for action in (1, 3, 4):
            result.extend(expand(action, None, True))
        for keep in (False, True):
            for action in (1, 3, 4):
                result.extend(expand(action, [], keep))
    elif family == "dim":
        for request in dim.requests(row):
            result.extend(expand(request["action"], [request["dim"]], request["keepdim"]))
    elif family == "multi":
        for request in multi.requests(row):
            result.extend(expand(request["action"], request["dims"], request["keepdim"]))
    else:
        raise AssertionError(family)
    return result


def invalid_requests(row):
    result = []
    rank = len(row["shape"])
    if row["family"] == "dim" and rank in (0, 1, 5, 64) and row["layout"] in ("dense", "multiple-empty"):
        for axis in dim.invalid_axes(rank):
            for action in ACTIONS:
                for keep in (False, True):
                    result.extend(expand(action, [axis], keep))
    elif row["family"] == "multi":
        for request in multi.invalid_requests(row):
            result.extend(expand(request["action"], request["dims"], request["keepdim"]))
    return result


def unsupported_requests():
    requests = []
    for rank in (0, 5, 64):
        row = base.recipe(rank, "dense", "mixed")
        row.update(family="all", original_id=row["id"], id="all-" + row["id"])
        for dims, keep in ((None, True), ([], False), ([0, -1], False)):
            for request in expand(2, dims, keep):
                requests.append(dict(input_id=row["id"], request=request))
        for action in (3, 4):
            for dtype in (2, 7):
                requests.append(dict(input_id=row["id"], request=dict(
                    action=action, name=ACTIONS[action], dims=None, keepdim=False, dtype=dtype)))
    if len(requests) != 39:
        raise AssertionError("every unsupported public overload")
    return requests


def command(wire, handle, request):
    dims = request["dims"]
    count = MASK if dims is None else len(dims)
    payload = wire.Payload(struct.pack("<" + "Q" * count, *(axis & MASK for axis in dims))) if dims else 0
    return (60016, 1, request["action"], handle, request["dtype"], count, payload, int(request["keepdim"]))


def request_key(request):
    return tuple(request[k] if k != "dims" else None if request[k] is None else tuple(request[k])
                 for k in ("action", "dtype", "dims", "keepdim"))


def physical_key(row):
    return (row["dtype"], tuple(row["shape"]), tuple(row["strides"]), row["offset"],
            row["storage_elements"], row["physical_hex"])


def oracle_key(row, request):
    return physical_key(row) + request_key(request)


def selected_lifetime(row):
    return len(row["shape"]) in (0, 5, 32, 64) and row["layout"] == "dense"
