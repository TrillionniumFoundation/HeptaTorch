#!/usr/bin/env python3
"""Retain the whole38-pair property source gate and capture six complete object pairs."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = ROOT / "tests/dtype_properties_v1/upstream.py"
PARENT_SHA = "182279f76ab9f25d25e0c62e49cfe0dfdce6fc4d6704a36a7ebf4e617e4e554a"
AGREEMENT = HERE / "upstream-source-agreement.json"
AGREEMENT_SHA = "bbfd0ae1d424844edcda2abf60d49a2d54d63582ea43c0c2d1e757f23f604974"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def parent():
    raw = PARENT.read_bytes()
    need(sha(raw) == PARENT_SHA, "whole original38-pair property/native source custodian")
    spec = importlib.util.spec_from_file_location("dtype_object_whole_original_upstream", PARENT)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(PARENT), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(PARENT.read_bytes() == raw, "whole original source custodian remains unchanged")
    return module


def profile():
    raw = parent().read(AGREEMENT)
    need(sha(raw) == AGREEMENT_SHA, "complete fixed six-pair object source agreement")
    value = json.loads(raw)
    need(value["schema"] == "heptatorch.public-dtype-object.upstream-source-agreement.v1"
         and value["source_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
         and value["wheel_git_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and len(value["files"]) == len({row["path"] for row in value["files"]}) == 6,
         "six complete ordinary dtype metadata/object sources at both exact fixed commits")
    return value, raw


def verify(directory, inputs=None):
    directory = Path(directory).resolve(strict=True)
    old = parent()
    get = old.read if inputs is None else inputs.read
    definition, agreement = profile()
    need(get(AGREEMENT) == agreement and sha(get(PARENT)) == PARENT_SHA,
         "all current and parent complete source custodians remain bound")
    original = old.verify(directory, inputs)
    proof = json.loads(get(directory / "object-source-report.json"))
    rows = []
    for entry in definition["files"]:
        parts, previous = [], None
        for label, key in (("source", "source_commit"), ("wheel-git", "wheel_git_commit")):
            relative = "object-sources/" + label + "/" + entry["path"]
            raw = get(directory / relative)
            need(identity(raw) == {name: entry[name] for name in ("bytes", "sha256")}
                 and (previous is None or previous == raw),
                 "each whole current dtype-object source pair is identical at both official commits")
            parts.append(dict(path=relative, url="https://raw.githubusercontent.com/pytorch/pytorch/" +
                definition[key] + "/" + entry["path"], **identity(raw)))
            previous = raw
        rows.append(dict(path=entry["path"], whole_bytes_equal=True, files=parts))
    need(proof == dict(schema="heptatorch.public-dtype-object.source-capture.v1",
        status="PASS_COMPLETE_ORIGINAL38_AND_OBJECT6_SOURCE_PAIRS",
        source_commit=definition["source_commit"], wheel_git_commit=definition["wheel_git_commit"],
        agreement=identity(agreement), complete_original_property_source_capture=original,
        files=rows, added_complete_source_pairs=6, added_complete_files=12,
        complete_source_pairs=44, complete_files=88,
        native_executed=False, Torch_executed=False, runtime_qualified=False,
        public_qualification="HOLD"), "whole original38-pair and additive six-pair source proof")
    return proof


def capture(directory):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "ordinary isolated source-only capture")
    directory = Path(directory).absolute()
    definition, agreement = profile()
    own = Path(__file__).read_bytes()
    old = parent()
    old.capture(directory)
    original = old.verify(directory)
    rows = []
    for entry in definition["files"]:
        previous, parts = None, []
        for label, key in (("source", "source_commit"), ("wheel-git", "wheel_git_commit")):
            url = "https://raw.githubusercontent.com/pytorch/pytorch/" + definition[key] + "/" + entry["path"]
            request = urllib.request.Request(url, headers={"User-Agent": "HeptaTorch-fixed-dtype-object-sources/1"})
            with urllib.request.urlopen(request, timeout=60) as response:
                need(response.status == 200 and response.geturl() == url, "exact immutable upstream URL")
                raw = response.read(entry["bytes"] + 1)
                need(response.read(1) == b"", "entire bounded upstream response through EOF")
            need(identity(raw) == {name: entry[name] for name in ("bytes", "sha256")}
                 and (previous is None or previous == raw), "complete frozen object source pair")
            previous = raw
            relative = "object-sources/" + label + "/" + entry["path"]
            path = directory / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
            need(old.read(path) == raw, "entire saved object source read back")
            parts.append(dict(path=relative, url=url, **identity(raw)))
        rows.append(dict(path=entry["path"], whole_bytes_equal=True, files=parts))
    need(Path(__file__).read_bytes() == own and old.read(AGREEMENT) == agreement,
         "whole current capture sources unchanged")
    result = dict(schema="heptatorch.public-dtype-object.source-capture.v1",
        status="PASS_COMPLETE_ORIGINAL38_AND_OBJECT6_SOURCE_PAIRS",
        source_commit=definition["source_commit"], wheel_git_commit=definition["wheel_git_commit"],
        agreement=identity(agreement), complete_original_property_source_capture=original,
        files=rows, added_complete_source_pairs=6, added_complete_files=12,
        complete_source_pairs=44, complete_files=88,
        native_executed=False, Torch_executed=False, runtime_qualified=False, public_qualification="HOLD")
    with (directory / "object-source-report.json").open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n")
    need(verify(directory) == result, "complete old and additive source proof independently reread")
    print(json.dumps(dict(status=result["status"], complete_source_pairs=44, complete_files=88),
        sort_keys=True), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    return capture(parser.parse_args().output)


if __name__ == "__main__":
    main()
