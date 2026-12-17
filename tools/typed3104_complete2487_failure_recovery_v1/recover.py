#!/usr/bin/env python3
"""Recover every saved byte of the first complete2487 typed3104 session and its actual view0 failure without executing archived code."""
import argparse
import base64
from collections import Counter
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import struct
import tarfile
import zlib
import urllib.error
import urllib.parse
import urllib.request
import zipfile


def need(ok, reason):
    if not ok:
        raise AssertionError("typed3104 failed-session evidence recovery: " + reason)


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
        "User-Agent": "HeptaTorch-typed3104-failure-evidence-recovery"})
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
         and set(manifest["source_roots"]) == {"runner-temp", "workspace"},
         "complete original archive manifest and both original roots")
    need(manifest["archive"]["path"] == "native-evidence.tar"
         and manifest["archive"]["sha256"] == contract["tar_sha256"]
         and type(manifest["archive"]["size"]) is int
         and 0 < manifest["archive"]["size"] <= contract["maximum_tar_bytes"]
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
             "whole source or artifact snapshot matches its complete fixed identity: " + path)
    need(set(contract["source_roots"]) == {"runner-temp", "workspace"},
         "both exact original failed-run archive roots")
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


def observed_session_roots(members, contract):
    prefix = contract["native_prefix"]
    normalized(prefix)
    pattern = re.compile(re.escape(prefix) + r"/batch-([0-9]{4})$")
    sessions = [(int(match.group(1)), path) for path, row in members.items()
                if row["kind"] == "directory" and (match := pattern.fullmatch(path))]
    need(len({number for number, path in sessions}) == len(sessions), "unique actual session indices")
    wanted = contract["failed_session"]
    need(contract["failed_case_index"] == 12 and contract["original_session_cases"] == 16
         and wanted == prefix + "/batch-0000" and (0, wanted) in sessions,
         "the entire fixed first original sixteen-case session is present")
    return [wanted]


def selected_paths(members, contract):
    """Select whole fixed subtrees and both last session directories from the entire original manifest."""
    wanted = set(contract["required_files"]) | set(contract["source_pins"])
    for prefix in contract["complete_prefixes"] + observed_session_roots(members, contract):
        normalized(prefix)
        need(prefix in members and members[prefix]["kind"] == "directory",
             "entire requested original directory exists: " + prefix)
        selected = {path for path in members if path == prefix or path.startswith(prefix + "/")}
        need(any(members[path]["kind"] == "file" for path in selected),
             "requested original directory contains its complete files: " + prefix)
        wanted.update(selected)
    allowed_absent = contract["potentially_absent_after_native_process_termination"]
    need(allowed_absent == [contract["native_report"]]
         and contract["native_report"] in contract["required_files"]
         and contract["native_report"] not in contract["source_pins"],
         "only the native process's own terminal report can be absent from this failed-run diagnostic")
    missing = sorted(wanted - set(members))
    need(set(missing) <= set(allowed_absent),
         "every fixed source and other explicitly required original path exists; missing=" +
         json.dumps(missing, separators=(",", ":")))
    return [path for path in members if path in wanted]


