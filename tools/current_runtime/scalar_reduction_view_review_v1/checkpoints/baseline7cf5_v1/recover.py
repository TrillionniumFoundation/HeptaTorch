"""Restore complete finite test records and recheck their data; no native execution."""
import argparse
import base64
from fractions import Fraction
import gzip
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import shutil
import struct
import subprocess
import sys
import tarfile

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def content(path):
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        while True:
            chunk = stream.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
            size += len(chunk)
    return dict(bytes=size, sha256=h.hexdigest())

def safe(name):
    p = PurePosixPath(name)
    assert not p.is_absolute() and p.parts and all(x not in ("", ".", "..") for x in p.parts), name
    assert p.as_posix() == name, name
    return p

def framed_records(directory, expected_binary):
    terminal = json.loads((directory / "transport.json").read_bytes())
    assert terminal["exit_code"] == 0 and terminal["clean_eof"] and terminal["process_stopped"]
    assert not terminal["cleanup_errors"]
    assert terminal["binary_before"] == terminal["binary_after"] == expected_binary
    count = 0
    with (directory / "frames.jsonl").open() as ledger, \
            (directory / "requests.frames.bin").open("rb") as requests, \
            (directory / "responses.frames.bin").open("rb") as responses:
        for line in ledger:
            frame = json.loads(line)
            for kind, stream in (("request", requests), ("response", responses)):
                raw = stream.read(frame[kind]["bytes"])
                assert len(raw) == frame[kind]["bytes"] and len(raw) >= 16
                assert hashlib.sha256(raw).hexdigest() == frame[kind]["sha256"]
                assert struct.unpack_from("<Q", raw, 8)[0] + 16 == len(raw)
            count += 1
        assert not requests.read(1) and not responses.read(1)
    assert count == terminal["completed_frames"]
    return count

def observation_expectations(spec):
    expected={"reduction-before":(spec["expected_reduction"],[]),
              "view-before":(spec["expected_view"],spec["shape"])}
    for i,step in enumerate(spec["steps"]):
        prefix="step/"+str(i)
        expected[prefix+"/input-gradient"]=(step["expected_input_gradient"],[len(spec["values"])])
        expected[prefix+"/retained-view-gradient"]=(step["expected_output_gradient"],spec["shape"])
        expected[prefix+"/view-values-preserved"]=(spec["expected_view"],spec["shape"])
        if spec["retain_reduce"]:
            expected[prefix+"/retained-reduction-gradient"]=(step["expected_reduction_gradient"],[])
    return expected

