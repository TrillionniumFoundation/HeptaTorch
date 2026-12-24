#!/usr/bin/env python3
"""Recover six exact SOURCE originals to fixed-repository immutable UTF8 blobs."""
import argparse
import base64
import binascii
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import traceback
import types
import urllib.error
import urllib.request

PREFIX = "continuation/truth_owner_source_artifact_readback_v1/"
EXPECTED = json.loads(r'''{
  "schema": "heptatorch.truth-owner.source-originals.readback-input.v1",
  "repository": "TrillionniumFoundation/HeptaTorch",
  "original_run": 51574868040,
  "original_job": 159402256524,
  "original_job_name": "source",
  "original_attempt": 1,
  "original_head": "0297d468ce9e0e5fb1c9b5725e481471aa4979c0",
  "original_workflow": ".github/workflows/hia-truth-readonly-owner-native.yml",
  "original_job_conclusion": "success",
  "original_artifact": 17764527175,
  "original_artifact_name": "truth-readonly-owner-source-51574868040-1",
  "original_artifact_bytes": 57929136,
  "original_artifact_declared_digest": "sha256:d0cd9a74db4010fb7e42b753f926ed6acc9799b64a2e0a55e2931a397badc05c",
  "reader": {
    "path": "continuation/truth_owner_source_artifact_readback_v1/retained/read_original_reports.py",
    "blob_sha": "a254e51aa880d3d8006ed30a72f6604119e09fa4",
    "bytes": 36491,
    "sha256": "831ba73e61edfd084570166969d611e9c61107b65465deb1a12678230c291562"
  },
  "limits": {
    "max_single_range_bytes": 33554432,
    "max_transferred_bytes": 134217728,
    "max_requests": 256,
    "cache_block_bytes": 1048576,
    "max_cache_bytes": 12582912,
    "max_archive_members": 200000,
    "max_member_bytes": 16777216,
    "max_selected_bytes": 67108864,
    "max_console_stderr_bytes": 65536
  },
  "console_limit": 2097152,
  "git": {
    "repository": "TrillionniumFoundation/HeptaTorch",
    "part_bytes": 400000,
    "max_parts": 38,
    "max_POSTs": 39,
    "max_GETs": 39,
    "response_bytes": 2097152,
    "request_body_bytes": 2097152,
    "retries": 0,
    "only_routes": [
      "POST /git/blobs",
      "GET /git/blobs/{sha}"
    ],
    "write_refs": false
  },
  "members": [
    {
      "role": "source-workflow-report",
      "suffix": "run/report.json",
      "blob_sha": "ad7997fc05385d20bf94e3b8fd22f12284913b59",
      "bytes": 5278225,
      "sha256": "51042a6e9d09c789313fe52cb6b8b33996142fec955053a9c9fcb45bb5b308d5"
    },
    {
      "role": "truth-source-report",
      "suffix": "run/truth-source/report.json",
      "blob_sha": "d0a32bdd406f84f72325f8030ae389431ed2692e",
      "bytes": 772178,
      "sha256": "21da872f51cf4b595a058638bca0f749cde293c74cf1b12405c401fe32a266e4"
    },
    {
      "role": "owner-repair-report",
      "suffix": "run/repair/REPORT.json",
      "blob_sha": "a68404e851e16c5372ad9e600ac01c7e6b617447",
      "bytes": 881466,
      "sha256": "461238cce44303ad848e5a16cbdca1465042cd5ee60df451ea378f8bc40c7346"
    },
    {
      "role": "truth-source-readback",
      "suffix": "run/readbacks/truth-source.json",
      "blob_sha": "da05192a826286ae5dd726d3ed6bfd10981f0fb5",
      "bytes": 1218448,
      "sha256": "966a0cfa5e1cd8a74b472ba132852ac74f985150a254eed83aac26e6da5ea044"
    },
    {
      "role": "owner-repair-readback",
      "suffix": "run/readbacks/repair.json",
      "blob_sha": "688b3443c0b0775efcda9919d238bcd6f12918cd",
      "bytes": 771178,
      "sha256": "e95e0cab84cdcb5af3fa7c0469b3b441224422da54b92673889c0fdac25791b3"
    },
    {
      "role": "complete-file-inventory",
      "suffix": "complete-file-inventory.json",
      "blob_sha": "4ab9961f4e009d6101f498568a8e568ee7846f5d",
      "bytes": 5001203,
      "sha256": "8ba5cb3c31565dea3a7e95dff2212b3b2fd57c66d1bf02f7c9a41d35f84686db"
    }
  ],
  "selected_bytes": 13922698,
  "scope": {
    "exact_source_job_completed_required": true,
    "entire_run_completed_required": false,
    "original_UTF8_preserved_without_JSON_reserialization": true,
    "original_statuses_reclassified": false,
    "actual_native": false,
    "actual_Torch": false,
    "whole_original_archive_digest_verified": false,
    "immutable_parts_full_readback_required": true,
    "no_old_session_or_log_request": true
  }
}''')
API_LIMIT = 2097152
PART_BYTES = 400000
MAX_PARTS = 38
MAX_GIT_POSTS = 39
MAX_GIT_GETS = 39
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_WORKSPACE", "RUNNER_TEMP")

