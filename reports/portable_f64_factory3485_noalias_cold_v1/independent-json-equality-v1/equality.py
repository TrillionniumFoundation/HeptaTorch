"""Independent strict-JSON equality candidate; no consumer imports or monkeypatching.

The optimized domain is bounded-depth trees of exact built-in JSON types,
surrogate-free strings, finite floats and integers of at most 256 bits.
Every other input delegates to the unchanged reference function.  Resource
exhaustion and concurrently mutated containers are outside the normal-result
equivalence claim, as they are for the source readers' ordinary value model.
"""
import json
import math
import re

_SURROGATE = re.compile("[\ud800-\udfff]")
_MAX_DEPTH = 64
_MAX_INT_BITS = 256


def original_same(left, right):
    return json.dumps(left, sort_keys=True, separators=(",", ":"), allow_nan=False) == json.dumps(right, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _string(value):
    return value.isascii() or _SURROGATE.search(value) is None


def _eligible(root, depth):
    """Read every node, with ancestor-cycle checks; never invoke user methods."""
    pending = [(root, depth, False)]
    active = set()
    while pending:
        value, depth, leaving = pending.pop()
        if leaving:
            active.remove(value)
            continue
        kind = type(value)
        if kind is str:
            if not _string(value):
                return False
        elif kind is int:
            if value.bit_length() > _MAX_INT_BITS:
                return False
        elif kind is float:
            if not math.isfinite(value):
                return False
        elif kind is bool or value is None:
            pass
        elif kind is list or kind is dict:
            if depth >= _MAX_DEPTH or id(value) in active:
                return False
            if kind is dict:
                if any(type(key) is not str or not _string(key) for key in value):
                    return False
                children = value.values()
            else:
                children = value
            active.add(id(value))
            pending.append((id(value), depth, True))
            pending.extend((child, depth + 1, False) for child in children)
        else:
            return False
    return True


def _compare(left, right):
    """Return bool only after full eligibility, or None for original fallback."""
    pending = [(left, right, 0, False)]
    active_left, active_right = set(), set()
    equal = True
    while pending:
        a, b, depth, leaving = pending.pop()
        if leaving:
            active_left.remove(a)
            active_right.remove(b)
            continue
        ta, tb = type(a), type(b)
        if ta is not tb:
            if not _eligible(a, depth) or not _eligible(b, depth):
                return None
            equal = False
            continue
        if ta is str:
            if not _string(a) or not _string(b):
                return None
            if a != b:
                equal = False
        elif ta is int:
            if a.bit_length() > _MAX_INT_BITS or b.bit_length() > _MAX_INT_BITS:
                return None
            if a != b:
                equal = False
        elif ta is float:
            if not math.isfinite(a) or not math.isfinite(b):
                return None
            if a != b or (a == 0.0 and math.copysign(1.0, a) != math.copysign(1.0, b)):
                equal = False
        elif ta is bool or a is None:
            if a is not b:
                equal = False
        elif ta is list or ta is dict:
            if depth >= _MAX_DEPTH or id(a) in active_left or id(b) in active_right:
                return None
            if ta is dict:
                if (any(type(key) is not str or not _string(key) for key in a)
                        or any(type(key) is not str or not _string(key) for key in b)):
                    return None
                matching = a.keys() == b.keys()
            else:
                matching = len(a) == len(b)
            if not matching:
                if not _eligible(a, depth) or not _eligible(b, depth):
                    return None
                equal = False
                continue
            active_left.add(id(a))
            active_right.add(id(b))
            pending.append((id(a), id(b), depth, True))
            if ta is dict:
                pending.extend((a[key], b[key], depth + 1, False) for key in a)
            else:
                pending.extend((x, y, depth + 1, False) for x, y in zip(a, b))
        else:
            return None
    return equal


def same(left, right):
    result = _compare(left, right)
    return original_same(left, right) if result is None else result
