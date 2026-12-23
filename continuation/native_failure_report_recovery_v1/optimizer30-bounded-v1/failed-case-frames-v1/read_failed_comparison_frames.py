#!/usr/bin/env python3
"""Whole fixed recovery artifact readback; no numerical execution."""
import argparse, base64, hashlib, io, json, os, sys, traceback, urllib.error, urllib.parse, urllib.request, zipfile
from pathlib import Path, PurePosixPath

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def decode(raw):
    def pairs(rows):
        value = {}
        for key, item in rows:
            need(key not in value, "duplicate JSON key")
            value[key] = item
        return value
    def invalid(value):
        raise ValueError("nonfinite JSON")
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def body(response, maximum):
    length = response.headers.get("Content-Length")
    need(length is None or (length.isdecimal() and int(length) <= maximum), "bounded HTTP declaration")
    raw = response.read(maximum + 1)
    need(len(raw) <= maximum and response.read(1) == b"", "complete bounded HTTP body")
    need(length is None or len(raw) == int(length), "HTTP declaration fully read")
    return raw

def request(path, token):
    return urllib.request.Request("https://api.github.com/repos/TrillionniumFoundation/HeptaTorch" + path,
        headers={"Authorization":"Bearer " + token, "Accept":"application/vnd.github+json",
                 "X-GitHub-Api-Version":"2022-11-28", "User-Agent":"HeptaTorch-fixed-recovery"})

def api(path, token, maximum):
    with urllib.request.build_opener(NoRedirect).open(request(path, token), timeout=30) as response:
        need(response.status == 200, "complete successful GitHub metadata")
        return decode(body(response, maximum))

def download(artifact, token, maximum):
    try:
        response = urllib.request.build_opener(NoRedirect).open(
            request("/actions/artifacts/" + str(artifact["id"]) + "/zip", token), timeout=30)
    except urllib.error.HTTPError as error:
        need(error.code == 302, "one official artifact redirect")
        location = error.headers.get("Location")
        error.close()
        parsed = urllib.parse.urlsplit(location)
        need(parsed.scheme == "https" and parsed.hostname and parsed.username is None
             and parsed.password is None and parsed.port in (None, 443)
             and parsed.hostname not in ("localhost", "127.0.0.1", "::1"), "HTTPS artifact target")
        # Never forward the GitHub token to a signed download location.
        target = urllib.request.Request(location, headers={"User-Agent":"HeptaTorch-fixed-recovery"})
        response = urllib.request.build_opener(NoRedirect).open(target, timeout=30)
    with response:
        need(response.status == 200, "whole artifact response")
        raw = body(response, maximum)
    need(len(raw) == artifact["bytes"] and hashlib.sha256(raw).hexdigest() == artifact["sha256"],
         "whole fixed recovery ZIP size and SHA256")
    return raw

def save(out, name, raw):
    path = out / name
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "whole write")
    need(path.read_bytes() == raw, "whole readback")
    return dict(path=name, **identity(raw))

def emit(value):
    raw = encode(value)
    need(len(raw) <= 524288, "unchanged512KiB console bound")
    parts = [raw[i:i+24576] for i in range(0, len(raw), 24576)] or [b""]
    meta = dict(name="original-failure-fields.json", identity=identity(raw), part_count=len(parts))
    print("HEPTATORCH_ALLOCATION_RECOVERY_V1 " + json.dumps(dict(kind="begin", **meta), sort_keys=True), flush=True)
    offset = 0
    for ordinal, part in enumerate(parts):
        print("HEPTATORCH_ALLOCATION_RECOVERY_V1 " + json.dumps(dict(kind="part", name=meta["name"],
            ordinal=ordinal, offset=offset, identity=identity(part), base64=base64.b64encode(part).decode()),
            sort_keys=True), flush=True)
        offset += len(part)
    print("HEPTATORCH_ALLOCATION_RECOVERY_V1 " + json.dumps(dict(kind="end", **meta), sort_keys=True), flush=True)