def need(value, label):
    if not value:
        raise ValueError(label)

def identity(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
            "blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()}

def check(raw, pin, label):
    got = identity(raw)
    need(got["bytes"] == pin["bytes"] and got["sha256"] == pin["sha256"]
         and ("blob_sha" not in pin or got["blob_sha"] == pin["blob_sha"]), label)

def load_exact(root, pin):
    path = root / pin["path"]
    need(path.resolve(strict=True) == path and not path.is_symlink(), "exact regular program path")
    raw = path.read_bytes()
    need(set(("blob_sha","bytes","sha256")) <= set(pin), "full source identity contract")
    check(raw, pin, "complete original file identity")
    return raw

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False)+"\n").encode("ascii")

def save(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, "whole saved readback")
    return {"path":path.name, **identity(raw)}


def split_utf8(raw):
    need(type(raw) is bytes, "complete original byte input")
    raw.decode("utf-8", "strict")
    pieces = []
    offset = 0
    while offset < len(raw):
        end = min(offset + PART_BYTES, len(raw))
        if end < len(raw):
            while end > offset and raw[end] & 0xC0 == 0x80:
                end -= 1
        need(end > offset, "nonempty complete UTF8 code-point segment")
        piece = raw[offset:end]
        piece.decode("utf-8", "strict")
        need(len(piece) <= PART_BYTES, "unchanged fixed UTF8 segment bound")
        pieces.append((offset, piece))
        offset = end
    if not pieces:
        pieces = [(0, b"")]
    need(b"".join(piece for _,piece in pieces) == raw, "complete local UTF8 segmentation inverse")
    return pieces


def actual_blob_transport(reader, token):
    opener = urllib.request.build_opener(reader.NoRedirect)
    def request(method, relative, body):
        need((method == "POST" and relative == "/git/blobs")
             or (method == "GET" and re.fullmatch(r"/git/blobs/[0-9a-f]{40}", relative)),
             "only immutable Git blob API routes")
        need(body is None if method == "GET" else type(body) is bytes and len(body) <= API_LIMIT,
             "bounded exact blob API request body")
        url = "https://api.github.com/repos/" + EXPECTED["repository"] + relative
        req = urllib.request.Request(url, data=body, method=method, headers={
            "Authorization":"Bearer " + token, "Accept":"application/vnd.github+json",
            "Content-Type":"application/json; charset=utf-8", "X-GitHub-Api-Version":"2022-11-28",
            "User-Agent":"heptatorch-exact-source-originals"})
        try:
            response = opener.open(req, timeout=30)
        except urllib.error.HTTPError as error:
            response = error
        except urllib.error.URLError:
            raise RuntimeError("fixed Git blob transport failed") from None
        try:
            return response.status, response.read(API_LIMIT + 1)
        finally:
            response.close()
    return request


