#!/usr/bin/env python3
"""Recover both complete original numeric sessions after the exact canonical95 Owner failure."""
import argparse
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
        raise AssertionError("original95 failed Owner evidence recovery: " + reason)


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
        "User-Agent": "HeptaTorch-original95-failure-evidence-recovery"})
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


def selected_paths(members, contract):
    """Select complete named subtrees and exact files solely from original paths."""
    wanted = set(contract["required_files"]) | set(contract["source_pins"])
    for prefix in contract["complete_prefixes"]:
        normalized(prefix)
        need(prefix in members and members[prefix]["kind"] == "directory",
             "entire requested original directory exists: " + prefix)
        selected = {path for path in members if path == prefix or path.startswith(prefix + "/")}
        need(any(members[path]["kind"] == "file" for path in selected),
             "requested original directory contains its complete files: " + prefix)
        wanted.update(selected)
    need(wanted <= set(members), "every explicitly required original path exists")
    return [path for path in members if path in wanted]


def complete_archive(zip_path, contract, output):
    with zipfile.ZipFile(zip_path, "r") as archive:
        infos = archive.infolist()
        wanted = {"native-evidence.tar", "manifest.json", "SHA256SUMS"}
        need(len(infos) == 3 and {info.filename for info in infos} == wanted
             and all(info.orig_filename == info.filename and not info.is_dir()
                     and not (info.flag_bits & 1) for info in infos),
             "the three complete original ZIP members, without duplicates or encrypted names")
        need(archive.getinfo("manifest.json").file_size <= 256 << 20
             and archive.getinfo("SHA256SUMS").file_size <= 1024,
             "whole bounded original metadata members")
        manifest_raw, sums = archive.read("manifest.json"), archive.read("SHA256SUMS")
        manifest = parse_json(manifest_raw)
        members = member_table(manifest, contract)
        selected = selected_paths(members, contract)
        need(sums == (contract["tar_sha256"] + "  native-evidence.tar\n"
                      + hashlib.sha256(manifest_raw).hexdigest() + "  manifest.json\n").encode("ascii"),
             "both original exact checksum lines")
        need(archive.getinfo("native-evidence.tar").file_size == manifest["archive"]["size"],
             "ZIP records the entire original TAR extent")
        (output / "original-manifest.json").write_bytes(manifest_raw)
        (output / "original-SHA256SUMS").write_bytes(sums)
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
        fixed_source_pins=len(contract["source_pins"]),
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


def historical_failure(contract, output):
    repository = Path(__file__).resolve().parents[2]
    raw = (repository / contract["official_log"]["path"]).read_bytes()
    need(identity(raw) == contract["official_log"]["identity"], "whole fixed official failure log")
    (output / "official-original-job.log").write_bytes(raw)
    records = []
    for number, line in enumerate(raw.splitlines(keepends=True), 1):
        timestamp, separator, body = line.partition(b" ")
        if separator and timestamp.endswith(b"Z") and body.startswith(b"{"):
            value = parse_json(body)
            records.append(dict(original_line_number=number, original_line=identity(line),
                                original_json=body.decode("utf-8"), value=value))
    need(len(records) == contract["official_log"]["json_records"], "every unfiltered original JSON record")
    failures = [row["value"] for row in records
                if row["value"].get("stage") == "f64/numeric-01" and "actual_child_failure" in row["value"]]
    passed = [row["value"] for row in records
              if row["value"].get("stage") == "f64/numeric-00"
              and row["value"].get("status") == "PASS_ORIGINAL_CHILD_AND_FULL_REPLAY"]
    archives = [row["value"] for row in records if row["value"].get("status") == "EVIDENCE_ARCHIVED"]
    need(len(failures) == len(passed) == len(archives) == 1, "one exact failed case, preceding case and archive receipt")
    failure = failures[0]["actual_child_failure"]
    need(failure["status"] == "FAIL" and failure["frames"] == 3
         and failure["name"] == "add-every-exponent-and-adjacent-binade"
         and failure["error"]["type"] == "AssertionError"
         and failure["error"]["message"] == "{'observer_rule': 'pool-capacity'}"
         and passed[0]["frames"] == 27 and passed[0]["checks"] == 101,
         "the exact unchanged original failure and preceding successful full replay")
    need(archives[0]["archive_sha256"] == contract["tar_sha256"]
         and archives[0]["members"] == contract["members"]
         and archives[0]["missing_inputs"] == []
         and archives[0]["qualification"] == "transport-only",
         "the complete original archive receipt, without numerical qualification")
    write_json(output / "all-original-log-json-records.json", records)
    return dict(log=identity(raw), json_records=len(records), failed_case=failures[0],
                preceding_case=passed[0], archive=archives[0], original_job_conclusion="failure")


