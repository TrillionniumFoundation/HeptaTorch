#!/usr/bin/env python3
"""Recover every archived companion build diagnostic without rerunning or reclassifying the original failure."""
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
                 or path in contract["required_members"]))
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
    need(ledger["schema"] == "heptatorch.explicit2492-companion-failure.source-inverse.v1",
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


def diagnostics(output, proof, contract):
    selected = proof["complete_selected_members"]
    base = contract["companion_prefix"]
    manifest = parse_json((output / "original-manifest.json").read_bytes())
    roots = manifest["source_roots"]
    workspace, temporary = roots["workspace"], roots["runner-temp"]
    need(PurePosixPath(workspace).is_absolute() and PurePosixPath(temporary).is_absolute(),
         "complete original physical root mapping")
    def physical(name):
        path = normalized(name)
        return str(PurePosixPath(roots[path.parts[0]]).joinpath(*path.parts[1:]))
    def raw(name):
        need(name in selected, "selected whole original member: " + name)
        value = (output / "complete-members" / normalized(name)).read_bytes()
        need(identity(value) == selected[name], "complete diagnostic member readback: " + name)
        return value
    companion = parse_json(raw(base + "report.json"))
    process_root = base + "processes/short32/"
    process = parse_json(raw(process_root + "process.json"))
    stdout, stderr = raw(process_root + "stdout.bin"), raw(process_root + "stderr.bin")
    need(companion["schema"] == "heptatorch.typed-view-coexistence.short-callers-build.v1"
         and companion["status"] == "FAIL" and companion["processes"] == [process]
         and companion["companions"] == {}
         and companion["native_application_executed"] is False
         and companion["Torch_executed"] is False and companion["runtime_qualified"] is False,
         "the exact failed first separate caller stage and unchanged qualification status")
    tool_members = dict(compiler=contract["application_prefix"]
        + "toolchain/hepta-stack-budget/native/stack-module-compiler",
        linker=contract["application_prefix"] + "linker16/generator-session-linker-image16")
    for name, member in tool_members.items():
        need(companion[name] == physical(member)
             == contract["actual_original_native_readback"]["selected_native_binaries"][member]["original_path"],
             "both actual whole original tool paths agree with the complete native archive receipt")
    expected = [process["argv"][0], "-I", "-S", "-B",
        workspace + "/tools/current_runtime/typed_view_coexistence_v1/short_portable.py",
        "--short-capacity", "32", "--manifest", physical(base + "short32/source/manifest.json"),
        "--source-root", physical(base + "short32/source"),
        "--compiler", companion["compiler"], "--linker", companion["linker"],
        "--output", physical(base + "short32/cold")]
    need(PurePosixPath(process["argv"][0]).is_absolute()
         and process["argv"] == expected and process["cwd"] == workspace
         and process["label"] == "short32" and process["timeout_seconds"] == 7200
         and process["started"] is True and process["stdout_EOF"] is process["stderr_EOF"] is True
         and process["stdout"] == identity(stdout) and process["stderr"] == identity(stderr),
         "the actual complete outer child argv, deadline, both streams, and original EOF receipts")
    need(process.get("exit_code") != 0 or process.get("timed_out") is True or stderr,
         "the original failed stage has an actual recorded failure condition")
    actual_production_reports = {}
    for side in ("parent", "candidate"):
        side_prefix = contract["application_prefix"] + side + "/"
        side_report = parse_json(raw(side_prefix + "candidate.json"))
        expected_side = contract["production_sources"][side]
        need(side_report["status"] == "PASS_COMPLETE_EXPLICIT2492_SIDE_TWO_COLD_BUILDS_ONLY"
             and side_report["side"] == side and side_report["source"] == expected_side
             and side_report["native_runtime_executed"] is False
             and side_report["runtime_qualified"] is False,
             "both original complete production sides retain their build-only outcomes")
        actual_colds = {}
        for cold in ("cold-a","cold-b"):
            build = parse_json(raw(side_prefix + cold + "/build.json"))
            image_member = side_prefix + cold + "/heptatorch"
            image = contract["actual_original_native_readback"]["selected_native_binaries"][image_member]
            need(build["status"] == "PASS_NATIVE_BUILD_ONLY"
                 and build["source_sha256"] == expected_side["sha256"]
                 and dict(bytes=build["native_bytes"],sha256=build["native_sha256"]) == image["archived"]
                 and build["result_executable_executed"] is False
                 and build["runtime_qualified"] is False,
                 "four actual complete production builds bind the original whole archive image receipt")
            actual_colds[cold] = dict(report=selected[side_prefix+cold+"/build.json"],
                native=image["archived"], complete_stack=build["stack"], complete_limits=build["limits"],
                actual_processes=build["processes"], complete_units=build["units"])
        actual_production_reports[side] = dict(report=selected[side_prefix+"candidate.json"],
            source=expected_side, actual_colds=actual_colds)
    exported = {}
    for path in contract["required_members"]:
        if path.endswith(".json"):
            exported[path] = export_file(output, proof, path, "complete-original-companion-and-production-report")
    for path in sorted(selected):
        if path.startswith(base) and (path.endswith("/stdout.bin") or path.endswith("/stderr.bin")
                                     or path.endswith(".stderr")):
            exported[path] = export_file(output, proof, path, "complete-original-child-diagnostic-stream")
    build_path = base + "short32/cold/build.json"
    actual_build = None
    present = build_path in selected
    if present:
        build_raw = raw(build_path)
        actual_build = parse_json(build_raw)
        exported[build_path] = export_file(output, proof, build_path, "complete-original-inner-build-report")
        for row in actual_build["processes"]:
            name = row["name"]
            need(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",name) is not None,
                 "original compiler or linker process label")
            diagnostic = base + "short32/cold/" + name + ".stderr"
            if diagnostic in selected:
                value = raw(diagnostic)
                if "stderr_bytes" in row:
                    need(identity(value) == dict(bytes=row["stderr_bytes"],sha256=row["stderr_sha256"]),
                         "each whole actual native tool stderr matches its original receipt")
            source = base + "short32/cold/" + (name+".hepta" if name != "link" else "link.request.bin")
            if source in selected and "input_bytes" in row:
                need(identity(raw(source)) == dict(bytes=row["input_bytes"],sha256=row["input_sha256"]),
                     "each whole actual native tool input matches its original receipt")
            result_path = base + "short32/cold/" + (name+".o" if name != "link" else "link.stdout")
            if result_path in selected and "stdout_bytes" in row:
                need(identity(raw(result_path)) == dict(bytes=row["stdout_bytes"],sha256=row["stdout_sha256"]),
                     "each complete actual native tool stdout matches its original receipt")
            if row.get("exit_code") not in (None, 0) or row.get("timed_out") or row.get("stderr_bytes",0):
                for name_path in (source,result_path):
                    if name_path in selected:
                        exported[name_path] = export_file(output,proof,name_path,
                            "complete-actual-failed-native-tool-input-or-output")
    for path in sorted(contract["source_pins"]):
        need(identity(raw(path)) == contract["source_pins"][path],
             "every independently fetched original source snapshot remains whole")
    result = dict(schema="heptatorch.explicit2492-companion.actual-failure-diagnostics.v1",
        status="PASS_COMPLETE_ORIGINAL_FAILED_CHILD_DIAGNOSTICS_ONLY",
        original_outer_process=process, original_companion_report=companion,
        actual_inner_build_report_present=present, actual_inner_build_report=actual_build,
        actual_production_reports=actual_production_reports,
        complete_failed_child_stdout=identity(stdout),complete_failed_child_stderr=identity(stderr),
        every_selected_companion_file_retained=True,
        selected_companion_files=sum(path.startswith(base) for path in selected),
        lossless_exported_members=exported,
        original_failure_unchanged=True,native_application_executed=False,
        archived_code_executed=False,new_native_or_compiler_execution=False,
        qualification_promoted=False,public_qualification="HOLD")
    write_json(output/"complete-child-diagnostics.json",result)
    raw_result=(output/"complete-child-diagnostics.json").read_bytes()
    for record in binary_chunks("complete-child-diagnostics.json",raw_result,
                                "complete-recovery-diagnostic-report"):
        print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
    return dict(report=identity(raw_result),original_outer_process=process,
        actual_inner_build_report_present=present,
        actual_inner_build_status=None if actual_build is None else actual_build.get("status"),
        all_companion_files_retained=True,lossless_exported_members=exported,
        original_failure_unchanged=True,new_native_or_compiler_execution=False)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--zip", type=Path, required=True)
    args = parser.parse_args()
    contract_path = Path(__file__).with_name("source-contract.json")
    contract_raw = contract_path.read_bytes()
    contract = parse_json(contract_raw)
    source = source_proof()
    output, zip_path = args.output.absolute(), args.zip.absolute()
    need(not output.exists() and not zip_path.exists(), "fresh diagnostic destinations")
    output.mkdir(parents=True)
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    (output / "source-contract.json").write_bytes(contract_raw)
    (output / "reader-source.py").write_bytes(Path(__file__).read_bytes())
    (output / "source-edits.json").write_bytes(Path(__file__).with_name("source-edits.json").read_bytes())
    write_json(output / "source-proof.json", source)
    token = os.environ.pop("GITHUB_TOKEN")
    run = api_json(contract, "/actions/runs/" + str(contract["run_id"]), token,
                   output / "official-original-run.json")
    artifact = api_json(contract, "/actions/artifacts/" + str(contract["artifact_id"]), token,
                        output / "official-original-artifact.json")
    jobs = api_json(contract, "/actions/runs/" + str(contract["run_id"]) + "/jobs?per_page=100", token,
                    output / "official-original-jobs.json")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1
         and jobs["jobs"][0]["id"] == contract["job_id"]
         and jobs["jobs"][0]["conclusion"] == "failure"
         and [(step["number"],step["name"]) for step in jobs["jobs"][0]["steps"]
              if step["conclusion"] == "failure"] == [tuple(contract["failed_step"])],
         "the exact complete failed job and original failing step remain unchanged")
    need(run["id"] == contract["run_id"] and run["head_sha"] == contract["run_head"]
         and run["path"] == contract["workflow_path"]
         and run["status"] == "completed" and run["conclusion"] == "failure",
         "the exact actual failed companion run remains failed")
    need(artifact["id"] == contract["artifact_id"] and not artifact["expired"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["workflow_run"]["id"] == contract["run_id"]
         and artifact["workflow_run"]["head_sha"] == contract["run_head"],
         "official metadata binds the complete fixed original ZIP")
    zip_proof = download(contract, token, zip_path)
    del token
    archive_proof = complete_archive(zip_path, contract, output)
    write_json(output / "complete-archive-readback.json", archive_proof)
    observed = diagnostics(output, archive_proof, contract)
    result = dict(status="PASS_COMPLETE_FAILED_EXPLICIT2492_COMPANION_EVIDENCE_RECOVERY",
        qualification="failed-run-diagnostics-only", original_run=contract["run_id"],
        original_run_remains="failure",original_head=contract["run_head"],
        artifact_id=contract["artifact_id"],zip=zip_proof,archive=archive_proof,
        complete_actual_child_diagnostics=observed,source_proof=source,
        archived_code_executed=False,new_native_or_compiler_execution=False,
        original_boundary_suite_executed=False,qualification_promoted=False,
        public_qualification="HOLD")
    write_json(output / "recovery-result.json",result)
    raw_result=(output/"recovery-result.json").read_bytes()
    for record in binary_chunks("recovery-result.json",raw_result,"complete-final-recovery-report"):
        print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
    print(json.dumps(dict(status=result["status"],original_run=contract["run_id"],
        original_run_remains="failure",complete_members=archive_proof["members"],
        selected_files=archive_proof["selected_files"],
        whole_zip=zip_proof,whole_tar=archive_proof["archive"],
        recovery_result=identity(raw_result),public_qualification="HOLD"),
        sort_keys=True,separators=(",",":")),flush=True)


if __name__ == "__main__":
    main()
