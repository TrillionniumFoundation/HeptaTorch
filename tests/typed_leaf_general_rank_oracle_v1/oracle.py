#!/usr/bin/env python3
"""Independent integer specification for a bounded rank64 physical-to-output map.

This is a mathematical oracle, not a native implementation or a Torch result.
The output offset is derived from the complete output geometry, not substituted
with the ordinal of the input element. Allocation/Owner behavior is outside
this pure model and requires the actual native gates.
"""
import argparse
from bisect import bisect_left
import hashlib
from itertools import product
import json
from math import prod
from pathlib import Path
import random
import struct
import sys
import time

MAX_COUNT = 262144
MAX_AVAILABLE = 1 << 29
MAX_I64 = (1 << 63) - 1
HEADER_WORDS = 8
MARKER = 69


def need(ok, message):
    if not ok:
        raise ValueError(message)


def validate(shape, strides, available):
    need(type(shape) is tuple and type(strides) is tuple and len(shape) == len(strides)
         and 1 <= len(shape) <= 64, "the new positive nonempty rank1..64 domain")
    need(all(type(n) is int and n > 0 for n in shape)
         and all(type(s) is int and 0 <= s <= MAX_I64 for s in strides), "whole nonnegative integer geometry")
    need(type(available) is int and 0 < available <= MAX_AVAILABLE, "complete bounded physical storage window")
    count = prod(shape)
    need(1 <= count <= MAX_COUNT, "bounded complete element population")
    need(all(n == 1 or s > 0 for n, s in zip(shape, strides)), "positive strides for all active axes")
    span = sum((n - 1) * s for n, s in zip(shape, strides))
    need(span < available, "the entire physical span lies inside the original storage window")
    need(64 + 16 * count <= 4194368, "the complete table, including its header, fits the admitted bound")
    return count, span


def direct_offsets(shape, strides):
    """Independent Cartesian-product definition; Python integers cannot wrap."""
    return [sum(i * s for i, s in zip(index, strides))
            for index in product(*(range(n) for n in shape))]


def dense_strides(shape, order):
    need(sorted(order) == list(range(len(shape))), "a complete output axis permutation")
    stride, result = 1, [0] * len(shape)
    for axis in reversed(order):
        result[axis] = stride
        stride *= shape[axis]
    return tuple(result)


def incremental_pairs(shape, source_strides, output_strides):
    """Odometer construction, independent of the Cartesian-product definition."""
    coordinates = [0] * len(shape)
    source = target = 0
    result = []
    for _ in range(prod(shape)):
        result.append((source, target + 1))
        for axis in range(len(shape) - 1, -1, -1):
            coordinates[axis] += 1
            source += source_strides[axis]
            target += output_strides[axis]
            if coordinates[axis] < shape[axis]:
                break
            coordinates[axis] = 0
            source -= shape[axis] * source_strides[axis]
            target -= shape[axis] * output_strides[axis]
    return result


def prepare(shape, source_strides, output_strides, available):
    count, span = validate(shape, source_strides, available)
    need(len(output_strides) == len(shape), "one complete output stride per source dimension")
    rows = sorted(incremental_pairs(shape, source_strides, output_strides))
    need(len(rows) == count, "all complete logical source points")
    if any(a[0] == b[0] for a, b in zip(rows, rows[1:])):
        return None
    need(sorted(value for _, value in rows) == list(range(1, count + 1)),
         "the selected dense output geometry is a complete offset permutation")
    header = (MARKER, count, available, span, len(shape), 16, 1, 0)
    return header, rows


def decode(table, physical_relative_offset):
    if table is None:
        raise ValueError("a colliding layout has no admitted map")
    header, rows = table
    if physical_relative_offset < 0 or physical_relative_offset >= header[2]:
        return 0
    # Do not clamp the physical key to count: a valid layout may have holes.
    low, high = 0, len(rows)
    while low < high:
        middle = (low + high) // 2
        if rows[middle][0] < physical_relative_offset:
            low = middle + 1
        else:
            high = middle
    return rows[low][1] if low < len(rows) and rows[low][0] == physical_relative_offset else 0


