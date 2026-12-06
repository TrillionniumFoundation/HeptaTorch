"""Direct aliases, original scope refusals, and exhaustive Half words for abs."""
import importlib.util
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPERATIONS = {26: "abs"}
path = HERE.parent / "half_view_unary/cases.py"
spec = importlib.util.spec_from_file_location("half_abs_independent_view_inputs", path)
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
geometry = previous.geometry


def legacy_geometries(code):
    rows = list(previous.geometries(code, minimal=True))
    rows += [geometry(name, shape, strides, offset) for name, shape, strides, offset in (
        ("dense-rank2-offset", (2, 33), (33, 1), 7),
        ("gap-rank2-offset", (2, 33), (70, 2), 7),
        ("dense-rank3-offset", (2, 3, 17), (51, 17, 1), 7),
        ("singleton-rank2-offset", (1, 33), (99, 1), 7),
        ("empty-unit-stride", (0,), (1,), 7),
        ("empty-unit-stride-max-offset", (0,), (1,), (1 << 63) - 1),
        ("empty-zero-stride", (0,), (0,), 7),
        ("empty-rank2", (0, 33), (33, 1), 7),
    )]
    for index, row in enumerate(rows):
        yield {**row, "legacy_index": index}


def original_supported(row):
    shape, stride = row["shape"], row["strides"]
    n = math.prod(shape)
    if n > 32768:
        return False
    if not shape:
        return True
    if len(shape) == 1:
        return stride[0] == 1
    if len(shape) != 2 or not n:
        return False
    return stride == (shape[1], 1) or (min(shape) > 1 and stride == (1, shape[0]))


def geometries(code, minimal=False):
    yield from legacy_geometries(code)
    if minimal:
        return
    # The first twenty-eight geometries already appear byte for byte above.
    yield from list(previous.geometries(code))[28:]
    for stride in (1, 2):
        for start in (0, 32768):
            row = geometry("all-encodings-vector" if stride == 1 else "all-encodings-scalar",
                           (32768,), (stride,), 3)
            row["all_words_start"] = start
            yield row


def input_words(row, code):
    words = previous.input_words(row, code)
    if "all_words_start" in row:
        for index in range(32768):
            words[row["offset"] + index * row["strides"][0]] = row["all_words_start"] + index
    return words


def case_count():
    return sum(1 for code in (5, 6) for _ in geometries(code))
