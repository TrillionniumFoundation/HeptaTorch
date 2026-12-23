"""Replay the complete qualified V24 runtime-session population, without an oracle.

Run with python3 -I -S -B and --baseline, --binary,
--expected-image-sha256, and a fresh --output outside the baseline tree.
Only the fixed 36-phase V24 layout is supported. Its 22 populations contain
2457 original native sessions; saved replays and restored evidence are excluded.
The saved population.json is the explicit, fully pinned replay input inventory.
No repository checkout, current Makefile, or current Python binding is imported.
"""

import argparse
from collections import Counter
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import stat
import struct
import sys


SCHEMA = "heptatorch.v24-original-session-replay.r42.v1"
MAX_BODY_BYTES = 1 << 20
V24_PRODUCTS = {
    "image": {"bytes": 15032320, "sha256": "0e74f042d3d21aee2a0b9a11c8d7c946cb38bc70cebe7bba796ff814b0b06e50"},
    "runtime": {"bytes": 13106665, "sha256": "e57ca5847fb9d2933957cc4711c291e003981176a345020c5a6ddaff2a7a70fb"},
    "manifest": {"bytes": 7986, "sha256": "ef9f21f189388c45eab96c354f83dd9852379eb3379c59706ee3f77db03a886e"},
}
CLIENT_INDEX = {"bytes": 1649, "sha256": "749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813"}
NATIVE_MODULE = {"bytes": 18703, "sha256": "ce15c2ea99a847073e6b3d9cc8e65c1daee95043403c83298591c3149ea00b2b"}
PHASE_NAMES = (
    "restore-native-tools", "restore-capacity-source", "apply-native-v18",
    "apply-complex-native", "reverse-complex-native", "apply-capacity-native",
    "reverse-capacity-native", "apply-tracked-seed-native", "reverse-tracked-seed-native",
    "apply-seed-axes-native", "reverse-seed-axes-native", "apply-view-seed-native",
    "reverse-view-seed-native", "apply-leaf-selfmul-native", "reverse-leaf-selfmul-native",
    "apply-core-frontend", "apply-self-mul-frontend", "apply-complex-frontend",
    "reverse-complex-frontend", "cold-native-build", "restore-capacity-evidence",
    "restore-reference-evidence", "original32-multiview8", "regression16", "reduction6",
    "seed-domain-transition", "self-mul16", "complex184", "tracked-leaf-seed6",
    "tracked-view-seed6", "leaf-selfmul16", "computed-seed6", "seed-axes14",
    "legacy2130-protocol14", "paired-client-example", "launcher-controls",
)
HEADER_GATES = {
    "schema": "heptatorch.rankn-leaf-selfmul.end-to-end.r41.v1",
    "status": "PASS", "source_generation": "leaf-selfmul-v24",
    "expected_supervised_phases": 36, "native_compilations": 42, "native_links": 1,
    "functions": 3964, "original32_passed": 32, "lifetime32_passed": 32,
    "multiview8_passed": 8, "independent_regression16_passed": 16,
    "lifted_reduction6_passed": 6, "self_multiply_controls16_passed": 16,
    "seed_admission_controls6_passed": 4, "seed_admission_controls6_failed": 2,
    "seed_admission_controls6_status": "FAILURES_PRESERVED",
    "seed_admission_controls6_domain_transition_verified": True,
    "seed_domain_transition_positive_cases_passed": 2,
    "complex_cases_passed": 184, "complex_lifetime_cases_passed": 184,
    "complex_wire_replay_cases_passed": 184,
    "tracked_leaf_seed_cases_passed": 6, "tracked_leaf_seed_lifetime_passed": 6,
    "tracked_leaf_seed_wire_passed": 6, "tracked_view_seed_cases_passed": 6,
    "tracked_view_seed_lifetime_passed": 6, "tracked_view_seed_wire_passed": 6,
    "original_leaf_selfmul_cases_passed": 16, "original_leaf_selfmul_lifetime_passed": 16,
    "original_leaf_selfmul_wire_passed": 16, "computed_seed_cases_passed": 6,
    "computed_seed_lifetime_passed": 6, "computed_seed_wire_passed": 6,
    "seed_axes_actual_torch_cases_passed": 14, "seed_axes_lifetime_passed": 14,
    "seed_axes_wire_passed": 14, "legacy_numerical_cases": 2130,
    "declared_protocol_cases": 14, "legacy_numerical_fields": 358756,
    "paired_client_example_passed": True, "launcher_positive_sessions_passed": 4,
    "launcher_startup_refusal_controls_passed": 2,
    "all_accepted_input_bytes_and_physical_fields_unchanged": True,
    "whole_pytorch_rewrite_complete": False,
}
POPULATIONS = {
    "original32": ("original32-multiview8", 32, "qualification32-8/native32/cases", "native"),
    "multiview8": ("original32-multiview8", 8, "qualification32-8/multiview8/cases", "native"),
    "regression16": ("regression16", 16, "regression16/cases", "native"),
    "reduction6": ("reduction6", 6, "reduction6/cases", "native"),
    "seed-controls6": ("seed-domain-transition", 6, "seed-domain-transition/original-seed6/cases", "native"),
    "seed-positive2": ("seed-domain-transition", 2, "seed-domain-transition/positive-torch2", "native"),
    "self-mul16": ("self-mul16", 16, "self-mul16/cases", "native"),
    "complex-construct32": ("complex184", 32, "complex184/construct32/native/traces", ""),
    "complex-alias64": ("complex184", 64, "complex184/focused/alias64/native/traces", ""),
    "complex-fill16": ("complex184", 16, "complex184/focused/fill16/native/traces", ""),
    "complex-fill72": ("complex184", 72, "complex184/focused/fill72/native/traces", ""),
    "tracked-leaf-seed6": ("tracked-leaf-seed6", 6, "tracked-leaf-seed6/observations/cases", "native"),
    "tracked-view-seed6": ("tracked-view-seed6", 6, "tracked-view-seed6/observations/cases", "native"),
    "leaf-selfmul16": ("leaf-selfmul16", 16, "leaf-selfmul16/original/cases", "native"),
    "computed-seed6": ("computed-seed6", 6, "computed-seed6/observations/cases", "native"),
    "seed-axes14": ("seed-axes14", 14, "seed-axes14/cases", "native"),
    "legacy-memory2080": ("legacy2130-protocol14", 2080, "legacy2130/runs/memory2080/traces", ""),
    "legacy-fill34": ("legacy2130-protocol14", 34, "legacy2130/runs/fill34/traces", ""),
    "legacy-warning19": ("legacy2130-protocol14", 19, "legacy2130/runs/warning16/cases", None),
    "legacy-protocol14": ("legacy2130-protocol14", 1, "legacy2130/runs/protocol14/trace", None),
    "paired-example": ("paired-client-example", 1, "example-native", None),
    "launcher4": ("launcher-controls", 4, "launcher-controls", None),
}
EXPECTED_SESSIONS = 2457
TRACE_FILES = ("requests.frames.bin", "responses.frames.bin", "frames.jsonl",
               "stderr.bin", "stdout-after-responses.bin", "transport.json")
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def require_fields(value, expected, label):
    require(isinstance(value, dict), label + ": object required")
    for name, wanted in expected.items():
        actual = value.get(name)
        require(type(actual) is type(wanted) and actual == wanted,
                label + ": unexpected " + name)


