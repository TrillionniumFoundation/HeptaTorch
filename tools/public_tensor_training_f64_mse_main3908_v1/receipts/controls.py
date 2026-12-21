#!/usr/bin/env python3
"""Offline CPython controls for the exact immutable SOURCE report exporter."""
import argparse
import base64
import hashlib
import http.client
import json
import os
from pathlib import Path
import socket
import tempfile
import types

HERE = Path(__file__).resolve().parent
checks = []
observed_failures = []
NETWORK_CALLS = 0


def check(value, label):
    if not value:
        raise AssertionError(label)
    checks.append(dict(label=label, passed=True))


def rejected(call, code, label):
    try:
        call()
    except E.ReceiptError as error:
        check(str(error) == code, label + " exact refusal")
        observed_failures.append(dict(label=label, error_type=type(error).__name__, code=str(error)))
        return error
    raise AssertionError(label + " accepted")


def forbidden_network(*args, **kwargs):
    global NETWORK_CALLS
    NETWORK_CALLS += 1
    raise AssertionError("OFFLINE_CONTROL_FORBIDS_NETWORK")


def environment(kind="optimizer3924"):
    workflow, prefix = E.KINDS[kind]
    value = dict(GITHUB_ACTIONS="true", GITHUB_REPOSITORY=E.REPOSITORY,
        GITHUB_REF=E.REF, GITHUB_SERVER_URL="https://github.com",
        GITHUB_API_URL="https://api.github.com", GITHUB_EVENT_NAME="push",
        GITHUB_SHA="1"*40, GITHUB_RUN_ID="123", GITHUB_RUN_ATTEMPT="2",
        GITHUB_WORKFLOW_REF=E.REPOSITORY+"/.github/workflows/"+workflow+"@"+E.REF,
        HEPTA_SOURCE_JOB_RESULT="success", HEPTA_SOURCE_ARTIFACT_ID="456",
        HEPTA_SOURCE_ARTIFACT_DIGEST="2"*64,
        HEPTA_SOURCE_ARTIFACT_URL="https://github.com/"+E.REPOSITORY+"/actions/runs/123/artifacts/456")
    return value


def make_fake_class():
    class FakeGit(E.Github):
        def __init__(self, ctx, record=None):
            self.events = []
            super().__init__("OFFLINE_SENTINEL_TOKEN_NEVER_LOG", self.events.append if record is None else record)
            self.ctx, self.objects, self.calls = ctx, {}, []
            self.metadata = dict(id=ctx["artifact_id"], name=ctx["artifact_name"], expired=False,
                digest="sha256:"+ctx["artifact_digest"],
                workflow_run=dict(id=ctx["run_id"],head_sha=ctx["commit"],
                                  head_branch=E.REF.removeprefix("refs/heads/")))
            self.unknown_post = False
            self.missing_after_post = False
            self.wrong_post_sha = False
            self.corrupt_get = None
            self.mutate = None

        def _exchange(self, method, path, body):
            self.calls.append(dict(method=method,path=path,
                                   body=None if body is None else E.identity(body)))
            if self.mutate is not None:
                callback, self.mutate = self.mutate, None
                callback()
            if path == E.API_BASE+"/actions/artifacts/"+str(self.ctx["artifact_id"]):
                return 200,E.encode(self.metadata)
            prefix = E.API_BASE+"/git/blobs"
            if method == "POST" and path == prefix:
                request=E.decode(body)
                check(set(request)=={"encoding","content"} and request["encoding"]=="utf-8",
                      "fake POST only exact UTF8 blob arguments")
                raw=request["content"].encode("utf-8")
                pin=E.identity(raw)
                self.objects[pin["blob_sha"]]=raw
                if self.unknown_post:
                    raise OSError("OFFLINE_SENTINEL_TOKEN_NEVER_LOG")
                return 201,E.encode(dict(sha="f"*40 if self.wrong_post_sha else pin["blob_sha"]))
            if method=="GET" and path.startswith(prefix+"/"):
                sha=path[len(prefix)+1:]
                if sha not in self.objects or self.missing_after_post:
                    return 404,E.encode(dict(message="Not Found"))
                raw=self.objects[sha]
                value=dict(sha=sha,size=len(raw),encoding="base64",
                    content=base64.encodebytes(raw).decode("ascii"))
                if self.corrupt_get is not None:
                    self.corrupt_get(value)
                return 200,E.encode(value)
            raise AssertionError("unexpected fake route")
    return FakeGit


class HeaderRows:
    def __init__(self, lengths):
        self.lengths=lengths
    def get_all(self, name, default):
        return list(self.lengths) if name=="Content-Length" else default


