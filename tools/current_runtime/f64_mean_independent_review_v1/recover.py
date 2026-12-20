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

def framed_records(directory, expected_binary, expected_exit=0, expected_clean=True):
    terminal = json.loads((directory / "transport.json").read_bytes())
    assert terminal["exit_code"] == expected_exit and terminal["clean_eof"] is expected_clean
    assert terminal["process_stopped"] and terminal["automatic_request_retry"] is False
    assert terminal["stderr"]["bytes"] == 0 and terminal["stdout_after_responses"]["bytes"] == 0
    assert not terminal["cleanup_errors"]
    assert terminal["binary_before"] == expected_binary
    if expected_clean:
        assert terminal["binary_after"] == expected_binary
    else:
        assert expected_exit == -15 and terminal["binary_after"] is None
        assert terminal["error"] == "session aborted; request not retried"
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
    assert count == terminal["completed_frames"] == terminal["attempted_frames"]
    return count

def observation_expectations(spec):
    expected = {}
    for i, graph in enumerate(spec["graphs"]):
        prefix = "graph/" + str(i)
        if "view" in graph:
            expected[prefix + "/parent-view"] = (
                [graph["values"][j] for j in graph["logical_indices"]], graph["view"]["shape"])
        expected[prefix + "/forward"] = (graph["expected_forward"], [])
        if graph.get("nested"):
            expected[prefix + "/nested-forward"] = (graph["expected_forward"], [])
    for step_i, step in enumerate(spec["steps"]):
        for graph_i, (graph, values) in enumerate(zip(spec["graphs"], step["expected_graphs"])):
            prefix = "step/" + str(step_i) + "/graph/" + str(graph_i)
            if values["input_gradient"] is not None:
                expected[prefix + "/input-gradient"] = (values["input_gradient"], graph["shape"])
            if values["output_gradient"] is not None:
                expected[prefix + "/retained-output-gradient"] = (values["output_gradient"], [])
            expected[prefix + "/forward-preserved"] = (graph["expected_forward"], [])
    return expected