class BlobPublisher:
    def __init__(self, transport, directory=None):
        self.transport, self.directory = transport, directory
        self.posts, self.gets = 0, 0
        self.receipts, self.states, self.verified = [], {}, {}
        if directory is not None:
            need(not directory.exists(), "fresh immutable blob response custody")
            directory.mkdir()

    def exchange(self, method, relative, body, expected_status):
        need((method == "POST" and relative == "/git/blobs")
             or (method == "GET" and re.fullmatch(r"/git/blobs/[0-9a-f]{40}", relative)),
             "only fixed immutable blob operations")
        need(body is None if method == "GET" else type(body) is bytes and len(body) <= API_LIMIT,
             "unchanged2MiB API request ceiling")
        if method == "POST":
            need(self.posts < MAX_GIT_POSTS, "finite immutable POST count")
            self.posts += 1
        else:
            need(self.gets < MAX_GIT_GETS, "finite complete blob GET count")
            self.gets += 1
        receipt = {"ordinal":len(self.receipts), "method":method, "relative":relative,
                   "request_body":None if body is None else identity(body),
                   "response_read_bound":API_LIMIT + 1, "status":"RESERVED_BEFORE_IO"}
        self.receipts.append(receipt)
        try:
            status, raw = self.transport(method, relative, body)
            need(type(status) is int and type(raw) is bytes, "complete transport response types")
            receipt["HTTP_status"] = status
            receipt["returned_body_bytes"] = len(raw)
            need(len(raw) <= API_LIMIT, "unchanged2MiB complete API response ceiling")
            receipt["complete_response"] = identity(raw)
            if self.directory is not None:
                receipt["retained_response"] = save(
                    self.directory / ("%03d-%s.json" % (receipt["ordinal"], method)), raw)
            need(status == expected_status, "exact immutable blob HTTP status; no redirects or retries")
            value = json.loads(raw)
            need(type(value) is dict, "complete immutable blob response object")
            receipt["status"] = "COMPLETE_FIXED_API_RESPONSE"
            return value
        except BaseException as error:
            receipt["status"] = "FAILED_NO_RETRY"
            receipt["error"] = {"type":type(error).__name__, "message":str(error)}
            raise

    def publish(self, raw, pin):
        check(raw, pin, "whole immutable blob source identity")
        text = raw.decode("utf-8", "strict")
        need(len(raw) <= PART_BYTES, "all immutable UTF8 blobs bounded400000")
        sha = identity(raw)["blob_sha"]
        if sha in self.states:
            need(self.states[sha] == "WHOLE_READBACK_VERIFIED" and self.verified[sha] == raw,
                 "attempted or failed immutable blob is never retried")
            return {"identity":identity(raw), "complete_readback":True, "new_HTTP_requests":0,
                    "reused_same_process_verified_object":True}
        self.states[sha] = "RESERVED_BEFORE_POST"
        start = len(self.receipts)
        body = json.dumps({"content":text, "encoding":"utf-8"},
                          ensure_ascii=False, separators=(",",":")).encode("utf-8")
        try:
            result = self.exchange("POST", "/git/blobs", body, 201)
            need(result.get("sha") == sha and result.get("url") ==
                 "https://api.github.com/repos/" + EXPECTED["repository"] + "/git/blobs/" + sha,
                 "exact created immutable Git blob identity and repository")
            self.states[sha] = "POST_CONFIRMED"
            result = self.exchange("GET", "/git/blobs/" + sha, None, 200)
            need(result.get("sha") == sha and type(result.get("size")) is int
                 and result["size"] == len(raw) and result.get("encoding") == "base64"
                 and result.get("url") ==
                 "https://api.github.com/repos/" + EXPECTED["repository"] + "/git/blobs/" + sha
                 and type(result.get("content")) is str,
                 "exact complete immutable blob readback metadata")
            encoded = result["content"].replace("\n", "")
            reread = base64.b64decode(encoded, validate=True)
            need(base64.b64encode(reread).decode("ascii") == encoded, "canonical complete base64 body")
            check(reread, pin, "whole reread immutable blob identity")
            need(reread == raw and reread.decode("utf-8", "strict") == text,
                 "every original UTF8 byte preserved by Git readback")
            self.verified[sha] = reread
            self.states[sha] = "WHOLE_READBACK_VERIFIED"
            return {"identity":identity(raw), "complete_readback":True,
                    "new_HTTP_requests":len(self.receipts)-start,
                    "reused_same_process_verified_object":False}
        except BaseException:
            self.states[sha] = "FAILED_NO_RETRY"
            raise


