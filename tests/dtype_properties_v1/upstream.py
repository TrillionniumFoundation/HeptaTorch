#!/usr/bin/env python3
"""Capture the original15 source pairs plus all23 complete dtype-property pairs."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AGREEMENT = HERE / "upstream-source-agreement.json"
AGREEMENT_SHA = "d9184e088486c48fddf607326f683e3d1c8641c30838e1bbe14335cfa75f5c2d"
ORIGINAL = ROOT / "tests/public_dtype_reference_v1/upstream.py"
ORIGINAL_SHA = "1dcb136071d274b961c6cde66707fbd9fea72e40b1c65d425749dd1deba65ece"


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


def original():
    raw = read(ORIGINAL)
    need(sha(raw) == ORIGINAL_SHA, "whole original two-commit source custodian")
    specification = importlib.util.spec_from_file_location("dtype_property_original_upstream", ORIGINAL)
    module = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(ORIGINAL), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(ORIGINAL) == raw, "whole original source custodian unchanged while loading")
    return module


def profile():
    raw = read(AGREEMENT)
    need(sha(raw) == AGREEMENT_SHA, "complete frozen property-source agreement")
    value = json.loads(raw)
    need(value["schema"] == "heptatorch.dtype-properties.upstream-source-agreement.v1"
         and value["source_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
         and value["wheel_git_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and value["whole_files"] == len(value["files"]) == 23
         and len({row["path"] for row in value["files"]}) == 23,
         "all23 complete property/type/trait sources at both fixed Git identities")
    old = value["original_source_agreement"]
    original_raw = read(ROOT / old["path"])
    need(dict(bytes=len(original_raw), sha256=sha(original_raw)) ==
         {key: old[key] for key in ("bytes", "sha256")},
         "complete original15-source agreement remains unchanged")
    return value, raw


def verify(directory, inputs=None):
    directory = Path(directory).resolve(strict=True)
    get = read if inputs is None else inputs.read
    definition, raw_profile = profile()
    need(get(AGREEMENT) == raw_profile and sha(get(ORIGINAL)) == ORIGINAL_SHA,
         "same complete property and original upstream source inputs")
    old = original().verify(directory / "original", inputs)
    proof = json.loads(get(directory / "report.json"))
    need(proof["schema"] == "heptatorch.dtype-properties.source-capture.v1"
         and proof["status"] == "PASS_COMPLETE_PROPERTY_AND_ORIGINAL_SOURCE_PAIRS"
         and proof["agreement"] == dict(bytes=len(raw_profile), sha256=sha(raw_profile))
         and proof["source_commit"] == definition["source_commit"]
         and proof["wheel_git_commit"] == definition["wheel_git_commit"]
         and proof["complete_original_source_capture"] == old,
         "entire original15-source gate plus complete property source-capture receipt")
    rows = []
    for row in definition["files"]:
        previous, parts = None, []
        for label, key in (("source", "source_commit"), ("wheel-git", "wheel_git_commit")):
            relative = "properties/" + label + "/" + row["path"]
            raw = get(directory / relative)
            fact = dict(bytes=len(raw), sha256=sha(raw))
            need(fact == {name: row[name] for name in ("bytes", "sha256")}
                 and (previous is None or previous == raw),
                 "all complete exact property source bytes and whole equality across Git identities")
            previous = raw
            parts.append(dict(path=relative, **fact,
                url="https://raw.githubusercontent.com/pytorch/pytorch/" + definition[key] + "/" + row["path"]))
        rows.append(dict(path=row["path"], whole_bytes_equal=True, files=parts))
    unique = len({row["path"] for row in rows} | {row["path"] for row in old["files"]})
    need(proof["files"] == rows and proof["property_complete_files"] == 46
         and proof["property_complete_equal_pairs"] == 23 and proof["complete_files"] == 76
         and proof["complete_equal_pairs"] == 38 and proof["unique_upstream_paths"] == unique == 34
         and proof["native_executed"] is False and proof["Torch_executed"] is False
         and proof["runtime_qualified"] is False and proof["public_qualification"] == "HOLD",
         "entire original and property source population without a binary implementation claim")
    return proof


def capture(directory):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated stdlib source capture")
    definition, raw_profile = profile()
    self_before, original_before = read(Path(__file__)), read(ORIGINAL)
    directory = Path(directory).absolute()
    need(directory == directory.resolve() and not directory.exists(), "fresh canonical source evidence")
    directory.mkdir(parents=True)
    original().capture(directory / "original")
    old = original().verify(directory / "original")
    rows = []
    for row in definition["files"]:
        previous, parts = None, []
        for label, key in (("source", "source_commit"), ("wheel-git", "wheel_git_commit")):
            url = "https://raw.githubusercontent.com/pytorch/pytorch/" + definition[key] + "/" + row["path"]
            request = urllib.request.Request(url, headers={"User-Agent": "HeptaTorch-fixed-dtype-property-sources/1"})
            with urllib.request.urlopen(request, timeout=60) as response:
                need(response.status == 200 and response.geturl() == url, "exact fixed upstream URL")
                raw = response.read(row["bytes"] + 1)
                need(response.read(1) == b"", "complete bounded original source response")
            fact = dict(bytes=len(raw), sha256=sha(raw))
            need(fact == {name: row[name] for name in ("bytes", "sha256")}
                 and (previous is None or previous == raw), "entire fixed source pair: " + row["path"])
            previous = raw
            relative = "properties/" + label + "/" + row["path"]
            path = directory / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
            need(read(path) == raw, "complete captured property-source readback")
            parts.append(dict(path=relative, url=url, **fact))
        rows.append(dict(path=row["path"], whole_bytes_equal=True, files=parts))
        print(canonical(dict(captured_property_pair=row["path"], completed=len(rows))), flush=True)
    need(read(AGREEMENT) == raw_profile and read(Path(__file__)) == self_before
         and read(ORIGINAL) == original_before, "all complete source-capture inputs unchanged")
    proof = dict(schema="heptatorch.dtype-properties.source-capture.v1",
        status="PASS_COMPLETE_PROPERTY_AND_ORIGINAL_SOURCE_PAIRS",
        source_commit=definition["source_commit"], wheel_git_commit=definition["wheel_git_commit"],
        agreement=dict(bytes=len(raw_profile), sha256=sha(raw_profile)),
        complete_original_source_capture=old, files=rows,
        property_complete_files=46, property_complete_equal_pairs=23,
        complete_files=76, complete_equal_pairs=38, unique_upstream_paths=34,
        native_executed=False, Torch_executed=False, runtime_qualified=False, public_qualification="HOLD")
    with (directory / "report.json").open("x") as stream:
        stream.write(canonical(proof) + "\n")
    need(verify(directory) == proof, "complete original and property source proof readback")
    print(canonical(dict(status=proof["status"], complete_files=76, complete_equal_pairs=38)), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    capture(args.output)


if __name__ == "__main__":
    main()
