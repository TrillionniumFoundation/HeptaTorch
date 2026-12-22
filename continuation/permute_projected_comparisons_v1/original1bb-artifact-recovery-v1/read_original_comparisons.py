#!/usr/bin/env python3
"""Recover the exact original1bb optimizer cases and all54 permute comparisons; never rerun them."""
import argparse
import ast
import base64
import gc
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import time
import traceback
import types
import urllib.error
import urllib.parse
import urllib.request
import zipfile

MARKER = "HEPTATORCH_ORIGINAL_1BB_DIFFERENCE_ARTIFACT_V1 "
PART_BYTES = 32768
MAX_METADATA = 4 << 20
MAX_MEMBER = 64 << 20
MAX_SELECTED_TOTAL = 6 << 30
MAX_LARGE_MEMBER = 2 << 30
MAX_PERMUTE_CONSOLE = 128 << 20
MAX_ENTRIES = 200000
MAX_ARCHIVE = 16 << 30
MAX_CONSOLE_FILE = 8 << 20
MAX_CONSOLE_TOTAL = 24 << 20
CONSOLE_BYTES = 0


def need(ok, label):
    if not ok:
        raise AssertionError("original public failure artifact: " + label)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def nonfinite(value):
        raise ValueError("non-finite JSON constant: " + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=nonfinite)


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")


