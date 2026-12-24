#!/usr/bin/env python3
"""Read one new failed-reader artifact exactly once; no old artifact or log access."""
import argparse
import datetime
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import platform
import ssl
import stat
import subprocess
import sys
import time
import types
import urllib.error
import urllib.parse
import urllib.request

PREFIX = "continuation/actual_collector_terminal_recovery_v1/mean-comparison-nested-zip-diagnostic-v1/workflow-v1/"
MAX_ARCHIVE = 3972427
FIELDS = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_WORKSPACE", "RUNNER_TEMP")

class ReaderError(Exception):
    pass


def need(condition, code):
    if not condition:
        raise ReaderError(code)


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def decode(raw):
    def pairs(rows):
        out = {}
        for key, value in rows:
            need(key not in out, "DUPLICATE_JSON_KEY")
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ReaderError("NONFINITE_JSON")))


def whole(path, limit=MAX_ARCHIVE + 65536):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "INPUT_SYMLINK_OR_NONCANONICAL")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= limit, "INPUT_NOT_BOUNDED_REGULAR_SINGLE_LINK")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read(limit + 1)
        eof = stream.read(1)
        finished = os.fstat(stream.fileno())
    after = path.lstat()
    need(eof == b"" and len(raw) == before.st_size <= limit
         and all(tuple(getattr(s, k) for k in FIELDS) == tuple(getattr(before, k) for k in FIELDS)
                 for s in (opened, finished, after)), "INPUT_EOF_OR_PHYSICAL_CUSTODY_CHANGED")
    return raw, dict(identity=identity(raw), physical={k: getattr(after, k) for k in FIELDS},
                     complete_EOF=True)


def save(path, raw):
    raw = raw if type(raw) is bytes else encoded(raw)
    with Path(path).open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    actual, _ = whole(path, max(len(raw), 1))
    need(actual == raw, "OUTPUT_WHOLE_READBACK_MISMATCH")
    return identity(raw)


def fresh_output(path, repository):
    path = Path(path).absolute()
    need(path.resolve(strict=False) == path and not path.exists()
         and path != repository and repository not in path.parents,
         "OUTPUT_NOT_FRESH_CANONICAL_OUTSIDE_REPOSITORY")
    path.mkdir(parents=True, exist_ok=False)
    return path


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        return None


def storage_request(location, policy):
    parsed = urllib.parse.urlsplit(location)
    host = parsed.hostname
    need(parsed.scheme == "https" and host is not None and parsed.username is None
         and parsed.password is None and parsed.fragment == ""
         and parsed.port in (None, 443), "STORAGE_REDIRECT_NOT_SAFE_HTTPS")
    need(host in policy["allowed_storage_exact_hostnames"]
         or any(host.endswith(suffix) and host != suffix[1:]
                for suffix in policy["allowed_storage_hostname_suffixes"]),
         "STORAGE_REDIRECT_HOST_NOT_ALLOWED")
    request = urllib.request.Request(location, headers={"Accept": "application/zip",
        "User-Agent": "HeptaTorch fixed single-session artifact reader"}, method="GET")
    need(request.get_header("Authorization") is None and request.get_header("Cookie") is None,
         "STORAGE_REQUEST_MUST_HAVE_NO_CREDENTIAL_HEADERS")
    return request, host


def safe_error(error):
    if isinstance(error, ReaderError):
        return dict(type="ReaderError", code=str(error))
    if isinstance(error, urllib.error.HTTPError):
        return dict(type="HTTPError", status=int(error.code))
    return dict(type=type(error).__name__, code="UNEXPECTED_FAILURE_NO_SENSITIVE_EXCEPTION_TEXT")


