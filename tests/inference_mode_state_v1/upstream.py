#!/usr/bin/env python3
"""Capture all fourteen whole fixed C10 Boolean/InferenceMode/dispatch source pairs without executing Torch."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AGREEMENT = HERE / "upstream-source-agreement.json"
AGREEMENT_SHA = "418236c879b0b59c77bdf8ca5706de9b1cd2a754144cbf0883349c26f04f6b90"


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
    need(sha(raw) == AGREEMENT_SHA, "whole fixed actual C10 source agreement")
    value = json.loads(raw)
    need(value["schema"] == "heptatorch.inference-mode-state.reference-source-agreement.v1"
         and value["source_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
         and value["wheel_git_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and len(value["files"]) == value["whole_files"] == 14
         and len({row["path"] for row in value["files"]}) == 14,
         "all fourteen complete fixed source pairs")
    texts = {row["path"]: row["text"].encode("utf-8") for row in value["source_texts"]}
    need(set(texts) == {row["path"] for row in value["files"]},
         "all complete upstream source bodies remain retained")
    for row in value["files"]:
        text = texts[row["path"]]
        need(dict(bytes=len(text), sha256=sha(text)) ==
             {key: row[key] for key in ("bytes", "sha256")},
             "the entire frozen source text agrees with its actual identity")
    return value, raw


def verify(directory, inputs=None):
    directory = Path(directory).resolve(strict=True)
    get = read if inputs is None else inputs.read
    definition, profile_raw = profile()
    need(get(AGREEMENT) == profile_raw, "complete source agreement independently re-read")
    self_raw = get(Path(__file__))
    proof = json.loads(get(directory / "report.json"))
    rows = []
    for expected in definition["files"]:
        parts, previous = [], None
        for label, key in (("source", "source_commit"), ("wheel-git", "wheel_git_commit")):
            relative = label + "/" + expected["path"]
            raw = get(directory / relative)
            fact = dict(bytes=len(raw), sha256=sha(raw))
            need(fact == {name: expected[name] for name in ("bytes", "sha256")}
                 and (previous is None or previous == raw),
                 "both complete actual fixed Git files match without omissions")
            previous = raw
            parts.append(dict(path=relative, **fact,
                url="https://raw.githubusercontent.com/pytorch/pytorch/" +
                    definition[key] + "/" + expected["path"]))
        rows.append(dict(path=expected["path"], whole_bytes_equal=True, files=parts))
    need(proof == dict(schema="heptatorch.inference-mode-state.reference-source-capture.v1",
        status="PASS_COMPLETE_FOURTEEN_BOOLEAN_INFERENCE_SOURCE_PAIRS",
        source_commit=definition["source_commit"], wheel_git_commit=definition["wheel_git_commit"],
        agreement=dict(bytes=len(profile_raw), sha256=sha(profile_raw)),
        collector=dict(bytes=len(self_raw), sha256=sha(self_raw)), files=rows,
        complete_files=28, complete_equal_pairs=14, unique_upstream_paths=14,
        installed_header_identity_separately_checked_against_complete_wheel=True,
        native_executed=False, Torch_executed=False, runtime_qualified=False),
        "complete actual source-capture proof, with no runtime qualification transfer")
    return proof


def capture(directory):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated standard-library source capture")
    definition, profile_raw = profile()
    self_raw = read(Path(__file__))
    directory = Path(directory).absolute()
    need(directory == directory.resolve() and not directory.exists(),
         "fresh canonical complete upstream source evidence")
    directory.mkdir(parents=True)
    rows = []
    for expected in definition["files"]:
        parts, previous = [], None
        for label, key in (("source", "source_commit"), ("wheel-git", "wheel_git_commit")):
            url = "https://raw.githubusercontent.com/pytorch/pytorch/" + definition[key] + "/" + expected["path"]
            request = urllib.request.Request(url, headers={"User-Agent":"HeptaTorch-fixed-inference-mode-reference/1"})
            with urllib.request.urlopen(request, timeout=60) as response:
                need(response.status == 200 and response.geturl() == url, "exact fixed upstream URL")
                raw = response.read(expected["bytes"] + 1)
                need(response.read(1) == b"", "complete bounded original source response")
            fact = dict(bytes=len(raw), sha256=sha(raw))
            need(fact == {name: expected[name] for name in ("bytes", "sha256")}
                 and (previous is None or previous == raw), "entire actual fixed source pair")
            previous = raw
            relative = label + "/" + expected["path"]
            path = directory / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
            need(read(path) == raw, "every complete captured source byte is read back")
            parts.append(dict(path=relative, url=url, **fact))
        rows.append(dict(path=expected["path"], whole_bytes_equal=True, files=parts))
    need(read(AGREEMENT) == profile_raw and read(Path(__file__)) == self_raw,
         "complete source capture code and agreement unchanged")
    proof = dict(schema="heptatorch.inference-mode-state.reference-source-capture.v1",
        status="PASS_COMPLETE_FOURTEEN_BOOLEAN_INFERENCE_SOURCE_PAIRS",
        source_commit=definition["source_commit"], wheel_git_commit=definition["wheel_git_commit"],
        agreement=dict(bytes=len(profile_raw), sha256=sha(profile_raw)),
        collector=dict(bytes=len(self_raw), sha256=sha(self_raw)), files=rows,
        complete_files=28, complete_equal_pairs=14, unique_upstream_paths=14,
        installed_header_identity_separately_checked_against_complete_wheel=True,
        native_executed=False, Torch_executed=False, runtime_qualified=False)
    with (directory / "report.json").open("x") as stream:
        stream.write(canonical(proof)+"\n")
    need(verify(directory) == proof, "whole new actual source evidence independently re-read")
    print(canonical(dict(status=proof["status"], complete_files=28, complete_equal_pairs=14)), flush=True)
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    capture(args.output)


if __name__ == "__main__":
    main()