def emit(role, raw, member=None):
    global CONSOLE_BYTES
    need(len(raw) <= MAX_CONSOLE_FILE and CONSOLE_BYTES + len(raw) <= MAX_CONSOLE_TOTAL,
         "complete console transport byte budget; no partial file")
    CONSOLE_BYTES += len(raw)
    whole = identity(raw)
    count = max(1, (len(raw) + PART_BYTES - 1) // PART_BYTES)
    def line(value):
        print(MARKER + json.dumps(value, sort_keys=True, separators=(",", ":"),
                                 ensure_ascii=True, allow_nan=False), flush=True)
    line(dict(event="BEGIN", role=role, original_member=member, identity=whole,
              part_count=count, part_bytes_bound=PART_BYTES))
    for ordinal in range(count):
        offset = ordinal * PART_BYTES
        piece = raw[offset:offset + PART_BYTES]
        line(dict(event="PART", role=role, ordinal=ordinal, offset_bytes=offset,
                  identity=identity(piece), base64=base64.b64encode(piece).decode("ascii")))
    line(dict(event="END", role=role, original_member=member, identity=whole,
              part_count=count, complete_bytes=len(raw)))


def save(output, relative, raw):
    parts = PurePosixPath(relative).parts
    need(parts and not relative.startswith("/") and "\\" not in relative
         and all(part not in ("", ".", "..") for part in parts)
         and "/".join(parts) == relative, "fixed output relative path")
    destination = output.joinpath(*parts)
    destination.parent.mkdir(parents=True, exist_ok=True)
    need(destination.parent.resolve(strict=True) == destination.parent,
         "no output parent symlink")
    with destination.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(destination.read_bytes() == raw, "complete saved file readback")
    return dict(path=relative, identity=identity(raw))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        return None


def api_read(opener, path, token):
    need(path.startswith("/repos/TrillionniumFoundation/HeptaTorch/actions/"),
         "one fixed repository Actions API")
    request = urllib.request.Request("https://api.github.com" + path,
        headers={"Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28",
                 "Authorization": "Bearer " + token,
                 "User-Agent": "HeptaTorch-original-artifact-diagnostic"})
    try:
        with opener.open(request, timeout=60) as response:
            need(response.status == 200, "Actions metadata HTTP200")
            raw = response.read(MAX_METADATA + 1)
    except (urllib.error.URLError, OSError) as error:
        raise RuntimeError("Actions metadata transport: " + type(error).__name__) from None
    need(len(raw) <= MAX_METADATA, "complete bounded Actions metadata")
    return raw, decode(raw)


def artifact_location(opener, path, token):
    request = urllib.request.Request("https://api.github.com" + path,
        headers={"Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28",
                 "Authorization": "Bearer " + token,
                 "User-Agent": "HeptaTorch-original-artifact-diagnostic"})
    try:
        response = opener.open(request, timeout=60)
    except urllib.error.HTTPError as error:
        need(error.code in (301, 302, 303, 307, 308), "artifact download redirect")
        location = error.headers.get("Location")
        error.close()
    except (urllib.error.URLError, OSError) as error:
        raise RuntimeError("Artifact redirect transport: " + type(error).__name__) from None
    else:
        response.close()
        raise AssertionError("original artifact API did not redirect")
    need(type(location) is str, "artifact redirect has one URL")
    parsed = urllib.parse.urlsplit(location)
    host = parsed.hostname or ""
    need(parsed.scheme == "https" and parsed.port in (None, 443)
         and parsed.username is None and parsed.password is None
         and (host.endswith(".blob.core.windows.net")
              or host.endswith(".actions.githubusercontent.com")
              or host.endswith(".githubusercontent.com")
              or host.endswith(".amazonaws.com")),
         "HTTPS GitHub artifact storage host")
    return location


def download_archive(location, destination, expected):
    need(type(expected["bytes"]) is int and 0 < expected["bytes"] <= MAX_ARCHIVE,
         "exact original ZIP size in bounded disk budget")
    need(shutil.disk_usage(destination.parent).free > expected["bytes"] + (256 << 20),
         "enough disk for one original ZIP and bounded selected files")
    # This request intentionally carries no GitHub Authorization header.
    request = urllib.request.Request(location,
        headers={"Accept-Encoding": "identity",
                 "User-Agent": "HeptaTorch-original-artifact-diagnostic"})
    opener = urllib.request.build_opener(NoRedirect())
    sha256 = hashlib.sha256()
    git = hashlib.sha1(b"blob " + str(expected["bytes"]).encode("ascii") + b"\0")
    count = 0
    deadline = time.monotonic() + 2400
    try:
        with opener.open(request, timeout=60) as response, destination.open("xb") as stream:
            need(response.status == 200
                 and response.headers.get("Content-Encoding", "identity") == "identity",
                 "whole unencoded ZIP response")
            declared = response.headers.get("Content-Length")
            need(declared is None or int(declared) == expected["bytes"],
                 "original ZIP declared content length")
            while True:
                need(time.monotonic() < deadline, "bounded original ZIP download deadline")
                block = response.read(1 << 20)
                if not block:
                    break
                count += len(block)
                need(count <= expected["bytes"], "no ZIP bytes beyond original exact size")
                stream.write(block)
                sha256.update(block)
                git.update(block)
            stream.flush()
            os.fsync(stream.fileno())
    except (urllib.error.URLError, OSError) as error:
        raise RuntimeError("Artifact ZIP transport: " + type(error).__name__) from None
    result = dict(bytes=count, sha256=sha256.hexdigest(), blob_sha=git.hexdigest())
    need(count == expected["bytes"] and result["sha256"] == expected["sha256"],
         "complete original ZIP size and full SHA256")
    need(destination.stat().st_size == count, "whole original ZIP disk size")
    return result


def selected_member(archive, name, output, role, report, emit_complete=True):
    need(type(name) is str and "\0" not in name and "\\" not in name,
         "plain original ZIP member name")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.parts
         and "/".join(path.parts) == name
         and all(part not in ("", ".", "..") for part in path.parts),
         "canonical original ZIP member path")
    matches = [entry for entry in archive.infolist() if entry.filename == name]
    need(len(matches) == 1, "one exact original member " + role)
    entry = matches[0]
    mode = entry.external_attr >> 16
    need(not entry.is_dir() and stat.S_IFMT(mode) in (0, stat.S_IFREG)
         and not entry.flag_bits & 1
         and entry.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
         and type(entry.file_size) is int and 0 <= entry.file_size <= MAX_MEMBER
         and 0 <= entry.compress_size <= MAX_MEMBER,
         "bounded unencrypted regular original member " + role)
    need(report["selected_bytes"] + entry.file_size <= MAX_SELECTED_TOTAL,
         "complete selected-member byte budget")
    with archive.open(entry, "r") as stream:
        raw = stream.read(MAX_MEMBER + 1)
        need(stream.read(1) == b"", "complete member EOF")
    need(len(raw) == entry.file_size, "complete original member size")
    # ZipFile verifies the selected member CRC while consuming its complete bytes.
    fact = save(output, "members/" + role, raw)
    row = dict(role=role, original_member=name, complete_file=fact,
               ZIP_CRC32=entry.CRC, compressed_bytes=entry.compress_size,
               selected_member_CRC_verified=True)
    report["members"].append(row)
    report["selected_bytes"] += len(raw)
    if emit_complete:
        emit(role, raw, name)
    return raw, fact["identity"]


def bind_identity(actual, expected, label):
    need(type(expected) is dict, label + " expected identity object")
    need(all(type(expected.get(key)) is type(actual[key])
             and expected[key] == actual[key]
             for key in ("bytes", "sha256", "blob_sha")), label)


def read_source(root, pin):
    relative = pin["path"]
    parts = PurePosixPath(relative).parts
    need(parts and not relative.startswith("/") and "\\" not in relative
         and "/".join(parts) == relative and all(x not in ("", ".", "..") for x in parts),
         "fixed source canonical relative path")
    path = root.joinpath(*parts)
    need(path.resolve(strict=True) == path and not path.is_symlink()
         and stat.S_ISREG(path.stat().st_mode), "whole fixed regular source")
    raw = path.read_bytes()
    bind_identity(identity(raw), pin, "complete fixed source identity")
    return raw


