"""Fixed3104 actual typed triangle VJP recipes; preserve original3040 and add64 same-leaf first-binding orders."""
import hashlib
import json
import math
import struct

TOTAL = 3104
CORE_TOTAL = 3040
CHUNK = 16
SESSIONS = 194
KINDS = ("leaf", "legacy221", "legacy218", "mixed")
COUNTS = (1, 2, 15, 16, 31, 32, 33, 63, 64, 65)
BACKWARDS = 8
NEW_BACKWARDS = 6
LEGACY_BACKWARDS = 2


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def contiguous(shape):
    result = [0] * len(shape)
    count = 1
    for index in range(len(shape) - 1, -1, -1):
        result[index] = count
        count *= shape[index]
    return result


def shape(rank, count, matrix=None):
    assert 5 <= rank <= 64 and count > 0
    if matrix is None:
        return [1] * (rank - 1) + [count]
    assert len(matrix) == 2 and math.prod(matrix) == count
    return [1] * (rank - 2) + list(matrix)


def words(dtype, count, shift=0, ieee=False):
    assert dtype in (5, 6)
    finite = ([0x3c00, 0xbc00, 0x7bff, 0xfbff, 1, 0x8001,
               0x8000, 0, 0x3555, 0xb556, 0x0400, 0x8400]
              if dtype == 5 else
              [0x3f80, 0xbf80, 0x7f7f, 0xff7f, 1, 0x8001,
               0x8000, 0, 0x3eab, 0xbeac, 0x0080, 0x8080])
    special = ([0x7c01, 0xfe02, 0x7e03, 0xfc00, 0x7c00, 0, 0x8000, 0x7bff,
                0xfe11, 0x7c12, 0x3c00, 0x7c00, 0xfc00, 0x8000, 0x8000, 0x7bff]
               if dtype == 5 else
               [0x7f81, 0xffc2, 0x7fc3, 0xff80, 0x7f80, 0, 0x8000, 0x7f7f,
                0xffd1, 0x7f92, 0x3f80, 0x7f80, 0xff80, 0x8000, 0x8000, 0x7f7f])
    pool = special if ieee else finite
    return [pool[(index + shift) % len(pool)] for index in range(count)]


def descriptor(dtype, geometry, values, *, offset=0, factor=1, guards=False):
    count = math.prod(geometry)
    assert len(values) == count and factor in (1, 2)
    steps = [value * factor for value in contiguous(geometry)]
    if guards:
        assert offset == 1
        physical = [0x1234] + [0x4567] * (count * factor) + [0x3210]
        for index, value in enumerate(values):
            physical[offset + factor * index] = value
    else:
        assert offset == 0 and factor == 1
        physical = list(values)
    return dict(dtype=dtype, width=2, shape=list(geometry), strides=steps,
                offset=offset, storage_elements=len(physical),
                physical_hex=struct.pack("<" + "H" * len(physical), *physical).hex())


