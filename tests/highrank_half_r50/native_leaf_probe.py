#!/usr/bin/env python3
"""Exercise checked HIA half leaf construction and public lifetime operations."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback

def pin(path):
    raw = Path(path).read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    client = args.client.resolve(strict=True)
    native = args.native.resolve(strict=True)
    native_pin = pin(native)
    sys.path.insert(0, str(client))
    import heptatorch as h
    rows = []
    for dtype_name, words in (("float16", (0x3C00, 0xC000)),
                              ("bfloat16", (0x3F80, 0xC000))):
        for rank in (5, 6, 16, 64):
            row = {"dtype": dtype_name, "rank": rank, "steps": {}}
            shape = (1,) * (rank - 1) + (2,)
            raw = struct.pack("<2H", *words)
            session = h.TensorSession(str(native), expected_sha256=native_pin["sha256"],
                                      trace_directory=output / f"{dtype_name}-{rank}", timeout=10)
            tensor = None
            try:
                tensor = session.from_bytes(raw, shape, dtype=getattr(h, dtype_name), requires_grad=True)
                row["steps"]["construct"] = True
                physical = session.native.command(202, 1, 2, tensor._handle)
                meta_words = struct.unpack("<" + str(len(physical.payload) // 8) + "Q", physical.payload)
                assert meta_words[1:4] == (getattr(h, dtype_name).value, rank, 2)
                assert meta_words[9] == 1
                row["steps"]["native_leaf_metadata"] = True
                values = session.native.command(202, 1, 3, tensor._handle)
                assert values.payload == raw
                row["steps"]["native_leaf_read"] = True
                metadata = tensor.metadata()
                assert metadata.shape == shape and metadata.requires_grad and metadata.is_leaf
                row["steps"]["public_metadata"] = True
                assert tensor.to_bytes() == raw
                row["steps"]["public_read"] = True
                tensor.release()
                row["steps"]["public_release"] = True
                assert session.audit()
                row["steps"]["final_audit"] = True
                row["status"] = "PASS"
            except Exception as error:
                row.update(status="FAIL", error={"type": type(error).__name__, "message": str(error)},
                           traceback=traceback.format_exc())
            finally:
                try:
                    session.close()
                    row["closed"] = True
                except Exception as error:
                    row["closed"] = False
                    row["close_error"] = str(error)
                    row["status"] = "FAIL"
            rows.append(row)
            print(json.dumps({k: row[k] for k in ("dtype", "rank", "steps", "status")}), flush=True)
    report = {"schema": "heptatorch.highrank-half-native-leaf.r50.v1",
              "native": {"path": str(native), **native_pin},
              "client_files": {str(p.relative_to(client)): pin(p) for p in sorted(client.rglob("*.py"))},
              "cases": rows, "passed": sum(r["status"] == "PASS" for r in rows),
              "native_executed": True, "cast_backward_qualification": False,
              "original_highrank196_qualification": False}
    assert pin(native) == native_pin
    (output / "REPORT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return 0 if report["passed"] == len(rows) else 1

if __name__ == "__main__":
    raise SystemExit(main())