def literal_assignment(raw, name):
    rows = [node for node in ast.parse(raw).body
            if isinstance(node, ast.Assign) and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name) and node.targets[0].id == name]
    need(len(rows) == 1, "one original literal " + name)
    value = ast.literal_eval(rows[0].value)
    need(type(value) is dict and all(type(k) is str and type(v) is str for k, v in value.items()),
         "complete original string literal map " + name)
    return value


def console_safe(role, raw, report, projection):
    try:
        value = raw.decode("utf-8", errors="strict")
    except UnicodeError:
        report["console_omissions"].append(dict(role=role, identity=identity(raw),
            reason="non-UTF8 original stream remains complete in copied artifact"))
        return False
    if projection.secret(value):
        report["console_omissions"].append(dict(role=role, identity=identity(raw),
            reason="credential-pattern original bytes remain complete in copied artifact"))
        return False
    return True


def project_report(role, value, original_identity, output, report, projection, member):
    selected = projection.projection(value)
    extra = {key: value[key] for key in ("cleanup_error", "capture_error") if key in value}
    if extra:
        selected["complete_additional_terminal_errors"] = extra
    raw = projection.encoded(selected)
    fact = save(output, "projections/" + role, raw)
    row = dict(role=role, original_member=member, complete_original_identity=original_identity,
               complete_projection_file=fact, original_projection_source=report["projection_source"],
               qualification_granted_by_recovery=False)
    report["projections"].append(row)
    if projection.secret(selected) or len(raw) > projection.PROJECTION_LIMIT:
        row["complete_console_emitted"] = False
        report["console_omissions"].append(dict(role=role, identity=identity(raw),
            reason="unchanged original projection secret or complete-size guard"))
        return False
    emit(role, raw, member)
    row["complete_console_emitted"] = True
    return True


def original_report(archive, prefix, spec, output, role, report):
    member = prefix + spec["relative"]
    raw, actual = selected_member(archive, member, output, role, report, False)
    expected = spec["identity"]
    need(actual["bytes"] == expected["bytes"] and actual["sha256"] == expected["sha256"],
         "whole original report identity published in original terminal " + role)
    value = decode(raw)
    need(type(value) is dict, "whole original report object " + role)
    return raw, value, actual, member


def recover_runner(archive, prefix, relative, label, expected, output, report, projection):
    raw, actual = selected_member(archive, prefix + relative + "runner.json", output,
                                   label + "-runner.json", report, False)
    runner = decode(raw)
    need(type(runner) is dict and runner == expected,
         "whole saved original runner equals original report " + label)
    need(not projection.secret(runner) and console_safe(label + "-runner.json", raw, report, projection),
         "complete original runner safe console " + label)
    emit(label + "-runner.json", raw, prefix + relative + "runner.json")
    row = dict(label=label, original_runner_identity=actual, complete_streams={})
    report["runners"].append(row)
    for stream in ("stdout", "stderr"):
        role = label + "-runner." + stream
        member = prefix + relative + "runner." + stream
        body, stream_identity = selected_member(archive, member, output, role, report, False)
        need(type(runner.get(stream + "_bytes")) is int
             and stream_identity["bytes"] == runner[stream + "_bytes"]
             and stream_identity["sha256"] == runner[stream + "_sha256"],
             "complete original supervised stream equals original receipt " + role)
        row["complete_streams"][stream] = stream_identity
        need(console_safe(role, body, report, projection), "complete original stream safe console " + role)
        emit(role, body, member)
    return runner


def reference_environment_report(raw, source_pins, base_environment, explicit_updates,
                                 output, report, projection, member):
    receipt = decode(raw)
    need(type(receipt) is dict
         and receipt.get("schema") == "heptatorch.rng-consumer.reference-inputs.v2"
         and receipt.get("original_eleven_checks_recomputed") is True,
         "original complete private reference custody receipt")
    process = receipt["actual_process"]
    need(type(process) is dict and type(process.get("environment")) is dict
         and all(type(k) is str and type(v) is str for k, v in process["environment"].items()),
         "whole original recorded actual process and string environment")
    environment = process["environment"]
    expected = dict(base_environment, **explicit_updates)
    keys = sorted(set(environment) | set(expected))
    rows = []
    for key in keys:
        rows.append(dict(key=key, actual_present=key in environment, expected_present=key in expected,
                         equal=(key in environment and key in expected and environment[key] == expected[key]),
                         actual_value_identity=identity(environment[key].encode("utf-8")) if key in environment else None,
                         expected_value_identity=identity(expected[key].encode("utf-8")) if key in expected else None))
    value = dict(schema="heptatorch.original-private-reference-complete-environment-difference.v1",
                 complete_original_receipt_identity=identity(raw), original_member=member,
                 original_source_snapshots=source_pins,
                 complete_recorded_process_without_environment={k: v for k, v in process.items() if k != "environment"},
                 original_expected_literal_values=expected, complete_key_union=rows,
                 added_keys=sorted(set(environment) - set(expected)),
                 missing_keys=sorted(set(expected) - set(environment)),
                 changed_keys=sorted(key for key in set(environment) & set(expected)
                                     if environment[key] != expected[key]),
                 complete_recorded_environment_equal_to_original_expected=(environment == expected),
                 later_unsaved_actual_process_reconstructed=False,
                 original_full_environment_retained_in_copied_receipt=True,
                 raw_environment_values_emitted=False, original_strict_process_predicate_changed=False,
                 numerical_qualification_granted=False)
    need(not projection.secret(value), "environment difference emits complete value identities without credentials")
    encoded = json_bytes(value)
    report["reference_environment_difference"] = save(output, "reference-environment-difference.json", encoded)
    emit("reference-environment-difference.json", encoded, member)


