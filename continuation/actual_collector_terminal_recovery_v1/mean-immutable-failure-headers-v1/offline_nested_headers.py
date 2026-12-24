#!/usr/bin/env python3
"""Offline inspection of one already captured failure artifact; no network or native execution."""
import argparse
import ast
import binascii
import copy
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types
import zipfile

PREFIX = "continuation/actual_collector_terminal_recovery_v1/mean-immutable-failure-headers-v1/"
OUTER = {"bytes": 3972427, "sha256": "d55c4357d2605e53b86fd118a7d96c8ac149c1542d936a5ba269ea4133b05afc"}
INNER = {"bytes": 3887557, "sha256": "5d3c77492a27c35ec11c8b2295035ce6ef64ade3ad5f3f1f740c033fe0f51fbe"}
NESTED_MEMBER = "capture/archive-download.zip"
ORIGINAL_READER = {"blob_sha": "246f063b110fb0f57b36bd426fcd4990235dd585", "bytes": 51881, "sha256": "c1a8beb97dbc99daa83669dcb41bb7bffdd0d09434bd434e516e4959a7715a5c"}
ORIGINAL_CONTROLS = {"blob_sha": "d9d11d742370f9b17f38cebab0c7c9aad3c93b2c", "bytes": 30533, "sha256": "0a6a393994c1bd1fa46e919f55aa135cb1c63e7d33b260faa44bba1f4091f4e6"}
SOURCE_KEYS = {"original_reader", "original_controls", "original_request", "prior_input",
               "prior_program", "prior_workflow", "diagnostic_reader", "offline_entry",
               "diagnostic_controls", "patch", "metadata"}
FIELDS = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
BLOCKED_EVENTS = {"socket.connect", "socket.connect_ex", "socket.getaddrinfo", "socket.sendto",
                  "urllib.Request", "http.client.connect", "subprocess.Popen", "os.system",
                  "os.posix_spawn", "os.exec"}

class DiagnosticError(Exception):
    pass

def need(condition, code):
    if not condition:
        raise DiagnosticError(code)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")

def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "DUPLICATE_JSON_KEY")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(DiagnosticError("NONFINITE_JSON")))

def offline_guard():
    need(not any(key in os.environ for key in
                 ("HEPTA_IMMUTABLE_PART_TOKEN", "GITHUB_TOKEN", "GH_TOKEN", "HEPTA_NESTED_ARTIFACT_TOKEN")),
         "OFFLINE_PROCESS_HAS_NO_NETWORK_TOKEN")
    state = {"blocked_events": [], "network_dispatches": 0, "subprocess_dispatches": 0}
    def audit(event, arguments):
        if event in BLOCKED_EVENTS:
            state["blocked_events"].append(event)
            raise DiagnosticError("OFFLINE_NETWORK_OR_SUBPROCESS_FORBIDDEN")
    sys.addaudithook(audit)
    return state

def whole(path, limit):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "ORDINARY_CANONICAL_INPUT")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and 0 <= before.st_size <= limit,
         "BOUNDED_SINGLE_LINK_REGULAR_INPUT")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw, eof = stream.read(limit + 1), stream.read(1)
        finished = os.fstat(stream.fileno())
    after = path.lstat()
    facts = [tuple(getattr(x, field) for field in FIELDS) for x in (before, opened, finished, after)]
    need(eof == b"" and len(raw) == before.st_size and all(x == facts[0] for x in facts),
         "WHOLE_EOF_AND_UNCHANGED_INPUT")
    return raw, dict(identity=identity(raw), physical=dict(zip(FIELDS, facts[0])), complete_EOF=True)

def write(path, raw):
    path = Path(path)
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "COMPLETE_OUTPUT_WRITE")
        stream.flush()
        os.fsync(stream.fileno())
    checked, fact = whole(path, max(len(raw), 1))
    need(checked == raw, "COMPLETE_OUTPUT_READBACK")
    return fact

def pin_path(root, pin):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"},
         "CLOSED_SOURCE_PIN")
    name = pin["path"]
    need(type(name) is str and name and not PurePosixPath(name).is_absolute()
         and str(PurePosixPath(name)) == name and all(x not in ("", ".", "..") for x in name.split("/")),
         "SAFE_PIN_PATH")
    return root / name