def failure_projection(value, out=None):
    """Retain only the three complete current failed-case frames, without normalization."""
    case = "typed-load-f32-moments-to-f64"
    roles = (
        ("native-a-to-reference-original-strict-result", "native", "pinned-Torch"),
        ("native-b-to-reference-original-strict-result", "native", "pinned-Torch"),
        ("native-a-to-native-b-original-strict-result", "native", "native"),
    )
    expected = ["sgd-module-tied-plain","sgd-momentum-config-retains-state","sgd-nesterov-maximize","same-group-duplicates-warning","zero-grad-held-storage","defined-grad-requires-false","state-read-does-not-sync-config","sgd-writable-state-alias","sgd-load-foreign-cast","adamw-config-retains-state","adamw-amsgrad","adamw-amsgrad-transition","adamw-load-numeric-step","ordered-groups-after-missing-lr","Module-and-optimizer-roundtrip","typed-f64-adamw-step","typed-mixed-same-group","typed-mixed-ordered-groups","typed-f64-amsgrad","typed-f64-scheduler-retains-state","typed-f64-state-alias-write-through","typed-load-f32-moments-to-f64","typed-load-f64-moments-to-f32","typed-f64-parameter-f32-step","typed-f32-parameter-f64-step","typed-default-f64-numeric-step","typed-f64-zero-grad-held","typed-mixed-ordered-failure","typed-f64-duplicate-warning","typed-mixed-module-state-roundtrip"]
    result = dict(schema="heptatorch.optimizer30.complete-current-failed-frames.v1",
        status="ENTERED", failed_case=case, pairs=[], complete_pair_bytes=0,
        pair_bytes_limit=131072, aggregate_pair_bytes_limit=393216,
        complete_original_error_bytes_limit=16384, full_original_report_retained=True,
        original_failed_workflow_reclassified=False, numerical_verdict_inferred=False,
        address_or_metadata_normalization=False, complete_retention_errors=[])
    try:
        need(type(value) is dict and value["schema"] ==
             "heptatorch.original-allocation-failure-range-recovery.v1"
             and value["status"] == "PASS_REQUIRED_ORIGINAL_MEMBERS_RECOVERED",
             "exact original complete report for targeted failed frames")
        need(type(value["members"]) is list, "complete original member population")
        for ordinal, (role, left_backend, right_backend) in enumerate(roles):
            matches = [row for row in value["members"] if row.get("role") == role]
            need(len(matches) == 1, "one complete original strict-result member for " + role)
            member = matches[0]
            need(member["status"] == "COMPLETE_ORIGINAL_MEMBER"
                 and member["complete_member_read"] is True,
                 "complete original strict-result member, never metadata-only")
            saved = member["diagnostic_projection"]
            need(type(saved) is dict
                 and saved["status"] == "FAIL_ORIGINAL_EXACT_OPTIMIZER_COMPARISON"
                 and saved["entered"] is True and saved["returned"] is False,
                 "unchanged original failed strict comparator outcome")
            error = saved["complete_original_error"]
            need(type(error) is dict and error["type"] == "ValueError"
                 and error["message"] ==
                    "Unified training source: complete exact native and original Torch comparison optimizer/" + case,
                 "exact failed original comparison error")
            frames = saved["complete_original_comparison_frames"]
            need(type(frames) is list and len(frames) == 1, "one full original compare_population frame")
            frame = frames[0]
            need(frame["function"] == "compare_population"
                 and type(frame["line"]) is int and frame["line"] == 764
                 and type(frame["filename"]) is str and frame["filename"].endswith(
                    "/tests/public_tensor_training_f64_mse_reductions_v1/original_gates/training_readback.py"),
                 "exact original comparator source frame")
            need(frame["expected"] == expected, "all original thirty ordered case names")
            prefix = frame["complete_original_partial_return"]
            need(type(prefix) is list and len(prefix) == 21
                 and [row["case"] for row in prefix] == expected[:21]
                 and all(row["exact"] is True for row in prefix),
                 "complete original passed prefix before this failed case")
            fields = {}
            for key in ("complete_current_left_case", "complete_current_right_case",
                        "complete_current_left_view", "complete_current_right_view"):
                item = frame[key]
                need(type(item) is dict and item["id"] == case,
                     "whole exact current failed case or compared view")
                fields[key] = item
            need(fields["complete_current_left_case"]["backend"] == left_backend
                 and fields["complete_current_right_case"]["backend"] == right_backend,
                 "original pair sides retained")
            selected = dict(role=role, original_member_retained=member["retained"],
                original_status=saved["status"], original_entered=saved["entered"],
                original_returned=saved["returned"], complete_original_error=error,
                original_frame=dict(function=frame["function"], filename=frame["filename"],
                    line=frame["line"], expected=frame["expected"],
                    complete_original_partial_return_identity=identity(encode(prefix)),
                    original_partial_return_case_names=[row["case"] for row in prefix]),
                **fields)
            raw = encode(selected)
            need(len(raw) <= 4194304, "selected current pair remains within original complete report bound")
            retained = None if out is None else save(out, "complete-failed-current-pair-" + str(ordinal) + ".json", raw)
            need(len(encode(error)) <= 16384, "complete original error within unchanged16KiB field bound")
            need(len(raw) <= 131072, "whole current failed-case pair exceeds explicit128KiB bound")
            need(result["complete_pair_bytes"] + len(raw) <= 393216,
                 "whole current failed-case pairs exceed explicit384KiB aggregate bound")
            result["pairs"].append(dict(complete_current_pair=selected,
                complete_value_identity=identity(raw), complete_retained_file=retained))
            result["complete_pair_bytes"] += len(raw)
        need(len(result["pairs"]) == 3, "all three original failed pairs retained completely")
        result["status"] = "COMPLETE_THREE_ORIGINAL_FAILED_CURRENT_FRAMES_ONLY"
        return result
    except BaseException as error:
        result["status"] = "FAIL_COMPLETE_ORIGINAL_CURRENT_FRAME_PROJECTION"
        result["complete_projection_error"] = dict(type=type(error).__name__, message=str(error),
            traceback_functions=[dict(function=f.name, line=f.lineno) for f in traceback.extract_tb(error.__traceback__)])
        if out is not None:
            try:
                save(out, "failed-current-frame-projection-partial.json", encode(result))
            except BaseException as retention_error:
                result["complete_retention_errors"].append(dict(type=type(retention_error).__name__,
                    message=str(retention_error)))
        raise

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated unoptimized CPython3.12")
    path = args.input.absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical input")
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "whole fixed input")
    I = decode(raw)
    need(I["schema"] == "heptatorch.optimizer30.complete-recovery-report-input.v1"
         and I["repository"] == "TrillionniumFoundation/HeptaTorch", "fixed recovery task")
    need(I["limits"] == dict(archive_bytes=8388608, report_bytes=4194304, metadata_bytes=1048576,
         console_bytes=524288, complete_field_bytes=16384, request_timeout_seconds=30), "fixed read budgets")
    out = args.output.absolute()
    need(out.parent.resolve(strict=True) == out.parent and not out.exists(), "fresh output")
    out.mkdir()
    result = dict(schema="heptatorch.optimizer30.complete-recovery-report-projection.v1", status="ENTERED",
        input=dict(path=str(path), **identity(raw)), actual_CPython=True, actual_HTTP=False,
        actual_native=False, actual_Torch=False, original_failed_workflow_reclassified=False,
        original_numeric_run_id=I["original_numeric_run_id"], qualification_granted=False,
        full_PyTorch_qualification=False, members=[], withheld_complete_fields=[])
    primary = None
    try:
        token = os.environ["GITHUB_TOKEN"]
        run = api("/actions/runs/" + str(I["run_id"]), token, 1048576)
        need(run["id"] == I["run_id"] and run["head_sha"] == I["head"]
             and run["path"] == I["workflow"] and run["run_attempt"] == I["run_attempt"]
             and run["status"] == "completed" and run["conclusion"] == "success", "exact completed recovery run")
        art = api("/actions/artifacts/" + str(I["artifact"]["id"]), token, 1048576)
        need(art["id"] == I["artifact"]["id"] and art["name"] == I["artifact"]["name"]
             and art["size_in_bytes"] == I["artifact"]["bytes"] and art["expired"] is False
             and art["digest"] == "sha256:" + I["artifact"]["sha256"]
             and art["workflow_run"]["id"] == I["run_id"]
             and art["workflow_run"]["head_sha"] == I["head"], "exact immutable recovery artifact")
        archive = download(I["artifact"], token, 8388608)
        result["actual_HTTP"] = True
        result["complete_archive_identity"] = identity(archive)
        save(out, "complete-recovery.zip", archive)
        with zipfile.ZipFile(io.BytesIO(archive)) as z:
            entries = z.infolist()
            need(len(entries) <= 200000 and len({e.filename for e in entries}) == len(entries), "unique bounded ZIP index")
            choices = [e for e in entries if e.filename == I["member_suffix"]
                       or e.filename.endswith("/" + I["member_suffix"])]
            need(len(choices) == 1, "one exact diagnostic member")
            member = choices[0]
            pure = PurePosixPath(member.filename)
            need(not pure.is_absolute() and "\\" not in member.filename and ".." not in pure.parts
                 and str(pure) == member.filename and not member.is_dir() and not (member.flag_bits & 1)
                 and member.file_size == I["report"]["bytes"] and member.file_size <= 4194304, "bounded regular report")
            with z.open(member, "r") as stream:
                report_raw = stream.read(4194305)
                need(stream.read(1) == b"", "whole original ZIP member and CRC")
            need(identity(report_raw) == {k:I["report"][k] for k in ("bytes","sha256","blob_sha")},
                 "whole report equals its prior complete console index")
        result["complete_original_report"] = save(out, "diagnostic-report.json", report_raw)
        report = decode(report_raw)
        need(report["schema"] == "heptatorch.original-allocation-failure-range-recovery.v1"
             and report["status"] == "PASS_REQUIRED_ORIGINAL_MEMBERS_RECOVERED", "exact original recovery report")
        for key in ("status","error","original_archive_complete_digest_verified","original_artifact_metadata",
                    "missing_requested_roles","unread_requested_roles"):
            result["original_reader_" + key] = report[key]
        selected = ("schema","status","backend","side","exit_code","timed_out","forced_cleanup","error","errors",
            "complete_primary","primary_present","complete_retention_errors","complete_cleanup_errors",
            "cleanup_errors","complete_comparison_failures","suite_entered","suite_returned","actual_Torch","actual_native",
            "diagnostics","failed_cases","complete_failed_cases","comparison_count","comparisons_failed")
        for original in report["members"]:
            row = {k:original[k] for k in ("role","status","archive_path","retained","original_bytes",
                "complete_member_read","refusal_reasons") if k in original}
            row["complete_selected_fields"] = {}
            values = original.get("diagnostic_projection", {})
            for key in selected:
                if key in values:
                    field = encode(values[key])
                    if len(field) <= 16384:
                        row["complete_selected_fields"][key] = values[key]
                    else:
                        result["withheld_complete_fields"].append(dict(role=original["role"], field=key, identity=identity(field)))
            if "complete_utf8" in original:
                field = original["complete_utf8"].encode()
                if len(field) <= 16384:
                    row["complete_original_stderr"] = original["complete_utf8"]
                else:
                    result["withheld_complete_fields"].append(dict(role=original["role"], field="complete_utf8", identity=identity(field)))
            result["members"].append(row)
        result["failed_current_comparison_frames"] = failure_projection(report, out)
        result["status"] = "PASS_COMPLETE_FIXED_RECOVERY_REPORT_READ_ONLY"
    except BaseException as error:
        primary = error
        result["status"] = "FAIL_COMPLETE_FIXED_RECOVERY_REPORT_READ"
        result["reader_error"] = dict(type=type(error).__qualname__,
            message=str(error) if isinstance(error, ValueError) else "Fixed report acquisition failed",
            traceback_functions=[dict(function=f.name, line=f.lineno) for f in traceback.extract_tb(error.__traceback__)])
    finally:
        save(out, "original-failure-fields.json", encode(result))
        emit(result)
    if primary is not None:
        raise RuntimeError("fixed optimizer report readback failed") from None

if __name__ == "__main__":
    main()
