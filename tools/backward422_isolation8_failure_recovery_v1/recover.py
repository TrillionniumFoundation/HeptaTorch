#!/usr/bin/env python3
"""Recover the complete original family94/isolation8 failure archive without executing its code."""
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
        raise AssertionError("backward422 isolation8 failed evidence recovery: " + reason)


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
        "User-Agent": "HeptaTorch-backward422-isolation8-failure-evidence-recovery"})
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
    need(len(records) == contract["official_log"]["json_records"],
         "every unfiltered original JSON record")
    archives = [row["value"] for row in records if row["value"].get("status") == "EVIDENCE_ARCHIVED"]
    finite = [row["value"] for row in records
              if row["value"].get("status") == "PASS_ORIGINAL_FINITE284_ON_CANONICAL_LEAF2483"]
    need(len(archives) == len(finite) == 1
         and archives[0]["archive_sha256"] == contract["tar_sha256"]
         and archives[0]["members"] == contract["members"]
         and archives[0]["missing_inputs"] == []
         and archives[0]["qualification"] == "transport-only",
         "the entire original finite284 and transport-only archive receipts")
    failure = b"ValueError: unchanged original complete gate failed: isolation8"
    preceding = b"branching12: complete original native gate passed"
    lines = raw.splitlines(keepends=True)
    failure_lines = [(index + 1, line) for index, line in enumerate(lines) if failure in line]
    preceding_lines = [(index + 1, line) for index, line in enumerate(lines) if preceding in line]
    need(len(failure_lines) == len(preceding_lines) == 1
         and preceding_lines[0][0] < failure_lines[0][0],
         "one exact original isolation child failure after the recorded branching gate")
    write_json(output / "all-original-log-json-records.json", records)
    return dict(log=identity(raw), json_records=len(records), finite284=finite[0],
        preceding_branching_line=dict(number=preceding_lines[0][0],
                                      original_text=preceding_lines[0][1].decode("utf-8")),
        original_failure_line=dict(number=failure_lines[0][0],
                                   original_text=failure_lines[0][1].decode("utf-8")),
        archive=archives[0], original_job_conclusion="failure",
        original_child_error_not_in_outer_log=True)

def complete_sources(contract, output, members):
    lock_raw = original_file(output, contract["family_lock"]).read_bytes()
    lock = parse_json(lock_raw)
    need(lock["schema"] == "heptatorch.canonical2483.original-family94-inputs.v1"
         and lock["expected_population"] == 94 and lock["actual_reference_cases"] == 64
         and lock["original_source_edits"] == 0
         and lock["source_sha256"] == contract["candidate_source"]["sha256"]
         and lock["native_sha256"] == contract["candidate_native"]["sha256"],
         "complete immutable original family population and current candidate identity")
    original_prefix = contract["family_prefix"] + "/original-repository/"
    actual = {path[len(original_prefix):] for path, row in members.items()
              if path.startswith(original_prefix) and row["kind"] != "directory"}
    need(actual == set(lock["original_sources"]) and len(actual) == 23,
         "every original family source in the exact historical child repository")
    for relative, pin in lock["original_sources"].items():
        member = original_prefix + relative
        need(file_identity(original_file(output, member)) == pin
             and contract["source_pins"][member] == pin,
             "entire original source, current copied byte identity and frozen lock agree: " + relative)
    reference_prefix = contract["family_prefix"] + "/actual-reference/"
    actual_reference_files = {path[len(reference_prefix):] for path, row in members.items()
                              if path.startswith(reference_prefix) and row["kind"] != "directory"}
    need(actual_reference_files == set(lock["actual_reference_files"]),
         "all eight complete original family actual-reference files")
    for relative, pin in lock["actual_reference_files"].items():
        need(file_identity(original_file(output, reference_prefix + relative)) == pin,
             "whole historical actual-reference file retained without recapture")
    records = []
    for member in contract["complete_logged_sources"]:
        raw = original_file(output, member).read_bytes()
        need(identity(raw) == contract["source_pins"][member], "complete original source text identity")
        records.extend(text_chunks(member, raw, "original-source-never-executed"))
    return dict(original_sources=len(actual), original_source_edits=0,
        original_actual_reference_files=len(actual_reference_files),
        fixed_source_and_image_pins=len(contract["source_pins"]),
        complete_logged_sources=len(contract["complete_logged_sources"]),
        actual_Torch_executed=False, archived_source_executed=False,
        historical_reference_qualification_transferred=False), records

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