def bounded_response(response, output, receipt, deadline):
    chunks, count, eof = [], 0, False
    with (output / "archive-download.zip").open("xb") as stream:
        try:
            while True:
                need(time.monotonic() < deadline, "ARTIFACT_WALL_DEADLINE")
                part = response.read(min(65536, MAX_ARCHIVE + 1 - count))
                if not part:
                    break
                stream.write(part)
                chunks.append(part)
                count += len(part)
                need(count <= MAX_ARCHIVE, "ARTIFACT_EXCEEDS_FIXED_ARCHIVE_LIMIT")
            need(response.read(1) == b"", "ARTIFACT_NETWORK_EOF_CHANGED")
            eof = True
        finally:
            stream.flush()
            os.fsync(stream.fileno())
            receipt["download_bytes_received"] = count
            receipt["download_complete_EOF"] = eof
    raw = b"".join(chunks)
    stored, _ = whole(output / "archive-download.zip", MAX_ARCHIVE + 1)
    need(raw == stored and eof, "ARTIFACT_DOWNLOAD_WHOLE_FILE_READBACK")
    receipt["download_identity"] = identity(raw)
    return raw


def download_once(request, output, receipt, token, deadline):
    need(type(token) is str and len(token) > 0, "ACTIONS_READ_AND_IMMUTABLE_BLOB_WRITE_TOKEN_REQUIRED")
    url = "https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/17746913177/zip"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect(),
        urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    api = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "Authorization": "Bearer " + token,
        "User-Agent": "HeptaTorch fixed single-session artifact reader"}, method="GET")
    timeout = request["limits"]["network_socket_seconds"]
    receipt["API_request_started_UTC"] = utc()
    receipt["API_endpoint"] = url
    save(output / "API-request-intent.json", dict(session_id=request["session_id"],
         artifact_id=17746913177, fixed_endpoint=url, method="GET", started_UTC=receipt["API_request_started_UTC"],
         Authorization_present=True, Authorization_value_retained=False, automatic_redirects=False,
         request_budget=1, retries=0))
    response = None
    location = None
    try:
        try:
            receipt["API_requests"] = 1
            receipt["API_dispatch_UTC"] = utc()
            response = opener.open(api, timeout=timeout)
            receipt["API_status"] = int(response.status)
            need(response.status == 200, "API_UNEXPECTED_NONREDIRECT_STATUS")
        except urllib.error.HTTPError as error:
            receipt["API_status"] = int(error.code)
            try:
                if error.code not in (302, 307):
                    raise ReaderError("API_HTTP_STATUS_" + str(int(error.code))) from None
                location = error.headers.get("Location")
                need(type(location) is str and location, "API_REDIRECT_LOCATION_MISSING")
            finally:
                error.close()
        receipt["API_request_finished_UTC"] = utc()
        del token
        need(location is not None and response is None, "EXACT_ONE_API_REDIRECT_REQUIRED")
        if location is not None:
            need(response is None and time.monotonic() < deadline, "ONE_REDIRECT_AND_DEADLINE")
            public, host = storage_request(location, request["policy"])
            receipt["storage_host"] = host
            receipt["storage_Authorization_present"] = False
            receipt["storage_request_started_UTC"] = utc()
            save(output / "storage-request-intent.json", dict(session_id=request["session_id"],
                 storage_host=host, scheme="https", method="GET", request_budget=1,
                 started_UTC=receipt["storage_request_started_UTC"], Authorization_present=False,
                 Cookie_present=False, signed_URL_or_query_retained=False, automatic_redirects=False))
            location = None
            try:
                receipt["storage_requests"] = 1
                receipt["storage_dispatch_UTC"] = utc()
                response = opener.open(public, timeout=min(timeout, max(0.1, deadline - time.monotonic())))
                receipt["storage_status"] = int(response.status)
                need(response.status == 200, "STORAGE_UNEXPECTED_STATUS")
            except urllib.error.HTTPError as error:
                status = int(error.code)
                error.close()
                raise ReaderError("STORAGE_HTTP_STATUS_" + str(status)) from None
        need(response is not None, "ARTIFACT_RESPONSE_REQUIRED")
        declared = response.headers.get("Content-Length")
        if declared is not None:
            need(declared.isdecimal() and int(declared) == request["artifact"]["archive_bytes"],
                 "ARTIFACT_CONTENT_LENGTH_MISMATCH")
        raw = bounded_response(response, output, receipt, deadline)
        need(time.monotonic() < deadline, "ARTIFACT_WALL_DEADLINE")
        return raw
    finally:
        if response is not None:
            response.close()
        receipt["network_finished_UTC"] = utc()


