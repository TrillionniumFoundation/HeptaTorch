"""Analytic geometry from the pinned upstream TensorShape.cpp unfold; no Torch receipt."""
import argparse
import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("unfold_recipes", HERE / "cases.py")
cases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cases)
MAX = (1 << 63) - 1


def expected(row):
    value = dict(row)
    source = row["input"]
    rank = len(source["shape"])
    dim, size, step = (row[name] for name in ("dimension", "size", "step"))
    dimension_count = max(rank, 1)
    if not -dimension_count <= dim < dimension_count:
        value["outcome"] = dict(status="error", exception_type="IndexError", reason="dimension")
        return value
    axis = dim % dimension_count
    extent = source["shape"][axis] if rank else 1
    if size < 0 or size > extent or step <= 0 or step > MAX:
        value["outcome"] = dict(status="error", exception_type="RuntimeError", reason="window-or-step")
        return value
    shape = source["shape"] + [size]
    strides = source["strides"] + [source["strides"][axis] if rank else 1]
    if rank:
        shape[axis] = (extent - size) // step + 1
        strides[axis] *= step
    prefix = 1
    valid = len(shape) <= 64
    for n, stride in zip(shape, strides):
        prefix *= n
        valid &= n <= 262144 and stride <= MAX and prefix <= (1 << 64) - 1
    valid &= prefix <= 16777216
    if not valid:
        value["outcome"] = dict(status="error", exception_type="ImplementationBound", reason="native-representation")
        return value
    result = dict(dtype=source["dtype"], shape=shape, strides=strides, offset=source["offset"],
                  numel=math.prod(shape), width=cases.DTYPES[source["dtype"]][1],
                  storage_bytes=len(bytes.fromhex(source["physical_hex"])), physical_hex=source["physical_hex"],
                  logical_hex=cases.logical(source, shape, strides).hex(), version=0, shares_storage=True)
    value["outcome"] = dict(status="success", result=result)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = cases.cases()
    args.output.mkdir(parents=True, exist_ok=False)
    results = [expected(row) for row in rows]
    raw = "".join(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n" for row in results)
    (args.output / "cases.jsonl").write_text(raw)
    report = dict(status="ANALYTIC_MODEL_ONLY", cases=len(rows), population_sha256=cases.digest(rows),
                  coverage=cases.coverage(rows), successes=sum(r["outcome"]["status"] == "success" for r in results),
                  errors=sum(r["outcome"]["status"] == "error" for r in results),
                  torch_executed=False, native_executed=False,
                  source="tools/current_runtime/rankn_unfold_v1/upstream/TensorShape.cpp",
                  whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False)
    (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