def verify_actual(root, actual_relative, expected, original_rows, original_root):
    actual = root / safe(actual_relative)
    report = json.loads((actual / "report.json").read_bytes())
    matrix = json.loads((root / "matrix.json").read_bytes())
    assert report["schema"] == "heptatorch.mean.f64.independent.actual.v1"
    assert matrix["schema"] == "heptatorch.mean.f64.independent.rational-matrix.v1"
    assert report["torch_executed"] is False and matrix["torch_executed"] is False
    for key in ("source33_qualified", "original35_qualified", "global_ownership_qualified",
                "full_pytorch_rewrite_complete", "full_numerical_interoperability_qualified"):
        assert report[key] is False
    assert report["input_identities_unchanged"]
    assert report["native_before"] == report["native_after"]
    assert report["sources_before"] == report["sources_after"]
    binary = {key: report["native_before"][key] for key in ("bytes", "sha256")}
    assert binary == expected["native"]
    for name, info in report["sources_before"].items():
        relative = Path(name).relative_to(original_root).as_posix()
        assert content(root / safe(relative)) == {k: info[k] for k in ("bytes", "sha256")}
        assert info["physical"] == original_rows[relative]["physical"]
    specifications = {row["name"]: row for row in matrix["cases"]}
    journal = [json.loads(line) for line in (actual / "cases.jsonl").read_text().splitlines()]
    assert journal == report["cases"]
    assert len(report["cases"]) == len(specifications) == 8
    seen = set()
    frames = observations = 0
    passed = 0
    for row in report["cases"]:
        name = row["name"]
        assert name in specifications and name not in seen
        seen.add(name)
        count = framed_records(actual / name, binary)
        assert count == row["transport"]["frames"]
        for filename, info in row["transport"]["originals"].items():
            path = actual / name / safe(filename)
            relative = path.relative_to(root).as_posix()
            assert content(path) == {k: info[k] for k in ("bytes", "sha256")}
            assert info["physical"] == original_rows[relative]["physical"]
        frames += count
        expected_observations = observation_expectations(specifications[name])
        observed = set()
        for item in row["observations"]:
            label = item["label"]
            if label.endswith("/release"):
                assert isinstance(item["handle"], int)
                continue
            assert label in expected_observations and label not in observed, label
            observed.add(label)
            wanted, shape = expected_observations[label]
            assert item["shape"] == shape
            raw = bytes.fromhex(item["data_hex"])
            assert len(raw) % 8 == 0
            numbers = struct.unpack("<" + str(len(raw) // 8) + "d", raw)
            if wanted == "nan":
                assert len(numbers) == 1 and math.isnan(numbers[0])
            else:
                assert len(numbers) == len(wanted)
                for value, rational in zip(numbers, wanted):
                    assert math.isclose(value, float(Fraction(rational)), rel_tol=2e-15, abs_tol=0.0)
            observations += 1
        if row["status"] == "PASS":
            passed += 1
            assert observed == set(expected_observations)
            assert all(check["passed"] for check in row["checks"])
        else:
            assert row["status"] == "FAIL" and "error" in row
    assert passed == report["passed"] == expected["passed"]
    assert frames == report["total_frames"] == expected["frames"]
    assert report["total"] == 8 and report["status"] == expected["status"]
    return dict(status="COMPLETE_RECORDED_RESULT_REPLAY", recorded_status=report["status"],
                passed=passed, total=8, frames=frames, mathematical_observations=observations,
                native_executed=False, torch_executed=False)


def record_input_bindings(root, report, rows, original_root, allowed_native):
    assert report["inputs_before"] == report["inputs_after"]
    for name, info in report["inputs_before"].items():
        p = Path(name)
        try:
            relative = p.relative_to(original_root).as_posix()
        except ValueError:
            assert {k: info[k] for k in ("bytes", "sha256")} in allowed_native
            continue
        assert relative in rows
        assert content(root / safe(relative)) == {k: info[k] for k in ("bytes", "sha256")}
        assert info["physical"] == rows[relative]["physical"]

def data_observations(row, specification):
    expected = observation_expectations(specification)
    seen = set()
    for item in row["observations"]:
        label = item["label"]
        if label.endswith("/release"):
            assert isinstance(item["handle"], int)
            continue
        assert label in expected and label not in seen
        seen.add(label)
        wanted, shape = expected[label]
        assert item["shape"] == shape
        raw = bytes.fromhex(item["data_hex"])
        assert len(raw) % 8 == 0
        values = struct.unpack("<" + str(len(raw) // 8) + "d", raw)
        if wanted == "nan":
            assert len(values) == 1 and math.isnan(values[0])
        else:
            assert len(values) == len(wanted)
            assert all(math.isclose(x, float(Fraction(y)), rel_tol=2e-15, abs_tol=0.0)
                       for x, y in zip(values, wanted))
    if row["status"] == "PASS":
        assert seen == set(expected)
        assert all(check["passed"] for check in row["checks"])
    else:
        assert row["status"] == "FAIL" and row.get("error")
    return len(seen)

def control_case_from_matrix(matrix, job):
    import copy
    case = job["case"]
    suffix = "overlap-parent" if "overlap-parent" in case["name"] else "strided-parent"
    original = next(x for x in matrix["cases"] if x["name"] == "mean-released-" + suffix)
    expected = copy.deepcopy(original)
    expected["name"] = case["name"]
    graph = expected["graphs"][0]
    if "-sum-release-" in case["name"]:
        graph["operation"] = "sum"
        graph["expected_forward"] = [str(sum(
            (Fraction(graph["values"][i]) for i in graph["logical_indices"]), Fraction(0)))]
        gradient = [Fraction(0)] * len(graph["values"])
        for i in graph["logical_indices"]:
            gradient[i] += Fraction(expected["seed"])
        expected["steps"][0]["expected_graphs"][0]["input_gradient"] = list(map(str, gradient))
    else:
        assert "-no-release-" in case["name"]
        graph["release_parent"] = False
    assert expected == case
    return expected

def verify_controls(root, item, rows, original_root):
    directory = root / safe(item["path"])
    report = json.loads((directory / "report.json").read_bytes())
    plan = json.loads((directory / "frozen-plan.json").read_bytes())
    matrix = json.loads((root / "matrix.json").read_bytes())
    assert report["torch_executed"] is False
    assert all(report[x] is False for x in ("source33_qualified","original35_qualified","global_ownership_qualified"))
    assert (report["status"], report["passed"], report["total"]) == (item["status"],item["passed"],len(item["cases"]))
    assert len(plan) == len(report["cases"]) == len(item["cases"])
    assert [json.loads(x) for x in (directory / "cases.jsonl").read_text().splitlines()] == report["cases"]
    allowed = list({x["native"]["sha256"]: x["native"] for x in item["cases"]}.values())
    record_input_bindings(root, report, rows, original_root, allowed)
    frames = observations = 0
    for job, row, expected in zip(plan, report["cases"], item["cases"]):
        assert job["case"]["name"] == row["name"] == expected["name"]
        assert row["status"] == expected["status"]
        assert job["sha256"] == row["native_sha256"] == expected["native"]["sha256"]
        assert job["binary"] == row["binary"]
        specification = control_case_from_matrix(matrix, job)
        count = framed_records(directory / row["name"], expected["native"],
                               expected_exit=expected["exit_code"], expected_clean=expected["clean_eof"])
        assert count == expected["frames"]
        if "transport" in row:
            assert row["transport"]["frames"] == count
            assert row["transport"]["terminal"] == json.loads((directory / row["name"] / "transport.json").read_bytes())
            for filename, info in row["transport"]["originals"].items():
                relative = (directory / row["name"] / safe(filename)).relative_to(root).as_posix()
                assert content(root / relative) == {k:info[k] for k in ("bytes","sha256")}
                assert info["physical"] == rows[relative]["physical"]
        else:
            assert expected["exit_code"] == -15 and expected["clean_eof"] is False
            assert row.get("transport_error") and row.get("context_error")
        observations += data_observations(row, specification)
        frames += count
    return dict(recorded_status=report["status"],passed=report["passed"],total=len(plan),
                frames=frames,mathematical_observations=observations,
                nonclean_historical_processes=sum(not x["clean_eof"] for x in item["cases"]),
                native_executed=False)

def owner_data(raw, wanted, indices):
    BASE = 139264
    def q(at):
        assert 0 <= at <= len(raw)-8
        return struct.unpack_from("<Q", raw, at)[0]
    assert raw[64:72] == b"HTSINT02" and raw[BASE:BASE+8] == b"HTOSIN02"
    slots, pool = q(BASE+16), q(BASE+24)
    assert q(BASE+8) == 2 and q(BASE+48) == 1
    assert 4 <= slots <= 65536 and slots & (slots-1) == 0
    payload = BASE+144+552*slots
    assert payload+pool == len(raw)
    result = dict(slots=slots,pool=pool,payload_start=payload,descriptor_end=q(8),tensors={})
    fields = {32:"requires_grad",40:"kind",48:"parent",64:"self_index",72:"edge_count",
              192:"tensor_token",200:"public_refs",208:"strong_refs",216:"storage_token",
              224:"version_token",240:"active",304:"live",312:"saved_refs",320:"generation",
              384:"gradient",392:"gradient_generation",400:"gradient_refs",408:"is_view",
              600:"view_root_refs",640:"view_root",648:"view_root_generation",656:"view_version",664:"view_flags"}
    for name, described in wanted["tensors"].items():
        token = described["token"]; slot = token & 0xffffff
        assert token >> 24 & 255 == 1 and 0 < slot <= slots
        row = list(struct.unpack_from("<8Q", raw, BASE+128+(slot-1)*64))
        index = row[6] if indices is None else indices[name]
        assert 0 < index < q(8)
        page = q(4096+(index >> 8)*8)
        assert page >> 63 == 1
        address = payload+(page & ((1 << 63)-1))+(index & 255)*672
        assert 0 <= address <= len(raw)-672
        words = list(struct.unpack_from("<84Q",raw,address))
        result["tensors"][name] = dict(token=token,slot=slot,descriptor_index=index,
            descriptor_offset=address,descriptor_words=words,family1_row=row,
            fields={label:words[offset//8] for offset,label in fields.items()})
    live = {}
    for family in range(1,9):
        selected = []
        for slot in range(slots):
            row = list(struct.unpack_from("<8Q",raw,BASE+128+((family-1)*slots+slot)*64))
            assert row[1] in (0,1)
            if row[1]:
                selected.append(dict(slot=slot+1,words=row))
        live[str(family)] = selected
    result["live_family_rows"] = live
    assert result == wanted
    return {name:x["descriptor_index"] for name,x in result["tensors"].items()}

def verify_owner_records(root, item, rows, original_root):
    directory = root / safe(item["path"])
    report = json.loads((directory / "report.json").read_bytes())
    assert report["status"] == "COMPLETE_DIAGNOSTIC_CAPTURE"
    assert report["memory_written_by_observer"] is False
    assert report["native_functional_pass_claimed"] is False
    assert all(report[x] is False for x in ("torch_executed","source33_qualified","global_ownership_qualified"))
    record_input_bindings(root,report,rows,original_root,[item["native"]])
    assert len(report["cases"]) == 2
    total = raw_total = frames = 0
    for case in report["cases"]:
        path = directory / safe(case["name"])
        assert json.loads((path / "report.json").read_bytes()) == case
        assert case["capture_status"] == "COMPLETE"
        assert case["statuses"] == dict(release=0,audit_after_release=9,backward=7)
        count = framed_records(path / "trace",item["native"])
        assert count == case["transport"]["frames"] == 8
        frames += count
        assert [x["label"] for x in case["snapshots"]] == ["before-release","after-release","after-audit","after-backward"]
        assert [x["frame"] for x in case["snapshots"]] == [5,6,7,8]
        indices = None; after_release = None
        for snapshot in case["snapshots"]:
            label = snapshot["label"]
            compressed = path / (label+".owner.gz")
            assert content(compressed) == dict(bytes=snapshot["gzip_bytes"],sha256=snapshot["gzip_sha256"])
            raw = gzip.decompress(compressed.read_bytes())
            assert len(raw) == snapshot["bytes"]
            assert hashlib.sha256(raw).hexdigest() == snapshot["sha256"]
            assert content(path / (label+".maps")) == dict(bytes=snapshot["maps_bytes"],sha256=snapshot["maps_sha256"])
            maps = (path / (label+".maps")).read_text().splitlines()
            intervals = [(int(x.split()[0].split("-")[0],16),int(x.split()[0].split("-")[1],16)) for x in maps]
            assert any(a <= snapshot["pointer"] and snapshot["pointer"]+len(raw) <= b for a,b in intervals)
            new_indices = owner_data(raw,snapshot["decoded"],indices)
            if indices is None:
                indices = new_indices
            else:
                assert indices == new_indices
            if label == "after-release":
                after_release = raw
            elif label in ("after-audit","after-backward"):
                assert raw == after_release
                assert snapshot["pointer"] == case["snapshots"][1]["pointer"]
            total += 1;raw_total += len(raw)
        before, after = [x["decoded"]["tensors"] for x in case["snapshots"][:2]]
        a=before["view"];b=after["view"]
        assert a["fields"]["kind"] == b["fields"]["kind"] == 44
        assert a["fields"]["strong_refs"] == b["fields"]["strong_refs"] == 1
        assert a["fields"]["live"] == b["fields"]["live"] == 1
        for key in ("public_refs","active","view_root","view_root_generation","view_flags"):
            assert (a["fields"][key],b["fields"][key]) == (1,0)
        assert a["family1_row"][1] == 1 and b["family1_row"] == [a["family1_row"][0]]+[0]*7
        assert before["result"]["descriptor_words"] == after["result"]["descriptor_words"]
        assert before["result"]["fields"]["parent"] == a["descriptor_index"]
        assert (before["leaf"]["fields"]["strong_refs"],after["leaf"]["fields"]["strong_refs"]) == (2,1)
        assert (before["leaf"]["fields"]["view_root_refs"],after["leaf"]["fields"]["view_root_refs"]) == (1,0)
    assert total == 8 and raw_total == 3495040
    return dict(status="COMPLETE_RECORDED_OWNER_DATA_REPLAY",full_owner_snapshots=total,
                decoded_owner_bytes=raw_total,frames=frames,all_84_descriptor_words_and_8_families=True,
                recorded_native_functional_status="FAIL",native_executed=False,memory_accessed=False)

def verify_outer(root, item):
    directory = root / safe(item["path"])
    terminal = json.loads((directory / "terminal.json").read_bytes())
    assert terminal["exit_code"] == item["exit_code"]
    assert terminal["stdout_eof"] and terminal["stderr_eof"] and not terminal["timed_out"]
    assert terminal["stderr"]["bytes"] == 0
    for key in ("stdout","stderr"):
        assert content(directory / (key+".bin")) == terminal[key]
    return dict(path=item["path"],recorded_exit_code=terminal["exit_code"],double_eof=True)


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
    script = oracle / "freeze_oracle.py"
    shutil.copyfile(restored / "freeze_oracle.py", script)
    completed = subprocess.run([sys.executable, "-I", "-S", "-B", str(script)],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
    (oracle / "stdout.bin").write_bytes(completed.stdout)
    (oracle / "stderr.bin").write_bytes(completed.stderr)
    assert completed.returncode == 0 and not completed.stderr
    assert (oracle / "matrix.json").read_bytes() == (restored / "matrix.json").read_bytes()
    replay = verify_actual(restored, phase["actual_path"], phase["recorded_result"],
                           rows, Path(phase["original_root"]))
    controls = [verify_controls(restored,item,rows,Path(phase["original_root"])) for item in phase.get("control_records",[])]
    owners = [verify_owner_records(restored,item,rows,Path(phase["original_root"])) for item in phase.get("owner_records",[])]
    outers = [verify_outer(restored,item) for item in phase.get("outer_records",[])]
    return dict(phase=phase["name"], logical_files=len(rows), logical_bytes=phase["logical_bytes"],
                control_record_replays=controls, owner_record_replays=owners, outer_record_replays=outers,
                original_physical_identities_not_reused=True, oracle_recreated_byte_exact=True,
                actual_record_replay=replay)

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--index", type=Path, default=Path(__file__).with_name("archive-index.json"))
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    index = json.loads(a.index.read_bytes())
    assert index["schema"] == "heptatorch.mean.independent.archive-index.v2"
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