def fixed_pin(pin):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
         and type(pin["path"]) is str and str(PurePosixPath(pin["path"])) == pin["path"]
         and not PurePosixPath(pin["path"]).is_absolute()
         and all(part not in ("", ".", "..") for part in pin["path"].split("/"))
         and type(pin["bytes"]) is int and pin["bytes"] >= 0
         and type(pin["blob_sha"]) is str and len(pin["blob_sha"]) == 40
         and type(pin["sha256"]) is str and len(pin["sha256"]) == 64
         and all(c in "0123456789abcdef" for c in pin["blob_sha"] + pin["sha256"]),
         "FIXED_COMPLETE_FOUR_FIELD_PIN")
    return pin


def read_fixed(root, pin):
    fixed_pin(pin)
    raw, fact = whole(root / pin["path"], max(pin["bytes"], 1))
    need(same_value(identity(raw), {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}),
         "COMPLETE_FIXED_SOURCE_IDENTITY")
    return raw, dict(pin=pin, **fact)


def same_value(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return set(left) == set(right) and all(same_value(left[key], right[key]) for key in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(same_value(a, b) for a, b in zip(left, right))
    return left == right



FIXED_CONTRACT = json.loads(r'''{"schema":"heptatorch.mean-nested-diagnostic.single-new-artifact-contract.v1","session_id":"mean-failed-reader515297-artifact17746913177-nested-offline-v1","repository":"TrillionniumFoundation/HeptaTorch","branch":"refs/heads/hia/continuation-20261215","origin":{"run_id":51529793522,"job_id":159253152104,"head":"febc09c56e84531f617edd3a8009993a46a9cda8","run_attempt":1,"workflow":{"path":".github/workflows/hia-stopped-mean-comparison-immutable-parts.yml","blob_sha":"a04e30fdb86559290e9ce9ef205f4d689d549c8c","bytes":9926,"sha256":"9f7a165818ffd4841bd6f2960becfb98045c6c808dd22b3dc30849d4d51415ab"},"run_conclusion":"failure","job_conclusion":"failure"},"artifact":{"id":17746913177,"name":"mean-comparison-ten-immutable-parts-51529793522-1","archive_bytes":3972427,"archive_sha256":"d55c4357d2605e53b86fd118a7d96c8ac149c1542d936a5ba269ea4133b05afc"},"nested_saved_member":{"member":"capture/archive-download.zip","archive_bytes":3887557,"archive_sha256":"5d3c77492a27c35ec11c8b2295035ce6ef64ade3ad5f3f1f740c033fe0f51fbe","old_artifact_id":17740057012,"old_artifact_or_logs_must_not_be_requested":true},"limits":{"archive_bytes":3972427,"network_socket_seconds":30,"network_wall_seconds":900,"console_rendered_bytes":2097152},"policy":{"api_requests_max":1,"storage_redirect_requests_max":1,"automatic_retries":0,"require_one_storage_redirect":true,"HTTPS_only":true,"cross_host_Authorization":false,"allowed_storage_hostname_suffixes":[".blob.core.windows.net",".actions.githubusercontent.com"],"allowed_storage_exact_hostnames":["objects.githubusercontent.com"],"refs_or_trees_or_commits_written":false,"immutable_blob_writes":false,"source_artifact_data_executed":false,"old_log_and_archive_budgets_reopened":false},"metadata_review":{"path":"continuation/actual_collector_terminal_recovery_v1/mean-immutable-failure-headers-v1/new-artifact-metadata-review.json","blob_sha":"29d380cc10e770ad389a4defdd8eed3a81a5ec0b","bytes":7733,"sha256":"60a88cb0ae5d3837ab3faa502c7fad6ed84b7f5157b00bf7bc289bd9af33fc22"},"qualification":false}''')
REQUIRED_SOURCE_ROLES = ("download", "offline", "diagnostic_controls", "package_input", "emitter", "original_emitter", "metadata")


def current_input(args):
    root = Path(args.repository).absolute()
    need(root.resolve(strict=True) == root == Path.cwd()
         and root == Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True),
         "EXACT_CURRENT_CHECKOUT_AND_CWD")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and __debug__ and sys.flags.optimize == 0 and platform.machine() == "aarch64",
         "ACTUAL_ARM_CPYTHON312_ISOLATED")
    public = {key: os.environ[key] for key in PUBLIC_FIELDS}
    need(public["GITHUB_ACTIONS"] == "true"
         and public["GITHUB_REPOSITORY"] == FIXED_CONTRACT["repository"]
         and public["GITHUB_REF"] == FIXED_CONTRACT["branch"]
         and public["GITHUB_WORKFLOW"] == "Recover mean reader nested ZIP diagnostics"
         and public["GITHUB_JOB"] == "mean_nested_diagnostic"
         and public["GITHUB_RUN_ATTEMPT"] == "1"
         and public["GITHUB_RUN_ID"].isdecimal() and int(public["GITHUB_RUN_ID"]) > 0
         and len(public["GITHUB_SHA"]) == 40
         and all(c in "0123456789abcdef" for c in public["GITHUB_SHA"]),
         "EXACT_NEW_JOB_CONTEXT_AND_FIRST_ATTEMPT")
    git = subprocess.run(["/usr/bin/git", "-C", str(root), "rev-parse", "HEAD"],
        cwd=root, env={"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"},
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=10)
    need(git.returncode == 0 and git.stdout == (public["GITHUB_SHA"] + "\n").encode("ascii")
         and git.stderr == b"", "ACTUAL_CURRENT_DETACHED_HEAD")
    path = Path(args.input).absolute()
    need(path == root / PREFIX / "workflow-input.json", "EXACT_WORKFLOW_INPUT_PATH")
    raw, fact = whole(path, 1 << 20)
    need(identity(raw)["sha256"] == args.input_sha256, "COMPLETE_WORKFLOW_INPUT_SHA256")
    I = decode(raw)
    need(type(I) is dict and set(I) == {"schema", "contract", "sources"}
         and I["schema"] == "heptatorch.mean-nested-diagnostic.workflow-input.v1"
         and same_value(I["contract"], FIXED_CONTRACT)
         and type(I["sources"]) is dict
         and set(REQUIRED_SOURCE_ROLES).issubset(I["sources"])
         and all(type(role) is str and (role in REQUIRED_SOURCE_ROLES or role.startswith("package:"))
                 for role in I["sources"]), "EXACT_NEW_ARTIFACT_INPUT")
    need(len({fixed_pin(pin)["path"] for pin in I["sources"].values()}) == len(I["sources"]),
         "ONE_FIXED_IDENTITY_PER_SOURCE_PATH")
    need(same_value(I["sources"]["metadata"], FIXED_CONTRACT["metadata_review"]),
         "EXACT_REVIEWED_NEW_ARTIFACT_METADATA")
    bodies, facts = {}, {}
    for role in I["sources"]:
        bodies[role], facts[role] = read_fixed(root, I["sources"][role])
        if I["sources"][role]["path"].endswith(".py"):
            compile(bodies[role], str(root / I["sources"][role]["path"]), "exec",
                    dont_inherit=True, optimize=0)
    need(I["sources"]["download"]["path"] == PREFIX + "download_once.py"
         and root / I["sources"]["download"]["path"] == Path(__file__).resolve(strict=True),
         "EXACT_RUNNING_DOWNLOAD_PROGRAM")
    pin = dict(path=PREFIX + "workflow-input.json", **identity(raw))
    return root, I, pin, dict(input=fact, sources=facts, public_context=public), bodies


