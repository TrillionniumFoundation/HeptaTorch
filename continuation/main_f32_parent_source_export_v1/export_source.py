#!/usr/bin/env python3
"""Execute the fixed source-only capsule and export complete source domains."""
import argparse
import base64
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import time
import traceback
import types
import urllib.error
import urllib.request

PREFIX = "continuation/main_f32_parent_source_export_v1/"
SCHEMA = "heptatorch.main-f32-parent-source-export.input.v1"
EXPECTED = {"repository": "TrillionniumFoundation/HeptaTorch"}
MAIN_COMMIT = "e452f2518b743c202ee12d4f073f7a7b7aef8cf6"
MAIN_TREE = "812474713a9790fc6c65ba281f5e9c7dbc5655cb"
API_LIMIT = 2097152
PART_BYTES = 400000
MAX_PARTS = 157
MAX_GIT_POSTS = 158
MAX_GIT_GETS = 158
FILE_LIMIT = 16 * 1024 * 1024
SELECTED_LIMIT = 64 * 1024 * 1024
CONTEXT_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                  "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                  "GITHUB_WORKSPACE", "RUNNER_TEMP")
PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
            "st_size", "st_mtime_ns", "st_ctime_ns")
PRIORITY_ROLES = ("export-failure", "publication-failure", "export-manifest",
                  "publication-result", "final-readback", "source-stderr",
                  "launch-preflight-stderr", "launch-prepare-stderr",
                  "launch-publish-stderr", "launch-read-stderr")

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

# BEGIN_UNCHANGED_BLOB_HELPERS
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


# END_UNCHANGED_BLOB_HELPERS

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))

