#!/usr/bin/env python3
"""Retain all45 complete device/parent source pairs and add fourteen public value pairs."""
import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path
import stat
import sys
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AGREEMENT = HERE / "upstream-source-agreement.json"
AGREEMENT_SHA = "9f4f73617666984c01014d696364d2da9d5e368eedbe3cae2e69bee3cd7e1f8b"
ORIGINAL = ROOT / "tests/device_value_reference_v1/upstream.py"
ORIGINAL_SHA = "47be4428266d5f1f38004c4bd146c64830bf6e87a5cd247dc9cb4d7ac98ca7c8"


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
    specification = importlib.util.spec_from_file_location("layout_memory_format_original_device_upstream", ORIGINAL)
    module = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(ORIGINAL), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(ORIGINAL) == raw, "whole original source custodian unchanged while loading")
    return module


def profile():
    raw = read(AGREEMENT)
    need(sha(raw) == AGREEMENT_SHA, "complete frozen device-source agreement")
    value = json.loads(raw)
    need(value["schema"] == "heptatorch.layout-memory-format.upstream-source-agreement.v1"
         and value["source_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
         and value["wheel_git_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and value["whole_files"] == len(value["files"]) == 14
         and len({row["path"] for row in value["files"]}) == 14,
         "all fourteen complete public value sources at both fixed Git identities")
    old = value["original_source_agreement"]
    original_raw = read(ROOT / old["path"])
    need(dict(bytes=len(original_raw), sha256=sha(original_raw)) ==
         {key: old[key] for key in ("bytes", "sha256")},
         "complete original45-pair property/source agreement remains unchanged")
    return value, raw


def registration_sources(directory, definition, get):
    """Read registration order from both complete original initializer bodies, never object addresses."""
    definitions = (
        ("layout", "torch/csrc/utils/tensor_layouts.cpp",
         r'registerLayout\s*\(\s*torch_module\s*,\s*at::Layout::\w+\s*,\s*"([^"]+)"\s*,\s*"torch\.[^"]+"\s*\);'),
        ("memory_format", "torch/csrc/utils/tensor_memoryformats.cpp",
         r'add_memory_format\s*\(\s*at::MemoryFormat::\w+\s*,\s*"([^"]+)"\s*\);'),
    )
    observed = {}
    for family, relative, expression in definitions:
        raw = get(directory / "layout-memory-format/source" / relative)
        expected = next(row for row in definition["files"] if row["path"] == relative)
        need(dict(bytes=len(raw), sha256=sha(raw)) ==
             {key: expected[key] for key in ("bytes", "sha256")},
             "whole fixed registration initializer")
        observed[family] = re.findall(expression, raw.decode("utf-8"))
    need(observed == definition["source_registration_order"]
         and len(observed["layout"]) == 8 and len(observed["memory_format"]) == 4,
         "complete declared source registration sequences; no assertion about actual Python namespace order")
    return observed


def verify(directory, inputs=None):
    directory = Path(directory).resolve(strict=True)
    get = read if inputs is None else inputs.read
    definition, raw_profile = profile()
    need(get(AGREEMENT) == raw_profile and sha(get(ORIGINAL)) == ORIGINAL_SHA,
         "same complete device and original property source inputs")
    old = original().verify(directory / "original", inputs)
    proof = json.loads(get(directory / "report.json"))
    need(proof["schema"] == "heptatorch.layout-memory-format.source-capture.v1"
         and proof["status"] == "PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_AND_ORIGINAL_SOURCE_PAIRS"
         and proof["agreement"] == dict(bytes=len(raw_profile), sha256=sha(raw_profile))
         and proof["source_commit"] == definition["source_commit"]
         and proof["wheel_git_commit"] == definition["wheel_git_commit"]
         and proof["complete_original_source_capture"] == old,
         "entire original45-pair gate plus complete device source-capture receipt")
    rows = []
    for row in definition["files"]:
        previous, parts = None, []
        for label, key in (("source", "source_commit"), ("wheel-git", "wheel_git_commit")):
            relative = "layout-memory-format/" + label + "/" + row["path"]
            raw = get(directory / relative)
            fact = dict(bytes=len(raw), sha256=sha(raw))
            need(fact == {name: row[name] for name in ("bytes", "sha256")}
                 and (previous is None or previous == raw),
                 "all complete exact device source bytes and whole equality across Git identities")
            previous = raw
            parts.append(dict(path=relative, **fact,
                url="https://raw.githubusercontent.com/pytorch/pytorch/" + definition[key] + "/" + row["path"]))
        rows.append(dict(path=row["path"], whole_bytes_equal=True, files=parts))
    all_paths = {row["path"] for row in rows}
    original_level = old
    while original_level is not None:
        all_paths.update(row["path"] for row in original_level["files"])
        original_level = original_level.get("complete_original_source_capture")
    unique = len(all_paths)
    need(proof["registration_order_from_complete_sources"] == registration_sources(directory, definition, get),
         "both complete original initializer registration sequences independently reread")
    need(proof["files"] == rows and proof["layout_memory_format_complete_files"] == 28
         and proof["layout_memory_format_complete_equal_pairs"] == 14 and proof["complete_files"] == 118
         and proof["complete_equal_pairs"] == 59 and proof["unique_upstream_paths"] == unique == 55
         and proof["native_executed"] is False and proof["Torch_executed"] is False
         and proof["runtime_qualified"] is False and proof["public_qualification"] == "HOLD",
         "entire original and device source population without a binary implementation claim")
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
            request = urllib.request.Request(url, headers={"User-Agent": "HeptaTorch-fixed-layout-memory-format-sources/1"})
            with urllib.request.urlopen(request, timeout=60) as response:
                need(response.status == 200 and response.geturl() == url, "exact fixed upstream URL")
                raw = response.read(row["bytes"] + 1)
                need(response.read(1) == b"", "complete bounded original source response")
            fact = dict(bytes=len(raw), sha256=sha(raw))
            need(fact == {name: row[name] for name in ("bytes", "sha256")}
                 and (previous is None or previous == raw), "entire fixed source pair: " + row["path"])
            previous = raw
            relative = "layout-memory-format/" + label + "/" + row["path"]
            path = directory / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
            need(read(path) == raw, "complete captured device-source readback")
            parts.append(dict(path=relative, url=url, **fact))
        rows.append(dict(path=row["path"], whole_bytes_equal=True, files=parts))
        print(canonical(dict(captured_layout_memory_format_pair=row["path"], completed=len(rows))), flush=True)
    need(read(AGREEMENT) == raw_profile and read(Path(__file__)) == self_before
         and read(ORIGINAL) == original_before, "all complete source-capture inputs unchanged")
    proof = dict(schema="heptatorch.layout-memory-format.source-capture.v1",
        status="PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_AND_ORIGINAL_SOURCE_PAIRS",
        source_commit=definition["source_commit"], wheel_git_commit=definition["wheel_git_commit"],
        agreement=dict(bytes=len(raw_profile), sha256=sha(raw_profile)),
        complete_original_source_capture=old, files=rows,
        registration_order_from_complete_sources=registration_sources(directory, definition, read),
        layout_memory_format_complete_files=28, layout_memory_format_complete_equal_pairs=14,
        complete_files=118, complete_equal_pairs=59, unique_upstream_paths=55,
        native_executed=False, Torch_executed=False, runtime_qualified=False, public_qualification="HOLD")
    with (directory / "report.json").open("x") as stream:
        stream.write(canonical(proof) + "\n")
    need(verify(directory) == proof, "complete original and device source proof readback")
    print(canonical(dict(status=proof["status"], complete_files=118, complete_equal_pairs=59)), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    capture(args.output)


if __name__ == "__main__":
    main()
