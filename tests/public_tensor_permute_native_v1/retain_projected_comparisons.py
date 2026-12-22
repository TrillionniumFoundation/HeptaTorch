"""Preserve the complete existing fixed27 projected comparisons without changing their verdict.

This module only observes the already-read report. It neither executes a tensor
operation nor edits the report, its comparison rules, or the original gate.
"""
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

SCHEMA = "heptatorch.permute.fixed27.complete-projected-comparison-retention.v1"
MARKER = "HEPTATORCH_PERMUTE_COMPARISONS_V1 "
PART_BYTES = 32768
FIELDS = ("side", "ordinal", "name", "equal", "complete_native", "complete_Torch")
UNPROJECTED = ("complete_native_original", "complete_Torch_original")
PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(ok, message):
    if not ok:
        raise ValueError("Permute complete comparison retention: " + message)


def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False,
                       allow_nan=False) + "\n").encode("utf-8")


def physical(value):
    return tuple(getattr(value, key) for key in PHYSICAL)


def whole(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path,
         "canonical complete retained file")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "regular independent retained file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    after = path.lstat()
    need(physical(before) == physical(opened) == physical(closed) == physical(after)
         and len(raw) == before.st_size, "entire retained file and unchanged physical identity")
    return raw, identity(raw)


def write(path, raw):
    need(type(raw) is bytes and not path.exists() and not path.is_symlink(),
         "fresh complete retained output")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "every output byte written")
        stream.flush()
        os.fsync(stream.fileno())
    saved, fact = whole(path)
    need(saved == raw and fact == identity(raw), "whole output readback")
    return fact


def transport(path, expected, stream):
    raw, got = whole(path)
    need(got == expected, "complete file identity immediately before console transport")
    count = (len(raw) + PART_BYTES - 1) // PART_BYTES
    begin = dict(kind="begin", path=path.name, complete_identity=got,
                 part_count=count, part_bytes_bound=PART_BYTES)
    stream.write(MARKER + json.dumps(begin, sort_keys=True) + "\n")
    stream.flush()
    for ordinal in range(count):
        offset = ordinal * PART_BYTES
        part = raw[offset:offset + PART_BYTES]
        item = dict(kind="part", path=path.name, ordinal=ordinal,
                    offset_bytes=offset, **identity(part),
                    base64=base64.b64encode(part).decode("ascii"))
        stream.write(MARKER + json.dumps(item, sort_keys=True) + "\n")
        stream.flush()
    end = dict(kind="end", path=path.name, complete_identity=got,
               part_count=count, complete_bytes=len(raw))
    stream.write(MARKER + json.dumps(end, sort_keys=True) + "\n")
    stream.flush()
    need(whole(path) == (raw, got), "entire retained file unchanged after console transport")
    return count


