"""Bounded heaviside recipes derived from all fixed divrem operands; never executes HIA or Torch."""
import copy
import hashlib
import itertools
import json
import math

MASK = (1 << 64) - 1
MIN = -(1 << 63)
MAX = (1 << 63) - 1
ACTIONS = {7: "heaviside"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def signed(word):
    return word - (1 << 64) if word >= (1 << 63) else word


def scalar_expected(left, right):
    need(type(left) is type(right) is int and MIN <= left <= MAX and MIN <= right <= MAX,
         "exact signed I64 heaviside operands")
    return right if left == 0 else int(left > 0)


def cases(original):
    ancestry = original.cases()
    need(len(ancestry) == 50 and sum(len(row["actions"]) for row in ancestry) == 183,
         "complete unchanged original50/183 recipe population")
    saved = digest(ancestry)
    result = []
    for index, old in enumerate(ancestry):
        row = copy.deepcopy(old)
        row["id"] = "heaviside-" + old["id"]
        row["actions"] = [7]
        row["expected_error"] = "shape" if old["expected_error"] == "shape" else None
        row["origin"] = dict(kind="complete-original-divrem-operand-pair", index=index,
                             original_id=old["id"], complete_original_recipe_sha256=digest(old))
        result.append(row)
    values = (MIN, MIN + 1, -(1 << 62), -(1 << 53), -(1 << 32), -7, -2, -1,
              0, 1, 2, 7, 1 << 32, 1 << 53, 1 << 62, MAX - 1, MAX)
    result.append(dict(id="heaviside-zero-preserves-all64-value-bits", relation="independent",
                       left=original.operand([1], "dense", [0]),
                       right=original.operand([len(values)], "gapped", values),
                       actions=[7], expected_error=None,
                       origin=dict(kind="signed-extrema-zero-input", values_decimal=[str(v) for v in values])))
    result.append(dict(id="heaviside-signed-input-with-zero-values", relation="independent",
                       left=original.operand([len(values)], "dense", values),
                       right=original.operand([], "dense", [0]),
                       actions=[7], expected_error=None,
                       origin=dict(kind="signed-extrema-zero-values", values_decimal=[str(v) for v in values])))
    need(digest(ancestry) == saved and len(result) == 52 and len({row["id"] for row in result}) == 52,
         "all original recipes unchanged and exactly52 separate new recipes")
    return result


def expected_logical(row):
    a, b = row["left"], row["right"]
    rank = max(len(a["shape"]), len(b["shape"]))
    left_shape = [1] * (rank - len(a["shape"])) + a["shape"]
    right_shape = [1] * (rank - len(b["shape"])) + b["shape"]
    shape = []
    for x, y in zip(left_shape, right_shape):
        if x == y:
            shape.append(x)
        elif x == 1:
            shape.append(y)
        elif y == 1:
            shape.append(x)
        else:
            need(row["expected_error"] == "shape", "only known broadcast refusal")
            return None
    need(row["expected_error"] is None, "all other heaviside operands are defined, including zero values")
    result = []
    for coordinates in itertools.product(*(range(n) for n in shape)):
        operands = []
        for descriptor in (a, b):
            local = coordinates[rank - len(descriptor["shape"]):]
            offset = descriptor["offset"] + sum((0 if size == 1 else coordinate) * stride
                      for size, stride, coordinate in zip(descriptor["shape"], descriptor["strides"], local))
            raw = bytes.fromhex(descriptor["physical_hex"])
            need(len(raw) == descriptor["storage_elements"] * 8 and 0 <= offset < descriptor["storage_elements"],
                 "complete physical scalar witness")
            operands.append(signed(int.from_bytes(raw[8 * offset:8 * (offset + 1)], "little")))
        result.append((scalar_expected(*operands) & MASK).to_bytes(8, "little"))
    logical = b"".join(result)
    need(len(logical) == math.prod(shape) * 8, "complete logical result")
    return dict(shape=shape, logical_hex=logical.hex())


def source_recipe_controls(original):
    rows = cases(original)
    observations = [dict(input=row, expected=expected_logical(row)) for row in rows]
    need(sum(item["expected"] is None for item in observations) == 2,
         "exactly two inherited incompatible broadcast shapes")
    return dict(original_cases=50, original_action_observations=183,
                original_complete_recipe_sha256=original.digest(original.cases()),
                new_cases=52, new_actions=52, new_successes=50, new_shape_refusals=2,
                complete_new_recipe_sha256=digest(rows), complete_SOURCE_observations=observations,
                actual_Torch=False, actual_HIA=False)
