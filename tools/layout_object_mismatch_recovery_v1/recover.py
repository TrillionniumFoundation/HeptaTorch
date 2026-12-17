#!/usr/bin/env python3
"""Recover every authentic object mismatch from the complete fixed failed artifact."""
import argparse
import base64
from collections import Counter
from decimal import Decimal
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import struct
import sys
import tarfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib

def need(ok, reason):
    if not ok:
        raise AssertionError("saved layout object mismatch recovery: " + reason)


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
        "User-Agent": "HeptaTorch-original-layout-serialization-recovery"})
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
         and manifest["source_roots"] == contract["source_roots"],
         "complete original archive manifest and all three exact original roots")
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
    need(sum(row["size"] for row in members.values()
             if row["kind"] == "file" and "hardlink_to" not in row) == contract["full_payload_bytes"],
         "the exact full regular-file payload census from the actual original archive readback")
    need(len(set(contract["selected_data"].values())) == len(contract["selected_data"]),
         "distinct complete selected original data members")
    for name, selected in contract["selected_data"].items():
        need(len(normalized(name).parts) == 1
             and selected in members and members[selected]["kind"] == "file",
             "each fixed selected original data name maps to one entire ordinary file: " + name)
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
        wanted = set(contract["zip_members"])
        need(wanted == {"native-evidence.tar", "manifest.json", "SHA256SUMS"},
             "the actual failed producer archived exactly its three documented bundle files")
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
        destinations = {path: output / "selected" / name
                        for name, path in contract["selected_data"].items()}
        for path in contract["source_pins"]:
            destinations[path] = output / "original-sources" / Path(path.removeprefix("workspace/"))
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
    return dict(archive=whole, members=len(members),
                full_payload_bytes=contract["full_payload_bytes"],
                source_file_count=len(contract["source_pins"]),
                materialized_file_count=len(destinations),
                selected_files={name:dict(member=path,
                    identity=dict(bytes=members[path]["size"], sha256=members[path]["sha256"]),
                    mode=members[path]["mode"], hardlink_to=members[path].get("hardlink_to"))
                    for name,path in contract["selected_data"].items()},
                complete_source_files={path:dict(identity=pin, mode=members[path]["mode"])
                    for path,pin in contract["source_pins"].items()},
                all_regular_members_read_through_eof=True, all_links_checked_without_following=True,
                zip_crc_and_whole_tar_through_eof=True,
                manifest=identity(manifest_raw), checksums=identity(sums))


def canonical(value):
    def json_value(current):
        if type(current) is dict:
            result = {}
            for key, item in current.items():
                need(type(key) in (str, int),
                     "only original JSON string keys or exact integer recipe indices")
                name = str(key) if type(key) is int else key
                need(name not in result,
                     "integer recipe keys map one-to-one to canonical decimal JSON names")
                result[name] = json_value(item)
            return result
        if type(current) in (list, tuple):
            return [json_value(item) for item in current]
        need(type(current) in (type(None), bool, int, float, str),
             "only complete original JSON values are compared")
        return current
    return json.dumps(json_value(value), sort_keys=True, separators=(",", ":"), allow_nan=False)


def fixed_module(path, expected, name):
    # Execute only an exactly pinned source in the current Git checkout.
    # No file under the recovered archive directory is imported or compiled.
    raw = path.read_bytes()
    need(identity(raw) == expected, "complete fixed repository pure-comparison source")
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "fixed repository source unchanged during import")
    return module


def differences(left, right, path=""):
    if type(left) is not type(right):
        return [dict(path=path, reference=left, candidate=right, reason="type")]
    if isinstance(left, dict):
        answer = []
        for key in sorted(set(left) | set(right)):
            location = path + "/" + str(key).replace("~", "~0").replace("/", "~1")
            if key not in left or key not in right:
                answer.append(dict(path=location, reference_present=key in left,
                    candidate_present=key in right, reference=left.get(key), candidate=right.get(key),
                    reason="key"))
            else:
                answer += differences(left[key], right[key], location)
        return answer
    if isinstance(left, list):
        answer = []
        if len(left) != len(right):
            answer.append(dict(path=path, reference_length=len(left), candidate_length=len(right),
                               reason="length"))
        for index, (a, b) in enumerate(zip(left, right)):
            answer += differences(a, b, path + "/" + str(index))
        return answer
    return [] if left == right else [dict(path=path, reference=left, candidate=right, reason="value")]


