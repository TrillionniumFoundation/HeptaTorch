#!/usr/bin/env python3
"""Recover the exact failed short32 archive and every selected original byte without executing archived code."""
import argparse
import ast
import base64
import zlib
from collections import Counter
from decimal import Decimal
import hashlib
import gzip
import io
import struct
import stat
import sys
import traceback
import json
import os
from pathlib import Path, PurePosixPath
import re
import tarfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile


def need(ok, reason):
    if not ok:
        raise AssertionError("original boundary failure recovery: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def normalized(value):
    need(type(value) is str and value and "\0" not in value, "nonempty complete path text")
    parsed = PurePosixPath(value)
    need(not parsed.is_absolute() and str(parsed) == value
         and not any(part in ("", ".", "..") for part in parsed.parts),
         "one normalized relative archive path")
    return parsed


class WholeStream:
    def __init__(self, stream):
        self.stream = stream
        self.digest = hashlib.sha256()
        self.size = 0

    def read(self, count=-1):
        value = self.stream.read(count)
        self.digest.update(value)
        self.size += len(value)
        return value

    def finish(self):
        while self.read(1 << 20):
            pass
        return dict(bytes=self.size, sha256=self.digest.hexdigest())


def header_matches(info, row):
    expected = normalized(row["path"])
    need(info.name.rstrip("/") == str(expected) and info.mode == int(row["mode"], 8)
         and info.uid == row["uid"] and info.gid == row["gid"]
         and not getattr(info, "sparse", None)
         and set(info.pax_headers) <= {"path", "linkpath", "mtime"},
         "all original TAR names, modes, ownership and ordinary PAX metadata")
    timestamp = Decimal(info.pax_headers.get("mtime", str(info.mtime))) * 1_000_000_000
    need(timestamp == row["mtime_ns"], "every exact original nanosecond timestamp")
    if row["kind"] == "directory":
        need(info.type == tarfile.DIRTYPE and info.size == 0, "exact empty directory header")
    elif row["kind"] == "symlink":
        need(info.type == tarfile.SYMTYPE and info.size == 0 and info.linkname == row["target"],
             "entire symlink target and zero payload")
    elif "hardlink_to" in row:
        need(info.type == tarfile.LNKTYPE and info.size == 0 and info.linkname == row["hardlink_to"],
             "entire prior hardlink target and zero inline payload")
    else:
        need(info.type == tarfile.REGTYPE and info.size == row["size"],
             "complete regular-file extent from the original manifest")


def parse_tar(archive, manifest, members, visitor=None):
    seen = []
    with archive.open("native-evidence.tar", "r") as zipped:
        stream = WholeStream(zipped)
        with tarfile.open(fileobj=stream, mode="r|") as tar:
            for info in tar:
                name = info.name.rstrip("/")
                need(len(seen) < len(members) and name == manifest["members"][len(seen)]["path"],
                     "every TAR member appears once in its entire original order")
                row = members[name]
                header_matches(info, row)
                source = tar.extractfile(info) if row["kind"] == "file" and "hardlink_to" not in row else None
                digest, size = hashlib.sha256(), 0
                sink = visitor("begin", row, None) if visitor is not None else None
                try:
                    if source is not None:
                        while block := source.read(1 << 20):
                            digest.update(block)
                            size += len(block)
                            if sink is not None:
                                sink.write(block)
                        need(size == row["size"] and digest.hexdigest() == row["sha256"],
                             "every original ordinary file completely read and hashed through EOF")
                    if visitor is not None:
                        visitor("end", row, sink)
                finally:
                    if source is not None:
                        source.close()
                    if sink is not None:
                        sink.close()
                seen.append(name)
        whole = stream.finish()
    need(seen == list(members) and whole == dict(bytes=manifest["archive"]["size"],
                                               sha256=manifest["archive"]["sha256"]),
         "entire TAR, all headers, padding, data and trailing bytes through ZIP CRC/EOF")
    return whole


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "no duplicate JSON keys")
        result[key] = value
    return result


def parse_json(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicate_keys,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, target):
        return None


def api_request(contract, suffix, token):
    url = "https://api.github.com/repos/" + contract["repository"] + suffix
    request = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "HeptaTorch-original-boundary-failure-recovery"})
    return urllib.request.build_opener(NoRedirect).open(request, timeout=180)


def api_json(contract, suffix, token, destination):
    with api_request(contract, suffix, token) as response:
        need(response.status == 200, "complete official metadata response")
        raw = response.read((32 << 20) + 1)
        need(len(raw) <= 32 << 20 and not response.read(1), "bounded whole metadata through EOF")
    destination.write_bytes(raw)
    return parse_json(raw)


def download(contract, token, destination):
    try:
        response = api_request(contract, "/actions/artifacts/" + str(contract["artifact_id"]) + "/zip", token)
    except urllib.error.HTTPError as error:
        need(error.code in (301, 302, 303, 307, 308), "official artifact download redirect")
        target = error.headers.get("Location", "")
        error.close()
        parsed = urllib.parse.urlsplit(target)
        need(parsed.scheme == "https" and parsed.hostname and not parsed.username
             and not parsed.password and not parsed.fragment, "one authenticated HTTPS artifact redirect")
        # The API credential is deliberately absent from the signed storage request.
        response = urllib.request.build_opener(NoRedirect).open(
            urllib.request.Request(target, headers={"User-Agent": "HeptaTorch-artifact-recovery"}),
            timeout=180)
    digest, size = hashlib.sha256(), 0
    with response, destination.open("xb") as output:
        need(response.status == 200, "successful artifact bytes response")
        while block := response.read(1 << 20):
            size += len(block)
            need(size <= contract["zip"]["bytes"], "no bytes beyond the fixed original ZIP extent")
            digest.update(block)
            output.write(block)
    actual = dict(bytes=size, sha256=digest.hexdigest())
    need(actual == contract["zip"], "all original ZIP bytes and fixed complete SHA-256 through EOF")
    return actual