class FakeResponse:
    def __init__(self, body=b"{}", lengths=("2",), *, chunked=False,
                 tail=b"", closed=True, remaining=0, read_error=None):
        self.status=200
        self.headers=HeaderRows(lengths)
        self.chunked=chunked
        self.body,self.tail,self.closed,self.remaining=body,tail,closed,remaining
        self.length=None if not lengths else int(lengths[0]) if lengths[0].isdigit() else None
        self.reads=[]
        self.read_error=read_error
    def read(self, amount):
        self.reads.append(amount)
        if self.read_error is not None:
            raise self.read_error
        if len(self.reads)==1:
            self.length=self.remaining
            return self.body
        return self.tail
    def isclosed(self):
        return self.closed


class FakeConnection:
    def __init__(self, response, close_error=False):
        self.response,self.close_error=response,close_error
        self.requests=[]
        self.closed=False
    def request(self, method, path, body, headers):
        check(headers["Authorization"]=="Bearer OFFLINE_SENTINEL_TOKEN_NEVER_LOG",
              "fake credential appears only in HTTP header")
        self.requests.append((method,path,body))
    def getresponse(self):
        return self.response
    def close(self):
        self.closed=True
        if self.close_error:
            raise OSError("OFFLINE_SENTINEL_TOKEN_NEVER_LOG")


def connection_scope(response, close_error=False):
    conn=FakeConnection(response,close_error)
    def factory(host,timeout,context):
        check(host==E.API_HOST and timeout==30,"exact fixed HTTPS host and timeout")
        return conn
    E.http.client.HTTPSConnection=factory
    return conn


class MemoryJournal:
    def __init__(self, close_error=False):
        self.events=7
        self.close_error=close_error
    def close(self):
        if self.close_error:
            raise OSError("OFFLINE_SENTINEL_TOKEN_NEVER_LOG")


def stored_manifest(git, index_pin):
    index=E.decode(git.objects[index_pin["blob_sha"]])
    parts=index["complete_manifest_parts"]
    raw=b""
    for ordinal,row in enumerate(parts):
        piece=git.objects[row["blob_sha"]]
        check(E.identity(piece)=={key:row[key] for key in ("bytes","sha256","blob_sha")},
              "complete manifest physical part identity")
        check(row["ordinal"]==ordinal and row["byte_offset"]==len(raw)
              and row["byte_end"]==len(raw)+len(piece),"complete manifest part order and interval")
        raw+=piece
    check(E.identity(raw)==index["manifest"],"complete manifest whole bytes after reconstruction")
    return index,E.decode(raw)

def report_budget_controls():
    """Finite filesystem/transport controls; no network and no qualification."""
    check(E.MAX_FILE_BYTES == 16777216 and E.MAX_REPORT_BYTES == E.MAX_TREE_BYTES == 268435456,
          "report mode preserves ordinary16MiB and aggregate256MiB")
    check(E.REPORT_FILE_POLICY == "training3963-original-files-within-existing-tree-budget-v1",
          "one explicit bounded report policy")
    FakeGit = make_fake_class()
    ctx = E.context("training3963joint", environment("training3963joint"))
    with tempfile.TemporaryDirectory(prefix="hepta-report-budget-") as temporary:
        base = Path(temporary); root = base / "input"; out = base / "output"
        root.mkdir(); out.mkdir(); path = root / "complete-report.bin"
        with path.open("wb") as stream:
            stream.truncate(E.MAX_FILE_BYTES + 1)
        rejected(lambda: E.snapshot(root), "WHOLE_FILE_LIMIT",
                 "ordinary snapshot still rejects16MiB plus one")
        rejected(lambda: E.snapshot(root, report_mode=1), "SOURCE_REPORT_MODE_BOOLEAN",
                 "report mode rejects integer boolean substitution")
        snap = E.snapshot(root, report_mode=True)
        check(len(snap["data"]["complete-report.bin"]) == E.MAX_FILE_BYTES + 1
              and E.snapshot_file_bytes(snap) == E.MAX_REPORT_BYTES,
              "explicit original report exceeds ordinary per-file bound")
        git = FakeGit(ctx)
        result = E.export_snapshot(snap, ctx, git, out)
        index, manifest = stored_manifest(git, result["index"])
        row = manifest["complete_files"][0]
        restored = b"".join(base64.b64decode(git.objects[p["stored_blob"]["blob_sha"]], validate=True)
                            for p in row["complete_parts"])
        check(restored == snap["data"][row["path"]] and E.identity(restored) == row["original_file"],
              "entire17MiB-boundary report restores byte-exact from original chunks")
        check(manifest["large_report_policy"] == E.REPORT_FILE_POLICY
              and manifest["limits"]["file_bytes"] == E.MAX_REPORT_BYTES
              and manifest["limits"]["tree_bytes"] == E.MAX_TREE_BYTES
              and all(p["stored_blob"]["bytes"] <= E.MAX_BLOB_BYTES for p in row["complete_parts"]),
              "large logical file never enlarges physical blob chunk HTTP or whole-tree limits")
        check(result["qualification_granted"] is False and result["refs_written"] is False,
              "large report transport grants no qualification")
        E.recheck(snap)
        other = FakeGit(E.context("optimizer3924", environment()))
        other_out = base / "other-output"; other_out.mkdir()
        rejected(lambda: E.export_snapshot(snap, other.ctx, other, other_out),
                 "EXACT_REPORT_POLICY_FOR_SOURCE_KIND", "report mode cannot activate another source profile")
        check(not other.calls, "wrong profile refused before any fake HTTP call")
        malformed = dict(snap, maximum_file_bytes=True)
        rejected(lambda: E.recheck(malformed), "EXACT_REPORT_SNAPSHOT_POLICY",
                 "recheck rejects altered snapshot policy")
        with path.open("r+b") as stream:
            stream.seek(0); stream.write(b"x")
        rejected(lambda: E.recheck(snap), "WHOLE_SOURCE_FILE_CHANGED",
                 "complete large-report mutation refused")
        del snap, restored
        path.unlink()
        (root / "a").write_bytes(b"12345"); (root / "b").write_bytes(b"6789")
        original_total = E.MAX_TREE_BYTES
        try:
            E.MAX_TREE_BYTES = 9
            exact = E.snapshot(root, report_mode=True)
            check(exact["bytes"] == 9, "explicit report mode admits exact remaining aggregate budget")
            E.recheck(exact)
            with (root / "b").open("ab") as stream: stream.write(b"x")
            rejected(lambda: E.snapshot(root, report_mode=True), "WHOLE_SOURCE_TREE_LIMIT",
                     "report mode refuses aggregate plus one before reading unbudgeted file bytes")
            rejected(lambda: E.read_regular(root, "a", maximum_file_bytes=E.MAX_REPORT_BYTES,
                                            remaining_tree_bytes=4), "WHOLE_SOURCE_TREE_LIMIT",
                     "single report read cannot exceed remaining budget")
            rejected(lambda: E.read_regular(root, "a", maximum_file_bytes=E.MAX_REPORT_BYTES,
                                            remaining_tree_bytes=True), "EXACT_REMAINING_TREE_BUDGET",
                     "remaining budget rejects boolean")
            rejected(lambda: E.read_regular(root, "a", maximum_file_bytes=E.MAX_REPORT_BYTES + 1),
                     "EXACT_SOURCE_FILE_BUDGET", "unreviewed file budget refused")
        finally:
            E.MAX_TREE_BYTES = original_total
    check(NETWORK_CALLS == 0, "new bounded-report controls do not use a network")