def load_package(repository, input_path, input_sha256):
    root = Path(repository).absolute()
    need(root.resolve(strict=True) == root == Path.cwd()
         == Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True), "ACTUAL_REPOSITORY_CWD")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "CPYTHON312_ISOLATED_SOURCE")
    request = Path(input_path).absolute()
    need(request == root / PREFIX / "package-input.json", "FIXED_PACKAGE_INPUT_PATH")
    raw, fact = whole(request, 1 << 20)
    need(identity(raw)["sha256"] == input_sha256, "FIXED_PACKAGE_INPUT_DIGEST")
    value = decode(raw)
    need(set(value) == {"schema", "sources", "outer_artifact", "inner_archive",
                        "nested_member", "qualification"}
         and value["schema"] == "heptatorch.mean-failure-nested-diagnostic.input.v1"
         and set(value["sources"]) == SOURCE_KEYS
         and value["inner_archive"] == INNER and value["nested_member"] == NESTED_MEMBER
         and value["qualification"] is False, "CLOSED_DIAGNOSTIC_PACKAGE")
    artifact = value["outer_artifact"]
    need(artifact == dict(id=17746913177, name="mean-comparison-ten-immutable-parts-51529793522-1",
         run_id=51529793522, job_id=159253152104,
         head="febc09c56e84531f617edd3a8009993a46a9cda8", run_attempt=1, **OUTER),
         "EXACT_NEW_FAILURE_ARTIFACT")
    bodies, facts = {}, {}
    for role, pin in value["sources"].items():
        body, actual = whole(pin_path(root, pin), max(pin["bytes"], 1))
        need(identity(body) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
             "COMPLETE_FIXED_SOURCE_IDENTITY")
        bodies[role], facts[role] = body, actual
    need(identity(bodies["original_reader"]) == ORIGINAL_READER
         and identity(bodies["original_controls"]) == ORIGINAL_CONTROLS,
         "UNCHANGED_ORIGINAL_READER_AND_ALL32_CONTROLS")
    metadata = decode(bodies["metadata"])
    observed, job, run = metadata["artifact"], metadata["job"], metadata["run"]
    need(metadata["head"] == artifact["head"]
         and observed["id"] == artifact["id"] and observed["name"] == artifact["name"]
         and observed["size_in_bytes"] == OUTER["bytes"]
         and observed["digest"] == "sha256:" + OUTER["sha256"] and observed["expired"] is False
         and observed["workflow_run"]["id"] == artifact["run_id"]
         and observed["workflow_run"]["head_sha"] == artifact["head"]
         and run["id"] == job["run_id"] == artifact["run_id"]
         and job["id"] == artifact["job_id"] and run["head_sha"] == job["head_sha"] == artifact["head"]
         and run["run_attempt"] == job["run_attempt"] == artifact["run_attempt"]
         and run["status"] == job["status"] == "completed"
         and run["conclusion"] == job["conclusion"] == "failure",
         "FIXED_NEW_ARTIFACT_RUN_JOB_HEAD_AND_FAILED_SOURCE_OWNERSHIP")
    return root, value, bodies, dict(request=fact, sources=facts)

def load_module(root, pin, raw, name):
    need(identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
         "COMPLETE_MODULE_IDENTITY")
    module = types.ModuleType(name)
    module.__file__ = str(pin_path(root, pin))
    sys.modules[name] = module
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def verify_patch(value, bodies):
    proof = decode(bodies["patch"])
    before = bodies["original_reader"].decode("utf-8", "strict")
    after = bodies["diagnostic_reader"].decode("utf-8", "strict")
    need(proof["before"] == value["sources"]["original_reader"]
         and proof["after"] == value["sources"]["diagnostic_reader"], "PATCH_BEFORE_AFTER_PINS")
    forward = before
    for row in proof["replacements"]:
        need(forward.count(row["before"]) == 1, "UNIQUE_FORWARD_CONTEXT")
        forward = forward.replace(row["before"], row["after"], 1)
    backward = after
    for row in reversed(proof["replacements"]):
        need(backward.count(row["after"]) == 1, "UNIQUE_REVERSE_CONTEXT")
        backward = backward.replace(row["after"], row["before"], 1)
    need(forward == after and backward == before, "FULL_FORWARD_AND_REVERSE_BYTES")
    for text in proof["unchanged_exact_expressions"]:
        need(before.count(text) == after.count(text) == 1, "UNCHANGED_ORIGINAL_GUARD_EXPRESSION")
    need(next(x for x in before.splitlines() if x.startswith("FIXED_CONTRACT = "))
         == next(x for x in after.splitlines() if x.startswith("FIXED_CONTRACT = ")),
         "UNCHANGED_ALL_ORIGINAL_CONTRACT_LIMITS_NAMES_AND_POLICIES")
    def original_guards(source):
        tree = ast.parse(source)
        nodes = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
                 and isinstance(node.func, ast.Name) and node.func.id == "need"]
        nodes.sort(key=lambda node: (node.lineno, node.col_offset))
        return [ast.dump(node, annotate_fields=True, include_attributes=False) for node in nodes]
    old_guards, new_guards = original_guards(before), original_guards(after)
    need(old_guards == new_guards and len(old_guards) > 0,
         "ALL_ORIGINAL_NEED_GUARD_AST_CALLS_EXACT_AND_ORDERED")
    return dict(before=identity(bodies["original_reader"]), after=identity(bodies["diagnostic_reader"]),
                full_forward_equal=True, full_reverse_equal=True,
                unchanged_guard_expressions=len(proof["unchanged_exact_expressions"]),
                unchanged_original_need_guard_count=len(old_guards),
                original32_controls_identity=identity(bodies["original_controls"]))