def object_rows(contract, output, archive_proof):
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "pure saved-data diagnostic never imports Torch")
    selected = output / "selected"
    raw_files = {name: (selected / name).read_bytes() for name in contract["selected_data"]}
    for name, raw in raw_files.items():
        need(identity(raw) == archive_proof["selected_files"][name]["identity"],
             "all authenticated selected data remains unchanged")
    producer = parse_json(raw_files["producer-report.json"])
    conclusion = parse_json(raw_files["object-readback.json"])
    observation = parse_json(raw_files["candidate-report.json"])
    actual = parse_json(raw_files["actual-reference.json"])
    bindings = parse_json(raw_files["candidate-bindings.json"])
    identities = parse_json(raw_files["candidate-identities.json"])
    receipt = parse_json(raw_files["capture-owner.json"])
    owned = producer["cold"][0]["actual"]
    need(producer["schema"] == "heptatorch.public-layout-memory-format.build.v1"
         and producer["status"] == "FAIL_INCOMPLETE_PUBLIC_LAYOUT_MEMORY_FORMAT_OBJECT_GATE"
         and len(producer["cold"]) == 1
         and producer["cold"][0]["qualification"] == conclusion,
         "the actual first complete object comparison is exactly the saved failed producer")
    need(conclusion["schema"] == "heptatorch.public-layout-memory-format.object-readback.v1"
         and conclusion["status"] == "FAIL_COMPLETE_LAYOUT_MEMORY_FORMAT_OBJECT_DIFFERENCES"
         and conclusion["complete_actual_report"] == observation
         and conclusion["complete_object_requests"] == contract["complete_candidate_rows"]
         and conclusion["complete_original_reference_rows"] == contract["complete_reference_rows"]
         and conclusion["reader_native_executed"] is False
         and conclusion["reader_Torch_executed"] is False
         and conclusion["reader_unpickled_data"] is False,
         "the entire original pure readback, including all differences, is retained")
    need(observation["status"] == "OBSERVED_COMPLETE6773_LAYOUT_MEMORY_FORMAT_OBJECTS_AND_LIFETIMES"
         and observation["actual_object_requests"] == contract["complete_candidate_rows"]
         and observation["complete_reference_requests"] == contract["complete_reference_rows"]
         and observation["expected_values_loaded_by_candidate"] is False
         and observation["process"]["pid"] == owned["qualification_pid"]
         and producer["cold"][0]["actual_argv"] == observation["process"]["argv"]
         and raw_files["capture-stderr.raw"] == b"",
         "one complete real capture belongs to its actual successful supervised process")
    need(owned["status"] == "OWNED_PROCESS_COMPLETED"
         and type(owned["returncode"]) is int and owned["returncode"] == 0
         and owned["cleanup"]["complete"] is True
         and owned["exit_observed_before_deadline"] is True
         and owned["supervisor_returncode"] == 0
         and owned["receipt_sha256"] == identity(raw_files["capture-owner.json"])["sha256"]
         and all(key in owned and owned[key] == value for key, value in receipt.items())
         and producer["cold"][0]["actual_stdout"] == identity(raw_files["capture-stdout.raw"]),
         "the complete unchanged original completed_owner exit/cleanup/receipt/stdout predicates")
    need(set(actual) == {"cpp_rows", "python_rows", "python_bindings"}
         and len(actual["cpp_rows"]) == 24
         and len(actual["python_rows"]) == contract["complete_reference_rows"],
         "all actual original CPP and Python reference observations remain present")
    streams = {}
    for name, count in (("reference-rows.jsonl", contract["complete_reference_rows"]),
                        ("candidate-rows.jsonl", contract["complete_candidate_rows"])):
        raw = raw_files[name]
        lines = raw.splitlines(keepends=True)
        need(raw.endswith(b"\n") and len(lines) == count and all(line.endswith(b"\n") for line in lines),
             "the entire unchanged raw observation stream and final LF")
        values = [parse_json(line) for line in lines]
        need(len({row["index"] for row in values}) == count,
             "all saved observation indices are unique")
        streams[name] = (lines, values)
    reference_lines, reference_rows = streams["reference-rows.jsonl"]
    candidate_lines, candidate_rows = streams["candidate-rows.jsonl"]
    need(reference_rows == actual["python_rows"],
         "all7043 raw actual rows exactly equal the native parent's retained actual-reference input")
    need(identity(raw_files["candidate-rows.jsonl"]) == observation["output_files"]["object-rows.jsonl"]
         and identity(raw_files["candidate-bindings.json"]) == observation["output_files"]["object-bindings.json"]
         and identity(raw_files["candidate-identities.json"]) == observation["output_files"]["object-identities.json"]
         and identity(raw_files["candidate-trace-extents.json"]) == observation["output_files"]["object-trace-extents.json"],
         "all original capture row/binding/identity/trace artifacts have their complete reported identities")
    workspace = Path(__file__).resolve().parents[2]
    for relative, expected in contract["fixed_checkout_code"].items():
        need(identity((workspace / relative).read_bytes()) == expected,
             "every fixed pure repository dependency exactly matches the original source")
    comparison = fixed_module(workspace / "tests/public_layout_memory_format_v1/compare.py",
        contract["fixed_checkout_code"]["tests/public_layout_memory_format_v1/compare.py"],
        "complete_original_layout_object_comparison")
    cases = fixed_module(workspace / "tests/public_layout_memory_format_v1/cases.py",
        contract["fixed_checkout_code"]["tests/public_layout_memory_format_v1/cases.py"],
        "complete_original_layout_object_cases")
    requests = cases.requests()
    partition = cases.partition(requests)
    need([row["index"] for row in reference_rows] == list(range(7043))
         and all(row["request"] == requests[row["index"]] for row in reference_rows)
         and [row["index"] for row in candidate_rows] ==
             [index for index in range(7043) if partition[index] == "object"]
         and Counter(partition.values()) == {"object":6773, "factory-open":270},
         "all exact original input recipes and the complete input-only object partition")
    trace_extents = parse_json(raw_files["candidate-trace-extents.json"])
    need(set(trace_extents) == {"metadata", "observations"}
         and [row["index"] for row in trace_extents["observations"]] ==
             [row["index"] for row in candidate_rows],
         "the complete original raw callback extent for every candidate observation")
    trace_by_index = {row["index"]: row for row in trace_extents["observations"]}
    trace_files = {"value":"value-calls.raw", "foreign_argument":"foreign-argument-calls.raw",
                   "foreign_object":"foreign-object-calls.raw"}
    raw_traces = {key:raw_files["candidate-"+name] for key,name in trace_files.items()}
    for key, name in trace_files.items():
        need(identity(raw_traces[key]) == observation["output_files"][name]
             and len(raw_traces[key]) % 56 == 0,
             "whole authentic seven-word callback journal through EOF")
    need(raw_traces["foreign_argument"] == b"",
         "the original complete pure reader admitted no foreign argument calls in this object population")
    for extent in trace_extents["observations"]:
        need(set(extent) == {"index", "first", "after"}
             and set(extent["first"]) == set(extent["after"]) == set(trace_files)
             and all(type(extent[side][key]) is int
                     for side in ("first", "after") for key in trace_files)
             and all(0 <= extent["first"][key] <= extent["after"][key] <= len(raw_traces[key])//56
                     for key in trace_files),
             "each entire actual callback extent is inside its complete authentic raw journal")
    saved = conclusion["complete_object_comparison"]
    paths = saved["complete_identical_source_path_pairs"]
    need(len(paths) == 4, "the complete original copy/copyreg/pickle/serialization path population")
    private_files = ("private-copy.py", "private-copyreg.py", "private-pickle.py", "private-serialization.py")
    for row, filename in zip(paths, private_files):
        need(set(row) == {"reference", "candidate", "source"}
             and identity(raw_files[filename]) == row["source"],
             "each source path exception is bound to the entire authenticated original private source")
        for side in ("reference", "candidate"):
            fact = producer["inputs"][row[side]]
            need(all(fact[key] == row["source"][key] for key in ("bytes", "sha256")),
                 "both full original source identities were recorded before the failed comparison")
    replayed = comparison.compare(actual, candidate_rows, bindings, identities, paths, cases)
    write_json(output / "complete-saved-comparison.json", saved)
    write_json(output / "complete-replayed-comparison.json", replayed)
    saved_value, replayed_value = json.loads(canonical(saved)), json.loads(canonical(replayed))
    replay_differences = differences(saved_value, replayed_value)
    write_json(output / "complete-replay-differences.json", replay_differences)
    print(json.dumps(dict(status="COMPLETE_SAVED_OBJECT_COMPARISON_REPLAY_CENSUS",
        saved_mismatches=saved["mismatch_count"], replayed_mismatches=replayed["mismatch_count"],
        complete_field_differences=len(replay_differences),
        saved=identity((output / "complete-saved-comparison.json").read_bytes()),
        replayed=identity((output / "complete-replayed-comparison.json").read_bytes())),
        sort_keys=True, separators=(",", ":")), flush=True)
    if replay_differences:
        replay_raw = (json.dumps(dict(complete_saved=saved, complete_replayed=replayed,
            complete_field_differences=replay_differences), sort_keys=True,
            separators=(",", ":"), allow_nan=False)+"\n").encode("ascii")
        (output / "complete-replay-difference-data.json").write_bytes(replay_raw)
        packed = zlib.compress(replay_raw, level=9)
        (output / "complete-replay-difference-data.zlib").write_bytes(packed)
        encoded = base64.b64encode(packed).decode("ascii")
        chunks = [encoded[at:at+12000] for at in range(0,len(encoded),12000)]
        for index, value in enumerate(chunks):
            print(json.dumps(dict(status="COMPLETE_LAYOUT_REPLAY_DIFFERENCE_DATA_CHUNK",
                part=index, parts=len(chunks), encoding="base64-zlib",
                complete_raw=identity(replay_raw), complete_compressed=identity(packed), data=value),
                sort_keys=True, separators=(",", ":")), flush=True)
    need(not replay_differences and canonical(replayed) == canonical(saved)
         and replayed["mismatch_count"] > 0
         and replayed["mismatch_count"] == len(replayed["mismatches"]),
         "the entire unchanged comparison reproduces every original mismatch without filtering")
    reference_by_index = {row["index"]:(i+1, reference_lines[i], row) for i,row in enumerate(reference_rows)}
    candidate_by_index = {row["index"]:(i+1, candidate_lines[i], row) for i,row in enumerate(candidate_rows)}
    full_rows, summaries = [], []
    for ordinal, mismatch in enumerate(replayed["mismatches"]):
        label = mismatch["label"]
        item = dict(ordinal=ordinal, label=label, original_mismatch=mismatch,
            complete_field_differences=differences(
                mismatch["comparison_reference"], mismatch["comparison_candidate"]))
        if label.startswith("request:"):
            index = int(label.split(":",1)[1])
            original_line, original_raw, original_value = reference_by_index[index]
            current_line, current_raw, current_value = candidate_by_index[index]
            need(mismatch["reference"] == original_value and mismatch["candidate"] == current_value,
                 "every reported primary mismatch equals its exact original raw source row")
            item.update(request_index=index, request=requests[index],
                reference_original_line=original_line, reference_line_identity=identity(original_raw),
                reference_raw_json=original_raw.decode("ascii"),
                candidate_original_line=current_line, candidate_line_identity=identity(current_raw),
                candidate_raw_json=current_raw.decode("ascii"))
            extent = trace_by_index[index]
            callback_data = {}
            for key, trace in raw_traces.items():
                first, after = extent["first"][key], extent["after"][key]
                data = trace[first*56:after*56]
                words = list(struct.iter_unpack("<7Q", data))
                need(all(row[0] == index and row[1] == first+position
                         for position,row in enumerate(words)),
                     "every mismatch callback retains its original request and absolute journal sequence")
                callback_data[key] = dict(original_file=trace_files[key],
                    complete_original=identity(trace), first=first, after=after,
                    complete_segment=identity(data), raw_hex=data.hex(),
                    all_seven_words=words)
            item.update(original_callback_extent=extent, complete_callback_segments=callback_data)
        full_rows.append(item)
        summaries.append(dict(ordinal=ordinal, label=label,
            group=item.get("request",{}).get("group"), operation=item.get("request",{}).get("operation"),
            field_paths=[row["path"] for row in item["complete_field_differences"]]))
    raw = b"".join((json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False)
                    +"\n").encode("ascii") for row in full_rows)
    (output / "complete-original-mismatches.jsonl").write_bytes(raw)
    need(sum(1 for _ in raw.splitlines()) == replayed["mismatch_count"],
         "every actual mismatch is exported once with all original values and arguments")
    write_json(output / "complete-mismatch-census.json", summaries)
    # Lossless compressed chunks keep the tool log bounded without selecting a
    # subset of mismatches. The complete uncompressed stream is always archived.
    packed = zlib.compress(raw, level=9)
    (output / "complete-original-mismatches.zlib").write_bytes(packed)
    encoded = base64.b64encode(packed).decode("ascii")
    chunks = [encoded[at:at+12000] for at in range(0,len(encoded),12000)]
    for index, value in enumerate(chunks):
        print(json.dumps(dict(status="COMPLETE_LAYOUT_OBJECT_MISMATCH_DATA_CHUNK",
            part=index, parts=len(chunks), encoding="base64-zlib",
            complete_raw=identity(raw), complete_compressed=identity(packed), data=value),
            sort_keys=True, separators=(",", ":")), flush=True)
    for item in summaries:
        print(json.dumps(dict(status="LAYOUT_OBJECT_MISMATCH_FIELDS", **item),
                         sort_keys=True, separators=(",", ":")), flush=True)
    result = dict(complete_reference_rows=7043, complete_candidate_rows=6773,
        retained_factory_rows=270, complete_cpp_rows=24,
        complete_comparison_rows=replayed["comparison_rows_completed"],
        mismatch_count=replayed["mismatch_count"], every_original_mismatch_reproduced=True,
        complete_raw_mismatch_stream=identity(raw), complete_compressed_stream=identity(packed),
        complete_census=identity((output / "complete-mismatch-census.json").read_bytes()),
        complete_reference_stream=identity(raw_files["reference-rows.jsonl"]),
        complete_candidate_stream=identity(raw_files["candidate-rows.jsonl"]),
        original_status=conclusion["status"], diagnostic_native_executed=False,
        diagnostic_Torch_executed=False, diagnostic_unpickled_data=False,
        archived_code_executed=False, fixed_repository_pure_comparison_executed=True,
        actual_capture_process_id=observation["process"]["pid"])
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "complete comparison finished without importing Torch or candidate extensions")
    for name, original in raw_files.items():
        need((selected / name).read_bytes() == original, "all selected original data unchanged")
    return result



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
    job = api_json(contract, "/actions/jobs/" + str(contract["job_id"]), token,
                   output / "official-original-job.json")
    artifact = api_json(contract, "/actions/artifacts/" + str(contract["artifact_id"]), token,
                        output / "official-original-artifact.json")
    need(run["id"] == contract["run_id"] and run["head_sha"] == contract["run_head"]
         and run["path"] == contract["workflow_path"]
         and run["status"] == "completed" and run["conclusion"] == "failure",
         "the original actual failed complete object workflow and exact commit")
    need(job["id"] == contract["job_id"] and job["run_id"] == contract["run_id"]
         and job["status"] == "completed" and job["conclusion"] == "failure"
         and [dict(number=row["number"], name=row["name"])
              for row in job["steps"] if row["conclusion"] == "failure"] == [contract["failed_step"]],
         "the exact actual failed object step remains a failure in the official job")
    need(artifact["id"] == contract["artifact_id"] and not artifact["expired"]
         and artifact["name"] == contract["artifact_name"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["workflow_run"]["id"] == contract["run_id"]
         and artifact["workflow_run"]["head_sha"] == contract["run_head"],
         "official artifact metadata agrees with the complete fixed original ZIP identity")
    zip_proof = download(contract, token, zip_path)
    del token
    archive_proof = complete_archive(zip_path, contract, output)
    write_json(output / "complete-archive-readback.json", archive_proof)
    census = object_rows(contract, output, archive_proof)
    result = dict(status="PASS_COMPLETE_SAVED_LAYOUT_OBJECT_MISMATCHES_RECOVERED",
                  qualification="complete-failed-object-saved-data-recovery-only",
                  original_run=contract["run_id"], original_head=contract["run_head"],
                  original_job=contract["job_id"], original_conclusion="failure",
                  original_object_failure_preserved=True, native_or_Torch_executed=False,
                  artifact_id=contract["artifact_id"], zip=zip_proof, archive=archive_proof,
                  actual_rows=census, candidate_completion_credit=0,
                  public_native_declarations_qualified=0,
                  public_derivatives_qualified=0, public_subsystems_qualified=0)
    write_json(output / "recovery-result.json", result)
    print(json.dumps(result, sort_keys=True, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