def source_files(root):
    rows = []
    for base, dirs, names in os.walk(root, followlinks=False):
        dirs.sort()
        names.sort()
        for name in dirs:
            path = Path(base) / name
            need(path.resolve(strict=True) == path and stat.S_ISDIR(path.lstat().st_mode),
                 "SOURCE_TREE_ORDINARY_DIRECTORY")
        for name in names:
            path = Path(base) / name
            raw, fact = whole(path, MAX_ARCHIVE + 1)
            rows.append(dict(path=path.relative_to(root).as_posix(), **fact))
    return rows


def download_source(args):
    root, I, pin, before, unused_bodies = current_input(args)
    need("HEPTA_NESTED_ARTIFACT_TOKEN" not in os.environ, "SOURCE_HAS_NO_DOWNLOAD_TOKEN")
    runner = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output = Path(args.output).absolute()
    need(runner in output.parents, "SOURCE_WITHIN_REAL_RUNNER_TEMP")
    output = fresh_output(output, root)
    report = dict(schema="heptatorch.mean-nested-diagnostic.download-source.v1",
        status="ENTERED", input=pin, before=before, controls=[], network_requests=0,
        source_artifact_data_executed=False, old_archive_or_logs_reopened=False)
    failure = None
    try:
        request, host = storage_request("https://objects.githubusercontent.com/complete?signature=SOURCE_ONLY",
                                       FIXED_CONTRACT["policy"])
        need(host == "objects.githubusercontent.com"
             and request.get_header("Authorization") is None
             and request.get_header("Cookie") is None, "SOURCE_STORAGE_HEADERS")
        report["controls"].append(dict(name="token-free-storage-request", status="PASS"))
        for name, url in [
            ("reject-http", "http://objects.githubusercontent.com/complete"),
            ("reject-credentials", "https://u:p@objects.githubusercontent.com/complete"),
            ("reject-fragment", "https://objects.githubusercontent.com/complete#x"),
            ("reject-host", "https://example.invalid/complete"),
            ("reject-port", "https://objects.githubusercontent.com:444/complete"),
        ]:
            caught = None
            try:
                storage_request(url, FIXED_CONTRACT["policy"])
            except ReaderError as error:
                caught = safe_error(error)
            need(caught is not None, "SOURCE_UNSAFE_STORAGE_REFUSED")
            report["controls"].append(dict(name=name, status="PASS", rejection=caught))

        class Response(io.BytesIO):
            def __init__(self, raw, declared=True):
                super().__init__(raw)
                self.status = 200
                self.headers = {"Content-Length": str(len(raw))} if declared else {}

        cases = [
            ("complete-exact-API-and-storage", 302, 200, MAX_ARCHIVE, True, False, None),
            ("API-403-no-retry", 403, 200, 0, True, False, "API_HTTP_STATUS_403"),
            ("storage-500-no-retry", 302, 500, 0, True, False, "STORAGE_HTTP_STATUS_500"),
            ("oversize-complete-failure-prefix", 302, 200, MAX_ARCHIVE + 1, False, False,
             "ARTIFACT_EXCEEDS_FIXED_ARCHIVE_LIMIT"),
            ("expired-before-storage", 302, 200, 0, True, True, "ONE_REDIRECT_AND_DEADLINE"),
            ("wrong-content-length", 302, 200, 17, True, False, "ARTIFACT_CONTENT_LENGTH_MISMATCH"),
            ("API-200-must-not-bypass-redirect", 200, 200, 0, True, False,
             "EXACT_ONE_API_REDIRECT_REQUIRED"),
            ("storage-302-must-not-follow", 302, 302, 0, True, False, "STORAGE_HTTP_STATUS_302"),
        ]

        for ordinal, (name, api_status, storage_status, size, declared, expired, expected) in enumerate(cases):
            target = output / ("%02d-" % ordinal + name)
            target.mkdir()
            receipt = dict(API_requests=0, storage_requests=0, retries=0)
            calls = []
            payload = b"S" * size

            class Opener:
                def open(self, request, timeout):
                    url = urllib.parse.urlsplit(request.full_url)
                    calls.append(dict(host=url.hostname, method=request.get_method(),
                                      Authorization_present=request.get_header("Authorization") is not None,
                                      Cookie_present=request.get_header("Cookie") is not None))
                    need(type(timeout) in (int, float) and timeout > 0, "SOURCE_SOCKET_TIMEOUT")
                    if len(calls) == 1:
                        need(request.full_url ==
                             "https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/17746913177/zip"
                             and request.get_header("Authorization") == "Bearer SOURCE_ONLY_SENTINEL",
                             "SOURCE_EXACT_NEW_API_AND_AUTH")
                        if api_status == 200:
                            return Response(b"")
                        headers = {"Location": "https://objects.githubusercontent.com/complete?source=fixture"}
                        raise urllib.error.HTTPError(request.full_url, api_status, "SOURCE", headers, None)
                    need(len(calls) == 2 and url.hostname == "objects.githubusercontent.com"
                         and request.get_header("Authorization") is None
                         and request.get_header("Cookie") is None, "SOURCE_ONE_TOKEN_FREE_STORAGE")
                    if storage_status != 200:
                        raise urllib.error.HTTPError(request.full_url, storage_status, "SOURCE", {}, None)
                    return Response(payload, declared)

            original = urllib.request.build_opener
            caught, result = None, None
            try:
                urllib.request.build_opener = lambda *args, **kwargs: Opener()
                result = download_once(FIXED_CONTRACT, target, receipt, "SOURCE_ONLY_SENTINEL",
                    time.monotonic() - 1 if expired else time.monotonic() + 60)
            except ReaderError as error:
                caught = safe_error(error)
            finally:
                urllib.request.build_opener = original
            need(len(calls) <= 2 and receipt["API_requests"] == 1
                 and receipt["storage_requests"] <= 1 and receipt["retries"] == 0,
                 "SOURCE_FIXED_DISPATCH_COUNTS_NO_RETRY")
            if expected is None:
                need(caught is None and result == payload and len(result) == MAX_ARCHIVE
                     and receipt["download_complete_EOF"] is True
                     and receipt["storage_requests"] == 1, "SOURCE_COMPLETE_DOWNLOAD_SUCCESS")
            else:
                need(caught is not None and caught["code"] == expected, "SOURCE_EXACT_FAILURE")
            if name == "oversize-complete-failure-prefix":
                saved, unused = whole(target / "archive-download.zip", MAX_ARCHIVE + 1)
                need(saved == payload and receipt["download_bytes_received"] == MAX_ARCHIVE + 1
                     and receipt["download_complete_EOF"] is False, "SOURCE_OVERFLOW_BYTES_RETAINED")
            detail = dict(name=name, status="PASS", expected_rejection=expected, rejection=caught,
                          calls=calls, network_receipt=receipt, actual_external_requests=0)
            save(target / "case.json", detail)
            report["controls"].append(detail)
        need(len(report["controls"]) == 14, "ALL_FOURTEEN_DOWNLOAD_SOURCE_CONTROLS")
        unused_root, unused_I, after_pin, after, unused = current_input(args)
        need(same_value(pin, after_pin) and same_value(before, after),
             "SOURCE_FIXED_INPUTS_PHYSICALLY_UNCHANGED")
        report.update(status="PASS_FOURTEEN_DOWNLOAD_BOUNDARY_SOURCE_CONTROLS",
                      after=after, all_fixed_inputs_unchanged=True,
                      complete_output_files_before_report=source_files(output))
    except BaseException as error:
        failure = safe_error(error)
        report.update(status="FAIL_DOWNLOAD_BOUNDARY_SOURCE_CONTROLS", failure=failure)
    save(output / "source-report.json", report)
    sys.stdout.buffer.write(encoded(dict(status=report["status"],
        report=dict(path=str(output / "source-report.json"),
                    **identity(whole(output / "source-report.json", 1 << 20)[0])),
        controls=len(report["controls"]), actual_external_requests=0, failure=failure)))
    return 1 if failure else 0