def file_identity(path):
    before = path.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and path.resolve(strict=True) == path, "whole independent regular saved file")
    digest = hashlib.sha256()
    git = hashlib.sha1(b"blob " + str(before.st_size).encode("ascii") + b"\0")
    size = 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            size += len(block)
            digest.update(block)
            git.update(block)
    after = path.stat()
    keys = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(size == before.st_size
         and tuple(getattr(before, key) for key in keys) == tuple(getattr(after, key) for key in keys),
         "whole saved file unchanged during streamed independent readback")
    return dict(bytes=size, sha256=digest.hexdigest(), blob_sha=git.hexdigest())


def checkpoint(output, report, phase):
    report["phases"].append(dict(ordinal=len(report["phases"]), phase=phase,
                                monotonic_seconds=time.monotonic()))
    save(output, "progress/" + str(len(report["phases"]) - 1).zfill(3) + ".json", json_bytes(report))


def stage_large_member(archive, name, output, role, report, expected=None):
    need(type(name) is str and "\0" not in name and "\\" not in name,
         "plain original large ZIP member name")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.parts and "/".join(path.parts) == name
         and all(part not in ("", ".", "..") for part in path.parts),
         "canonical fixed original large ZIP member path")
    matches = [entry for entry in archive.infolist() if entry.filename == name]
    need(len(matches) == 1, "one exact original large member " + role)
    entry = matches[0]
    mode = entry.external_attr >> 16
    need(not entry.is_dir() and stat.S_IFMT(mode) in (0, stat.S_IFREG)
         and not entry.flag_bits & 1
         and entry.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
         and type(entry.file_size) is int and 0 < entry.file_size <= MAX_LARGE_MEMBER
         and 0 <= entry.compress_size <= MAX_ARCHIVE,
         "bounded unencrypted regular original large member " + role)
    need(report["selected_bytes"] + entry.file_size <= MAX_SELECTED_TOTAL,
         "all complete original selected bytes stay within disk scope")
    need("/" not in role and "\\" not in role and role not in ("", ".", ".."),
         "fixed independent large-output role")
    destination = output / "members" / role
    destination.parent.mkdir(exist_ok=True)
    need(destination.parent.resolve(strict=True) == destination.parent
         and not destination.exists() and not destination.is_symlink(),
         "fresh original large-member destination")
    available = shutil.disk_usage(destination.parent).free
    report["large_member_space_checks"].append(dict(role=role, bytes=entry.file_size,
        available_bytes=available, required_bytes=entry.file_size + (64 << 20)))
    need(available > entry.file_size + (64 << 20),
         "enough actual disk for this entire original large member and diagnostic")
    digest = hashlib.sha256()
    git = hashlib.sha1(b"blob " + str(entry.file_size).encode("ascii") + b"\0")
    count = 0
    with archive.open(entry, "r") as source, destination.open("xb") as target:
        while True:
            block = source.read(1 << 20)
            if not block:
                break
            count += len(block)
            need(count <= entry.file_size, "no original large-member overrun")
            need(target.write(block) == len(block), "complete original large-member chunk written")
            digest.update(block)
            git.update(block)
        need(source.read(1) == b"", "complete original large-member EOF and CRC")
        target.flush()
        os.fsync(target.fileno())
    actual = dict(bytes=count, sha256=digest.hexdigest(), blob_sha=git.hexdigest())
    need(count == entry.file_size and file_identity(destination) == actual,
         "whole original large member streamed and independently read back")
    if expected is not None:
        need(actual["bytes"] == expected["bytes"] and actual["sha256"] == expected["sha256"],
             "entire original report equals previously published terminal identity")
    report["members"].append(dict(role=role, original_member=name,
        complete_file=dict(path="members/" + role, identity=actual),
        ZIP_CRC32=entry.CRC, compressed_bytes=entry.compress_size,
        selected_member_CRC_verified=True, whole_streamed_readback=True,
        terminal_identity_was_available=expected is not None))
    report["selected_bytes"] += count
    return destination, actual


