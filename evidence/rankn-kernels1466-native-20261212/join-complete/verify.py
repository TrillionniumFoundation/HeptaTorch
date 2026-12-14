#!/usr/bin/env python3
"""Restore the complete compact join bundle and replay every retained case."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def need(ok, message):
    if not ok:raise AssertionError(message)


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):h.update(chunk)
    return h.hexdigest()


def read_archive(here, manifest):
    """Reconstruct a v2 split archive, or read an existing v1 archive."""
    parts = manifest.get("archive_parts")
    if parts is None:
        name = manifest.get("archive", "records.tar.gz")
        need(isinstance(name, str) and name not in ("", ".", "..")
             and PurePosixPath(name).name == name and "\\" not in name,
             "one local archive filename")
        return (here / name).read_bytes()
    need(isinstance(parts, list) and len(parts) > 0, "nonempty archive parts")
    chunks, names, offset = [], set(), 0
    for part in parts:
        name = part["name"]
        need(isinstance(name, str) and name not in ("", ".", "..")
             and PurePosixPath(name).name == name and "\\" not in name
             and name not in names, "unique local part filename")
        need(type(part["offset"]) is int and part["offset"] == offset
             and type(part["bytes"]) is int
             and 0 < part["bytes"] <= 8 * 1024 * 1024,
             "consecutive bounded part: " + name)
        data = (here / name).read_bytes()
        need(len(data) == part["bytes"]
             and hashlib.sha256(data).hexdigest() == part["sha256"],
             "exact archive part identity: " + name)
        chunks.append(data)
        names.add(name)
        offset += len(data)
    need(offset == manifest["archive_bytes"], "complete archive part length")
    return b"".join(chunks)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(); need(not sys.flags.optimize, "all evidence predicates enabled")
    manifest = json.loads((HERE / "manifest.json").read_text())
    index = HERE / "files.jsonl.gz"
    raw_archive = read_archive(HERE, manifest)
    need(hashlib.sha256(raw_archive).hexdigest() == manifest["archive_sha256"]
         and len(raw_archive) == manifest["archive_bytes"],
         "complete archived package identity")
    need(sha(index) == manifest["files_index_sha256"], "complete file index identity")
    for name, expected in manifest["reader_sources"].items():need(sha(ROOT / name) == expected, "fixed reader source " + name)
    expected = {}
    for line in gzip.decompress(index.read_bytes()).splitlines():
        entry = json.loads(line); need(entry["path"] not in expected, "unique indexed file")
        expected[entry["path"]] = entry
    need(len(expected) == manifest["files"], "complete archive file census")
    output = args.output.resolve(); output.mkdir(parents=True, exist_ok=False)
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(raw_archive), mode="r:gz") as stream:
        for member in stream:
            name = Path(member.name)
            need(member.isfile() and not name.is_absolute() and ".." not in name.parts
                 and member.name in expected and member.name not in seen, "regular unique safe archive member")
            record = expected[member.name]; raw = stream.extractfile(member).read()
            need(len(raw) == member.size == record["bytes"] and hashlib.sha256(raw).hexdigest() == record["sha256"],
                 "every literal archived file restored exactly")
            target = output / name; target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw); target.chmod(record["mode"])
            seen.add(member.name)
    need(seen == set(expected), "no omitted archive files")
    review = output / "verified"; review.mkdir()
    specifications = [
        ("matrix", "tests/rankn_join/replay_recovered.py", ["matrix", "--native", output / "matrix",
          "--reference", output / "reference", "--output", review / "matrix.json"]),
        ("controls", "tests/rankn_join/replay_controls_recovered.py", ["--native", output / "controls",
          "--reference", output / "reference", "--output", review / "controls.json"]),
        ("supplement", "tests/rankn_join/supplement_recovered.py", ["replay", "--native", output / "supplement",
          "--output", review / "supplement.json"]),
    ]
    processes = []
    for label, script, arguments in specifications:
        print("complete archive replay: " + label, flush=True)
        command = [sys.executable, "-I", "-S", "-B", str(ROOT / script), *map(str, arguments)]
        child = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, timeout=1200)
        (review / (label + ".stdout")).write_bytes(child.stdout)
        (review / (label + ".stderr")).write_bytes(child.stderr)
        record = dict(command=command, exit_code=child.returncode, stdout_bytes=len(child.stdout),
                      stderr_bytes=len(child.stderr), stdout_sha256=hashlib.sha256(child.stdout).hexdigest(),
                      stderr_sha256=hashlib.sha256(child.stderr).hexdigest(), stdout_EOF=True, stderr_EOF=True)
        (review / (label + ".process.json")).write_text(json.dumps(record, sort_keys=True, indent=2) + "\n")
        need(child.returncode == 0 and not child.stderr, "complete restored replay succeeded: " + label)
        processes.append(record)
    results = {label: json.loads((review / (label + ".json")).read_text()) for label, _, _ in specifications}
    need(sum(x["frames"] for x in results.values()) == 10508
         and sum(x["complete_owner_observations"] for x in results.values()) == 11638,
         "complete restored native transaction and physical observation population")
    need(hashlib.sha256(read_archive(HERE, manifest)).hexdigest() == manifest["archive_sha256"]
         and sha(index) == manifest["files_index_sha256"],
         "source evidence remained unchanged during replay")
    report = dict(status="PASS_COMPLETE_JOIN_BLOCK_ARCHIVE_RESTORE_REPLAY", files=len(seen), results=results,
                  processes=processes, native_executed=False, torch_executed=False,
                  raw_owner_bytes_exact=True, original_matrix_gzip_representation_retained=False,
                  full_pytorch_rewrite_complete=False)
    (output / "restored-replay-report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":main()
