"""Record actual detach/leaf transitions without assigning a passing verdict."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--bindings", type=Path,
                        default=Path(__file__).resolve().parents[2] / "bindings/python")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(args.bindings.resolve()))
    import heptatorch as ht
    from heptatorch._tensor import bool_dtype
    rows = []
    for dtype in (ht.float32, ht.float64, ht.int64, bool_dtype):
        for rank in (1, 5):
            tracked_values = (False, True) if dtype in (ht.float32, ht.float64) else (False,)
            for tracked in tracked_values:
                name = f"{dtype.name}-rank{rank}-tracked{int(tracked)}"
                row = {"case": name, "dtype": dtype.name, "rank": rank,
                       "input_requires_grad": tracked}
                with ht.TensorSession(args.binary, expected_sha256=args.sha256,
                                      trace_directory=output / name) as session:
                    values = (2.0, 3.0) if dtype in (ht.float32, ht.float64) else (1, 0)
                    shape = (2,) if rank == 1 else (1, 1, 1, 1, 2)
                    original = session.from_bytes(struct.pack("<2" + dtype.format, *values),
                                                  shape, dtype=dtype, requires_grad=tracked)
                    before = original.metadata()
                    row["input_handle"] = original._handle
                    row["input_storage"] = before.storage_id
                    row["input_version"] = before.version_id
                    try:
                        detached = original.detach()
                        meta = detached.metadata()
                        row.update(detach_status=0, detached_handle=detached._handle,
                                   shares_storage=meta.storage_id == before.storage_id,
                                   shares_version=meta.version_id == before.version_id,
                                   detached_is_leaf=meta.is_leaf,
                                   detached_requires_grad=meta.requires_grad)
                        if dtype in (ht.float32, ht.float64):
                            try:
                                detached.requires_grad_()
                                meta = detached.metadata()
                                row.update(enable_status=0, enabled_is_leaf=meta.is_leaf,
                                           enabled_requires_grad=meta.requires_grad)
                            except ht.NativeError as error:
                                row["enable_status"] = error.status
                        row["input_unchanged"] = original.metadata() == before
                    except ht.NativeError as error:
                        row["detach_status"] = error.status
                    row["audit"] = session.audit()
                rows.append(row)
    report = {"schema": "heptatorch.parameter-leaf-probe.v1", "status": "OBSERVED",
              "binary": str(args.binary.resolve()), "native_sha256": args.sha256,
              "probe_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "cases": rows, "full_rewrite_complete": False}
    (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "cases": rows}, sort_keys=True))


if __name__ == "__main__":
    main()