def framed_stream(member, raw, magic):
    """Describe every retained frame byte, including a partial final write, without replay."""
    records, offset = [], 0
    while offset < len(raw):
        if len(raw) - offset < 16:
            records.append(dict(status="ORIGINAL_PARTIAL_FRAME_HEADER", original_member=member,
                byte_offset=offset, original_tail_hex=raw[offset:].hex(),
                original_tail_identity=identity(raw[offset:])))
            return records, dict(complete_frames=len(records)-1, exact_frame_EOF=False,
                                  partial_or_malformed_tail=True, stream=identity(raw))
        observed, size = struct.unpack_from("<8sQ", raw, offset)
        if observed != magic or size > 1 << 20 or offset + 16 + size > len(raw):
            records.append(dict(status="ORIGINAL_PARTIAL_OR_MALFORMED_FRAME", original_member=member,
                byte_offset=offset, observed_magic_hex=observed.hex(), declared_body_bytes=str(size),
                original_tail_hex=raw[offset:].hex(), original_tail_identity=identity(raw[offset:])))
            return records, dict(complete_frames=len(records)-1, exact_frame_EOF=False,
                                  partial_or_malformed_tail=True, stream=identity(raw))
        complete = raw[offset:offset + 16 + size]
        body = complete[16:]
        records.append(dict(status="COMPLETE_ORIGINAL_PHYSICAL_FRAME", original_member=member,
            index=len(records), byte_offset=offset, complete_identity=identity(complete),
            frame_hex=complete.hex(), body_identity=identity(body),
            body_head=head_record(member, body[:256], identity(body), "original-frame-body")))
        offset += len(complete)
    return records, dict(complete_frames=len(records), exact_frame_EOF=True,
                         partial_or_malformed_tail=False, stream=identity(raw))


def observed_text(member, raw, role):
    """Retain all stream bytes even when a child emitted non-UTF-8 output."""
    try:
        return text_chunks(member, raw, role)
    except UnicodeDecodeError as error:
        result = [dict(status="ORIGINAL_TEXT_ENCODING_OBSERVATION", original_member=member,
            role=role, complete_identity=identity(raw), encoding="utf-8",
            decode_error_type=type(error).__name__, decode_error=str(error))]
        for index, offset in enumerate(range(0, len(raw), 8192)):
            piece = raw[offset:offset+8192]
            result.append(dict(status="COMPLETE_ORIGINAL_BYTE_CHUNK", original_member=member,
                role=role, complete_identity=identity(raw), chunk_index=index, byte_offset=offset,
                chunk_identity=identity(piece), raw_hex=piece.hex()))
        return result


def owner_windows(path, member):
    """Read the old recorded selector and object-header offsets as uninterpreted byte observations."""
    length = path.stat().st_size
    windows = []
    with path.open("rb") as stream:
        for offset, count, label in ((4088, 8, "original-isolation-family-offset"),
                                     (139264, 128, "original-object-header-offset")):
            stream.seek(min(offset, length))
            raw = stream.read(min(count, max(0, length-offset)))
            words = []
            for at in range(0, len(raw)-len(raw)%8, 8):
                value = struct.unpack_from("<Q", raw, at)[0]
                words.append(dict(byte_offset=offset+at, unsigned_decimal=str(value),
                    signed_decimal=str(value if value < (1 << 63) else value-(1 << 64)),
                    little_endian_hex=raw[at:at+8].hex()))
            windows.append(dict(label=label, byte_offset=offset, requested_bytes=count,
                available_bytes=len(raw), raw_hex=raw.hex(), u64_little_endian=words))
    return dict(status="ORIGINAL_OWNER_OFFSET_OBSERVATIONS", original_member=member,
        complete_identity=file_identity(path), windows=windows,
        original_Owner_predicate_executed=False, old_mode_value_not_assumed=True)