def unique_object(pairs):
    result = {}
    for name, value in pairs:
        require(name not in result, "duplicate JSON key: " + name)
        result[name] = value
    return result


def parse(raw):
    def invalid_constant(value):
        raise ValueError("non-finite JSON constant: " + value)
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=invalid_constant)


def direct(path):
    path = Path(path).absolute()
    require(".." not in path.parts, "parent traversal is not an accepted input path")
    require(not any(part.is_symlink() for part in (path, *path.parents)),
            "symlink input or output path: " + str(path))
    return path


def read_stable(path):
    path = direct(path)
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
                "single regular file required: " + str(path))
        raw = stream.read()
        after = os.fstat(stream.fileno())
    current = path.lstat()
    require(all(getattr(before, name) == getattr(after, name) == getattr(current, name)
                for name in STAT_FIELDS), "input changed during read: " + str(path))
    return raw, {"path": str(path), **pin(raw),
                 "physical": {name: str(getattr(before, name)) for name in STAT_FIELDS}}


class BaselineReader:
    def __init__(self, root):
        self.root = direct(root)
        require(self.root.is_dir(), "baseline must be the complete output directory")
        self.identities = {}
        self.directory_members = {}

    def path(self, relative):
        path = direct(self.root / relative)
        require(path.is_relative_to(self.root), "baseline reference escapes its output tree")
        return path

    def read(self, relative, expected=None):
        path = self.path(relative)
        raw, identity = read_stable(path)
        if expected is not None:
            require_fields(identity, {name: expected[name] for name in ("bytes", "sha256")},
                           "recorded baseline file " + str(path))
            if "path" in expected:
                require(self.path(expected["path"]) == path, "baseline reference path mismatch")
        key = str(path.relative_to(self.root))
        if key in self.identities:
            require(identity == self.identities[key], "baseline input changed: " + key)
        self.identities[key] = identity
        return raw

    def json(self, relative, expected=None):
        return parse(self.read(relative, expected))

    def identity(self, relative):
        return self.identities[str(self.path(relative).relative_to(self.root))]

    def child_directories(self, relative):
        directory = self.path(relative)
        require(directory.is_dir(), "missing population directory: " + str(directory))
        names = []
        for child in directory.iterdir():
            require(not child.is_symlink(), "symlink population entry: " + str(child))
            if child.is_dir():
                names.append(child.name)
        names.sort()
        key = str(directory.relative_to(self.root))
        if key in self.directory_members:
            require(names == self.directory_members[key], "population membership changed: " + key)
        self.directory_members[key] = names
        return names

    def unchanged(self):
        for relative in list(self.identities):
            self.read(relative)
        for relative in list(self.directory_members):
            self.child_directories(relative)


