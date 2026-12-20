"""Canonical public handles for same-frame native leaf transitions."""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import sys
import traceback
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bindings/python"))
from heptatorch import TensorSession, float32, float64
from heptatorch._native import NativeError, reference


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--binary", type=Path, required=True)
    p.add_argument("--sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    assert hashlib.sha256(a.binary.read_bytes()).hexdigest() == a.sha256
    a.output.mkdir(parents=True, exist_ok=False)
    cases = []
    for dtype in (float32, float64):
        for rank in (0, 1, 2, 4, 5, 64):
            for tracked in (False, True):
                name = f"{dtype.name}_rank{rank}_tracked{int(tracked)}"
                row = {"case": name, "status": "FAIL"}
                try:
                    with TensorSession(a.binary, expected_sha256=a.sha256, trace_directory=a.output / name) as s:
                        x = s.from_bytes(struct.pack("<" + dtype.format, 2.), (1,) * rank,
                                         dtype=dtype, requires_grad=tracked)
                        responses = s.native.request([(19, x._handle), (90, reference(1), 1),
                                                      (90, reference(1), 0), (90, reference(1), 1)])
                        handle = responses[0].value
                        row["returned_handles"] = [r.value for r in responses]
                        assert handle >> 32 and ((handle >> 24) & 255) == 1
                        assert all(r.value == handle and not r.payload for r in responses)
                        y = s._wrap(responses[0], rankn=rank > 4)
                        assert y.is_leaf and y.requires_grad and y.to_bytes() == x.to_bytes()
                        assert y.metadata().storage_id == x.metadata().storage_id
                        assert x.requires_grad is tracked and s.audit()
                        before = y.metadata()
                        try:
                            s.native.request([(90, handle, 0), (90, handle, 2)])
                        except NativeError as error:
                            assert error.status == 7
                        else:
                            raise AssertionError("invalid flag accepted")
                        assert y.metadata() == before and s.audit()
                    row["status"] = "PASS"
                except Exception:
                    row["error"] = traceback.format_exc()
                path = a.output / name / "transport.json"
                if path.exists():
                    t = json.loads(path.read_bytes())
                    row["frames"] = t["completed_frames"]
                    clean = t["process_stopped"] and t["clean_eof"] and t["exit_code"] == 0 and not t["cleanup_errors"] and t["binary_before"] == t["binary_after"]
                    row["clean_transport"] = bool(clean)
                    if not clean:
                        row["status"] = "FAIL"
                else:
                    row["status"] = "FAIL"
                cases.append(row)
                print(json.dumps(row, sort_keys=True), flush=True)
    passed = sum(r["status"] == "PASS" for r in cases)
    report = {"schema": "heptatorch.canonical-leaf-reference.v1", "native_sha256": a.sha256,
              "status": "PASS" if passed == len(cases) else "FAIL", "total": len(cases),
              "passed": passed, "cases": cases, "full_pytorch_qualification": False,
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (a.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "total", "passed")}), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