def member_table(manifest, contract):
    need(manifest["schema"] == "heptatorch-evidence-archive-v1"
         and manifest["qualification"] == "transport-only"
         and manifest["missing_inputs"] == []
         and set(manifest["source_roots"]) == set(contract["source_roots"]),
         "complete original archive manifest and all original roots")
    need(manifest["archive"]["path"] == "native-evidence.tar"
         and manifest["archive"]["sha256"] == contract["tar_sha256"]
         and type(manifest["archive"]["size"]) is int
         and 0 < manifest["archive"]["size"] <= 8 << 30
         and len(manifest["members"]) == contract["members"],
         "fixed complete original TAR identity and all members")
    members = {}
    digest_pattern = re.compile(r"[0-9a-f]{64}\Z")
    for row in manifest["members"]:
        path = str(normalized(row["path"]))
        need(path not in members and normalized(path).parts[0] in manifest["source_roots"],
             "unique original member below one original root")
        need(re.fullmatch(r"[0-7]{4}", row["mode"]) is not None
             and type(row["uid"]) is int and type(row["gid"]) is int
             and type(row["mtime_ns"]) is int, "exact file mode and integer ownership/time")
        kind = row["kind"]
        need(kind in ("directory", "symlink", "file"), "only original archive member types")
        if kind == "file":
            need(type(row["size"]) is int and row["size"] >= 0
                 and digest_pattern.fullmatch(row["sha256"]) is not None,
                 "complete regular-file size and digest")
            if "hardlink_to" in row:
                target = str(normalized(row["hardlink_to"]))
                need(target in members and members[target]["kind"] == "file"
                     and members[target]["sha256"] == row["sha256"]
                     and members[target]["size"] == row["size"],
                     "hardlink refers to an entire previously authenticated file")
        elif kind == "symlink":
            need(type(row["target"]) is str and "\0" not in row["target"]
                 and hashlib.sha256(os.fsencode(row["target"])).hexdigest() == row["target_sha256"],
                 "entire symbolic target text and its digest without following it")
        members[path] = row
    for path, expected in contract["source_pins"].items():
        need(path in members and members[path]["kind"] == "file"
             and dict(bytes=members[path]["size"], sha256=members[path]["sha256"]) == expected,
             "whole source snapshot matches the independently fetched actual run head: " + path)
    for suffix in contract["required_suffixes"]:
        selected = [path for path, row in members.items()
                    if path.endswith("/"+suffix) and row["kind"] == "file"]
        need(selected, "every complete original/candidate observation kind is retained: "+suffix)
    return members


class MultipleFiles:
    def __init__(self, destinations):
        self.streams = []
        for destination in destinations:
            destination.parent.mkdir(parents=True, exist_ok=True)
            self.streams.append(destination.open("xb"))

    def write(self, block):
        for stream in self.streams:
            stream.write(block)

    def close(self):
        for stream in self.streams:
            stream.close()


