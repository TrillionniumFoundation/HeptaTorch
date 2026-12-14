#!/usr/bin/env python3
"""Inactive own1524 admission. Actual SOURCE, cold and this gate's SOURCE stay unbound."""
import hashlib
import json
import os
import stat
from pathlib import Path

HERE = Path(__file__).resolve().parent
ADMISSION_BOUND = False
CANDIDATE = {"bytes": 4991576,
    "sha256": "9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807",
    "functions": 1524, "planned_units": 29, "planned_objects": 29, "planned_build_processes": 30}
REFERENCE_ROOTS = {
    "semantic": {"git_blob_sha1": "05b74cad389fafbefc728a327c429276a400c8ad",
        "bytes": 6946, "sha256": "f2b7ef0048a018dd002efef7857c0f96266c6cfcdbc009f44cc615f01b6eaa5a"},
    "custody": {"git_blob_sha1": "07a7794f0001c791f34ee103e277022f50054947",
        "bytes": 16431, "sha256": "8d5b76b01f68d30ad18624f0768ec9e6dbd08e9e42b407b4030d1397f23ff6d8"}}
ACTUAL = {
    "producer_contract": None, "producer_source_report": None, "producer_source_root": None,
    "source_contract": None, "source_report": None, "source_proof": None, "source_inventory": None,
    "source_authority": None, "source_root": None, "candidate_source": None,
    "build_report": None, "own_cold_report": None, "build_inputs": None,
    "cold_authority": None, "cold_root": None, "binary": None,
    "object_files": None, "complete_external_inputs": None, "json_predicates": None,
}
# Final binding is an explicit new source revision. A caller cannot supply
# a new binary, replace the candidate, or inject a runtime binding by argv.

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)

def whole_file(row, *, body=False):
    need(isinstance(row, dict) and set(row) == {"path", "bytes", "sha256", "mode"},
         "complete explicitly bound physical identity")
    path = Path(row["path"])
    first = path.lstat()
    need(path.is_absolute() and stat.S_ISREG(first.st_mode) and first.st_nlink == 1,
         ("real single-link regular file", str(path)))
    need(stat.S_IMODE(first.st_mode) == row["mode"], ("exact frozen mode", str(path)))
    digest = hashlib.sha256()
    parts = [] if body else None
    size = 0
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(descriptor, "rb") as stream:
        need(identity(os.fstat(stream.fileno())) == identity(first), "path/open identity")
        while True:
            piece = stream.read(1 << 20)
            if not piece:
                break
            digest.update(piece)
            size += len(piece)
            if body:
                parts.append(piece)
        need(identity(os.fstat(stream.fileno())) == identity(first), "whole physical read stability")
    need(identity(path.lstat()) == identity(first), "post-read path remains the same inode/version")
    need(size == row["bytes"] == first.st_size and digest.hexdigest() == row["sha256"],
         ("full bytes and SHA256", str(path)))
    return b"".join(parts) if body else dict(path=str(path), bytes=size,
        sha256=digest.hexdigest(), mode=stat.S_IMODE(first.st_mode),
        dev=first.st_dev, ino=first.st_ino, nlink=first.st_nlink,
        mtime_ns=first.st_mtime_ns, ctime_ns=first.st_ctime_ns)

def contract_files(contract):
    need(contract["schema"] == "strict-leaf1524-fixed4-source-contract-v1",
         "this gate's own complete source contract")
    need(contract["candidate"] == CANDIDATE and contract["original_indices"] == [32, 33, 34, 35],
         "the exact image and original four reference rows")
    rows = contract["files"]
    need(isinstance(rows, dict) and rows and "source-contract.json" not in rows,
         "complete nonrecursive installed code/reference manifest")
    for name, pin in rows.items():
        path = Path(name)
        need(not path.is_absolute() and ".." not in path.parts, "local manifest path")
        whole_file(dict(path=str(HERE / name), **pin))
    return rows

def all_predicates(documents, predicates):
    need(isinstance(predicates, list) and predicates, "explicit final SOURCE/build predicates are required")
    kinds = set()
    for item in predicates:
        need(set(item) == {"document", "path", "equals", "kind"}, "complete frozen predicate")
        value = documents[item["document"]]
        for key in item["path"]:
            value = value[key]
        need(type(value) is type(item["equals"]) and value == item["equals"],
             ("complete fixed predicate", item["document"], item["path"]))
        kinds.add(item["kind"])
    need(kinds == {"SOURCE_success", "source_functions", "source_units", "own_cold_success",
                   "build_objects", "build_processes", "candidate_identity", "producer_SOURCE_success"},
         "all required SOURCE, image, cold and producer source claims are explicitly bound")

def require_runtime():
    need(ADMISSION_BOUND is True and all(value is not None for value in ACTUAL.values()),
         "strict-leaf1524 gate is inactive until its own actual SOURCE/cold/producer evidence is root-bound")
    import cases
    rows = cases.source(HERE)
    expected = cases.plan(HERE)
    documents = {}
    json_names = ("producer_contract", "producer_source_report", "producer_source_root",
        "source_contract", "source_report", "source_proof", "source_inventory", "source_authority",
        "source_root", "build_report", "own_cold_report", "build_inputs", "cold_authority", "cold_root")
    physical = {}
    for name in json_names:
        raw = whole_file(ACTUAL[name], body=True)
        documents[name] = json.loads(raw)
        physical[name] = ACTUAL[name]
    contract_files(documents["producer_contract"])
    need(documents["producer_contract"]["plan"] == expected, "whole current four-case plan")
    source = whole_file(ACTUAL["candidate_source"])
    need((source["bytes"], source["sha256"]) == (CANDIDATE["bytes"], CANDIDATE["sha256"]),
         "entire own1524 HIA source; no ancestor-image substitution")
    need(len(ACTUAL["object_files"]) == CANDIDATE["planned_objects"] and
         len({row["path"] for row in ACTUAL["object_files"]}) == CANDIDATE["planned_objects"],
         "all distinct own29 objects")
    objects = [whole_file(row) for row in ACTUAL["object_files"]]
    need(ACTUAL["complete_external_inputs"], "the full frozen source/build dependency population")
    inputs = [whole_file(row) for row in ACTUAL["complete_external_inputs"]]
    binary = whole_file(ACTUAL["binary"])
    need(binary["mode"] & 0o111 and ACTUAL["binary"]["path"].endswith("/heptatorch"),
         "the exact bound executable is present and executable")
    all_predicates(documents, ACTUAL["json_predicates"])
    # Repeat the whole source/input/ELF identities immediately before a child
    # may be constructed; preserve exact nanosecond identity in the report.
    need(whole_file(ACTUAL["candidate_source"]) == source, "source final stable recheck")
    need([whole_file(row) for row in ACTUAL["object_files"]] == objects, "29 object final stable rechecks")
    need([whole_file(row) for row in ACTUAL["complete_external_inputs"]] == inputs, "full dependency stable rechecks")
    need(whole_file(ACTUAL["binary"]) == binary, "binary final stable recheck")
    return dict(binary=binary["path"], rows=rows, plan=expected, actual_evidence=physical,
                source=source, objects=objects, external_inputs=inputs, binary_identity=binary)
