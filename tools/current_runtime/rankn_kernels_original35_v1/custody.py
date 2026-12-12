#!/usr/bin/env python3
"""Admit explicit physical relocation of every fixed predecessor input.

All original receipt bytes, logical paths, expected file bytes and modes remain
unchanged. Each old path maps to an independently owned, freshly read physical
copy. This helper transfers no historical native or numerical qualification.
"""
import hashlib
import json
from pathlib import Path
import re
import stat

PHYSICAL = "78786afa517318bcdee3379518eeeaef13a84e3ab3d13be84973262d03019388"
ADMISSION = "e47e8c5679d4ad7d18ddc86fece0eb71b6602de41affe5bb1def57a3456bdad3"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("original35 exact physical relocation: " + message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "unique complete JSON member")
        result[key] = value
    return result


def admit(path, expected_sha256, bind):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path,
         "canonical complete custody manifest")
    need(isinstance(expected_sha256, str) and re.fullmatch(r"[0-9a-f]{64}", expected_sha256),
         "caller binds the complete custody manifest identity")
    raw = bind(path, expected_sha256)
    snapshot = json.loads(raw, object_pairs_hook=unique)
    need(snapshot["schema"] == "heptatorch.original35.prior-physical-snapshot.v1"
         and snapshot["status"] == "PASS_ALL_EXACT_COPIES"
         and snapshot["required"] == snapshot["copied"] == 1786
         and snapshot["missing"] == []
         and snapshot["all_original_bytes_and_modes_rechecked"] is True
         and snapshot["every_destination_unique"] is True
         and snapshot["original_paths_modified"] is False
         and snapshot["native_executed"] is False
         and snapshot["numerical_qualification_transferred"] is False,
         "complete custody only; no missing input or transferred numerical claim")
    physical_path = path.parent / "receipts/two-cold-admission.json"
    admission_path = path.parent / "receipts/original35-source-admission.json"
    need(snapshot["physical_report_path"] == str(physical_path)
         and snapshot["admission_report_path"] == str(admission_path)
         and snapshot["physical_report_sha256"] == PHYSICAL
         and snapshot["admission_report_sha256"] == ADMISSION,
         "explicit complete copied original receipts")
    physical_raw = bind(physical_path, PHYSICAL)
    bind(admission_path, ADMISSION)
    physical = json.loads(physical_raw, object_pairs_hook=unique)
    original = physical["inputs"]
    need(len(original) == 1786 and set(snapshot["rows"]) == set(original),
         "every original absolute input identity retained without addition or omission")
    destinations, copies, identities, total = {}, {}, set(), 0
    for spelling, expected in original.items():
        row = snapshot["rows"][spelling]
        destination = Path(row["destination_path"])
        need(destination == path.parent / "files" / sha(spelling.encode())
             and destination.resolve(strict=True) == destination,
             "one declared canonical destination for each original absolute input")
        before = destination.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "independently owned ordinary physical copy")
        payload = bind(destination, expected["sha256"])
        need(len(payload) == expected["bytes"] and before.st_mode & 0o777 == expected["mode"]
             and all(row[key] == expected[key] for key in ("bytes", "sha256", "mode"))
             and row["independent_file_identity"] is True,
             "all original complete file bytes, lengths and modes unchanged")
        identity = before.st_dev, before.st_ino
        need(identity not in identities, "no aliased physical destinations")
        identities.add(identity)
        total += len(payload)
        destinations[spelling] = str(destination)
        copies[spelling] = dict(destination_path=str(destination), **expected)
    need(total == snapshot["input_bytes"] == 199321578,
         "all original199321578 input bytes rebound")
    need(bind(path, expected_sha256) == raw, "custody manifest unchanged after complete readback")
    proof = dict(schema="heptatorch.original35.exact-physical-relocation.v1",
        status="PASS_ALL1786_ORIGINAL_BYTES_AND_MODES", snapshot_path=str(path),
        snapshot_sha256=expected_sha256, original_physical_report_sha256=PHYSICAL,
        original_source_admission_sha256=ADMISSION, files=1786, bytes=total,
        every_destination_unique=True, original_receipt_bytes_changed=False,
        original_logical_paths_changed=False, expected_bytes_or_modes_changed=False,
        original_numerical_predicates_changed=False, mappings=copies,
        native_executed=False, numerical_qualification_transferred=False)
    return dict(admission_path=str(admission_path), physical_path=str(physical_path),
                paths=destinations, proof=proof)


def rebind_component_inputs(original, relocation):
    """Relocate configuration keys while retaining every exact digest obligation."""
    need(relocation["status"] == "PASS_ALL1786_ORIGINAL_BYTES_AND_MODES"
         and relocation["files"] == 1786 and relocation["bytes"] == 199321578,
         "complete already-read predecessor custody")
    known = relocation["mappings"]
    need(len(known) == 1786, "every fixed predecessor relocation is explicit")
    rebound, rows = {}, []
    for spelling, digest in original.items():
        row = known.get(spelling)
        destination = spelling
        if row is not None:
            need(row["sha256"] == digest, "configuration and original physical receipt require the same bytes")
            destination = row["destination_path"]
        need(destination not in rebound, "no original component source obligation is merged or omitted")
        rebound[destination] = digest
        rows.append(dict(original_path=spelling, destination_path=destination,
                         sha256=digest, relocated=destination != spelling))
    restored = {row["original_path"]: rebound[row["destination_path"]] for row in rows}
    need(len(rebound) == len(original) and restored == original, "complete component-inventory key inverse")
    return rebound, dict(schema="heptatorch.original35.component-input-custody-rebinding.v1",
        original_inputs=len(original), derived_inputs=len(rebound),
        relocated=sum(row["relocated"] for row in rows), mappings=rows,
        complete_key_inverse_exact=True, expected_digests_changed=False,
        original_runtime_reader_changed=False, native_executed=False,
        numerical_qualification_transferred=False)