def verify_actual(root, actual_relative, expected, original_rows, original_root):
    actual=root/safe(actual_relative)
    report=json.loads((actual/"report.json").read_bytes())
    matrix=json.loads((root/"matrix.json").read_bytes())
    assert report["schema"]=="heptatorch.f64.scalar-reduction-view.actual.v1"
    assert matrix["schema"]=="heptatorch.f64.scalar-reduction-view.rational-matrix.v1"
    assert report["torch_executed"] is False and matrix["torch_executed"] is False
    for key in ("hia_modified","native_rebuilt","default_qualified","source33_qualified","global_ownership_qualified"):
        assert report[key] is False
    assert report["inputs_before"]==report["inputs_after"]
    native_inputs=[]
    for name,info in report["inputs_before"].items():
        try:
            relative=Path(name).relative_to(original_root).as_posix()
        except ValueError:
            native_inputs.append({k:info[k] for k in ("bytes","sha256")})
            continue
        assert content(root/safe(relative))=={k:info[k] for k in ("bytes","sha256")}
        assert info["physical"]==original_rows[relative]["physical"]
    assert native_inputs==[expected["native"]]
    binary=expected["native"]
    specifications={x["name"]:x for x in matrix["cases"]}
    assert len(specifications)==len(report["cases"])==8
    assert [json.loads(x) for x in (actual/"cases.jsonl").read_text().splitlines()]==report["cases"]
    seen=set();frames=observations=passed=checks=0
    for row,case_expected in zip(report["cases"],expected["cases"]):
        name=row["name"]
        assert name in specifications and name not in seen and name==case_expected["name"]
        assert row["status"]==case_expected["status"] and row["stage"]==case_expected["stage"]
        seen.add(name);spec=specifications[name]
        count=framed_records(actual/name,binary)
        assert count==row["transport"]["frames"]==case_expected["frames"]
        for filename,info in row["transport"]["originals"].items():
            path=actual/name/safe(filename);relative=path.relative_to(root).as_posix()
            assert content(path)=={k:info[k] for k in ("bytes","sha256")}
            assert info["physical"]==original_rows[relative]["physical"]
        frames+=count
        expected_observations=observation_expectations(spec);observed=set()
        for item in row["observations"]:
            label=item["label"]
            assert label in expected_observations and label not in observed
            observed.add(label);wanted,shape=expected_observations[label]
            assert item["shape"]==shape
            raw=bytes.fromhex(item["data_hex"]);assert len(raw)%8==0
            values=struct.unpack("<"+str(len(raw)//8)+"d",raw)
            assert len(values)==len(wanted)
            assert all(math.isclose(v,float(Fraction(w)),rel_tol=2e-15,abs_tol=0.0) for v,w in zip(values,wanted))
            observations+=1
        checks+=len(row["checks"])
        if row["status"]=="PASS":
            passed+=1
            assert observed==set(expected_observations) and all(x["passed"] for x in row["checks"])
            life=row["lifecycle"]
            expected_labels=["reduction-before"]+["view/"+str(i)+"/"+t["op"] for i,t in enumerate(spec["transforms"])]
            if spec["release_parent"]:expected_labels.append("release-reduction")
            if spec["release_intermediates"]:expected_labels += ["release-intermediate/"+str(i) for i in range(len(spec["transforms"])-1)]
            assert [x["label"] for x in life]==expected_labels
            reduce_meta=life[0]["metadata"]
            final_meta=life[len(spec["transforms"])]["metadata"]
            assert reduce_meta["shape"]==[] and reduce_meta["requires_grad"] and not reduce_meta["is_leaf"]
            assert final_meta["shape"]==spec["shape"] and final_meta["strides"]==spec["strides"]
            assert final_meta["storage_id"]==reduce_meta["storage_id"]
            assert final_meta["requires_grad"] and not final_meta["is_leaf"]
            for item in life:
                if item["label"].startswith("release-"):assert item["status"]==0
        else:
            assert row["status"]=="FAIL" and row.get("error") and row["audit_after_failure"] is True
            assert case_expected["error_last_line"]==row["error"].splitlines()[-1]
    assert passed==report["passed"]==expected["passed"]
    assert frames==report["total_frames"]==expected["frames"]
    assert checks==report["total_checks"]==expected["checks"]
    assert report["status"]==expected["status"] and report["total"]==8
    outer=root/safe(expected["control_path"])
    terminal=json.loads((outer/"terminal.json").read_bytes())
    assert terminal["exit_code"]==expected["outer_exit_code"] and not terminal["timed_out"]
    assert terminal["stdout_eof"] and terminal["stderr_eof"] and terminal["stderr"]["bytes"]==0
    for name in ("stdout","stderr"):assert content(outer/(name+".bin"))==terminal[name]
    return dict(status="COMPLETE_RECORDED_RESULT_REPLAY",recorded_status=report["status"],
        passed=passed,total=8,frames=frames,checks=checks,mathematical_observations=observations,native_executed=False,torch_executed=False)

def restore_phase(index_root, output, phase):
    output.mkdir()
    archive = output / "archive.tar.gz"
    with archive.open("xb") as target:
        for item in phase["parts"]:
            path = index_root / safe(item["path"])
            assert content(path) == {k: item[k] for k in ("bytes", "sha256")}
            encoded_part = path.read_bytes()
            assert encoded_part.endswith(b"\n") and b"\n" not in encoded_part[:-1]
            decoded = base64.b64decode(encoded_part[:-1], validate=True)
            assert len(decoded) == item["decoded_bytes"]
            assert hashlib.sha256(decoded).hexdigest() == item["decoded_sha256"]
            target.write(decoded)
    assert content(archive) == phase["archive"]
    h = hashlib.sha256()
    total = 0
    with gzip.open(archive, "rb") as source:
        while True:
            chunk = source.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
            total += len(chunk)
    assert dict(bytes=total, sha256=h.hexdigest()) == phase["tar"]
    restored = output / "originals"
    restored.mkdir()
    seen = set()
    rows = {}
    with tarfile.open(archive, "r|gz") as tf:
        iterator = iter(tf)
        first = next(iterator)
        assert first.isreg() and first.name == "manifest.json"
        raw = tf.extractfile(first).read()
        assert dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == phase["manifest"]
        manifest = json.loads(raw)
        for row in manifest["files"]:
            name = safe(row["path"]).as_posix()
            assert name not in rows
            rows[name] = row
        for member in iterator:
            assert member.isreg() and member.name.startswith("originals/")
            relative = safe(member.name[len("originals/"):]).as_posix()
            assert relative in rows and relative not in seen
            row = rows[relative]
            assert member.size == row["bytes"] and member.mode == row["mode"]
            path = restored / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as target:
                shutil.copyfileobj(tf.extractfile(member), target, 65536)
            path.chmod(row["mode"])
            assert content(path) == {key: row[key] for key in ("bytes", "sha256")}
            seen.add(relative)
    assert seen == set(rows) and len(rows) == phase["logical_files"]
    assert sum(row["bytes"] for row in rows.values()) == phase["logical_bytes"]
    oracle = output / "oracle-replay"
    oracle.mkdir()
    script = oracle / "freeze_matrix.py"
    shutil.copyfile(restored / "freeze_matrix.py", script)
    completed = subprocess.run([sys.executable, "-I", "-S", "-B", str(script)],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
    (oracle / "stdout.bin").write_bytes(completed.stdout)
    (oracle / "stderr.bin").write_bytes(completed.stderr)
    assert completed.returncode == 0 and not completed.stderr
    assert (oracle / "matrix.json").read_bytes() == (restored / "matrix.json").read_bytes()
    replay = verify_actual(restored, phase["actual_path"], phase["recorded_result"],
                           rows, Path(phase["original_root"]))
    return dict(phase=phase["name"], logical_files=len(rows), logical_bytes=phase["logical_bytes"],
                original_physical_identities_not_reused=True, oracle_recreated_byte_exact=True,
                actual_record_replay=replay)

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--index", type=Path, default=Path(__file__).with_name("archive-index.json"))
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    index = json.loads(a.index.read_bytes())
    assert index["schema"] == "heptatorch.scalar-reduction-view.archive-index.v1"
    a.output.mkdir(parents=True, exist_ok=False)
    reports = []
    for phase in index["phases"]:
        reports.append(restore_phase(a.index.parent, a.output / phase["name"], phase))
    result = dict(status="COMPLETE_ARCHIVES_AND_RECORDED_NUMERICAL_OBSERVATIONS_REPLAYED",
        phases=reports, native_executed=False, torch_executed=False,
        source33_qualified=False, original35_qualified=False,
        global_ownership_qualified=False, full_pytorch_rewrite_complete=False)
    (a.output / "report.json").write_bytes(encoded(result))
    print(json.dumps(result, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