def read_download_source(output, pin, fixed):
    output = Path(output).absolute()
    need(output.resolve(strict=True) == output and stat.S_ISDIR(output.lstat().st_mode),
         "COMPLETE_SOURCE_DIRECTORY")
    raw, fact = whole(output / "source-report.json", 1 << 20)
    value = decode(raw)
    need(value["status"] == "PASS_FOURTEEN_DOWNLOAD_BOUNDARY_SOURCE_CONTROLS"
         and same_value(value["input"], pin)
         and same_value(value["before"], fixed) and same_value(value["after"], fixed)
         and value["network_requests"] == 0 and len(value["controls"]) == 14
         and all(row["status"] == "PASS" for row in value["controls"])
         and value["all_fixed_inputs_unchanged"] is True
         and value["source_artifact_data_executed"] is False
         and value["old_archive_or_logs_reopened"] is False,
         "COMPLETE_ACTUAL_SAME_JOB_DOWNLOAD_SOURCE_REQUIRED")
    actual = source_files(output)
    expected = value["complete_output_files_before_report"]
    need(same_value([row for row in actual if row["path"] != "source-report.json"], expected)
         and sum(row["path"] == "source-report.json" for row in actual) == 1,
         "ALL_DOWNLOAD_SOURCE_FILES_COMPLETELY_REREAD")
    return dict(report=fact, value=value, complete_current_files=actual)