def make(index, category, dtype, rank, kind, action, diagonal,
         *, count=6, matrix=(2, 3), view_depth=3, triangle_depth=1,
         ieee=False, exhaustive=False, seed_factor=1):
    if kind == "leaf":
        view_depth = 0
    assert kind in KINDS and 0 <= view_depth <= (8 if kind == "legacy218" else 64)
    assert 1 <= triangle_depth <= 64 and action in (1, 2)
    base_count = count + 2 * view_depth
    base_shape = shape(rank, base_count, matrix if not view_depth else None)
    source_values = words(dtype, base_count, index % 12, ieee=ieee)
    if exhaustive:
        source_values = [value & 0xffff for value in range(base_count)]
    root = descriptor(dtype, base_shape, source_values)
    views = []
    for step in range(view_depth):
        remaining = base_count - 2 * (step + 1)
        dimensions = shape(rank, remaining, matrix if step + 1 == view_depth else None)
        engine = (221 if kind == "legacy221" else 218 if kind == "legacy218" else
                  217 if step % 2 == 0 else 221)
        views.append(dict(name=f"view{step}", engine=engine, scoped=kind == "mixed",
                          shape=dimensions, strides=contiguous(dimensions), offset=step + 1))
    result_shape = views[-1]["shape"] if views else base_shape
    triangles = [dict(name=f"triangle{step}", action=action if step % 2 == 0 else 3 - action,
                      diagonal=str(diagonal if step % 2 == 0 else -diagonal))
                 for step in range(triangle_depth)]
    seed_values = ([list(range(65536)), [(value + 32768) & 0xffff for value in range(65536)]]
                   if exhaustive else [words(dtype, count, 0, ieee), words(dtype, count, 8, ieee)])
    seeds = [descriptor(dtype, result_shape, value, offset=1, factor=seed_factor, guards=True)
             for value in seed_values]
    compat_seed = descriptor(dtype, base_shape, words(dtype, base_count, 3, ieee),
                             offset=1, factor=1, guards=True)
    return dict(index=index, id=f"typed-triangle-{index:04d}-{category}-{dtype}-r{rank}-{kind}-{action}",
        category=category, dtype=dtype, rank=rank, kind=kind,
        input=root, views=views, triangles=triangles, seeds=seeds, compat_seed=compat_seed,
        compat_view=dict(shape=base_shape, strides=contiguous(base_shape), offset=0),
        compatibility_view_opcode=221, compatibility_backward_version=1,
        forward_opcode=60011, forward_version=2,
        backward_opcodes=[217, 221, 221, 217, 221, 221, 217, 221],
        backward_versions=[3, 3, 1, 3, 3, 1, 3, 3],
        backward_targets=["result", "result", "compat", "result", "result", "compat", "result", "result"],
        seed_indices=[0, 1, 2, 0, 1, 2, 0, 1],
        keeps=[1] * BACKWARDS, lifetime="gradient_first" if index % 2 == 0 else "graph_first",
        reverse_intermediates=index % 4 >= 2, exhaustive_raw16=exhaustive,
        native_domain="supported_typed_triangle_v2_retained_graph",
        old_interface_domains_preserved=True)


def cases():
    result = []
    for dtype in (5, 6):
        for rank in range(5, 65):
            for kind in KINDS:
                for action in (1, 2):
                    for diagonal in (-1, 0, 1):
                        result.append(make(len(result), "rank", dtype, rank, kind, action, diagonal,
                            triangle_depth=1 + rank % 2, seed_factor=1 + (rank + action) % 2))
    for dtype in (5, 6):
        for kind in KINDS:
            for depth in (1, 2, 4, 8, 32, 64):
                for action in (1, 2):
                    result.append(make(len(result), "depth", dtype, 5 + depth % 60, kind, action, 0,
                        count=4, matrix=(2, 2), view_depth=min(depth, 8) if kind == "legacy218" else depth,
                        triangle_depth=depth, seed_factor=1 + action % 2))
    for dtype in (5, 6):
        for count in COUNTS:
            for action in (1, 2):
                result.append(make(len(result), "ieee-vector-boundary", dtype, 5 if count % 2 == 0 else 64,
                    "legacy221" if action == 1 else "mixed", action, 0,
                    count=count, matrix=(1, count), ieee=True, seed_factor=2))
    for dtype in (5, 6):
        for kind in ("leaf", "mixed"):
            for action in (1, 2):
                for diagonal in (-257, 0, 257):
                    result.append(make(len(result), "all65536", dtype, 5, kind, action, diagonal,
                        count=65536, matrix=(256, 256), view_depth=2, exhaustive=True))
    assert len(result) == CORE_TOTAL
    for dtype in (5, 6):
        for action in (1, 2):
            for singleton_layout in ("canonical", "noncanonical"):
                for first in ("direct", "view"):
                    for rank in (5, 64):
                        for ieee in (False, True):
                            count, matrix = (6, (2, 3)) if rank == 5 else (33, (3, 11))
                            row = make(len(result), "shared-first-binding", dtype, rank, "leaf", action, 0,
                                count=count, matrix=matrix, triangle_depth=2 if rank == 5 else 1,
                                ieee=ieee, seed_factor=2)
                            if singleton_layout == "noncanonical":
                                row["input"]["strides"][0] = (1 << 63) - 1
                                row["input"]["strides"][1] = 7
                            row["singleton_layout"] = singleton_layout
                            row["first_binding_order"] = first + "-then-" + ("view" if first == "direct" else "direct")
                            row["compat_triangle"] = dict(name="compat_triangle", action=3 - action, diagonal="0")
                            row["backward_targets"] = (
                                ["result", "view_triangle", "compat", "result",
                                 "view_triangle", "compat", "result", "view_triangle"]
                                if first == "direct" else
                                ["view_triangle", "result", "compat", "view_triangle",
                                 "result", "compat", "view_triangle", "result"])
                            result.append(row)
    assert len(result) == TOTAL and [row["index"] for row in result] == list(range(TOTAL))
    assert len({row["id"] for row in result}) == TOTAL
    assert {category: sum(row["category"] == category for row in result) for category in
            ("rank", "depth", "ieee-vector-boundary", "all65536", "shared-first-binding")} == dict(
                rank=2880, depth=96, **{"ieee-vector-boundary": 40, "all65536": 24, "shared-first-binding": 64})
    assert TOTAL // CHUNK == SESSIONS and TOTAL % CHUNK == 0
    return result