def frames(raw, magic, minimum=0):
    offset = 0
    while offset < len(raw):
        require(len(raw) - offset >= 16, "truncated frame envelope")
        actual_magic, length = struct.unpack_from("<8sQ", raw, offset)
        require(actual_magic == magic, "unexpected frame envelope magic")
        require(minimum <= length <= MAX_BODY_BYTES, "invalid frame body length")
        end = offset + 16 + length
        require(end <= len(raw), "truncated frame body")
        yield raw[offset:end]
        offset = end


def response_status(frame):
    body = frame[16:]
    require(len(body) >= 32, "incomplete application response")
    magic, version, count, status = struct.unpack_from("<8s3Q", body)
    require(magic == b"HTORSP03" and version == 3, "invalid application response profile")
    if status:
        require(count == 0 and len(body) == 32, "atomic refusal exposed response records")
        return status
    require(count <= (len(body) - 32) // 32, "response record count exceeds its extent")
    offset = 32
    for ordinal in range(count):
        require(len(body) - offset >= 32, "truncated response record " + str(ordinal))
        opcode, error, value, length = struct.unpack_from("<4Q", body, offset)
        offset += 32
        require(error == 0 and length <= len(body) - offset, "invalid response record extent")
        offset += length
    require(offset == len(body), "unconsumed response bytes")
    return 0


def inspect_trace(reader, relative, image):
    raw_files = {name: reader.read(Path(relative) / name) for name in TRACE_FILES}
    transport = parse(raw_files["transport.json"])
    require_fields(transport, {"exit_code": 0, "clean_eof": True, "process_stopped": True,
                               "cleanup_errors": [], "error": None,
                               "automatic_request_retry": False}, "native transport")
    require(type(transport.get("pid")) is int and transport["pid"] > 0, "real native process identity required")
    require_fields(transport["binary_before"], image, "native image before")
    require_fields(transport["binary_after"], image, "native image after")
    for filename, field in (("requests.frames.bin", "requests.frames.bin"),
                            ("responses.frames.bin", "responses.frames.bin"),
                            ("frames.jsonl", "frames.jsonl"), ("stderr.bin", "stderr"),
                            ("stdout-after-responses.bin", "stdout_after_responses")):
        require_fields(transport[field], pin(raw_files[filename]), "native trace " + filename)
    require(raw_files["stderr.bin"] == raw_files["stdout-after-responses.bin"] == b"",
            "native streams must have clean EOF without extra bytes")
    requests = list(frames(raw_files["requests.frames.bin"], b"HTOWNR01"))
    responses = list(frames(raw_files["responses.frames.bin"], b"HTOWNS01", 32))
    events = [parse(line) for line in raw_files["frames.jsonl"].splitlines()]
    require(len(requests) > 0 and len(requests) == len(responses) == len(events),
            "complete nonempty request/response/event population required")
    require_fields(transport, {"attempted_frames": len(requests), "completed_frames": len(requests)},
                   "complete native frame counts")
    statuses = Counter()
    for ordinal, (request, response, event) in enumerate(zip(requests, responses, events), 1):
        status = response_status(response)
        require_fields(event, {"frame": ordinal, "status": status}, "native frame event")
        require("transport_error" not in event, "recorded native transport error")
        require_fields(event["request"], pin(request), "event request identity")
        require_fields(event["response"], pin(response), "event response identity")
        statuses[str(status)] += 1
    counts = {"frames": len(requests), "request_bytes": len(raw_files["requests.frames.bin"]),
              "response_bytes": len(raw_files["responses.frames.bin"]),
              "refused_frames": sum(count for status, count in statuses.items() if status != "0"),
              "response_statuses": dict(sorted(statuses.items()))}
    identity = {name: reader.identity(Path(relative) / name) for name in TRACE_FILES}
    return {"trace": str(relative), "files": identity, "transport": transport, "counts": counts}, requests


def validate_header(report):
    require_fields(report, HEADER_GATES, "complete qualified V24 report")
    require(report.get("expected_products") == V24_PRODUCTS, "fixed V24 image/source product set required")
    phases = report.get("phases")
    require(isinstance(phases, list) and tuple(row.get("name") for row in phases) == PHASE_NAMES,
            "all original 36 phases, once each and in original order, are required")
    for phase in phases:
        require_fields(phase, {"status": "PASS", "exit_code": 0}, "V24 phase " + phase["name"])


def validate_baseline(reader):
    report = reader.json("report.json")
    validate_header(report)
    for name, filename in (("image", "heptatorch"), ("runtime", "runtime.hepta"),
                           ("manifest", "manifest.json"), ("build", "build.json")):
        relative = "native/" + filename
        raw = reader.read(relative, report["products"][name])
        if name in V24_PRODUCTS:
            require(pin(raw) == V24_PRODUCTS[name], "fixed V24 product bytes: " + name)
    build = reader.json("native/build.json")
    require_fields(build, {"status": "PASS_NATIVE_BUILD_ONLY", "units_planned": 42,
                           "objects_reused": False, "all_inputs_unchanged": True, "link_exit": 0,
                           "native_sha256": V24_PRODUCTS["image"]["sha256"],
                           "source_sha256": V24_PRODUCTS["runtime"]["sha256"],
                           "manifest_sha256": V24_PRODUCTS["manifest"]["sha256"],
                           "functions": 3964, "complete_core_bodies_matched": 3964}, "V24 cold build")
    require(len(build["units"]) == 42 and len(build["processes"]) == 43,
            "complete V24 cold-build population required, not source-only validation")
    modules = reader.json("client/client-index.json", CLIENT_INDEX)
    require(len(modules) == 13 and modules.get("_native.py") == NATIVE_MODULE, "fixed original V24 client")
    names = {path.name for path in reader.path("client/heptatorch").glob("*.py")}
    require(names == set(modules), "complete thirteen-module baseline client required")
    for name, expected in modules.items():
        reader.read("client/heptatorch/" + name, expected)
    phase_records = {}
    for phase in report["phases"]:
        name = phase["name"]
        require(set(phase["files"]) == {"request.json", "terminal.json", "supervision.json", "stdout.bin", "stderr.bin"},
                "complete supervised phase artifacts required: " + name)
        for filename, expected in phase["files"].items():
            reader.read(Path("phases") / name / filename, expected)
        terminal = reader.json(Path("phases") / name / "terminal.json")
        require_fields(terminal, {"status": "PASS", "supervisor_status": "PASS", "started": True,
                                  "exit_code": 0, "process_stopped": True, "cleanup_complete": True,
                                  "timed_out": False, "exception": None, "entry_streams_closed": True,
                                  "all_child_stream_descriptors_closed": True}, "terminal " + name)
        request = reader.json(Path("phases") / name / "request.json")
        require_fields(request, {"automatic_retry": False}, "phase request")
        require(isinstance(request.get("argv"), list), "phase argv required")
        require(not any(argument == "--case" or argument.startswith("--case=") for argument in request["argv"]),
                "filtered diagnostic phase cannot qualify the complete baseline")
        phase_records[name] = {"request": request, "files": phase["files"]}
    return report, phase_records


def case_name(value):
    require(isinstance(value, str) and value not in ("", ".", "..")
            and Path(value).name == value and "/" not in value and "\\" not in value,
            "single unambiguous case identifier required")
    return value


def population_paths(reader, population, identifiers):
    phase, count, directory, suffix = POPULATIONS[population]
    identifiers = [case_name(identifier) for identifier in identifiers]
    require(suffix is not None and len(identifiers) == len(set(identifiers)) == count,
            "fixed complete population required: " + population)
    require(reader.child_directories(directory) == sorted(identifiers),
            "actual case directory membership differs: " + population)
    return [(identifier, str(Path(directory) / identifier / suffix)) for identifier in sorted(identifiers)]


def qualified_populations(reader, report, phases):
    qualified = {}
    sources = {}

    def qualification(phase, key, relative, status="PASS", gates=None):
        document = reader.json(relative, report[key])
        require_fields(document, {"status": status, **(gates or {})}, "qualification " + phase)
        request = phases[phase]["request"]["argv"]
        require(request.count("--output") == 1, "one actual phase output required: " + phase)
        require(reader.path(request[request.index("--output") + 1]) == reader.path(relative).parent,
                "qualification must belong to this run's executed phase: " + phase)
        for option, expected in (("--binary", "native/heptatorch"), ("--native", "native")):
            if option in request:
                require(request.count(option) == 1 and reader.path(request[request.index(option) + 1]) == reader.path(expected),
                        "phase was not executed against this V24 image: " + phase)
        if "image" in document:
            require_fields(document["image"], V24_PRODUCTS["image"], "qualified V24 image")
        qualified[phase] = document
        sources[phase] = reader.identity(relative)
        return document

    original = qualification("original32-multiview8", "original32_multiview8", "qualification32-8/qualification.json",
                             gates={"passed32": 32, "lifetime32": 32, "passed8": 8,
                                    "all_wire_equal32": True, "all_wire_equal8": True})
    for phase, key, count in (("regression16", "regression16", 16), ("reduction6", "reduction6", 6),
                              ("self-mul16", "self-mul16", 16), ("tracked-leaf-seed6", "tracked_leaf_seed6", 6),
                              ("tracked-view-seed6", "tracked_view_seed6", 6), ("leaf-selfmul16", "leaf_selfmul16", 16),
                              ("computed-seed6", "computed_seed6", 6), ("seed-axes14", "seed_axes14", 14)):
        qualification(phase, key, phase + "/report.json", gates={"cases": count, "passed": count, "failed": 0})
    transition = qualification("seed-domain-transition", "seed_domain_transition", "seed-domain-transition/report.json",
                               "PASS_DOMAIN_TRANSITION", {"legacy_semantic_passed": 4, "legacy_lifetime_passed": 6,
                               "legacy_wire_replay_passed": 6, "positive_passed": 2})
    complex_report = qualification("complex184", "complex184", "complex184/report.json",
                                  gates={"cases": 184, "passed": 184, "failed": 0,
                                         "lifetime_passed": 184, "wire_replay_passed": 184})
    legacy = qualification("legacy2130-protocol14", "legacy2130_protocol14", "legacy2130/report.json",
                           "PASS_ORIGINAL_2130_AND_14_ON_EXPLICIT_42_UNIT_BINDING",
                           {"original_numerical_cases": 2130, "declared_protocol_cases": 14,
                            "native_sessions": 2134, "numerical_fields": 358756,
                            "all_input_product_bytes_and_nine_fields_unchanged": True})
    launcher = qualification("launcher-controls", "launcher_controls", "launcher-controls/report.json",
                             gates={"cases_passed": 6, "ordinary_native_sessions_passed": 4,
                                    "single_byte_refusals_before_native_start": 2, "original_inputs_unchanged": True})
    example_path = "phases/paired-client-example/stdout.bin"
    require_fields(reader.json(example_path), {"status": "PASS"}, "paired example")
    require(str(reader.path("example-native")) in phases["paired-client-example"]["request"]["argv"],
            "paired example trace must belong to its actual phase")
    sources["paired-client-example"] = reader.identity(example_path)
    listings = {}

    def listed(population, rows, field, source, census=False):
        require(isinstance(rows, list), "explicit population list required: " + population)
        paths = population_paths(reader, population, [row[field] for row in rows])
        evidence = {row[field]: row for row in rows} if census else {}
        listings[population] = [(identifier, path, source, evidence.get(identifier)) for identifier, path in paths]

    native32_path = "qualification32-8/native32/report.json"
    native32 = reader.json(native32_path, original["native32_report"])
    require_fields(native32, {"status": "PASS", "cases": 32, "passed": 32, "failed": 0}, "original32")
    rows_path = "qualification32-8/native32/case-results.jsonl"
    rows = [parse(line) for line in reader.read(rows_path, native32["case_results"]).splitlines()]
    listed("original32", rows, "case_id", reader.identity(rows_path))
    multiview_path = "qualification32-8/multiview8/report.json"
    multiview = reader.json(multiview_path, original["multiview8_report"])
    require_fields(multiview, {"status": "PASS", "cases": 8, "passed": 8}, "multiview8")
    listed("multiview8", multiview["rows"], "id", reader.identity(multiview_path))
    for population in ("regression16", "reduction6", "self-mul16", "tracked-leaf-seed6",
                       "tracked-view-seed6", "leaf-selfmul16", "computed-seed6", "seed-axes14"):
        document = qualified[population]
        require(all(row["status"] == "PASS" and row["wire_replay"] is True
                    and row["lifetime"]["status"] == "PASS" for row in document["results"]),
                "all original qualified case results must pass: " + population)
        listed(population, document["results"], "id", sources[population])
    controls_path = "seed-domain-transition/original-seed6/report.json"
    controls = reader.json(controls_path, report["original_seed6_report"])
    require_fields(controls, {"status": "FAILURES_PRESERVED", "cases": 6, "passed": 4,
                              "failed": 2, "complete_population": True}, "unchanged seed domain controls")
    require(sum(row["status"] == "PASS" for row in controls["results"]) == 4
            and all(row["lifetime"]["status"] == "PASS" and row["wire_replay"] is True
                    for row in controls["results"]), "all six original seed controls retained")
    listed("seed-controls6", controls["results"], "id", reader.identity(controls_path))
    listed("seed-positive2", transition["results"], "id", sources["seed-domain-transition"])
    expected_complex = {"complex_construction_and_refusal32": 32, "complex_alias64": 64,
                        "complex_fill16": 16, "complex_fill_capacity72": 72}
    require(len(complex_report["populations"]) == 4, "complete complex population partition")
    require({row["name"]: row["cases"] for row in complex_report["populations"]} == expected_complex,
            "exact original complex populations required")
    for population in ("complex-construct32", "complex-alias64", "complex-fill16", "complex-fill72"):
        path = str(Path(POPULATIONS[population][2]).parent / "transport-census.json")
        listed(population, reader.json(path), "case_id", reader.identity(path), census=True)
    expected_legacy = {"memory2080": (2080, 2080), "fill34": (34, 34), "warning16": (16, 19), "protocol14": (14, 1)}
    require(len(legacy["groups"]) == 4 and {row["name"]: (row["cases"], row["native_sessions"])
            for row in legacy["groups"]} == expected_legacy, "all original legacy populations required")
    require(all(row["status"] == "PASS" for row in legacy["groups"]), "legacy group qualification failed")
    for group in ("memory2080", "fill34"):
        path = "legacy2130/runs/" + group + "/transport-census.json"
        listed("legacy-" + group, reader.json(path), "case_id", reader.identity(path), census=True)
    warning_path = "legacy2130/assets/warning16/plan.json"
    warnings = reader.json(warning_path)
    identifiers = [case_name(row["id"]) for row in warnings]
    require(len(identifiers) == len(set(identifiers)) == 16, "all sixteen original warning cases")
    directory = POPULATIONS["legacy-warning19"][2]
    require(reader.child_directories(directory) == sorted(identifiers), "complete original warning case directories")
    listing = []
    for row in warnings:
        case_directory = str(Path(directory) / row["id"])
        groups = ["trace-" + str(ordinal) for ordinal in range(len(row["groups"]))]
        require(reader.child_directories(case_directory) == groups, "complete warning native session groups")
        listing.extend((row["id"] + "-" + group, str(Path(case_directory) / group), reader.identity(warning_path), None)
                       for group in groups)
    listings["legacy-warning19"] = listing
    for population, identifier in (("legacy-protocol14", "protocol14"), ("paired-example", "example")):
        phase, count, directory, suffix = POPULATIONS[population]
        listings[population] = [(identifier, directory, sources[phase], None)]
    launcher_paths = {"code": "code-native", "script": "script-native", "observed-positive": "observed-native",
                      "ordinary-python-reexec": "ordinary-native"}
    require(len(launcher["cases"]) == 6 and all(row["status"] == "PASS" for row in launcher["cases"]),
            "all original launcher cases required")
    live = [row for row in launcher["cases"] if row.get("native_started") is True]
    require(len(live) == 4 and {row["name"] for row in live} == set(launcher_paths), "exact four original launcher sessions")
    for row in live:
        require(reader.path(row["transport"]) == reader.path("launcher-controls/" + launcher_paths[row["name"]] + "/transport.json"),
                "original launcher native trace identity")
    listings["launcher4"] = [(name, "launcher-controls/" + path, sources["launcher-controls"], None)
                             for name, path in sorted(launcher_paths.items())]
    require(set(listings) == set(POPULATIONS), "all fixed V24 populations required")
    return listings, sources, legacy


def prepare_population(reader):
    report, phases = validate_baseline(reader)
    listings, sources, legacy = qualified_populations(reader, report, phases)
    sessions = []
    seen = set()
    for population, (phase, count, directory, suffix) in POPULATIONS.items():
        require(len(listings[population]) == count, "incomplete native session population: " + population)
        for identifier, relative, listing, census in listings[population]:
            require(relative not in seen, "duplicate original session in replay population")
            seen.add(relative)
            trace, requests = inspect_trace(reader, relative, V24_PRODUCTS["image"])
            if census is not None:
                protocol = census.get("protocol", census)
                require_fields(protocol, {"frames": trace["counts"]["frames"]}, "original transport census")
                for name, filename in (("requests", "requests.frames.bin"), ("responses", "responses.frames.bin"),
                                       ("transport", "transport.json")):
                    require_fields(trace["files"][filename], {field: protocol[name][field] for field in ("bytes", "sha256")},
                                   "original census file " + filename)
            sessions.append({"id": population + "/" + case_name(identifier), "population": population,
                             "phase": phase, "qualification": sources[phase], "listing": listing, **trace})
    require(len(sessions) == EXPECTED_SESSIONS, "all 2457 original V24 native sessions are required")
    for group in legacy["groups"]:
        population = {"warning16": "legacy-warning19", "protocol14": "legacy-protocol14"}.get(group["name"], "legacy-" + group["name"])
        require(sum(row["counts"]["frames"] for row in sessions if row["population"] == population) == group["frames"],
                "complete legacy frame count differs: " + population)
    return {"schema": SCHEMA + ".population", "baseline_report": reader.identity("report.json"),
            "baseline_products": report["products"], "client_index": reader.identity("client/client-index.json"),
            "native_module": reader.identity("client/heptatorch/_native.py"),
            "phase_records": phases, "population_counts": {name: spec[1] for name, spec in POPULATIONS.items()},
            "sessions": sessions, "session_count": len(sessions),
            "excluded": ["restored reference evidence", "saved replay sessions", "compiler/linker processes",
                         "supervisor controls", "two launcher refusals before native startup"],
            "whole_pytorch_complete": False}


def write_json(path, value, replace=False):
    path = Path(path)
    temporary = path.with_name(path.name + ".tmp") if replace else path
    with temporary.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    if replace:
        os.replace(temporary, path)


def load_native(reader):
    relative = "client/heptatorch/_native.py"
    raw = reader.read(relative, NATIVE_MODULE)
    name = "_heptatorch_v24_original_replay_native"
    require(name not in sys.modules, "original transport module name already imported")
    spec = importlib.util.spec_from_file_location(name, reader.path(relative))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(reader.path(relative)), "exec"), module.__dict__)
    return module