def read_nested(raw, expected_outer, expected_inner, exact_member):
    need(type(raw) is bytes and len(raw) == expected_outer["bytes"]
         and identity(raw)["sha256"] == expected_outer["sha256"], "EXACT_OUTER_ARCHIVE_IDENTITY")
    rows, seen, selected = [], set(), []
    try:
        with zipfile.ZipFile(io.BytesIO(raw), "r") as archive:
            infos = archive.infolist()
            # Each central-directory file header occupies at least46 original bytes.
            # This is derived from the fixed whole archive size, not an observed-count guess.
            need(0 < len(infos) <= len(raw) // 46, "OUTER_DIRECTORY_BYTE_DERIVED_COUNT_BOUND")
            for item in infos:
                name = item.orig_filename
                need(type(name) is str and name and name == item.filename
                     and "\0" not in name and "\\" not in name
                     and not any(ord(c) < 32 for c in name), "OUTER_HEADER_NAME")
                canonical = name[:-1] if name.endswith("/") else name
                path = PurePosixPath(canonical)
                need(canonical and not path.is_absolute() and str(path) == canonical
                     and all(x not in ("", ".", "..") for x in path.parts)
                     and ":" not in path.parts[0], "OUTER_HEADER_PATH")
                need(canonical not in seen, "OUTER_DUPLICATE_PATH")
                seen.add(canonical)
                mode = (item.external_attr >> 16) & 0xffff
                kind = stat.S_IFMT(mode)
                need(kind in (0, stat.S_IFREG, stat.S_IFDIR)
                     and (kind != stat.S_IFDIR or item.is_dir())
                     and (kind != stat.S_IFREG or not item.is_dir()), "OUTER_HEADER_REGULAR_OR_DIRECTORY")
                need(not item.flag_bits & 1, "OUTER_ENCRYPTED_HEADER")
                need(type(item.file_size) is int and item.file_size >= 0
                     and 0 <= item.compress_size <= len(raw)
                     and 0 <= item.header_offset < len(raw), "OUTER_HEADER_PHYSICAL_BOUNDS")
                rows.append(dict(name=name, bytes=item.file_size, compressed_bytes=item.compress_size,
                    compression=item.compress_type, CRC32=item.CRC, mode=mode,
                    flags=item.flag_bits, header_offset=item.header_offset,
                    body_read=name == exact_member))
                if name == exact_member:
                    need(not item.is_dir(), "NESTED_TARGET_REGULAR")
                    selected.append(item)
            need(len(selected) == 1, "ONE_EXACT_RETAINED_NESTED_MEMBER")
            item = selected[0]
            need(item.file_size == expected_inner["bytes"]
                 and item.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED),
                 "NESTED_EXACT_SIZE_AND_SUPPORTED_COMPRESSION")
            with archive.open(item, "r") as stream:
                nested, eof = stream.read(expected_inner["bytes"] + 1), stream.read(1)
            need(eof == b"" and len(nested) == item.file_size == expected_inner["bytes"],
                 "NESTED_COMPLETE_EXACT_EOF")
            need((binascii.crc32(nested) & 0xffffffff) == item.CRC, "NESTED_CRC")
            need(identity(nested)["sha256"] == expected_inner["sha256"], "NESTED_COMPLETE_SHA256")
    except DiagnosticError:
        raise
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError, EOFError):
        raise DiagnosticError("OUTER_SELECTED_READ_OR_CRC_FAILED") from None
    return nested, dict(outer_identity=identity(raw), complete_central_directory_headers=rows,
        central_directory_entry_count=len(rows), count_bound=len(raw) // 46,
        count_bound_basis="minimum46B-central-directory-file-header",
        exact_selected_member=exact_member, nested_identity=identity(nested),
        selected_complete_EOF=True, selected_CRC_verified=True,
        other_member_bodies_read=0, other_member_body_CRCS_verified=False)

