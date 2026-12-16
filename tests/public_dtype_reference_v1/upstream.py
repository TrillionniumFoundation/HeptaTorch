#!/usr/bin/env python3
"""Capture both exact upstream source versions and verify complete byte equality."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import urllib.request

HERE = Path(__file__).resolve().parent
AGREEMENT = HERE / "upstream-source-agreement.json"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "entire ordinary source file")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(len(raw) == before.st_size
         and all(getattr(before, key) == getattr(after, key) for key in fields),
         "complete source unchanged through read")
    return raw


def profile():
    raw = read(AGREEMENT)
    need(sha(raw) == "38f7a2378261ddc12b406478022895b7e039e2474b4f2026ed8e2c35c4eded23", "exact whole source-version agreement")
    value = json.loads(raw)
    need(value["source_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
         and value["wheel_git_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and value["whole_files"] == len(value["files"]) == 15
         and len({row["path"] for row in value["files"]}) == 15,
         "two different fixed commits and all fifteen complete source files")
    return value, raw


def verify(directory, inputs=None):
    directory = Path(directory).resolve(strict=True)
    get = read if inputs is None else inputs.read
    definition, raw_profile = profile()
    need(get(AGREEMENT) == raw_profile, "same complete agreement input")
    proof = json.loads(get(directory / "report.json"))
    need(proof["schema"] == "heptatorch.public-dtype.source-capture.v1"
         and proof["status"] == "PASS_COMPLETE_TWO_COMMIT_DTYPE_SOURCES"
         and proof["agreement"] == {"bytes": len(raw_profile), "sha256": sha(raw_profile)}
         and proof["source_commit"] == definition["source_commit"]
         and proof["wheel_git_commit"] == definition["wheel_git_commit"],
         "actual two-version complete source capture")
    rows = []
    for row in definition["files"]:
        before = None
        parts = []
        for label, key in (("source", "source_commit"), ("wheel-git", "wheel_git_commit")):
            relative = label + "/" + row["path"]
            raw = get(directory / relative)
            fact = {"bytes": len(raw), "sha256": sha(raw)}
            need(fact == {name: row[name] for name in ("bytes", "sha256")},
                 "all complete original upstream source bytes: " + relative)
            need(before is None or before == raw, "whole source equality across the two distinct Git identities")
            before = raw
            parts.append(dict(path=relative, **fact,
                url="https://raw.githubusercontent.com/pytorch/pytorch/" +
                    definition[key] + "/" + row["path"]))
        rows.append(dict(path=row["path"], whole_bytes_equal=True, files=parts))
    need(proof["files"] == rows and proof["complete_files"] == 30
         and proof["complete_equal_pairs"] == 15
         and proof["native_executed"] is False and proof["Torch_executed"] is False,
         "exact complete capture result, not a binary implementation claim")
    return proof


def capture(directory):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated stdlib source capture")
    definition, raw_profile = profile()
    self_before = read(Path(__file__))
    directory = Path(directory).absolute()
    need(directory == directory.resolve(), "canonical fresh source evidence")
    directory.mkdir(parents=True, exist_ok=False)
    rows = []
    for row in definition["files"]:
        previous = None
        parts = []
        for label, key in (("source", "source_commit"), ("wheel-git", "wheel_git_commit")):
            url = "https://raw.githubusercontent.com/pytorch/pytorch/" + definition[key] + "/" + row["path"]
            request = urllib.request.Request(url, headers={"User-Agent": "HeptaTorch-fixed-dtype-source-custody/1"})
            with urllib.request.urlopen(request, timeout=60) as response:
                need(response.status == 200 and response.geturl() == url, "exact fixed public upstream URL")
                raw = response.read(row["bytes"] + 1)
                need(response.read(1) == b"", "complete bounded original source response")
            fact = {"bytes": len(raw), "sha256": sha(raw)}
            need(fact == {name: row[name] for name in ("bytes", "sha256")},
                 "complete fixed upstream source identity: " + url)
            need(previous is None or raw == previous, "entire source file equal at both commits")
            previous = raw
            relative = label + "/" + row["path"]
            path = directory / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
            need(read(path) == raw, "complete captured source readback")
            parts.append(dict(path=relative, url=url, **fact))
        rows.append(dict(path=row["path"], whole_bytes_equal=True, files=parts))
        print(canonical(dict(captured_equal_pair=row["path"], completed=len(rows))), flush=True)
    need(read(AGREEMENT) == raw_profile and read(Path(__file__)) == self_before,
         "whole source-capture driver and agreement unchanged")
    proof = dict(schema="heptatorch.public-dtype.source-capture.v1",
        status="PASS_COMPLETE_TWO_COMMIT_DTYPE_SOURCES",
        source_commit=definition["source_commit"], wheel_git_commit=definition["wheel_git_commit"],
        agreement=dict(bytes=len(raw_profile), sha256=sha(raw_profile)), files=rows,
        complete_files=30, complete_equal_pairs=15, native_executed=False, Torch_executed=False)
    with (directory / "report.json").open("x") as stream:
        stream.write(canonical(proof) + "\n")
    need(verify(directory) == proof, "entire captured source proof pure readback")
    print(canonical(dict(status=proof["status"], complete_files=30, complete_equal_pairs=15)), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    capture(args.output)


if __name__ == "__main__":
    main()