def retain(report, report_identity, pins, diagnostic, population, output, *,
           source_pin, source_raw, stream=None):
    """Save all six fields of every actual projected comparison, without reprojecting."""
    stream = sys.stdout if stream is None else stream
    need(type(source_pin) is dict and type(source_raw) is bytes
         and identity(source_raw) == {key: source_pin[key]
                                     for key in ("bytes", "sha256", "blob_sha")},
         "the exact whole source loaded by the pinned workflow")
    need(type(report) is dict and report["schema"] == "heptatorch.permute.fixed27.actual-join.v1"
         and type(report_identity) is dict
         and type(report_identity["bytes"]) is int and report_identity["bytes"] > 0
         and type(report_identity["sha256"]) is str,
         "the original complete report already read by the unchanged workflow")
    need(report["public_installation_contract"] == pins["public"]
         and report["execution_contract"] == {key: pins["scalar"][key] for key in ("bytes", "sha256")}
         and report["diagnostic_contract"] == {key: pins["diagnostic"][key] for key in ("bytes", "sha256")}
         and diagnostic["public_installation_contract"] == pins["public"]
         and diagnostic["parent_scalar_execution"] == pins["scalar"],
         "the exact original report and fixed declaration identities")
    need(type(report["complete_populations"]) is list
         and len(report["complete_populations"]) == 1,
         "the one existing complete fixed27 family")
    family = report["complete_populations"][0]
    compared = family["complete_comparison"]
    need(family["population"] == "permute-fixed27"
         and family["status"] == compared["status"]
         and compared["schema"] == "heptatorch.permute.fixed27.diagnostic-comparison.v1"
         and compared["complete"] is True
         and compared["counts"] == diagnostic["counts"]
         and compared["source"] == report["source"] == diagnostic["candidate_source"]
         and compared["native"] == report["native"],
         "the existing complete comparison and its actual source/image binding")
    original = compared["complete_checks"]
    need(type(original) is list and len(original) == 54
         and type(population["cases"]) is list and len(population["cases"]) == 27
         and [row["ordinal"] for row in population["cases"]] == list(range(27)),
         "the complete fixed54 comparison population")
    need([(row["side"], row["ordinal"], row["name"]) for row in original] ==
         [(side, case["ordinal"], case["name"]) for side in ("a", "b") for case in population["cases"]],
         "all original comparison identities and order")
    selected = []
    for row in original:
        need(type(row) is dict and set(row) == set(FIELDS) | set(UNPROJECTED)
             and type(row["equal"]) is bool
             and type(row["complete_native"]) is dict and type(row["complete_Torch"]) is dict,
             "all existing comparison fields and complete projected objects")
        need(row["equal"] == (row["complete_native"] == row["complete_Torch"]),
             "the retained original equality flag agrees with its complete original projections")
        selected.append({key: row[key] for key in FIELDS})
    expected_status = ("MATCH_OBSERVED_DIAGNOSTIC_ONLY" if all(row["equal"] for row in selected)
                       else "SEMANTIC_DIFFERENCE_OBSERVED")
    need(compared["status"] == expected_status,
         "preserve the existing match or semantic difference conclusion")
    retained = report["complete_comparison_retention"]
    need(retained["status"] == "COMPLETE" and retained["primary_present"] is False
         and len(retained["complete_checks"]) == 54
         and [{key: row[key] for key in FIELDS} for row in retained["complete_checks"]] == selected
         and len(retained["complete_return"]["complete_checks"]) == 54
         and [{key: row[key] for key in FIELDS}
              for row in retained["complete_return"]["complete_checks"]] == selected
         and {key: value for key, value in retained["complete_return"].items() if key != "complete_checks"} ==
             {key: value for key, value in compared.items() if key != "complete_checks"},
         "the original retained and returned projected values and comparison metadata agree")
    need(all(compared[key] is False for key in
             ("numeric_qualified", "included_in_core61", "old_populations_replaced", "full_PyTorch_qualified")),
         "all original diagnostic qualification boundaries remain explicit")
    payload = dict(schema=SCHEMA, status="COMPLETE_PROJECTED_COMPARISONS_RETAINED",
        complete_report_identity=report_identity,
        original_report_status=report["status"],
        original_primary_present=report["primary_present"],
        original_complete_primary=report.get("complete_primary"),
        complete_declaration_pins=pins, complete_population=population,
        complete_capture_source_pin=source_pin,
        complete_comparison_envelope={key: value for key, value in compared.items() if key != "complete_checks"},
        retained_comparison_fields=list(FIELDS),
        unprojected_original_fields_retained_in_original_report=list(UNPROJECTED),
        complete_projected_checks=selected, comparison_count=54,
        original_gate_changed=False, original_report_changed=False,
        comparison_or_numeric_rules_changed=False, actual_native_executed_by_capture=False,
        actual_Torch_executed_by_capture=False, no_inner_projected_field_filtered=True)
    raw = encode(payload)
    output = Path(output).absolute()
    need(output.parent.resolve(strict=True) == output.parent
         and output.resolve() == output and not output.exists() and not output.is_symlink(),
         "fresh canonical independent output directory outside original report custody")
    output.mkdir()
    write(output / "complete-capture-source.py", source_raw)
    path = output / "complete-projected-comparisons.json"
    fact = write(path, raw)
    count = transport(path, fact, stream)
    return dict(status=payload["status"], complete_file=str(path),
                complete_identity=fact, part_count=count,
                original_comparison_status=compared["status"], original_gate_changed=False)
