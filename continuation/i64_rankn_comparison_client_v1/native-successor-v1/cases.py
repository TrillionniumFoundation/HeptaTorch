"""Complete fixed comparison operands and exact signed-word/Bool checks; no execution authority."""
import copy
import hashlib
import json
import math
import struct

ACTIONS = {1: "eq", 2: "ne", 3: "lt", 4: "le", 5: "gt", 6: "ge"}
COMPARISON_ACTIONS = [1, 2, 3, 4, 5, 6]
META_KEYS = {"dtype", "width", "shape", "strides", "offset", "storage_bytes",
             "numel", "logical_hex", "physical_hex"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def cases(shift, divrem, original_compare):
    old_shift, old_divrem = shift.cases(), divrem.cases()
    old_comparison, thresholds = original_compare.cases(), original_compare.threshold_cases()
    need(len(old_shift) == 27 and sum(len(x["actions"]) for x in old_shift) == 135
         and len(old_divrem) == 50 and sum(len(x["actions"]) for x in old_divrem) == 183,
         "entire original fixed27 and50 operand sources")
    need(len(old_comparison) == 2566 and len(thresholds) == 7
         and old_comparison[-7:] == thresholds,
         "all seven original Bool empty-layout rows retained from original2566 source")
    result = []
    for family, originals in (("shift", old_shift), ("divrem", old_divrem), ("Bool-layout", thresholds)):
        for original in originals:
            error = original.get("expected_error")
            if family == "Bool-layout":
                expected = "Bool_empty_layout"
            elif error in (2, "shape"):
                expected = "shape"
            else:
                need(error in (None, "zero_division"), "precise original input error domain")
                expected = None
            value = dict(id="comparison-" + family + "-" + original["id"],
                         relation=original["relation"],
                         left=copy.deepcopy(original["left"]), right=copy.deepcopy(original["right"]),
                         actions=list(COMPARISON_ACTIONS), expected_error=expected,
                         origin=dict(family=family, original=copy.deepcopy(original)))
            for side in ("left", "right"):
                desc = value[side]
                need(desc["dtype"] == 2 and desc["width"] == 8
                     and type(desc["shape"]) is list and type(desc["strides"]) is list
                     and len(desc["shape"]) == len(desc["strides"]) <= 64
                     and all(type(n) is int and 0 <= n <= 262144 for n in desc["shape"])
                     and all(type(n) is int and 0 <= n < (1 << 63) for n in desc["strides"])
                     and type(desc["offset"]) is int and 0 <= desc["offset"] < (1 << 63)
                     and type(desc["storage_elements"]) is int and desc["storage_elements"] >= 0
                     and bytes.fromhex(desc["physical_hex"]).hex() == desc["physical_hex"]
                     and len(bytes.fromhex(desc["physical_hex"])) == 8 * desc["storage_elements"],
                     "complete unchanged physical I64 input descriptor")
                if math.prod(desc["shape"]):
                    need(desc["offset"] + sum((n - 1) * s for n, s in zip(desc["shape"], desc["strides"]))
                         < desc["storage_elements"], "complete nonempty input address bound")
                # Empty views deliberately retain the original offset beyond Storage.
                # No input normalization or substitution is performed here.
            result.append(value)
    need(len(result) == 84 and len({row["id"] for row in result}) == 84
         and sum(len(row["actions"]) for row in result) == 504,
         "complete84 comparison rows and504 actual operation selections")
    return result


def broadcast_shape(left, right):
    rank = max(len(left), len(right))
    a, b = [1] * (rank - len(left)) + list(left), [1] * (rank - len(right)) + list(right)
    result = []
    for x, y in zip(a, b):
        if x != y and x != 1 and y != 1:
            return None
        result.append(y if x == 1 else x)
    return result


def logical_words(desc, shape):
    physical = bytes.fromhex(desc["physical_hex"])
    words = struct.unpack("<" + "q" * desc["storage_elements"], physical)
    result = []
    for linear in range(math.prod(shape)):
        coordinates, index = [0] * len(shape), linear
        for axis in reversed(range(len(shape))):
            coordinates[axis], index = index % shape[axis], index // shape[axis]
        at, lead = desc["offset"], len(shape) - len(desc["shape"])
        for axis, (size, stride) in enumerate(zip(desc["shape"], desc["strides"])):
            at += (0 if size == 1 else coordinates[lead + axis]) * stride
        need(0 <= at < len(words), "entire logical signed-word input lies in original Storage")
        result.append(words[at])
    return result


def expected_success(row, action):
    need(type(action) is int and action in ACTIONS, "six exact comparison actions")
    shape = broadcast_shape(row["left"]["shape"], row["right"]["shape"])
    if shape is None:
        return None
    left, right = logical_words(row["left"], shape), logical_words(row["right"], shape)
    values = []
    for a, b in zip(left, right):
        value = (a == b if action == 1 else a != b if action == 2 else a < b if action == 3
                 else a <= b if action == 4 else a > b if action == 5 else a >= b)
        values.append(int(value))
    return dict(shape=shape, logical_hex=bytes(values).hex())


def bool_metadata(A, value):
    A.need(type(value) is dict and set(value) == META_KEYS
           and type(value["dtype"]) is int and value["dtype"] == 1
           and type(value["width"]) is int and value["width"] == 1
           and type(value["shape"]) is list and type(value["strides"]) is list
           and len(value["shape"]) == len(value["strides"]) <= 64
           and all(type(n) is int and 0 <= n <= 262144 for n in value["shape"])
           and all(type(n) is int and -(1 << 63) <= n < (1 << 63) for n in value["strides"])
           and all(type(value[key]) is int and value[key] >= 0
                   for key in ("offset", "storage_bytes", "numel"))
           and value["numel"] == math.prod(value["shape"])
           and type(value["physical_hex"]) is str and type(value["logical_hex"]) is str,
           "all nine complete actual Bool metadata fields")
    physical, logical = bytes.fromhex(value["physical_hex"]), bytes.fromhex(value["logical_hex"])
    A.need(physical.hex() == value["physical_hex"] and logical.hex() == value["logical_hex"]
           and len(physical) == value["storage_bytes"] and len(logical) == value["numel"]
           and all(word in (0, 1) for word in physical + logical),
           "all canonical raw Bool Storage and logical bytes")
    observed = bytearray()
    for linear in range(value["numel"]):
        coordinates, index = [0] * len(value["shape"]), linear
        for axis in reversed(range(len(coordinates))):
            coordinates[axis], index = index % value["shape"][axis], index // value["shape"][axis]
        at = value["offset"] + sum(i * s for i, s in zip(coordinates, value["strides"]))
        A.need(0 <= at < len(physical), "complete Bool logical address lies in actual Storage")
        observed.append(physical[at])
    A.need(bytes(observed) == logical, "complete Bool logical/physical geometry relation")


def check_result(A, row, result, action):
    A.need(type(result) is dict and type(result.get("action")) is int and result["action"] == action
           and result.get("name") == ACTIONS[action], "ordered fixed comparison operation")
    if result.get("status") == "success":
        A.need(set(result) == {"action", "name", "status", "default"}
               and row["expected_error"] != "shape", "successful complete actual comparison")
        bool_metadata(A, result["default"])
        expected = expected_success(row, action)
        A.need(expected is not None and result["default"]["shape"] == expected["shape"]
               and result["default"]["logical_hex"] == expected["logical_hex"]
               and result["default"]["offset"] == 0
               and result["default"]["storage_bytes"] == result["default"]["numel"],
               "actual default Bool bytes and independent exact signed comparison")
    else:
        A.need(set(result) == {"action", "name", "status", "error_type", "error_message"}
               and result.get("status") == "error" and result["error_type"] == "RuntimeError"
               and type(result["error_message"]) is str and result["error_message"]
               and row["expected_error"] in ("shape", "Bool_empty_layout"),
               "entire actual fixed Torch comparison/layout error; no guessed threshold outcome")
