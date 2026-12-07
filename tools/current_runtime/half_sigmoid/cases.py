"""Direct aliases, original scope refusals, and exhaustive Half words for sigmoid."""
import importlib.util
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPERATIONS = {14: "sigmoid"}
path = HERE.parent / "half_view_unary/cases.py"
spec = importlib.util.spec_from_file_location("half_sigmoid_independent_view_inputs", path)
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
geometry = previous.geometry
spec = importlib.util.spec_from_file_location("half_sigmoid_mathematical_inputs", HERE / "reference.py")
reference = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference)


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
    return False


def geometries(code, minimal=False):
    if not minimal:
        yield from legacy_geometries(code)
    # The first twenty-eight geometries already appear byte for byte above.
    if not minimal:
        yield from list(previous.geometries(code))[28:]
    for stride in (1, 2):
        for start in (0, 32768):
            row = geometry("all-encodings-vector" if stride == 1 else "all-encodings-scalar",
                           (32768,), (stride,), 3)
            row["all_words_start"] = start
            yield row
    if minimal:
        return
    # Each row contains 31 contiguous Half elements, below the 32-element
    # vector boundary. The input row gap prevents iterator coalescing, so all
    # 65536 encodings execute genuine scalar tails, including every NaN.
    row = geometry("all-encodings-31-element-tails", (2115, 31), (32, 1), 3)
    row["all_words_tail_rows"] = True
    yield row
    for word in reference.midpoint_words(code):
        for n in (1, 31, 32, 33):
            for stride in (0, 1, 2):
                row = geometry("nearest-mathematical-midpoint", (n,), (stride,), 3)
                row["fill_word"] = word
                yield row
    for word in reference.boundary_words(code):
        for stride in (0, 1, 2):
            row = geometry("sigmoid-range-boundary-neighbor", (33,), (stride,), 3)
            row["fill_word"] = word
            yield row
    row = geometry("shared-descriptor-element-limit", (262144,), (0,), 7)
    row["fill_word"] = 0
    yield row


def input_words(row, code):
    words = previous.input_words(row, code)
    if "all_words_start" in row:
        for index in range(32768):
            words[row["offset"] + index * row["strides"][0]] = row["all_words_start"] + index
    if row.get("all_words_tail_rows"):
        for index in range(65536):
            words[row["offset"] + (index // 31) * 32 + index % 31] = index
    if "fill_word" in row:
        for index in range(math.prod(row["shape"])):
            words[row["offset"] + index * row["strides"][0]] = row["fill_word"]
    return words


def case_count():
    return sum(1 for code in (5, 6) for _ in geometries(code))
