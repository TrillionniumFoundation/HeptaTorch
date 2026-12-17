#!/usr/bin/env python3
"""Read the complete failed boundary artifact and expose every actual failing-frame byte."""
import argparse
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
        native_readback = parse_json(native_readback_raw)
        need(native_readback["status"] == "PASS_COMPLETE_SEQUENTIAL_ARCHIVE_READBACK"
             and native_readback["archive"] == contract["tar"]
             and native_readback["complete_members"] == contract["members"]
             and native_readback["missing_selected_native_paths"] == [],
             "original full four-cold plus compiler/linker archive readback")
        (output / "original-native-member-readback.json").write_bytes(native_readback_raw)
        manifest = parse_json(manifest_raw)
        members = member_table(manifest, contract)
        need(sums == (contract["tar_sha256"] + "  native-evidence.tar\n"
                      + hashlib.sha256(manifest_raw).hexdigest() + "  manifest.json\n").encode("ascii"),
             "both original exact checksum lines")
        need(archive.getinfo("native-evidence.tar").file_size == manifest["archive"]["size"],
             "ZIP records the entire original TAR extent")
        (output / "original-manifest.json").write_bytes(manifest_raw)
        (output / "original-SHA256SUMS").write_bytes(sums)
        selected = sorted(path for path, row in members.items() if row["kind"] == "file"
            and (any(path.endswith("/"+suffix) for suffix in contract["required_suffixes"])
                 or any(path.startswith(prefix) for prefix in contract["selected_prefixes"])))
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


def framed(raw, magic):
    at, rows = 0, []
    while at < len(raw):
        need(at + 16 <= len(raw), "entire original frame header")
        actual_magic, count = struct.unpack_from("<8sQ", raw, at)
        need(actual_magic == magic and 32 <= count <= 1 << 20
             and at + 16 + count <= len(raw), "whole bounded original frame")
        body = raw[at + 16:at + 16 + count]
        rows.append(body)
        at += 16 + count
    need(at == len(raw), "all original framed bytes consumed through EOF")
    return rows