def mse_scope_controls():
    """New exact workflow context; fake Git only, with original transport controls retained."""
    kind = "training3991msejoint"
    check(E.KINDS[kind] == ("hia-public-training3991-mse-native.yml",
                           "hia-training3991-mse-source"), "one exact new workflow/artifact")
    env = environment(kind)
    ctx = E.context(kind, env)
    check(ctx["artifact_name"] == "hia-training3991-mse-source-123-2"
          and ctx["source_kind"] == kind, "new exact artifact context")
    wrong = dict(env, GITHUB_WORKFLOW_REF=environment("training3963joint")["GITHUB_WORKFLOW_REF"])
    rejected(lambda: E.context(kind, wrong), "EXACT_SOURCE_WORKFLOW", "new kind refuses old workflow")
    rejected(lambda: E.context("training3963joint", env), "EXACT_SOURCE_WORKFLOW", "old kind refuses new workflow")
    wrong = dict(env, HEPTA_SOURCE_ARTIFACT_URL=env["HEPTA_SOURCE_ARTIFACT_URL"] + "/other")
    rejected(lambda: E.context(kind, wrong), "ARTIFACT_URL", "new exact artifact URL")
    for result in ("success", "failure", "cancelled", "skipped"):
        change = dict(env, HEPTA_SOURCE_JOB_RESULT=result)
        check(E.context(kind, change)["source_job_result"] == result,
              "new transport result is provenance only " + result)
    FakeGit = make_fake_class()
    with tempfile.TemporaryDirectory(prefix="hepta-mse-receipt-scope-") as tmp:
        root = Path(tmp) / "input"; out = Path(tmp) / "output"
        root.mkdir(); out.mkdir()
        expected = {"empty": b"", "utf8": "MSE\u00e9\u4e2d".encode("utf-8"),
                    "binary": bytes(range(256)) + b"\x00\xff\n"}
        for name, raw in expected.items():
            (root / name).write_bytes(raw)
        snap = E.snapshot(root, report_mode=True)
        git = FakeGit(ctx)
        result = E.export_snapshot(snap, ctx, git, out)
        index, manifest = stored_manifest(git, result["index"])
        check(manifest["context"] == ctx and manifest["large_report_policy"] == E.REPORT_FILE_POLICY
              and manifest["limits"]["file_bytes"] == E.MAX_REPORT_BYTES
              and manifest["limits"]["tree_bytes"] == E.MAX_TREE_BYTES,
              "new kind retains full context and repaired bounded report mode")
        restored = {}
        for row in manifest["complete_files"]:
            raw = b"".join(base64.b64decode(git.objects[p["stored_blob"]["blob_sha"]], validate=True)
                           for p in row["complete_parts"])
            check(E.identity(raw) == row["original_file"], "new whole file " + row["path"])
            restored[row["path"]] = raw
        check(restored == expected and len(manifest["complete_files"]) == 3,
              "all new-kind empty binary and UTF8 original bytes restored")
        check(result["qualification_granted"] is False and result["refs_written"] is False
              and index["context"] == ctx, "transport grants no qualification")
        E.recheck(snap)
    check(NETWORK_CALLS == 0, "new scope never touches network")