def transfer_source_controls():
    rows = []
    for text in ("\u03bb", "\u4e2d", "\U0001f642"):
        raw = b"x" * (PART_BYTES - 1) + text.encode("utf-8") + b"\n"
        pieces = split_utf8(raw)
        need(len(pieces) == 2 and pieces[0][0] == 0 and len(pieces[0][1]) == PART_BYTES-1
             and pieces[1][0] == PART_BYTES-1
             and b"".join(value for _,value in pieces) == raw,
             "actual 2/3/4-byte UTF8 boundary-preserving split")
    rows.append({"case":"complete-UTF8-boundaries","expected_rejection":False,"status":"PASS"})

    class Adapter:
        def __init__(self, defect=None):
            self.defect, self.calls, self.stored = defect, [], {}
        def __call__(self, method, relative, body):
            self.calls.append((method,relative))
            if method == "POST":
                value = json.loads(body)
                need(set(value) == {"content","encoding"} and value["encoding"] == "utf-8",
                     "actual transfer SOURCE request payload")
                raw = value["content"].encode("utf-8")
                sha = identity(raw)["blob_sha"]
                self.stored[sha] = raw
                if self.defect == "post-status":
                    return 403, b'{"message":"controlled refusal"}\n'
                if self.defect == "redirect":
                    return 302, b'{"message":"controlled redirect"}\n'
                if self.defect == "post-sha":
                    sha = "0"*40
                return 201, encode({"sha":sha, "url":
                    "https://api.github.com/repos/"+EXPECTED["repository"]+"/git/blobs/"+sha})
            sha = relative.rsplit("/",1)[-1]
            raw = self.stored[sha]
            if self.defect == "get-status":
                return 503, b'{"message":"controlled unavailable"}\n'
            if self.defect == "get-overlong":
                return 200, b"x" * (API_LIMIT+1)
            content = base64.b64encode(raw[::-1] if self.defect == "get-bytes" else raw).decode("ascii")
            if self.defect == "get-base64":
                content = "!"
            return 200, encode({"sha":sha,"size":len(raw),"encoding":"base64","content":content,
                "url":"https://api.github.com/repos/"+EXPECTED["repository"]+"/git/blobs/"+sha})

    raw = b'{"original":"raw UTF8 \xce\xbb, spacing and newline stay exact"}\n'
    pin = identity(raw)
    adapter = Adapter()
    publisher = BlobPublisher(adapter)
    result = publisher.publish(raw,pin)
    need(result["complete_readback"] is True and result["new_HTTP_requests"] == 2
         and adapter.calls == [("POST","/git/blobs"),("GET","/git/blobs/"+pin["blob_sha"])]
         and publisher.verified[pin["blob_sha"]] == raw, "same exact actual POST/GET implementation")
    rows.append({"case":"complete-immutable-blob-roundtrip","expected_rejection":False,"status":"PASS"})
    result = publisher.publish(raw,pin)
    need(result["new_HTTP_requests"] == 0 and len(adapter.calls) == 2,
         "duplicate same-process whole-verified immutable blob reuses only exact bytes")
    rows.append({"case":"verified-identical-object-reuse","expected_rejection":False,"status":"PASS"})

    for name, body, expected_pin in (
        ("invalid-UTF8-before-network", b"\xff", identity(b"\xff")),
        ("wrong-original-identity-before-network", raw, dict(pin, sha256="0"*64))):
        adapter = Adapter()
        publisher = BlobPublisher(adapter)
        try:
            publisher.publish(body, expected_pin)
        except ValueError:
            need(adapter.calls == [] and publisher.posts == publisher.gets == 0,
                 "failed local original admission performs no I/O")
        else:
            raise AssertionError("invalid original bytes admitted")
        rows.append({"case":name,"expected_rejection":True,"status":"REJECTED"})

    for defect, expected_calls in (("post-status",1),("post-sha",1),("get-status",2),
                                    ("get-bytes",2),("get-base64",2),("get-overlong",2),("redirect",1)):
        adapter = Adapter(defect)
        publisher = BlobPublisher(adapter)
        try:
            publisher.publish(raw,pin)
        except (ValueError, binascii.Error):
            need(len(adapter.calls) == expected_calls
                 and publisher.states[pin["blob_sha"]] == "FAILED_NO_RETRY",
                 "exact controlled immutable transfer failure")
        else:
            raise AssertionError("controlled transfer defect admitted")
        before = list(adapter.calls)
        try:
            publisher.publish(raw,pin)
        except ValueError:
            need(adapter.calls == before, "failed exact blob is never retried")
        else:
            raise AssertionError("failed blob retried")
        rows.append({"case":defect+"-no-retry","expected_rejection":True,"status":"REJECTED",
                     "actual_adapter_calls":expected_calls})

    adapter = Adapter()
    publisher = BlobPublisher(adapter)
    try:
        publisher.exchange("POST", "/git/refs", b"{}", 201)
    except ValueError:
        need(adapter.calls == [] and not publisher.receipts,
             "ref endpoint rejected before any transport")
    else:
        raise AssertionError("non-blob API route admitted")
    rows.append({"case":"non-blob-route-before-network","expected_rejection":True,"status":"REJECTED"})
    need(len(rows) == 13 and sum(row["expected_rejection"] for row in rows) == 10,
         "complete fixed transfer SOURCE controls")
    return {"schema":"heptatorch.truth-source.immutable-blob-transfer-controls.v1","status":"PASS",
            "controls":rows,"total":13,"positive":3,"negative":10,
            "actual_CPython":True,"actual_HTTP":False,"actual_native":False,"actual_Torch":False,
            "refs_written":False,"qualification":False}


