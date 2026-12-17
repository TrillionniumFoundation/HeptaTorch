"""Join complete original process identities to source-bound entry obligations.

This module executes no native program and does not inspect hardware observations.
It preserves every original request occurrence, including repeated identical bodies.
"""
import collections
import hashlib
import json
from pathlib import Path
import stat

FIELDS = {"pid", "start_ticks", "image_sha256", "exit_code", "minimum_entry_calls", "wire_sha256_counts"}


def need(value, message):
    if not value:
        raise ValueError("full35 complete process expectations: " + message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def same(left, right):
    return encoded(left) == encoded(right)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def identity(row):
    need(type(row) is dict and set(row) == FIELDS, "all six independent identity and wire fields")
    need(type(row["pid"]) is int and row["pid"] > 0
         and type(row["start_ticks"]) is int and row["start_ticks"] > 0
         and digest(row["image_sha256"])
         and type(row["exit_code"]) is int and row["exit_code"] == 0
         and type(row["minimum_entry_calls"]) is int and row["minimum_entry_calls"] >= 0,
         "strict actual live process, image, terminal and entry counters")
    counts = row["wire_sha256_counts"]
    need(type(counts) is dict and all(digest(k) and type(v) is int and v > 0 for k, v in counts.items())
         and sum(counts.values()) == row["minimum_entry_calls"],
         "all required original wire occurrences counted with multiplicity")
    return row["pid"], row["start_ticks"]


def request_streams(records, basis, bind):
    """Read entire independently named original streams with original framing."""
    need(type(records) is list and records, "nonempty complete original request file population")
    seen, files, frames = set(), [], []
    for record in records:
        need(type(record) is dict and type(record["path"]) is str
             and type(record["bytes"]) is int and record["bytes"] >= 0 and digest(record["sha256"]),
             "whole original request file identity")
        path = Path(record["path"])
        need(path.is_absolute() and path.resolve(strict=True) == path and str(path) not in seen,
             "each original request file occurs once in the independently supplied order")
        seen.add(str(path))
        raw = bind(path, record["sha256"])
        need(type(raw) is bytes and len(raw) == record["bytes"], "every original request byte")
        if "mode" in record:
            need(type(record["mode"]) is int and record["mode"] == stat.S_IMODE(path.stat().st_mode),
                 "whole original request mode")
        parsed = basis.frames(raw, b"HTOWNR01")
        files.append(dict(record=record, complete_frame_count=len(parsed)))
        for frame in parsed:
            at, size = frame["stream_offset"] + 16, frame["body_bytes"]
            body = raw[at:at + size]
            need(len(body) == size and sha(body) == frame["body_sha256"], "whole original frame body")
            frames.append((dict(ordinal=len(frames), path=str(path), original_frame=frame), body))
    need(frames, "every original process has its complete nonempty original request stream")
    return files, frames


def session_expectation(original, records, basis, classifier, bind):
    """Strengthen the original per-frame census using the independent HIA domain.

    Valid envelopes require a real observed entry. Invalid envelopes may be
    excluded only by the fixed complete source classifier. No empty Owner or
    hardware-derived expected identity is supplied.
    """
    identity(original)
    files, frames = request_streams(records, basis, bind)
    all_counts = dict(sorted(collections.Counter(sha(body) for _, body in frames).items()))
    need(original["minimum_entry_calls"] == len(frames)
         and same(original["wire_sha256_counts"], all_counts),
         "entire prior original identity reader and every actual request occurrence")
    clauses, classes, required = [], {}, collections.Counter()
    for occurrence, body in frames:
        body_sha = sha(body)
        if body_sha not in classes:
            proof = classifier.classify_session_body(body, output_capacity=None)
            need(type(proof) is dict and type(proof.get("reached_entry")) is bool
                 and type(proof.get("minimum_entry_calls")) is int
                 and proof["minimum_entry_calls"] == int(proof["reached_entry"])
                 and proof["actual_owner_bytes_supplied"] is False
                 and proof["actual_entry_inferred_without_hardware"] is False,
                 "strict source-bound Session obligation without fabricated Owner or observation")
            if proof["reached_entry"]:
                need(proof["obligation"] == "REQUIRE_OBSERVED_ENTRY",
                     "valid envelopes require hardware-observed entries")
            else:
                need(proof["obligation"] == "SOURCE_PROVED_NO_ENTRY"
                     and proof["route"] == "SKIP_BY_FRAME_VALID",
                     "only the original invalid-frame source path excludes a normal-capacity Session frame")
            classes[body_sha] = dict(body_bytes=len(body), classification=proof)
        proof = classes[body_sha]["classification"]
        need(classes[body_sha]["body_bytes"] == len(body), "complete repeated body identity")
        if proof["reached_entry"]:
            required[body_sha] += 1
        clauses.append(dict(**occurrence, body_sha256=body_sha,
                            source_classification_sha256=sha(encoded(proof)),
                            required_entry_calls=proof["minimum_entry_calls"]))
    expected = dict(original, minimum_entry_calls=sum(required.values()),
                    wire_sha256_counts=dict(sorted(required.items())))
    identity(expected)
    return dict(schema="heptatorch.full35.source-bound-session-entry-expectation.v1",
        status="PASS_COMPLETE_ORIGINAL_SESSION_ENTRY_OBLIGATIONS_ONLY",
        original_expected_native_process=original, expected_native_process=expected,
        complete_original_request_files=files, complete_original_frames=clauses,
        complete_unique_source_classifications=classes, complete_original_wire_sha256_counts=all_counts,
        original_wire_occurrences=len(frames), required_observed_entries=expected["minimum_entry_calls"],
        source_proved_no_entry_occurrences=len(frames)-expected["minimum_entry_calls"],
        original_identity_fields_unchanged=True, wire_multiplicity_preserved=True,
        actual_owner_bytes_fabricated=False, actual_entry_inferred_without_hardware=False,
        identity_or_expectations_from_hardware_trace=False, original35_qualified=False)


def combine(groups, original_order, allowed_images):
    """Join all original groups; never infer cases from process counts."""
    need(type(original_order) is list and len(original_order) == 35
         and all(type(name) is str for name in original_order)
         and len(set(original_order)) == 35 and type(groups) is dict
         and set(groups) == set(original_order), "all thirty-five independent original group populations")
    need(type(allowed_images) is set and allowed_images and all(digest(v) for v in allowed_images),
         "complete fixed application image bundle")
    expected, origins, seen = [], [], set()
    for name in original_order:
        rows = groups[name]
        need(type(rows) is list and rows, "nonempty independently read original application population: " + name)
        for position, row in enumerate(rows):
            key = identity(row)
            need(key not in seen and row["image_sha256"] in allowed_images,
                 "one distinct live process and independently qualified application image")
            seen.add(key)
            expected.append(row)
            origins.append(dict(group=name, original_group_process_index=position,
                                pid=row["pid"], start_ticks=row["start_ticks"],
                                image_sha256=row["image_sha256"]))
    need(sum(row["minimum_entry_calls"] for row in expected) > 0,
         "the complete suite requires actual application entries")
    return dict(schema="heptatorch.full35.complete-original-application-population.v1",
        status="PASS_ALL35_INDEPENDENT_PROCESS_EXPECTATIONS_ONLY",
        original_group_order=original_order,
        group_native_process_counts={name:len(groups[name]) for name in original_order},
        expected_native_processes=expected, original_process_origins=origins,
        complete_native_processes=len(expected),
        complete_required_entry_occurrences=sum(row["minimum_entry_calls"] for row in expected),
        original_case_count_inferred_from_processes=False, original_expected_groups=35,
        identities_or_expectations_from_hardware_trace=False, original35_qualified=False)


def source_paths():
    return [Path(__file__).resolve()]