def byte_comparison(expected, actual):
    equal = expected == actual
    first = None
    if not equal:
        first = next((index for index, (left, right) in enumerate(zip(expected, actual)) if left != right),
                     min(len(expected), len(actual)))
    return {"equal": equal, "expected": pin(expected), "actual": pin(actual), "first_different_byte": first}


def error_record(error):
    return {"type": type(error).__name__, "message": str(error)}


def replay_session(reader, source, binary, image, output, native, timeout):
    directory = output / "sessions" / source["id"]
    directory.mkdir(parents=True, exist_ok=False)
    result = {"id": source["id"], "population": source["population"], "status": "FAIL",
              "source": source, "actual_native_trace": str(directory / "native"),
              "native_started": False, "submitted_frames": 0, "errors": [],
              "whole_pytorch_complete": False}
    session = None
    interrupt = None
    try:
        current, requests = inspect_trace(reader, source["trace"], V24_PRODUCTS["image"])
        require(current["files"] == source["files"] and current["counts"] == source["counts"],
                "selected baseline session changed after population qualification")
        session = native.NativeSession(binary, expected_sha256=image["sha256"],
                                       trace_directory=directory / "native", timeout=timeout)
        result["native_started"] = True
        for request in requests:
            result["submitted_frames"] += 1
            try:
                session.exchange(request[16:])
            except native.NativeError:
                pass
    except BaseException as error:
        result["errors"].append(error_record(error))
        if isinstance(error, (KeyboardInterrupt, SystemExit)):
            interrupt = error
    finally:
        if session is not None:
            try:
                session.close()
            except BaseException as error:
                result["errors"].append(error_record(error))
                if isinstance(error, (KeyboardInterrupt, SystemExit)):
                    interrupt = error
        try:
            actual_reader = BaselineReader(directory)
            actual, unused_requests = inspect_trace(actual_reader, "native", image)
            result["actual"] = actual
            for filename in ("requests.frames.bin", "responses.frames.bin"):
                expected = reader.read(Path(source["trace"]) / filename, source["files"][filename])
                observed = actual_reader.read(Path("native") / filename)
                result[filename] = byte_comparison(expected, observed)
                require(result[filename]["equal"], "whole native wire differs: " + filename)
            require(actual["counts"] == source["counts"], "all original frame counts and refusal statuses must match")
            if not result["errors"]:
                result["status"] = "PASS"
        except Exception as error:
            result["errors"].append(error_record(error))
        transport_path = directory / "native/transport.json"
        if transport_path.is_file():
            try:
                result["actual_transport"] = parse(read_stable(transport_path)[0])
            except Exception as error:
                result["errors"].append(error_record(error))
                result["status"] = "FAIL"
        write_json(directory / "result.json", result)
    if interrupt is not None:
        raise interrupt
    return result


