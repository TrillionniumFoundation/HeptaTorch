"""Compare frozen alpha/int64 native observations with one fixed Torch capture."""
import argparse
import hashlib
import json
import math
import os
import stat
import struct
import sys
from pathlib import Path

FIXTURE = {"bytes": 48940, "sha256": "093c7221b23a63a4fa61e688dd433085491abb7bbc43b43e6bd69a566f4163e3"}
CAPTURE = {"bytes": 6645, "sha256": "b5cc7a422f2ad26378a8ec8bb81f37bc54e9c2317227a459f0f5976c1c99c6ea"}
IMAGE = {"bytes": 14000128, "sha256": "617691f0970840ea249982bb3289cc8dd2877e2c337380bcdc4d7bbb5762cbaf"}
GROUPS = ["candidate-actual-v5", "extras-candidate-v5", "default-candidate-v5"]
DTYPES = {"float32": (4, "f"), "float64": (8, "d"), "int64": (8, "q")}


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())


def identity(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink()
    return {"physical": [s.st_dev, s.st_ino, s.st_mode, s.st_nlink,
                         s.st_size, s.st_mtime_ns, s.st_ctime_ns],
            **pin(path.read_bytes())}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    root, reference = args.root.resolve(), args.reference.resolve()
    fixture_path = root / "inputs/torch-reference-v1.json"
    assert pin(fixture_path.read_bytes()) == FIXTURE
    assert pin((reference / "executed-source/fixture.json").read_bytes()) == FIXTURE
    assert pin((reference / "executed-source/capture_torch.py").read_bytes()) == CAPTURE
    fixture = json.loads(fixture_path.read_bytes())
    cases = fixture["cases"]
    assert len(cases) == 68 and len({c["id"] for c in cases}) == 68
    assert fixture["ieee_policy"] == {
        "NaN": "classification; preserve raw payload but do not require a particular payload",
        "finite": "exact words", "infinity": "exact sign", "zero": "exact sign bit"}
    paths = [Path(__file__).resolve(), fixture_path]
    paths += [p for p in reference.rglob("*") if p.is_file()]
    paths += [root / group / "actual" / name for group in GROUPS
              for name in ("cases-result.json", "controls-result.json", "report.json")]
    before = {str(p): identity(p) for p in paths}
    report = json.loads((reference / "report.json").read_bytes())
    assert report["status"] == "PASS_CAPTURE" and report["returned"] == report["cases"] == 68
    assert report["failures"] == []
    assert report["torch_version"] == "2.15.0+cpu"
    assert report["torch_git_version"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
    assert report["inputs_and_interpreter_physically_unchanged"] and report["torch_modules_physically_unchanged"]
    assert (reference / "inputs-before-import.json").read_bytes() == (reference / "inputs-after.json").read_bytes()
    assert (reference / "torch-before.json").read_bytes() == (reference / "torch-after.json").read_bytes()
    original_inputs = json.loads((reference / "inputs-before-import.json").read_bytes())
    assert original_inputs[0]["sha256"] == "56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574"
    assert not report["source33_qualified"] and not report["original35_qualified"] and not report["full_rewrite_complete"]
    torch_rows = json.loads((reference / "cases-result.json").read_bytes())
    assert len(torch_rows) == 68
    torch_by_id = {r["id"]: r for r in torch_rows}
    assert len(torch_by_id) == 68
    native_by_id, native_reports = {}, []
    for group in GROUPS:
        actual = root / group / "actual"
        r = json.loads((actual / "report.json").read_bytes())
        assert r["image"] == IMAGE and r["inputs_physically_unchanged"]
        assert not r["default_promoted"] and not r["source33_qualified"] and not r["original35_qualified"]
        rows = json.loads((actual / "cases-result.json").read_bytes())
        assert all(x["status"] == "PASS" for x in rows)
        assert not (set(native_by_id) & {x["id"] for x in rows})
        native_by_id.update({x["id"]: x for x in rows})
        native_reports.append(r)
    expected_ids = {c["id"] for c in cases}
    assert set(native_by_id) == set(torch_by_id) == expected_ids
    assert sum(r["sessions"] for r in native_reports) == 98
    assert sum(r["frames"] for r in native_reports) == 2910
    checks, results = [], []

    def check(case, location, field, native, torch):
        row = {"case": case, "tensor": location, "field": field,
               "native": native, "Torch": torch, "equal": native == torch}
        checks.append(row)
        return row["equal"]

    def tensor(case, location, native, torch):
        count_before = len(checks)
        dtype = native["dtype"]
        assert dtype in DTYPES
        width, fmt = DTYPES[dtype]
        for field in ("dtype", "shape", "strides", "requires_grad", "is_leaf"):
            check(case, location, field, native[field], torch[field])
        check(case, location, "storage_offset_bytes", native["storage_offset_bytes"], torch["storage_offset"] * width)
        raw_native, raw_torch = bytes.fromhex(native["words"]), bytes.fromhex(torch["words"])
        check(case, location, "byte_count", len(raw_native), len(raw_torch))
        size = math.prod(native["shape"])
        assert len(raw_native) == size * width
        if len(raw_native) == len(raw_torch):
            for index in range(size):
                a = raw_native[index * width:(index + 1) * width]
                b = raw_torch[index * width:(index + 1) * width]
                if fmt in ("f", "d"):
                    av, bv = struct.unpack("<" + fmt, a)[0], struct.unpack("<" + fmt, b)[0]
                    if math.isnan(av) or math.isnan(bv):
                        row = {"case": case, "tensor": location, "field": "word[" + str(index) + "]",
                               "policy": "NaN classification; raw payloads retained",
                               "native": a.hex(), "Torch": b.hex(),
                               "equal": math.isnan(av) and math.isnan(bv)}
                        checks.append(row)
                        continue
                check(case, location, "word[" + str(index) + "]", a.hex(), b.hex())
        return len(checks) - count_before

    for case in cases:
        name = case["id"]
        n, t = native_by_id[name], torch_by_id[name]
        assert n["status"] == t["status"] == "PASS" and n["audit"] and t["inputs_unchanged"]
        wanted = {"output"}
        if case["family"] == "real":
            wanted.update(("input_gradient", "output_gradient"))
            if case["other"].get("scalar") is None:
                wanted.add("other_gradient")
        assert {key for key in ("output", "input_gradient", "other_gradient", "output_gradient") if key in n} == wanted
        assert {key for key in ("output", "input_gradient", "other_gradient", "output_gradient") if key in t} == wanted
        first = len(checks)
        observations = 0
        for key in sorted(wanted):
            tensor(name, key, n[key], t[key])
            observations += 1
        assert ("second_backward" in n) == ("second_backward" in t) == bool(case.get("repeat_backward"))
        if case.get("repeat_backward"):
            assert set(n["second_backward"]) == set(t["second_backward"]) == wanted - {"output"}
            for key in sorted(n["second_backward"]):
                tensor(name, "second_backward." + key, n["second_backward"][key], t["second_backward"][key])
                observations += 1
        subset = checks[first:]
        results.append({"id": name, "family": case["family"], "tensors": observations,
                        "checks": len(subset), "passed": all(c["equal"] for c in subset)})
    failures = [c for c in checks if not c["equal"]]
    assert before == {str(p): identity(p) for p in paths}
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    save(out / "input-identities.json", encoded(before))
    save(out / "checks.json", encoded(checks))
    save(out / "cases.json", encoded(results))
    save(out / "differences.json", encoded(failures))
    summary = {"status": "PASS" if not failures else "FAIL", "cases": len(results),
               "passed_cases": sum(r["passed"] for r in results), "failed_fields_or_words": len(failures),
               "tensor_observations": sum(r["tensors"] for r in results), "checks": len(checks),
               "native_sessions": 98, "native_frames": 2910, "image": IMAGE,
               "finite_and_integer_words_exact": not failures,
               "zero_and_infinity_signs_exact": not failures,
               "NaN_payload_equality_required": False, "raw_NaN_payloads_preserved": True,
               "inputs_physically_unchanged": True, "old_status7_control_failure_preserved": True,
               "native_executed": False, "Torch_executed": False, "source33_qualified": False,
               "original35_qualified": False, "default_promoted": False, "full_rewrite_complete": False}
    save(out / "report.json", encoded(summary))
    print(json.dumps(summary, sort_keys=True))
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
