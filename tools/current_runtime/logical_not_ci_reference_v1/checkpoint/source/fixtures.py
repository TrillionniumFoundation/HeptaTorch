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

ORIGINAL_CASES = {"bytes": 5177, "sha256": "93ab5fec4621f37b2b62283d19a90f5fe8ecb40ac937fc7f9f309275ea633a55"}
ORIGINAL_POPULATION_SHA256 = "0fa5c79e34c654feba9ebb4ed1162a66529ad31e7bc14f6f55b4b5e99bd586c1"
SMALL_DTYPES = {9: "uint8", 10: "int8", 11: "int16", 12: "int32"}
SMALL_WIDTHS = {9: 1, 10: 1, 11: 2, 12: 4}
ACTIONS = {1: "logical_not"}
ADDITIONAL_CASES_PRODUCER = {"bytes": 3145, "sha256": "eba5225658559c2677ad8538fdae1c7372de432bacfd42ca743e40436baccc55"}
ADDITIONAL_POPULATION_SHA256 = "6245a2681458196a7e14860b956c541e383dc5dbda92f08d858ae3eea279a0ac"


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
    path = repository / "tests/rankn_logical_not_v2/cases.py"
    need(pin(path.read_bytes()) == ORIGINAL_CASES, "whole original logical_not producer")
    original = load(path, "logical_not_original_complete731_cases")
    legacy = original.cases()
    need(len(legacy) == 731 and digest(legacy) == ORIGINAL_POPULATION_SHA256,
         "entire ordered original731 logical_not population")
    need(sum(len(row["actions"]) for row in legacy) == 731
         and sum("gradient" in row for row in legacy) == 93,
         "original731 calls and complete93 graph population")
    before = copy.deepcopy(legacy)
    additive_path = repository / "tests/r54_logical_not_smallint_v1/cases.py"
    need(pin(additive_path.read_bytes()) == ADDITIONAL_CASES_PRODUCER,
         "whole previously frozen244 producer")
    additive = load(additive_path, "logical_not_frozen_additional244_cases")
    frozen = additive.frozen()
    added = additive.cases()
    need(len(added) == 244 and digest(added) == ADDITIONAL_POPULATION_SHA256,
         "all244 previously frozen objects and order")
    need(sum(len(row["actions"]) for row in added) == 244
         and all(row["actions"] == [1] and "gradient" not in row for row in added),
         "exact added unary noAD population")
    restored = [dict(id=row["id"], actions=row["actions"], recipe=row["tensors"][0]) for row in added]
    need(restored == frozen and all(row["same_input"] is True
         and row["tensors"][0] == row["tensors"][1] for row in added),
         "complete original unary recipes restore from lossless two-slot carriers")
    dtypes, widths = dict(original.DTYPES), dict(original.WIDTHS)
    dtypes.update(SMALL_DTYPES)
    widths.update(SMALL_WIDTHS)
    make_globals = dict(original.make.__globals__)
    make_globals["WIDTHS"] = widths
    make_globals["WORDS"] = {**make_globals["WORDS"], **{d: words(d) for d in SMALL_DTYPES}}
    make = FunctionType(original.make.__code__, make_globals, original.make.__name__,
                        original.make.__defaults__, original.make.__closure__)
    need(make.__code__ is original.make.__code__
         and all(make_globals[k] is value for k, value in original.make.__globals__.items()
                 if k not in ("WIDTHS", "WORDS")),
         "whole original physical recipe algorithm and all other globals retained")
    combined = [*legacy, *added]
    need(legacy == before and combined[:731] == before,
         "all original731 objects and order unchanged")
    need(len(combined) == 975 and len({row["id"] for row in combined}) == 975,
         "all975 distinct complete case identities")
    for row in added:
        for recipe in row["tensors"]:
            additive.snapshot(recipe)
    need(set(dtypes) - set(original.DTYPES) == set(SMALL_DTYPES),
         "only four existing integer input dtypes added")
    result = SimpleNamespace(**{name: getattr(original, name) for name in (
        "source", "custom", "parent", "WORDS", "LENGTHS", "GEOMETRIES")})
    result.DTYPES, result.WIDTHS, result.ACTIONS = dtypes, widths, ACTIONS
    result.digest, result.snapshot, result.make = digest, additive.snapshot, make
    result.legacy, result.added = legacy, added
    result.cases = lambda: copy.deepcopy(combined)
    result.plan = {"schema": "heptatorch.r54.logical-not.full-fixed-plan.v1",
        "legacy_cases": 731, "legacy_calls": 731, "legacy_gradient_cases": 93,
        "legacy_sha256": digest(legacy), "added_cases": 244, "added_calls": 244,
        "added_sha256": digest(added), "total_cases": 975, "total_calls": 975,
        "all_cases_sha256": digest(combined), "original_shape_recipes": original.GEOMETRIES,
        "original_lengths": original.LENGTHS, "original_make_code_object_identical": True,
        "all_other_make_globals_identical": True,
        "frozen_additional_producer": ADDITIONAL_CASES_PRODUCER,
        "expected_output_values_embedded": False, "actual_torch_required": True}
    return result