def complete_native_member_readback(contract, output, members, manifest_raw, sums, raw):
    """Read the actual fourth ZIP member; never execute its retained producer."""
    (output / "original-native-member-readback.json").write_bytes(raw)
    report = parse_json(raw)
    fixed = dict(schema="heptatorch.nested-options-logical.archive-readback.v1",
        status="PASS_COMPLETE_SEQUENTIAL_ARCHIVE_READBACK", qualification="transport-only",
        all_declared_member_payloads_and_modes_verified=True,
        selected_native_original_bytes_hashes_modes_and_extents_equal=True,
        single_sequential_archive_readback_pass=True, files_extracted=False,
        archived_producer_code_executed=False, compiler_executed=False,
        native_executed=False, actual_Torch_executed=False,
        earlier_failure_conclusions_changed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    observation = contract["native_member_readback_observation"]
    extra = {"archive", "manifest", "checksums", "complete_members",
             "complete_file_payload_identities", "selected_native_binaries", "missing_selected_native_paths"}
    need(set(report) == set(fixed) | extra
         and all(report[key] == value for key, value in fixed.items())
         and set(observation) == {"status", "archive", "complete_members",
                                  "selected_native_binaries", "missing_selected_native_paths"}
         and all(report[key] == value for key, value in observation.items()),
         "every complete original fourth-member field and its actual official stdout observation")
    need(report["manifest"] == identity(manifest_raw) and report["checksums"] == identity(sums)
         and report["archive"] == dict(bytes=contract["maximum_tar_bytes"], sha256=contract["tar_sha256"])
         and report["complete_members"] == len(members)
         and report["complete_file_payload_identities"] == sum(row["kind"] == "file" for row in members.values())
         and not report["missing_selected_native_paths"] and len(report["selected_native_binaries"]) == 6,
         "the whole actual manifest checksum list TAR extent and all six selected native files")
    for path, fact in report["selected_native_binaries"].items():
        row = members[path]
        need(row["kind"] == "file" and "hardlink_to" not in row
             and fact["archived"] == fact["original"] ==
                 dict(bytes=row["size"], sha256=row["sha256"])
             and fact["mode"] == int(row["mode"], 8)
             and fact["every_byte_equal"] is True and fact["original_EOF"] is True
             and fact["original_physical_state_unchanged"] is True,
             "each complete selected native identity and mode joins the actual full TAR manifest")
    return dict(member="native-member-readback.json", identity=identity(raw),
                actual_original_observation_rejoined=True, complete_selected_native_files=6,
                retained_report_executed=False, runtime_qualification=False)


def complete_archive(zip_path, contract, output):
    with zipfile.ZipFile(zip_path, "r") as archive:
        infos = archive.infolist()
        wanted = {"native-evidence.tar", "manifest.json", "SHA256SUMS", "native-member-readback.json"}
        inventory = [dict(name=info.filename, bytes=info.file_size, compressed_bytes=info.compress_size,
                          CRC=info.CRC, flags=info.flag_bits, compression=info.compress_type)
                     for info in infos]
        write_json(output / "original-ZIP-central-directory.json", inventory)
        need(len(infos) == 4 and {info.filename for info in infos} == wanted
             and all(info.orig_filename == info.filename and not info.is_dir()
                     and not (info.flag_bits & 1) for info in infos),
             "the four exact complete original ZIP members, without duplicates or encrypted names")
        need(archive.getinfo("manifest.json").file_size <= 256 << 20
             and archive.getinfo("SHA256SUMS").file_size <= 1024
             and archive.getinfo("native-member-readback.json").file_size <= 1 << 20,
             "whole bounded original metadata and actual native readback members")
        manifest_raw, sums = archive.read("manifest.json"), archive.read("SHA256SUMS")
        manifest = parse_json(manifest_raw)
        members = member_table(manifest, contract)
        need(sums == (contract["tar_sha256"] + "  native-evidence.tar\n"
                      + hashlib.sha256(manifest_raw).hexdigest() + "  manifest.json\n").encode("ascii"),
             "both original exact checksum lines")
        presence = [dict(path=path, present_in_complete_original_manifest=path in members,
            original_member=members.get(path),
            potentially_absent_after_native_process_termination=
                path in contract["potentially_absent_after_native_process_termination"])
            for path in contract["required_files"]]
        (output / "original-manifest.json").write_bytes(manifest_raw)
        (output / "original-SHA256SUMS").write_bytes(sums)
        write_json(output / "expected-original-file-presence.json", presence)
        print(json.dumps(dict(status="ACTUAL_EXPECTED_ORIGINAL_FILE_MANIFEST_PRESENCE",
            qualification="manifest-observation-before-whole-TAR-readback",
            original_manifest=identity(manifest_raw), expected_files=presence),
            sort_keys=True, separators=(",", ":")), flush=True)
        selected = selected_paths(members, contract)
        native_readback = complete_native_member_readback(contract, output, members, manifest_raw, sums,
                                                         archive.read("native-member-readback.json"))
        need(archive.getinfo("native-evidence.tar").file_size == manifest["archive"]["size"],
             "ZIP records the entire original TAR extent")
        destinations = {}
        for path in selected:
            row = members[path]
            destination = output / "original-members" / Path(path)
            if row["kind"] == "directory":
                destination.mkdir(parents=True, exist_ok=True)
            elif row["kind"] == "file":
                destinations[path] = destination
            # Symbolic links remain complete manifest records and are never created or followed.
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
        need(set(visited) == set(by_terminal), "every requested entire regular payload was read")
    for path, destination in destinations.items():
        need(file_identity(destination) == dict(bytes=members[path]["size"], sha256=members[path]["sha256"]),
             "every independently materialized selected file rehashed in full: " + path)
    selected_rows = [members[path] for path in selected]
    write_json(output / "selected-original-member-manifest.json", selected_rows)
    proof = dict(archive=whole, members=len(members), selected_members=len(selected),
        selected_regular_files=len(destinations), complete_prefixes=contract["complete_prefixes"],
        fixed_source_pins=len(contract["source_pins"]), native_member_readback=native_readback,
        expected_original_file_presence=presence,
        missing_expected_original_files=[row["path"] for row in presence
                                         if not row["present_in_complete_original_manifest"]],
        all_regular_members_read_through_eof=True, all_links_checked_without_following=True,
        zip_crc_and_whole_tar_through_eof=True, manifest=identity(manifest_raw), checksums=identity(sums))
    return proof, members, selected


def file_identity(path):
    digest, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        while block := stream.read(1 << 20):
            digest.update(block)
            size += len(block)
    return dict(bytes=size, sha256=digest.hexdigest())


def original_file(output, member):
    normalized(member)
    return output / "original-members" / Path(member)


def text_chunks(member, raw, role):
    """Lossless complete text records; the text is never compiled or imported."""
    text = raw.decode("utf-8")
    complete, offset, result = identity(raw), 0, []
    for index, at in enumerate(range(0, len(text), 8192)):
        piece = text[at:at + 8192]
        encoded = piece.encode("utf-8")
        result.append(dict(status="COMPLETE_ORIGINAL_TEXT_CHUNK", role=role,
            original_member=member, complete_identity=complete, chunk_index=index,
            byte_offset=offset, chunk_identity=identity(encoded), raw_text=piece))
        offset += len(encoded)
    need(offset == len(raw), "every complete text byte accounted for")
    return result


def head_record(member, head, complete, role):
    """Unsigned and signed integer spellings are observations of bytes, not Owner validation."""
    need(len(head) == min(256, complete["bytes"]), "entire available first 256 bytes")
    words = []
    for offset in range(0, len(head) - len(head) % 8, 8):
        value = struct.unpack_from("<Q", head, offset)[0]
        signed = value if value < (1 << 63) else value - (1 << 64)
        words.append(dict(byte_offset=offset, little_endian_hex=head[offset:offset+8].hex(),
                          unsigned_decimal=str(value), signed_decimal=str(signed)))
    return dict(status="ORIGINAL_BINARY_HEADER_OBSERVATION", role=role,
        original_member=member, complete_identity=complete, header_bytes=len(head),
        header_hex=head.hex(), u64_little_endian=words,
        trailing_header_bytes_hex=head[len(words)*8:].hex(),
        original_Owner_predicate_executed=False)


def frames(member, raw, magic):
    result, offset = [], 0
    while offset < len(raw):
        need(offset + 16 <= len(raw), "complete original physical frame header")
        observed, size = struct.unpack_from("<8sQ", raw, offset)
        need(observed == magic and size <= 1 << 20 and offset + 16 + size <= len(raw),
             "complete original physical frame magic and extent")
        complete = raw[offset:offset + 16 + size]
        body = complete[16:]
        result.append(dict(status="COMPLETE_ORIGINAL_PHYSICAL_FRAME", original_member=member,
            index=len(result), byte_offset=offset, complete_identity=identity(complete),
            frame_hex=complete.hex(), body_identity=identity(body),
            body_head=head_record(member, body[:256], identity(body), "original-frame-body")))
        offset += len(complete)
    need(offset == len(raw), "every byte of the original frame stream accounted for")
    return result


def complete_json_lines(path):
    count, seen = 0, set()
    with path.open("rb") as stream:
        for raw in stream:
            need(raw.endswith(b"\n") and raw.strip(), "complete nonempty original JSONL record")
            row = parse_json(raw)
            yield count, raw, row
            count += 1


def read_cas(output, session, witness, members):
    digest, length = witness["sha256"], witness["length"]
    need(re.fullmatch(r"[0-9a-f]{64}", digest) and type(length) is int and 0 <= length <= 128 << 20,
         "bounded complete original Owner identity")
    manifest_member = session + "/owner-cas/owners/" + digest + ".json"
    need(manifest_member in members, "actual Owner CAS manifest exists")
    manifest_raw = original_file(output, manifest_member).read_bytes()
    row = parse_json(manifest_raw)
    need(set(row) == {"schema", "bytes", "sha256", "block_bytes", "blocks"}
         and row["schema"] == "heptatorch.whole-owner-cas.v1" and row["sha256"] == digest
         and row["bytes"] == length and row["block_bytes"] == 65536
         and len(row["blocks"]) == (length + 65535) // 65536, "complete original block manifest")
    chunks, blocks = [], []
    for number, key in enumerate(row["blocks"]):
        need(re.fullmatch(r"[0-9a-f]{64}", key) is not None, "one complete original block key")
        member = session + "/owner-cas/blocks/" + key + ".gz"
        need(member in members, "every referenced actual block is retained")
        compressed = original_file(output, member).read_bytes()
        decoder = zlib.decompressobj(31)
        raw = decoder.decompress(compressed, 65537)
        need(len(raw) <= 65536 and not decoder.unused_data and not decoder.unconsumed_tail
             and decoder.eof, "one complete bounded original gzip block without trailing data")
        tail = decoder.flush()
        need(not tail, "decoded block already ends at complete EOF")
        expected = min(65536, length - number * 65536)
        need(identity(raw) == dict(bytes=expected, sha256=key), "all actual decoded block bytes")
        chunks.append(raw)
        blocks.append(dict(original_member=member, compressed=identity(compressed), decoded=identity(raw)))
    raw = b"".join(chunks)
    need(identity(raw) == dict(bytes=length, sha256=digest), "whole original Owner reconstructed exactly")
    destination = output / "decoded-original-owners" / (digest + ".bin")
    destination.parent.mkdir(exist_ok=True)
    if destination.exists():
        need(destination.read_bytes() == raw, "same complete repeated original Owner")
    else:
        destination.write_bytes(raw)
    need(file_identity(destination) == identity(raw), "complete independently rehashed decoded Owner")
    return raw, dict(original_witness=witness, original_manifest=manifest_member,
        manifest_identity=identity(manifest_raw), decoded_identity=identity(raw), blocks=blocks,
        whole_source_and_block_bytes_retained=True, original_Owner_predicate_executed=False)


def stream_cas(output, session, witness, members, retain):
    """Verify each whole Owner with at most one decoded CAS block; retain only explicitly selected Owners."""
    digest, length = witness["sha256"], witness["length"]
    need(re.fullmatch(r"[0-9a-f]{64}", digest) and type(length) is int and 0 <= length <= 128 << 20,
         "bounded complete original Owner identity")
    manifest_member = session + "/owner-cas/owners/" + digest + ".json"
    need(manifest_member in members, "actual Owner CAS manifest exists")
    manifest_raw = original_file(output, manifest_member).read_bytes()
    row = parse_json(manifest_raw)
    need(set(row) == {"schema", "bytes", "sha256", "block_bytes", "blocks"}
         and row["schema"] == "heptatorch.whole-owner-cas.v1" and row["sha256"] == digest
         and row["bytes"] == length and row["block_bytes"] == 65536
         and len(row["blocks"]) == (length + 65535) // 65536, "complete original block manifest")
    need(type(retain) is bool, "one explicit complete Owner retention decision")
    destination = output / "decoded-original-owners" / (digest + ".bin")
    destination.parent.mkdir(exist_ok=True)
    need(retain or not destination.exists(), "only the exact failed-case and original last-witness Owners are materialized")
    existing = destination.open("rb") if retain and destination.exists() else None
    sink = destination.open("xb") if retain and existing is None else None
    complete_digest, complete_bytes, header, selected_word, blocks = hashlib.sha256(), 0, bytearray(), b"", []
    try:
        for number, key in enumerate(row["blocks"]):
            need(re.fullmatch(r"[0-9a-f]{64}", key) is not None, "one complete original block key")
            member = session + "/owner-cas/blocks/" + key + ".gz"
            need(member in members, "every referenced actual block is retained")
            compressed = original_file(output, member).read_bytes()
            decoder = zlib.decompressobj(31)
            raw = decoder.decompress(compressed, 65537)
            need(len(raw) <= 65536 and not decoder.unused_data and not decoder.unconsumed_tail
                 and decoder.eof, "one complete bounded original gzip block without trailing data")
            tail = decoder.flush()
            need(not tail, "decoded block already ends at complete EOF")
            expected = min(65536, length - number * 65536)
            need(identity(raw) == dict(bytes=expected, sha256=key), "all actual decoded block bytes")
            if complete_bytes < 256:
                header.extend(raw[:256 - complete_bytes])
            if complete_bytes <= 4088 and complete_bytes + len(raw) >= 4096:
                selected_word = raw[4088 - complete_bytes:4096 - complete_bytes]
            complete_digest.update(raw)
            complete_bytes += len(raw)
            if existing is not None:
                need(existing.read(len(raw)) == raw, "same complete repeated original Owner block bytes")
            if sink is not None:
                sink.write(raw)
            blocks.append(dict(original_member=member, compressed=identity(compressed), decoded=identity(raw)))
        if existing is not None:
            need(existing.read(1) == b"", "the complete repeated original Owner ends at exact EOF")
    finally:
        if existing is not None:
            existing.close()
        if sink is not None:
            sink.close()
    complete = dict(bytes=complete_bytes, sha256=complete_digest.hexdigest())
    need(complete == dict(bytes=length, sha256=digest), "whole original Owner reconstructed exactly")
    need(len(header) == min(256, length) and len(selected_word) == (8 if length >= 4096 else 0),
         "every complete selected header and offset4088 byte is observed from the original block stream")
    if retain:
        need(file_identity(destination) == complete, "complete independently rehashed retained decoded Owner")
    proof = dict(original_witness=witness, original_manifest=manifest_member,
        manifest_identity=identity(manifest_raw), decoded_identity=complete, blocks=blocks,
        whole_source_and_block_bytes_retained=True, original_Owner_predicate_executed=False,
        complete_Owner_verified_streamingly=True, maximum_decoded_block_bytes=65536,
        decoded_whole_Owner_retained=retain,
        retained_whole_Owner=(str(destination.relative_to(output)) if retain else None))
    observed = dict(complete_identity=complete, header_hex=bytes(header).hex(),
                    offset4088_hex=selected_word.hex(), decoded_whole_Owner_retained=retain)
    return observed, proof


def complete_file_equality(left, right):
    """Compare both entire retained payloads through EOF without storing either whole Owner in RAM."""
    equal, sizes = True, [0, 0]
    digests = [hashlib.sha256(), hashlib.sha256()]
    with left.open("rb") as a, right.open("rb") as b:
        while True:
            x, y = a.read(1 << 20), b.read(1 << 20)
            if not x and not y:
                break
            equal = equal and x == y
            for index, raw in enumerate((x, y)):
                sizes[index] += len(raw)
                digests[index].update(raw)
    return dict(every_byte_equal=equal, both_complete_EOF=True,
        left=dict(bytes=sizes[0], sha256=digests[0].hexdigest()),
        right=dict(bytes=sizes[1], sha256=digests[1].hexdigest()))


def complete_reference(contract, output, members):
    root = contract["reference_prefix"] + "/observed"
    population_member, observation_member = root + "/population.json", root + "/cases.jsonl.gz"
    recipes = parse_json(original_file(output, population_member).read_bytes())
    need(isinstance(recipes, list) and len(recipes) == 3104
         and len({row["id"] for row in recipes}) == 3104, "all complete saved input recipes")
    need(recipes[contract["failed_case_index"]]["id"] == contract["failed_case"]
         and contract["reference_case_indices"] == list(range(contract["original_session_cases"])),
         "the complete first sixteen original recipes include the exact actual failed case")
    selected = {recipes[index]["id"] for index in contract["reference_case_indices"]}
    decoder, pending = zlib.decompressobj(31), b""
    decoded_digest, decoded_bytes, count = hashlib.sha256(), 0, 0
    picked = []
    def consume(raw):
        nonlocal pending, decoded_bytes, count
        decoded_bytes += len(raw)
        need(decoded_bytes <= 8 * (1 << 30), "complete raw reference stays within the fixed eight-GiB diagnostic byte bound")
        decoded_digest.update(raw)
        pending += raw
        while b"\n" in pending:
            line, pending = pending.split(b"\n", 1)
            need(line and count < len(recipes), "all original nonempty reference rows in order")
            row = parse_json(line)
            need(row["id"] == recipes[count]["id"], "complete actual reference ID and saved recipe order")
            if row["id"] in selected:
                picked.append(dict(index=count, id=row["id"], original_line_identity=identity(line + b"\n"),
                                   original_line=(line + b"\n").decode(), recipe=recipes[count]))
            count += 1
    path = original_file(output, observation_member)
    with path.open("rb") as stream:
        while block := stream.read(1 << 20):
            value = block
            while value:
                raw = decoder.decompress(value, 1 << 20)
                value = decoder.unconsumed_tail
                need(not decoder.unused_data, "one complete original reference gzip member")
                consume(raw)
    consume(decoder.flush())
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
         and not pending and count == len(recipes), "complete original3104 reference rows through gzip/JSONL EOF")
    need(sum(row["id"] == contract["failed_case"] for row in picked) == 1, "actual saved failed-case reference")
    records = []
    for item in picked:
        records.extend(text_chunks(observation_member + "#line-" + str(item["index"] + 1),
                                   item["original_line"].encode(), "complete-original-observed-row"))
        records.append(dict(status="COMPLETE_ORIGINAL_FAILED_CASE_RECIPE_AND_REFERENCE",
            original_member=observation_member, index=item["index"], id=item["id"],
            recipe=item["recipe"], original_line_identity=item["original_line_identity"],
            actual_reference_reexecuted=False, original_numeric_predicates_reexecuted=False))
    return dict(complete_saved_recipes=3104, complete_observed_rows=count,
        compressed=file_identity(path), decoded=dict(bytes=decoded_bytes, sha256=decoded_digest.hexdigest()),
        complete_gzip_EOF=True, selected_row_ids=[item["id"] for item in picked],
        saved_original_report=parse_json(original_file(output, root + "/report.json").read_bytes()),
        actual_reference_reexecuted=False), records


def complete_session(contract, output, members):
    """Join every saved first-session byte; integer fields below are observations, not runtime execution."""
    session = contract["failed_session"]
    metadata_member, witness_member = session + "/frames.jsonl", session + "/owner-witnesses.jsonl"
    metadata = [row for _, _, row in complete_json_lines(original_file(output, metadata_member))]
    witnesses = [row for _, _, row in complete_json_lines(original_file(output, witness_member))]
    streams = {}
    for name, magic in (("requests", b"HTOWNR01"), ("responses", b"HTOWNS01")):
        member = session + "/transport/" + name + ".frames.bin"
        raw = original_file(output, member).read_bytes()
        streams[name] = frames(member, raw, magic)
    need(len(metadata) == len(streams["requests"]) == len(streams["responses"]) > 0,
         "all full frame records and both original physical streams have exactly the same census")
    failures, records = [], []
    for index, (row, request, response) in enumerate(zip(metadata, streams["requests"], streams["responses"])):
        need(row["frame"] == index + 1 and row["request_sha256"] == request["body_identity"]["sha256"]
             and row["response_sha256"] == response["body_identity"]["sha256"],
             "every metadata row matches the complete original request and response bytes")
        request_raw, response_raw = bytes.fromhex(request["frame_hex"])[16:], bytes.fromhex(response["frame_hex"])[16:]
        need(len(request_raw) >= 32 and len(response_raw) >= 32, "complete original packet headers")
        request_magic, commands, extent, reserved = struct.unpack_from("<8s3Q", request_raw)
        need(request_magic == b"HTORCH03" and extent == len(request_raw) and reserved == 0
             and 32 + 64 * commands <= len(request_raw), "entire original request extent and complete command table")
        command_words = [list(struct.unpack_from("<8Q", request_raw, 32 + 64 * command))
                         for command in range(commands)]
        response_magic, version, count, status = struct.unpack_from("<8s3Q", response_raw)
        need(response_magic == b"HTORSP03" and version == 3 and status == row["actual_status"],
             "actual response status agrees with the complete saved frame record")
        replies, at = [], 32
        if status:
            need(count == 0 and len(response_raw) == 32,
                 "the complete actual refused frame has no partial published reply bytes")
        else:
            need(count == commands, "complete original successful response count equals its actual request")
            for number in range(count):
                need(at + 32 <= len(response_raw), "complete original result record header")
                opcode, error, value, size = struct.unpack_from("<4Q", response_raw, at)
                at += 32
                need(error == 0 and at + size <= len(response_raw), "whole original result payload extent")
                payload = response_raw[at:at + size]
                replies.append(dict(index=number, opcode=str(opcode), error=str(error),
                                    value=str(value), payload_identity=identity(payload)))
                at += size
            need(at == len(response_raw), "every original result byte reaches the exact physical EOF")
        if row["expected_status"] != row["actual_status"]:
            failures.append((index, row))
        records.append(dict(status="COMPLETE_ORIGINAL_SESSION_FRAME_METADATA",
                            original_member=metadata_member, original=row))
        records.append(dict(status="COMPLETE_ORIGINAL_SESSION_PACKET_WORDS",
            original_frame=row["frame"], original_label=row["label"],
            actual_request_commands=[[str(word) for word in command] for command in command_words],
            request_data_identity=identity(request_raw[32 + 64 * commands:]),
            complete_request_identity=identity(request_raw), complete_response_identity=identity(response_raw),
            actual_response_status=str(status), actual_response_count=count, actual_replies=replies,
            runtime_or_archived_parser_executed=False))
    need(len(failures) == 1 and failures[0][1]["label"] == contract["failed_case"] + ":create-view0"
         and failures[0][1]["expected_status"] == 0 and failures[0][1]["actual_status"] == 7,
         "the exact original observed view0 status mismatch, without changing its expected value")
    failed_index, failed = failures[0]
    for name, stream in streams.items():
        records.extend(stream)
    decoded, owner_proofs = {}, {}
    need(witnesses, "complete first-session Owner witnesses include the saved failed case")
    for witness in witnesses:
        need(type(witness["frame"]) is int and 0 <= witness["frame"] <= len(metadata)
             and type(witness["label"]) is str and type(witness["pointer"]) is int
             and type(witness["pid"]) is int, "each whole original saved Owner witness")
    failed_case_witnesses = [witness for witness in witnesses
                            if witness["label"].startswith(contract["failed_case"] + ":")]
    retained_digests = {witness["sha256"] for witness in failed_case_witnesses} | {witnesses[-1]["sha256"]}
    for witness_index, witness in enumerate(witnesses):
        digest = witness["sha256"]
        if digest not in decoded:
            observed, proof = stream_cas(output, session, witness, members, digest in retained_digests)
            decoded[digest], owner_proofs[digest] = observed, proof
            records.append(dict(status="COMPLETE_ORIGINAL_SESSION_OWNER_CUSTODY", **proof))
        observed = decoded[digest]
        need(observed["complete_identity"] == dict(bytes=witness["length"], sha256=digest),
             "every repeated whole Owner witness has the same actual length and complete identity")
        slot, header = bytes.fromhex(observed["offset4088_hex"]), bytes.fromhex(observed["header_hex"])
        records.append(dict(status="COMPLETE_ORIGINAL_SESSION_OWNER_HEADER",
            original_member=witness_member, original_index=witness_index, original_witness=witness,
            whole_decoded_identity=observed["complete_identity"],
            header=head_record(witness_member + "#row-" + str(witness_index + 1), header,
                               observed["complete_identity"], "actual-saved-whole-Owner"),
            raw_byte_offset=4088, raw_available_bytes=len(slot), raw_bytes_hex=slot.hex(),
            unsigned_little_endian_decimal=str(struct.unpack("<Q", slot)[0]) if slot else None,
            source_named_field_interpreted=False, original_Owner_predicate_executed=False))
    preceding = [row for row in failed_case_witnesses if row["frame"] < failed["frame"]]
    need(preceding, "at least one complete actual saved pre-failure Owner")
    last = preceding[-1]
    exposed = set()
    for witness in failed_case_witnesses:
        if witness["sha256"] in exposed:
            continue
        exposed.add(witness["sha256"])
        destination = output / "decoded-original-owners" / (witness["sha256"] + ".bin")
        owner_raw = destination.read_bytes()
        need(decoded[witness["sha256"]]["decoded_whole_Owner_retained"]
             and identity(owner_raw) == decoded[witness["sha256"]]["complete_identity"],
             "one complete explicitly retained failed-case Owner before emitting all its bytes")
        records.extend(binary_chunks(witness_member + "#decoded-owner-" + witness["sha256"],
            owner_raw, "complete-actual-failed-case-Owner-no-poststate-inferred"))
        del owner_raw
    before_late = [row for row in failed_case_witnesses
                   if row["label"] == contract["failed_case"] + ":create-view0:before-late"]
    after_late = [row for row in failed_case_witnesses
                  if row["label"] == contract["failed_case"] + ":create-view0:after-late"]
    need(len(before_late) == len(after_late) == 1, "both entire actual saved late-frame witnesses")
    left, right = before_late[0], after_late[0]
    late_byte_equality = complete_file_equality(
        output / "decoded-original-owners" / (left["sha256"] + ".bin"),
        output / "decoded-original-owners" / (right["sha256"] + ".bin"))
    need(late_byte_equality["left"] == dict(bytes=left["length"], sha256=left["sha256"])
         and late_byte_equality["right"] == dict(bytes=right["length"], sha256=right["sha256"]),
         "both full late Owner files remain bound to their original witnesses through independent EOF")
    late_equal = (left["pointer"] == right["pointer"] and left["length"] == right["length"]
                  and late_byte_equality["every_byte_equal"] and late_byte_equality["both_complete_EOF"])
    retained_paths = list((output / "decoded-original-owners").iterdir())
    need({path.name for path in retained_paths} == {digest + ".bin" for digest in retained_digests}
         and all(path.is_file() and not path.is_symlink() for path in retained_paths),
         "only exact failed-case and original last-witness whole Owners are materialized")
    native_member = contract["native_report"]
    if native_member in members:
        native_raw = original_file(output, native_member).read_bytes()
        native = parse_json(native_raw)
        need(native["current_case"] == contract["failed_case"] and native["planned_cases"] == 3104
             and native["planned_sessions"] == 194 and native["status"].startswith("FAIL"),
             "the whole original partial native report preserves its actual failure")
    else:
        need(contract["potentially_absent_after_native_process_termination"] == [native_member],
             "only the exact previously declared terminal report can be absent")
        native_raw, native = None, None
    complete_cases = [row for _, _, row in complete_json_lines(original_file(output, contract["native_cases"]))]
    need(len(complete_cases) == contract["failed_case_index"] == 12
         and all(row["id"] != contract["failed_case"] for row in complete_cases),
         "all twelve flushed native case rows precede the actual failed thirteenth case")
    if native is not None:
        need(native["cases"] == len(complete_cases), "whole native report and all saved completed rows agree")
    presence = {}
    for suffix in ("actual-process.json", "before.maps", "before.limits", "after.maps", "after.limits",
                   "transport/transport.json"):
        member = session + "/" + suffix
        presence[member] = dict(present_in_complete_original_manifest=member in members,
                               original_member=members.get(member))
    proof = dict(original_session=session, complete_metadata_frames=len(metadata),
        complete_owner_witnesses=len(witnesses), complete_unique_decoded_Owners=len(decoded),
        complete_decoded_Owner_bytes=sum(value["complete_identity"]["bytes"] for value in decoded.values()),
        complete_unique_retained_whole_Owners=len(retained_digests),
        complete_retained_whole_Owner_bytes=sum(decoded[digest]["complete_identity"]["bytes"]
                                                for digest in retained_digests),
        complete_retained_whole_Owner_digests=sorted(retained_digests),
        whole_Owner_retention_policy="exact failed-case witness identities plus original last-witness identity",
        every_unique_Owner_fully_verified_from_original_CAS=True,
        all_other_whole_Owners_reconstructible_from_retained_original_CAS=True,
        decoded_cache_contains_only_identity_header4088_and_proof_metadata=True,
        maximum_streaming_decoded_block_bytes=65536,
        maximum_late_equality_read_bytes_per_file=1048576,
        all_saved_Owner_witnesses_and_CAS_blocks_rejoined=True,
        failed_frame_index=failed_index, original_mismatch=failed,
        complete_native_cases_before_failure=len(complete_cases),
        complete_native_case_ids=[row["id"] for row in complete_cases],
        whole_original_native_report=native, complete_native_report_identity=identity(native_raw) if native_raw else None,
        native_report_present_in_complete_original_manifest=native_member in members,
        complete_raw_streams={name: dict(frames=len(value), original_member=value[0]["original_member"],
            stream_identity=file_identity(original_file(output, value[0]["original_member"])))
            for name, value in streams.items()},
        last_actual_prestate_witness=last, complete_failed_case_witnesses=failed_case_witnesses,
        actual_before_late_witness=left, actual_after_late_witness=right,
        actual_whole_late_Owner_pointer_and_bytes_equal=late_equal,
        actual_whole_late_Owner_complete_byte_equality=late_byte_equality,
        all_unique_whole_decoded_Owner_proofs=list(owner_proofs.values()),
        original_process_file_presence=presence,
        any_actual_witness_after_failed_frame=any(row["frame"] >= failed["frame"] for row in witnesses),
        failed_poststate_inferred=False, original_failure_reclassified=False,
        original_numeric_or_Owner_predicates_reexecuted=False, native_or_Torch_executed=False)
    return proof, records


def binary_chunks(member, raw, role):
    """Transmit every original byte as one complete zlib stream, never as parsed numerical results."""
    compressed = zlib.compress(raw, 9)
    encoded = base64.b64encode(compressed).decode("ascii")
    count = (len(encoded) + 65535) // 65536
    return [dict(status="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK", original_member=member,
        role=role, complete_identity=identity(raw), compressed_identity=identity(compressed),
        encoding="base64-zlib", chunk_index=index, chunk_count=count, text_offset=offset,
        encoded=encoded[offset:offset + 65536])
        for index, offset in enumerate(range(0, len(encoded), 65536))]


def observed_failure(contract, output, members, selected):
    sessions = observed_session_roots(members, contract)
    records = []
    emitted = set(contract["complete_logged_sources"] + contract["complete_logged_reports"])
    captured = []
    for member in selected:
        if members[member]["kind"] != "file" or member in emitted:
            continue
        in_session = any(member.startswith(session + "/") for session in sessions)
        if member == contract["native_cases"] or (in_session and "/owner-cas/" not in member
            and member.endswith((".json", ".jsonl", ".stdout", ".stderr", ".frames.bin", ".log", ".txt"))):
            raw = original_file(output, member).read_bytes()
            need(identity(raw) == dict(bytes=members[member]["size"], sha256=members[member]["sha256"]),
                 "whole saved diagnostic payload remains bound to the original manifest")
            records.extend(binary_chunks(member, raw, "complete-original-session-or-case-file"))
            captured.append(dict(original_member=member, complete_identity=identity(raw)))
    owner_proofs = []
    for session in sessions:
        witness_member = session + "/owner-witnesses.jsonl"
        if witness_member not in members:
            continue
        witnesses = [row for index, raw, row in complete_json_lines(original_file(output, witness_member))]
        if witnesses:
            raw, proof = read_cas(output, session, witnesses[-1], members)
            owner_proofs.append(proof)
            records.append(dict(status="COMPLETE_LAST_SAVED_OWNER_CUSTODY",
                session=session, relation="last-complete-saved-witness; failure-frame-relation-not-inferred",
                **proof))
            records.extend(binary_chunks(witness_member + "#last-complete-decoded-owner", raw,
                "last-actual-whole-decoded-Owner-without-inferred-poststate"))
    source = original_file(output, contract["runtime_member"]).read_bytes()
    for name in contract["projected_HIA_functions"]:
        pattern = rb"^fn " + name.encode() + rb"\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end(?:\n|$)"
        found = list(re.finditer(pattern, source, re.MULTILINE))
        need(len(found) == 1, "one complete original native HIA function " + name)
        raw = found[0].group(0)
        need(identity(raw) == contract["projected_HIA_function_pins"][name],
             "complete selected HIA source body equals the fixed independent source read")
        records.append(dict(status="COMPLETE_ORIGINAL_HIA_FUNCTION_SOURCE", name=name,
            original_member=contract["runtime_member"], source_identity=identity(source),
            byte_offset=found[0].start(), complete_function=identity(raw), source=raw.decode(),
            source_executed=False))
    native_member = contract["native_report"]
    if native_member in members:
        need(members[native_member]["kind"] == "file" and native_member in selected,
             "the complete actual native report is selected whenever the original manifest contains it")
        native_raw = original_file(output, native_member).read_bytes()
        native_identity = identity(native_raw)
        try:
            native = parse_json(native_raw)
        except (ValueError, UnicodeError) as error:
            native = dict(original_complete_report_parse_error=type(error).__name__, message=str(error))
    else:
        need(contract["potentially_absent_after_native_process_termination"] == [native_member]
             and native_member not in selected,
             "absence is an actual whole-manifest fact, never a synthesized failed-process report")
        native_identity, native = None, None
    complete_session_proof, complete_session_records = complete_session(contract, output, members)
    complete_reference_proof, complete_reference_records = complete_reference(contract, output, members)
    records.extend(complete_session_records)
    records.extend(complete_reference_records)
    write_json(output / "complete-original-first-session-readback.json", complete_session_proof)
    write_json(output / "complete-original-reference-readback.json", complete_reference_proof)
    proof = dict(actual_selected_session_roots=sessions, complete_captured_payloads=captured,
        complete_first_session_readback=complete_session_proof,
        complete_original3104_reference_readback=complete_reference_proof,
        complete_native_report=native_identity, actual_native_report=native,
        native_report_present_in_complete_original_manifest=native_member in members,
        last_actual_saved_owner_proofs=owner_proofs, complete_source_function_count=len(contract["projected_HIA_functions"]),
        specific_native_failure_predicted=False, saved_statuses_or_values_rewritten=False,
        native_or_Torch_executed=False, original_failure_reclassified=False,
        missing_poststate_inferred=False)
    return proof, records


def historical_failure(contract, output):
    root = Path(__file__).resolve().parents[2]
    raw = (root / contract["official_log"]["path"]).read_bytes()
    need(identity(raw) == contract["official_log"]["identity"], "whole fixed original official failure log")
    text = raw.decode()
    need(contract["original_exception"] in text and contract["original_launch_exception"] in text,
         "both exact actual original native and outer supervised-process failures")
    records = []
    for number, line in enumerate(text.splitlines(), 1):
        match = re.fullmatch(r"\ufeff?\d{4}-\d\d-\d\dT[0-9:.]+Z (.*)", line)
        if match is not None and match[1].startswith(("{", "[")):
            try:
                parse_json(match[1].encode())
            except (ValueError, UnicodeError):
                continue
            records.append((number, match[1]))
    complete_jsonl = "".join(value + "\n" for _, value in records).encode()
    expected = contract["official_jsonl"]
    need(identity(complete_jsonl) == expected["identity"]
         and complete_jsonl == (root / expected["path"]).read_bytes()
         and len(records) == expected["all_records"] == 75,
         "all unfiltered original JSON records including optional BOM-prefixed timestamps")
    metadata = {}
    for name, fact in contract["official_metadata"].items():
        original = (root / fact["path"]).read_bytes()
        need(identity(original) == fact["identity"], "every complete frozen original API response")
        metadata[name] = parse_json(original)
        (output / ("frozen-original-" + name + ".json")).write_bytes(original)
    run, jobs, artifacts = metadata["run"], metadata["jobs"], metadata["artifacts"]
    need(run["id"] == contract["run_id"] and run["head_sha"] == contract["run_head"]
         and run["conclusion"] == "failure" and run["status"] == "completed"
         and jobs["total_count"] == len(jobs["jobs"]) == 1
         and jobs["jobs"][0]["id"] == contract["job_id"]
         and jobs["jobs"][0]["conclusion"] == "failure"
         and artifacts["total_count"] == len(artifacts["artifacts"]) == 1
         and artifacts["artifacts"][0]["id"] == contract["artifact_id"],
         "whole original source-bound failed run job and artifact responses")
    (output / "original-official-job.log").write_bytes(raw)
    (output / "original-unfiltered-json.jsonl").write_bytes(complete_jsonl)
    return dict(official_log=identity(raw), all_original_json_records=len(records),
        complete_original_jsonl=identity(complete_jsonl),
        original_record_line_numbers=[number for number, _ in records],
        original_exception=contract["original_exception"],
        original_launch_exception=contract["original_launch_exception"],
        original_run=contract["run_id"], original_job=contract["job_id"], original_conclusion="failure")


def verify_reader_sources(contract, output):
    root = Path(__file__).resolve().parents[2]
    base = (root / contract["base_reader"]["path"]).read_bytes()
    own = Path(__file__).read_bytes()
    need(identity(base) == contract["base_reader"]["identity"] and identity(own) == contract["reader"],
         "both complete fixed original and current diagnostic readers")
    ledger_raw = Path(__file__).with_name("source-edits.json").read_bytes()
    need(identity(ledger_raw) == contract["source_edits"], "whole declared diagnostic source edits")
    ledger = parse_json(ledger_raw)
    value = base
    for row in ledger["edits"]:
        before, after = row["before"].encode(), row["after"].encode()
        need(value.count(before) == row["count"], "all complete forward diagnostic edit anchors")
        value = value.replace(before, after)
    need(value == own, "every complete current diagnostic source byte")
    for row in reversed(ledger["edits"]):
        before, after = row["before"].encode(), row["after"].encode()
        need(value.count(after) == row["count"], "all complete reverse diagnostic edit anchors")
        value = value.replace(after, before)
    need(value == base, "every old diagnostic source byte recovered")
    (output / "original-diagnostic-source.py").write_bytes(base)
    (output / "source-edits.json").write_bytes(ledger_raw)
    return dict(original=identity(base), current=identity(own), source_edits=identity(ledger_raw),
        complete_forward_and_inverse=True, archived_source_executed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--zip", type=Path, required=True)
    args = parser.parse_args()
    contract_path = Path(__file__).with_name("source-contract.json")
    contract_raw = contract_path.read_bytes()
    contract = parse_json(contract_raw)
    need(contract["schema"] == "heptatorch.typed3104-complete2487-failure.recovery-contract.v1"
         and contract["required_original_conclusion"] == "failure", "fixed original failed-run scope")
    output, zip_path = args.output.absolute(), args.zip.absolute()
    need(not output.exists() and not zip_path.exists(), "fresh complete recovery destinations")
    output.mkdir(parents=True)
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    (output / "source-contract.json").write_bytes(contract_raw)
    (output / "reader-source.py").write_bytes(Path(__file__).read_bytes())
    source_proof = verify_reader_sources(contract, output)
    historical = historical_failure(contract, output)
    token = os.environ.pop("GITHUB_TOKEN")
    run = api_json(contract, "/actions/runs/" + str(contract["run_id"]), token,
                   output / "official-original-run.json")
    jobs = api_json(contract, "/actions/runs/" + str(contract["run_id"]) + "/jobs?per_page=100", token,
                    output / "official-original-jobs.json")
    artifact = api_json(contract, "/actions/artifacts/" + str(contract["artifact_id"]), token,
                        output / "official-original-artifact.json")
    need(run["id"] == contract["run_id"] and run["head_sha"] == contract["run_head"]
         and run["path"] == contract["workflow_path"] and run["status"] == "completed"
         and run["conclusion"] == "failure", "complete original run still has its original failure")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1 and jobs["jobs"][0]["id"] == contract["job_id"]
         and jobs["jobs"][0]["run_id"] == contract["run_id"] and jobs["jobs"][0]["conclusion"] == "failure",
         "entire original actual failed job list")
    need(artifact["id"] == contract["artifact_id"] and not artifact["expired"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["workflow_run"]["id"] == contract["run_id"]
         and artifact["workflow_run"]["head_sha"] == contract["run_head"],
         "entire actual original ZIP belongs to the exact failed run and image")
    zip_proof = download(contract, token, zip_path)
    del token
    archive_proof, members, selected = complete_archive(zip_path, contract, output)
    write_json(output / "complete-archive-readback.json", archive_proof)
    records = [dict(status="COMPLETE_ORIGINAL_SELECTED_MEMBER", original=members[path]) for path in selected]
    for name in ("original-native-member-readback.json", "original-ZIP-central-directory.json"):
        records.extend(text_chunks("ZIP/" + name, (output / name).read_bytes(),
                                   "complete-original-ZIP-metadata-never-executed"))
    records.extend(text_chunks("derived/expected-original-file-presence.json",
        (output / "expected-original-file-presence.json").read_bytes(),
        "complete-original-manifest-presence-after-whole-TAR-verification"))
    for member in contract["complete_logged_sources"] + contract["complete_logged_reports"]:
        if member not in members:
            need(member == contract["native_report"]
                 and contract["potentially_absent_after_native_process_termination"] == [member],
                 "only the exact missing terminal native report has no original payload to emit")
            records.append(dict(status="ACTUAL_ORIGINAL_NATIVE_REPORT_ABSENT",
                original_member=member, complete_original_manifest=archive_proof["manifest"],
                complete_original_TAR=archive_proof["archive"],
                synthesized_report=False, failed_poststate_inferred=False,
                original_failure_reclassified=False))
            continue
        raw = original_file(output, member).read_bytes()
        records.extend(text_chunks(member, raw, "original-source-or-report-never-executed"))
    observed, observed_records = observed_failure(contract, output, members, selected)
    records.extend(observed_records)
    with (output / "complete-diagnostic-records.jsonl").open("xb") as stream:
        for row in records:
            stream.write((json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii"))
    result = dict(schema="heptatorch.typed3104-complete2487-failure.complete-recovery.v1",
        status="PASS_COMPLETE_TYPED3104_COMPLETE2487_FIRST_SESSION_FAILURE_BYTE_RECOVERY",
        qualification="failed-run-byte-recovery-only", original_run=contract["run_id"],
        original_job=contract["job_id"], original_head=contract["run_head"], original_run_conclusion="failure",
        artifact_id=contract["artifact_id"], zip=zip_proof, archive=archive_proof,
        source_proof=source_proof, historical_failure=historical, observed_failure=observed,
        diagnostic_records=len(records), actual_selected_session_roots=observed["actual_selected_session_roots"],
        complete_diagnostic_records=file_identity(output / "complete-diagnostic-records.jsonl"),
        archived_source_executed=False, native_or_Torch_executed=False,
        original_Owner_predicates_modified=False, original_failure_reclassified=False,
        failed_poststate_inferred=False, typed3104_qualified=False, public_acceptance_promoted=False)
    write_json(output / "recovery-result.json", result)
    # All complete records remain an ordinary JSONL artifact. The console carries its whole
    # bytes through the original bounded base64-zlib transport, including every Owner/frame.
    for member in ("complete-diagnostic-records.jsonl", "recovery-result.json",
                   "complete-original-first-session-readback.json", "complete-original-reference-readback.json"):
        for row in binary_chunks("derived/" + member, (output / member).read_bytes(),
                                 "complete-diagnostic-output-no-fields-removed"):
            print(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    # The final console object is only an index; all full original and derived records are above.
    print(json.dumps({key: result[key] for key in ("schema", "status", "qualification", "original_run",
        "original_job", "original_head", "original_run_conclusion", "artifact_id", "zip", "archive",
        "source_proof", "diagnostic_records", "actual_selected_session_roots", "complete_diagnostic_records", "archived_source_executed",
        "native_or_Torch_executed", "original_failure_reclassified", "failed_poststate_inferred",
        "typed3104_qualified", "public_acceptance_promoted")}, sort_keys=True, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