def source_controls(reader):
    original = reader.selftest(EXPECTED["limits"])
    need(original["status"] == "PASS" and len(original["checks"]) == 12
         and original["actual_CPython"] is True and original["actual_HTTP"] is False
         and original["actual_native"] is False, "all twelve actual original range/transfer controls")
    transfer = transfer_source_controls()
    return {"schema":"heptatorch.truth-owner.source-originals.source-controls.v1",
            "status":"PASS_COMPLETE_RANGE_AND_IMMUTABLE_TRANSFER_SOURCE_ONLY",
            "original_reader":EXPECTED["reader"], "original_range_controls":original,
            "immutable_blob_transfer_controls":transfer,"total":25,
            "actual_CPython":True,"actual_HTTP":False,"actual_native":False,"actual_Torch":False,
            "refs_written":False,"qualification":False}


def current_context():
    value = {key:os.environ.get(key) for key in PUBLIC_FIELDS}
    need(all(type(item) is str and item and "\0" not in item for item in value.values()),
         "actual complete public job context")
    need(value["GITHUB_ACTIONS"] == "true" and value["GITHUB_REPOSITORY"] == EXPECTED["repository"]
         and value["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
         and value["GITHUB_JOB"] == "truth-source-originals"
         and re.fullmatch(r"[0-9a-f]{40}",value["GITHUB_SHA"]) is not None,
         "actual authorized independent SOURCE-originals job")
    return value


def bootstrap(args):
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
         and sys.flags.optimize == 0, "exact actual CPython3.12 -I -S -B")
    root = Path(args.repository).absolute()
    need(root.resolve(strict=True) == root and root == Path.cwd(), "canonical checkout and exact cwd")
    path = Path(args.input).absolute()
    need(path == root / PREFIX / "input.json", "fixed independent SOURCE-original input path")
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "complete caller-bound input")
    config = json.loads(raw)
    need(raw == encode(config), "entire canonical owned input bytes")
    need(type(config) is dict and set(config) == set(EXPECTED)|{"program"}
         and {key:config[key] for key in EXPECTED} == EXPECTED, "all exact fixed input fields")
    pin = config["program"]
    need(pin["path"] == PREFIX+"read_source_originals.py"
         and Path(__file__).absolute() == root/pin["path"], "exact whole program path")
    load_exact(root,pin)
    body = load_exact(root,config["reader"])
    reader = types.ModuleType("truth_source_unchanged_range_reader")
    reader.__file__ = str(root/config["reader"]["path"])
    sys.modules[reader.__name__] = reader
    exec(compile(body,reader.__file__,"exec",dont_inherit=True,optimize=0),reader.__dict__)
    output = Path(args.output).absolute()
    need(output.resolve() == output and not output.exists()
         and not output.is_relative_to(root), "fresh independent output outside checkout")
    need(output.parent.is_dir() and not output.parent.is_symlink(), "existing canonical output parent")
    output.mkdir(mode=0o700)
    save(output/"complete-input.json",raw)
    context = current_context()
    need((root/".git/HEAD").read_bytes() == (context["GITHUB_SHA"]+"\n").encode("ascii"),
         "exact current detached checkout head")
    need(root == Path(context["GITHUB_WORKSPACE"])/".truth-source-originals-current"
         and output.parent == Path(context["RUNNER_TEMP"])/("heptatorch-truth-source-originals-"
             +context["GITHUB_RUN_ID"]+"-"+context["GITHUB_RUN_ATTEMPT"])
         and output.name == args.mode, "exact fresh same-job SOURCE and capture roots")
    return root,config,reader,output,context