def graph_names(row):
    return ["root", "compat", *(view["name"] for view in row["views"]),
            *(triangle["name"] for triangle in row["triangles"]),
            *(["compat_triangle"] if "compat_triangle" in row else [])]


def result_name(row):
    return row["triangles"][-1]["name"]


def target_name(row, index):
    target = row["backward_targets"][index]
    assert target in ("result", "compat", "view_triangle")
    return result_name(row) if target == "result" else "compat" if target == "compat" else "compat_triangle"


def terminal_names(row):
    return [result_name(row), *(["compat_triangle"] if "compat_triangle" in row else [])]


def phase_names(row):
    names = ["constructed", *(f"backward-{index}" for index in range(4)),
             "cleared-root", "backward-4", "backward-5", "old-gradient-release",
             "root-public-release", "backward-6", "intermediate-public-release", "backward-7"]
    names.extend(["new-gradient-release", "graph-public-release"] if row["lifetime"] == "gradient_first"
                 else ["graph-public-release", "new-gradient-release"])
    names.append("seeds-release")
    assert len(names) == 16
    return names


def coverage(rows):
    assert rows == cases()
    return dict(cases=TOTAL, native_sessions=SESSIONS, actual_lifetime_phases=16 * TOTAL,
        backward_calls=BACKWARDS * TOTAL, new_typed_backward_calls=NEW_BACKWARDS * TOTAL,
        original221_backward_calls=LEGACY_BACKWARDS * TOTAL,
        ranks=list(range(5, 65)), dtypes=[5, 6], parent_kinds=list(KINDS),
        actions=[1, 2], triangle_depths=[1, 2, 4, 8, 32, 64],
        old218_depth_bound=8, old221_and_scoped_mixed_depth_bound=64,
        exhaustive_cases=24, exhaustive_seed_patterns_each_case=65536,
        complete_original3040_recipes_preserved=True, same_leaf_first_binding_cases=64,
        same_leaf_direct_then_view=32, same_leaf_view_then_direct=32,
        same_leaf_positive_noncanonical_singleton_cases=32,
        actual_reference_required_for_every_case=True,
        native_public_gradient_handle_count_is_binary=True,
        native_and_Python_wrapper_reference_counts_not_equated=True,
        original_interface_assertions_not_reclassified=True)
