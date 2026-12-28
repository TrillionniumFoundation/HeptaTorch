#!/usr/bin/env python3
"""Exercise the second admitted named origin, transpose (113), natively."""
import argparse
import gc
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
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for key in ("assembly", "build", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    binary = (args.build / "heptatorch").resolve(strict=True)
    image = pin(binary)
    client = (args.assembly / "client14").resolve(strict=True)
    clients = {str(p.relative_to(client)): pin(p) for p in client.rglob("*.py")}
    sys.path.insert(0, str(client))
    import heptatorch as h
    rows = []
    for dtype in ("float16", "bfloat16"):
        for rank in (5, 6):
            row = {"id": f"{dtype}-rank{rank}-transpose", "events": []}
            session = h.TensorSession(str(binary), expected_sha256=image["sha256"],
                                      trace_directory=output / row["id"], timeout=10)
            held, graph = [], None

            def check(label):
                assert session.audit()
                row["events"].append({"step": label, "live_audit": True})

            try:
                shape = (1,) * (rank - 2) + (2, 3)
                vshape = (1,) * (rank - 2) + (3, 2)
                raw = bytes.fromhex("003c0040003800bc00c00000" if dtype == "float16" else "803f0040003f80bf00c00000")
                root = session.from_bytes(raw, shape, dtype=getattr(h, dtype), requires_grad=True)
                held.append(root); check("construct")
                view = root.transpose(rank - 2, rank - 1)
                held.append(view); check("transpose")
                assert view.metadata().shape == vshape
                graph = view.grad_fn
                assert graph.name() == "TransposeBackward0"
                assert (graph._saved_dim0, graph._saved_dim1) == (rank - 2, rank - 1)
                check("saved_transpose_axes")
                graph = None; gc.collect(); check("release_graph")
                cast = view.to(h.float32, copy=True)
                held.append(cast); check("cast")
                seed = session.from_bytes(struct.pack("<6f", .5, 1, 2, -.5, -1, -2), vshape, dtype=h.float32)
                held.append(seed); check("seed")
                for i in (1, 2, 3):
                    cast.backward(seed, retain_graph=i == 1); check(f"backward_{i}")
                    grad = root.grad
                    assert grad is not None
                    held.append(grad)
                    assert grad.metadata().version == i and grad.metadata().shape == shape
                    values = tuple(i * value for value in (.5, 2, -1, 1, -.5, -2))
                    expected = struct.pack("<6e", *values) if dtype == "float16" else struct.pack("<6H", *(struct.unpack("<I", struct.pack("<f", v))[0] >> 16 for v in values))
                    assert grad.to_bytes() == expected
                    check(f"gradient_{i}"); grad.release(); held.remove(grad); check(f"gradient_release_{i}")
                row["status"] = "PASS"
            except Exception as error:
                row.update(status="FAIL", error=repr(error), traceback=traceback.format_exc())
            finally:
                graph = None; gc.collect()
                for i, tensor in enumerate(reversed(held)):
                    try:
                        tensor.release(); check(f"release_{i}")
                    except Exception as error:
                        row.update(status="FAIL", cleanup_error=repr(error))
                try:
                    check("cleanup"); session.close()
                except Exception as error:
                    row.update(status="FAIL", close_error=repr(error))
            rows.append(row)
            print(json.dumps(row), flush=True)
    assert pin(binary) == image and clients == {str(p.relative_to(client)): pin(p) for p in client.rglob("*.py")}
    report = {"schema": "heptatorch.highrank-half-transpose-release.r50.v1", "cases": rows,
              "passed": sum(row["status"] == "PASS" for row in rows), "native": image,
              "client_files": clients, "test": pin(__file__), "native_executed": True,
              "whole_owner_wire_qualification": False, "full_highrank196_qualification": False}
    (output / "REPORT.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    return 0 if report["passed"] == 4 else 1


if __name__ == "__main__":
    raise SystemExit(main())