def aggregate(results, population):
    counts = {"expected_sessions": EXPECTED_SESSIONS, "qualified_source_sessions": len(population),
              "attempted_sessions": len(results), "native_started_sessions": sum(row["native_started"] for row in results),
              "passed_sessions": sum(row["status"] == "PASS" for row in results),
              "failed_sessions": sum(row["status"] != "PASS" for row in results),
              "not_run_sessions": EXPECTED_SESSIONS - len(results)}
    for name in ("frames", "request_bytes", "response_bytes", "refused_frames"):
        counts["expected_" + name] = sum(row["counts"][name] for row in population)
        counts["validated_actual_" + name] = sum(row.get("actual", {}).get("counts", {}).get(name, 0) for row in results)
    counts["submitted_frames"] = sum(row["submitted_frames"] for row in results)
    counts["native_completed_frames"] = sum(row.get("actual_transport", {}).get("completed_frames", 0) for row in results)
    counts["clean_exit_eof_sessions"] = sum(row.get("actual_transport", {}).get("exit_code") == 0
                                           and row.get("actual_transport", {}).get("clean_eof") is True
                                           for row in results)
    counts["complete_population"] = len(population) == len(results) == EXPECTED_SESSIONS
    return counts


def run(args):
    baseline, binary, output = direct(args.baseline), direct(args.binary), direct(args.output)
    require(not output.is_relative_to(baseline) and not baseline.is_relative_to(output), "output must not overlap the baseline")
    require(not output.exists() and output.parent.is_dir(), "absent output with existing parent required")
    require(math.isfinite(args.timeout) and args.timeout > 0, "finite positive request timeout required")
    require(len(args.expected_image_sha256) == 64 and all(character in "0123456789abcdef" for character in args.expected_image_sha256),
            "explicit lowercase candidate image SHA256 required")
    output.mkdir(mode=0o700)
    report = {"schema": SCHEMA, "status": "RUNNING", "baseline": str(baseline), "binary": str(binary),
              "expected_candidate_image_sha256": args.expected_image_sha256, "whole_pytorch_complete": False,
              "whole_pytorch_rewrite_complete": False, "independent_mathematical_oracle": False,
              "qualification": "Exact native-wire regression/replay against previously qualified V24; not an independent mathematical oracle.",
              "automatic_request_retry": False, "results": []}
    results, population = [], []
    reader = None
    code = 2
    write_json(output / "report.json", report)
    try:
        reader = BaselineReader(baseline)
        manifest = prepare_population(reader)
        population = manifest["sessions"]
        raw, image_identity = read_stable(binary)
        image = pin(raw)
        require(image["sha256"] == args.expected_image_sha256, "candidate image does not match explicit SHA256")
        report["candidate_image"] = image_identity
        report["baseline_report"] = manifest["baseline_report"]
        write_json(output / "population.json", manifest)
        write_json(output / "inputs-before.json", reader.identities)
        native = load_native(reader)
        for source in population:
            result = replay_session(reader, source, binary, image, output, native, args.timeout)
            results.append(result)
            report["results"].append({"id": result["id"], "status": result["status"],
                                       "result": "sessions/" + result["id"] + "/result.json"})
            print(json.dumps({"session": result["id"], "status": result["status"],
                              "completed_sessions": len(results), "expected_sessions": EXPECTED_SESSIONS}), flush=True)
        reader.unchanged()
        require(read_stable(binary)[1] == image_identity, "candidate image changed during complete replay")
        report["all_selected_baseline_inputs_unchanged"] = True
        report["candidate_image_unchanged"] = True
        report["population_counts"] = {name: {"expected": spec[1],
            "attempted": sum(row["population"] == name for row in results),
            "passed": sum(row["population"] == name and row["status"] == "PASS" for row in results)}
            for name, spec in POPULATIONS.items()}
        counts = aggregate(results, population)
        if counts["complete_population"] and counts["passed_sessions"] == EXPECTED_SESSIONS:
            report["status"], code = "PASS", 0
        else:
            report["status"] = "FAILURES_PRESERVED"
    except BaseException as error:
        report["status"] = "FAILURES_PRESERVED"
        report["error"] = error_record(error)
        if isinstance(error, KeyboardInterrupt):
            code = 130
    finally:
        report["counts"] = aggregate(results, population)
        if reader is not None:
            write_json(output / "inputs-observed.json", reader.identities)
        write_json(output / "report.json", report, replace=True)
    print(json.dumps({"status": report["status"], **report["counts"]}), flush=True)
    return code


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-image-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--timeout", type=float, default=120.0)
    args = parser.parse_args(argv)
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
            "use unoptimized python3 -I -S -B")
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