def metadata_admission(reader, config, token, directory):
    values, originals = {}, {}
    for role,relative in (
        ("original-run","/actions/runs/"+str(config["original_run"])),
        ("original-job","/actions/jobs/"+str(config["original_job"])),
        ("original-artifact","/actions/artifacts/"+str(config["original_artifact"]))):
        raw,value = reader.api_json(config["repository"],relative,token)
        save(directory/(role+".json"),raw)
        values[role],originals[role] = value, {"identity":identity(raw),"utf8":raw.decode("utf-8","strict")}
    run,job,artifact = (values[key] for key in ("original-run","original-job","original-artifact"))
    need(run["id"] == config["original_run"] and run["head_sha"] == config["original_head"]
         and run["path"] == config["original_workflow"] and run["run_attempt"] == config["original_attempt"]
         and run["event"] == "push" and run["head_branch"] == "hia/continuation-20261215"
         and run["repository"]["full_name"] == config["repository"]
         and run["head_repository"]["full_name"] == config["repository"],
         "exact original run identity without an entire-run completion requirement")
    need(job["id"] == config["original_job"] and job["run_id"] == config["original_run"]
         and job["head_sha"] == config["original_head"] and job["run_attempt"] == config["original_attempt"]
         and job["name"] == config["original_job_name"] and job["status"] == "completed"
         and job["conclusion"] == config["original_job_conclusion"],
         "exact original completed successful SOURCE job")
    need(artifact["id"] == config["original_artifact"] and artifact["name"] == config["original_artifact_name"]
         and artifact["size_in_bytes"] == config["original_artifact_bytes"] and artifact["expired"] is False
         and artifact["digest"] == config["original_artifact_declared_digest"]
         and artifact["workflow_run"]["id"] == config["original_run"]
         and artifact["workflow_run"]["head_sha"] == config["original_head"],
         "exact original unexpired SOURCE artifact metadata")
    return {"metadata_GETs":3,"original_run":run["id"],"original_job":job["id"],
            "original_artifact":artifact["id"],"original_head":run["head_sha"],
            "observed_run_status":run["status"],"observed_run_conclusion":run["conclusion"],
            "source_job_status":job["status"],"source_job_conclusion":job["conclusion"],
            "entire_run_completion_required":False,"complete_original_metadata":originals}


def source_report(config, context, controls):
    return {"schema":"heptatorch.truth-owner.source-originals.actual-source.v1",
            "status":"PASS_ACTUAL_RANGE_AND_IMMUTABLE_TRANSFER_SOURCE_ONLY",
            "context":context,"program":config["program"],"reader":config["reader"],
            "complete_input_identity":identity(encode(config)),"complete_controls":controls,
            "actual_CPython":True,"actual_HTTP":False,"actual_native":False,"actual_Torch":False,
            "refs_written":False,"qualification":False}


def bind_prior_source(source, output, expected):
    need(source == output.parent/"source" and source.resolve(strict=True) == source,
         "same-job exact preceding SOURCE output")
    path = source/"report.json"
    need(path.is_file() and not path.is_symlink(), "complete preceding SOURCE report")
    raw = path.read_bytes()
    need(len(raw) <= API_LIMIT and raw == encode(expected),
         "whole preceding actual SOURCE report and repeated25 controls match exactly")
    console_raw = (source/"console-manifest.json").read_bytes()
    expected_console = {"schema":"heptatorch.truth-owner.source-originals.source-console.v1",
        "status":expected["status"],"report":{"path":"report.json",**identity(raw)},
        "actual_HTTP":False,"actual_native":False,"actual_Torch":False,"refs_written":False}
    need(console_raw == encode(expected_console), "entire preceding SOURCE console receipt")
    return {"report":identity(raw),"complete_value":expected,
            "console_identity":identity(console_raw),"console_bytes":len(console_raw)}


