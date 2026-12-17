#!/usr/bin/env python3
"""Verify and split six existing GitHub artifact ZIPs without running their contents."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
REQUEST_NAMES = {"core", "layout1692", "chain1032", "direct2088", "layout112", "version60"}
API_VERSION = "2026-03-10"
PART_BYTES = 96 * 1024 * 1024
MAX_PARTS = 8
BUFFER_BYTES = 1024 * 1024
USER_AGENT = "HeptaTorch-existing-artifact-transport-v1"


class TransportError(Exception):
    def __init__(self, code, **details):
        super().__init__(code)
        self.code, self.details = code, details


def need(value, code, **details):
    if not value:
        raise TransportError(code, **details)


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def write_json(path, value):
    temporary = path.with_name(path.name + ".writing")
    with temporary.open("xb") as stream:
        stream.write(encoded(value))
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def identity(path):
    checksum, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        while data := stream.read(BUFFER_BYTES):
            checksum.update(data)
            size += len(data)
    return dict(bytes=size, sha256=checksum.hexdigest())


def read_request(path, name):
    raw = path.read_bytes()
    config = json.loads(raw)
    need(config["schema"] == "heptatorch.existing-artifact-transport-requests.v1"
         and config["repository"] == REPOSITORY
         and set(config["requests"]) == REQUEST_NAMES, "REQUEST_SCOPE_MISMATCH")
    for key, row in config["requests"].items():
        need(set(row) == {"artifact_id", "artifact_name", "run_id", "head_sha", "bytes", "sha256"},
             "REQUEST_FIELDS_MISMATCH", request=key)
        need(all(type(row[field]) is int and row[field] > 0 for field in ("artifact_id", "run_id", "bytes")),
             "INVALID_REQUEST_INTEGER", request=key)
        need(isinstance(row["artifact_name"], str) and row["artifact_name"]
             and re.fullmatch(r"[0-9a-f]{40}", row["head_sha"])
             and re.fullmatch(r"[0-9a-f]{64}", row["sha256"]), "INVALID_REQUEST_IDENTITY", request=key)
        need((row["bytes"] + PART_BYTES - 1) // PART_BYTES <= MAX_PARTS,
             "REQUEST_EXCEEDS_EIGHT_PARTS", request=key)
    need(name in REQUEST_NAMES, "UNKNOWN_REQUEST")
    return dict(repository=REPOSITORY, **config["requests"][name]), dict(
        bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def https_url(url, api=False):
    parsed = urllib.parse.urlsplit(url)
    need(parsed.scheme == "https" and parsed.hostname and parsed.port in (None, 443)
         and parsed.username is None and parsed.password is None and not parsed.fragment,
         "REFUSED_NON_HTTPS_OR_CREDENTIAL_URL")
    if api:
        need(parsed.hostname == "api.github.com" and not parsed.query, "REFUSED_NON_GITHUB_API_URL")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


class AnonymousHTTPSRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        https_url(new_url)
        need(not request.has_header("Authorization"), "REFUSED_AUTHENTICATED_STORAGE_REDIRECT")
        redirected = super().redirect_request(request, fp, code, message, headers, new_url)
        need(redirected is not None and not redirected.has_header("Authorization"),
             "REFUSED_AUTHENTICATED_STORAGE_REDIRECT")
        return redirected


def api_open(url, token):
    https_url(url, api=True)
    need(token and "\n" not in token and "\r" not in token, "MISSING_OR_INVALID_ACTIONS_TOKEN")
    request = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json", "Authorization": "Bearer " + token,
        "X-GitHub-Api-Version": API_VERSION, "User-Agent": USER_AGENT,
    })
    opener = urllib.request.build_opener(NoRedirect(), urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    return opener.open(request, timeout=45)


def fetch_metadata(url, token):
    with api_open(url, token) as response:
        need(response.status == 200, "UNEXPECTED_METADATA_HTTP_STATUS", status=response.status)
        raw = response.read(2 * BUFFER_BYTES + 1)
    need(len(raw) <= 2 * BUFFER_BYTES, "METADATA_RESPONSE_TOO_LARGE")
    try:
        value = json.loads(raw)
    except (UnicodeError, json.JSONDecodeError):
        raise TransportError("INVALID_METADATA_JSON") from None
    need(isinstance(value, dict), "INVALID_METADATA_OBJECT")
    return value


def validate_metadata(metadata, expected):
    run = metadata.get("workflow_run")
    need(isinstance(run, dict), "MISSING_ARTIFACT_WORKFLOW_RUN")
    checks = dict(
        artifact_id=metadata.get("id") == expected["artifact_id"],
        artifact_name=metadata.get("name") == expected["artifact_name"],
        run_id=run.get("id") == expected["run_id"],
        head_sha=run.get("head_sha") == expected["head_sha"],
        bytes=metadata.get("size_in_bytes") == expected["bytes"],
        digest=metadata.get("digest") == "sha256:" + expected["sha256"],
        unexpired=metadata.get("expired") is False,
    )
    need(all(checks.values()), "ARTIFACT_METADATA_MISMATCH", checks=checks)
    return checks


def download_redirect(url, token):
    try:
        response = api_open(url, token)
    except urllib.error.HTTPError as error:
        if error.code != 302:
            raise
        location = error.headers.get("Location")
        error.close()
        need(isinstance(location, str) and location, "MISSING_DOWNLOAD_LOCATION")
        https_url(location)
        return location
    else:
        status = response.status
        response.close()
        raise TransportError("EXPECTED_EXPLICIT_DOWNLOAD_302", status=status)


def download_zip(location, path, expected):
    # A new opener/request has no API Authorization header or cookie jar.
    https_url(location)
    request = urllib.request.Request(location, headers={
        "User-Agent": USER_AGENT, "Accept": "application/octet-stream", "Accept-Encoding": "identity",
    })
    need(not request.has_header("Authorization"), "REFUSED_AUTHENTICATED_STORAGE_REQUEST")
    opener = urllib.request.build_opener(AnonymousHTTPSRedirect(),
        urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    checksum, count = hashlib.sha256(), 0
    with opener.open(request, timeout=90) as response, path.open("xb") as stream:
        need(response.status == 200, "UNEXPECTED_STORAGE_HTTP_STATUS", status=response.status)
        while data := response.read(BUFFER_BYTES):
            count += len(data)
            need(count <= expected["bytes"], "DOWNLOAD_EXCEEDS_PINNED_SIZE")
            stream.write(data)
            checksum.update(data)
        stream.flush()
        os.fsync(stream.fileno())
    result = dict(bytes=count, sha256=checksum.hexdigest())
    need(result == {key: expected[key] for key in ("bytes", "sha256")},
         "COMPLETE_ORIGINAL_ZIP_IDENTITY_MISMATCH", observed=result)
    return result


def verify_zip(path):
    members = []
    try:
        with zipfile.ZipFile(path, "r") as archive:
            for member in archive.infolist():
                checksum, count = 0, 0
                with archive.open(member, "r") as stream:
                    while data := stream.read(BUFFER_BYTES):
                        count += len(data)
                        checksum = zlib.crc32(data, checksum)
                need(count == member.file_size and checksum & 0xffffffff == member.CRC,
                     "ZIP_MEMBER_CRC_OR_SIZE_MISMATCH", member_index=len(members))
                members.append(dict(name=member.filename, bytes=count, compressed_bytes=member.compress_size,
                    crc32=format(member.CRC, "08x"), directory=member.is_dir(), compression=member.compress_type))
    except (zipfile.BadZipFile, NotImplementedError, RuntimeError):
        raise TransportError("ZIP_MEMBER_READ_OR_CRC_FAILURE", checked_members=len(members)) from None
    need(members, "EMPTY_ZIP_MEMBER_POPULATION")
    return dict(all_member_CRCs_checked=True, members=members, member_count=len(members),
                uncompressed_member_bytes=sum(item["bytes"] for item in members),
                files_extracted=False, member_contents_executed=False)


def recheck_parts(root, parts, expected, part_bytes):
    whole, total = hashlib.sha256(), 0
    for index, row in enumerate(parts, 1):
        need(row["index"] == index and row["offset"] == total
             and 0 < row["bytes"] <= part_bytes, "PART_ORDER_OR_SIZE_MISMATCH")
        path = root / row["directory"] / row["filename"]
        checksum, count = hashlib.sha256(), 0
        with path.open("rb") as stream:
            while data := stream.read(BUFFER_BYTES):
                checksum.update(data)
                whole.update(data)
                count += len(data)
        need(count == row["bytes"] and checksum.hexdigest() == row["sha256"],
             "COMPLETE_PART_READBACK_MISMATCH", part=index)
        total += count
    result = dict(bytes=total, sha256=whole.hexdigest())
    need(result == expected, "REASSEMBLED_ORIGINAL_ZIP_IDENTITY_MISMATCH", observed=result)
    return dict(**result, all_parts_completely_rehashed=True, reassembled_stream_verified=True,
                reassembled_file_written=False)


def split_zip(path, root, expected, part_bytes=PART_BYTES):
    need(0 < part_bytes <= PART_BYTES, "INVALID_PART_BYTE_LIMIT")
    count = (expected["bytes"] + part_bytes - 1) // part_bytes
    need(1 <= count <= MAX_PARTS, "INVALID_PART_POPULATION")
    need(identity(path) == expected, "ORIGINAL_ZIP_CHANGED_BEFORE_SPLIT")
    root.mkdir(exist_ok=False)
    parts, offset = [], 0
    with path.open("rb") as source:
        for index in range(1, count + 1):
            directory = root / ("part-%02d" % index)
            directory.mkdir()
            filename = "source.part-%02d.bin" % index
            checksum, remaining = hashlib.sha256(), min(part_bytes, expected["bytes"] - offset)
            size = remaining
            with (directory / filename).open("xb") as target:
                while remaining:
                    data = source.read(min(BUFFER_BYTES, remaining))
                    need(data, "SHORT_ORIGINAL_ZIP_DURING_SPLIT")
                    target.write(data)
                    checksum.update(data)
                    remaining -= len(data)
                target.flush()
                os.fsync(target.fileno())
            parts.append(dict(index=index, directory=directory.name, filename=filename,
                              offset=offset, bytes=size, sha256=checksum.hexdigest()))
            offset += size
        need(not source.read(1), "TRAILING_ORIGINAL_ZIP_BYTES")
    reassembly = recheck_parts(root, parts, expected, part_bytes)
    need(identity(path) == expected, "ORIGINAL_ZIP_CHANGED_AFTER_SPLIT")
    return parts, reassembly


def write_part_manifests(output, parts, manifest):
    raw = encoded(manifest)
    (output / "transport-manifest.json").write_bytes(raw)
    for part in parts:
        path = output / "parts" / part["directory"] / "transport-manifest.json"
        with path.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        need(path.read_bytes() == raw, "PER_PART_COMPLETE_MANIFEST_CHANGED", part=part["index"])
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def offline_fixture(output):
    output.mkdir(parents=True, exist_ok=False)
    network_calls = []
    original_open = urllib.request.OpenerDirector.open

    def no_network(*args, **kwargs):
        network_calls.append(True)
        raise TransportError("OFFLINE_FIXTURE_ATTEMPTED_NETWORK")

    urllib.request.OpenerDirector.open = no_network
    try:
        source = output / "fixture.zip"
        payloads = {"empty.txt": b"", "folder/contains:colon.txt": b"exact transport\n" * 101,
                    "nested/data.bin": bytes(range(256)) * 12}
        with zipfile.ZipFile(source, "w", compression=zipfile.ZIP_STORED) as archive:
            for name, content in payloads.items():
                info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
                info.external_attr = 0o100644 << 16
                archive.writestr(info, content)
        expected = identity(source)
        validation = verify_zip(source)
        parts, rebuilt = split_zip(source, output / "parts", expected, part_bytes=1024)
        need(1 < len(parts) <= MAX_PARTS, "FIXTURE_DID_NOT_CROSS_PART_BOUNDARIES")
        manifest = write_part_manifests(output, parts, dict(schema="heptatorch.transport-fixture-manifest.v1",
            source=expected, parts=parts, complete_reassembly=rebuilt, zip_validation=validation))
        synthetic = dict(repository=REPOSITORY, artifact_id=7, artifact_name="offline-fixture", run_id=11,
                         head_sha="a" * 40, **expected)
        metadata = dict(id=7, name="offline-fixture", size_in_bytes=expected["bytes"],
                        digest="sha256:" + expected["sha256"], expired=False,
                        workflow_run=dict(id=11, head_sha="a" * 40))
        checks = validate_metadata(metadata, synthetic)
        rejected = {}

        def refusal(name, function):
            try:
                function()
            except TransportError as error:
                rejected[name] = error.code
            else:
                raise TransportError("FIXTURE_CORRUPTION_WAS_ACCEPTED", control=name)

        refusal("expired-metadata", lambda: validate_metadata(dict(metadata, expired=True), synthetic))
        corrupted = output / "corrupted.zip"
        raw = bytearray(source.read_bytes())
        with zipfile.ZipFile(source) as archive:
            member = next(item for item in archive.infolist() if item.file_size)
            position = member.header_offset + 30 + len(member.filename.encode("utf8")) + len(member.extra)
        raw[position] ^= 1
        corrupted.write_bytes(raw)
        refusal("member-crc", lambda: verify_zip(corrupted))
        corrupt_parts = output / "corrupt-parts"
        shutil.copytree(output / "parts", corrupt_parts)
        first = corrupt_parts / parts[0]["directory"] / parts[0]["filename"]
        raw = first.read_bytes()
        first.write_bytes(bytes([raw[0] ^ 1]) + raw[1:])
        refusal("part-readback", lambda: recheck_parts(corrupt_parts, parts, expected, 1024))
        need(identity(source) == expected and not network_calls, "FIXTURE_INPUT_OR_NETWORK_CHANGED")
        need(recheck_parts(output / "parts", parts, expected, 1024) == rebuilt,
             "POSITIVE_FIXTURE_PARTS_CHANGED")
        report = dict(schema="heptatorch.artifact-transport.offline-fixture.v1",
            status="PASS_OFFLINE_ZIP_CRC_SPLIT_AND_COMPLETE_REASSEMBLY",
            source=expected, member_count=validation["member_count"], parts=parts,
            reassembly=rebuilt, manifest=manifest, complete_manifest_in_every_part=True,
            metadata_checks=checks, rejected_controls=rejected,
            network_calls=len(network_calls), part_limit_bytes=1024,
            fixture_zip_contains_colon_filename=True, files_extracted_or_executed=False,
            native_or_Torch_executed=False, numerical_qualification_added=False)
        write_json(output / "report.json", report)
        print(json.dumps(dict(status=report["status"], source=expected, parts=len(parts),
                              rejected_controls=rejected, network_calls=0), sort_keys=True))
        return 0
    finally:
        urllib.request.OpenerDirector.open = original_open


def run_transport(args):
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.existing-artifact-transport-report.v1", status="RUNNING",
                  request_name=args.request, phase="request", started_unix=time.time(),
                  numerical_tests_executed=False, original_artifact_modified=False,
                  source_files_extracted_or_executed=False)
    write_json(output / "report.json", report)
    try:
        expected, request_pin = read_request(args.requests.resolve(strict=True), args.request)
        report["source"] = expected
        report["request_file"] = request_pin
        write_json(output / "request.json", dict(request_name=args.request, source=expected, request_file=request_pin))
        need(os.environ.get("GITHUB_ACTIONS") == "true"
             and os.environ.get("GITHUB_REPOSITORY", "").lower() == REPOSITORY.lower(),
             "LIVE_TRANSPORT_REQUIRES_THE_SELECTED_GITHUB_ACTIONS_REPOSITORY")
        token = os.environ.get("GITHUB_TOKEN", "")
        need(token, "MISSING_ACTIONS_READ_TOKEN")
        free = shutil.disk_usage(output).free
        need(free >= 2 * expected["bytes"] + 128 * BUFFER_BYTES, "INSUFFICIENT_TRANSPORT_DISK", free_bytes=free)
        api = "https://api.github.com/repos/" + REPOSITORY + "/actions/artifacts/" + str(expected["artifact_id"])
        report["phase"] = "metadata"
        metadata = fetch_metadata(api, token)
        write_json(output / "metadata.json", metadata)
        checks = validate_metadata(metadata, expected)
        report["metadata_checks"] = checks
        report["phase"] = "download"
        # Location is used immediately and is never included in a log or receipt.
        location = download_redirect(api + "/zip", token)
        source = output / "original.zip"
        download = download_zip(location, source, expected)
        del location, token
        report["download"] = download
        report["phase"] = "zip-crc"
        crc = verify_zip(source)
        report["phase"] = "split-and-readback"
        parts, rebuilt = split_zip(source, output / "parts", download)
        context = {key: os.environ.get(key, "") for key in
                   ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_SHA", "GITHUB_REPOSITORY")}
        manifest = dict(schema="heptatorch.existing-artifact-transport.v1", request_name=args.request,
            source=expected, request_file=request_pin, transport_script=identity(Path(__file__).resolve()),
            api_version=API_VERSION, metadata=identity(output / "metadata.json"), metadata_checks=checks,
            token_sent_only_to_api_github_com=True, authenticated_storage_request=False,
            signed_redirect_URL_persisted=False, zip_validation=crc, part_bytes_limit=PART_BYTES,
            part_count=len(parts), parts=parts, complete_reassembly=rebuilt,
            original_zip_before_after_identical=True, transport_context=context,
            numerical_tests_executed=False, original_artifact_modified=False,
            source_files_extracted_or_executed=False, numerical_qualification_added=False)
        manifest_pin = write_part_manifests(output, parts, manifest)
        need(identity(source) == download, "ORIGINAL_ZIP_CHANGED_BEFORE_PUBLICATION")
        report.update(status="PASS_EXACT_ORIGINAL_ZIP_CRC_AND_ALL_RAW_PARTS_REASSEMBLED", phase="complete",
            part_count=len(parts), manifest=manifest_pin, complete_reassembly=rebuilt,
            all_zip_member_CRCs_checked=True, completed_unix=time.time(), free_bytes_after=shutil.disk_usage(output).free)
        write_json(output / "report.json", report)
        destination = os.environ.get("GITHUB_OUTPUT")
        if destination:
            with Path(destination).open("a") as stream:
                stream.write("part_count=" + str(len(parts)) + "\n")
                stream.write("manifest_sha256=" + report["manifest"]["sha256"] + "\n")
        print(json.dumps(dict(status=report["status"], request=args.request, source_zip=download,
                              parts=len(parts), manifest=report["manifest"]), sort_keys=True))
        return 0
    except Exception as error:
        # Never format HTTPError/URLError or a traceback: those may contain a signed URL.
        if isinstance(error, TransportError):
            failure = dict(code=error.code, details=error.details)
        elif isinstance(error, urllib.error.HTTPError):
            failure = dict(code="HTTP_ERROR", http_status=error.code)
            error.close()
        else:
            failure = dict(code="TRANSPORT_EXCEPTION", exception_type=type(error).__name__)
        report.update(status="FAIL_EXISTING_ARTIFACT_TRANSPORT", error=failure, completed_unix=time.time())
        source = output / "original.zip"
        if source.exists():
            report["retained_download_bytes"] = source.stat().st_size
        write_json(output / "report.json", report)
        print(json.dumps(dict(status=report["status"], request=args.request,
                              phase=report["phase"], error=failure), sort_keys=True), file=sys.stderr)
        return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--request", choices=sorted(REQUEST_NAMES))
    parser.add_argument("--requests", type=Path, default=Path(__file__).with_name("artifact-transport-requests-v1.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "USE_ISOLATED_UNOPTIMIZED_PYTHON_I_S_B")
    return offline_fixture(args.output.resolve()) if args.self_test else run_transport(args)


if __name__ == "__main__":
    raise SystemExit(main())