def canonical_fingerprint(value):
    digest, count = hashlib.sha256(), 0
    encoder = json.JSONEncoder(ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
    for token in encoder.iterencode(value):
        raw = token.encode("utf-8")
        digest.update(raw)
        count += len(raw)
    digest.update(b"\n")
    return dict(bytes=count + 1, sha256=digest.hexdigest())


def recover_optimizer_cases(archive, I, output, report, projection):
    prefix = I["member_prefix"]
    path, actual = stage_large_member(archive, prefix + I["optimizer"]["report"], output,
                                     "original135-report.json", report)
    checkpoint(output, report, "before-complete-original135-JSON-decode")
    original = decode(path.read_bytes())
    need(type(original) is dict and original.get("schema") == "heptatorch.training-unified.actual-join.v1"
         and original.get("status") == "FAIL" and type(original.get("error")) is str
         and I["expected_optimizer_failure"] in original["error"],
         "complete original optimizer exact comparison failure, without reclassification")
    families = [value for value in original["complete_populations"]
                if type(value) is dict and value.get("population") == "optimizer"]
    need(len(families) == 1 and set(families[0]["native"]) == {"a", "b"}
         and type(families[0]["reference"]) is dict,
         "one original optimizer family with all three complete observations")
    family = families[0]
    report["optimizer"] = dict(original_report_identity=actual,
        original_status=original["status"], original_error=original["error"],
        original_family_status=family["status"], cases=[], worker_reports=[], custody=[])
    failure = dict(schema="heptatorch.original-optimizer-comparison-failure-preserved.v1",
        original_report_identity=actual, original_status=original["status"],
        complete_original_error=original["error"],
        complete_additional_errors={key: original[key] for key in
                                    ("cleanup_error", "capture_error") if key in original},
        original_comparison_rules_changed=False, numerical_qualification_granted=False)
    encoded = json_bytes(failure)
    save(output, "original-optimizer-complete-error.json", encoded)
    need(not projection.secret(failure), "complete original optimizer error is console-safe")
    emit("original-optimizer-complete-error.json", encoded, prefix + I["optimizer"]["report"])
    reference_binding = None
    runners = {}
    for label in ("a", "b", "reference"):
        spec = I["optimizer"]["workers"][label]
        worker_path, worker_id = stage_large_member(archive, prefix + spec["report"], output,
                                                    "optimizer-" + label + "-report.json", report)
        checkpoint(output, report, "before-complete-optimizer-" + label + "-JSON-decode")
        worker = decode(worker_path.read_bytes())
        observed = (family["reference"]["complete_observations"] if label == "reference"
                    else family["native"][label]["complete_observations"])
        worker_canonical = canonical_fingerprint(worker)
        need(canonical_fingerprint(worker["complete_population_progress"]) == canonical_fingerprint(
                 worker["complete_population_observation"]["complete_original_cases"]),
             "complete original progress and final case list remain equal " + label)
        need(type(worker) is dict
             and worker.get("schema") == "heptatorch.training-unified.actual-observations.v1"
             and worker["population"] == "optimizer"
             and worker_canonical == canonical_fingerprint(observed),
             "entire original worker report equals entire original joined observations " + label)
        report["optimizer"]["worker_reports"].append(dict(label=label, identity=worker_id,
            complete_canonical_fingerprint=worker_canonical,
            entire_join_equal=True, original_physical_facts_preserved=True))
        rows = [row for row in original["processes"] if type(row) is dict
                and row.get("population") == "optimizer" and row.get("label") == label]
        need(len(rows) == 1 and type(rows[0].get("complete_original_runner")) is dict,
             "one original optimizer runner " + label)
        runner = recover_runner(archive, prefix, spec["process_prefix"], "optimizer-" + label,
                                rows[0]["complete_original_runner"], output, report, projection)
        need(runner["started"] is True and runner["exit_code"] == 0
             and runner["stdout_EOF"] is True and runner["stderr_EOF"] is True
             and not runner["forced_cleanup"] and not runner.get("timed_out")
             and not runner.get("execution_error") and not runner["cleanup_errors"]
             and not runner["running_descendants_after_cleanup"]
             and not runner["terminated_process_groups"],
             "original optimizer worker really completed cleanly before comparison " + label)
        runners[label] = runner
        for case in I["optimizer"]["cases"]:
            ordinal, name = case["ordinal"], case["name"]
            relative = spec["case_prefix"] + str(ordinal).zfill(2) + "-" + name + ".json"
            role = "optimizer-" + label + "-" + str(ordinal).zfill(2) + "-" + name + ".json"
            raw, case_id = selected_member(archive, prefix + relative, output, role, report, False)
            value = decode(raw)
            observed_case = worker["cases"][ordinal]
            complete_case = worker["complete_population_observation"]["complete_original_cases"][ordinal]
            fact = worker["case_outputs"][ordinal]
            need(complete_case["ordinal"] == ordinal and complete_case["id"] == name
                 and complete_case["status"] == "COMPLETE_CASE_SAVED",
                 "exact original durable case ordinal name and completion status")
            need(type(value) is dict and value.get("id") == name
                 and value.get("schema") == "heptatorch.optimizer3924.typed-state.actual-shared-scenario.v1"
                 and value.get("status") == "PASS_FINITE_ACTUAL_MODULE_OPTIMIZER_SCENARIO",
                 "entire original fixed typed-load case " + label + "/" + name)
            finger = canonical_fingerprint(value)
            need(finger == canonical_fingerprint(observed_case)
                 == canonical_fingerprint(complete_case["complete_result"])
                 and canonical_fingerprint(fact) == canonical_fingerprint(
                     complete_case["complete_durable_case_receipt"]),
                 "complete original case and every durable receipt agree " + label + "/" + name)
            need(fact["identity"] == {key: case_id[key] for key in ("bytes", "sha256")}
                 and fact["path"] == I["original_public_root"] + "/" + relative
                 and set(fact["physical"]) == {"st_dev", "st_ino", "st_mode", "st_size",
                                              "st_mtime_ns", "st_ctime_ns", "st_nlink"}
                 and fact["physical"]["st_size"] == case_id["bytes"],
                 "original case raw identity and exact original physical receipt preserved")
            need(console_safe(role, raw, report, projection),
                 "whole original fixed case safe to transport " + role)
            emit(role, raw, prefix + relative)
            report["optimizer"]["cases"].append(dict(label=label, ordinal=ordinal, name=name,
                original_member=prefix + relative, complete_raw_identity=case_id,
                complete_original_case_output_fact=fact,
                complete_original_durable_case_receipt=complete_case["complete_durable_case_receipt"],
                complete_canonical_fingerprint=finger, all_original_case_joins_equal=True))
        if label == "reference":
            reference_binding = worker["reference_custody"]
        del worker, observed, observed_case, complete_case, fact
        gc.collect()
    need(len(report["optimizer"]["cases"]) == 6, "all six original case21/case22 files retained")
    for relative in I["optimizer"]["custody_files"]:
        role = "optimizer-custody-" + str(len(report["optimizer"]["custody"])).zfill(2) + "-" + PurePosixPath(relative).name
        raw, fact = selected_member(archive, prefix + relative, output, role, report, False)
        row = dict(relative=relative, original_member=prefix + relative, identity=fact,
                   original_bytes_copied=True, raw_values_not_emitted=True)
        if relative.endswith("/reference-custody/reference-inputs.json"):
            need(reference_binding["path"] == "reference-custody/reference-inputs.json"
                 and reference_binding["sha256"] == fact["sha256"],
                 "entire original raw reference custody receipt matches original worker")
            row["original_worker_receipt_binding_verified"] = True
        if relative.endswith("/processes/optimizer/reference/process.json"):
            need(canonical_fingerprint(decode(raw)) == canonical_fingerprint(runners["reference"]),
                 "complete original reference process.json equals runner.json")
            row["original_runner_equal"] = True
        if relative.endswith("/processes/optimizer/reference/reference-intent.json"):
            need(decode(raw)["argv"] == runners["reference"]["argv"],
                 "original pre-spawn reference intent argv equals completed original runner")
            row["original_argv_equal"] = True
        report["optimizer"]["custody"].append(row)
    receipt = json_bytes(report["optimizer"])
    save(output, "complete-optimizer-case-join.json", receipt)
    need(not projection.secret(report["optimizer"]), "complete original case-join receipt is console-safe")
    emit("complete-optimizer-case-join.json", receipt)
    checkpoint(output, report, "all-original-optimizer-cases-and-complete-reports-preserved")
    del original, family, families
    gc.collect()


def recover_permute(archive, I, output, report, retention, retention_raw, sources):
    prefix = I["member_prefix"]
    path, actual = stage_large_member(archive, prefix + I["permute"]["report"], output,
                                     "original-permute27-report.json", report, I["permute"]["identity"])
    checkpoint(output, report, "before-complete773MB-permute-JSON-decode")
    original = decode(path.read_bytes())
    need(type(original) is dict and original["status"] == "SEMANTIC_DIFFERENCE_OBSERVED",
         "the original complete permute semantic difference remains unchanged")
    pins = {name: I["source_snapshots"][name]["original"] for name in ("public", "scalar", "diagnostic")}
    diagnostic = decode(sources["diagnostic"])
    population = decode(sources["population"])
    need(diagnostic["basis_files"]["population"] == I["source_snapshots"]["population"]["original"],
         "entire original fixed27 population pin")
    spool = output / "complete-original-retention-console.txt"
    with spool.open("x", encoding="utf-8", newline="") as stream:
        result = retention.retain(original, {key: actual[key] for key in ("bytes", "sha256")},
            pins, diagnostic, population, output / "complete-permute-projected-comparisons",
            source_pin=I["source_snapshots"]["retention"]["original"],
            source_raw=retention_raw, stream=stream)
        stream.flush()
        os.fsync(stream.fileno())
    report["permute"] = dict(original_report_identity=actual, original_status=original["status"],
        unchanged_original_capture_result=result,
        original_capture_source=I["source_snapshots"]["retention"],
        actual_original_capture_executed_without_tensor_operations=True,
        original_comparison_rules_changed=False)
    spool_fact = file_identity(spool)
    report["permute"]["complete_native_console_transport"] = spool_fact
    # The entire original helper transport is staged before any of it is emitted.
    need(spool_fact["bytes"] <= MAX_PERMUTE_CONSOLE,
         "bounded whole original comparison transport; never a partial selected file")
    with spool.open("r", encoding="utf-8", newline="") as stream:
        for line in stream:
            sys.stdout.write(line)
    sys.stdout.flush()
    need(file_identity(spool) == spool_fact, "whole original retention console remains unchanged")
    checkpoint(output, report, "all54-original-projected-comparisons-retained-and-transported")
    del original
    gc.collect()


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and not sys.flags.optimize, "CPython3.12 without optimization")
    raw = args.input.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "whole fixed input")
    I = decode(raw)
    need(I["schema"] == "heptatorch.original1bb-comparison-artifact-input.v1"
         and I["repository"] == "TrillionniumFoundation/HeptaTorch"
         and I["run_id"] == 51085122900 and I["job_id"] == 157848933023
         and I["artifact"]["id"] == 17581397689
         and I["original_head"] == "1bb9583520c20fac1f0e9158d353b49b8633d93d"
         and I["member_prefix"] == "hia-training4005-scalar-public/51085122900-1/",
         "one exact original failed run, job, artifact, head and member prefix")
    output = args.output.absolute()
    archive_path = args.archive.absolute()
    need(output.resolve() == output and not output.exists()
         and archive_path.parent.resolve(strict=True) == archive_path.parent
         and not archive_path.exists() and output != archive_path,
         "fresh separate diagnostic output and original ZIP")
    output.mkdir()
    report = dict(schema="heptatorch.original1bb-comparison-artifact-readback.v1",
                  status="ENTERED", fixed_input=identity(raw), original_head=I["original_head"],
                  original_run_id=I["run_id"], original_job_id=I["job_id"],
                  original_artifact_id=I["artifact"]["id"], members=[], metadata=[],
                  projections=[], runners=[], optional_members=[], console_omissions=[],
                  selected_bytes=0, error=None, archive_identity=None,
                  phases=[], large_member_space_checks=[],
                  reconstructed_original_wheel_byte_qualification=False,
                  reran_compiler=False, reran_native_experiment=False, reran_Torch=False,
                  changed_original_output=False, native_qualification_granted=False)
    try:
        root = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
        projection_raw = read_source(root, I["projection_source"])
        projection = types.ModuleType("fixed_complete_failure_projection")
        exec(compile(projection_raw, I["projection_source"]["path"], "exec", dont_inherit=True, optimize=0),
             projection.__dict__)
        report["projection_source"] = I["projection_source"]
        sources = {}
        for name, row in I["source_snapshots"].items():
            body = read_source(root, row["frozen"])
            bind_identity(identity(body), row["original"], "complete original source snapshot " + name)
            sources[name] = body
        need(b'process_root=out/"processes"/population/label' in sources["training_run"]
             and b'complete_original_runner=C.decode(inputs.read(runner))' in sources["training_run"]
             and b'report["case_outputs"].append(fact)' in sources["training_worker"]
             and b'def saved_cases(' in sources["training_readback"],
             "unchanged actual original writer and complete-case reader interfaces")
        need(I["optimizer"]["cases"] == [
                 dict(ordinal=21, name="typed-load-f32-moments-to-f64"),
                 dict(ordinal=22, name="typed-load-f64-moments-to-f32")]
             and len(I["optimizer"]["custody_files"]) == 27
             and len(set(I["optimizer"]["custody_files"])) == 27,
             "two exact original cases and23 capsule plus4 remaining reference process files")
        retention = types.ModuleType("original_fixed27_projected_retention")
        retention_raw = sources["retention"]
        exec(compile(retention_raw, I["source_snapshots"]["retention"]["frozen"]["path"],
                     "exec", dont_inherit=True, optimize=0), retention.__dict__)
        report["source_snapshots"] = I["source_snapshots"]
        checkpoint(output, report, "fixed-whole-source-snapshots-loaded-without-any-experiment")
        token = os.environ.get("GH_TOKEN")
        need(type(token) is str and token != "", "Actions read credential present")
        opener = urllib.request.build_opener(NoRedirect())
        base = "/repos/TrillionniumFoundation/HeptaTorch/actions/"
        metadata = {}
        for role, endpoint in (("run", "runs/" + str(I["run_id"])),
                               ("job", "jobs/" + str(I["job_id"])),
                               ("artifact", "artifacts/" + str(I["artifact"]["id"]))):
            body, value = api_read(opener, base + endpoint, token)
            fact = save(output, "metadata/" + role + ".json", body)
            report["metadata"].append(dict(role=role, complete_file=fact))
            metadata[role] = value
            emit("metadata-" + role + ".json", body)
        run, job, artifact = metadata["run"], metadata["job"], metadata["artifact"]
        need(run["id"] == I["run_id"] and run["run_attempt"] == 1
             and run["head_sha"] == I["original_head"] and run["path"] == I["workflow_path"]
             and run["status"] == "completed" and run["conclusion"] == "failure",
             "original terminal run identity and failure")
        need(job["id"] == I["job_id"] and job["run_id"] == I["run_id"]
             and job["head_sha"] == I["original_head"]
             and job["status"] == "completed" and job["conclusion"] == "failure",
             "original terminal job identity and failure")
        need(artifact["id"] == I["artifact"]["id"] and artifact["name"] == I["artifact"]["name"]
             and artifact["size_in_bytes"] == I["artifact"]["bytes"]
             and artifact["digest"] == "sha256:" + I["artifact"]["sha256"]
             and artifact["expired"] is False
             and artifact["workflow_run"]["id"] == I["run_id"]
             and artifact["workflow_run"]["head_sha"] == I["original_head"],
             "actual original artifact metadata and complete ZIP digest")
        report["available_disk_bytes_before_download"] = shutil.disk_usage(archive_path.parent).free
        report["required_archive_bytes"] = I["artifact"]["bytes"]
        report["required_free_disk_guard_bytes"] = I["artifact"]["bytes"] + (256 << 20)
        location = artifact_location(opener, base + "artifacts/" + str(I["artifact"]["id"]) + "/zip", token)
        os.environ.pop("GH_TOKEN", None)
        token = None
        report["archive_identity"] = download_archive(location, archive_path, I["artifact"])
        location = None
        emit("complete-ZIP-identity.json", json_bytes(report["archive_identity"]))
        checkpoint(output, report, "one-whole-original-ZIP-downloaded-and-authenticated")
        with zipfile.ZipFile(archive_path, mode="r", allowZip64=True) as archive:
            entries = archive.infolist()
            need(0 < len(entries) <= MAX_ENTRIES, "bounded original ZIP directory")
            names = [entry.filename for entry in entries]
            need(len(names) == len(set(names)), "no duplicate names in original ZIP directory")
            report["archive_entry_count"] = len(entries)
            report["exact_original_upload_member_prefix"] = I["member_prefix"]
            index = [dict(name=e.filename, bytes=e.file_size, compressed_bytes=e.compress_size,
                          CRC32=e.CRC, flags=e.flag_bits, external_attr=e.external_attr)
                     for e in entries if e.filename.startswith(I["member_prefix"])]
            need(index and all(row["name"].startswith(I["member_prefix"]) for row in index),
                 "actual ZIP contains exact original public scope from original upload")
            report["complete_original_public_member_index"] = save(
                output, "complete-original-public-member-index.json", json_bytes(index))
            report["phase_errors"] = []
            for phase in ("optimizer", "permute"):
                try:
                    if phase == "optimizer":
                        recover_optimizer_cases(archive, I, output, report, projection)
                    else:
                        recover_permute(archive, I, output, report, retention, retention_raw, sources)
                except Exception:
                    report["phase_errors"].append(dict(phase=phase, complete_traceback=traceback.format_exc()))
                    checkpoint(output, report, phase + "-recovery-failed-original-experiment-not-reclassified")
                gc.collect()
            need(not report["phase_errors"], "every requested original recovery phase completed; complete failures retained")
            report["status"] = "COMPLETE_ORIGINAL_OPTIMIZER_CASES_AND_PERMUTE54_RECOVERED_ONLY"
    except BaseException:
        report["status"] = "FAIL_ORIGINAL1BB_COMPARISON_ARTIFACT_DIAGNOSTIC"
        report["error"] = traceback.format_exc()
        raise
    finally:
        os.environ.pop("GH_TOKEN", None)
        report_raw = json_bytes(report)
        save(output, "complete-diagnostic-report.json", report_raw)
        emit("complete-diagnostic-report.json", report_raw)


if __name__ == "__main__":
    main()