def complete_sources(contract, output, members):
    package_member = contract["prepared_source_manifest"]
    package = parse_json(original_file(output, package_member).read_bytes())
    root = contract["prepared_source_prefix"]
    need(package["file_count"] == len(package["files"]) == 110, "all 110 original F64 source members")
    actual = {path[len(root)+1:] for path, row in members.items()
              if path.startswith(root + "/") and row["kind"] == "file"}
    need(actual == set(package["files"]), "entire original restored F64 source file population")
    for relative, pin in package["files"].items():
        path = root + "/" + str(normalized(relative))
        row = members[path]
        need(row["kind"] == "file"
             and dict(bytes=row["size"], sha256=row["sha256"], mode=int(row["mode"], 8)) == pin
             and file_identity(original_file(output, path)) == {key:pin[key] for key in ("bytes", "sha256")},
             "every original restored F64 source identity and mode: " + relative)
    original_member, current_member = contract["owner_source_inverse"]["original"], contract["owner_source_inverse"]["current"]
    original = original_file(output, original_member).read_bytes()
    current = original_file(output, current_member).read_bytes()
    forward, inverse = original, current
    for edit in contract["owner_source_inverse"]["edits"]:
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(forward.count(before) == edit["count"] and after not in forward,
             "whole original Owner profile edit multiplicity")
        forward = forward.replace(before, after)
    for edit in reversed(contract["owner_source_inverse"]["edits"]):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(inverse.count(after) == edit["count"], "whole current Owner inverse multiplicity")
        inverse = inverse.replace(after, before)
    need(forward == current and inverse == original,
         "every original Owner predicate and all other bytes remain unchanged")
    chunks = []
    for path in contract["complete_logged_sources"]:
        chunks.extend(text_chunks(path, original_file(output, path).read_bytes(), "original-source"))
    proof = dict(prepared_original_files=110, original_owner=identity(original), current_owner=identity(current),
        whole_owner_forward_and_inverse=True, original_Owner_predicates_modified=False,
        archived_source_executed=False, complete_logged_sources=contract["complete_logged_sources"])
    return proof, chunks


def complete_owner_gzip(path, member, metadata, output, maximum):
    """Read every decoded byte with exact gzip EOF; retain the complete original and decoded files."""
    decoder = zlib.decompressobj(31)
    digest, size, head = hashlib.sha256(), 0, bytearray()
    destination = output / "decoded-original-owners" / Path(member).with_suffix("")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with path.open("rb") as stream, destination.open("xb") as sink:
        while block := stream.read(1 << 20):
            pending = block
            while pending:
                decoded = decoder.decompress(pending, 1 << 20)
                pending = decoder.unconsumed_tail
                need(not decoder.unused_data, "one original gzip member and no trailing compressed bytes")
                size += len(decoded)
                need(size <= maximum, "bounded complete decoded original Owner extent")
                digest.update(decoded)
                sink.write(decoded)
                head.extend(decoded[:max(0, 256-len(head))])
        tail = decoder.flush()
        size += len(tail)
        need(size <= maximum and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
             "complete original gzip through decoded EOF")
        digest.update(tail)
        sink.write(tail)
        head.extend(tail[:max(0, 256-len(head))])
    decoded_identity = dict(bytes=size, sha256=digest.hexdigest())
    if metadata is not None:
        need(decoded_identity == dict(bytes=metadata["bytes"], sha256=metadata["sha256"]),
             "every available original Owner manifest extent and digest")
    need(file_identity(destination) == decoded_identity, "whole decoded original Owner independently rehashed")
    return head_record(member, bytes(head), decoded_identity, "complete-decoded-original-owner"), decoded_identity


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


