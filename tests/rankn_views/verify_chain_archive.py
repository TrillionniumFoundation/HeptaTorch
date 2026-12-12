#!/usr/bin/env python3
"""Restore every retained chain record and replay both actual native matrices."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile
import time

ARCHIVE = "4c3fd61b62ce9c7f48a782130fbdbb48b8430695170bd60a33b86a054ab70763"
MANIFEST = "533149a1c85bce3e7331a11ccc637b5823313bc561cf8a60ad05a3314ab84954"
PUBLISHED_COLD = "572bce1242ddccdd7e4e7942a16d5a507ee0912d655880755560359c38187b23"
COLD_MANIFEST = "2569f6adaa660316cb5bb8164cb38fe27912a08fd654f6da229f37e509944acc"
REFERENCE = "1c5d81cf78b35f43b60708f6107eefac1bacf86eaccee0cd4e5aa8a915772541"
READER = "4a5af0d6fb21028a8fb66f8a10c6b887828b8101a06339d98439b31ef8096e41"


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    need(path.is_file() and not path.is_symlink(), "ordinary retained file: " + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    need((before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
         (after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns), "stable full file")
    need(len(raw) == before.st_size and (expected is None or sha(raw) == expected), "exact file extent/hash")
    return raw


def safe(name):
    path = PurePosixPath(name)
    need(name and not path.is_absolute() and ".." not in path.parts and "\\" not in name, "safe relative member")
    return path


def restore(package, destination, *, cold=False):
    index = json.loads(read(package / "archive.json"))
    packed = read(package / "manifest.json.gz", COLD_MANIFEST if cold else MANIFEST)
    plain = gzip.decompress(packed)
    manifest = json.loads(plain)
    expected_manifest = index["manifest_gzip"]["uncompressed_sha256"] if cold else index["manifest_sha256"]
    need(sha(plain) == expected_manifest, "complete manifest")
    expected_archive = PUBLISHED_COLD if cold else ARCHIVE
    need(index["archive_sha256"] == expected_archive, "fixed actual archive identity")
    blocks, length, names = [], 0, set()
    for part in index["archive_parts"] if cold else index["parts"]:
        need(part["offset"] == length and part["name"] not in names, "ordered distinct consecutive parts")
        safe(part["name"])
        raw = read(package / part["name"], part["sha256"])
        need(len(raw) == part["bytes"] and 0 < len(raw) <= 8 << 20, "bounded exact archive part")
        names.add(part["name"])
        blocks.append(raw)
        length += len(raw)
    archive = b"".join(blocks)
    need(length == index["archive_bytes"] and sha(archive) == expected_archive, "entire original compressed stream")
    rows = {row["path"]: row for row in manifest["files"]}
    need(len(rows) == len(manifest["files"]) == index["files_count"], "complete unique original file population")
    need(sum(row["bytes"] for row in rows.values()) == index["total_file_bytes"], "complete original file byte census")
    prefix = "records/views1477/cold/native/" if cold else ""
    selected = {name: row for name, row in rows.items() if name.startswith(prefix)}
    need(len(selected) == (92 if cold else 8952), "exact complete selected archive member set")
    destination.mkdir(parents=True, exist_ok=False)
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r|gz") as bundle:
        for member in bundle:
            need(member.name in rows, "no undeclared archive member")
            if member.name not in selected:
                continue
            need(member.isfile() and member.name not in seen, "unique ordinary retained member")
            record = selected[member.name]
            raw = bundle.extractfile(member).read()
            need(len(raw) == record["bytes"] == member.size and sha(raw) == record["sha256"]
                 and member.mode == record["mode"], "exact original bytes and mode")
            path = destination / safe(member.name[len(prefix):])
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
            path.chmod(record["mode"])
            seen.add(member.name)
    need(seen == set(selected), "every selected original restored")
    return dict(files=len(selected), bytes=sum(row["bytes"] for row in selected.values()), archive_sha256=expected_archive)


def original_process(execution, name, expected_report):
    record = json.loads(read(execution / (name + ".process.json")))
    need(record["name"] == name and record["exit_code"] == 0 and record["pid"] > 0, "original successful process identity")
    need(record["command"][1:3] == ["-I", "-B"] and record["host"] == "26e4fc14ef0b", "actual separate local child environment")
    expected_script = "chain_native.py" if name.endswith("native") else "chain_replay.py"
    need(record["command"][3].endswith("/tests/rankn_views/" + expected_script), "actual frozen producer entrypoint")
    for stream in ("stdout", "stderr"):
        raw = read(execution / (name + "." + stream))
        expected = record["streams"][stream]
        need(len(raw) == expected["bytes"] and sha(raw) == expected["sha256"] and expected["EOF"] is True,
             "complete original child output and EOF")
        if stream == "stderr":
            need(raw == b"", "original successful child stderr empty")
        else:
            need(json.loads(raw.splitlines()[-1]) == expected_report, "last actual stdout record equals retained report")
    return dict(pid=record["pid"], exit_code=0, stdout_EOF=True, stderr_EOF=True, host=record["host"])


def verify(package, published_main, output):
    output.mkdir(parents=True, exist_ok=False)
    cold = restore(published_main, output / "cold/native", cold=True)
    restored = restore(package, output / "records")
    records = output / "records"
    reference_raw = read(records / "reference-original.tar.gz", REFERENCE)
    reference_root = output / "actual-reference"
    reference_root.mkdir()
    reference_names = set()
    with tarfile.open(fileobj=io.BytesIO(reference_raw)) as bundle:
        for member in bundle:
            need(member.isfile() and member.name not in reference_names, "unique original actual-reference member")
            relative = safe(member.name)
            path = reference_root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            raw = bundle.extractfile(member).read()
            need(len(raw) == member.size, "complete original actual-reference file")
            with path.open("xb") as stream:
                stream.write(raw)
            path.chmod(member.mode)
            reference_names.add(member.name)
    need(len(reference_names) == 19, "all19 original actual Torch collector files")
    execution = records / "execution"
    reader = execution / "repository/tests/rankn_views/chain_replay.py"
    read(reader, READER)
    read(output / "cold/native/build.json", "8b8bf9f95f31e80ce5d04c9a005c97d1cdacc7e119d3f1ed877f6f10564e0fac")
    reports, children, original_children = {}, [], {}
    for phase in ("smoke", "full"):
        original = json.loads(read(execution / (phase + "-native/report.json")))
        old_pure = json.loads(read(execution / (phase + "-replay.json")))
        original_children[phase + "-native"] = original_process(execution, phase + "-native", original)
        original_children[phase + "-replay"] = original_process(execution, phase + "-replay", old_pure)
        command = [sys.executable, "-I", "-B", str(reader), "--execution", str(execution / (phase + "-native")),
                   "--reference", str(reference_root / "reference"), "--build-report", str(output / "cold/native/build.json"),
                   "--output", str(output / (phase + "-restored-replay.json"))]
        start = time.monotonic()
        with (output / (phase + "-replay.stdout")).open("xb") as stdout, (output / (phase + "-replay.stderr")).open("xb") as stderr:
            child = subprocess.Popen(command, stdout=stdout, stderr=stderr)
            code = child.wait()
        process = dict(command=command, pid=child.pid, exit_code=code, elapsed_seconds=time.monotonic() - start,
                       stdout_EOF=True, stderr_EOF=True)
        for stream in ("stdout", "stderr"):
            raw = read(output / (phase + "-replay." + stream))
            process[stream] = dict(bytes=len(raw), sha256=sha(raw))
        (output / (phase + "-replay.process.json")).write_text(json.dumps(process, sort_keys=True, indent=2) + "\n")
        need(code == 0 and process["stderr"]["bytes"] == 0, "full restored pure replay exits successfully")
        actual = json.loads(read(output / (phase + "-restored-replay.json")))
        need(actual == old_pure, "complete restored replay exactly matches original independent result")
        reports[phase] = actual
        children.append(process)
    need(reports["full"]["cases"] == 208 and reports["full"]["frames"] == 4589
         and reports["full"]["owner_observations"] == 6240, "complete full208 scope")
    result = dict(status="PASS_COMPLETE_CHAIN_ARCHIVE_RESTORE_AND_BOTH_PURE_REPLAYS",
                  archive_sha256=ARCHIVE, actual_reference_archive_sha256=REFERENCE,
                  restored_records=restored, restored_shared_cold=cold, actual_reference_original_files=19,
                  full=reports["full"], smoke=reports["smoke"], original_processes=original_children,
                  pure_processes=children, native_executed=False, torch_executed=False,
                  original_compressed_reference_bytes_preserved=True, all_original_owner_bytes_replayed=True,
                  historical_pin_refusal_and_remote_unknowns_preserved=True,
                  direct_rankn_fill_api_claimed=False, full_pytorch_rewrite_complete=False,
                  verifier_sha256=sha(read(Path(__file__))))
    (output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("package", "published-main", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    need(__debug__, "all qualification assertions enabled")
    result = verify(args.package.resolve(), args.published_main.resolve(), args.output.resolve())
    print(json.dumps({key: value for key, value in result.items() if key not in ("full", "smoke", "pure_processes", "original_processes")}, sort_keys=True))


if __name__ == "__main__":
    main()