def complete_archive(zip_path, contract, output):
    with zipfile.ZipFile(zip_path, "r") as archive:
        infos = archive.infolist()
        wanted = {"native-evidence.tar", "manifest.json", "SHA256SUMS", "native-member-readback.json"}
        need(len(infos) == 4 and {info.filename for info in infos} == wanted
             and all(info.orig_filename == info.filename and not info.is_dir()
                     and not (info.flag_bits & 1) for info in infos),
             "the four complete original ZIP members, without duplicates or encrypted names")
        need(archive.getinfo("manifest.json").file_size <= 256 << 20
             and archive.getinfo("SHA256SUMS").file_size <= 1024,
             "whole bounded original metadata members")
        manifest_raw, sums = archive.read("manifest.json"), archive.read("SHA256SUMS")
        need(archive.getinfo("native-member-readback.json").file_size <= 1 << 20,
             "bounded complete original native image receipt")
        native_readback_raw = archive.read("native-member-readback.json")
        (output / "original-native-member-readback.json").write_bytes(native_readback_raw)
        for record in binary_chunks("original-native-member-readback.json", native_readback_raw,
                                    "complete-original-archive-receipt-before-validation"):
            print(json.dumps(record, sort_keys=True, separators=(",",":")), flush=True)
        native_readback = parse_json(native_readback_raw)
        manifest = parse_json(manifest_raw)
        members = member_table(manifest, contract)
        # The original producer writes its full 21-field report to this ZIP member,
        # then prints only these five fields.  The fixed contract retains that
        # actual stdout record; it is not the full archived report.
        stdout_fields = ("status", "archive", "complete_members",
                         "selected_native_binaries", "missing_selected_native_paths")
        need(type(native_readback) is dict
             and set(contract["actual_original_native_readback"]) == set(stdout_fields)
             and all(key in native_readback for key in stdout_fields)
             and {key: native_readback[key] for key in stdout_fields}
                 == contract["actual_original_native_readback"],
             "all five original actual stdout fields agree with the full archived receipt")
        expected_native_readback = dict(contract["actual_original_native_readback"])
        expected_native_readback.update(
            schema="heptatorch.nested-options-logical.archive-readback.v1",
            qualification="transport-only", manifest=identity(manifest_raw), checksums=identity(sums),
            complete_file_payload_identities=sum(row["kind"] == "file" for row in members.values()),
            all_declared_member_payloads_and_modes_verified=True,
            selected_native_original_bytes_hashes_modes_and_extents_equal=True,
            single_sequential_archive_readback_pass=True, files_extracted=False,
            archived_producer_code_executed=False, compiler_executed=False,
            native_executed=False, actual_Torch_executed=False,
            earlier_failure_conclusions_changed=False, runtime_qualified=False,
            full_pytorch_rewrite_complete=False)
        need(set(native_readback) == set(expected_native_readback)
             and native_readback == expected_native_readback
             and all(type(native_readback[key]) is bool
                     for key, value in expected_native_readback.items() if type(value) is bool)
             and type(native_readback["complete_members"]) is int
             and type(native_readback["complete_file_payload_identities"]) is int
             and native_readback["status"] == "PASS_COMPLETE_SEQUENTIAL_ARCHIVE_READBACK"
             and native_readback["archive"] == contract["tar"]
             and native_readback["complete_members"] == contract["members"],
             "all 21 original archived receipt fields, exact manifest/checksums/payload census, "
             "four cold images and both explicitly recorded absent companion images")
        need(manifest["archive"]["size"] == contract["tar"]["bytes"],
             "the exact complete original TAR size")
        for path in contract["required_members"]:
            need(path in members and members[path]["kind"] == "file",
                 "explicit complete original required member: " + path)
        for prefix in contract["selected_prefixes"]:
            need(any(path.startswith(prefix) and row["kind"] == "file"
                     for path, row in members.items()),
                 "the complete actual selected subtree exists: " + prefix)
        for path, observation in native_readback["selected_native_binaries"].items():
            need(path in members and members[path]["kind"] == "file"
                 and observation["archived"] == observation["original"]
                 == dict(bytes=members[path]["size"], sha256=members[path]["sha256"])
                 and observation["mode"] == int(members[path]["mode"], 8)
                 and observation["every_byte_equal"] is observation["original_EOF"] is True
                 and observation["original_physical_state_unchanged"] is True,
                 "all six complete actual native images bind the whole original manifest")
        for path in native_readback["missing_selected_native_paths"]:
            need(path not in members,
                 "the exact original absence is retained without inventing a companion image")
        need(sums == (contract["tar_sha256"] + "  native-evidence.tar\n"
                      + hashlib.sha256(manifest_raw).hexdigest() + "  manifest.json\n").encode("ascii"),
             "both original exact checksum lines")
        need(archive.getinfo("native-evidence.tar").file_size == manifest["archive"]["size"],
             "ZIP records the entire original TAR extent")
        (output / "original-manifest.json").write_bytes(manifest_raw)
        (output / "original-SHA256SUMS").write_bytes(sums)
        selected = sorted(path for path, row in members.items() if row["kind"] == "file"
            and (any(path.endswith("/"+suffix) for suffix in contract["required_suffixes"])
                 or any(path.startswith(prefix) for prefix in contract["selected_prefixes"])
                 or path in contract["required_members"]
                 or path in contract["optional_exact_members"]))
        destinations = {path: output / "complete-members" / path for path in selected}
        for path in contract["source_pins"]:
            destinations[path] = output / "complete-members" / path
        by_terminal = {}
        for path, destination in destinations.items():
            terminal = path
            while "hardlink_to" in members[terminal]:
                terminal = members[terminal]["hardlink_to"]
            by_terminal.setdefault(terminal, []).append(destination)
        visited = []
        def visitor(event, row, sink):
            if event == "begin" and row["path"] in by_terminal:
                visited.append(row["path"])
                return MultipleFiles(by_terminal[row["path"]])
            return None
        whole = parse_tar(archive, manifest, members, visitor)
        need(set(visited) == set(by_terminal), "every requested entire member was read")
    for path, destination in destinations.items():
        raw = destination.read_bytes()
        need(identity(raw) == dict(bytes=members[path]["size"], sha256=members[path]["sha256"]),
             "every independently materialized selected file rehashed in full")
    return dict(archive=whole, members=len(members), source_files=len(contract["source_pins"]),
                selected_files=len(destinations),
                complete_selected_members={path: dict(bytes=members[path]["size"],
                    sha256=members[path]["sha256"]) for path in destinations},
                all_regular_members_read_through_eof=True, all_links_checked_without_following=True,
                zip_crc_and_whole_tar_through_eof=True,
                manifest=identity(manifest_raw), checksums=identity(sums))


def binary_chunks(member, raw, role):
    """Transmit every original byte as one complete zlib stream, never as parsed numerical results."""
    compressed = zlib.compress(raw, 9)
    decoder = zlib.decompressobj()
    restored = decoder.decompress(compressed, len(raw) + 1)
    if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
        raise ValueError("whole original report zlib EOF")
    restored += decoder.flush()
    if restored != raw:
        raise ValueError("whole original report roundtrip")
    encoded = base64.b64encode(compressed).decode("ascii")
    count = (len(encoded) + 16383) // 16384
    return [dict(status="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK", original_member=member,
        role=role, complete_identity=identity(raw), compressed_identity=identity(compressed),
        encoding="base64-zlib", chunk_index=index, chunk_count=count, text_offset=offset,
        chunk_text_sha256=identity(encoded[offset:offset + 16384].encode("ascii"))["sha256"],
        complete_zlib_EOF_and_byte_roundtrip=True,
        encoded=encoded[offset:offset + 16384])
        for index, offset in enumerate(range(0, len(encoded), 16384))]