def same(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return left.keys() == right.keys() and all(same(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(same(a, b) for a, b in zip(left, right))
    return left == right

def safe_relative(name):
    need(type(name) is str and bool(name), "nonempty relative path")
    p = PurePosixPath(name)
    need(not p.is_absolute() and p.as_posix() == name and "\\" not in name
         and "\0" not in name and all(x not in ("", ".", "..") for x in p.parts),
         "complete canonical relative path")
    return p

def canonical(path, *, exists=True):
    p = Path(path)
    need(p.is_absolute() and p.resolve(strict=exists) == p
         and not any(x.is_symlink() for x in (p, *p.parents)), "absolute canonical path")
    return p

def read_file(path, pin=None, limit=FILE_LIMIT):
    path = canonical(path)
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 <= before.st_size <= limit, "complete bounded regular file")
        physical = {key: getattr(before, key) for key in PHYSICAL}
        raw = stream.read(before.st_size + 1)
        need(len(raw) == before.st_size and
             physical == {key: getattr(os.fstat(stream.fileno()), key) for key in PHYSICAL},
             "entire stable opened file")
    need(physical == {key: getattr(path.stat(), key) for key in PHYSICAL},
         "entire stable named file")
    if pin is not None:
        check(raw, pin, "complete fixed file bytes")
    return raw, {"path": str(path), **identity(raw), "physical": physical}

def put_json(path, value):
    return save(path, encode(value))

def load_module(root, pin, name):
    raw, fact = read_file(root / safe_relative(pin["path"]), pin)
    module = types.ModuleType(name)
    module.__file__ = fact["path"]
    exec(compile(raw, fact["path"], "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def public_context():
    context = {key: os.environ[key] for key in CONTEXT_FIELDS}
    need(all(type(v) is str and v and "\0" not in v for v in context.values()),
         "all actual public job fields")
    need(context["GITHUB_ACTIONS"] == "true"
         and context["GITHUB_REPOSITORY"] == EXPECTED["repository"]
         and context["GITHUB_JOB"] == "main-f32-source-export"
         and re.fullmatch(r"[0-9a-f]{40}", context["GITHUB_SHA"]) is not None
         and context["GITHUB_RUN_ID"].isdigit() and context["GITHUB_RUN_ATTEMPT"].isdigit(),
         "actual fixed repository and export job")
    return context

def bootstrap(args):
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode, "isolated CPython3.12 -I -S -B")
    context = public_context()
    workspace = canonical(context["GITHUB_WORKSPACE"])
    runner = canonical(context["RUNNER_TEMP"])
    root, source = canonical(args.repository), canonical(args.source_checkout)
    need(root == workspace / ".main-f32-source-export-current"
         and source == workspace / ".main-f32-source-export-main", "two distinct exact checkout roots")
    output = canonical(args.output, exists=args.command != "prepare")
    expected_output = runner / ("heptatorch-main-f32-source-export-" +
                                context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"])
    need(output == expected_output and not output.is_relative_to(workspace),
         "one fresh output scope outside both checkouts")
    need(read_file(root / ".git/HEAD")[0] == (context["GITHUB_SHA"] + "\n").encode("ascii")
         and read_file(source / ".git/HEAD")[0] == (MAIN_COMMIT + "\n").encode("ascii"),
         "real current checkout and exact frozen main HEAD")
    ip = root / PREFIX / "input.json"
    raw, input_fact = read_file(ip, limit=1024 * 1024)
    need(identity(raw)["sha256"] == args.input_sha256, "complete input SHA")
    I = parse(raw)
    need(I["schema"] == SCHEMA and I["repository"] == EXPECTED["repository"]
         and I["main_commit"] == MAIN_COMMIT and I["main_tree"] == MAIN_TREE
         and same(I["selections"], ["parent", "bitmap-cfg"])
         and same(I["limits"], {
            "source_seconds":1800, "original_restore_seconds":900,
            "original_verify_seconds":900, "publication_seconds":900,
            "read_seconds":600, "max_member_bytes":FILE_LIMIT,
            "max_selected_bytes":SELECTED_LIMIT, "part_bytes":PART_BYTES,
            "max_parts":MAX_PARTS, "max_POSTs":MAX_GIT_POSTS,
            "max_GETs":MAX_GIT_GETS, "api_bytes":API_LIMIT, "console_bytes":2097152,
            "retries":0}), "entire fixed export domain and limits")
    own = I["programs"]["export"]
    need(Path(__file__).absolute() == root / own["path"], "exact export program path")
    current = {}
    for role, pin in I["programs"].items():
        body, fact = read_file(root / safe_relative(pin["path"]), pin)
        compile(body, pin["path"], "exec", dont_inherit=True, optimize=0)
        current[role] = fact
    prior = read_file(root / I["programs"]["publisher_origin"]["path"],
                      I["programs"]["publisher_origin"])[0].decode("utf-8")
    own_text = read_file(root / own["path"], own)[0].decode("utf-8")
    begin, end = "def need(value, label):", "def transfer_source_controls():"
    inherited = prior[prior.index(begin):prior.index(end)]
    copied = own_text.split("# BEGIN_UNCHANGED_BLOB_HELPERS\n", 1)[1].split(
        "# END_UNCHANGED_BLOB_HELPERS", 1)[0]
    need(copied == inherited, "complete inherited immutable publisher helpers unchanged")
    if args.command == "prepare":
        need(not output.exists(), "fresh outer source export directory")
        output.mkdir(mode=0o700)
    if args.command == "emit":
        return root, source, output, I, None, None, None
    frozen = {}
    for role, pin in I["fixed_main_files"].items():
        body, fact = read_file(source / safe_relative(pin["path"]), pin)
        if pin["path"].endswith(".py"):
            compile(body, pin["path"], "exec", dont_inherit=True, optimize=0)
        frozen[role] = fact
    R = load_module(source, I["fixed_main_files"]["rebuild"], "_fixed_f32_source_rebuild")
    leaf = source / I["source_namespace"]
    parent = source / I["parent_namespace"]
    leaf_lock = R.inventory(leaf, "LOCK.json")
    parent_lock = R.inventory(parent, "NAMESPACE.json",
                              I["fixed_main_files"]["parent_namespace"])
    E = parse(read_file(leaf / "SOURCE_INDEX.json", I["fixed_main_files"]["source_index"])[0])
    need(len(leaf_lock["files"]) == 85 and len(parent_lock["files"]) == 143
         and len(E["parent82"]) == 82 and len(E["parent14"]) == 14
         and E["parent"]["namespace"] == parent.name
         and same(E["limits"], I["original_build_limits"])
         and len(E["limits"]) == 14, "complete two frozen namespaces and original14 limits")
    need(same(I["source_domains"], {
        "parent":{"source82":E["parent82"], "client14":E["parent14"],
                  "logical_files":96, "logical_bytes":31675941},
        "bitmap-cfg":{"source82":E["variants"]["bitmap-cfg"]["after82"],
                      "client14":E["parent14"], "logical_files":96, "logical_bytes":31664625}}),
         "entire two-domain source manifest with original historical client paths")
    need(read_file(leaf / "PARENT_NAMESPACE.json")[0] == read_file(parent / "NAMESPACE.json")[0],
         "whole same fixed parent namespace")
    B = parse(read_file(parent / "SOURCE_BUNDLE.json",
                        I["fixed_main_files"]["source_bundle"])[0])
    need(len(B["shards"]) == 99 and B["file_count"] == 2113
         and B["restored_bytes"] == 612318776
         and same(B["compressed"], I["compressed_bundle"])
         and same(B["uncompressed"], I["uncompressed_bundle"]),
         "fixed full compressed and decoded source-bundle contract")
    selected = args.selection
    need(selected in I["selections"], "explicit single source selection")
    bindings = {"context":context, "repository":str(root), "source_checkout":str(source),
                "output":str(output), "selection":selected, "input":input_fact,
                "current_programs":current, "fixed_main_files":frozen}
    return root, source, output, I, E, R, bindings

def source_argv(source, output, I):
    return [str(Path(sys.executable).resolve()), "-I", "-S", "-B",
            str(source / I["fixed_main_files"]["rebuild"]["path"]),
            "--output", str(output / "candidate"), "--variant", "bitmap-cfg",
            "--parent-namespace", str(source / I["parent_namespace"])]

def read_source(root, source, output, I, E, bindings):
    saved_bindings = parse(read_file(output / "current-job.json")[0])
    need(same(saved_bindings, bindings), "entire original context and frozen source bindings")
    directory = output / "source-process"
    receipt_raw, receipt_fact = read_file(directory / "runner.json")
    receipt = parse(receipt_raw)
    need(receipt["argv"] == source_argv(source, output, I)
         and type(receipt["timeout_seconds"]) is int and receipt["timeout_seconds"] == 1800
         and receipt["started"] is True and type(receipt["exit_code"]) is int
         and receipt["exit_code"] == 0 and receipt["stdout_EOF"] is True
         and receipt["stderr_EOF"] is True and receipt["forced_cleanup"] is False
         and not receipt.get("timed_out") and not receipt.get("execution_error")
         and receipt["cleanup_errors"] == []
         and receipt["running_descendants_after_cleanup"] == []
         and receipt["terminated_process_groups"] == []
         and receipt["termination_method"] == "exact-PID-starttime-and-pidfd-signals"
         and type(receipt["elapsed_seconds"]) in (int, float)
         and 0 <= receipt["elapsed_seconds"] < 1800,
         "entire stopped original supervisor receipt")
    streams = {}
    for label in ("stdout", "stderr"):
        body, fact = read_file(directory / ("runner." + label), limit=64 * 1024 * 1024)
        need(fact["bytes"] == receipt[label + "_bytes"]
             and fact["sha256"] == receipt[label + "_sha256"], "complete supervised stream")
        streams[label] = {"fact":fact, "body":body}
    need(streams["stderr"]["body"] == b"", "original source execution stderr remains empty")
    candidate = output / "candidate"
    report_raw, report_fact = read_file(candidate / "REPORT.json")
    report = parse(report_raw)
    need(same(report, parse(streams["stdout"]["body"]))
         and report["status"] == "PASS_PORTABLE_SOURCE_ONLY"
         and set(report["variants"]) == {"bitmap-cfg"}
         and set(report["variants"]["bitmap-cfg"]) == {"source"}
         and report["behavior_qualified"] is False
         and report["parent_behavior_not_inherited"] is True
         and report["cumulative_capacity_blocker_closed"] is False
         and report["native_or_Torch_behavior_executed"] is False, "exact original source-only report")
    proof_raw, proof_fact = read_file(candidate / "bitmap-cfg/SOURCE_VERIFICATION.json")
    proof = parse(proof_raw)
    need(same(proof, report["variants"]["bitmap-cfg"]["source"])
         and proof["status"] == "PASS_COMPLETE_SOURCE_INVERSE_AND_ORDERED_WHOLE_EFFECT_PROOF"
         and same([proof["source_files"], proof["client_files"], proof["functions"],
                   proof["units"], proof["external_calls"]], [82, 14, 4374, 64, 24053])
         and all(proof[k] is True for k in (
             "all4374_old_ABIs_and_owners_preserved", "all14limits_and_module_dependencies_preserved",
             "all14clients_unchanged", "whole_parent82_inverse_exact", "effect_proof_replayed",
             "bitmap_complete_u64_membership_replayed", "cfg_complete_event_and_control_proof_replayed",
             "parent_behavior_not_inherited"))
         and proof["native_Torch_compiler_linker_executed"] is False
         and proof["behavior_qualified"] is False
         and proof["cumulative_capacity_blocker_closed"] is False,
         "all original source and ordered effect/inverse predicates")
    parents = {}
    for name in ("restore-parent", "verify-parent"):
        process_raw, process_fact = read_file(candidate / "processes" / (name + ".json"))
        process = parse(process_raw)
        need(process["exit_code"] == 0 and type(process["exit_code"]) is int
             and process["stdout_EOF"] is True and process["stderr_EOF"] is True,
             "original complete parent process record")
        values = {}
        for label in ("stdout", "stderr"):
            body, fact = read_file(candidate / "processes" / (name + "." + label))
            check(body, process[label], "whole original inner process stream")
            values[label] = {"fact":fact, "value":parse(body) if label == "stdout" else None}
            if label == "stderr":
                need(body == b"", "original inner stderr exact empty")
        parents[name] = {"process":process, "fact":process_fact, **values}
    original_exe = source_argv(source, output, I)[0]
    parent_namespace = source / I["parent_namespace"]
    need(parents["restore-parent"]["process"]["argv"] == [
        original_exe, "-I", "-B", "-S", str(parent_namespace / "restore_source.py"),
        "--output", str(candidate / "parent-source")], "original restore argv and flags unchanged")
    need(parents["verify-parent"]["process"]["argv"] == [
        original_exe, "-I", "-B", "-S", str(parent_namespace / "verify_source.py"),
        "--package", str(candidate / "parent-source"), "--inverse-output",
        str(candidate / "parent-inverse9")], "original full nine-parent inverse argv unchanged")
    restored = parents["restore-parent"]["stdout"]["value"]
    verified = parents["verify-parent"]["stdout"]["value"]
    need(restored["status"] == "PASS_EXACT_MEMBERS_BYTES_MODES"
         and same([restored["count"], restored["bytes"]], [2113, 612318776]),
         "whole original decoded member population")
    need(verified["status"] == "PASS_COMPLETE_SOURCE_AND_NINE_REFERENCE_TREE_INVERSES"
         and same([verified["source_files"], verified["client_files"], verified["functions"],
                   verified["units"], verified["external_calls"], verified["component_parent_count"]],
                  [82, 14, 4374, 64, 24053, 9])
         and verified["native_or_Torch_executed"] is False
         and verified["old_owners_ABIs_module_edges_and14limits_preserved"] is True
         and len(verified["parents"]) == 9
         and all(v["full_forward_and_reverse_exact"] is True
                 and v["source_files"] == 82 and v["client_files"] == 14
                 for v in verified["parents"].values()),
         "original nine full source/client inverse outcomes retained")
    restoration_raw, restoration_fact = read_file(
        candidate / "parent-source/RESTORATION.json", E["parent"]["restoration"])
    need(same(parse(restoration_raw)["bundle"], E["parent"]["source_bundle"]),
         "full original restoration receipt bound to fixed bundle")
    return {"supervisor":{"fact":receipt_fact, "value":receipt},
            "streams":{k:v["fact"] for k,v in streams.items()},
            "report":{"fact":report_fact, "value":report},
            "proof":{"fact":proof_fact, "value":proof},
            "original_parent_processes":parents, "restoration":restoration_fact}

def selected_sources(output, E, selection):
    variant = output / "candidate/bitmap-cfg"
    if selection == "parent":
        source_root, source_map, domain = variant / "inverse82", E["parent82"], "parent82"
    elif selection == "bitmap-cfg":
        source_root = variant / "source"
        source_map = E["variants"]["bitmap-cfg"]["after82"]
        domain = "bitmap_cfg82"
    else:
        raise ValueError("explicit fixed source selection")
    return [(domain, source_root, source_map),
            ("client14", variant / "client14", E["parent14"])]

def collect_domains(output, E, selection):
    domains, total, part_count = {}, 0, 0
    for name, directory, expected in selected_sources(output, E, selection):
        actual = {p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file()}
        need(actual == set(expected) and not any(p.is_symlink() for p in directory.rglob("*")),
             "complete source domain membership; no client-path normalization")
        files = {}
        for rel in sorted(expected):
            safe_relative(rel)
            raw, fact = read_file(directory / rel, expected[rel])
            raw.decode("utf-8", "strict")
            pieces = split_utf8(raw)
            files[rel] = {"fact":fact, "raw":raw, "pieces":pieces}
            total += len(raw)
            part_count += len(pieces)
        domains[name] = files
    need(len(domains) == 2 and sum(len(v) for v in domains.values()) == 96
         and len(domains["client14"]) == 14 and total <= SELECTED_LIMIT
         and part_count <= MAX_PARTS, "complete96 two-domain file count and finite source export bounds")
    expected_total = 31675941 if selection == "parent" else 31664625
    need(total == expected_total, "full selected original source/client byte total")
    return domains, total, part_count

def prepare(root, source, output, I, E, R, bindings):
    need(output.is_dir() and list(output.iterdir()) == [], "fresh empty source export scope")
    put_json(output / "current-job.json", bindings)
    put_json(output / "preflight.json", {
        "status":"PASS_FIXED_PYTHON_AND_TWO_COMPLETE_NAMESPACE_INPUTS",
        "fixed_main_commit":MAIN_COMMIT, "fixed_main_tree":MAIN_TREE,
        "parent_namespace_files":144, "leaf_namespace_files":86,
        "no_native_or_Torch_execution":True, "bindings":bindings})
    S = load_module(root, I["programs"]["supervisor"], "_original_source_export_supervisor")
    directory = output / "source-process"
    directory.mkdir(mode=0o700)
    with (output / "source-mirror.stdout").open("x", encoding="utf-8") as mirror:
        with contextlib.redirect_stdout(mirror):
            S.execute(source_argv(source, output, I), directory, 1800,
                      cwd=str(source), mirror_stderr=False)
    observed = read_source(root, source, output, I, E, bindings)
    domains, total, part_count = collect_domains(output, E, bindings["selection"])
    result = {"schema":"heptatorch.main-f32-parent-source-export.source.v1",
              "status":"PASS_ORIGINAL_SOURCE_RECOVERY_AND_NINE_INVERSES",
              "selection":bindings["selection"], "complete_original":observed,
              "domains":{name:{rel:item["fact"] for rel,item in files.items()}
                         for name,files in domains.items()},
              "logical_files":96, "logical_bytes":total, "parts_before_deduplication":part_count,
              "native_executed":False, "Torch_executed":False,
              "cold_build_executed":False, "numerical_qualification":False}
    put_json(output / "source-report.json", result)
    return result

def verified_source(root, source, output, I, E, bindings):
    observed = read_source(root, source, output, I, E, bindings)
    raw, fact = read_file(output / "source-report.json")
    saved = parse(raw)
    domains, total, parts = collect_domains(output, E, bindings["selection"])
    need(saved["status"] == "PASS_ORIGINAL_SOURCE_RECOVERY_AND_NINE_INVERSES"
         and same(saved["complete_original"], observed)
         and same(saved["domains"], {name:{rel:item["fact"] for rel,item in files.items()}
                                    for name,files in domains.items()})
         and same([saved["logical_files"], saved["logical_bytes"], saved["parts_before_deduplication"]],
                  [96, total, parts])
         and all(saved[k] is False for k in ("native_executed", "Torch_executed",
                                             "cold_build_executed", "numerical_qualification")),
         "complete original source report and all selected body bytes reread")
    return domains, total, parts, fact

def publish(root, source, output, I, E, bindings):
    started = time.monotonic()
    domains, total, parts, source_report = verified_source(root, source, output, I, E, bindings)
    directory = output / "publication"
    need(not directory.exists(), "fresh no-retry publication session")
    directory.mkdir(mode=0o700)
    token = os.environ.pop("F32_SOURCE_EXPORT_TOKEN", None)
    need(type(token) is str and bool(token), "explicit fixed-repository Git blob credential")
    transport = actual_blob_transport(types.SimpleNamespace(NoRedirect=NoRedirect), token)
    publisher = BlobPublisher(transport, directory / "responses")
    primary = None
    try:
        files = {}
        for name, members in domains.items():
            files[name] = {}
            for rel, item in members.items():
                segments = []
                for offset, piece in item["pieces"]:
                    need(time.monotonic() - started < 900, "finite source publication deadline")
                    pin = identity(piece)
                    result = publisher.publish(piece, pin)
                    need(result["complete_readback"] is True, "every part whole remote readback")
                    segments.append({"offset":offset, **pin})
                rebuilt = b"".join(publisher.verified[v["blob_sha"]] for v in segments)
                need(rebuilt == item["raw"], "complete remote parts rejoin to every original source byte")
                files[name][rel] = {"original":item["fact"], "parts":segments}
        manifest = {"schema":"heptatorch.main-f32-parent-source-export.manifest.v1",
                    "status":"PASS_COMPLETE_IMMUTABLE_SOURCE_DOMAINS",
                    "repository":EXPECTED["repository"], "fixed_main_commit":MAIN_COMMIT,
                    "fixed_main_tree":MAIN_TREE, "context":bindings["context"],
                    "selection":bindings["selection"], "original_source_report":source_report,
                    "source_index":I["fixed_main_files"]["source_index"],
                    "domains":files, "logical_files":96, "logical_bytes":total,
                    "parts_before_deduplication":parts,
                    "domain_note":"Source82 retains its client/heptatorch historical paths; client14 is the separate actual heptatorch mapping. Equal bodies may reuse an immutable blob, but paths and domains are never merged.",
                    "part_bytes":PART_BYTES, "retries":0, "refs_written":False,
                    "native_executed":False, "Torch_executed":False,
                    "cold_build_executed":False, "numerical_qualification":False}
        raw = encode(manifest)
        need(len(raw) <= PART_BYTES, "complete manifest within one immutable UTF8 blob")
        save(directory / "manifest.json", raw)
        published = publisher.publish(raw, identity(raw))
        need(published["complete_readback"] is True and time.monotonic() - started < 900,
             "complete manifest remote readback within new publication deadline")
        result = {"status":"PASS_COMPLETE_IMMUTABLE_SOURCE_PUBLICATION",
                  "manifest":identity(raw), "logical_files":96, "logical_bytes":total,
                  "POSTs":publisher.posts, "GETs":publisher.gets,
                  "unique_verified_objects":len(publisher.verified),
                  "elapsed_seconds":time.monotonic() - started, "publication_limit_seconds":900,
                  "refs_written":False, "numerical_qualification":False}
        put_json(directory / "result.json", result)
        return result
    except BaseException as error:
        primary = {"type":type(error).__name__, "message":str(error),
                   "traceback":"".join(traceback.format_exception(error))}
        put_json(directory / "failure.json", {"status":"FAIL_SOURCE_PUBLICATION", "primary":primary,
                                              "refs_written":False, "numerical_qualification":False})
        raise
    finally:
        put_json(directory / "publisher-state.json", {
            "posts":publisher.posts, "gets":publisher.gets,
            "receipts":publisher.receipts, "states":publisher.states,
            "verified":{sha:identity(raw) for sha,raw in publisher.verified.items()},
            "primary":primary, "retries":0, "refs_written":False})

def read_publication(root, source, output, I, E, bindings):
    domains, total, parts, source_report = verified_source(root, source, output, I, E, bindings)
    directory = output / "publication"
    manifest_raw, manifest_fact = read_file(directory / "manifest.json", limit=PART_BYTES)
    manifest = parse(manifest_raw)
    result_raw, result_fact = read_file(directory / "result.json")
    result = parse(result_raw)
    state_raw, state_fact = read_file(directory / "publisher-state.json")
    state = parse(state_raw)
    need(result["status"] == "PASS_COMPLETE_IMMUTABLE_SOURCE_PUBLICATION"
         and same(result["manifest"], identity(manifest_raw))
         and type(result["elapsed_seconds"]) in (int, float)
         and 0 <= result["elapsed_seconds"] < 900 and result["publication_limit_seconds"] == 900
         and state["primary"] is None and state["retries"] == 0 and state["refs_written"] is False,
         "entire stopped immutable publication result")
    need(manifest["schema"] == "heptatorch.main-f32-parent-source-export.manifest.v1"
         and manifest["status"] == "PASS_COMPLETE_IMMUTABLE_SOURCE_DOMAINS"
         and manifest["repository"] == EXPECTED["repository"]
         and manifest["fixed_main_commit"] == MAIN_COMMIT and manifest["fixed_main_tree"] == MAIN_TREE
         and same(manifest["context"], bindings["context"])
         and manifest["selection"] == bindings["selection"]
         and same(manifest["original_source_report"], source_report)
         and same(manifest["source_index"], I["fixed_main_files"]["source_index"])
         and same([manifest["logical_files"], manifest["logical_bytes"], manifest["parts_before_deduplication"]],
                  [96, total, parts]) and manifest["part_bytes"] == PART_BYTES
         and manifest["retries"] == 0 and all(manifest[k] is False for k in (
             "refs_written", "native_executed", "Torch_executed",
             "cold_build_executed", "numerical_qualification")),
         "complete source publication manifest binding")
    receipts = state["receipts"]
    need(state["posts"] == state["gets"] == result["POSTs"] == result["GETs"]
         and type(state["posts"]) is int and 0 < state["posts"] <= MAX_GIT_POSTS
         and len(receipts) == 2 * state["posts"] and len(state["states"]) == state["posts"]
         and set(state["verified"]) == set(state["states"])
         and all(value == "WHOLE_READBACK_VERIFIED" for value in state["states"].values()),
         "complete finite paired immutable operations and no retry")
    verified = {}
    response_facts = []
    for ordinal in range(0, len(receipts), 2):
        post, get = receipts[ordinal:ordinal + 2]
        need(post["ordinal"] == ordinal and get["ordinal"] == ordinal + 1
             and post["method"] == "POST" and post["relative"] == "/git/blobs"
             and get["method"] == "GET"
             and re.fullmatch(r"/git/blobs/[0-9a-f]{40}", get["relative"]) is not None
             and post["HTTP_status"] == 201 and get["HTTP_status"] == 200
             and post["status"] == get["status"] == "COMPLETE_FIXED_API_RESPONSE"
             and get["request_body"] is None, "original fixed POST/GET response sequence")
        values = []
        for record in (post, get):
            expected_name = "%03d-%s.json" % (record["ordinal"], record["method"])
            need(record["retained_response"]["path"] == expected_name
                 and record["response_read_bound"] == API_LIMIT + 1
                 and record["returned_body_bytes"] <= API_LIMIT,
                 "complete original bounded API response custody")
            raw, fact = read_file(directory / "responses" / expected_name,
                                  record["complete_response"], API_LIMIT)
            check(raw, record["retained_response"], "entire retained immutable API response")
            values.append(parse(raw)); response_facts.append(fact)
        posted, fetched = values
        sha = get["relative"].rsplit("/", 1)[-1]
        url = "https://api.github.com/repos/" + EXPECTED["repository"] + "/git/blobs/" + sha
        need(posted["sha"] == fetched["sha"] == sha and posted["url"] == fetched["url"] == url
             and fetched["encoding"] == "base64" and type(fetched["size"]) is int,
             "exact response repository and object identities")
        encoded = fetched["content"].replace("\n", "")
        raw = base64.b64decode(encoded, validate=True)
        need(base64.b64encode(raw).decode("ascii") == encoded
             and fetched["size"] == len(raw) and len(raw) <= PART_BYTES
             and sha not in verified, "complete canonical unique remote blob body")
        raw.decode("utf-8", "strict")
        check(raw, state["verified"][sha], "whole remote blob rechecked")
        need(identity(raw)["blob_sha"] == sha, "actual complete Git object identity")
        posted_body = json.dumps({"content":raw.decode("utf-8"), "encoding":"utf-8"},
                                 ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        check(posted_body, post["request_body"], "entire exact original POST body identity")
        verified[sha] = raw
    expected_responses = {"%03d-%s.json" % (r["ordinal"], r["method"]) for r in receipts}
    need({p.name for p in (directory / "responses").iterdir()} == expected_responses,
         "entire original response-file membership")
    need(verified[result["manifest"]["blob_sha"]] == manifest_raw,
         "whole remotely read manifest equals local manifest")
    need(set(manifest["domains"]) == set(domains), "two exact unmerged source domains")
    used = {result["manifest"]["blob_sha"]}
    for name, files in domains.items():
        need(set(manifest["domains"][name]) == set(files), "whole domain path membership")
        for rel, item in files.items():
            entry = manifest["domains"][name][rel]
            need(same(entry["original"], item["fact"])
                 and len(entry["parts"]) == len(item["pieces"]),
                 "complete source identity and segmentation roster")
            pieces = []
            for recorded, (offset, piece) in zip(entry["parts"], item["pieces"]):
                need(same(recorded, {"offset":offset, **identity(piece)}),
                     "every exact ordered UTF8 part identity")
                pieces.append(verified[recorded["blob_sha"]]); used.add(recorded["blob_sha"])
            need(b"".join(pieces) == item["raw"], "every complete original rejoined from remote bytes")
    need(used == set(verified) and result["unique_verified_objects"] == len(verified),
         "no omitted or unbound published object")
    for body in (manifest, result):
        need(body["refs_written"] is False and body["numerical_qualification"] is False,
             "source export never transfers numerical qualification")
    return {"schema":"heptatorch.main-f32-parent-source-export.readback.v1",
            "status":"PASS_COMPLETE_STOPPED_SOURCE_AND_IMMUTABLE_READBACK",
            "source_report":source_report, "manifest":manifest_fact, "result":result_fact,
            "publisher_state":state_fact, "complete_API_response_facts":response_facts,
            "logical_files":96, "logical_bytes":total, "unique_verified_objects":len(verified),
            "all_original_source_bytes_rejoined":True, "new_HTTP_requests":0,
            "refs_written":False, "native_executed":False, "Torch_executed":False,
            "numerical_qualification":False}

def emit(root, output, I):
    pin = I["programs"]["emitter"]
    raw, fact = read_file(root / pin["path"], pin)
    before = 'key=lambda row:(len(row["complete"])-len(row["index"]),row["role"]))'
    after = 'key=lambda row:((0 if row["role"] in PRIORITY_ROLES else 1),len(row["complete"])-len(row["index"]),row["role"]))'
    text = raw.decode("utf-8")
    need(text.count(before) == 1, "one original emitter priority insertion")
    derived = text.replace(before, after)
    need(derived.count(after) == 1 and derived.replace(after, before) == text,
         "whole emitter inverse; original framing and budget unchanged")
    E = types.ModuleType("_source_export_bounded_emitter")
    E.__file__ = fact["path"]; E.PRIORITY_ROLES = PRIORITY_ROLES
    exec(compile(derived, fact["path"], "exec", dont_inherit=True, optimize=0), E.__dict__)
    roles = I["console"]["roles"]
    need(E.LIMIT == 2097152 and I["console"]["budget"] == E.LIMIT
         and len({x[0] for x in roles}) == len({x[1] for x in roles}) == len(roles),
         "one exact bounded console and complete role roster")
    captured = io.BytesIO()
    receipt = E.emit_complete_or_index(output, roles, captured)
    data = captured.getvalue()
    need(len(data) == receipt["actual_console_bytes"] <= 2097152,
         "single complete bounded framed console")
    for row in receipt["entries"]:
        if row["role"] in PRIORITY_ROLES and row["mode"] != "missing":
            need(row["mode"] == "complete", "whole existing manifest and failure have payload priority")
    E.save(output / "complete-framed-console.txt", data)
    E.save(output / "emission-index.json", encode(receipt))
    need(sys.stdout.buffer.write(data) == len(data), "complete one-shot console emission")
    sys.stdout.buffer.flush()

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("command", choices=("prepare", "publish", "read", "emit"))
    for name in ("repository", "source-checkout", "output", "input-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--selection", choices=("parent", "bitmap-cfg"), required=True)
    args = parser.parse_args()
    output = Path(args.output)
    try:
        root, source, output, I, E, R, bindings = bootstrap(args)
        if args.command == "prepare":
            prepare(root, source, output, I, E, R, bindings)
        elif args.command == "publish":
            publish(root, source, output, I, E, bindings)
        elif args.command == "read":
            started = time.monotonic()
            value = read_publication(root, source, output, I, E, bindings)
            need(time.monotonic() - started < 600, "complete stopped source reader deadline")
            put_json(output / "readback.json", value)
        else:
            emit(root, output, I)
    except BaseException as error:
        if args.command != "emit" and output.is_dir() and not (output / "failure.json").exists():
            put_json(output / "failure.json", {
                "schema":"heptatorch.main-f32-parent-source-export.failure.v1",
                "status":"FAIL_COMPLETE_SOURCE_EXPORT", "phase":args.command,
                "type":type(error).__name__, "message":str(error),
                "traceback":"".join(traceback.format_exception(error)),
                "qualification":False, "refs_written":False})
        raise

if __name__ == "__main__":
    main()
