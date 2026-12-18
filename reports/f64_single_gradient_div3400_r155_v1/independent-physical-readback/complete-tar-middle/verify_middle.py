#!/usr/bin/env python3
"""Verify the complete assigned middle of an immutable original native80 archive.

This program only reads archived transport responses and writes a proof report.
It does not execute the original native, Torch, replay, or an observer.
"""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import stat
import sys

SIZE = 12637888
SHA = "16738ed81e3330b3990df144a62355d0f25b61de3333c98495f46ed3d134a35c"
VERSION = "2067:3014970:12637888:1797609851876376313:1797609851876376313"
REMOTE = "/data/heptatorch-ng6-singlediv80-complete-transport-r155-v1/complete-runtime.tar.gz"

def need(ok, why):
    if not ok:
        raise AssertionError(why)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def pairs(rows):
    out = {}
    for key, value in rows:
        need(key not in out, "no duplicate JSON keys")
        out[key] = value
    return out

def forbidden_constant(value):
    raise ValueError("non-finite JSON constant: " + value)

def parse(raw):
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=forbidden_constant)

def read(path):
    path = Path(path)
    need(not path.is_symlink() and stat.S_ISREG(path.stat().st_mode),
         "regular nonsymlink complete input")
    return path.read_bytes()

def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()

def verify(index_raw, directory):
    meta = parse(index_raw)
    need(meta["schema"] == "heptatorch.singlediv80.complete-tar-middle.r155.v1"
         and meta["host"] == "desktop" and meta["path"] == REMOTE
         and meta["size"] == SIZE and meta["sha256"] == SHA
         and meta["version"] == VERSION and meta["part_bytes"] == 65536
         and meta["first_part"] == 77 and meta["last_part"] == 99,
         "entire immutable assigned archive identity")
    need(sorted(meta["parts"], key=int) == list(map(str, range(77, 100))),
         "all and only 23 assigned middle chunks")
    digest = hashlib.sha256()
    total = 0
    rows = []
    originals = {}
    for part in range(77, 100):
        row = meta["parts"][str(part)]
        relative = "incoming/part-%04d.json" % part
        need(row["path"] == relative and row["part"] == part,
             "exact part and archived response path")
        raw = read(directory / relative)
        need(pin(raw) == row["response"] and git_blob(raw) == row["git_blob"],
             "entire original response bytes and original Git blob")
        outer = parse(raw)
        need(outer.get("isError") is not True and len(outer["content"]) == 1
             and outer["content"][0]["type"] == "text",
             "original successful response schema")
        value = parse(outer["content"][0]["text"])
        binary = base64.b64decode(value["data_base64"], validate=True)
        offset = part * 65536
        length = min(65536, SIZE - offset)
        expected = dict(offset=offset, next_offset=offset + length,
                        eof=offset + length == SIZE, size=SIZE, version=VERSION)
        need(value["path"] == REMOTE and len(binary) == length
             and value["chunk_sha256"] == hashlib.sha256(binary).hexdigest(),
             "complete original raw chunk extent and SHA")
        for name, expected_value in expected.items():
            need(type(value[name]) is type(expected_value)
                 and value[name] == expected_value
                 and type(row[name]) is type(expected_value)
                 and row[name] == expected_value,
                 "exact original and indexed range/version/EOF: " + name)
        need(row["bytes"] == length and row["sha256"] == value["chunk_sha256"],
             "complete indexed chunk identity")
        digest.update(binary)
        total += length
        originals[relative] = pin(raw)
        rows.append(dict(part=part, response=pin(raw), git_blob=row["git_blob"],
                         chunk=pin(binary), **expected))
    need(total == (100 - 77) * 65536 == 1507328
         and rows[-1]["chunk"]["bytes"] == 65536
         and rows[-1]["next_offset"] == 6553600 and rows[-1]["eof"] is False,
         "complete 1507328-byte contiguous middle with exact final boundary")
    error_rows = []
    seen_errors = set()
    attempts = {}
    for row in meta["errors"]:
        name = row["path"]
        matched = re.fullmatch(r"errors/part-(\d{4})-attempt([1-9]\d*)\.json", name)
        need(matched is not None and name not in seen_errors,
             "unique preserved failed read response")
        part, attempt = map(int, matched.groups())
        need(77 <= part <= 99 and part == row["part"]
             and row["offset"] == part * 65536 and row["error"] is True,
             "failed read belongs to the same assigned byte range")
        attempts.setdefault(part, []).append(attempt)
        seen_errors.add(name)
        raw = read(directory / name)
        outer = parse(raw)
        need(pin(raw) == row["response"] and git_blob(raw) == row["git_blob"]
             and outer.get("isError") is True,
             "complete original failed response and original Git blob")
        originals[name] = pin(raw)
        error_rows.append(dict(part=part, attempt=attempt, path=name,
                               response=pin(raw), git_blob=row["git_blob"]))
    for values in attempts.values():
        need(sorted(values) == list(range(1, len(values) + 1)),
             "complete consecutive preserved failed attempts")
    for subdirectory, expected in (
            ("incoming", {x["path"] for x in meta["parts"].values()}),
            ("errors", seen_errors)):
        actual = {str(p.relative_to(directory)) for p in (directory / subdirectory).glob("*.json")}
        need(actual == expected, "no missing or extra archived transport responses")
    for name, expected in originals.items():
        need(pin(read(directory / name)) == expected,
             "every complete original response reread unchanged")
    return dict(
        schema="heptatorch.singlediv80.assigned-middle-lossless-verification.r155.v1",
        status="PASS_ALL_23_COMPLETE_ORIGINAL_MIDDLE_RESPONSES",
        archive=dict(bytes=SIZE, sha256=SHA, version=VERSION, path=REMOTE),
        first_part=77, last_part=99, complete_chunks=23,
        offset=5046272, next_offset=6553600,
        contiguous_middle=dict(bytes=total, sha256=digest.hexdigest()),
        complete_raw_responses=rows, complete_preserved_read_errors=error_rows,
        all_complete_inputs_reread_unchanged=True,
        whole_archive_gzip_tar_or_owner_verification_performed_here=False,
        reference_native_replay_or_observer_executed_here=False,
        full_pytorch_rewrite_complete=False)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--index", type=Path, required=True)
    p.add_argument("--index-sha256", required=True)
    p.add_argument("--code-sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    source = read(__file__)
    need(pin(source)["sha256"] == args.code_sha256, "entire frozen reader source")
    raw = read(args.index)
    need(pin(raw)["sha256"] == args.index_sha256, "entire frozen input index")
    attempted = {}
    def audit(event, values):
        if event.startswith("socket.") or event.startswith("subprocess.") or event in (
                "os.system", "os.fork", "os.forkpty", "os.exec", "pty.spawn",
                "os.posix_spawn", "os.posix_spawnp"):
            attempted[event] = attempted.get(event, 0) + 1
            raise RuntimeError("pure transport reader forbids network and child execution")
    sys.addaudithook(audit)
    report = verify(raw, args.index.parent)
    need(read(args.index) == raw and read(__file__) == source and not attempted,
         "complete source/index reread and no network or child execution")
    report.update(source=pin(source), input_index=pin(raw),
                  network_and_child_process_attempts=attempted)
    need(not args.output.exists(), "fresh complete transport proof output")
    encoded = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
    args.output.write_bytes(encoded)
    need(read(args.output) == encoded, "complete proof output readback")
    print(json.dumps({k: report[k] for k in (
        "status", "complete_chunks", "contiguous_middle")}, sort_keys=True))

if __name__ == "__main__":
    main()
