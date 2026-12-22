#!/usr/bin/env python3
"""Read four pinned original retain failures. Never execute an original experiment."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import sys
import traceback
import types
import urllib.request
import zipfile

SCHEMA = "heptatorch.original-retain-failure-input.v1"
MARKER = "HEPTATORCH_ORIGINAL_RETAIN_FAILURE_V1 "
MIB = 1 << 20
MAX_FRAMES = 16384
MAX_STREAM = 64 << 20


def need(ok, reason):
    if not ok:
        raise AssertionError("original retain failure: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def bind(raw, pin, reason):
    actual = identity(raw)
    need(all(type(pin.get(k)) is type(v) and pin[k] == v for k, v in actual.items()), reason)
    return actual



def bind_original_pair(raw, pin, reason):
    actual = identity(raw)
    need(type(pin) is dict and set(pin) == {"bytes", "sha256"},
         reason + ": exact original identity fields")
    need(type(pin["bytes"]) is int and pin["bytes"] == actual["bytes"]
         and type(pin["sha256"]) is str and pin["sha256"] == actual["sha256"],
         reason + ": complete original bytes and SHA-256")
    return actual

def frames(raw, magic):
    need(len(raw) <= MAX_STREAM, "complete framed stream byte limit")
    result, at = [], 0
    while at < len(raw):
        need(len(result) < MAX_FRAMES and at + 16 <= len(raw), "complete bounded frame header")
        actual_magic, size = struct.unpack_from("<8sQ", raw, at)
        need(actual_magic == magic and 32 <= size <= MIB, "original frame magic and size")
        end = at + 16 + size
        need(end <= len(raw), "complete original frame body")
        result.append(dict(frame=len(result) + 1, offset=at, body=raw[at + 16:end],
                           framed_identity=identity(raw[at:end])))
        at = end
    need(at == len(raw), "exact framed stream EOF")
    return result


def request(raw):
    need(len(raw) >= 32, "request header")
    magic, count, size, reserved = struct.unpack_from("<8s3Q", raw)
    need(magic == b"HTORCH03" and size == len(raw) and reserved == 0,
         "original request header identity")
    need(0 < count <= 16383 and 32 + 64 * count <= len(raw) <= MIB,
         "complete request records")
    return [list(struct.unpack_from("<8Q", raw, 32 + 64 * i)) for i in range(count)]


def response(raw):
    need(len(raw) >= 32, "response header")
    magic, version, count, status = struct.unpack_from("<8s3Q", raw)
    need(magic == b"HTORSP03" and version == 3, "original response magic and version")
    if status:
        need(count == 0 and len(raw) == 32, "whole refusal has no partial records")
        return status, []
    result, at = [], 32
    need(count <= 16383, "bounded response count")
    for unused in range(count):
        need(at + 32 <= len(raw), "complete response record header")
        opcode, error, value, size = struct.unpack_from("<4Q", raw, at)
        at += 32
        need(error == 0 and at + size <= len(raw), "complete response record payload")
        result.append(dict(opcode=opcode, value=value, payload_hex=raw[at:at + size].hex()))
        at += size
    need(at == len(raw), "exact response EOF")
    return 0, result


def self_tests():
    checks = []
    def passed(label, predicate):
        need(predicate, "self-test " + label)
        checks.append(dict(name=label, status="PASS"))
    def rejected(label, function, data):
        try:
            function(data)
        except (AssertionError, struct.error):
            checks.append(dict(name=label, status="PASS_REJECTED"))
        else:
            raise AssertionError("self-test accepted malformed " + label)
    q = b"HTORCH03" + struct.pack("<3Q", 1, 96, 0) + struct.pack("<8Q", 57, 17, 18, 2, 0, 0, 0, 0)
    bad = b"HTORSP03" + struct.pack("<3Q", 3, 0, 7)
    good = b"HTORSP03" + struct.pack("<3Q", 3, 1, 0) + struct.pack("<4Q", 53, 0, 1, 0)
    passed("original-retain-request", request(q)[0] == [57, 17, 18, 2, 0, 0, 0, 0])
    passed("original-status7-refusal", response(bad) == (7, []))
    passed("original-success-record", response(good) == (0, [dict(opcode=53, value=1, payload_hex="")]))
    f = b"HTOWNR01" + struct.pack("<Q", len(q)) + q
    passed("two-complete-request-frames", [x["body"] for x in frames(f + f, b"HTOWNR01")] == [q, q])
    rejected("request-short", request, q[:31])
    rejected("request-wrong-magic", request, b"X" + q[1:])
    rejected("request-declared-size", request, q[:16] + struct.pack("<Q", 95) + q[24:])
    rejected("request-reserved", request, q[:24] + struct.pack("<Q", 1) + q[32:])
    rejected("request-missing-record", request, q[:8] + struct.pack("<Q", 2) + q[16:])
    rejected("response-short", response, bad[:31])
    rejected("response-wrong-magic", response, b"X" + bad[1:])
    rejected("response-version", response, bad[:8] + struct.pack("<Q", 2) + bad[16:])
    rejected("response-refusal-count", response, bad[:16] + struct.pack("<Q", 1) + bad[24:])
    rejected("response-refusal-extra-byte", response, bad + b"x")
    rejected("response-missing-record", response, good[:32])
    rejected("response-record-error", response, good[:40] + struct.pack("<Q", 1) + good[48:])
    rejected("response-missing-payload", response, good[:56] + struct.pack("<Q", 1))
    rejected("response-success-extra-byte", response, good + b"x")
    rejected("frame-short-header", lambda x: frames(x, b"HTOWNR01"), f[:15])
    rejected("frame-wrong-magic", lambda x: frames(x, b"HTOWNR01"), b"X" + f[1:])
    rejected("frame-short-body", lambda x: frames(x, b"HTOWNR01"), f[:-1])
    rejected("frame-oversize", lambda x: frames(x, b"HTOWNR01"), f[:8] + struct.pack("<Q", MIB + 1) + f[16:])
    rejected("frame-trailing-byte", lambda x: frames(x, b"HTOWNR01"), f + b"x")
    pair = dict(bytes=len(q), sha256=hashlib.sha256(q).hexdigest())
    passed("original-request-two-field-identity", bind_original_pair(q, pair, "request") == identity(q))
    bad_pair = dict(bytes=len(bad), sha256=hashlib.sha256(bad).hexdigest())
    passed("original-response-two-field-identity", bind_original_pair(bad, bad_pair, "response") == identity(bad))
    owner = bytes(range(32))
    owner_pair = dict(bytes=len(owner), sha256=hashlib.sha256(owner).hexdigest())
    passed("original-owner-two-field-identity", bind_original_pair(owner, owner_pair, "Owner") == identity(owner))
    verify_pair = lambda pin: bind_original_pair(q, pin, "negative original identity")
    rejected("original-identity-missing-bytes", verify_pair, dict(sha256=pair["sha256"]))
    rejected("original-identity-missing-SHA256", verify_pair, dict(bytes=pair["bytes"]))
    rejected("original-identity-extra-field", verify_pair, identity(q))
    rejected("original-identity-bool-byte-count", verify_pair, dict(bytes=True, sha256=pair["sha256"]))
    rejected("original-identity-string-byte-count", verify_pair, dict(bytes=str(pair["bytes"]), sha256=pair["sha256"]))
    rejected("original-identity-nontext-SHA256", verify_pair, dict(bytes=pair["bytes"], sha256=7))
    rejected("original-identity-wrong-byte-count", verify_pair, dict(bytes=pair["bytes"] + 1, sha256=pair["sha256"]))
    rejected("original-identity-changed-SHA256", verify_pair, dict(bytes=pair["bytes"], sha256="0" * 64))
    rejected("original-identity-nonobject", verify_pair, [])
    return dict(status="PASS_FINITE_PARSER_CONTROLS", checks=checks, check_count=len(checks),
                synthetic_parser_inputs_only=True, native_executed=False)


def analyze(D, spec, files, pins):
    required = ("failure.json", "transport/requests.frames.bin", "transport/responses.frames.bin")
    need(all(x in files for x in required), "complete failure and both original wire streams")
    failure = D.decode(files["failure.json"])
    need(type(failure) is dict and type(failure.get("complete_events")) is list
         and type(failure.get("complete_owner_snapshots")) is list, "original Run.failure schema")
    sent = frames(files["transport/requests.frames.bin"], b"HTOWNR01")
    got = frames(files["transport/responses.frames.bin"], b"HTOWNS01")
    events = failure["complete_events"]
    need(type(failure.get("frames")) is int and len(sent) == len(got) == len(events) == failure["frames"],
         "all original frames match the complete failure event count")
    evidence = []
    for i, (outgoing, incoming, event) in enumerate(zip(sent, got, events), 1):
        need(type(event) is dict and event.get("frame") == i, "complete contiguous original event order")
        bind_original_pair(outgoing["body"], event["request"], "original request body identity")
        bind_original_pair(incoming["body"], event["response"], "original response body identity")
        commands = request(outgoing["body"])
        status, records = response(incoming["body"])
        need(event["status"] == status, "raw actual native status equals original event")
        if "commands" in event:
            need(event["commands"] == len(commands), "original request command count")
        if "complete_records" in event:
            need(event["complete_records"] == records, "complete raw records equal original event")
        if "pid" in event:
            need(event["pid"] == failure["pid"], "one original process identity")
        evidence.append(dict(frame=i, label=event["label"], complete_command_words=commands,
                             expected_status=event.get("expected_status"), actual_status=status,
                             complete_records=records,
                             request_body=identity(outgoing["body"]), response_body=identity(incoming["body"]),
                             complete_request_frame=outgoing["framed_identity"],
                             complete_response_frame=incoming["framed_identity"]))
    matches = [x for x in evidence if x["label"] == spec["case_id"] + "/retain-value"]
    need(len(matches) == 1, "one exact original retain-value event")
    target = matches[0]
    words = target["complete_command_words"]
    need(target["frame"] == failure["frames"] and len(words) == 1
         and words[0][0] == 57 and words[0][3:] == [2, 0, 0, 0, 0]
         and target["expected_status"] == 4 and target["actual_status"] != 4,
         "actual terminal opcode57 retain2 original mismatch")
    need("actual native status " + spec["case_id"] + "/retain-value" in failure["traceback"],
         "original exception points to the same failed status check")
    before, after, owners = [], [], []
    for row in failure["complete_owner_snapshots"]:
        name = row["path"]
        need(type(name) is str and name.startswith("owner-cas/") and name.endswith(".bin")
             and name in files, "complete original Owner CAS file")
        actual = bind_original_pair(files[name], row["identity"], "whole original Owner snapshot identity")
        need(name == "owner-cas/" + actual["sha256"] + ".bin"
             and row["length"] == actual["bytes"] and row["pid"] == failure["pid"]
             and type(row["frame"]) is int and 0 <= row["frame"] <= failure["frames"],
             "original Owner content address, size, process and frame")
        owners.append(dict(original=row, saved_file=pins[name]))
        if row["label"] == target["label"] + "/before":
            before.append(row)
        if row["label"] == target["label"] + "/after":
            after.append(row)
    need(len(before) == 1 and before[0]["frame"] == target["frame"] - 1,
         "complete exact Owner before the original failed request")
    need(len(after) <= 1, "at most one exact original Owner after")
    for row in evidence[:-1]:
        if row["expected_status"] is not None:
            need(row["actual_status"] == row["expected_status"], "earlier original expected statuses agree")
    return dict(schema="heptatorch.original-retain-failure-analysis.v1",
                status="PASS_ORIGINAL_FAILURE_BYTE_RECOVERY", case_id=spec["case_id"],
                complete_original_failure=identity(files["failure.json"]),
                complete_original_request_stream=identity(files["transport/requests.frames.bin"]),
                complete_original_response_stream=identity(files["transport/responses.frames.bin"]),
                original_pid=failure["pid"], original_exit_code=failure.get("exit_code"),
                original_forced_cleanup=failure.get("forced_cleanup", False),
                original_cleanup_traceback=failure.get("cleanup_traceback"),
                complete_decoded_events=evidence, terminal_failure=target,
                complete_owner_snapshots=owners, target_owner_before=before[0],
                target_owner_after=after[0] if after else None,
                target_owner_unchanged_proven=(all(before[0][key] == after[0][key]
                                                  for key in ("pointer", "length", "live", "pid", "identity"))) if after else None,
                target_owner_limitation=("Original Run.call raises on status before capturing its after snapshot; "
                                         "the preserved before snapshot alone cannot prove rollback.") if not after else None,
                original_expectation_changed=False, native_reexecuted=False,
                numerical_qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--case", choices=("sub", "retained", "depth3", "binary"), required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and not sys.flags.optimize, "CPython3.12 without optimization")
    root = args.repository.resolve(strict=True)
    raw_input = args.input.read_bytes()
    need(hashlib.sha256(raw_input).hexdigest() == args.input_sha256, "complete fixed input")
    I = json.loads(raw_input)
    need(I["schema"] == SCHEMA and I["repository"] == "TrillionniumFoundation/HeptaTorch"
         and I["original_head"] == "c48968ce106f5a6f262e1f8f2b5c831a06aef1b8",
         "fixed original repository and head")
    helper_pin = I["reader_primitives"]
    helper_path = root / helper_pin["path"]
    need(helper_path.resolve(strict=True) == helper_path and stat.S_ISREG(helper_path.stat().st_mode),
         "regular fixed artifact reader")
    helper_raw = helper_path.read_bytes()
    bind(helper_raw, helper_pin, "complete fixed reader primitives")
    D = types.ModuleType("fixed_read_only_original_artifact_primitives")
    D.__file__ = str(helper_path)
    exec(compile(helper_raw, str(helper_path), "exec", dont_inherit=True, optimize=0), D.__dict__)
    D.MARKER = MARKER
    I = D.decode(raw_input)
    spec = I["cases"][args.case]
    need(spec["case_id"] in ("seed-retain-depth-boundaries", "Add-seed-retain-depth-boundaries"),
         "fixed exact original case id")
    output, archive_path = args.output.absolute(), args.archive.absolute()
    need(output.resolve() == output and not output.exists()
         and archive_path.parent.resolve(strict=True) == archive_path.parent
         and not archive_path.exists() and output != archive_path, "fresh separate output and original ZIP")
    output.mkdir()
    report = dict(schema="heptatorch.original-retain-failure-readback.v1",
                  status="ENTERED", original=spec, original_head=I["original_head"],
                  fixed_input=identity(raw_input), metadata=[], members=[], inventories=[],
                  analyses=[], selected_bytes=0, console_omissions=[], sources=[],
                  archive_identity=None, parser_controls=None, error=None,
                  native_reexecuted=False, compiler_reexecuted=False, Torch_reexecuted=False,
                  original_expectation_changed=False, numerical_qualification=False)
    try:
        D.save(output, "source/input.json", raw_input)
        for pin in [I["reader_primitives"], I["program"], I["projection_source"],
                    *I["original_sources"].values()]:
            raw = D.read_source(root, pin)
            report["sources"].append(dict(original_path=pin["path"], pin=pin,
                saved=D.save(output, "source/files/" + pin["path"], raw)))
        projection_raw = D.read_source(root, I["projection_source"])
        projection = types.ModuleType("original_failure_safe_console")
        exec(compile(projection_raw, I["projection_source"]["path"], "exec",
                     dont_inherit=True, optimize=0), projection.__dict__)
        report["parser_controls"] = self_tests()
        control_raw = D.json_bytes(report["parser_controls"])
        D.save(output, "parser-controls.json", control_raw)
        D.emit("parser-controls.json", control_raw)
        token = os.environ.get("GH_TOKEN")
        need(type(token) is str and bool(token), "Actions read credential")
        opener = urllib.request.build_opener(D.NoRedirect())
        base = "/repos/TrillionniumFoundation/HeptaTorch/actions/"
        metadata = {}
        for role, endpoint in (("run", "runs/" + str(spec["run_id"])),
                               ("job", "jobs/" + str(spec["job_id"])),
                               ("artifact", "artifacts/" + str(spec["artifact"]["id"]))):
            raw, value = D.api_read(opener, base + endpoint, token)
            fact = D.save(output, "metadata/" + role + ".json", raw)
            report["metadata"].append(dict(role=role, complete_file=fact))
            metadata[role] = value
            need(not projection.secret(value), "credential-free metadata console")
            D.emit("metadata-" + role + ".json", raw)
        run, job, artifact = (metadata[x] for x in ("run", "job", "artifact"))
        need(run["id"] == spec["run_id"] and run["run_attempt"] == 1
             and run["head_sha"] == I["original_head"] and run["path"] == spec["workflow_path"]
             and run["status"] == "completed" and run["conclusion"] == "failure",
             "exact original terminal failed run")
        need(job["id"] == spec["job_id"] and job["run_id"] == spec["run_id"]
             and job["head_sha"] == I["original_head"] and job["status"] == "completed"
             and job["conclusion"] == "failure", "exact original terminal failed job")
        a = spec["artifact"]
        need(artifact["id"] == a["id"] and artifact["name"] == a["name"]
             and artifact["size_in_bytes"] == a["bytes"]
             and artifact["digest"] == "sha256:" + a["sha256"] and artifact["expired"] is False
             and artifact["workflow_run"]["id"] == spec["run_id"]
             and artifact["workflow_run"]["head_sha"] == I["original_head"],
             "exact full original artifact identity")
        location = D.artifact_location(opener, base + "artifacts/" + str(a["id"]) + "/zip", token)
        os.environ.pop("GH_TOKEN", None)
        token = None
        report["archive_identity"] = D.download_archive(location, archive_path, a)
        location = None
        D.emit("complete-ZIP-identity.json", D.json_bytes(report["archive_identity"]))
        with zipfile.ZipFile(archive_path, "r", allowZip64=True) as archive:
            entries = archive.infolist()
            need(0 < len(entries) <= D.MAX_ENTRIES, "bounded complete original ZIP directory")
            report["archive_entry_count"] = len(entries)
            for cold in ("a", "b"):
                prefix = spec["member_prefix"] + "nested-cases-" + cold + "/cases/" + spec["case_id"] + "/"
                chosen = [x for x in entries if x.filename.startswith(prefix) and not x.is_dir()]
                inventory = dict(cold=cold, exact_case_prefix=prefix, present=bool(chosen),
                    complete_selected_entries=[dict(name=x.filename, bytes=x.file_size,
                        compressed_bytes=x.compress_size, CRC32=x.CRC) for x in sorted(chosen, key=lambda x:x.filename)])
                report["inventories"].append(inventory)
                if not chosen:
                    need(cold == "b", "required original cold-a failure case")
                    inventory["reason"] = "No original cold-b case files in the complete original ZIP."
                    continue
                need(len({x.filename for x in chosen}) == len(chosen), "unique selected original member names")
                files, pins = {}, {}
                for entry in sorted(chosen, key=lambda x:x.filename):
                    relative = entry.filename[len(prefix):]
                    body, pin = D.selected_member(archive, entry.filename, output,
                                                  cold + "/" + relative, report, emit_complete=False)
                    if relative.startswith("owner-cas/") or relative.endswith(".frames.bin") or relative == "failure.json":
                        files[relative], pins[relative] = body, pin
                    if relative in ("failure.json", "transport/requests.frames.bin", "transport/responses.frames.bin",
                                    "stdout-after-failure.bin", "stderr-after-failure.bin"):
                        safe = True
                        if relative.endswith(".json"):
                            safe = not projection.secret(D.decode(body))
                        elif not relative.endswith(".frames.bin"):
                            safe = not projection.secret(body.decode("utf-8", "replace"))
                        if safe and len(body) <= D.MAX_CONSOLE_FILE and D.CONSOLE_BYTES + len(body) <= D.MAX_CONSOLE_TOTAL:
                            D.emit(cold + "/" + relative, body, entry.filename)
                        else:
                            report["console_omissions"].append(dict(role=cold+"/"+relative,
                                identity=pin, reason="Complete bytes retained in diagnostic artifact; console safety or size limit."))
                analysis = analyze(D, spec, files, pins)
                report["analyses"].append(analysis)
                value = D.json_bytes(analysis)
                D.save(output, cold + "-complete-analysis.json", value)
                need(not projection.secret(analysis), "credential-free analysis console")
                D.emit(cold + "-complete-analysis.json", value)
        report["status"] = "PASS_COMPLETE_ORIGINAL_FAILURE_RECOVERY"
    except BaseException:
        report["status"] = "FAIL_ORIGINAL_FAILURE_RECOVERY"
        report["error"] = traceback.format_exc()
    finally:
        raw = D.json_bytes(report)
        D.save(output, "complete-readback.json", raw)
        D.emit("complete-readback.json", raw)
        if archive_path.exists():
            archive_path.unlink()
    if report["status"] != "PASS_COMPLETE_ORIGINAL_FAILURE_RECOVERY":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
