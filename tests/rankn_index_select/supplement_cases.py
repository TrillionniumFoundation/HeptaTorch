"""Independent probes for pinned Bool copy routes and zero-numel overflow."""
import hashlib
import importlib.util
from pathlib import Path

base_path = Path(__file__).with_name("base_cases.py" if Path(__file__).name == "cases.py" else "cases.py")
assert hashlib.sha256(base_path.read_bytes()).hexdigest() == "193e0dca589fe47a1018fc649b35ad037dc03b0f690bf3bc8a913112a86e823e"
spec = importlib.util.spec_from_file_location("index_select_frozen_base_inputs", base_path)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
DTYPES, WIDTHS, MASK, MAX = base.DTYPES, base.WIDTHS, base.MASK, base.MAX
source, index, geometry, snapshot = base.source, base.index, base.geometry, base.snapshot
digest, logical, c_strides = base.digest, base.logical, base.c_strides


def cases():
    rows = []

    def add(name, src, idx, dim, group):
        rows.append(dict(id=name, source=src, index=idx, dim=dim, group=group))

    for n in (1, 2, 3, 31, 32, 33, 63, 64, 65, 127, 128, 129, 32767, 32768, 32769):
        for layout in ("dense", "permuted", "gapped", "zero", "overlap"):
            for shape, dim, name in (([2, n], 0, "rows"), ([n, 2], 1, "cols"),
                                     ([2, 1, n], 2, "last"), ([2, n, 1], 0, "slices")):
                extent = shape[dim]
                add(f"bool-route-n{n}-{layout}-{name}", source(1, shape, layout, 2),
                    index([extent - 1, 0, extent - 1], "gapped"), dim, "bool-route")
    for shape in ([59, 60], [60, 60], [61, 60], [60, 59], [60, 61]):
        for dim in (0, 1):
            add(f"bool-transpose-{shape[0]}x{shape[1]}-axis{dim}", source(1, shape, "permuted", 2),
                index([shape[dim] - 1, 0, shape[dim] - 1], "gapped"), dim, "bool-transpose-copy")
    for dtype in DTYPES:
        for n, key in ((1 << 15, "prefix63"), (1 << 16, "prefix64"), (1 << 18, "prefix72")):
            # Build input and repeated indices from tiny zero-stride backing.
            # The replacement selected extent changes only the output prefix.
            shape = [1, 1 << 16, 1 << 16, 1 << 16, 0]
            src = source(dtype, [0] * 5)
            src.update(shape=shape, strides=[0] * 5, layout="zero-numel-prefix")
            idx = index([0], "zero")
            idx.update(shape=[n], strides=[0])
            add(f"d{dtype}-{key}-last-zero", src, idx, 0, "prefix-overflow")
            shape = [1, 0, 1 << 16, 1 << 16, 1 << 16]
            src = dict(src, shape=shape)
            add(f"d{dtype}-{key}-early-zero", src, idx, 0, "prefix-overflow")
    assert len({row["id"] for row in rows}) == len(rows)
    return rows
