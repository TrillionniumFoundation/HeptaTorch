#!/usr/bin/env python3
"""Run exact native half/BFloat16 construction and no-grad cast checks."""
import argparse, hashlib, json, struct, sys, traceback
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", required=True, type=Path)
    parser.add_argument("--native", required=True, type=Path)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    client, native, output = (p.absolute() for p in (args.client, args.native, args.output))
    if output.exists(): raise ValueError("fresh output required")
    digest = hashlib.sha256(native.read_bytes()).hexdigest()
    if digest != args.native_sha256: raise ValueError("native identity")
    output.mkdir(parents=True)
    sys.path.insert(0, str(client))
    import heptatorch as L
    client_pins = {str(p.relative_to(client)): dict(bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(client.rglob("*.py"))}
    report = dict(schema="heptatorch.highrank-half-entry.native.v1", native=str(native), native_sha256=digest, client=str(client), client_files=client_pins, cases=[], original196_qualification=False, numerical_fallback=False)
    for dtype_name, words in (("float16", (0x3c00, 0xc000)), ("bfloat16", (0x3f80, 0xc000))):
        for rank in (1, 5, 6, 64):
            for empty in (False, True):
                shape = (1,) * (rank - 1) + (0 if empty else 2,)
                raw = b"" if empty else struct.pack("<2H", *words)
                case = dict(dtype=dtype_name, shape=list(shape), input_raw_hex=raw.hex(), casts=[])
                held = []
                session = None
                try:
                    session = L.TensorSession(str(native), expected_sha256=digest, trace_directory=output / (dtype_name + "-r" + str(rank) + ("-empty" if empty else "-dense")), timeout=30)
                    x = session.from_bytes(raw, shape, dtype=getattr(L, dtype_name), requires_grad=True)
                    held.append(x)
                    m = x.metadata()
                    assert tuple(m.shape) == shape and m.dtype is getattr(L, dtype_name)
                    assert m.requires_grad and m.is_leaf and x.to_bytes() == raw
                    case["constructor"] = dict(requires_grad=bool(m.requires_grad), is_leaf=bool(m.is_leaf), raw_hex=x.to_bytes().hex())
                    with L.no_grad():
                        for target, expected in (("float32", b"" if empty else struct.pack("<2f", 1.0, -2.0)), ("float64", b"" if empty else struct.pack("<2d", 1.0, -2.0))):
                            y = x.to(dtype=getattr(L, target), copy=True)
                            held.append(y)
                            ym = y.metadata()
                            assert tuple(ym.shape) == shape and ym.dtype is getattr(L, target)
                            assert not ym.requires_grad and ym.is_leaf and y.to_bytes() == expected
                            case["casts"].append(dict(dtype=target, raw_hex=y.to_bytes().hex(), requires_grad=False))
                    case["status"] = "PASS"
                except Exception as exc:
                    case.update(status="FAIL", error=dict(type=type(exc).__name__, message=str(exc)), traceback=traceback.format_exc())
                finally:
                    cleanup_errors = []
                    for tensor in reversed(held):
                        try:
                            if not tensor._released: tensor.release()
                        except Exception as exc: cleanup_errors.append(type(exc).__name__ + ": " + str(exc))
                    if session is not None:
                        try: session.audit()
                        except Exception as exc: cleanup_errors.append(type(exc).__name__ + ": " + str(exc))
                        try: session.close()
                        except Exception as exc: cleanup_errors.append(type(exc).__name__ + ": " + str(exc))
                    case["cleanup_errors"] = cleanup_errors
                    if cleanup_errors: case["status"] = "FAIL"
                report["cases"].append(case)
    report["counts"] = dict(cases=len(report["cases"]), passed=sum(c["status"] == "PASS" for c in report["cases"]))
    report["status"] = "PASS_NATIVE_CONSTRUCTOR_AND_NO_GRAD_CASTS" if report["counts"]["passed"] == report["counts"]["cases"] else "FAIL_NATIVE_CONSTRUCTOR_OR_CAST"
    report["native_unchanged_after"] = hashlib.sha256(native.read_bytes()).hexdigest() == digest
    report["client_unchanged_after"] = all(dict(bytes=(client / n).stat().st_size, sha256=hashlib.sha256((client / n).read_bytes()).hexdigest()) == v for n, v in client_pins.items())
    if not report["native_unchanged_after"] or not report["client_unchanged_after"]: report["status"] = "FAIL_INPUT_CHANGED"
    (output / "REPORT.json").write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps(dict(status=report["status"], counts=report["counts"], report=str(output / "REPORT.json")), sort_keys=True))
    return 0 if report["status"].startswith("PASS_") else 1


if __name__ == "__main__": raise SystemExit(main())
