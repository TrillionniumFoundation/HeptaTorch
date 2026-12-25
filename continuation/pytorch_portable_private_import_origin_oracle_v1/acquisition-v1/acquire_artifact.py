#!/usr/bin/env python3
"""Acquire one externally selected successful canonical artifact; never select latest."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import ssl
import stat
import sys
import time
import types
import urllib.error
import urllib.parse
import urllib.request
import zipfile

SUPPORT = {
    "blob_sha": "0e5f964a3a935ea19208a85c2ca2565df7a9950b",
    "bytes": 28089,
    "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/support.py",
    "sha256": "837b929870a22a22f69e78466c9e8229f23175de4cf6e98c9b43c773418c808a"
}
API_VERSION = "2026-03-10"
SCHEMA = "heptatorch.portable-source.acquisition.v1"
PASS = "PASS_COMPLETE_REAL_ARTIFACT_AND_ORIGIN_ONLY"
READ_PASS = "PASS_COMPLETE_STOPPED_ARTIFACT_AND_ORIGIN_ONLY"

def load_support(repository):
    root = Path(repository).absolute()
    path = root / SUPPORT["path"]
    raw = path.read_bytes()
    observed = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw,
                                         usedforsecurity=False).hexdigest(),
                    bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if observed != {k: SUPPORT[k] for k in ("blob_sha", "bytes", "sha256")}:
        raise ValueError("whole fixed acquisition support")
    module = types.ModuleType("portable_artifact_acquisition_support")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module

def write_raw(A, path, raw):
    path = A.plain(path)
    A.need(path.parent.is_dir() and not path.exists() and type(raw) is bytes, "fresh complete evidence bytes")
    with path.open("xb") as handle:
        os.chmod(path, 0o600)
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    return A.Custody().fact(path, limit=max(len(raw), 1))

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class Network:
    def __init__(self, A, S, token):
        self.A, self.S, self.token = A, S, token
        self.records = []
        self.opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({}), NoRedirect(),
            urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    def open(self, url, authenticated):
        parsed = urllib.parse.urlsplit(url)
        self.A.need(parsed.scheme == "https" and parsed.username is None and parsed.password is None
                    and parsed.port in (None, 443) and parsed.hostname and not parsed.fragment,
                    "HTTPS endpoint without credentials or fragment")
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "HeptaTorch-fixed-artifact-acquisition"}
        if authenticated:
            self.A.need(parsed.hostname == "api.github.com" and not parsed.query.startswith("access_token"),
                        "Authorization is sent only to the exact GitHub API host")
            headers["Authorization"] = "Bearer " + self.token
            headers["X-GitHub-Api-Version"] = API_VERSION
        else:
            host = parsed.hostname.lower()
            self.A.need(host.endswith(".blob.core.windows.net")
                        or host.endswith(".actions.githubusercontent.com")
                        or host.endswith(".githubusercontent.com"),
                        "the real signed artifact redirect uses an explicit HTTPS storage host")
            headers = {"User-Agent": "HeptaTorch-fixed-artifact-acquisition", "Accept": "application/octet-stream"}
        req = urllib.request.Request(url, headers=headers, method="GET")
        try:
            response = self.opener.open(req, timeout=30)
        except urllib.error.HTTPError as error:
            response = error
        return response
    def metadata(self, kind, request, directory):
        path = self.S.api_path(kind, request)
        self.A.need(kind in ("run", "jobs", "job", "artifact"), "fixed metadata endpoint")
        record = dict(kind=kind, api_path=path, authorization_sent_to="api.github.com",
                      response_status=None, completed=False)
        self.records.append(record)
        response = self.open("https://api.github.com" + path, True)
        with response:
            record["response_status"] = response.status
            self.A.need(response.status == 200, "successful complete GitHub metadata response")
            self.A.need(response.headers.get("Content-Encoding", "identity") == "identity",
                        "bounded metadata bytes have an explicit identity encoding")
            raw = response.read(self.S.BUDGETS["api_bytes"] + 1)
            self.A.need(len(raw) <= self.S.BUDGETS["api_bytes"], "whole API response within fixed bound")
            value = self.A.decode(raw)
        pin = write_raw(self.A, directory / (kind + ".json"), raw)
        record.update(completed=True, response=self.A.simple(pin),
                      content_type=response.headers.get("Content-Type"))
        return value
    def download(self, request, binding, target):
        path = self.S.api_path("archive", request)
        record = dict(kind="download", api_path=path, authorization_sent_to="api.github.com",
                      storage_authorization_sent=False, response_status=None, redirects=[], completed=False,
                      downloaded_bytes=0)
        self.records.append(record)
        response = self.open("https://api.github.com" + path, True)
        with response:
            record["response_status"] = response.status
            self.A.need(response.status == 302, "original artifact download supplies the authenticated redirect")
            url = response.headers.get("Location")
            self.A.need(type(url) is str and bool(url), "actual transient storage URL")
        h1 = hashlib.sha1(b"blob " + str(binding["archive_bytes"]).encode() + b"\0", usedforsecurity=False)
        h2 = hashlib.sha256()
        for number in range(4):
            parsed = urllib.parse.urlsplit(url)
            hop = dict(host=parsed.hostname, signed_url_sha256=hashlib.sha256(url.encode()).hexdigest(),
                       status=None, authorization_sent=False)
            record["redirects"].append(hop)
            storage = self.open(url, False)
            with storage:
                hop["status"] = storage.status
                if storage.status in (301, 302, 303, 307, 308):
                    next_url = storage.headers.get("Location")
                    self.A.need(type(next_url) is str and next_url, "complete bounded storage redirect")
                    url = urllib.parse.urljoin(url, next_url)
                    continue
                self.A.need(storage.status == 200
                            and storage.headers.get("Content-Encoding", "identity") == "identity",
                            "complete unencoded original ZIP response")
                length = storage.headers.get("Content-Length")
                if length is not None:
                    self.A.need(re.fullmatch(r"[0-9]+", length) is not None
                                and int(length) == binding["archive_bytes"], "actual archive HTTP size")
                with target.open("xb") as handle:
                    os.chmod(target, 0o600)
                    while True:
                        block = storage.read(1 << 20)
                        if not block:
                            break
                        record["downloaded_bytes"] += len(block)
                        self.A.need(record["downloaded_bytes"] <= binding["archive_bytes"],
                                    "download never exceeds the real metadata size")
                        h1.update(block)
                        h2.update(block)
                        handle.write(block)
                    handle.flush()
                    os.fsync(handle.fileno())
                self.A.need(record["downloaded_bytes"] == binding["archive_bytes"]
                            and h2.hexdigest() == binding["archive_sha256"],
                            "whole ZIP matches actual service size and SHA256")
                expected = dict(blob_sha=h1.hexdigest(), bytes=record["downloaded_bytes"], sha256=h2.hexdigest())
                fact = self.A.Custody().fact(target, expected, self.S.BUDGETS["archive_bytes"])
                record.update(completed=True, archive=self.A.simple(fact),
                              signed_URL_or_Authorization_retained=False)
                return fact
        raise ValueError("fixed storage redirect count exhausted")

def zip_plan(A, S, archive):
    entries, files, directories, total = [], set(), set(), 0
    with zipfile.ZipFile(archive) as zipped:
        for item in zipped.infolist():
            name = item.filename[:-1] if item.is_dir() else item.filename
            A.need(item.orig_filename == item.filename and "\0" not in item.filename
                   and "\\" not in item.filename, "whole exact original ZIP name")
            A.relative(name)
            mode = item.external_attr >> 16
            A.need(item.flag_bits & 1 == 0 and item.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED),
                   "ordinary unencrypted stored or deflated artifact member")
            A.need(not stat.S_ISLNK(mode) and stat.S_IFMT(mode) in (
                (0, stat.S_IFDIR) if item.is_dir() else (0, stat.S_IFREG)),
                "regular files and directory records only")
            A.need(name not in files and name not in directories, "unique normalized ZIP path")
            if item.is_dir():
                A.need(item.file_size == 0, "empty directory entry")
                directories.add(name)
            else:
                A.need(type(item.file_size) is int and 0 <= item.file_size <= S.BUDGETS["member_bytes"],
                       "original retained-file bound")
                files.add(name)
                total += item.file_size
                A.need(total <= S.BUDGETS["expanded_bytes"], "original complete expanded byte bound")
            entries.append(dict(path=name, directory=item.is_dir(), bytes=item.file_size,
                                compressed_bytes=item.compress_size, compression=item.compress_type,
                                CRC32="%08x" % item.CRC, external_attr=item.external_attr,
                                header_offset=item.header_offset, flags=item.flag_bits))
    A.need(files and len(entries) <= 100000, "finite nonempty whole original artifact population")
    ancestors = set()
    for name in files:
        ancestors.update(str(p) for p in PurePosixPath(name).parents if str(p) != ".")
    A.need(not files.intersection(ancestors) and directories <= ancestors,
           "every directory is a member ancestor and no file is an ancestor")
    return dict(entries=entries, complete_files=len(files), declared_uncompressed_bytes=total,
                file_names=sorted(files), directory_entries=sorted(directories))

def extract(A, S, archive, root, plan):
    A.need(not root.exists() and root.parent.is_dir(), "fresh exact artifact extraction root")
    root.mkdir(mode=0o700)
    pins, current = {}, {}
    with zipfile.ZipFile(archive) as zipped:
        entries = zipped.infolist()
        A.need(len(entries) == len(plan["entries"]), "same entire ZIP directory")
        for item, declared in zip(entries, plan["entries"]):
            name = declared["path"]
            if item.is_dir():
                A.need(zipped.read(item) == b"", "complete directory CRC")
                continue
            target = root / A.relative(name)
            target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            h1 = hashlib.sha1(b"blob " + str(item.file_size).encode() + b"\0", usedforsecurity=False)
            h2, count = hashlib.sha256(), 0
            with zipped.open(item) as source, target.open("xb") as destination:
                os.chmod(target, 0o600)
                while True:
                    block = source.read(1 << 20)
                    if not block:
                        break
                    count += len(block)
                    A.need(count <= item.file_size, "full bounded original member decompression")
                    h1.update(block)
                    h2.update(block)
                    destination.write(block)
                destination.flush()
                os.fsync(destination.fileno())
            A.need(count == item.file_size, "complete CRC-checked original member byte count")
            pin = dict(path=name, blob_sha=h1.hexdigest(), bytes=count, sha256=h2.hexdigest())
            pins[name] = pin
            current[name] = A.Custody().fact(target, pin, S.BUDGETS["member_bytes"])
    A.need(A.inventory(root) == plan["file_names"] == sorted(pins),
           "all and only complete original files extracted")
    return [pins[name] for name in sorted(pins)], current

def verify_saved(X, S, output, report):
    A, custody = X["A"], X["custody"]
    context, output = S.context(X, output, "acquire", "read")
    A.need(report["schema"] == SCHEMA and report["status"] == PASS
           and A.same(report["context"], context) and A.same(report["input"], X["input"])
           and A.same(report["request"], X["request_fact"])
           and report["output"] == str(output), "same complete acquisition inputs and actual current context")
    values = {}
    for kind in ("run", "jobs", "job", "artifact"):
        path = output / "metadata" / (kind + ".json")
        values[kind] = A.decode(custody.read(path, report["metadata_files"][kind], S.BUDGETS["api_bytes"]))
    binding = S.bind_metadata(A, X["request"], values)
    A.need(A.same(binding, report["association"]), "entire retained API association replay")
    archive = custody.fact(output / "artifact.zip", report["archive"], S.BUDGETS["archive_bytes"])
    A.need(archive["bytes"] == binding["archive_bytes"] and archive["sha256"] == binding["archive_sha256"],
           "full stopped archive still matches real service metadata")
    plan = zip_plan(A, S, output / "artifact.zip")
    A.need(A.same(plan, report["zip_plan"]), "whole stopped ZIP directory unchanged")
    rows = report["origin"]["value"]["members"]
    A.need([p["path"] for p in rows] == plan["file_names"], "all origin members equal the full ZIP roster")
    root = output / "artifact"
    facts = {}
    with zipfile.ZipFile(output / "artifact.zip") as zipped:
        by_name = {p["path"]: p for p in rows}
        for item in zipped.infolist():
            if item.is_dir():
                A.need(zipped.read(item) == b"", "stopped directory CRC")
                continue
            pin = by_name[item.filename]
            h1 = hashlib.sha1(b"blob " + str(item.file_size).encode() + b"\0", usedforsecurity=False)
            h2, count = hashlib.sha256(), 0
            with zipped.open(item) as stream:
                while True:
                    block = stream.read(1 << 20)
                    if not block:
                        break
                    count += len(block)
                    A.need(count <= pin["bytes"], "stopped bounded member read")
                    h1.update(block)
                    h2.update(block)
            A.need(A.same(dict(blob_sha=h1.hexdigest(), bytes=count, sha256=h2.hexdigest()), A.simple(pin)),
                   "every complete stopped ZIP member CRC and three identities")
            facts[item.filename] = custody.fact(root / A.relative(item.filename), pin, S.BUDGETS["member_bytes"])
    A.need(A.same(facts, report["extracted_current_facts"]), "all nine current extraction fields remain unchanged")
    origin, original = S.report_origin(X, root, rows, binding)
    A.need(A.same(origin, report["origin"]["value"]) and A.same(original, report["original_success"]),
           "full original reports and origin recompute exactly")
    origin_fact = custody.fact(output / "origin.json", report["origin"]["fact"], S.BUDGETS["origin_bytes"])
    A.need(custody.read(output / "origin.json", origin_fact, S.BUDGETS["origin_bytes"]) == A.encode(origin),
           "complete canonical six-domain origin bytes")
    network = A.decode(custody.read(output / "network.json", report["network"], S.BUDGETS["api_bytes"]))
    A.need(A.same(network, report["network_value"]) and len(network) == 5
           and all(r["completed"] is True for r in network)
           and [r["kind"] for r in network] == ["run", "jobs", "job", "artifact", "download"],
           "all five complete HTTP operations and stopped byte counters")
    for row in network[:4]:
        kind = row["kind"]
        A.need(row["api_path"] == S.api_path(kind, X["request"]) and row["response_status"] == 200
               and row["authorization_sent_to"] == "api.github.com"
               and A.same(row["response"], A.simple(report["metadata_files"][kind])),
               "complete successful fixed API response receipt")
    download = network[-1]
    A.need(download["api_path"] == S.api_path("archive", X["request"])
           and download["response_status"] == 302 and download["storage_authorization_sent"] is False
           and download["signed_URL_or_Authorization_retained"] is False
           and download["downloaded_bytes"] == binding["archive_bytes"]
           and A.same(download["archive"], A.simple(archive))
           and 1 <= len(download["redirects"]) <= 4
           and all(r["authorization_sent"] is False for r in download["redirects"])
           and download["redirects"][-1]["status"] == 200,
           "complete authenticated-to-unauthenticated download receipt")
    expected_files = {"REPORT.json", "origin.json", "network.json", "artifact.zip",
                      *("metadata/" + k + ".json" for k in values),
                      *("artifact/" + name for name in plan["file_names"])}
    A.need(set(A.inventory(output)) == expected_files, "complete acquisition evidence population")
    for name, value in S.qualifications().items():
        A.need(report[name] is value, "acquisition preserves its limited qualification")
    custody.stable()
    return dict(schema="heptatorch.portable-source.acquisition-readback.v1", status=READ_PASS,
                context=context, request=X["request"], request_fact=X["request_fact"],
                association=binding, artifact_root=str(root), artifact_archive=archive,
                origin=dict(path=str(output / "origin.json"), **A.simple(origin_fact)),
                original_success=original, complete_members=len(rows),
                producer_checkout_required_separately=True,
                unchanged_d934_and_852500_full_admission_required=True, **S.qualifications())

def run(repository, input_path, input_sha256, request_path, request_sha256, output):
    S = load_support(repository)
    X = S.bootstrap(repository, input_path, input_sha256, request_path, request_sha256, "acquire", __file__)
    A = X["A"]
    context, output = S.context(X, output, "acquire", "run")
    output.mkdir(mode=0o700)
    (output / "metadata").mkdir(mode=0o700)
    report = dict(schema=SCHEMA, status="FAIL_REAL_ARTIFACT_ACQUISITION", context=context, input=X["input"],
                  request=X["request_fact"], output=str(output), stage="metadata", **S.qualifications())
    network = None
    try:
        network = Network(A, S, S.token())
        with A.deadline(S.BUDGETS["metadata"], "real producer metadata"):
            values = {kind: network.metadata(kind, X["request"], output / "metadata")
                      for kind in ("run", "jobs", "job", "artifact")}
            binding = S.bind_metadata(A, X["request"], values)
            report["association"] = binding
            report["metadata_files"] = {kind: X["custody"].fact(output / "metadata" / (kind + ".json"),
                                                               limit=S.BUDGETS["api_bytes"]) for kind in values}
            report["download_resources"] = S.resources(A, output, binding["archive_bytes"])
        report["stage"] = "download"
        with A.deadline(S.BUDGETS["download"], "whole original ZIP download"):
            report["archive"] = network.download(X["request"], binding, output / "artifact.zip")
        network.token = None
        report["network_value"] = network.records
        report["network"] = A.save(output / "network.json", network.records)
        report["stage"] = "extract-and-read"
        with A.deadline(S.BUDGETS["extract_and_read"], "complete extraction original reports and stopped read"):
            plan = zip_plan(A, S, output / "artifact.zip")
            report["extract_resources"] = S.resources(A, output, plan["declared_uncompressed_bytes"])
            rows, facts = extract(A, S, output / "artifact.zip", output / "artifact", plan)
            origin, original = S.report_origin(X, output / "artifact", rows, binding)
            origin_fact = A.save(output / "origin.json", origin)
            report.update(zip_plan=plan, extracted_current_facts=facts,
                          origin=dict(value=origin, fact=origin_fact), original_success=original,
                          status=PASS, stage="complete")
            report_fact = A.save(output / "REPORT.json", report)
            result = verify_saved(X, S, output, report)
            result["original_report"] = dict(fact=report_fact, value=report)
            return result
    except BaseException as error:
        report["status"] = "FAIL_REAL_ARTIFACT_ACQUISITION"
        report["error"] = S.safe_error(error, report["stage"])
        if network is not None:
            network.token = None
            report["network_partial"] = network.records
        target = output / ("FAILURE.json" if (output / "REPORT.json").exists() else "REPORT.json")
        if not target.exists():
            A.save(target, report)
        raise

def read_complete(repository, input_path, input_sha256, request_path, request_sha256, output):
    S = load_support(repository)
    X = S.bootstrap(repository, input_path, input_sha256, request_path, request_sha256, "acquire", __file__)
    A = X["A"]
    _, output = S.context(X, output, "acquire", "read")
    raw = X["custody"].read(output / "REPORT.json", limit=S.BUDGETS["report_bytes"])
    report = A.decode(raw)
    result = verify_saved(X, S, output, report)
    result["original_report"] = dict(fact=X["custody"].fact(output / "REPORT.json", limit=S.BUDGETS["report_bytes"]),
                                    value=report)
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("run", "read"))
    for name in ("repository", "input", "input-sha256", "request", "request-sha256", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--read-output", required=True)
    args = parser.parse_args()
    S = load_support(args.repository)
    A = S.common(args.repository)
    target = A.plain(args.read_output)
    for source in (args.repository, args.output, args.request):
        A.need(not target.is_relative_to(A.plain(source)), "external acquisition readback is outside every verified domain")
    A.need(not target.exists() and target.parent.is_dir(), "fresh independent whole acquisition readback")
    try:
        with A.deadline(S.BUDGETS["acquire" if args.mode == "run" else "read"], "whole artifact acquisition entry"):
            result = (run if args.mode == "run" else read_complete)(
                args.repository, args.input, args.input_sha256, args.request, args.request_sha256, args.output)
            saved = A.save(target, result)
        print(json.dumps(dict(status=result["status"], origin=result["origin"],
                              acquisition_readback=dict(path=str(target), **A.simple(saved)),
                              artifact_root=result["artifact_root"],
                              artifact_archive=result["artifact_archive"]["path"],
                              exact_source_oracle_qualification=False), sort_keys=True))
        return 0
    except BaseException as error:
        failure = dict(status="FAIL_REAL_ARTIFACT_ACQUISITION_ENTRY",
                       error=S.safe_error(error, "entry"), **S.qualifications())
        if not target.exists():
            A.save(target, failure)
        print(json.dumps(failure, sort_keys=True))
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