def recover_and_publish(config, reader, output, report, source_evidence):
    token = os.environ.get("GH_TOKEN","")
    need(type(token) is str and token, "fixed Actions read and immutable blob token")
    report["admission"] = metadata_admission(reader,config,token,output)
    report["artifact_redirect_attempts"] = 1
    url = reader.signed_artifact_url(config["repository"],config["original_artifact"],token)
    report["artifact_redirect_complete"] = True
    source = reader.RangeFile(config["original_artifact_bytes"],
                             reader.actual_fetch(url,config["original_artifact_bytes"]),config["limits"])
    selected_directory = output/"selected"
    selected_directory.mkdir()
    selectors = [{"role":item["role"],"suffix":item["suffix"],"json":False} for item in config["members"]]
    try:
        selected = reader.selected_members(source,selectors,config["limits"],selected_directory)
        report["selection"] = selected
        save(output/"complete-selection.json",encode(selected))
        need(len(selected["members"]) == len(config["members"]) == 6
             and all(row["status"] == "COMPLETE_ORIGINAL_MEMBER" for row in selected["members"]),
             "all six complete original report members recovered")
        need(selected["attempted_selected_bytes"] == selected["complete_selected_bytes"]
             == config["selected_bytes"], "exact13,922,698 attempted and complete original bytes")
    finally:
        report["range_transport"] = {"transferred":source.transferred,
            "requested_bytes":source.requested_bytes,"reserved_body_bytes":source.reserved_body_bytes,
            "complete_attempts":source.attempts,"complete_ranges":source.ranges,
            "HTTP_attempt_count":len(source.attempts),"failed_attempts_consume_budget":True,
            "retries":0}
        source.close()
    originals = []
    part_count = 0
    for fixed,row in zip(config["members"],selected["members"]):
        need(row["role"] == fixed["role"] and row["requested_suffix"] == fixed["suffix"],
             "entire fixed six-member selection order")
        path = selected_directory/row["retained"]["path"]
        raw = path.read_bytes()
        check(raw,fixed,"complete original selected report identity")
        check(raw,row["retained"],"complete retained member identity")
        raw.decode("utf-8","strict")
        pieces = split_utf8(raw)
        part_count += len(pieces)
        originals.append((fixed,row,raw,pieces))
    need(part_count == MAX_PARTS == config["git"]["max_parts"],
         "exact38 bounded original UTF8 segments before any Git publication")
    report["all_six_original_identities_verified_before_publication"] = True
    parts_directory = output/"parts"
    parts_directory.mkdir()
    publisher = BlobPublisher(actual_blob_transport(reader,token),output/"git-responses")
    recovered = []
    try:
        for fixed,row,raw,pieces in originals:
            destination = parts_directory/fixed["role"]
            destination.mkdir()
            parts, rebuilt = [], []
            for ordinal,(offset,piece) in enumerate(pieces):
                name = "%04d.utf8" % ordinal
                pin = identity(piece)
                saved = save(destination/name,piece)
                publication = publisher.publish(piece,pin)
                reread = publisher.verified[pin["blob_sha"]]
                need(reread == piece, "whole immutable segment used for actual reconstruction")
                rebuilt.append(reread)
                parts.append({"ordinal":ordinal,"offset":offset,
                    "path":PREFIX+"originals/"+fixed["role"]+"/"+name,**pin,
                    "complete_Git_readback":publication,"retained_local":saved})
            whole = b"".join(rebuilt)
            check(whole,fixed,"whole reconstructed original three identities")
            need(whole == raw and whole.decode("utf-8","strict") == raw.decode("utf-8","strict"),
                 "all original UTF8 bytes preserved without JSON reserialization")
            recovered.append({"role":fixed["role"],"requested_suffix":fixed["suffix"],
                "actual_archive_member":row["archive_path"],
                "identity":{key:fixed[key] for key in ("blob_sha","bytes","sha256")},
                "original_whole_blob_created":False,"storage":"complete ordered UTF8 immutable Git parts",
                "parts":parts,"complete_original_reassembled_from_Git_readbacks":True,
                "original_JSON_bytes_reserialized":False})
        need(len(recovered) == 6 and sum(len(item["parts"]) for item in recovered) == 38
             and sum(item["identity"]["bytes"] for item in recovered) == config["selected_bytes"],
             "entire six-report immutable recovery population")
        manifest = {"schema":"heptatorch.truth-owner.source-originals.immutable-manifest.v1",
            "status":"PASS_COMPLETE_SIX_SOURCE_ORIGINALS_IMMUTABLE_GIT_PARTS",
            "repository":config["repository"],"input_identity":identity(encode(config)),
            "program":config["program"],"original_source":{key:config[key] for key in (
                "original_run","original_job","original_attempt","original_head","original_workflow",
                "original_artifact","original_artifact_name","original_artifact_bytes",
                "original_artifact_declared_digest")},
            "admission":report["admission"],"complete_source_evidence":source_evidence,
            "range_transport":report["range_transport"],"selected_original_bytes":config["selected_bytes"],
            "original_members":recovered,"original_member_count":6,"UTF8_part_count":38,
            "complete_part_publication_receipts":list(publisher.receipts),
            "part_POSTs":publisher.posts,"part_GETs":publisher.gets,
            "limits":config["limits"],"git_limits":config["git"],"console_limit":config["console_limit"],
            "whole_original_archive_digest_verified":False,"original_statuses_reclassified":False,
            "actual_native":False,"actual_Torch":False,"native_qualification_granted":False,
            "full_PyTorch_qualification":False,"refs_written":False,"old_session_used":False}
        manifest_raw = encode(manifest)
        need(len(manifest_raw) <= PART_BYTES, "complete small immutable manifest within original part cap")
        manifest_pin = identity(manifest_raw)
        save(output/"immutable-manifest.json",manifest_raw)
        publication = publisher.publish(manifest_raw,manifest_pin)
        report["manifest"] = {"path":PREFIX+"originals/immutable-manifest.json",**manifest_pin,
                              "complete_Git_readback":publication}
        report["complete_manifest_value"] = manifest
        report["status"] = "PASS_COMPLETE_SIX_SOURCE_ORIGINALS_IMMUTABLE_GIT_PARTS"
    finally:
        report["immutable_blob_transport"] = {"POSTs":publisher.posts,"GETs":publisher.gets,
            "complete_receipts":publisher.receipts,"object_states":publisher.states,
            "refs_written":False,"retries":0}
        save(output/"complete-git-receipts.json",encode(report["immutable_blob_transport"]))


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode",choices=("source","capture"))
    for name in ("repository","input","input-sha256","output"):
        parser.add_argument("--"+name,required=True)
    parser.add_argument("--source")
    args = parser.parse_args()
    root,config,reader,output,context = bootstrap(args)
    report = {"schema":"heptatorch.truth-owner.source-originals.capture.v1",
        "status":"FAIL_COMPLETE_SOURCE_ORIGINAL_RECOVERY_PRESERVED","context":context,
        "program":config["program"],"actual_CPython":True,"actual_native":False,"actual_Torch":False,
        "native_qualification_granted":False,"full_PyTorch_qualification":False,
        "whole_original_archive_digest_verified":False,"original_statuses_reclassified":False,
        "refs_written":False,"artifact_redirect_attempts":0,"artifact_redirect_complete":False,
        "limits":config["limits"],"git_limits":config["git"],"primary":None}
    exit_code, preceding_console_bytes = 1, 0
    try:
        controls = source_controls(reader)
        save(output/"complete-source-controls.json",encode(controls))
        expected_source = source_report(config,context,controls)
        if args.mode == "source":
            need(not os.environ.get("GH_TOKEN") and not os.environ.get("GITHUB_TOKEN"),
                 "SOURCE controls execute without any token")
            report = expected_source
            exit_code = 0
        else:
            need(args.source is not None, "capture requires actual preceding same-job SOURCE")
            evidence = bind_prior_source(Path(args.source).absolute(),output,expected_source)
            preceding_console_bytes = evidence["console_bytes"]
            report["complete_preceding_source"] = evidence
            recover_and_publish(config,reader,output,report,evidence)
            exit_code = 0
    except BaseException as error:
        report["primary"] = {"type":type(error).__name__,"message":str(error),
                             "traceback":traceback.format_exc()}
    finally:
        retained = save(output/"report.json",encode(report))
        if args.mode == "source" and exit_code == 0:
            console = {"schema":"heptatorch.truth-owner.source-originals.source-console.v1",
                "status":report["status"],"report":retained,"actual_HTTP":False,
                "actual_native":False,"actual_Torch":False,"refs_written":False}
        elif exit_code == 0:
            console = {"schema":"heptatorch.truth-owner.source-originals.capture-console.v1",
                "status":report["status"],"report":retained,"manifest":report["manifest"],
                "complete_manifest_value":report["complete_manifest_value"],
                "actual_native":False,"actual_Torch":False,"refs_written":False}
        else:
            console = {"schema":"heptatorch.truth-owner.source-originals.failure-console.v1",
                "status":report["status"],"report":retained,"complete_primary":report["primary"],
                "actual_native":False,"actual_Torch":False,"refs_written":False}
        console_raw = encode(console)
        need(len(console_raw)+preceding_console_bytes <= config["console_limit"],
             "one shared unchanged2MiB stdout budget")
        save(output/"console-manifest.json",console_raw)
        sys.stdout.buffer.write(console_raw)
        sys.stdout.buffer.flush()
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