def fresh_output(path, root):
    target = Path(path).absolute()
    runner = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    need(runner in target.parents and target.resolve(strict=False) == target and not target.exists()
         and root not in target.parents, "FRESH_OFFLINE_OUTPUT_IN_RUNNER_TEMP")
    target.mkdir(parents=True, exist_ok=False)
    return target

def inspect(args):
    guard = offline_guard()
    root, value, bodies, source_facts = load_package(args.repository, args.input, args.input_sha256)
    need(root / value["sources"]["offline_entry"]["path"] == Path(__file__).resolve(strict=True),
         "ACTUAL_FIXED_OFFLINE_ENTRY")
    output = fresh_output(args.output, root)
    report = dict(schema="heptatorch.mean-new-failure-nested-diagnostic.report.v1",
        status="ENTERED_OFFLINE_DIAGNOSTIC", source_facts=source_facts,
        artifact=value["outer_artifact"], nested_expected=INNER,
        original_reader_result="FAIL_CLOSED_ORIGINALS_OR_IMMUTABLE_PART_TRANSPORT",
        original_run_reclassified=False, actual_native=False, qualification=False,
        artifact_downloads=0, original_session_reopened=False, old_logs_requested=False,
        network_guard=guard, failure=None)
    code = 1
    try:
        report["patch"] = verify_patch(value, bodies)
        core = load_module(root, value["sources"]["diagnostic_reader"], bodies["diagnostic_reader"],
                           "fixed_mean_parts_diagnostic_core")
        outer, report["outer_file"] = whole(Path(args.outer_archive), OUTER["bytes"])
        nested, report["outer_inspection"] = read_nested(outer, OUTER, INNER, NESTED_MEMBER)
        report["nested_file"] = write(output / "retained-archive-download.zip", nested)
        diagnostic = {}
        report["complete_original_zip_diagnostics"] = diagnostic
        observed = None
        try:
            core.unpack_bundle(nested, INNER, core.FIXED_CONTRACT["targets"], diagnostics=diagnostic)
        except core.ReaderError as error:
            observed = dict(type="ReaderError", code=str(error))
        report["observed_original_reader_refusal"] = observed
        need(observed == dict(type="ReaderError", code="ZIP_EXACT_TARGET_SIZE_OR_COMPRESSION"),
             "EXACT_RECORDED_ORIGINAL_REFUSAL_REPRODUCED")
        current = diagnostic["current_target"]
        need(len(diagnostic["complete_central_directory_headers"]) == 10
             and diagnostic["failure"]["code"] == observed["code"]
             and current["size_or_compression_guard"]["state"] == "failed-original-guard"
             and current["total_guard"]["state"] == "not-reached-for-current-target",
             "COMPLETE_FAILED_TARGET_AND_UNEXECUTED_CURRENT_TOTAL_GUARD")
        need(guard["blocked_events"] == [], "NO_NETWORK_OR_SUBPROCESS_ATTEMPTS")
        unused_root, unused_value, unchanged, after = load_package(args.repository, args.input, args.input_sha256)
        need(unchanged == bodies and after == source_facts, "ALL_FIXED_SOURCES_PHYSICALLY_UNCHANGED")
        outer_again, outer_after = whole(Path(args.outer_archive), OUTER["bytes"])
        need(outer_again == outer and outer_after == report["outer_file"], "OUTER_ARCHIVE_UNCHANGED")
        nested_again, unused_fact = whole(output / "retained-archive-download.zip", INNER["bytes"])
        need(nested_again == nested, "RETAINED_NESTED_BYTES_UNCHANGED")
        report["status"] = "PASS_DIAGNOSTIC_OF_RETAINED_ORIGINAL_REFUSAL"
        report["source_facts_after"] = after
        code = 0
    except BaseException as error:
        report["status"] = "FAIL_CLOSED_OFFLINE_DIAGNOSTIC"
        report["failure"] = dict(type=type(error).__name__,
            code=str(error) if isinstance(error, DiagnosticError) else "UNEXPECTED_OFFLINE_FAILURE")
    report_raw = encode(report)
    write(output / "diagnostic-report.json", report_raw)
    print(json.dumps(dict(status=report["status"], report_identity=identity(report_raw),
        observed_original_reader_refusal=report.get("observed_original_reader_refusal"),
        failure=report["failure"], actual_native=False, qualification=False,
        original_run_reclassified=False), sort_keys=True), flush=True)
    return code

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--outer-archive", required=True)
    parser.add_argument("--output", required=True)
    return inspect(parser.parse_args())

if __name__ == "__main__":
    raise SystemExit(main())
