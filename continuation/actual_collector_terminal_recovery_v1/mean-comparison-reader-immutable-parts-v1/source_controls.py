#!/usr/bin/env python3
"""Offline real CPython controls for the fixed ten-file immutable-parts reader."""
import argparse
import base64
import copy
import io
import json
import os
from pathlib import Path
import stat
import struct
import sys
import traceback
import types
import urllib.error
import warnings
import zipfile

PASS = "PASS_32_ACTUAL_OFFLINE_MEAN_IMMUTABLE_PART_SOURCE_CONTROLS"


def import_core(root, request_path, request_sha256):
    raw = request_path.read_bytes()
    import hashlib
    if hashlib.sha256(raw).hexdigest() != request_sha256:
        raise ValueError("fixed complete SOURCE request SHA256")
    I = json.loads(raw)
    pin = I["sources"]["program"]
    code = (root / pin["path"]).read_bytes()
    got = dict(bytes=len(code), sha256=hashlib.sha256(code).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(code)).encode() + b"\0" + code).hexdigest())
    if got != {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}:
        raise ValueError("fixed complete SOURCE core identity")
    module = types.ModuleType("actual_mean_parts_core_SOURCE")
    module.__file__ = str(root / pin["path"])
    sys.modules[module.__name__] = module
    exec(compile(code, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def context():
    return {key: os.environ[key] for key in (
        "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_SHA", "GITHUB_RUN_ID",
        "GITHUB_RUN_ATTEMPT", "GITHUB_WORKSPACE", "RUNNER_TEMP")}


def write_bytes(core, path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        core.need(stream.write(raw) == len(raw), "SOURCE_COMPLETE_INPUT_WRITE")
    got, fact = core.whole(path, max(len(raw), 1))
    core.need(got == raw, "SOURCE_COMPLETE_INPUT_READBACK")
    return dict(path=str(path), **fact)


def synthetic_originals(core, original):
    prior = copy.deepcopy(original)
    bodies, members, selected, unique = {}, [], [], {}
    for ordinal, request in enumerate(prior["requests"]):
        raw = core.encoded(dict(schema="explicit.synthetic.SOURCE.fixture",
            role="shared-public-mean-tensor" if ordinal in (2, 3) else request["role"],
            ordinal=2 if ordinal == 3 else ordinal, actual_native=False, qualification=False))
        bodies[request["role"]] = raw
        fact = core.identity(raw)
        if request["expected_identity"] is not None:
            request["expected_identity"] = fact
        member = dict(path=request["member"], kind="file", mode="0644", uid=0, gid=0,
                      mtime_ns=0, size=len(raw), sha256=fact["sha256"])
        members.append(member)
        key = (fact["blob_sha"], fact["bytes"], fact["sha256"])
        if key not in unique:
            unique[key] = "comparison-body-" + str(len(unique))
        selected.append(dict(role=request["role"], member=request["member"],
            original_member=copy.deepcopy(member), identity=fact, body_role=unique[key],
            whole_original_read_independently=True, complete_file_saved=True))
    archive = dict(path="native-evidence.tar", size=10240, sha256="12" * 32)
    manifest = dict(schema="heptatorch-evidence-archive-v1", qualification="transport-only",
                    missing_inputs=[], archive=archive, members=members)
    bodies["archive-manifest"] = core.encoded(manifest)
    bodies["archive-sums"] = (archive["sha256"] + "  native-evidence.tar\n"
        + core.identity(bodies["archive-manifest"])["sha256"] + "  manifest.json\n").encode("ascii")
    bodies["archive-report"] = core.encoded(dict(
        schema="heptatorch.public4019-unified-native.complete-archive.v1",
        status="PASS_COMPLETE_SINGLE_COMMON_BUILD_MODE_PRESERVING_ARCHIVE_READBACK",
        complete_archive=archive, complete_readback=dict(archive_sha256=archive["sha256"])))
    def fact(role, filename, parent):
        return dict(path="/explicit-synthetic-SOURCE/" + parent + "/" + filename,
                    identity=core.identity(bodies[role]))
    def pin_fact(pin):
        return dict(path="/explicit-synthetic-SOURCE/" + pin["path"],
                    identity={key: pin[key] for key in ("blob_sha", "bytes", "sha256")})
    source, program = pin_fact(core.FIXED_CONTRACT["prior_input"]), pin_fact(core.FIXED_CONTRACT["prior_program"])
    report = dict(schema="heptatorch.stopped-seven-comparison-readback.v1",
        status="PASS_COMPLETE_SIX_STOPPED_COMPARISON_READBACK",
        original_run=prior["run"], original_job=prior["job"], original_head=prior["head"],
        original_failed_run_reclassified=False, actual_native=False, actual_Torch=False,
        qualification_granted=False, full_PyTorch_qualification=False, native_requests_sent=0,
        retention_errors=[], complete_API_artifact=copy.deepcopy(prior["artifact"]),
        original_run_state=dict(id=prior["run"], head_sha=prior["head"], path=prior["workflow_path"],
            status="completed", conclusion="failure", run_attempt=prior["run_attempt"]),
        original_job_state=dict(id=prior["job"], run_id=prior["run"], head_sha=prior["head"],
            status="completed", conclusion="failure"), source_input=source, program=program,
        complete_fixed_inputs_unchanged=True, complete_fixed_inputs_after=[source, program],
        complete_PAX=dict(bytes=archive["size"], sha256=archive["sha256"]),
        original_manifest=fact("archive-manifest", "manifest.json", prior["bundle_directory"]),
        original_checksum_file=fact("archive-sums", "SHA256SUMS", prior["bundle_directory"]),
        original_archive_readback=fact("archive-report", "archive-report.json", prior["status_directory"]),
        selected_complete_records=selected, complete_archive_headers=len(members),
        complete_selected_files=6, complete_selected_bytes=sum(len(bodies[x["role"]]) for x in prior["requests"]),
        complete_unique_bodies=len(unique), complete_original_body_roles=list(unique.values()))
    bodies["readback"] = core.encoded(report)
    targets = copy.deepcopy(core.FIXED_CONTRACT["targets"])
    for target in targets:
        if target["identity"] is not None:
            target["identity"] = core.identity(bodies[target["role"]])
            target["limit"] = target["identity"]["bytes"]
    return bodies, prior, targets


def make_zip(core, bodies, targets, change=None, compression=zipfile.ZIP_STORED):
    output = io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        with zipfile.ZipFile(output, "w", compression=compression) as archive:
            for index, target in enumerate(targets):
                if change == "missing" and index == 0:
                    continue
                name = target["member"]
                if change == "unsafe" and index == 0:
                    name = "../" + name
                if change == "duplicate" and index == 0:
                    name = targets[1]["member"]
                if change == "extra" and index == 0:
                    name = "unrequested.txt"
                info = zipfile.ZipInfo(name)
                info.create_system = 3
                info.external_attr = (stat.S_IFLNK | 0o777 if change == "symlink" and index == 0
                                      else stat.S_IFREG | 0o600) << 16
                info.compress_type = compression
                archive.writestr(info, bodies[target["role"]])
    return output.getvalue()


class FakeResponse:
    def __init__(self, status, body):
        self.status, self.stream = status, io.BytesIO(body)
        self.headers = {"Content-Length": str(len(body))}
    def read(self, count):
        return self.stream.read(count)
    def close(self):
        self.stream.close()


class FakeOpener:
    def __init__(self, core, behavior=None):
        self.core, self.behavior, self.calls, self.body = core, behavior, [], None
    def open(self, request, timeout):
        C = self.core
        C.need(request.full_url.startswith(C.BLOB_API_ROOT)
               and request.get_header("Authorization") == "Bearer EXPLICIT_OFFLINE_SOURCE_TOKEN"
               and 0 < timeout <= 30, "ACTUAL_CORE_FIXED_BLOB_REQUEST")
        self.calls.append(dict(method=request.method, url=request.full_url))
        if self.behavior == "redirect":
            raise urllib.error.HTTPError(request.full_url, 302, "synthetic SOURCE redirect", {}, None)
        if request.method == "POST":
            C.need(request.full_url == C.BLOB_API_ROOT and self.body is None, "ONE_SOURCE_POST")
            value = C.decode(request.data)
            C.need(value["encoding"] == "base64", "SOURCE_ORIGINAL_BYTE_POST")
            self.body = base64.b64decode(value["content"], validate=True)
            sha = "0" * 40 if self.behavior == "post-identity" else C.identity(self.body)["blob_sha"]
            return FakeResponse(201, C.encoded(dict(sha=sha)))
        C.need(request.method == "GET" and self.body is not None
               and request.full_url == C.BLOB_API_ROOT + "/" + C.identity(self.body)["blob_sha"],
               "ONE_SOURCE_EXACT_BLOB_GET")
        raw = b"different full body" if self.behavior == "get-content" else self.body
        value = dict(sha=C.identity(self.body)["blob_sha"], size=len(self.body),
                     encoding="base64", content=base64.b64encode(raw).decode("ascii"))
        if self.behavior == "get-size":
            value["size"] = float(value["size"])
        if self.behavior == "get-base64":
            value["content"] = "A==="
        return FakeResponse(200, C.encoded(value))


def read_complete_source(core, root, I, report_path, request_pin, fixed_now):
    output = report_path.parent
    runner = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    core.need(output.resolve(strict=True) == output and runner in output.parents
              and report_path.name == "source-report.json", "COMPLETE_SAME_JOB_SOURCE_REPORT_PATH")
    raw, fact = core.whole(report_path, 1 << 20)
    report = core.decode(raw)
    core.need(report["schema"] == "heptatorch.mean-comparisons.parts.offline-source.v1"
              and report["status"] == PASS and report["complete_primary"] is None
              and report["actual_CPython"] is True and report["actual_network"] is False
              and report["archive_session_opened"] is False
              and report["actual_native"] is False and report["qualification"] is False
              and core.same_value(report["context"], context())
              and core.same_value(report["request"], request_pin)
              and core.same_value(report["fixed_inputs"], fixed_now)
              and core.same_value(report["fixed_inputs_after"], fixed_now),
              "COMPLETE_CURRENT_OFFLINE_SOURCE_AND_ALL_FIXED_INPUTS")
    names = core.FIXED_CONTRACT["source_names"]
    core.need([row["name"] for row in report["controls"]] == names
              and len(report["controls"]) == report["control_count"] == len(names) == 32,
              "ALL_32_ACTUAL_SOURCE_CONTROLS")
    expected_files = {"source-report.json"}
    facts = []
    for ordinal, row in enumerate(report["controls"]):
        core.need(row["status"] == "PASS" and row["actual_CPython"] is True
                  and row["actual_network"] is False, "WHOLE_SOURCE_CONTROL_SUCCESS")
        expected_input = output / "inputs" / ("%02d.bin" % ordinal)
        expected_control = output / "controls" / ("%02d.json" % ordinal)
        for path, recorded in ((expected_input, row["complete_input"]), (expected_control, row["complete_control"])):
            body, actual = core.whole(path, max(recorded["identity"]["bytes"], 1))
            core.need(core.same_value(dict(path=str(path), **actual), recorded),
                      "WHOLE_SOURCE_INPUT_OR_RESULT_PHYSICALLY_UNCHANGED")
            expected_files.add(path.relative_to(output).as_posix())
            facts.append(recorded)
            if path == expected_control:
                core.need(core.same_value(core.decode(body), row["value"]),
                          "WHOLE_SOURCE_CONTROL_REPORT_VALUE")
        core.need(row["value"]["name"] == row["name"] and row["value"]["status"] == "PASS",
                  "COMPLETE_EXACT_SOURCE_CONTROL_ASSOCIATION")
    actual_files, actual_dirs = set(), {"."}
    for parent, dirs, files in os.walk(output, followlinks=False):
        for name in dirs:
            path = Path(parent) / name
            core.need(path.resolve(strict=True) == path and stat.S_ISDIR(path.lstat().st_mode),
                      "SOURCE_ORDINARY_DIRECTORY")
            actual_dirs.add(path.relative_to(output).as_posix())
        for name in files:
            path = Path(parent) / name
            core.need(path.resolve(strict=True) == path and stat.S_ISREG(path.lstat().st_mode)
                      and path.lstat().st_nlink == 1, "SOURCE_ORDINARY_SINGLE_LINK_FILE")
            actual_files.add(path.relative_to(output).as_posix())
    core.need(actual_files == expected_files and len(actual_files) == 65
              and actual_dirs == {".", "inputs", "controls"}, "EXACT_COMPLETE_65_FILE_3_DIR_SOURCE_TREE")
    return dict(status="PASS_COMPLETE_32_CONTROL_STOPPED_SOURCE_READBACK",
        report_identity=core.identity(raw), report_fact=fact, complete_source_files=facts,
        control_names=names, controls=32, complete_files=65, complete_directories=3,
        context=report["context"], request=request_pin, actual_CPython_source=True,
        actual_network=False, archive_session_opened=False, actual_native=False, qualification=False)



def run(args):
    root, request_path = Path(args.repository).absolute(), Path(args.request).absolute()
    core = import_core(root, request_path, args.request_sha256)
    core.need("HEPTA_IMMUTABLE_PART_TOKEN" not in os.environ, "SOURCE_HAS_NO_NETWORK_TOKEN")
    I, prior, request_pin, fixed_before, unused_bodies = core.input_contract(
        root, request_path, args.request_sha256)
    core.need(root / I["sources"]["controls"]["path"] == Path(__file__).resolve(strict=True),
              "ACTUAL_COMPLETE_SOURCE_CONTROL_PROGRAM")
    output = Path(args.output).absolute()
    runner = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    core.need(runner in output.parents, "SOURCE_IN_REAL_RUNNER_TEMP")
    output = core.fresh_output(output, root)
    report = dict(schema="heptatorch.mean-comparisons.parts.offline-source.v1", status="ENTERED",
        context=context(), request=request_pin, fixed_inputs=fixed_before,
        fixed_inputs_after=None, actual_CPython=True, actual_network=False,
        archive_session_opened=False, actual_native=False, qualification=False,
        synthetic_fixture_data_explicit=True, controls=[], control_count=0, complete_primary=None)
    try:
        bodies, fixture_prior, targets = synthetic_originals(core, prior)
        valid_zip = make_zip(core, bodies, targets)
        expected_zip = {key: core.identity(valid_zip)[key] for key in ("bytes", "sha256")}
        cases = {}
        def add(name, raw, action, expected=None):
            core.need(name not in cases, "UNIQUE_ACTUAL_SOURCE_CASE")
            cases[name] = (raw, action, expected)
        def positive_zip():
            b, selected, headers = core.unpack_bundle(valid_zip, expected_zip, targets)
            value = core.validate_original_records(b, fixture_prior)
            core.need(len(b) == len(selected) == len(headers) == 10
                      and value["status"].startswith("PASS_"), "ACTUAL_ALL_TEN_ZIP_AND_SEMANTIC_CHECK")
            core.need(b["public-mean-tensor-a"] == b["public-mean-tensor-b"]
                      and len({core.identity(b[row["role"]])["sha256"] for row in fixture_prior["requests"]}) == 5,
                      "COMPLETE_SHARED_ORIGINAL_BODY_TWO_ROLES_NOT_DROPPED")
            return dict(whole_original_identities=[row["identity"] for row in selected], files=10,
                        six_distinct_roles=True, five_complete_unique_synthetic_comparisons=True)
        add("exact-ten-original-files-and-all-joins", valid_zip, positive_zip)
        def original_pins():
            unused_i, original, pin, facts, unused = core.input_contract(root, request_path, args.request_sha256)
            core.need(core.same_value(pin, request_pin) and core.same_value(facts, fixed_before)
                      and sum(row["expected_identity"] is not None for row in original["requests"]) == 2,
                      "ALL_REAL_ORIGINAL_PRODUCER_FILES_AND_TWO_CAPTURED_IDENTITIES")
            return dict(complete_inputs=facts, original_requests=original["requests"],
                        actual_original_artifact_read=False)
        add("all-original-source-identity-pins", core.encoded(I), original_pins)
        def roundtrip(raw, behavior=None, spent=False):
            opener = FakeOpener(core, behavior)
            receipt = dict(blob_requests_per_method_max=1, blob_POSTs=1 if spent else 0, blob_GETs=0)
            value = core.immutable_blob_roundtrip(raw, "EXPLICIT_OFFLINE_SOURCE_TOKEN",
                opener, receipt, core.time.monotonic() + 30)
            core.need(len(opener.calls) == 2 and receipt["blob_POSTs"] == receipt["blob_GETs"] == 1,
                      "EXACT_REAL_FUNCTION_ONE_POST_ONE_GET_MOCK_TRANSPORT")
            return dict(receipt=value, complete_synthetic_requests=opener.calls, counts=receipt)
        def empty():
            pieces = core.split_blob_parts(b"")
            core.need(len(pieces) == 1 and pieces[0]["raw"] == b"" and pieces[0]["offset"] == 0
                      and pieces[0]["identity"] == core.identity(b""), "EMPTY_ORIGINAL_COMPLETE_PART")
            return roundtrip(b"")
        add("zero-byte-generic-part-roundtrip", b"", empty)
        utf8 = b"a" * 399999 + "\u20ac\U0001f600\u6d4b\u8bd5".encode("utf-8") + b"z" * 400001
        def boundary():
            parts = core.split_blob_parts(utf8)
            core.need(len(parts) == 3 and b"".join(p["raw"] for p in parts) == utf8
                      and all(p["identity"]["bytes"] <= 400000 for p in parts)
                      and all(p["raw"].decode("utf-8").encode("utf-8") == p["raw"] for p in parts),
                      "REAL_MULTIBYTE_PART_FUNCTION_COMPLETE_BOUNDARIES")
            return dict(parts=[{k:p[k] for k in ("ordinal", "offset", "identity")} for p in parts],
                        complete_identity=core.identity(utf8))
        add("multibyte-UTF8-boundaries-and-whole-reconstruction", utf8, boundary)
        add("immutable-blob-complete-POST-GET", b"whole original bytes\n",
            lambda: roundtrip(b"whole original bytes\n"))
        for name, change, expected in (
                ("duplicate-ZIP-name-rejected", "duplicate", "ZIP_DUPLICATE_MEMBER_PATH"),
                ("unsafe-ZIP-path-rejected", "unsafe", "ZIP_MEMBER_PATH_INVALID"),
                ("extra-ZIP-member-rejected", "extra", "ZIP_CLOSED_EXACT_TEN_MEMBERS_REQUIRED"),
                ("missing-ZIP-member-rejected", "missing", "ZIP_CLOSED_EXACT_TEN_MEMBERS_REQUIRED"),
                ("symlink-ZIP-member-rejected", "symlink", "ZIP_SYMLINK_OR_SPECIAL_MEMBER")):
            raw = make_zip(core, bodies, targets, change)
            fact = {key: core.identity(raw)[key] for key in ("bytes", "sha256")}
            add(name, raw, lambda raw=raw, fact=fact: core.unpack_bundle(raw, fact, targets), expected)
        bad_digest = dict(expected_zip, sha256="0" * 64)
        add("whole-ZIP-digest-rejected", valid_zip,
            lambda: core.unpack_bundle(valid_zip, bad_digest, targets), "WHOLE_ARCHIVE_IDENTITY_MISMATCH")
        crc = bytearray(valid_zip)
        with zipfile.ZipFile(io.BytesIO(valid_zip)) as archive:
            item = archive.getinfo(targets[1]["member"])
            name_len, extra_len = struct.unpack_from("<HH", valid_zip, item.header_offset + 26)
            at = item.header_offset + 30 + name_len + extra_len
            core.need(item.file_size > 0, "NONEMPTY_CRC_SOURCE_TARGET")
        crc[at] ^= 1
        crc = bytes(crc)
        crc_fact = {key:core.identity(crc)[key] for key in ("bytes", "sha256")}
        add("ZIP-CRC-rejected", crc, lambda: core.unpack_bundle(crc, crc_fact, targets), "CRC")
        limited = copy.deepcopy(targets)
        limited[1]["limit"] = len(bodies[targets[1]["role"]]) - 1
        add("per-member-limit-rejected", valid_zip,
            lambda: core.unpack_bundle(valid_zip, expected_zip, limited), "ZIP_EXACT_TARGET_SIZE_OR_COMPRESSION")
        large_body = b"x" * 7000000
        large = {target["role"]:large_body for target in targets}
        large_targets = [dict(target, identity=None, limit=len(large_body)) for target in targets]
        large_zip = make_zip(core, large, large_targets, compression=zipfile.ZIP_DEFLATED)
        large_fact = {key:core.identity(large_zip)[key] for key in ("bytes", "sha256")}
        add("total-byte-limit-rejected", large_zip,
            lambda: core.unpack_bundle(large_zip, large_fact, large_targets), "TEN_TARGET_TOTAL_BYTE_BOUND")
        nonutf = dict(bodies)
        nonutf[targets[0]["role"]] = b"\xff"
        nonutf_zip = make_zip(core, nonutf, targets)
        nonutf_fact = {key:core.identity(nonutf_zip)[key] for key in ("bytes", "sha256")}
        add("non-UTF8-original-rejected", nonutf_zip,
            lambda: core.unpack_bundle(nonutf_zip, nonutf_fact, targets), "TARGET_NOT_STRICT_UTF8")
        incorrect = copy.deepcopy(targets)
        incorrect[2]["identity"]["sha256"] = "0" * 64
        add("selected-original-identity-rejected", valid_zip,
            lambda: core.unpack_bundle(valid_zip, expected_zip, incorrect), "WHOLE_TARGET_IDENTITY_MISMATCH")
        def semantic(name, transform, boundary):
            changed, p = copy.deepcopy(bodies), copy.deepcopy(fixture_prior)
            transform(changed, p)
            data = core.encoded(dict(prior_input=p, files={key:base64.b64encode(value).decode("ascii")
                                                        for key,value in changed.items()}))
            add(name, data, lambda changed=changed,p=p: core.validate_original_records(changed,p), boundary)
        def change_report(changed, edit):
            value = core.decode(changed["readback"])
            edit(value)
            changed["readback"] = core.encoded(value)
        semantic("readback-selected-member-rejected",
            lambda b,p: change_report(b,lambda v:v["selected_complete_records"][0].update(member="wrong/member")),
            "ENTIRE_SELECTED_ORDER_MATCHES_ORIGINAL_MANIFEST")
        semantic("readback-selected-role-duplicate-rejected",
            lambda b,p: change_report(b,lambda v:v["selected_complete_records"][1].update(
                role=v["selected_complete_records"][0]["role"])), "SIX_UNIQUE_SELECTED_REPORT_ROWS")
        def wrong_manifest(b,p):
            m=core.decode(b["archive-manifest"])
            m["members"][0]["sha256"]="0"*64
            b["archive-manifest"]=core.encoded(m)
            b["archive-sums"]=(m["archive"]["sha256"]+"  native-evidence.tar\n"
                +core.identity(b["archive-manifest"])["sha256"]+"  manifest.json\n").encode("ascii")
            def fix(v):
                v["original_manifest"]["identity"]=core.identity(b["archive-manifest"])
                v["original_checksum_file"]["identity"]=core.identity(b["archive-sums"])
            change_report(b,fix)
        semantic("manifest-selected-identity-rejected",wrong_manifest,"SELECTED_WHOLE_BODY_IDENTITY_AND_MANIFEST_JOIN")
        semantic("two-prior-INDEX-identities-rejected",
            lambda b,p:p["requests"][2]["expected_identity"].update(sha256="0"*64), "TWO_ORIGINAL_INDEX_IDENTITIES")
        semantic("original-checksums-rejected",lambda b,p:b.update({"archive-sums":b"wrong\n"}),
                 "EXACT_ORIGINAL_TWO_CHECKSUM_LINES")
        def wrong_archive(b,p):
            value=core.decode(b["archive-report"])
            value["complete_archive"]["sha256"]="0"*64
            b["archive-report"]=core.encoded(value)
        semantic("original-archive-report-rejected",wrong_archive,"ORIGINAL_ARCHIVE_REPORT_COMPLETE_JOIN")
        semantic("prior-reader-input-identity-rejected",
            lambda b,p:change_report(b,lambda v:v["source_input"]["identity"].update(sha256="0"*64)),
            "PRIOR_READER_SOURCE_WHOLE_IDENTITY")
        semantic("retention-errors-rejected",
            lambda b,p:change_report(b,lambda v:v["retention_errors"].append(dict(message="explicit synthetic failure"))),
            "WHOLE_ORIGINAL_SUCCESSFUL_READER_NOT_NATIVE_QUALIFICATION")
        for name,behavior,boundary_text in (
                ("blob-POST-identity-rejected","post-identity","BLOB_CREATE_WHOLE_OBJECT_IDENTITY"),
                ("blob-GET-content-rejected","get-content","BLOB_GET_WHOLE_ORIGINAL_BYTES_AND_THREE_IDENTITIES"),
                ("blob-GET-size-rejected","get-size","BLOB_GET_COMPLETE_METADATA"),
                ("blob-GET-base64-rejected","get-base64","BLOB_GET_BASE64_INVALID"),
                ("blob-HTTP-redirect-rejected","redirect","BLOB_POST_HTTP_STATUS_302")):
            add(name, core.encoded(dict(behavior=behavior,synthetic_body="whole bytes")),
                lambda behavior=behavior:roundtrip(b"whole bytes",behavior),boundary_text)
        add("no-retries-after-budget-rejected",b"already spent one POST",
            lambda:roundtrip(b"whole bytes",spent=True),"BLOB_POST_BUDGET_NO_RETRY")
        def storage():
            request,host=core.storage_request("https://objects.githubusercontent.com/a?synthetic_signed_value=1",
                                             core.FIXED_CONTRACT["policy"])
            core.need(host=="objects.githubusercontent.com" and request.get_header("Authorization") is None
                      and request.get_header("Cookie") is None
                      and core.NoRedirect().redirect_request(request,None,302,"synthetic",{},
                          "https://objects.githubusercontent.com/b") is None,
                      "ACTUAL_CLOSED_CREDENTIAL_FREE_STORAGE_AND_NO_AUTOMATIC_REDIRECT")
            for url in ("http://objects.githubusercontent.com/a","https://evil.example/a",
                        "https://user:password@objects.githubusercontent.com/a"):
                caught=False
                try:core.storage_request(url,core.FIXED_CONTRACT["policy"])
                except core.ReaderError:caught=True
                core.need(caught,"ACTUAL_UNSAFE_STORAGE_REQUEST_REFUSED")
            return dict(host=host,Authorization_present=False,Cookie_present=False,signed_URL_retained=False)
        add("token-free-storage-request",b"closed synthetic HTTPS request policy",storage)
        def console():
            raw=core.encoded(dict(complete_manifest="x"*40000))
            stream,frame=core.manifest_frames(raw,dict(explicit_SOURCE=True),"12"*24)
            core.need(len(stream)+frame["reserved_bytes"]<=2097152,"WHOLE_CONSOLE_PREFLIGHT")
            try:core.manifest_frames(raw,dict(explicit_SOURCE=True),"12"*24,budget=100,reserve=0)
            except core.ReaderError as error:
                core.need("COMPLETE_FRAME_STREAM_EXCEEDS_CONSOLE_BUDGET" in str(error),"EXACT_CONSOLE_REFUSAL")
            else:raise core.ReaderError("MISSING_CONSOLE_REFUSAL")
            return frame
        add("complete-console-budget-preflight",b"exact complete synthetic manifest budget",console)
        names=core.FIXED_CONTRACT["source_names"]
        core.need(set(cases)==set(names) and len(cases)==32,"ALL_FIXED_OFFLINE_SOURCE_CASES")
        for ordinal,name in enumerate(names):
            raw,action,expected=cases[name]
            input_fact=write_bytes(core,output/"inputs"/("%02d.bin"%ordinal),raw)
            caught=None
            try:
                result=action()
            except core.ReaderError as error:
                if expected is None:
                    raise
                core.need(expected in str(error),"EXACT_ORIGINAL_REFUSAL_BOUNDARY_"+name)
                caught=dict(type=type(error).__name__,code=str(error))
                result=None
            core.need((caught is None)==(expected is None),"REAL_POSITIVE_OR_REQUIRED_REFUSAL_"+name)
            value=dict(name=name,status="PASS",kind="positive" if expected is None else "refusal",
                expected_refusal=expected,actual_refusal=caught,complete_result=result,
                actual_CPython=True,actual_network=False,synthetic_fixture_data=True,
                actual_native=False,qualification=False)
            control_fact=write_bytes(core,output/"controls"/("%02d.json"%ordinal),core.encoded(value))
            report["controls"].append(dict(name=name,status="PASS",actual_CPython=True,
                actual_network=False,value=value,complete_input=input_fact,complete_control=control_fact))
        unused_i,unused_p,after_pin,after_facts,unused_b=core.input_contract(
            root,request_path,args.request_sha256)
        core.need(core.same_value(after_pin,request_pin) and core.same_value(after_facts,fixed_before),
                  "ALL_REAL_SOURCE_FILES_UNCHANGED")
        report["fixed_inputs_after"]=after_facts
        report["control_count"]=len(report["controls"])
        report["status"]=PASS
    except BaseException as error:
        report["status"]="FAIL_ACTUAL_OFFLINE_MEAN_PART_SOURCE_CONTROLS"
        report["complete_primary"]=dict(type=type(error).__name__,message=str(error),
                                       traceback="".join(traceback.format_exception(error)))
    write_bytes(core,output/"source-report.json",core.encoded(report))
    if report["status"]==PASS:
        read_complete_source(core,root,I,output/"source-report.json",request_pin,fixed_before)
    summary=dict(status=report["status"],controls=report["control_count"],
        complete_primary=report["complete_primary"],actual_network=False,
        archive_session_opened=False,actual_native=False,qualification=False)
    core.need(len(core.encoded(summary)) <= core.CONSOLE_RESERVE, "BOUNDED_COMPLETE_SOURCE_PRIMARY")
    print(json.dumps(summary,sort_keys=True),flush=True)
    if report["status"]!=PASS:
        raise RuntimeError("complete offline SOURCE failure retained")
    return report


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",required=True)
    parser.add_argument("--request",required=True)
    parser.add_argument("--request-sha256",required=True)
    parser.add_argument("--output",required=True)
    run(parser.parse_args())


if __name__=="__main__":
    main()
