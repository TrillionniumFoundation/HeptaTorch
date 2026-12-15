"""Frozen raw input population for triangular out= and in-place observations.

The bounded contract and the separate overlap diagnostics are chosen before
either Torch or new native execution. No result or mask value is calculated.
Every diagnostic stays in the population even when it exposes an open gap.
"""
import hashlib
import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_triangle_v1/cases.py"
ORIGINAL_SHA = "90ff2154d1ba195afad894e42bcf2d5885c5b4cfca15712cedbd5b0e00acf9b1"
PLANNED = 6660
BOUNDED = 5580
DIAGNOSTIC = 1080
POPULATION = "69f8200e767b15b031165c731d3c3d7d365a7017bf4d838d276e34305cd90994"
DIAGONALS = (-(1 << 63), -3, -1, 0, 1, 4, (1 << 63) - 1)
EXTREMES = (-(1 << 63), 0, (1 << 63) - 1)
LAYOUTS = ("contiguous", "transposed", "gapped")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def original():
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
        raise ValueError("entire frozen six-dtype raw fixture producer")
    spec = importlib.util.spec_from_file_location("triangle_write_raw_fixture", ORIGINAL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if ORIGINAL.read_bytes() != raw:
        raise ValueError("original raw fixture producer unchanged")
    return module


def geometry(helper, shape, layout):
    strides = helper.contiguous(shape)
    offset = 1
    if layout == "transposed":
        order = list(shape)
        order[-2], order[-1] = order[-1], order[-2]
        strides = helper.contiguous(order)
        strides[-2], strides[-1] = strides[-1], strides[-2]
    elif layout == "gapped":
        strides = [3 * stride for stride in strides]
        offset = 2
    elif layout == "zero-row":
        strides[-2] = 0
    elif layout == "zero-column":
        strides[-1] = 0
    elif layout == "all-zero":
        strides = [0] * len(shape)
    elif layout == "overlap":
        strides = [1] * len(shape)
    elif layout != "contiguous":
        raise ValueError("explicit fixture layout")
    return strides, offset


def operand(helper, dtype, shape, layout, phase, raw_bool=False):
    strides, offset = geometry(helper, shape, layout)
    value = helper.operand(dtype, shape, strides, offset, phase)
    if raw_bool:
        if dtype != 1:
            raise ValueError("raw Bool category has Bool dtype")
        pattern = (0, 1, 2, 127, 128, 255, 3, 254)
        value["physical_hex"] = bytes(pattern[(index + phase) % len(pattern)]
                                      for index in range(value["storage_elements"])).hex()
    return value


def shape_for(rank, rows=3, columns=5):
    shape = [1] * (rank - 2) + [rows, columns]
    if rank > 2:
        shape[0] = 2
    return shape


def recipes():
    helper = original()
    result = []

    def add(category, dtype, rank, action, mode, diagonal, source_layout="contiguous",
            destination_layout="contiguous", shape=None, alias="separate",
            source_view=False, destination_view=False, raw_bool=False, bounded=True):
        shape = shape_for(rank) if shape is None else list(shape)
        phase = len(result)
        source = operand(helper, dtype, shape, source_layout, phase, raw_bool)
        if mode == "inplace":
            alias = "same-object"
            destination = dict(source)
            destination_view = source_view
            destination_layout = source_layout
        elif alias == "separate":
            destination = operand(helper, dtype, shape, destination_layout, phase + 5, raw_bool)
        elif alias in ("same-object", "identity-view"):
            destination = dict(source)
            destination_view = source_view if alias == "same-object" else True
        elif alias == "partial-alias":
            destination = dict(source, offset=source["offset"] + 1)
            destination_view = True
        elif alias == "transpose-alias":
            target_strides = list(source["strides"])
            target_strides[-2], target_strides[-1] = target_strides[-1], target_strides[-2]
            destination = dict(source, strides=target_strides)
            destination_view = True
        else:
            raise ValueError("explicit output storage relationship")
        if mode not in ("out", "inplace") or rank != len(shape):
            raise ValueError("explicit mode and rank")
        # Check fixtures, not numerical operation results.
        for value in (source, destination):
            count = math.prod(value["shape"])
            end = value["offset"] + 1 + sum((size - 1) * stride
                  for size, stride in zip(value["shape"], value["strides"])) if count else value["offset"]
            if end > value["storage_elements"] or len(bytes.fromhex(value["physical_hex"])) != \
                    value["storage_elements"] * value["width"]:
                raise ValueError("entire raw fixture Storage covers its declared geometry")
        if alias != "separate" and any(source[key] != destination[key] for key in
                                      ("dtype", "width", "storage_elements", "physical_hex")):
            raise ValueError("alias recipes describe the identical complete physical Storage")
        result.append(dict(id=f"{category}-{phase:05d}-d{dtype}-r{rank}-{mode}-a{action}-k{diagonal}",
            category=category, bounded_contract=bounded, mode=mode, action=action,
            diagonal=diagonal, input=source, destination=destination,
            source_layout=source_layout, destination_layout=destination_layout,
            alias=alias, source_retained_view=source_view,
            destination_retained_view=destination_view, raw_bool=raw_bool))

    for rank in range(2, 65):
        if rank in (2, 5, 64):
            continue
        for dtype in helper.DTYPES:
            for action in (1, 2):
                for mode in ("out", "inplace"):
                    index = rank + dtype + action + (mode == "out")
                    add("all-ranks", dtype, rank, action, mode, DIAGONALS[index % 7],
                        LAYOUTS[index % 3], LAYOUTS[(index + 1) % 3],
                        source_view=rank in (8, 32, 63),
                        destination_view=mode == "out" and rank in (16, 33, 62))
    for rank in (2, 5, 64):
        for dtype in helper.DTYPES:
            for action in (1, 2):
                for source_layout in LAYOUTS:
                    for diagonal in DIAGONALS:
                        add("layout-diagonal", dtype, rank, action, "inplace", diagonal, source_layout)
                        for destination_layout in LAYOUTS:
                            add("layout-diagonal", dtype, rank, action, "out", diagonal,
                                source_layout, destination_layout)
    for rank in (2, 5, 64):
        for dtype in helper.DTYPES:
            for action in (1, 2):
                for mode in ("out", "inplace"):
                    for topology in range(3):
                        shape = shape_for(rank)
                        if topology == 0:
                            shape[-2] = 0
                        elif topology == 1:
                            shape[-1] = 0
                        elif rank == 2:
                            shape[-2:] = [0, 0]
                        else:
                            shape[0] = 0
                        index = dtype + action + topology + (mode == "out")
                        add("empty", dtype, rank, action, mode, EXTREMES[index % 3],
                            LAYOUTS[index % 3], LAYOUTS[(index + 1) % 3], shape=shape,
                            source_view=topology == 2, destination_view=mode == "out" and topology == 1)
    for rank in (2, 5, 64):
        for dtype in helper.DTYPES:
            for action in (1, 2):
                for alias in ("same-object", "identity-view"):
                    for diagonal in EXTREMES:
                        index = dtype + rank + action
                        add("alias-out", dtype, rank, action, "out", diagonal, LAYOUTS[index % 3],
                            LAYOUTS[index % 3], alias=alias)
                for diagonal in EXTREMES:
                    add("inplace-retained-view", dtype, rank, action, "inplace", diagonal,
                        LAYOUTS[(dtype + rank + action) % 3], source_view=True)
    for rank in (2, 5, 64):
        for columns in (1, 31, 32, 33):
            for action in (1, 2):
                for mode in ("out", "inplace"):
                    for index, layout in enumerate(LAYOUTS):
                        for diagonal in EXTREMES:
                            add("raw-bool-boundaries", 1, rank, action, mode, diagonal, layout,
                                LAYOUTS[(index + 1) % 3], shape=shape_for(rank, 3, columns),
                                source_view=True, destination_view=mode == "out", raw_bool=True)
            for action in (1, 2):
                for alias in ("same-object", "identity-view"):
                    for diagonal in EXTREMES:
                        layout = LAYOUTS[(rank + columns + action) % 3]
                        add("raw-bool-alias", 1, rank, action, "out", diagonal, layout, layout,
                            shape=shape_for(rank, 3, columns), alias=alias, raw_bool=True)
    for rank in (2, 5, 64):
        for dtype in helper.DTYPES:
            for action in (1, 2):
                for mode in ("out", "inplace"):
                    for layout in ("zero-row", "zero-column", "all-zero", "overlap"):
                        for diagonal in EXTREMES:
                            add("diagnostic-internal-overlap", dtype, rank, action, mode, diagonal,
                                layout if mode == "inplace" else "contiguous", layout,
                                bounded=False)
                for alias in ("partial-alias", "transpose-alias"):
                    shape = shape_for(rank, 3, 3 if alias == "transpose-alias" else 5)
                    for diagonal in EXTREMES:
                        add("diagnostic-cross-alias", dtype, rank, action, "out", diagonal,
                            shape=shape, alias=alias, bounded=False)
    return result


def cases():
    rows = recipes()
    if len(rows) != PLANNED or len({row["id"] for row in rows}) != PLANNED \
            or sum(row["bounded_contract"] for row in rows) != BOUNDED \
            or sum(not row["bounded_contract"] for row in rows) != DIAGNOSTIC:
        raise ValueError("entire predefined bounded and diagnostic population")
    if POPULATION is not None and digest(rows) != POPULATION:
        raise ValueError("complete frozen triangular write population changed")
    return rows


def coverage(rows):
    return dict(cases=len(rows), bounded_contract_cases=sum(row["bounded_contract"] for row in rows),
        diagnostic_cases=sum(not row["bounded_contract"] for row in rows),
        dtype_ids=sorted({row["input"]["dtype"] for row in rows}),
        ranks=sorted({len(row["input"]["shape"]) for row in rows}),
        modes={mode: sum(row["mode"] == mode for row in rows) for mode in ("out", "inplace")},
        actions=[1, 2], categories={name: sum(row["category"] == name for row in rows)
            for name in sorted({row["category"] for row in rows})},
        empty_inputs=sum(math.prod(row["input"]["shape"]) == 0 for row in rows),
        signed_minimum_diagonals=sum(row["diagonal"] == -(1 << 63) for row in rows),
        signed_maximum_diagonals=sum(row["diagonal"] == (1 << 63) - 1 for row in rows),
        source_retained_views=sum(row["source_retained_view"] for row in rows),
        destination_retained_views=sum(row["destination_retained_view"] for row in rows),
        raw_bool_cases=sum(row["raw_bool"] for row in rows),
        actual_results_not_inferred=True, diagnostic_cases_may_remain_open=True,
        resize_or_dtype_conversion_qualified=False, autograd_qualified=False)