def session_evidence(contract, output, members, selected, historical):
    summaries, records = [], []
    for session in contract["sessions"]:
        prefix = session["prefix"]
        paths = [path for path in selected if path.startswith(prefix + "/")]
        files = [path for path in paths if members[path]["kind"] == "file"]
        report = parse_json(original_file(output, prefix + "/report.json").read_bytes())
        transport = parse_json(original_file(output, prefix + "/raw/transport.json").read_bytes())
        need(report["status"] == session["original_status"] and report["frames"] == session["frames"]
             and report["transport"] == transport and transport["frames"] == session["frames"],
             "unchanged complete original case report and transport, including the failed case")
        if session["original_status"] == "FAIL":
            need(report == historical["failed_case"]["actual_child_failure"],
                 "entire archived failed case equals the complete official logged row")
        frame_counts = {}
        for filename, magic in (("requests.frames.bin", b"HTOWNR01"), ("responses.frames.bin", b"HTOWNS01")):
            member = prefix + "/raw/" + filename
            raw = original_file(output, member).read_bytes()
            role = "request" if filename.startswith("requests") else "response"
            need(hashlib.sha256(raw).hexdigest() == transport[role + "_stream_sha256"],
                 "entire actual original " + role + " stream")
            rows = frames(member, raw, magic)
            need(len(rows) == session["frames"], "all original physical frames retained")
            frame_counts[role] = len(rows)
            records.extend(rows)
        manifest_member = prefix + "/owner-blob-manifest.json"
        manifest_present = manifest_member in members
        owner_manifest = parse_json(original_file(output, manifest_member).read_bytes()) if manifest_present else {}
        need(type(owner_manifest) is dict, "ordinary complete original Owner manifest when present")
        declared = {}
        for digest, metadata in owner_manifest.items():
            need(re.fullmatch(r"[0-9a-f]{64}", digest) is not None
                 and metadata["sha256"] == digest
                 and metadata["path"] == "complete-owner/" + digest + ".bin.gz",
                 "unaltered original compressed Owner record path")
            member = prefix + "/" + metadata["path"]
            need(member in files, "every declared original Owner file is retained")
            row = members[member]
            need(dict(bytes=row["size"], sha256=row["sha256"]) ==
                 dict(bytes=metadata["compressed_bytes"], sha256=metadata["compressed_sha256"])
                 and int(row["mode"], 8) == metadata["mode"],
                 "every original compressed Owner identity and mode")
            declared[member] = metadata
        decoded, undeclared = [], []
        for member in files:
            path = original_file(output, member)
            with path.open("rb") as stream:
                head = stream.read(256)
            records.append(head_record(member, head,
                dict(bytes=members[member]["size"], sha256=members[member]["sha256"]), "original-selected-file"))
            if member.endswith(".bin.gz"):
                row, fact = complete_owner_gzip(path, member, declared.get(member), output,
                                                contract["maximum_decoded_owner_bytes"])
                records.append(row)
                decoded.append(dict(path=member, **fact, in_original_manifest=member in declared))
                if member not in declared:
                    undeclared.append(member)
            if member.endswith((".json", ".jsonl")):
                records.extend(text_chunks(member, path.read_bytes(), "original-case-record"))
        need(set(declared) <= {row["path"] for row in decoded},
             "all declared Owner payloads were decoded in full")
        summaries.append(dict(original_session=prefix, original_status=report["status"],
            original_frames=report["frames"], complete_selected_members=len(paths),
            complete_selected_files=len(files), physical_frame_counts=frame_counts,
            owner_manifest_present=manifest_present, declared_owner_payloads=len(declared),
            complete_decoded_owner_payloads=decoded, available_gzip_files_without_manifest_record=undeclared,
            original_case_report=report, original_transport=transport,
            failed_capture_snapshot_not_inferred=True, original_Owner_predicates_executed=False))
    return summaries, records


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--zip", type=Path, required=True)
    args = parser.parse_args()
    contract_path = Path(__file__).with_name("source-contract.json")
    contract_raw = contract_path.read_bytes()
    contract = parse_json(contract_raw)
    need(contract["schema"] == "heptatorch.canonical95-owner-failure.recovery-contract.v1"
         and contract["required_original_conclusion"] == "failure",
         "this diagnostic belongs only to the fixed original failed run")
    output, zip_path = args.output.absolute(), args.zip.absolute()
    need(not output.exists() and not zip_path.exists(), "fresh diagnostic destinations")
    output.mkdir(parents=True)
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    (output / "source-contract.json").write_bytes(contract_raw)
    (output / "reader-source.py").write_bytes(Path(__file__).read_bytes())
    historical = historical_failure(contract, output)
    token = os.environ.pop("GITHUB_TOKEN")
    run = api_json(contract, "/actions/runs/" + str(contract["run_id"]), token,
                   output / "official-original-run.json")
    jobs = api_json(contract, "/actions/runs/" + str(contract["run_id"]) + "/jobs?per_page=100", token,
                    output / "official-original-jobs.json")
    artifact = api_json(contract, "/actions/artifacts/" + str(contract["artifact_id"]), token,
                        output / "official-original-artifact.json")
    need(run["id"] == contract["run_id"] and run["head_sha"] == contract["run_head"]
         and run["path"] == contract["workflow_path"]
         and run["status"] == "completed" and run["conclusion"] == "failure",
         "the original actual FAILURE workflow and exact commit remain unchanged")
    matching = [row for row in jobs["jobs"] if row["id"] == contract["job_id"]]
    need(jobs["total_count"] == len(jobs["jobs"]) == 1 and len(matching) == 1
         and matching[0]["run_id"] == contract["run_id"]
         and matching[0]["status"] == "completed" and matching[0]["conclusion"] == "failure",
         "the entire original failed job list, without a substituted success")
    need(artifact["id"] == contract["artifact_id"] and not artifact["expired"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["workflow_run"]["id"] == contract["run_id"]
         and artifact["workflow_run"]["head_sha"] == contract["run_head"],
         "official artifact metadata agrees with the complete fixed failed-run ZIP identity")
    zip_proof = download(contract, token, zip_path)
    del token
    archive_proof, members, selected = complete_archive(zip_path, contract, output)
    write_json(output / "complete-archive-readback.json", archive_proof)
    source_proof, source_records = complete_sources(contract, output, members)
    sessions, session_records = session_evidence(contract, output, members, selected, historical)
    records = [dict(status="COMPLETE_ORIGINAL_SELECTED_MEMBER", original=members[path]) for path in selected]
    records.extend(source_records)
    records.extend(session_records)
    with (output / "complete-diagnostic-records.jsonl").open("xb") as stream:
        for row in records:
            stream.write((json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii"))
    result = dict(schema="heptatorch.canonical95-owner-failure.complete-recovery.v1",
        status="PASS_COMPLETE_ORIGINAL95_FAILURE_EVIDENCE_RECOVERY",
        qualification="failed-run-byte-recovery-only", original_run=contract["run_id"],
        original_job=contract["job_id"], original_head=contract["run_head"],
        original_run_conclusion="failure", original_numeric01_status="FAIL",
        original_failure_reclassified=False, artifact_id=contract["artifact_id"],
        zip=zip_proof, archive=archive_proof, historical_failure=historical,
        source_proof=source_proof, sessions=sessions,
        complete_diagnostic_records=file_identity(output / "complete-diagnostic-records.jsonl"),
        diagnostic_records=len(records), archived_source_executed=False,
        native_or_Torch_executed=False, original_Owner_predicates_modified=False,
        root_cause_confirmed_by_this_reader=False, candidate_runtime_qualified=False,
        original95_complete=False, original35_qualified=False, public_acceptance_promoted=False)
    write_json(output / "recovery-result.json", result)
    # Publish observations only after every original TAR file and selected byte passed full custody.
    for row in records:
        print(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    print(json.dumps(result, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