def differences(output, archive_proof):
    members = archive_proof["complete_selected_members"]
    base = "runner-temp/hia-scoped-positive64-boundaries/evidence/boundary-execution/"
    actual = [path for path in members if path.startswith(base + "populations/parent88/native/")
              and path.endswith("/observations.json")]
    need(len(actual) == 1, "exact one original native case retained before the first failure")
    observation_name = actual[0]
    folder = observation_name.rsplit("/", 1)[0]
    def read(name):
        raw = (output / "complete-members" / name).read_bytes()
        need(identity(raw) == members[name], "entire selected member rechecked before diagnosis")
        return raw
    observation_raw = read(observation_name)
    observation = parse_json(observation_raw)
    events_name, objects_name = folder + "/events.json", folder + "/owner-objects.json"
    events, objects = parse_json(read(events_name)), parse_json(read(objects_name))
    requests_name, responses_name = (folder + "/transport/requests.frames.bin",
                                     folder + "/transport/responses.frames.bin")
    requests, responses = framed(read(requests_name), b"HTOWNR01"), framed(read(responses_name), b"HTOWNS01")
    frames = observation["frames"]
    exchanges = [row for row in events if row["kind"] == "exchange"]
    need(len(frames) == len(requests) == len(responses) == len(exchanges)
         and [row["frame"] for row in frames] == list(range(1, len(frames) + 1)),
         "every complete actual frame in observation, raw transport and event order")
    mismatches, frame_rows = [], []
    for index, (row, request, response, event) in enumerate(zip(frames, requests, responses, exchanges), 1):
        need(row["frame"] == event["frame"] == index
             and row["request_sha256"] == event["request_sha256"] == identity(request)["sha256"]
             and row["response_sha256"] == event["response_sha256"] == identity(response)["sha256"]
             and event["request_bytes"] == len(request) and event["response_bytes"] == len(response),
             "every complete actual frame is joined to its observed label and event")
        need(request[:8] == b"HTORCH03" and response[:8] == b"HTORSP03"
             and struct.unpack_from("<Q", response, 8)[0] == 3,
             "all actual public protocol frame headers")
        commands, total, reserved = struct.unpack_from("<3Q", request, 8)
        need(total == len(request) and reserved == 0 and 32 + 64 * commands <= len(request)
             and row["commands"] == commands, "all whole actual request command extents")
        count, status = struct.unpack_from("<2Q", response, 16)
        need(status == row["observed_status"] and
             (count == 0 and len(response) == 32 if status else count == commands),
             "actual observed refusal bytes retain complete empty response")
        result = dict(status="ACTUAL_BOUNDARY_FRAME", frame=index, label=row["label"],
                      expected_status=row["expected_status"], observed_status=status,
                      request=identity(request), response=identity(response),
                      complete_request_hex=request.hex(), complete_response_hex=response.hex())
        frame_rows.append(result)
        print(json.dumps(result, sort_keys=True, separators=(",", ":")), flush=True)
        if row["expected_status"] != status:
            mismatches.append(result)
    need(len(mismatches) == 1 and mismatches[0]["label"] == "legacy-family-218-refusal"
         and mismatches[0]["expected_status"] == 7 and mismatches[0]["observed_status"] == 9,
         "the exact original failure remains a status mismatch")
    mismatch = mismatches[0]
    index = mismatch["frame"]
    request = requests[index - 1]
    command = struct.unpack_from("<8Q", request, 32)
    need(len(request) == 96 and command[0:3] == (218, 1, 1) and command[5:] == (1, 0, 0),
         "the entire original opcode218 request remains unchanged")
    all_owners = {}
    for digest, row in objects.items():
        name = folder + "/" + row["file"]
        raw = read(name)
        need(identity(raw) == dict(bytes=row["compressed_bytes"],sha256=row["compressed_sha256"])
             and row["sha256"] == digest, "every complete original compressed Owner")
        decoded = gzip.decompress(raw)
        need(identity(decoded) == dict(bytes=row["bytes"],sha256=digest),
             "every original Owner decompressed fully through gzip CRC and EOF")
        all_owners[digest] = decoded
    owners = observation["owners"]
    event_owners = [{key: value for key, value in row.items() if key != "kind"}
                    for row in events if row["kind"] == "owner"]
    need(owners == event_owners and all(row["sha256"] in all_owners
         and row["length"] == len(all_owners[row["sha256"]]) and row["live"] == 1 for row in owners),
         "every actual complete Owner occurrence joins the whole event stream")
    before = [row for row in owners if row["label"] == mismatch["label"] + "-before"]
    need(len(before) == 1 and before[0]["frame"] == index - 1, "actual immediate pre-refusal Owner")
    after = [row for row in owners if row["label"] == mismatch["label"] + "-after"]
    need(after == [], "the original failed assertion captured no post-refusal Owner")
    before = before[0]
    owner = all_owners[before["sha256"]]
    (output / "complete-failure-pre-owner.bin").write_bytes(owner)
    base_address, tag = 139264, 1 << 63
    def q(offset):
        need(0 <= offset <= len(owner) - 8, "whole physical Owner word within actual extent")
        return struct.unpack_from("<Q", owner, offset)[0]
    slots, pool = q(base_address + 16), q(base_address + 24)
    pool_start = base_address + 144 + 552 * slots
    need(0 < slots <= 4096 and pool_start + pool == len(owner), "entire physical Owner extent")
    handle = command[3]
    slot = handle & 0xffffff
    need(handle >> 24 & 255 == 1 and 0 < slot <= slots, "actual public Tensor handle")
    public_at = base_address + 128 + (slot - 1) * 64
    public = struct.unpack_from("<8Q", owner, public_at)
    need(public[0] == handle >> 32 and public[1] == 1, "live original public generation")
    node = public[6]
    need(0 < node < q(8), "allocated original descriptor")
    page = q(4096 + (node >> 8) * 8)
    need(page & tag, "original descriptor in actual Owner arena")
    descriptor_at = pool_start + (page & (tag - 1)) + (node & 255) * 672
    need(descriptor_at + 672 <= len(owner), "complete original descriptor extent")
    descriptor = struct.unpack_from("<84Q", owner, descriptor_at)
    physical = dict(request_command=list(command), public_handle=handle, public_row=list(public),
                    descriptor_node=node, descriptor_offset=descriptor_at,
                    complete_descriptor_words=list(descriptor), owner=identity(owner),
                    owner_pointer=before["pointer"], owner_slots=slots, owner_pool=pool,
                    observed_before=before, observed_after=None,
                    failed_request_rollback_not_inferred=True)
    write_json(output / "complete-failure-physical-observation.json", physical)
    print(json.dumps(dict(status="ACTUAL_BOUNDARY_FAILURE_PHYSICAL_STATE", **physical),
                     sort_keys=True, separators=(",", ":")), flush=True)
    chunk_bytes = 32768
    for offset in range(0, len(owner), chunk_bytes):
        chunk = owner[offset:offset + chunk_bytes]
        print(json.dumps(dict(status="ACTUAL_COMPLETE_FAILURE_PRE_OWNER_CHUNK",
            whole_owner=identity(owner), offset=offset, bytes=len(chunk), hex=chunk.hex()),
            sort_keys=True,separators=(",",":")),flush=True)
    for name, raw in ((observation_name,observation_raw),(events_name,read(events_name)),
                      (objects_name,read(objects_name))):
        print(json.dumps(dict(status="ACTUAL_COMPLETE_BOUNDARY_OBSERVATION_TEXT",
            member=name, identity=identity(raw), entire_text=raw.decode("utf-8")),
            sort_keys=True,separators=(",",":")),flush=True)
    write_json(output / "all-complete-actual-frames.json", frame_rows)
    return dict(observation_member=observation_name, actual_frames=len(frames),
        complete_raw_request_stream=members[requests_name],complete_raw_response_stream=members[responses_name],
        all_owner_objects=len(objects), all_owner_occurrences=len(owners), status_mismatches=mismatches,
        physical_failure=physical, complete_pre_owner_chunks=(len(owner)+chunk_bytes-1)//chunk_bytes,
        complete_pre_owner=identity(owner),diagnostic_only=True,
        candidate_qualification_promoted=False)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--zip", type=Path, required=True)
    args = parser.parse_args()
    contract_path = Path(__file__).with_name("source-contract.json")
    contract_raw = contract_path.read_bytes()
    contract = parse_json(contract_raw)
    output, zip_path = args.output.absolute(), args.zip.absolute()
    need(not output.exists() and not zip_path.exists(), "fresh diagnostic destinations")
    output.mkdir(parents=True)
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    (output / "source-contract.json").write_bytes(contract_raw)
    (output / "reader-source.py").write_bytes(Path(__file__).read_bytes())
    token = os.environ.pop("GITHUB_TOKEN")
    run = api_json(contract, "/actions/runs/" + str(contract["run_id"]), token,
                   output / "official-original-run.json")
    artifact = api_json(contract, "/actions/artifacts/" + str(contract["artifact_id"]), token,
                        output / "official-original-artifact.json")
    need(run["id"] == contract["run_id"] and run["head_sha"] == contract["run_head"]
         and run["path"] == contract["workflow_path"]
         and run["status"] == "completed" and run["conclusion"] == "failure",
         "the exact actual failed boundary run remains failed")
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
    observed = differences(output, archive_proof)
    result = dict(status="PASS_COMPLETE_FAILED_BOUNDARY_EVIDENCE_RECOVERY",
        qualification="failed-run-observation-diagnosis-only", original_run=contract["run_id"],
        original_run_remains="failure", original_head=contract["run_head"],
        artifact_id=contract["artifact_id"], zip=zip_proof, archive=archive_proof,
        all_actual_differences=observed, candidate_completion_credit=0,
        public_native_declarations_qualified=0, public_derivatives_qualified=0,
        public_subsystems_qualified=0)
    write_json(output / "recovery-result.json", result)
    print(json.dumps({**result,"archive":{key:value for key,value in archive_proof.items()
        if key != "complete_selected_members"}}, sort_keys=True, separators=(",",":")), flush=True)


if __name__ == "__main__":
    main()