def complete_definitions(raw):
    lines = raw.splitlines(keepends=True)
    result = {}
    def visit(node, parents):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            parents = parents + (node.name,)
            first = min([node.lineno] + [item.lineno for item in node.decorator_list]) - 1
            name = ".".join(parents)
            need(name not in result, "one complete lexical source definition")
            result[name] = b"".join(lines[first:node.end_lineno])
        for child in ast.iter_child_nodes(node):
            visit(child, parents)
    visit(ast.parse(raw), ())
    return result


def source_proof():
    root = Path(__file__).resolve().parents[2]
    ledger_raw = Path(__file__).with_name("source-edits.json").read_bytes()
    ledger = parse_json(ledger_raw)
    need(ledger["schema"] == "heptatorch.explicit2492.short32-native-failure-recovery.source-inverse.v1",
         "exact whole diagnostic source inverse")
    record = ledger["record"]
    original = (root / normalized(record["original_path"])).read_bytes()
    current = Path(__file__).read_bytes()
    need(original == record["original_text"].encode("ascii")
         and identity(original) == record["original"] and identity(current) == record["current"],
         "complete actual physical original and current diagnostic source")
    def positions(raw, needle):
        answer, start = [], 0
        while True:
            at = raw.find(needle, start)
            if at < 0:
                return answer
            answer.append(at)
            start = at + len(needle)
    forward, stages = original, []
    for edit in record["edits"]:
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(before and after and before != after and identity(forward) == edit["input"]
             and positions(forward, before) == edit["positions"]
             and len(edit["positions"]) == edit["count"], "complete source edit input")
        stages.append(forward)
        forward = forward.replace(before, after)
        need(identity(forward) == edit["output"]
             and positions(forward, after) == edit["inverse_positions"]
             and len(edit["inverse_positions"]) == edit["count"], "complete source edit output")
    need(forward == current, "whole forward equals the physical running diagnostic")
    global_inverse, located = current, current
    for edit, previous in zip(reversed(record["edits"]), reversed(stages)):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(identity(global_inverse) == edit["output"]
             and positions(global_inverse, after) == edit["inverse_positions"],
             "whole inverse starts at the exact recorded stage")
        global_inverse = global_inverse.replace(after, before)
        for at in reversed(edit["inverse_positions"]):
            need(located[at:at+len(after)] == after, "whole recorded inverse interval")
            located = located[:at] + before + located[at+len(after):]
        need(global_inverse == located == previous and identity(previous) == edit["input"],
             "every full global and positioned source inverse")
    need(global_inverse == located == original, "whole original diagnostic source restored")
    old, new = complete_definitions(original), complete_definitions(current)
    need({name:identity(body) for name,body in old.items()}
         == record["complete_original_definitions"], "all original complete definitions including decorators")
    for name, expected in record["preserved_complete_definitions"].items():
        need(name in old and name in new and old[name] == new[name]
             and identity(new[name]) == expected, "whole unchanged archive helper: " + name)
    copy = ledger["complete_export_helper"]
    exporter = (root / normalized(copy["original_path"])).read_bytes()
    need(exporter == copy["original_text"].encode("ascii")
         and identity(exporter) == copy["original"]
         and complete_definitions(exporter)["binary_chunks"] == new["binary_chunks"]
         and identity(new["binary_chunks"]) == copy["definition"],
         "whole original lossless exporter definition copied exactly")
    return dict(ledger=identity(ledger_raw), original=identity(original), current=identity(current),
        complete_original_definitions=len(old),
        protected_complete_definitions=len(record["preserved_complete_definitions"]),
        complete_forward_position_and_global_inverses=True,
        whole_binary_exporter=copy["definition"], archived_code_executed=False)


def export_file(output, proof, path, role):
    raw = (output / "complete-members" / normalized(path)).read_bytes()
    need(identity(raw) == proof["complete_selected_members"][path],
         "whole original export member equals the complete restored byte identity")
    for record in binary_chunks(path, raw, role):
        print(json.dumps(record, sort_keys=True, separators=(",",":")), flush=True)
    return identity(raw)


def local_inputs(contract):
    root=Path(__file__).resolve().parents[2]
    answer={}
    fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
    for name,expected in contract["receiver_inputs"].items():
        path=root/normalized(name)
        before=path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),"ordinary complete receiver source")
        raw=path.read_bytes()
        after=path.lstat()
        first={key:str(getattr(before,key)) for key in fields}
        last={key:str(getattr(after,key)) for key in fields}
        need(first==last and identity(raw)==expected,"whole source identity and seven physical fields")
        compile(raw,str(path),"exec",dont_inherit=True,optimize=0) if path.suffix==".py" else None
        answer[name]=dict(identity=expected,physical=last)
    need(len(answer)==len(contract["receiver_inputs"]) and answer,
         "the complete current receiver input closure")
    return answer


def bounded_export(member, raw, role, metadata=None):
    records = binary_chunks(member, raw, role)
    need(sum(len(row["encoded"]) for row in records) <= 2 << 20,
         "one complete bounded encoded stream; original bytes remain retained on refusal")
    for row in records:
        if metadata is not None:
            need(not set(row) & set(metadata), "new interval metadata cannot overwrite original codec fields")
            row.update(metadata)
        print(json.dumps(row, sort_keys=True, separators=(",", ":")), flush=True)
    return identity(raw)


