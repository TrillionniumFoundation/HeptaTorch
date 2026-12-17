#!/usr/bin/env python3
"""Read every failed DEVICE archive byte and every actual lifecycle callback word."""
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
import urllib.error
import urllib.parse
import urllib.request
import zipfile


def need(ok, reason):
    if not ok:
        raise AssertionError("original device observation recovery: " + reason)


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
        "User-Agent": "HeptaTorch-original-device-observation-recovery"})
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
        need(sums == (contract["tar_sha256"] + "  native-evidence.tar\n"
                      + hashlib.sha256(manifest_raw).hexdigest() + "  manifest.json\n").encode("ascii"),
             "both original exact checksum lines")
        need(archive.getinfo("native-evidence.tar").file_size == manifest["archive"]["size"],
             "ZIP records the entire original TAR extent")
        (output / "original-manifest.json").write_bytes(manifest_raw)
        (output / "original-SHA256SUMS").write_bytes(sums)
        for prefix in contract["required_prefixes"]:
            normalized(prefix)
            need(any(path.startswith(prefix+"/") and row["kind"] == "file"
                     for path,row in members.items()), "entire actual lifecycle subtree is present")
        for path in contract["required_members"]:
            need(path in members and members[path]["kind"] == "file",
                 "every additional complete actual collection file is present: "+path)
        selected = sorted(path for path, row in members.items() if row["kind"] == "file"
            and (any(path.endswith("/"+suffix) for suffix in contract["required_suffixes"])
                 or any(path.startswith(prefix+"/") for prefix in contract["required_prefixes"])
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


def observation_rows(path, expected):
    raw = path.read_bytes()
    need(identity(raw) == expected and raw.endswith(b"\n"), "entire unchanged observation stream")
    lines = raw.splitlines(keepends=True)
    need(len(lines) == 43688 and all(line.endswith(b"\n") for line in lines),
         "all43688 actual rows retained without selection")
    rows = [parse_json(line) for line in lines]
    need([row["index"] for row in rows] == list(range(43688))
         and all(row["request"]["index"] == index for index, row in enumerate(rows)),
         "complete actual original ordering")
    return raw, lines, rows


def differences(output, archive_proof):
    members = archive_proof["complete_selected_members"]
    references = [path for path in members if path.endswith("/device-value-python-rows.jsonl")]
    captures = [path for path in members if path.endswith("/device-object-rows.jsonl")]
    need(len(references) == 1 and 1 <= len(captures) <= 4,
         "one whole fresh actual reference and every produced native capture")
    ref_name = references[0]
    ref_raw, ref_lines, reference = observation_rows(output / "complete-members" / ref_name, members[ref_name])
    result = []
    for name in sorted(captures):
        raw, lines, actual = observation_rows(output / "complete-members" / name, members[name])
        argument_differences, outcome_differences, snapshot_differences = [], [], []
        for index, (left, right) in enumerate(zip(reference, actual)):
            need(set(left) == set(right) ==
                 {"index","request","arguments","outcome","warnings","snapshots"}
                 and left["request"] == right["request"], "all actual complete input recipe envelopes")
            if left["arguments"] != right["arguments"]:
                row = dict(status="ACTUAL_DEVICE_ARGUMENT_DIFFERENCE",
                    index=index, reference_member=ref_name, candidate_member=name,
                    reference_line=identity(ref_lines[index]), candidate_line=identity(lines[index]),
                    actual_reference_raw_json=ref_lines[index].decode("ascii"),
                    actual_candidate_raw_json=lines[index].decode("ascii"))
                argument_differences.append(row)
                print(json.dumps(row, sort_keys=True, separators=(",",":")), flush=True)
            def semantic_outcome(value):
                # Diagnostic classification only: all original tracebacks remain in complete files.
                if value["kind"] == "raised":
                    return dict(kind=value["kind"], exception={key:item
                        for key,item in value["exception"].items() if key != "traceback"})
                return value
            if semantic_outcome(left["outcome"]) != semantic_outcome(right["outcome"]):
                row = dict(index=index, reference=left["outcome"], candidate=right["outcome"])
                outcome_differences.append(row)
                print(json.dumps(dict(status="ACTUAL_DEVICE_NON_TRACE_OUTCOME_DIFFERENCE",
                    candidate_member=name, **row), sort_keys=True, separators=(",",":")), flush=True)
            if left["snapshots"] != right["snapshots"]:
                snapshot_differences.append(dict(index=index, reference=left["snapshots"],candidate=right["snapshots"]))
        item = dict(candidate_member=name, complete_candidate=identity(raw),
            complete_reference=identity(ref_raw), complete_rows=43688,
            argument_differences=argument_differences, non_trace_outcome_differences=outcome_differences,
            complete_snapshot_differences=snapshot_differences)
        result.append(item)
    write_json(output / "all-complete-capture-differences.json", result)
    summaries = [dict(candidate_member=row["candidate_member"], complete_rows=row["complete_rows"],
        complete_candidate=row["complete_candidate"], complete_reference=row["complete_reference"],
        argument_differences=len(row["argument_differences"]),
        argument_difference_indices=[item["index"] for item in row["argument_differences"]],
        non_trace_outcome_differences=len(row["non_trace_outcome_differences"]),
        snapshot_differences=len(row["complete_snapshot_differences"])) for row in result]
    for member in members:
        if member.endswith("/device-object-report.json") or member.endswith("/device-value-python-report.json"):
            report = parse_json((output / "complete-members" / member).read_bytes())
            print(json.dumps(dict(status="ACTUAL_COMPLETE_DEVICE_CAPTURE_METADATA",member=member,
                identity=members[member], process=report.get("process"), primary_requests=report.get("primary_requests"),
                actual_primary_attempted=report.get("actual_primary_attempted"),
                actual_native_calls=report.get("actual_native_calls"),
                observations_written=report.get("observations_written")),sort_keys=True,separators=(",",":")),flush=True)
    return dict(complete_reference_member=ref_name, full_reference_rows=43688,
                complete_capture_count=len(captures), captures=summaries,
                full_differences=identity((output / "all-complete-capture-differences.json").read_bytes()),
                diagnostic_only=True, candidate_qualification_promoted=False)



def lifecycle(output, archive_proof, contract):
    """Decode original bytes only; do not load the archived Python, HIA or ELF."""
    members = archive_proof["complete_selected_members"]
    root = output / "complete-members"
    prefix = contract["lifecycle_prefix"]
    observed = prefix+"/observed"
    def raw(path):
        need(path in members, "complete requested historical file is retained: "+path)
        value = (root / path).read_bytes()
        need(identity(value) == members[path], "full original file identity at diagnostic use")
        return value
    def document(path):
        return parse_json(raw(path))
    def journal(path):
        value = raw(path)
        need(not value or value.endswith(b"\n"), "whole original JSON journal through newline EOF")
        lines = value.splitlines(keepends=True)
        need(all(line.endswith(b"\n") for line in lines), "all complete original JSON lines")
        return value, lines, [parse_json(line) for line in lines]
    report = document(observed+"/operational-report.json")
    need(report["schema"] == "heptatorch.public-device-object.operational-controls.v1"
         and report["status"] == "PASS_REAL_TWO_CONTEXT_LIFETIMES_AND_ALL_OPERATIONAL_CONTROLS"
         and report["actual_contexts"] == 2 and report["actual_control_operations"] == 39
         and report["complete_partial_context_failures"] == 6
         and report["complete_constructor_controls"] == 4,
         "the complete original producer finished all39 controls before the reader failed")
    retained = {path[len(observed)+1:]:fact for path,fact in members.items()
                if path.startswith(observed+"/") and path != observed+"/operational-report.json"}
    need(retained == report["retained_outputs"],
         "every actual operational file and its entire byte identity, without an omitted or extra file")
    operation_raw, operation_lines, operations = journal(observed+"/operations.jsonl")
    need(len(operations) == len(contract["operation_labels"]) == 39
         and [row["index"] for row in operations] == list(range(39))
         and [row["label"] for row in operations] == contract["operation_labels"],
         "all39 complete actual operation records in their original fixed order")
    for index,row in enumerate(operations):
        need(set(row) == {"index","label","before","after","outcome"}
             and set(row["before"]) == set(row["after"]) == {"first","second"},
             "every original operation envelope and both complete native cursors")
        print(json.dumps(dict(status="ACTUAL_COMPLETE_LIFECYCLE_OPERATION",
            index=index, label=row["label"], member=observed+"/operations.jsonl",
            line_identity=identity(operation_lines[index]),
            actual_raw_json=operation_lines[index].decode("ascii")),
            sort_keys=True,separators=(",",":")),flush=True)
    collection_name = contract["collection_member"]
    collection = document(collection_name)
    need(collection["schema"] == "heptatorch.public-device-object.actual-collection.v1"
         and collection["status"] == "COMPLETE_ALL43688_TWICE_AND_TWO_CONTEXT_CONTROLS"
         and collection["primary_requests"] == 2*43688
         and collection["actual_object_child_processes"] == 3
         and collection["actual_host_compile_processes"] == 1
         and len(collection["captures"]) == 2,
         "all original two full public populations and the actual lifecycle child")
    stdout,stderr = raw(prefix+"/stdout.raw"),raw(prefix+"/stderr.raw")
    stdout_expected = (json.dumps(dict(status=report["status"],actual_contexts=2,
        actual_control_operations=39,complete_partial_context_failures=6),
        sort_keys=True,separators=(",",":"))+"\n").encode("ascii")
    need(stdout == stdout_expected and stderr == b""
         and collection["lifecycle"]["stdout"] == identity(stdout),
         "whole actual original child stdout and zero stderr, without executing it again")
    owner_raw = raw(prefix+"/owner.json")
    owner = parse_json(owner_raw)
    receipt = collection["lifecycle"]["receipt"]
    added = {"supervisor_returncode","receipt_sha256"}
    need(type(owner) is dict and type(receipt) is dict
         and not (set(owner) & added) and set(receipt) == set(owner) | added
         and type(receipt["supervisor_returncode"]) is int
         and receipt["supervisor_returncode"] == 0
         and receipt["receipt_sha256"] == identity(owner_raw)["sha256"]
         and all(receipt[key] == value for key,value in owner.items()),
         "every complete saved owner field and exactly the two original run_owned return fields")
    need(owner["status"] == "OWNED_PROCESS_COMPLETED"
         and type(owner["returncode"]) is int and owner["returncode"] == 0
         and owner["cleanup"]["complete"] is True
         and owner["exit_observed_before_deadline"] is True,
         "whole original completed_owner success and cleanup predicates remain required")
    source = contract["source_members"]
    header = raw(source["header"]).decode("ascii")
    source_hia = raw(source["device_hia"]).decode("ascii")
    exported_hia = raw(source["object_hia"]).decode("ascii")
    def whole_function(text,name):
        pattern = r"^fn "+re.escape(name)+r"\([^\n]*\n[\s\S]*?^end\n"
        matches = list(re.finditer(pattern,text,re.MULTILINE))
        need(len(matches) == 1, "one complete fixed source function: "+name)
        return matches[0].group(0)
    property_source = whole_function(source_hia,"heptatorch_device_property")
    valid_source = whole_function(source_hia,"htdevice_valid_descriptor")
    need(property_source == whole_function(exported_hia,"heptatorch_device_property")
         and valid_source == whole_function(exported_hia,"htdevice_valid_descriptor"),
         "complete original device descriptor functions are unchanged in the actual object image source")
    matches = re.findall(r"\bHTDEVICE_DESCRIPTOR\s*=\s*([0-9]+)\b",header)
    need(len(matches) == 1, "one exact documented public ABI descriptor status")
    descriptor_status = int(matches[0])
    refused = re.search(r"^block bad_descriptor\(\)\n"
        r"  (?P<word>v[0-9]+):u64 = const\(\) \{\"value\":(?P<value>[0-9]+)\}\n"
        r"  ret\((?P=word)\)\n",property_source,re.MULTILINE)
    need(refused is not None, "entire fixed HIA invalid-descriptor return block")
    source_word = int(refused["value"])
    need(source_word == descriptor_status << 32,
         "whole fixed header and HIA invalid-descriptor packing agree")
    reader_source = raw(source["reader"]).decode("ascii")
    reader_matches = re.findall(r'if label == "constructor-control-invalid-descriptor" and a == U64:\n'
        r'        +need\(b == c == 0 and value == ([0-9]+) << 32,',reader_source)
    need(len(reader_matches) == 1, "one complete original failing reader comparison")
    original_reader_word = int(reader_matches[0]) << 32
    source_proof = dict(header=members[source["header"]],
        complete_device_source=members[source["device_hia"]],
        complete_object_source=members[source["object_hia"]],
        complete_original_reader=members[source["reader"]],
        documented_descriptor_status=descriptor_status,
        fixed_HIA_invalid_descriptor_word_decimal=str(source_word),
        original_reader_required_word_decimal=str(original_reader_word),
        complete_descriptor_validation=valid_source,complete_property_function=property_source,
        source_only_projection=True)
    write_json(output / "complete-fixed-descriptor-source.json",source_proof)
    print(json.dumps(dict(status="COMPLETE_FIXED_DESCRIPTOR_SOURCE_CONTRACT",**source_proof),
        sort_keys=True,separators=(",",":")),flush=True)
    traces,invalid = {},[]
    u64 = (1 << 64)-1
    for name in ("first","second"):
        folder = observed+"/"+name+"-native"
        trace_name = folder+"/device-calls.raw"
        trace = raw(trace_name)
        need(len(trace) % 56 == 0, "every complete little-endian seven-word native callback")
        words = list(struct.iter_unpack("<7Q",trace))
        event_raw,event_lines,events = journal(folder+"/state-events.jsonl")
        close = document(folder+"/native-close.json")
        need(close["schema"] == "heptatorch.public-device-object.native-lifetime.v1"
             and close["status"] == "CLOSED_COMPLETE_REAL_NATIVE_DEVICE_HANDLE"
             and close["actual_native_calls"] == len(words)
             and close["actual_state_events"] == len(events)
             and close["actual_dlopen_calls"] == close["actual_dlclose_calls"] == 1
             and close["actual_dlsym_export_calls"] == 16
             and report["complete_final_cursors"][name] == [len(words),len(events)],
             "every complete real native lifetime count and final cursor")
        by_export = dict.fromkeys(contract["native_exports"],0)
        need(len(by_export) == 16, "all sixteen exact original native symbols")
        cursor,event_cursor = 0,0
        records = []
        def consume(end,event_end,case,label):
            nonlocal cursor,event_cursor
            need(type(end) is int and cursor <= end <= len(words)
                 and type(event_end) is int and event_cursor <= event_end <= len(events),
                 "complete monotone original operation extents")
            while cursor < end:
                row = words[cursor]
                actual_case,position,selector,a,b,c,value = row
                need(actual_case == case and position == cursor and selector < 8,
                     "all original native record positions, actual case tags and selector domain")
                encoded = trace[56*cursor:56*(cursor+1)]
                item = dict(status="ACTUAL_COMPLETE_LIFECYCLE_CALLBACK",native=name,label=label,
                    member=trace_name,record_index=cursor,byte_offset=56*cursor,
                    raw_hex=encoded.hex(),u64_decimal=[str(word) for word in row],
                    case_decimal=str(actual_case),position=position,selector=selector,
                    argument_decimal=[str(a),str(b),str(c)],actual_word_decimal=str(value))
                by_export[contract["native_exports"][8+selector]] += 1
                records.append(item)
                print(json.dumps(item,sort_keys=True,separators=(",",":")),flush=True)
                if label == "constructor-control-invalid-descriptor" and selector == 4 and a == u64:
                    invalid.append(dict(native=name,record_index=cursor,member=trace_name,
                        raw_hex=encoded.hex(),u64_decimal=[str(word) for word in row],
                        selector=selector,argument_decimal=[str(a),str(b),str(c)],
                        actual_word_decimal=str(value),actual_status=value >> 32,
                        actual_payload=value & 0xffffffff,
                        zero_unused_words=(b == c == 0),
                        matches_complete_fixed_HIA_source=(value == source_word),
                        matches_original_reader=(value == original_reader_word)))
                cursor += 1
            while event_cursor < event_end:
                row = events[event_cursor]
                need(set(row) == {"index","case","kind","fields"}
                     and row["index"] == event_cursor and row["case"] == case,
                     "every complete original state event and operation tag")
                print(json.dumps(dict(status="ACTUAL_COMPLETE_LIFECYCLE_STATE_EVENT",
                    native=name,label=label,member=folder+"/state-events.jsonl",
                    line_index=event_cursor,line_identity=identity(event_lines[event_cursor]),
                    actual_raw_json=event_lines[event_cursor].decode("ascii")),
                    sort_keys=True,separators=(",",":")),flush=True)
                event_cursor += 1
        initial = operations[0]["before"][name]
        need(initial == [1,0], "one whole original context admission callback before operation0")
        consume(*initial,u64,"initial-context")
        for operation in operations:
            need(operation["before"][name] == [cursor,event_cursor],
                 "every exact actual operation starts at both previous cursors")
            consume(*operation["after"][name],operation["index"],operation["label"])
        need(cursor == len(words) and event_cursor == len(events)
             and by_export == close["by_export"],
             "complete raw and event EOF and every original per-export count")
        maps = {label:identity(raw(folder+"/maps-"+label+".txt"))
                for label in ("before","loaded","after")}
        need(close["complete_maps"] == maps,
             "all complete original map snapshots, retained as historical evidence only")
        path = output / ("complete-"+name+"-lifecycle-callbacks.jsonl")
        path.write_text("".join(json.dumps(row,sort_keys=True,separators=(",",":"))+"\n"
                                for row in records),encoding="ascii")
        traces[name] = dict(complete_raw=identity(trace),actual_native_calls=len(words),
            complete_state_events=identity(event_raw),actual_state_events=len(events),
            complete_close=close,by_export=by_export,complete_maps=maps,
            complete_decoded_callbacks=identity(path.read_bytes()),
            every_raw_callback_printed=True,every_state_event_printed=True)
    need(len(invalid) == 1, "exactly one actual invalid-descriptor ABI callback in all39 controls")
    print(json.dumps(dict(status="ACTUAL_INVALID_DESCRIPTOR_CALLBACK_DIAGNOSIS",
        original_run_remains="failure",complete_callback=invalid[0],
        complete_fixed_source=source_proof),sort_keys=True,separators=(",",":")),flush=True)
    result = dict(schema="heptatorch.device-lifecycle-failure-recovery.v1",
        status="OBSERVED_COMPLETE_ORIGINAL39_AND_ALL_NATIVE_CALLBACK_WORDS",
        complete_actual_operational_report=report,complete_operations=operations,
        complete_operation_file=identity(operation_raw),complete_native_traces=traces,
        actual_invalid_descriptor_callbacks=invalid,complete_original_process_receipt=owner,
        complete_stdout=identity(stdout),complete_stderr=identity(stderr),
        complete_fixed_source=source_proof,complete_original_collection=collection,
        original_run_remains="failure",historical_process_maps_are_not_current_runner_identity=True,
        source_or_ELF_executed=False,original_live_reader_reclassified=False,
        native_qualification_promoted=False,public_qualification="HOLD")
    write_json(output / "complete-lifecycle-diagnosis.json",result)
    return dict(complete_actual_operations=39,complete_actual_native_traces=traces,
        actual_invalid_descriptor_callbacks=invalid,
        complete_diagnosis=identity((output / "complete-lifecycle-diagnosis.json").read_bytes()),
        fixed_source=identity((output / "complete-fixed-descriptor-source.json").read_bytes()),
        original_run_remains="failure",native_qualification_promoted=False)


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
    jobs = api_json(contract, "/actions/runs/" + str(contract["run_id"])+"/jobs?per_page=100", token,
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
         "the exact actual failed object run remains failed")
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
    lifecycle_proof = lifecycle(output, archive_proof, contract)
    result = dict(status="PASS_COMPLETE_FAILED_DEVICE_LIFECYCLE_EVIDENCE_RECOVERY",
        qualification="failed-run-observation-diagnosis-only", original_run=contract["run_id"],
        original_run_remains="failure", original_head=contract["run_head"],
        artifact_id=contract["artifact_id"], zip=zip_proof, archive=archive_proof,
        all_actual_differences=observed, complete_actual_lifecycle=lifecycle_proof,
        archived_code_executed=False, original_live_reader_reclassified=False,
        candidate_completion_credit=0,
        public_native_declarations_qualified=0, public_derivatives_qualified=0,
        public_subsystems_qualified=0)
    write_json(output / "recovery-result.json", result)
    print(json.dumps(result, sort_keys=True, separators=(",",":")), flush=True)


if __name__ == "__main__":
    main()
