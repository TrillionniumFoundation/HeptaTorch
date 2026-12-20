"""Unchanged detached-leaf contracts on parent and repaired HIA images."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import struct
import sys
import traceback

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bindings/python"))
from heptatorch import TensorSession, float32, float64, int64, bool as bool_dtype
from heptatorch._native import NativeError, reference


def pin(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def raw(values, dtype):
    return struct.pack("<" + str(len(values)) + dtype.format, *values)


def leaf(session, dtype, shape, kind):
    original = session.from_bytes(raw([float(i % 3 + 1) for i in range(math.prod(shape))], dtype),
                                  shape, dtype=dtype, requires_grad=kind != "plain")
    source = original * original if kind == "nonleaf" else original
    before, values = source.metadata(), source.to_bytes()
    if kind == "tracked":
        rows = session.native.request([(19, source._handle), (90, reference(1), 1)])
        detached = session._wrap(rows[0], rankn=len(shape) > 4)
    else:
        detached = source.detach()
        assert detached.is_leaf and not detached.requires_grad
        detached.requires_grad_(True)
    after = detached.metadata()
    assert detached._handle != source._handle and after.is_leaf and after.requires_grad
    assert after.shape == before.shape and after.strides == before.strides and after.dtype is dtype
    assert detached.to_bytes() == values
    assert (after.storage_id, after.version_id, after.version) == (before.storage_id, before.version_id, before.version)
    assert detached.grad is None and original.grad is None
    seed = session.ones(shape, dtype=dtype)
    expected = raw([1.] * math.prod(shape), dtype)
    detached.backward(seed)
    assert detached.grad.to_bytes() == expected and original.grad is None
    assert source.requires_grad == (kind != "plain") and session.audit()
    detached.zero_grad()
    assert detached.grad is None
    detached.requires_grad_(False)
    assert not detached.requires_grad and detached.is_leaf
    detached.requires_grad_(True)
    detached.backward(seed)
    assert detached.grad.to_bytes() == expected and original.grad is None and session.audit()


def strided(session, dtype, transpose):
    base = session.tensor([[1., 2., 3.], [4., 5., 6.]], dtype=dtype)
    source = base.transpose(0, 1) if transpose else base.as_strided((2,), (2,), 1)
    before, values = source.metadata(), source.to_bytes()
    detached = source.detach().requires_grad_(True)
    after = detached.metadata()
    assert detached.to_bytes() == values and after.shape == before.shape and after.strides == before.strides
    assert after.storage_offset_bytes == before.storage_offset_bytes
    assert after.storage_id == before.storage_id and after.version_id == before.version_id
    detached.backward(session.ones(before.shape, dtype=dtype))
    assert detached.grad.to_bytes() == raw([1.] * before.numel, dtype)
    assert base.grad is None and source.grad is None and session.audit()


def lifetime(session, dtype):
    base = session.tensor([2., 3.], dtype=dtype, requires_grad=True)
    first = base.detach()
    second = first.detach().requires_grad_(True)
    before = second.metadata()
    base.release()
    first.release()
    assert second.to_bytes() == raw([2., 3.], dtype)
    assert second.metadata().storage_id == before.storage_id and session.audit()
    second.backward(session.tensor([4., 5.], dtype=dtype))
    assert second.grad.to_bytes() == raw([4., 5.], dtype)
    second.zero_grad()
    second.release()
    assert session.audit()


def refusal(session, dtype):
    source = session.tensor([2., 3.], dtype=dtype)
    before = source.metadata(), source.to_bytes()
    try:
        session.native.request([(19, source._handle), (90, reference(1), 2)])
    except NativeError as error:
        assert error.status == 7
    else:
        raise AssertionError("non-boolean requires_grad was accepted")
    assert (source.metadata(), source.to_bytes()) == before
    assert source.grad is None and session.audit()
    source.detach().requires_grad_(True)
    assert session.audit()


def integral(session, dtype):
    source = session.tensor([1, 0], dtype=dtype)
    detached = source.detach()
    before = detached.metadata(), detached.to_bytes()
    assert detached.to_bytes() == source.to_bytes() and detached.dtype is dtype
    try:
        detached.requires_grad_(True)
    except NativeError as error:
        assert error.status in (5, 7)
    else:
        raise AssertionError("integral gradient tracking was accepted")
    assert (detached.metadata(), detached.to_bytes()) == before and session.audit()


def cases():
    result = []
    shapes = [(), (3,), (2, 2), (1, 2, 2), (1, 1, 2, 2), (1, 1, 1, 2, 2), (0,)]
    for dtype in (float32, float64):
        for shape in shapes:
            for kind in ("plain", "tracked", "nonleaf"):
                if len(shape) > 4 and kind == "nonleaf":
                    continue
                name = f"{dtype.name}_rank{len(shape)}_{'empty' if 0 in shape else 'dense'}_{kind}"
                result.append((name, lambda s, d=dtype, sh=shape, k=kind: leaf(s, d, sh, k)))
        result.extend([(dtype.name + "_transpose", lambda s, d=dtype: strided(s, d, True)),
                       (dtype.name + "_offset_stride", lambda s, d=dtype: strided(s, d, False)),
                       (dtype.name + "_release_sources", lambda s, d=dtype: lifetime(s, d)),
                       (dtype.name + "_atomic_refusal", lambda s, d=dtype: refusal(s, d))])
    result.extend((dtype.name + "_control", lambda s, d=dtype: integral(s, d)) for dtype in (int64, bool_dtype))
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    image = pin(args.binary.read_bytes())
    assert image["sha256"] == args.sha256
    args.output.mkdir(parents=True, exist_ok=False)
    rows = []
    for name, test in cases():
        row = {"case": name, "status": "FAIL"}
        try:
            with TensorSession(args.binary, expected_sha256=args.sha256,
                               trace_directory=args.output / name) as session:
                test(session)
                assert session.audit()
            row["status"] = "PASS"
        except Exception:
            row["error"] = traceback.format_exc()
        path = args.output / name / "transport.json"
        if path.is_file():
            terminal = json.loads(path.read_bytes())
            row["frames"] = terminal["completed_frames"]
            row["transport"] = pin(path.read_bytes())
            clean = (terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0
                     and not terminal["cleanup_errors"] and terminal["binary_before"] == terminal["binary_after"] == image)
            row["clean_transport"] = bool(clean)
            if not clean:
                row["status"] = "FAIL"
        else:
            row["status"] = "FAIL"
        rows.append(row)
        print(json.dumps(row, sort_keys=True), flush=True)
    report = {"schema": "heptatorch.f64-detach-leaf.native-matrix.v1", "native": image,
              "test_source": pin(Path(__file__).read_bytes()), "total": len(rows),
              "passed": sum(row["status"] == "PASS" for row in rows), "cases": rows,
              "full_pytorch_qualification": False}
    report["status"] = "PASS" if report["passed"] == report["total"] else "FAIL"
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "total", "passed")}), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