def official(contract, token, output, label):
    run = api_json(contract, "/actions/runs/" + str(contract["run_id"]) + "/attempts/" + str(contract["run_attempt"]),
                   token, output / (label + "-run.json"))
    jobs = api_json(contract, "/actions/runs/" + str(contract["run_id"]) + "/attempts/" + str(contract["run_attempt"])
                    + "/jobs?per_page=100&page=1", token, output / (label + "-jobs.json"))
    artifact = api_json(contract, "/actions/artifacts/" + str(contract["artifact_id"]),
                        token, output / (label + "-artifact.json"))
    need(type(run["id"]) is int and type(run["run_attempt"]) is int
         and run["id"] == contract["run_id"] and run["run_attempt"] == contract["run_attempt"]
         and run["head_sha"] == contract["run_head"] and run["path"] == contract["workflow_path"]
         and run["status"] == "completed" and run["conclusion"] == "failure",
         "the exact complete original failed attempt remains failed")
    need(type(jobs["total_count"]) is int and jobs["total_count"] == len(jobs["jobs"]) == 1,
         "the complete original one-job census")
    job, = jobs["jobs"]
    need(job == contract["expected_job"]
         and type(job["id"]) is int and type(job["run_id"]) is int and type(job["run_attempt"]) is int
         and job["id"] == contract["job_id"] and job["run_id"] == contract["run_id"]
         and job["run_attempt"] == contract["run_attempt"] and job["head_sha"] == contract["run_head"]
         and job["status"] == "completed" and job["conclusion"] == "failure"
         and all(type(row["number"]) is int for row in job["steps"]),
         "all exact original job fields and all fifteen complete original steps")
    need(type(artifact["id"]) is int and type(artifact["size_in_bytes"]) is int
         and artifact["id"] == contract["artifact_id"] and artifact["name"] == contract["artifact_name"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["expired"] is False and artifact["workflow_run"]["id"] == contract["run_id"]
         and artifact["workflow_run"]["head_sha"] == contract["run_head"],
         "complete official metadata of the exact failed-run ZIP")
    return dict(run=run, jobs=jobs, artifact=artifact)


def diagnostics(output, proof, contract):
    selected = proof["complete_selected_members"]
    manifest_raw = (output / "original-manifest.json").read_bytes()
    manifest = parse_json(manifest_raw)
    members = {row["path"]: row for row in manifest["members"]}
    prefix = contract["prefix"]
    roots = manifest["source_roots"]
    need(set(roots) == {"runner-temp", "workspace"}
         and all(type(value) is str and PurePosixPath(value).is_absolute() for value in roots.values()),
         "the complete original root mapping")
    def physical(name):
        path = normalized(name)
        return str(PurePosixPath(roots[path.parts[0]]).joinpath(*path.parts[1:]))
    def raw(name):
        need(name in selected, "complete selected original member: " + name)
        value = (output / "complete-members" / normalized(name)).read_bytes()
        need(identity(value) == selected[name], "complete selected original bytes through EOF: " + name)
        return value
    def get(name):
        return raw(prefix + name)
    def report(name):
        return parse_json(get(name))
    # Export original raw error streams immediately after the entire archive has
    # passed CRC, every member, SHA and EOF. Later diagnostic assertions must not
    # hide the original traceback if this receiver finds a schema mismatch.
    critical = {}
    for name in contract["critical_export_files"]:
        member = prefix + name
        critical[name] = bounded_export(member,raw(member),"complete-original-short32-failure-critical-stream")
    before = report("evidence/complete-inputs-before.json")
    after = report("evidence/complete-inputs-after.json")
    custody = report("evidence/complete-experiment-custody.json")
    preflight = report("evidence/source-check.json")
    coordinator = report("experiment/report.json")
    received = report("experiment/received/report.json")
    runner = report("experiment/processes/relink/runner.json")
    run_stdout, run_stderr = get("evidence/run.stdout"), get("evidence/run.stderr")
    child_stdout = get("experiment/processes/relink/runner.stdout")
    child_stderr = get("experiment/processes/relink/runner.stderr")
    original_contract_raw = raw("workspace/tools/explicit2492_short32_relink_v1/source-contract.json")
    original_contract = parse_json(original_contract_raw)
    need(preflight["schema"] == "heptatorch.explicit2492.short32-relink-source.v1"
         and preflight["status"] == "PASS_COMPLETE_SHORT32_RELINK_SOURCE_ONLY"
         and preflight["contract"] == original_contract
         and preflight["contract"]["activation"] is True
         and preflight["native_executed"] is preflight["Torch_executed"] is False,
         "the entire actual source preflight remains source-only and matches its actual contract")
    need(coordinator["schema"] == "heptatorch.explicit2492.short32-isolated-experiment.v1"
         and coordinator["status"] == "FAIL_ISOLATED_SHORT32_RELINK_EXPERIMENT"
         and coordinator["preflight"] == preflight
         and coordinator["preflight_file"] == identity(get("evidence/source-check.json"))
         and coordinator["complete_receiving"] == received
         and coordinator["original_failed_run_remains"] == "failure"
         and coordinator["runtime_qualified"] is False
         and coordinator["public_qualification"] == "HOLD"
         and type(coordinator["traceback"]) is str and coordinator["traceback"],
         "the complete actual failed coordinator and complete successful receiving report")
    need(received["status"] == "PASS_COMPLETE_ORIGINAL_SHORT32_AND_LOCKED_DEDICATED_TOOL_RECEIPTS"
         and received["original_request"] == contract["original_request"]["identity"]
         and received["preflight"] == identity(get("evidence/source-check.json"))
         and received["sources"] == preflight["sources"]
         and received["native_executed"] is received["Torch_executed"] is False
         and received["original_failed_run_remains"] == "failure",
         "complete preceding receipt is retained without promoting native execution")
    current_root = physical(prefix.rstrip("/"))
    experiment = current_root + "/experiment"
    expected_argv = [runner["argv"][0], "-I", "-S", "-B",
        roots["workspace"] + "/tools/explicit2492_short32_relink_v1/relink.py",
        "--root", experiment, "--preflight", current_root + "/evidence/source-check.json",
        "--output", experiment + "/relink"]
    need(type(runner["argv"][0]) is str and PurePosixPath(runner["argv"][0]).is_absolute()
         and runner["argv"] == expected_argv and runner["timeout_seconds"] == 7200
         and type(runner["timeout_seconds"]) is int
         and runner["stdout_EOF"] is runner["stderr_EOF"] is True
         and type(runner["stdout_bytes"]) is int and type(runner["stderr_bytes"]) is int
         and identity(child_stdout) == dict(bytes=runner["stdout_bytes"],sha256=runner["stdout_sha256"])
         and identity(child_stderr) == dict(bytes=runner["stderr_bytes"],sha256=runner["stderr_sha256"]),
         "the complete original relink child argv, original7200 deadline, both streams and EOF")
    need((type(runner.get("exit_code")) is int and runner["exit_code"] != 0)
         or runner.get("timed_out") is True or bool(runner.get("execution_error")),
         "an actual original recorded relink child failure")
    need(runner["stderr_mirrored"] is True and child_stderr in run_stderr,
         "the entire original mirrored child stderr is present in raw run.stderr")
    # format_exc() inside main omits the outer module call which the uncaught
    # stderr traceback adds. Preserve both complete originals independently;
    # neither a fabricated substring relation nor normalization is asserted.
    need([row["name"] for row in coordinator["plan"]] == ["relink", "native", "pure"]
         and all(type(row["timeout"]) is int and row["timeout"] == 7200 for row in coordinator["plan"])
         and coordinator["plan"][0]["argv"] == expected_argv,
         "all three original stage declarations and unchanged budgets remain recorded")
    need(type(before) is dict and len(before) == 449 and before == after
         and custody["complete_fixed_inputs_after_experiment"] == before
         and custody["complete_original_physical_inputs_unchanged"] is True,
         "all449 complete original source identities and original seven-stat receipts remain equal")
    fields = {"st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"}
    literal = contract["original_literal_pins"]
    need(len(literal) == 444 and set(literal) <= set(before), "all444 actual literal source declarations retained")
    snapshots = {}
    for name, row in before.items():
        normalized(name)
        need(set(row) == {"identity","physical","snapshot"} and set(row["identity"]) == {"bytes","sha256"}
             and type(row["identity"]["bytes"]) is int and set(row["physical"]) == fields
             and all(type(value) is str and value.isdecimal() for value in row["physical"].values()),
             "every exact original identity and all seven original physical fields")
        snapshot = prefix + "evidence/" + str(normalized(row["snapshot"]))
        archived = "workspace/" + name
        need(archived in members and snapshot in members
             and members[archived]["kind"] == members[snapshot]["kind"] == "file"
             and dict(bytes=members[archived]["size"],sha256=members[archived]["sha256"]) == row["identity"]
             and dict(bytes=members[snapshot]["size"],sha256=members[snapshot]["sha256"]) == row["identity"]
             and int(members[snapshot]["mode"],8) == 0o400
             and int(row["physical"]["st_size"]) == row["identity"]["bytes"]
             and int(row["physical"]["st_mode"]) & 0o170000 == 0o100000
             and int(row["physical"]["st_mode"]) & 0o7777 == int(members[archived]["mode"],8)
             and int(row["physical"]["st_mtime_ns"]) == members[archived]["mtime_ns"],
             "both entire archive payloads and original mode/time agree with each complete readonly source snapshot")
        if name in literal:
            need(set(literal[name]) in ({"sha256"},{"bytes","sha256"})
                 and all(row["identity"][key] == value for key,value in literal[name].items()),
                 "all original literal SHA and declared byte fields agree with actual whole input")
        snapshots[name] = dict(original=archived,snapshot=snapshot,complete_original_receipt=row)
    available = custody["complete_available_report_identities"]
    absent = custody["missing_expected_success_files"]
    need(custody["schema"] == "heptatorch.explicit2492.short32-native-workflow-custody.v1"
         and custody["status"] == "INCOMPLETE_ISOLATED_ORIGINAL_SHORT32_WORKFLOW"
         and custody["source_step_outcome"] == "success" and custody["native_step_outcome"] == "failure"
         and absent == contract["known_missing_success_files"]
         and set(available) | set(absent) == set(contract["expected_success_files"])
         and not set(available) & set(absent)
         and custody["native_execution_observation"] is None
         and custody["isolated_original_case_and_pure_replay_qualified"] is False,
         "complete original expected17 report presence and the exact observed missing-success list")
    for name, item in available.items():
        need(prefix + name in members and members[prefix+name]["kind"] == "file"
             and item["identity"] == dict(bytes=members[prefix+name]["size"],sha256=members[prefix+name]["sha256"])
             and item["identity"] == identity(get(name))
             and set(item["physical"]) == fields,
             "every present original report is read completely and equals its recorded full identity")
    for name in absent:
        need(prefix + name not in members, "recorded absent report remains absent in the whole original TAR")
    request = raw(contract["original_request_member"])
    failed_build_raw = raw(contract["original_failed_build_member"])
    failed_build = parse_json(failed_build_raw)
    need(identity(request) == contract["original_request"]["identity"]
         and identity(failed_build_raw) == contract["original_failed_build"]
         and failed_build["status"] == "FAIL" and len(failed_build["units"]) == 45
         and len(failed_build["processes"]) == 46
         and failed_build["processes"][-1]["name"] == "link"
         and failed_build["processes"][-1]["exit_code"] == 2
         and failed_build["processes"][-1]["stdout_bytes"] == failed_build["processes"][-1]["stderr_bytes"] == 0,
         "the entire original45-object failed build and original link refusal remain unchanged")
    need(request[:8] == b"HIACGS01" and struct.unpack_from("<3Q",request,8) == (45,25,0)
         and request[32:57] == b"coexist60028_short32_step",
         "the entire original request retains its exact original25-byte entry")
    offset, objects = 57, []
    for row in failed_build["units"]:
        name = row["name"] + ".o"
        need(name in contract["original_object_files"] and offset+8 <= len(request), "complete original object header")
        size, = struct.unpack_from("<Q",request,offset)
        offset += 8
        need(size == contract["original_object_files"][name]["bytes"] and offset+size <= len(request),
             "entire unchanged original object interval")
        observed = identity(request[offset:offset+size])
        need(observed == contract["original_object_files"][name]
             and observed == dict(bytes=row["object_bytes"],sha256=row["object_sha256"]),
             "every whole original request object equals the fixed failed producer object")
        objects.append(dict(name=name,offset=offset,identity=observed))
        offset += size
    need(offset == len(request) and len({row["name"] for row in objects}) == 45,
         "all45 complete object records consume the exact entire request through EOF")
    optional = {}
    for name in contract["optional_exact_members"]:
        if name in members:
            need(name in selected and members[name]["kind"] == "file", "present optional original member wholly selected")
            value = raw(name)
            optional[name] = dict(present=True,identity=identity(value))
            if name.endswith("/link.request.bin"):
                need(value == request, "any actual relink request equals every original input byte")
        else:
            optional[name] = dict(present=False,identity=None)
    result = dict(schema="heptatorch.explicit2492.short32-native-failure-diagnostics.v1",
        status="PASS_COMPLETE_ORIGINAL_SHORT32_FAILURE_BYTES_ONLY",
        original_run=contract["run_id"],original_job=contract["job_id"],original_head=contract["run_head"],
        original_failure_remains="failure",complete_original_job=contract["expected_job"],
        complete_original_coordinator=coordinator,complete_original_receiving=received,
        complete_original_relink_runner=runner,complete_original_custody=custody,
        complete_original_failed_build=failed_build,complete_original_request=identity(request),
        complete_original_objects=objects,complete_original_source_snapshots=snapshots,
        complete_optional_member_presence=optional,critical_raw_exports=critical,
        complete_original_run_stdout=identity(run_stdout),complete_original_run_stderr=identity(run_stderr),
        complete_original_child_stdout=identity(child_stdout),complete_original_child_stderr=identity(child_stderr),
        entire_archive_and_all_original_payloads_verified=True,original_physical_receipts_preserved=True,
        current_host_stat_equated_to_original_host=False,archive_bytes_not_executed=True,
        new_native_or_compiler_or_Torch_execution=False,qualification_promoted=False,public_qualification="HOLD")
    write_json(output/"complete-original-diagnostics.json",result)
    return dict(report=identity((output/"complete-original-diagnostics.json").read_bytes()),
        critical_raw_exports=critical,original_request=identity(request),original_failure_remains="failure",
        exact_failure_type_not_predetermined=True,new_native_or_compiler_execution=False)


def pack_selected(output, contract):
    files = []
    for path in sorted(output.rglob("*")):
        need(not path.is_symlink(), "ordinary complete preparation files")
        if path.is_file():
            relative = path.relative_to(output).as_posix()
            need(relative not in ("payload-plan.json","complete-original-short32-failure.bin"),
                 "fresh preparation payload names")
            files.append((relative,path))
    files.sort(key=lambda row: row[0])
    payload = output/contract["payload"]["member"]
    whole, total, rows = hashlib.sha256(), 0, []
    with payload.open("xb") as stream:
        for relative,path in files:
            digest, size, offset = hashlib.sha256(), 0, total
            with path.open("rb") as source:
                while block := source.read(1 << 20):
                    need(total+len(block) <= contract["payload"]["maximum_bytes"],"complete bounded preparation payload")
                    need(stream.write(block) == len(block),"whole original payload bytes copied")
                    digest.update(block);whole.update(block);size += len(block);total += len(block)
            rows.append(dict(path=relative,offset=offset,bytes=size,sha256=digest.hexdigest()))
    parts, offset = [], 0
    with payload.open("rb") as source:
        while block := source.read(contract["payload"]["part_bytes"]):
            parts.append(dict(index=len(parts),offset=offset,**identity(block)))
            offset += len(block)
        need(source.read(1) == b"","complete payload EOF")
    need(offset == total and 0 < len(parts) <= contract["payload"]["maximum_parts"],
         "all bounded original byte intervals and exact whole extent")
    plan = dict(schema="heptatorch.explicit2492.short32-native-failure-payload.v1",
        original_run=contract["run_id"],original_job=contract["job_id"],original_head=contract["run_head"],
        original_ZIP=contract["zip"],original_TAR=contract["tar"],
        original_member_count=contract["members"],part_bytes=contract["payload"]["part_bytes"],
        payload_member=contract["payload"]["member"],whole_payload=dict(bytes=total,sha256=whole.hexdigest()),
        files=rows,parts=parts,all_original_selected_bytes_retained=True,archived_code_executed=False,
        new_native_or_Torch_execution=False,original_failure_remains="failure",public_qualification="HOLD")
    write_json(output/"payload-plan.json",plan)
    plan_raw = (output/"payload-plan.json").read_bytes()
    bounded_export("payload-plan.json",plan_raw,"complete-original-short32-failure-payload-plan")
    destination = os.environ.get("GITHUB_OUTPUT")
    if destination:
        with open(destination,"a",encoding="utf-8") as stream:
            stream.write("matrix="+json.dumps({"index":[row["index"] for row in parts]},separators=(",",":"))+"\n")
            stream.write("plan_bytes="+str(len(plan_raw))+"\nplan_sha256="+identity(plan_raw)["sha256"]+"\n")
    return dict(plan=identity(plan_raw),whole_payload=plan["whole_payload"],files=len(rows),parts=len(parts))


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--zip",type=Path)
    parser.add_argument("--check-only",action="store_true")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal isolated Python and all original assertions")
    contract_path=Path(__file__).with_name("source-contract.json")
    contract_raw=contract_path.read_bytes()
    contract=parse_json(contract_raw)
    need(contract["schema"]=="heptatorch.explicit2492.short32-native-failure-recovery.contract.v1",
         "one explicit original short32 failure contract")
    source=source_proof()
    inputs=local_inputs(contract)
    output=args.output.absolute()
    need(not output.exists(),"fresh complete failure-recovery destination")
    output.mkdir(parents=True,exist_ok=False)
    (output/"source-contract.json").write_bytes(contract_raw)
    (output/"reader-source.py").write_bytes(Path(__file__).read_bytes())
    (output/"source-edits.json").write_bytes(Path(__file__).with_name("source-edits.json").read_bytes())
    write_json(output/"source-proof.json",source)
    write_json(output/"complete-source-inputs.json",inputs)
    checkout=Path(__file__).resolve().parents[2]
    for name in inputs:
        original=(checkout/normalized(name)).read_bytes()
        need(identity(original)==inputs[name]["identity"],"entire current source input retained")
        target=output/"current-source"/normalized(name)
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(original)
    if args.check_only:
        need(args.zip is None,"source-only check cannot request an archive download")
        print(json.dumps(dict(status="PASS_COMPLETE_SHORT32_FAILURE_RECEIVER_SOURCE_ONLY",
            source=source,new_native_or_Torch_execution=False,original_failure_remains="failure",
            public_qualification="HOLD"),sort_keys=True),flush=True)
        return
    need(args.zip is not None,"one explicit exact original ZIP destination")
    zip_path=args.zip.absolute()
    need(not zip_path.exists() and not zip_path.is_relative_to(output),
         "fresh ZIP cache outside the retained preparation; no5GiB TAR is materialized")
    zip_path.parent.mkdir(parents=True,exist_ok=True)
    token=os.environ.pop("GITHUB_TOKEN")
    result=dict(schema="heptatorch.explicit2492.short32-native-failure-recovery.v1",
        status="FAIL_INCOMPLETE_SHORT32_FAILURE_RECOVERY",source_proof=source,
        original_run=contract["run_id"],original_head=contract["run_head"],
        original_failure_remains="failure",new_native_or_compiler_execution=False,
        archived_code_executed=False,qualification_promoted=False,public_qualification="HOLD")
    try:
        before=official(contract,token,output,"official-before")
        result["official_before"]=before
        result["whole_ZIP"]=download(contract,token,zip_path)
        archive=complete_archive(zip_path,contract,output)
        result["whole_archive"]=archive
        write_json(output/"complete-archive-readback.json",archive)
        result["diagnostics"]=diagnostics(output,archive,contract)
        after=official(contract,token,output,"official-after")
        need(after==before,"all original complete official metadata remains identical after whole receiving")
        need(source_proof()==source and local_inputs(contract)==inputs
             and contract_path.read_bytes()==contract_raw,
             "complete source/ledger/contract unchanged after every original byte was read")
        result["official_after"]=after
        result["status"]="PASS_COMPLETE_ORIGINAL_SHORT32_FAILURE_RECOVERY_ONLY"
    except BaseException:
        result["traceback"]=traceback.format_exc()
        raise
    finally:
        del token
        write_json(output/"recovery-result.json",result)
    packet=pack_selected(output,contract)
    print(json.dumps(dict(status=result["status"],original_run=contract["run_id"],
        original_failure_remains="failure",whole_ZIP=result["whole_ZIP"],
        whole_TAR=result["whole_archive"]["archive"],complete_members=contract["members"],
        packet=packet,new_native_or_compiler_execution=False,qualification_promoted=False,
        public_qualification="HOLD"),sort_keys=True,separators=(",",":")),flush=True)


if __name__ == "__main__":
    main()
