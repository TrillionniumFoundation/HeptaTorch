"""Native rank and gradient boundaries for the next client layout admission."""
import argparse
import contextlib
import hashlib
import json
import struct
import sys
from pathlib import Path


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def error(exc):
    return {"type": type(exc).__name__, "status": getattr(exc, "status", None), "message": str(exc)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.client = args.client.resolve(strict=True)
    args.native = args.native.resolve(strict=True)
    clients = {p.relative_to(args.client).as_posix(): pin(p) for p in sorted(args.client.rglob("*.py"))}
    assert len(clients) == 14
    native = pin(args.native)
    assert native["sha256"] == args.native_sha256
    args.output.mkdir(parents=True, exist_ok=False)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(args.client))
    import heptatorch as ht
    rows = []
    for dtype in ht.DType:
        row = {"dtype": dtype.name, "kind": "requires_grad", "operations": []}
        rows.append(row)
        objects = []
        with ht.TensorSession(args.native, expected_sha256=args.native_sha256,
                              trace_directory=args.output / dtype.name) as session:
            try:
                x = session.ones((2, 2), dtype=dtype)
                objects.append(x)
                try:
                    x.requires_grad_(True)
                    row["enabled"] = x.requires_grad
                except Exception as exc:
                    row["enable_error"] = error(exc)
                if row.get("enabled"):
                    v = x.transpose(0, 1)
                    objects.append(v)
                    for disabled in (False, True):
                        for opcode in (144, 143, 145):
                            result = {"opcode": opcode, "no_grad": disabled}
                            row["operations"].append(result)
                            try:
                                with ht.no_grad() if disabled else contextlib.nullcontext():
                                    wire = session.native.command(opcode, v._handle, 1 if opcode == 143 else 0)
                                    if opcode == 144:
                                        result["query"] = wire.value
                                    else:
                                        y = session._wrap(wire)
                                        objects.append(y)
                                        result.update(requires_grad=y.requires_grad, is_leaf=y.is_leaf,
                                                      grad_fn=None if y.grad_fn is None else type(y.grad_fn).__name__)
                                        if not disabled:
                                            seed = session.ones(y.shape, dtype=dtype)
                                            objects.append(seed)
                                            try:
                                                y.backward(seed)
                                                grad = x.grad
                                                if grad is not None:
                                                    objects.append(grad)
                                                    result["grad_bytes"] = grad.to_bytes().hex()
                                                result["backward"] = "PASS"
                                                x.zero_grad()
                                            except Exception as exc:
                                                result["backward_error"] = error(exc)
                                result["accepted"] = True
                            except Exception as exc:
                                result["error"] = error(exc)
                row["audit_before_release"] = session.audit()
            except Exception as exc:
                row["error"] = error(exc)
            finally:
                seen = set()
                for obj in reversed(objects):
                    if id(obj) not in seen:
                        seen.add(id(obj))
                        try:
                            obj.release()
                        except Exception as exc:
                            row.setdefault("release_errors", []).append(error(exc))
                try:
                    row["audit_after_release"] = session.audit()
                except Exception as exc:
                    row["audit_after_release"] = error(exc)
    with ht.TensorSession(args.native, expected_sha256=args.native_sha256,
                          trace_directory=args.output / "rank_boundaries") as session:
        for rank in range(65):
            x = session.from_bytes(struct.pack("<H", 0x8000), (1,) * rank, dtype=ht.float16)
            row = {"kind": "rank", "rank": rank, "operations": {}}
            rows.append(row)
            for opcode in (144, 143, 145):
                try:
                    wire = session.native.command(opcode, x._handle, 1 if opcode == 143 else 0)
                    if opcode != 144:
                        y = session._wrap(wire)
                        assert y.to_bytes() == struct.pack("<H", 0x8000)
                        if y is x:
                            session._release_owned_public_reference(y._handle, rankn=y._rankn)
                        else:
                            y.release()
                    row["operations"][str(opcode)] = "PASS"
                except Exception as exc:
                    row["operations"][str(opcode)] = error(exc)
            if rank == 5:
                y = x.squeeze()
                reduced = {"kind": "rankn_squeezed", "shape": y.shape, "rankn": y._rankn, "operations": {}}
                rows.append(reduced)
                for opcode in (144, 143, 145):
                    try:
                        wire = session.native.command(opcode, y._handle, 1 if opcode == 143 else 0)
                        reduced["operations"][str(opcode)] = "PASS"
                        if opcode != 144:
                            z = session._wrap(wire)
                            if z is y:
                                session._release_owned_public_reference(y._handle, rankn=y._rankn)
                            else:
                                z.release()
                    except Exception as exc:
                        reduced["operations"][str(opcode)] = error(exc)
                y.release()
            x.release()
            row["audit"] = session.audit()
    assert clients == {p.relative_to(args.client).as_posix(): pin(p) for p in sorted(args.client.rglob("*.py"))}
    assert native == pin(args.native)
    result = {"schema": "heptatorch.layout-boundaries.r49.v1", "status": "DISCOVERY_COMPLETE",
              "native": native, "client_files": clients, "probe": pin(Path(__file__)), "rows": rows,
              "native_compiled": False, "workers": 1}
    (args.output / "RESULT.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"cases": len(rows), "status": result["status"]}), flush=True)


if __name__ == "__main__":
    main()