def session_evidence(contract, output, members, selected, historical):
    prefix = contract["family_prefix"]
    failed_prefix = prefix + "/isolation8"
    def retained(relative):
        return original_file(output, prefix + "/" + relative)
    family_raw = retained("report.json").read_bytes()
    family = parse_json(family_raw)
    need(family["status"] == "FAIL_ORIGINAL_FAMILY94_ON_CANONICAL_LEAF2483"
         and family["error_type"] == "ValueError"
         and family["error"] == "unchanged original complete gate failed: isolation8",
         "the original complete family failure remains literal and unreclassified")
    failed_process = parse_json(retained("isolation8.process.json").read_bytes())
    for label in ("isolation8", "branching12"):
        process = parse_json(retained(label + ".process.json").read_bytes())
        need(process["stdout_EOF"] and process["stderr_EOF"]
             and process["stdout"] == file_identity(retained(label + ".stdout.bin"))
             and process["stderr"] == file_identity(retained(label + ".stderr.bin")),
             "complete original child output files equal their original process receipt")
        argv = process["argv"]
        need(len(argv) == 11 and argv[1:4] == ["-I", "-S", "-B"]
             and argv[5] == "--binary" and argv[7] == "--output"
             and argv[9] == "--repository"
             and argv[4].endswith("/evidence/family94/original-repository/tests/" +
                 ("unified_autograd_isolation_v1" if label == "isolation8"
                  else "typed_backward_branching_v1") + "/run.py")
             and argv[6].endswith("/hia-canonical-leaf2483-backward422/application/cold-a/heptatorch")
             and argv[8].endswith("/evidence/family94/" + label)
             and argv[10].endswith("/evidence/family94/original-repository"),
             "the exact original complete gate argv has no case selection or replacement program")
        if label == "isolation8":
            need(process["exit_code"] != 0 or process["stderr"]["bytes"] != 0,
                 "the actual child receipt explains the unchanged original family assertion")
        else:
            need(process["exit_code"] == 0 and process["stderr"]["bytes"] == 0,
                 "the preceding original complete branching child receipt")
    branching = parse_json(retained("branching12/report.json").read_bytes())
    need(branching["status"] == "PASS_NATIVE_EXACT_BRANCHING_REGRESSION"
         and branching["case_count"] == len(branching["cases"]) == 12
         and branching["binary"]["sha256"] == contract["candidate_native"]["sha256"],
         "whole original preceding branching report, with no transferred qualification")
    failed_report_path = failed_prefix + "/report.json"
    failed_report = None
    records = []
    if failed_report_path in members:
        raw = original_file(output, failed_report_path).read_bytes()
        try:
            failed_report = parse_json(raw)
            records.append(dict(status="COMPLETE_ORIGINAL_ISOLATION_REPORT",
                                original_member=failed_report_path, original_report=failed_report))
        except (ValueError, UnicodeDecodeError, AssertionError) as error:
            records.append(dict(status="ORIGINAL_CHILD_REPORT_PARSE_OBSERVATION",
                original_member=failed_report_path, complete_identity=identity(raw),
                error_type=type(error).__name__, error=str(error),
                complete_original_bytes_retained=True))
    records.append(dict(status="COMPLETE_ORIGINAL_FAILED_CHILD_PROCESS",
                        original_process=failed_process, historical_process_identity_revalidated=False))
    inspected = [path for path in selected if members[path]["kind"] == "file"
                 and (path.startswith(failed_prefix + "/")
                      or path in {prefix + "/" + name for name in
                          ("report.json", "isolation8.process.json", "isolation8.stdout.bin",
                           "isolation8.stderr.bin", "branching12.process.json",
                           "branching12.stdout.bin", "branching12.stderr.bin", "branching12/report.json")})]
    frame_streams, owner_references, malformed_owner_records = {}, {}, []
    for member in inspected:
        path = original_file(output, member)
        complete = file_identity(path)
        with path.open("rb") as stream:
            head = stream.read(256)
        records.append(head_record(member, head, complete, "complete-original-child-file"))
        name = PurePosixPath(member).name
        if name in ("requests.frames.bin", "responses.frames.bin"):
            raw = path.read_bytes()
            rows, proof = framed_stream(member, raw,
                b"HTOWNR01" if name == "requests.frames.bin" else b"HTOWNS01")
            records.extend(rows)
            frame_streams[member] = proof
        if name.endswith((".json", ".jsonl", ".stdout.bin", ".stderr.bin", ".log")):
            records.extend(observed_text(member, path.read_bytes(), "original-child-record-never-executed"))
        if name == "owners.json":
            raw = path.read_bytes()
            try:
                owners = parse_json(raw)
                need(type(owners) is list, "original Owner manifest is a list")
                for index, row in enumerate(owners):
                    need(type(row) is dict and type(row.get("sha256")) is str
                         and re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) is not None
                         and row.get("file") == "owners/" + row["sha256"] + ".bin.gz"
                         and type(row.get("bytes")) is int and row["bytes"] >= 0,
                         "literal recorded Owner file reference")
                    target = str(PurePosixPath(member).parent / row["file"])
                    owner_references.setdefault(target, []).append(dict(
                        manifest=member, original_index=index, original_record=row))
            except (ValueError, UnicodeDecodeError, AssertionError) as error:
                malformed_owner_records.append(dict(original_member=member,
                    error_type=type(error).__name__, error=str(error),
                    complete_original_bytes_retained=True))
    physical = [member for member in inspected if member.endswith(".bin.gz")]
    decoded, failures = {}, []
    for member in physical:
        path = original_file(output, member)
        try:
            header, fact = complete_owner_gzip(path, member, None, output,
                                               contract["maximum_decoded_owner_bytes"])
            records.append(header)
            decoded_path = output / "decoded-original-owners" / Path(member).with_suffix("")
            records.append(owner_windows(decoded_path, member))
            references = owner_references.get(member, [])
            comparisons = [dict(manifest=row["manifest"], original_index=row["original_index"],
                original_record=row["original_record"],
                complete_decoded_identity_matches=(fact == dict(bytes=row["original_record"]["bytes"],
                                                               sha256=row["original_record"]["sha256"])))
                for row in references]
            records.append(dict(status="COMPLETE_ORIGINAL_OWNER_CUSTODY_OBSERVATION",
                original_member=member, compressed_identity=file_identity(path),
                decoded_identity=fact, all_original_references=comparisons,
                referenced_by_original_manifest=bool(references),
                original_Owner_predicate_executed=False))
            decoded[member] = dict(decoded_identity=fact, original_references=comparisons)
        except (ValueError, OSError, zlib.error, AssertionError) as error:
            failure = dict(original_member=member, compressed_identity=file_identity(path),
                error_type=type(error).__name__, error=str(error),
                complete_original_compressed_bytes_retained=True)
            failures.append(failure)
            records.append(dict(status="ORIGINAL_OWNER_DECODE_OBSERVATION", **failure))
    missing = sorted(set(owner_references)-set(physical))
    summary = dict(family_report=identity(family_raw), original_family_status=family["status"],
        original_family_error_type=family["error_type"], original_family_error=family["error"],
        child_process=failed_process, child_report_present=failed_report_path in members,
        child_report_status=failed_report.get("status") if isinstance(failed_report, dict) else None,
        child_error_type=failed_report.get("error_type") if isinstance(failed_report, dict) else None,
        child_error=failed_report.get("error") if isinstance(failed_report, dict) else None,
        child_traceback=failed_report.get("traceback") if isinstance(failed_report, dict) else None,
        preceding_branching_report=file_identity(retained("branching12/report.json")),
        complete_inspected_files=len(inspected), frame_streams=frame_streams,
        physical_owner_files=len(physical), complete_decoded_owner_files=len(decoded),
        complete_decoded_owner_bytes=sum(row["decoded_identity"]["bytes"] for row in decoded.values()),
        decoded_owners=decoded, owner_decode_observations=failures,
        malformed_owner_manifest_observations=malformed_owner_records,
        missing_original_owner_reference_paths=missing,
        unreferenced_original_owner_files=sorted(set(physical)-set(owner_references)),
        all_original_selected_files_retained=True, original_failure_reclassified=False,
        child_case_selection_modified=False, historical_process_identity_revalidated=False,
        archived_source_executed=False, original_Owner_predicates_modified=False,
        native_or_Torch_executed=False, root_cause_inferred=False)
    write_json(output / "complete-original-isolation8-records.json", summary)
    return summary, records

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--zip", type=Path, required=True)
    args = parser.parse_args()
    contract_path = Path(__file__).with_name("source-contract.json")
    contract_raw = contract_path.read_bytes()
    contract = parse_json(contract_raw)
    need(contract["schema"] == "heptatorch.backward422-isolation8-failure.recovery-contract.v1"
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
    result = dict(schema="heptatorch.backward422-isolation8-failure.complete-recovery.v1",
        status="PASS_COMPLETE_BACKWARD422_ISOLATION8_FAILURE_EVIDENCE_RECOVERY",
        qualification="failed-run-byte-recovery-only", original_run=contract["run_id"],
        original_job=contract["job_id"], original_head=contract["run_head"],
        original_run_conclusion="failure", original_family94_status="FAIL_ORIGINAL_FAMILY94_ON_CANONICAL_LEAF2483",
        original_failure_reclassified=False, artifact_id=contract["artifact_id"],
        zip=zip_proof, archive=archive_proof, historical_failure=historical,
        source_proof=source_proof, sessions=sessions,
        complete_diagnostic_records=file_identity(output / "complete-diagnostic-records.jsonl"),
        diagnostic_records=len(records), archived_source_executed=False,
        native_or_Torch_executed=False, original_Owner_predicates_modified=False,
        root_cause_confirmed_by_this_reader=False, candidate_runtime_qualified=False,
        backward422_complete=False, original_family94_qualified=False, public_acceptance_promoted=False)
    write_json(output / "recovery-result.json", result)
    # Publish observations only after every original TAR file and selected byte passed full custody.
    for row in records:
        print(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    print(json.dumps(result, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