def capture(args):
    token = os.environ.pop("HEPTA_NESTED_ARTIFACT_TOKEN", None)
    root, I, pin, before, unused = current_input(args)
    runner = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output = Path(args.output).absolute()
    need(runner in output.parents, "CAPTURE_WITHIN_REAL_RUNNER_TEMP")
    output = fresh_output(output, root)
    receipt = dict(schema="heptatorch.mean-nested-diagnostic.single-download-receipt.v1",
        status="ENTERED_NOT_DISPATCHED", session_id=FIXED_CONTRACT["session_id"],
        source_artifact=FIXED_CONTRACT["artifact"], source_origin=FIXED_CONTRACT["origin"],
        API_requests=0, storage_requests=0, retries=0,
        signed_URL_retained=False, token_value_retained=False, blob_writes=0,
        old_archive_or_logs_reopened=False, source_artifact_data_executed=False)
    failure = None
    try:
        proof = read_download_source(args.source_output, pin, before)
        save(output / "complete-download-source-readback.json", proof)
        need(type(token) is str and token, "ACTIONS_READ_TOKEN_REQUIRED")
        raw = download_once(FIXED_CONTRACT, output, receipt, token,
            time.monotonic() + FIXED_CONTRACT["limits"]["network_wall_seconds"])
        got = identity(raw)
        need(got["bytes"] == FIXED_CONTRACT["artifact"]["archive_bytes"]
             and got["sha256"] == FIXED_CONTRACT["artifact"]["archive_sha256"],
             "EXACT_NEW_FAILURE_ARTIFACT_SIZE_AND_SHA256")
        need(receipt["API_requests"] == 1 and receipt["storage_requests"] == 1
             and receipt["retries"] == 0 and receipt["download_complete_EOF"] is True,
             "EXACT_ONE_API_ONE_STORAGE_ZERO_RETRY")
        unused_root, unused_I, after_pin, after, unused = current_input(args)
        need(same_value(pin, after_pin) and same_value(before, after),
             "ALL_DOWNLOAD_INPUTS_PHYSICALLY_UNCHANGED")
        receipt.update(status="PASS_COMPLETE_NEW_FAILURE_ARTIFACT_DOWNLOAD_ONLY",
            current_input=pin, fixed_before=before, fixed_after=after,
            complete_archive_identity=got, archive_is_not_executed=True)
    except BaseException as error:
        failure = safe_error(error)
        receipt.update(status="FAIL_CLOSED_NO_RETRY", failure=failure)
    finally:
        token = None
    save(output / "network-receipt.json", receipt)
    sys.stdout.buffer.write(encoded(dict(status=receipt["status"], failure=failure,
        receipt=dict(path=str(output / "network-receipt.json"),
            **identity(whole(output / "network-receipt.json", 1 << 20)[0])),
        API_requests=receipt["API_requests"], storage_requests=receipt["storage_requests"],
        retries=0, source_artifact=FIXED_CONTRACT["artifact"],
        old_archive_or_logs_reopened=False, qualification=False)))
    return 1 if failure else 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("source", "capture"))
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--source-output")
    args = parser.parse_args()
    need((args.mode == "capture") == (args.source_output is not None), "EXACT_MODE_ARGUMENTS")
    return download_source(args) if args.mode == "source" else capture(args)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        sys.stderr.buffer.write(encoded(dict(status="FAIL_BEFORE_CAPTURE_OR_REPORT",
                                            failure=safe_error(error))))
        raise SystemExit(1)
