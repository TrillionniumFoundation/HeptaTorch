#!/usr/bin/env python3
"""Unchanged own1542 code; actual SOURCE admission comes from one separate frozen authority."""
import hashlib
import json
import os
import stat
from pathlib import Path

HERE = Path(__file__).resolve().parent
ADMISSION_BOUND = False
CANDIDATE = {"bytes": 5062247,
    "sha256": "329fe04842794bd90747d20506154481533aacf67e4947f9c5953b7591a6a6e1",
    "functions": 1542, "planned_units": 30, "planned_objects": 30, "planned_build_processes": 31}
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
# ACTUAL remains an unbound source template permanently. Runtime evidence is
# supplied only as the SHA256 of the fixed external authority path; the binder
# verifies its full original request, streams, outputs, inputs and exact image.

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
    need(contract["schema"] == "adview1542-fixed4-source-contract-v1",
         "this gate's own complete source contract")
    need(contract["candidate"] == CANDIDATE and contract["original_indices"] == [36, 37, 38, 39],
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

def require_runtime(expected_source_authority_sha256):
    need(ADMISSION_BOUND is False and all(value is None for value in ACTUAL.values()),
         "the installed SOURCE template and code were not mutated to insert actual evidence")
    import cases
    import source_binding
    bound = source_binding.bind(expected_source_authority_sha256, whole_file,
                                contract_files, all_predicates, CANDIDATE)
    rows = cases.source(HERE)
    expected = cases.plan(HERE)
    need(bound["source_contract"]["plan"] == expected, "whole current original four-case plan")
    source = bound["source"]
    objects = bound["objects"]
    inputs = bound["external_inputs"]
    binary = bound["binary_identity"]
    need((source["bytes"], source["sha256"]) == (CANDIDATE["bytes"], CANDIDATE["sha256"]) and
         len(objects) == CANDIDATE["planned_objects"] and
         len({row["path"] for row in objects}) == CANDIDATE["planned_objects"],
         "complete own1542 source and30 distinct actual objects")
    need(binary["path"] == bound["binary"] and binary["mode"] == 0o500,
         "one exact admitted executable with the original mode")
    need([whole_file(row) for row in bound["current_input_pins"]] == inputs,
         "all actual SOURCE dependencies remain byte/mode/version identical immediately before native")
    need({row["path"]: whole_file(row) for row in bound["auxiliary_pins"]} == bound["auxiliary_identities"],
         "the external original authority and every physical SOURCE output remain unchanged")
    need(whole_file(source_binding.physical(source)) == source and
         [whole_file(source_binding.physical(row)) for row in objects] == objects and
         whole_file(source_binding.physical(binary)) == binary,
         "whole source/30 objects/ELF final stable rereads")
    return dict(binary=binary["path"], rows=rows, plan=expected,
                actual_evidence=bound["actual_evidence"], source=source, objects=objects,
                external_inputs=inputs, binary_identity=binary)
