"""Fixed additive inputs; expected outputs are supplied only by actual Torch.

The original 731 ordered recipes are loaded and retained in full.  The
additional recipes exercise the four existing 8/16/32-bit integer dtypes.
"""
import copy
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
from types import FunctionType, SimpleNamespace

ORIGINAL_CASES = {"bytes": 2084, "sha256": "052cd5e29fe4de6c49ea231e2f5324c61132fb6c87e8753f17fdcc8aabdb9211"}
ORIGINAL_POPULATION_SHA256 = "fb5a279bd7a2ce3ced7042397ae019999b446e3f35f3a664325dfc61cba99b7e"
SMALL_DTYPES = {9: "uint8", 10: "int8", 11: "int16", 12: "int32"}
SMALL_WIDTHS = {9: 1, 10: 1, 11: 2, 12: 4}
ACTIONS = {1: "isnan", 2: "isinf", 3: "isfinite"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def strides(shape):
    answer, running = [], 1
    for size in reversed(shape):
        answer.append(running)
        running *= max(1, size)
    return list(reversed(answer))


def words(dtype):
    bits = SMALL_WIDTHS[dtype] * 8
    mask, sign = (1 << bits) - 1, 1 << (bits - 1)
    return list(dict.fromkeys([0, 1, 2, sign - 2, sign - 1, sign, sign + 1, mask - 1, mask]))


def prepare(repository):
    repository = Path(repository).resolve(strict=True)
    path = repository / "tests/rankn_typed_classify_v1/cases.py"
    need(pin(path.read_bytes()) == ORIGINAL_CASES, "whole original typed classification producer")
    original = load(path, "smallint_original_731_cases")
    legacy = original.cases()
    need(len(legacy) == 731 and digest(legacy) == ORIGINAL_POPULATION_SHA256,
         "entire ordered original 731 population")
    need(sum(len(row["actions"]) for row in legacy) == 2193
         and sum("gradient" in row for row in legacy) == 93,
         "original calls and complete graph population")
    before = copy.deepcopy(legacy)
    dtypes = dict(original.DTYPES, **{})
    dtypes.update(SMALL_DTYPES)
    widths = dict(original.WIDTHS)
    widths.update(SMALL_WIDTHS)
    make_globals = dict(original.make.__globals__)
    make_globals["WIDTHS"] = widths
    make_globals["WORDS"] = {**make_globals["WORDS"], **{d: words(d) for d in SMALL_DTYPES}}
    make = FunctionType(original.make.__code__, make_globals, original.make.__name__,
                        original.make.__defaults__, original.make.__closure__)
    need(make.__code__ is original.make.__code__, "unchanged original whole physical-recipe algorithm")
    added = []

    def add(name, group, recipe, *, views=None):
        row = {"id": name, "group": group,
               "tensors": [recipe, copy.deepcopy(recipe)], "same_input": views is None,
               "actions": [1, 2, 3]}
        if views is not None:
            row["views"] = copy.deepcopy(views)
        added.append(row)

    for dtype in SMALL_DTYPES:
        for rank in range(65):
            shape = [1] * rank
            if rank:
                shape[-1] = 3
            if rank > 1:
                shape[0] = 2
            plain = strides(shape)
            for label, layout in (("contiguous", plain), ("gapped", [2 * x for x in plain])):
                add(f"small-d{dtype}-rank{rank:02d}-{label}", "all-four-types-all65-ranks",
                    make(dtype, shape, layout, 2))
        for length in original.LENGTHS:
            for stride in (1, 2):
                add(f"small-d{dtype}-length{length}-stride{stride}", "original22-lengths-both-strides",
                    make(dtype, [length], [stride], 2))
        for label, shape, layout, offset in original.GEOMETRIES:
            add(f"small-d{dtype}-original-{label}", "all11-original-geometry-recipes",
                make(dtype, shape, layout, offset))
        for ordinal, word in enumerate(words(dtype)):
            add(f"small-d{dtype}-scalar{ordinal}-word{word}", "zero-sign-and-range-boundaries",
                make(dtype, [], [], words=[word]))
        for rank in range(1, 65):
            shape = [1] * rank
            shape[-1] = 0
            add(f"small-d{dtype}-empty-rank{rank:02d}", "all64-empty-ranks",
                make(dtype, shape, [3 * x + 1 for x in range(rank, 0, -1)], 2))
        for rank in (1, 5, 32, 64):
            add(f"small-d{dtype}-singleton-extreme-rank{rank}", "singleton-extreme-strides",
                make(dtype, [1] * rank, [(1 << 63) - 1] * rank))
        for rank in (2, 5, 32, 64):
            shape = [2] + [1] * (rank - 2) + [3]
            add(f"small-d{dtype}-retained-transpose-rank{rank}", "retained-original-root-lifetimes",
                make(dtype, shape, [2 * x for x in strides(shape)], 2),
                views=[[0, rank - 1], [0, rank - 1]])
        if dtype in (9, 10, 11):
            count = 1 << (8 * SMALL_WIDTHS[dtype])
            add(f"small-d{dtype}-all{count}-encodings", "complete8-and16bit-patterns",
                make(dtype, [count], [1], words=range(count)))
        else:
            pool = []
            for bit in range(32):
                for delta in (-1, 0, 1):
                    for sign in (-1, 1):
                        pool.append((sign * ((1 << bit) + delta)) & 0xffffffff)
            state = 0x5a17e4d3
            for _ in range(4096):
                state = (state * 1664525 + 1013904223) & 0xffffffff
                pool.append(state)
            add("small-d12-wide-boundaries-and4096-raw-words", "32bit-boundaries-and-fixed-raw-inputs",
                make(dtype, [len(pool)], [1], words=pool))

    def snapshot(recipe):
        if recipe["dtype"] not in SMALL_DTYPES:
            return original.snapshot(recipe)
        raw = bytes.fromhex(recipe["physical_hex"])
        width = SMALL_WIDTHS[recipe["dtype"]]
        need(recipe["width"] == width and len(raw) == width * recipe["storage_elements"], "complete input extent")
        logical = bytearray()
        for coordinate in itertools.product(*(range(n) for n in recipe["shape"])):
            at = width * (recipe["offset"] + sum(i * s for i, s in zip(coordinate, recipe["strides"])))
            need(0 <= at <= len(raw) - width, "complete input physical address")
            logical.extend(raw[at:at + width])
        return {"dtype": "torch." + SMALL_DTYPES[recipe["dtype"]], "width": width,
                "shape": recipe["shape"], "strides": recipe["strides"], "offset": recipe["offset"],
                "numel": math.prod(recipe["shape"]), "storage_bytes": len(raw),
                "physical_hex": raw.hex(), "logical_hex": logical.hex(), "version": 0, "is_view": False}

    combined = [*legacy, *added]
    need(legacy == before and combined[:731] == before, "all original objects and order unchanged")
    need(len({row["id"] for row in combined}) == len(combined), "distinct full case names")
    for row in added:
        need(row["actions"] == [1, 2, 3] and "gradient" not in row, "explicit additive integer noAD domain")
        for recipe in row["tensors"]:
            snapshot(recipe)
    need(set(dtypes) - set(original.DTYPES) == set(SMALL_DTYPES), "only four added input dtypes")
    result = SimpleNamespace(**{name: getattr(original, name) for name in (
        "source", "custom", "parent", "WORDS", "LENGTHS", "GEOMETRIES")})
    result.DTYPES, result.WIDTHS, result.ACTIONS = dtypes, widths, ACTIONS
    result.digest, result.snapshot, result.make = digest, snapshot, make
    result.legacy, result.added = legacy, added
    result.cases = lambda: copy.deepcopy(combined)
    result.plan = {"schema": "heptatorch.r54.smallint-classify.full-fixed-plan.v1",
        "legacy_cases": 731, "legacy_calls": 2193, "legacy_gradient_cases": 93,
        "legacy_sha256": digest(legacy), "added_cases": len(added), "added_calls": 3 * len(added),
        "added_sha256": digest(added), "total_cases": len(combined), "total_calls": 3 * len(combined),
        "all_cases_sha256": digest(combined), "original_shape_recipes": original.GEOMETRIES,
        "original_lengths": original.LENGTHS, "original_make_code_object_identical": True,
        "expected_output_values_embedded": False, "actual_torch_required": True}
    return result