def check(shape, strides, order, available, *, exhaustive_queries):
    count, span = validate(shape, strides, available)
    output_strides = dense_strides(shape, order)
    original_keys = direct_offsets(shape, strides)
    original_values = direct_offsets(shape, output_strides)
    independent = {}
    for key, value in zip(original_keys, original_values):
        independent.setdefault(key, []).append(value + 1)
    unique = len(independent) == count
    table = prepare(shape, strides, output_strides, available)
    need((table is not None) is unique, "sorted-neighbor criterion is exactly complete injectivity")
    if not unique:
        return dict(injective=False, count=count, queries=0, span=span)
    expected = {k: v[0] for k, v in independent.items()}
    need(table[1] == sorted(expected.items()), "the entire physical-to-output map equals the independent definition")
    if exhaustive_queries:
        queries = range(-1, available + 1)
    else:
        sampled = list(expected)[::max(1, count // 64)]
        queries = sorted({-1, 0, available - 1, available, span, span + 1,
                          *(v + d for v in sampled for d in (-1, 0, 1))})
    queried = 0
    for key in queries:
        need(decode(table, key) == expected.get(key, 0), "complete present-key and hole semantics")
        queried += 1
    need(all(decode(table, key) == value for key, value in expected.items()), "every admitted key is decodable")
    return dict(injective=True, count=count, queries=queried + count, span=span)


def run(output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "assertion-enabled isolated host-only specification")
    need(not output.exists(), "new original model result")
    output.mkdir(parents=True)
    started = time.monotonic()
    census = dict(cases=0, injective=0, colliding=0, logical_points=0, decoded_queries=0)

    def one(shape, strides, order, available=None, exhaustive=True):
        if available is None:
            available = sum((n - 1) * s for n, s in zip(shape, strides)) + 3
        result = check(shape, strides, order, available, exhaustive_queries=exhaustive)
        census["cases"] += 1
        census["injective" if result["injective"] else "colliding"] += 1
        census["logical_points"] += result["count"]
        census["decoded_queries"] += result["queries"]
        return result

    # Every positive stride choice in this fixed small Cartesian domain. The
    # independent oracle retains colliding layouts instead of removing them.
    for rank in range(1, 7):
        shape = (2,) * rank
        for strides in product((1, 2, 3, 4, 8, 16), repeat=rank):
            one(shape, strides, tuple(range(rank)))
    mixed = (2, 3, 2, 3, 2, 3)
    for strides in product((1, 2, 3, 8), repeat=6):
        one(mixed, strides, tuple(reversed(range(6))))
    randomizer = random.Random(0x4849413634)
    ranks = []
    for rank in range(1, 65):
        active = min(rank, 8)
        shape = (2,) * active + (1,) * (rank - active)
        source = ((1,) if active == 1 else (2, 3) + tuple(1 << i for i in range(2, active)))
        strides = source + tuple(MAX_I64 if i % 2 else 0 for i in range(rank - active))
        order = list(range(rank))
        randomizer.shuffle(order)
        result = one(shape, strides, tuple(order))
        need(result["injective"], "all fixed padded ranks remain completely injective")
        ranks.append(dict(rank=rank, **result))

    # The six-axis witness includes holes and a largest key larger than count.
    witness_shape = (2,) * 6
    witness_strides = (2, 3, 4, 8, 16, 32)
    witness_output = dense_strides(witness_shape, tuple(reversed(range(6))))
    witness = prepare(witness_shape, witness_strides, witness_output, 66)
    need(witness is not None and witness[0] == (69, 64, 66, 65, 6, 16, 1, 0), "entire six-axis header")
    need(decode(witness, 0) == 1 and decode(witness, 1) == decode(witness, 64) == 0
         and decode(witness, 65) == 64 and decode(witness, 2) == 2,
         "zero-index encoding, both interior holes, last physical key and actual permuted output offset")
    packed = struct.pack("<8Q", *witness[0]) + b"".join(struct.pack("<QQ", *row) for row in witness[1])
    need(len(packed) == 64 + 16 * 64 and struct.unpack_from("<8Q", packed) == witness[0], "complete little-endian table layout")
    (output / "six-axis-permuted-output-table.bin").write_bytes(packed)
    (output / "six-axis-witness.json").write_text(json.dumps(dict(shape=witness_shape,
        source_strides=witness_strides, output_strides=witness_output, available=66,
        header=witness[0], complete_rows=witness[1], source_storage_offset_example=1,
        storage_elements_example=67, expected_interior_holes=[1, 64]), indent=2) + "\n")

    maximum_shape = (2,) * 18 + (1,) * 46
    maximum_strides = (2, 3) + tuple(1 << i for i in range(2, 18)) + (MAX_I64,) * 46
    max_case = one(maximum_shape, maximum_strides, tuple(reversed(range(64))), exhaustive=False)
    need(max_case["injective"] and max_case["count"] == MAX_COUNT and max_case["span"] == 262145,
         "the complete rank64/N262144 case, including all physical keys")

    refusals = []
    for name, args in (
        ("rank65", ((1,) * 65, (0,) * 65, 1)),
        ("count262145", ((262145,), (1,), 262145)),
        ("zero active stride", ((2, 2), (0, 1), 3)),
        ("negative singleton stride", ((1,), (-1,), 1)),
        ("unrepresentable singleton stride", ((1,), (MAX_I64 + 1,), 1)),
        ("entire span outside capacity", ((2, 2), (2, 3), 5)),
        ("huge positive active stride", ((2,), (MAX_I64,), MAX_AVAILABLE)),
        ("capacity above new route bound", ((1,), (0,), MAX_AVAILABLE + 1)),
        ("empty remains outside this route", ((0,), (1,), 1)),
        ("scalar remains outside this route", ((), (), 1))):
        try:
            validate(*args)
        except ValueError:
            refusals.append(name)
        else:
            raise AssertionError("accepted invalid new-route geometry: " + name)

    # Reject a mistaken ordinal+1 map: a permuted output has distinct offsets.
    ordinal_map = dict(sorted((key, index + 1) for index, key in enumerate(direct_offsets(witness_shape, witness_strides))))
    need(ordinal_map[2] != decode(witness, 2), "output geometry cannot be replaced with the input logical ordinal")
    need(65 >= len(witness[1]) and decode(witness, 65) != 0, "count is not the physical key bound")
    source = Path(__file__).resolve().read_bytes()
    report = dict(schema="heptatorch.general-rank.physical-map.independent-integer-oracle.v1",
        status="PASS_COMPLETE_DECLARED_INTEGER_MODEL_DOMAIN", **census, rank_padding_cases=ranks,
        maximum_case=max_case, maximum_table_bytes=4194368, rejected_new_route_boundaries=refusals,
        explicit_wrong_map_mutants_rejected=2,
        witness_table=dict(bytes=len(packed), sha256=hashlib.sha256(packed).hexdigest()),
        source=dict(bytes=len(source), sha256=hashlib.sha256(source).hexdigest()),
        elapsed_seconds=time.monotonic() - started, actual_host_python=sys.version,
        native_HIA_executed=False, Torch_executed=False, numerical_operator_qualification=False,
        allocation_or_Owner_qualification=False, full_pytorch_rewrite_complete=False)
    (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "cases", "injective", "colliding", "logical_points",
        "decoded_queries", "elapsed_seconds", "native_HIA_executed", "Torch_executed")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args().output.absolute())