def run_controls():
    FakeGit=make_fake_class()
    ctx=E.context("optimizer3924",environment())
    for raw,expected in ((b"","e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"),
                         (b"hello\n","ce013625030ba8dba906f756967f9e9ca394464a"),
                         (b"test content\n","d670460b4b4aece5915caf5c68d12f560a9fe3e4")):
        check(E.identity(raw)["blob_sha"]==expected,"known original Git blob identity vector "+str(len(raw)))
    check(E.MAX_FILE_BYTES==16777216 and E.MAX_TREE_BYTES==268435456
          and E.MAX_BLOB_BYTES==675000 and E.CHUNK_BYTES==491520
          and E.MAX_HTTP_BYTES==1000000,"all original bounded constants")
    for kind in E.KINDS:
        value=E.context(kind,environment(kind))
        check(value["source_kind"]==kind and value["ref"]==E.REF,
              "both exact source workflow contexts")
    context_bad = (
        ("GITHUB_REPOSITORY","elsewhere/repo","TRUSTED_WORKFLOW_CONTEXT"),
        ("GITHUB_REF","refs/heads/main","TRUSTED_WORKFLOW_CONTEXT"),
        ("GITHUB_SERVER_URL","https://example.invalid","TRUSTED_WORKFLOW_CONTEXT"),
        ("GITHUB_API_URL","https://example.invalid","TRUSTED_WORKFLOW_CONTEXT"),
        ("GITHUB_EVENT_NAME","pull_request","TRUSTED_WORKFLOW_CONTEXT"),
        ("GITHUB_SHA","0"*39,"SOURCE_COMMIT"),
        ("GITHUB_RUN_ID","0","SOURCE_NUMERIC_CONTEXT"),
        ("GITHUB_RUN_ATTEMPT","01","SOURCE_NUMERIC_CONTEXT"),
        ("HEPTA_SOURCE_ARTIFACT_ID","-1","SOURCE_NUMERIC_CONTEXT"),
        ("HEPTA_SOURCE_ARTIFACT_DIGEST","z"*64,"ARTIFACT_DIGEST"),
        ("HEPTA_SOURCE_ARTIFACT_URL","https://github.com/foreign","ARTIFACT_URL"),
        ("GITHUB_WORKFLOW_REF","foreign","EXACT_SOURCE_WORKFLOW"),
        ("HEPTA_SOURCE_JOB_RESULT","pending","SOURCE_JOB_OUTCOME"),
    )
    for key,value,code in context_bad:
        env=environment();env[key]=value
        rejected(lambda:E.context("optimizer3924",env),code,"context "+key)
    for outcome in ("success","failure","cancelled","skipped"):
        env=environment();env["HEPTA_SOURCE_JOB_RESULT"]=outcome
        check(E.context("optimizer3924",env)["source_job_result"]==outcome,
              "source result is transport provenance only "+outcome)
    for method,path in (("PATCH",E.API_BASE+"/git/refs/heads/main"),
                        ("POST",E.API_BASE+"/git/trees"),
                        ("GET","/repos/other/repo/git/blobs/"+"1"*40),
                        ("GET",E.API_BASE+"/actions/runs/123/logs"),
                        ("POST",E.API_BASE+"/actions/artifacts/456")):
        git=FakeGit(ctx)
        rejected(lambda:git.request(method,path),"FIXED_IMMUTABLE_API_ROUTE","disallowed API "+method+path)
        check(not git.calls,"disallowed route has zero HTTP calls")
    for field,value in (("id",457),("name","other"),("expired",True),("digest","sha256:"+"3"*64)):
        git=FakeGit(ctx);git.metadata[field]=value
        rejected(lambda:git.artifact(ctx),"EXACT_ARTIFACT_METADATA","artifact "+field)
        check(len(git.calls)==1 and git.calls[0]["method"]=="GET","metadata refusal writes no blob")
    for field,value in (("id",124),("head_sha","3"*40),("head_branch","main")):
        git=FakeGit(ctx);git.metadata["workflow_run"][field]=value
        rejected(lambda:git.artifact(ctx),"ARTIFACT_SOURCE_COMMIT_AND_RUN","artifact origin "+field)
        check(len(git.calls)==1,"origin refusal stops at exact metadata read")

    with tempfile.TemporaryDirectory(prefix="hepta-export-offline-") as temporary:
        base=Path(temporary);source=base/"input";out=base/"output"
        source.mkdir();out.mkdir();(source/"nested").mkdir()
        data={"empty.bin":b"","utf8.txt":"SOURCE \u03b1\U0001f642\n".encode(),
              "nested/binary.bin":(bytes(range(256))*((E.CHUNK_BYTES+37)//256+1))[:E.CHUNK_BYTES+37]}
        for name,raw in data.items():(source/name).write_bytes(raw)
        snap=E.snapshot(source);git=FakeGit(ctx);progress={}
        result=E.export_snapshot(snap,ctx,git,out,progress)
        check(result["status"]=="COMPLETE_SOURCE_RECEIPT_INDEX_PUBLISHED"
              and result["qualification_granted"] is False and result["refs_written"] is False,
              "complete offline publication is transport only")
        index,manifest=stored_manifest(git,result["index"])
        check(manifest["files"]==3 and manifest["bytes"]==sum(map(len,data.values())),
              "complete empty UTF8 and binary population")
        for row in manifest["complete_files"]:
            restored=b""
            for ordinal,part in enumerate(row["complete_parts"]):
                encoded=git.objects[part["stored_blob"]["blob_sha"]]
                check(E.identity(encoded)==part["stored_blob"] and len(encoded)<=E.MAX_BLOB_BYTES,
                      "complete stored canonical base64 identity")
                decoded=base64.b64decode(encoded,validate=True)
                check(base64.b64encode(decoded)==encoded and part["ordinal"]==ordinal
                      and part["byte_offset"]==len(restored)
                      and part["byte_end"]==len(restored)+len(decoded)
                      and part["source_bytes"]==len(decoded),
                      "canonical chunk encoding and exact byte interval")
                restored+=decoded
            check(restored==data[row["path"]] and E.identity(restored)==row["original_file"],
                  "whole binary source reconstruction "+row["path"])
        check(len(next(r for r in manifest["complete_files"] if r["path"]=="nested/binary.bin")["complete_parts"])==2,
              "original data crosses the exact chunk boundary")
        empty=next(r for r in manifest["complete_files"] if r["path"]=="empty.bin")
        check(len(empty["complete_parts"])==1 and empty["complete_parts"][0]["source_bytes"]==0,
              "empty file has one complete empty physical part")
        prepared=E.decode((out/"prepared-index.json").read_bytes())
        check(prepared["status"]=="PREPARED_INPUTS_ONLY_SOURCE_PARTS_NOT_YET_CONFIRMED"
              and prepared["qualification_granted"] is False
              and progress["prepared_index"]==E.identity((out/"prepared-index.json").read_bytes())
              and progress["complete_index"]==result["index"],
              "PENDING and COMPLETE indexes remain distinct and both fully pinned")
        check(manifest["actual_CPython_SOURCE_qualification_granted"] is False
              and manifest["native_qualification_granted"] is False
              and manifest["source_report_status_interpreted"] is False
              and manifest["original_artifact_metadata"]["complete_metadata"]==git.metadata
              and ctx["artifact_archive_bytes_independently_hashed_by_exporter"] is False,
              "metadata and complete report transport grant no qualification")
        check(all((r["method"]=="POST" and r["path"]==E.API_BASE+"/git/blobs")
                  or r["method"]=="GET" for r in git.calls),"no ref/tree/commit mutation")
        E.recheck(snap)
        (source/"utf8.txt").write_bytes(b"changed")
        rejected(lambda:E.recheck(snap),"WHOLE_SOURCE_FILE_CHANGED","whole source file mutation")

    with tempfile.TemporaryDirectory(prefix="hepta-export-paths-") as temporary:
        base=Path(temporary);source=base/"input";source.mkdir()
        (source/"x").write_bytes(b"x");snap=E.snapshot(source)
        (source/"added").write_bytes(b"y")
        rejected(lambda:E.recheck(snap),"SOURCE_TREE_CHANGED","directory entry mutation")
        (source/"added").unlink()
        (source/"link").symlink_to(source/"x")
        rejected(lambda:E.snapshot(source),"SOURCE_SYMLINK_REFUSED","symbolic source entry")
        (source/"link").unlink()
        os.link(source/"x",source/"hard")
        rejected(lambda:E.snapshot(source),"SOURCE_REGULAR_SINGLE_LINK_REQUIRED","hard linked input")
        (source/"hard").unlink()
        child=source/"output";child.mkdir()
        git=FakeGit(ctx)
        rejected(lambda:E.export_snapshot(snap,ctx,git,child,{}),
                 "SEPARATE_EXPORT_DIRECTORY","nested output directory")
        check(not git.calls,"nested output refusal occurs before HTTP")

    with tempfile.TemporaryDirectory(prefix="hepta-export-limit-") as temporary:
        root=Path(temporary);path=root/"boundary.bin"
        with path.open("wb") as stream:stream.truncate(E.MAX_FILE_BYTES)
        raw,fact=E.read_regular(root,"boundary.bin")
        check(len(raw)==E.MAX_FILE_BYTES and fact["size"]==E.MAX_FILE_BYTES,"exact 16MiB file boundary")
        del raw
        with path.open("ab") as stream:stream.write(b"x")
        rejected(lambda:E.read_regular(root,"boundary.bin"),"WHOLE_FILE_LIMIT","16MiB plus one refusal")
        path.unlink()
        (root/"a").write_bytes(b"12345");(root/"b").write_bytes(b"67890")
        original=E.MAX_TREE_BYTES
        try:
            E.MAX_TREE_BYTES=9
            rejected(lambda:E.snapshot(root),"WHOLE_SOURCE_TREE_LIMIT","bounded finite tree-count model")
        finally:E.MAX_TREE_BYTES=original

    existing=b"hello\n";git=FakeGit(ctx)
    git.objects[E.identity(existing)["blob_sha"]]=existing
    check(git.ensure_blob(existing)==E.identity(existing)
          and [r["method"] for r in git.calls]==["GET"],"preexisting object entire readback without POST")
    git=FakeGit(ctx)
    rejected(lambda:git.ensure_blob(b"\xff"),"PHYSICAL_BLOB_MUST_BE_UTF8","physical UTF8 bridge")
    check(not git.calls,"bad UTF8 rejected before HTTP")
    git=FakeGit(ctx);git.unknown_post=True
    rejected(lambda:git.ensure_blob(b"unknown"),"REMOTE_EXCHANGE_FAILED_STOP_NO_RETRY","UNKNOWN create")
    check([r["method"] for r in git.calls]==["GET","POST"]
          and git.halted and git.primary_failure["outcome"]=="UNKNOWN","unknown CREATE only once")
    rejected(lambda:git.ensure_blob(b"unknown"),"PRIOR_IO_FAILURE_NO_RETRY","unknown state blocks later IO")
    check(len(git.calls)==2,"no hidden read/create retry after unknown")
    check("OFFLINE_SENTINEL_TOKEN_NEVER_LOG" not in E.encode(
        dict(primary=git.primary_failure,secondary=git.secondary_failures,events=git.events)).decode(),
        "transport throw text and token never enter sanitized evidence")
    git=FakeGit(ctx);git.missing_after_post=True
    rejected(lambda:git.ensure_blob(b"missing"),"CREATED_BLOB_READBACK_MISSING_STOP_NO_RETRY","missing readback")
    check([r["method"] for r in git.calls]==["GET","POST","GET"],"missing readback has one POST")
    git=FakeGit(ctx);git.wrong_post_sha=True
    rejected(lambda:git.ensure_blob(b"wrong"),"BLOB_CREATE_IDENTITY_STOP_NO_RETRY","wrong create identity")
    check([r["method"] for r in git.calls]==["GET","POST"],"wrong identity stops before readback")
    for label,mutate,code in (
        ("wrong size",lambda row:row.update(size=row["size"]+1),"WHOLE_GIT_BLOB_RESPONSE"),
        ("bad base64",lambda row:row.update(content="%%%"),"GIT_BLOB_BASE64"),
        ("changed content",lambda row:row.update(content=base64.b64encode(b"other\n").decode()),
         "WHOLE_GIT_BLOB_READBACK"),
    ):
        git=FakeGit(ctx);git.objects[E.identity(existing)["blob_sha"]]=existing
        git.corrupt_get=mutate
        rejected(lambda:git.ensure_blob(existing),code,label)
        check(len(git.calls)==1 and git.calls[0]["method"]=="GET","bad readback cannot cause CREATE")

    def fail_record(unused):raise OSError("OFFLINE_SENTINEL_TOKEN_NEVER_LOG")
    git=FakeGit(ctx,fail_record)
    rejected(lambda:git.ensure_blob(b"x"),"INTENT_CAPTURE_FAILED_NO_HTTP_CALL","intent journal failure")
    check(not git.calls and git.primary_failure["actual_HTTP_called"] is False,
          "intent recording failure cannot dispatch HTTP")
    calls=[]
    def fail_second(row):
        calls.append(row)
        if len(calls)==2:raise OSError("OFFLINE_SENTINEL_TOKEN_NEVER_LOG")
    git=FakeGit(ctx,fail_second)
    rejected(lambda:git.ensure_blob(b"x"),"RETURN_CAPTURE_FAILED_STOP_NO_RETRY","return journal failure")
    check(git.last_outcome["phase"]=="return"
          and git.primary_failure["complete_sanitized_original_return"]==git.last_outcome
          and len(git.calls)==1,"original return survives secondary record failure")
    calls=[]
    def failure_capture(row):
        calls.append(row)
        if row["phase"]=="throw":raise OSError("OFFLINE_SENTINEL_TOKEN_NEVER_LOG")
    git=FakeGit(ctx,failure_capture);git.unknown_post=True
    rejected(lambda:git.ensure_blob(b"unknown2"),"REMOTE_EXCHANGE_FAILED_STOP_NO_RETRY","unknown plus journal failure")
    check(git.primary_failure["outcome"]=="UNKNOWN"
          and git.secondary_failures==[dict(phase="primary_failure_journal",
            error_type="OSError",original_message_exported=False)],
          "unknown primary and journal secondary remain separate")

    original_factory=E.http.client.HTTPSConnection
    try:
        for label,response in (
            ("declared",FakeResponse()),
            ("connection EOF",FakeResponse(lengths=(),remaining=None)),
            ("chunked EOF",FakeResponse(lengths=(),chunked=True,remaining=None)),
            ("empty",FakeResponse(body=b"",lengths=("0",))),
        ):
            conn=connection_scope(response)
            git=E.Github("OFFLINE_SENTINEL_TOKEN_NEVER_LOG",lambda row:None)
            status,raw=git.request("GET",E.API_BASE+"/actions/artifacts/456")
            check(status==200 and raw==response.body and response.reads==[E.MAX_HTTP_BYTES+1,1]
                  and git.last_transport["complete_EOF"] is True and conn.closed,
                  "exact fake HTTP whole response "+label)
        bad_http=(
            ("truncated",FakeResponse(body=b"{",lengths=("2",),remaining=1),"HTTP_PREMATURE_EOF"),
            ("duplicate length",FakeResponse(lengths=("2","2")),"HTTP_CONTENT_LENGTH"),
            ("ambiguous framing",FakeResponse(chunked=True),"HTTP_AMBIGUOUS_FRAMING"),
            ("invalid length",FakeResponse(lengths=(" 2",)),"HTTP_CONTENT_LENGTH"),
            ("too large declaration",FakeResponse(lengths=(str(E.MAX_HTTP_BYTES+1),)),"HTTP_DECLARED_LIMIT"),
            ("too large body",FakeResponse(body=b"x"*(E.MAX_HTTP_BYTES+1),lengths=()),"HTTP_RESPONSE_LIMIT"),
            ("tail byte",FakeResponse(tail=b"x"),"HTTP_FINAL_EOF"),
            ("not closed",FakeResponse(closed=False),"HTTP_FINAL_EOF"),
            ("remaining bytes",FakeResponse(remaining=1),"HTTP_FINAL_EOF"),
        )
        for label,response,code in bad_http:
            conn=connection_scope(response)
            git=E.Github("OFFLINE_SENTINEL_TOKEN_NEVER_LOG",lambda row:None)
            rejected(lambda:git.request("POST",E.API_BASE+"/git/blobs",
                     dict(content="x",encoding="utf-8")),
                     "REMOTE_EXCHANGE_FAILED_STOP_NO_RETRY","fake HTTP "+label)
            check(git.primary_failure["known_error_code"]==code and git.halted
                  and len(conn.requests)==1 and conn.closed,
                  "HTTP failure retains exact fixed code and never retries "+label)
        conn=connection_scope(FakeResponse(),close_error=True)
        git=E.Github("OFFLINE_SENTINEL_TOKEN_NEVER_LOG",lambda row:None)
        rejected(lambda:git.request("POST",E.API_BASE+"/git/blobs",
                 dict(content="x",encoding="utf-8")),
                 "REMOTE_EXCHANGE_FAILED_STOP_NO_RETRY","complete return then close failure")
        check(git.primary_failure["outcome"]=="RETURN_RECEIVED_LOCAL_FAILURE"
              and git.primary_failure["transport"]["complete_response_identity"]==E.identity(b"{}")
              and git.secondary_failures[0]["phase"]=="HTTPS_connection_close",
              "HTTP close failure preserves complete sanitized received result")
        conn=connection_scope(FakeResponse(body=b"{",lengths=("2",),remaining=1),close_error=True)
        git=E.Github("OFFLINE_SENTINEL_TOKEN_NEVER_LOG",lambda row:None)
        rejected(lambda:git.request("POST",E.API_BASE+"/git/blobs",{}),
                 "REMOTE_EXCHANGE_FAILED_STOP_NO_RETRY","truncated plus close failure")
        check(git.primary_failure["known_error_code"]=="HTTP_PREMATURE_EOF"
              and git.secondary_failures[0]["phase"]=="HTTPS_connection_close",
              "primary transport failure not replaced by close exception")
    finally:
        E.http.client.HTTPSConnection=original_factory

    progress={"prepared_index":{"blob_sha":"1"*40,"bytes":10,"sha256":"2"*64},
              "complete_index":{"blob_sha":"3"*40,"bytes":20,"sha256":"4"*64}}
    success=dict(status="COMPLETE_SOURCE_RECEIPT_INDEX_PUBLISHED",index=progress["complete_index"],
                 qualification_granted=False,refs_written=False)
    received=[]
    def keep(path,raw):received.append((str(path),raw))
    terminal,code=E.finalize(success,0,MemoryJournal(),Path("/OFFLINE"),progress,write=keep)
    check(code==0 and terminal["status"]==success["status"]
          and terminal["local_terminal_file"]["complete_write_readback"] is True
          and E.identity(received[0][1])==terminal["local_terminal_file"]["expected_identity"],
          "complete local finalization explicitly binds the stored terminal bytes")
    def bad_write(path,raw):
        received.append((str(path),raw))
        raise OSError("OFFLINE_SENTINEL_TOKEN_NEVER_LOG")
    for close_error,write_error in ((True,False),(False,True),(True,True)):
        terminal,code=E.finalize(success,0,MemoryJournal(close_error),Path("/OFFLINE"),
                                progress,write=bad_write if write_error else keep)
        check(code==1 and terminal["status"]=="FAIL_SOURCE_RECEIPT_LOCAL_FINALIZATION"
              and terminal["complete_original_result_before_local_failure"]==success
              and terminal["last_known_export_progress"]==progress
              and terminal["index"]==success["index"],
              "local finalization preserves received original result and remote index")
        check(len(terminal["secondary_local_failures"])==int(close_error)+int(write_error),
              "close and terminal-write failures remain separate")
    failure=dict(status="FAIL_SOURCE_RECEIPT_EXPORT",error_code="REMOTE_EXCHANGE_FAILED_STOP_NO_RETRY",
                 qualification_granted=False,refs_written=False)
    git=FakeGit(ctx);git.unknown_post=True
    rejected(lambda:git.ensure_blob(b"finalize unknown"),"REMOTE_EXCHANGE_FAILED_STOP_NO_RETRY",
             "finalization primary fixture")
    terminal,code=E.finalize(failure,1,MemoryJournal(True),Path("/OFFLINE"),
                            progress,git,write=bad_write)
    check(code==1 and terminal["status"]==failure["status"]
          and terminal["error_code"]==failure["error_code"]
          and terminal["primary_io_failure"]==git.primary_failure
          and terminal["last_io_outcome"]==git.last_outcome
          and len(terminal["secondary_local_failures"])==2,
          "UNKNOWN primary survives close and report write failures")
    check("OFFLINE_SENTINEL_TOKEN_NEVER_LOG" not in E.encode(terminal).decode(),
          "all finalization failure evidence remains credential-free")
    report_budget_controls()
    mse_scope_controls()
    check(NETWORK_CALLS==0,"no network operation was attempted")
    return dict(schema="heptatorch.ci.source-export.offline-controls.v1",
        status="PASS_SOURCE_EXPORT_OFFLINE_CONTROLS_ONLY",complete_checks=checks,
        complete_expected_refusals=observed_failures,checks=len(checks),
        actual_CPython_offline_controls=True,actual_network_calls=NETWORK_CALLS,
        actual_Git_API_calls=0,actual_refs_written=0,actual_native=False,actual_Torch=False,
        exporter_or_SOURCE_qualification_granted=False)


def main():
    global E
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--exporter-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    check(__debug__ and __import__("sys").implementation.name=="cpython"
          and __import__("sys").version_info[:2]==(3,12)
          and __import__("sys").flags.isolated and __import__("sys").flags.no_site
          and __import__("sys").flags.dont_write_bytecode,"isolated original CPython3.12 controls")
    check("GH_RECEIPT_TOKEN" not in os.environ,"offline controls receive no export credential")
    path=HERE/"export.py";raw=path.read_bytes()
    check(hashlib.sha256(raw).hexdigest()==args.exporter_sha256,"whole fixed exporter source")
    socket.create_connection=forbidden_network
    http.client.HTTPConnection.connect=forbidden_network
    http.client.HTTPSConnection=forbidden_network
    E=types.ModuleType("hepta_source_receipt_export_offline")
    E.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),E.__dict__)
    output=args.output.absolute()
    check(output.resolve()==output and not output.exists(),"fresh offline output")
    output.mkdir(parents=True)
    result=None
    try:
        result=run_controls()
        result["exporter_source"]=E.identity(raw)
    except BaseException as error:
        result=dict(schema="heptatorch.ci.source-export.offline-controls.v1",status="FAIL",
            complete_checks=checks,complete_expected_refusals=observed_failures,
            error_type=type(error).__name__,error=str(error),
            actual_network_calls=NETWORK_CALLS,actual_Git_API_calls=0,
            exporter_or_SOURCE_qualification_granted=False)
        raise
    finally:
        E.write_new(output/"controls.json",E.encode(result))
    print(result["status"],result["checks"],flush=True)


if __name__=="__main__":
    main()
