"""Independently join archived single-gradient add/sub160 bytes, physical Owners, and fixed references.

This program only reads completed artifacts. It never imports an execution
engine, Torch, or native client. Expected floating-point bytes and Versions
come from the complete fixed actual reference. No current installation scan
or interior-frame family inference is made.
"""
import argparse
import collections
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import tarfile
import traceback
import zlib
import exact_json
import bounded_report
import tempfile

SOURCE = "b753218da1294f561fe1f30659121ac32884c63bbe20d7a73185bbf3d0e3f05e"
NATIVE = "65137821c392096a084912089177388a11b5103acdee2e15554d6dbb6820fa43"
CUSTODY = dict(bytes=12636109,
    sha256="0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92")
MANIFEST = dict(bytes=3105416,
    sha256="4ab29cae80432809f817940dee8a7a40bfff74727c96fa32812191a42845831b")
ARCHIVE = dict(bytes=22916056,
    sha256="9aeffc95a3ffcc31cd6fe89b0efb8a2020609a41e338b7d04f05e1e593f52a3c")
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns",
          "st_ctime_ns", "st_nlink")


def need(ok, why):
    if not ok:
        raise ValueError(why)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def unique(items):
    out = {}
    for key, value in items:
        need(key not in out, "unique JSON object keys")
        out[key] = value
    return out


def parse(raw):
    return exact_json.parse(raw)


def encode(value):
    return exact_json.encode(value, pretty=True) + b"\n"


def read(path):
    path = Path(path)
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1,
         "regular single-link input: " + str(path))
    raw = path.read_bytes()
    second = path.lstat()
    need(all(getattr(first, key) == getattr(second, key) for key in FIELDS)
         and len(raw) == first.st_size, "complete stable input: " + str(path))
    return raw


def write(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        need(read(path) == raw, "existing output must have identical bytes")
    else:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
    need(read(path) == raw, "complete output reread")


def safe_relative(name):
    need(type(name) is str and name and not name.startswith("/"),
         "relative artifact path")
    p = PurePosixPath(name)
    need(str(p) == name and all(x not in ("", ".", "..") for x in p.parts),
         "canonical artifact path")
    return name


def valid_pin(value):
    need(type(value) is dict and set(value) == {"bytes", "sha256"}
         and type(value["bytes"]) is int and value["bytes"] >= 0
         and type(value["sha256"]) is str
         and re.fullmatch("[0-9a-f]{64}", value["sha256"]) is not None,
         "whole byte identity schema")


def census(root):
    root = Path(root)
    need(stat.S_ISDIR(root.lstat().st_mode), "real artifact root directory")
    result = []
    for base, dirs, files in os.walk(root, followlinks=False):
        for name in dirs:
            need(stat.S_ISDIR((Path(base) / name).lstat().st_mode),
                 "no symbolic artifact directories")
        for name in files:
            path = Path(base) / name
            need(stat.S_ISREG(path.lstat().st_mode),
                 "only regular artifacts")
            result.append(safe_relative(path.relative_to(root).as_posix()))
    return sorted(result)


def frames(raw, magic):
    result = []
    offset = 0
    while offset < len(raw):
        need(offset + 16 <= len(raw), "complete captured frame envelope")
        observed, size = struct.unpack_from("<8sQ", raw, offset)
        need(observed == magic and 32 <= size <= 1 << 20,
             "exact original frame envelope and bounded full payload")
        start, end = offset + 16, offset + 16 + size
        need(end <= len(raw), "whole original captured frame")
        result.append(raw[start:end])
        offset = end
    need(offset == len(raw), "exact captured frame EOF")
    return result


def owner_bytes(packed, expected):
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    raw = decoder.decompress(packed, max_length=expected["bytes"] + 1)
    need(decoder.eof and not decoder.unused_data,
         "one complete Owner LZMA stream, CRC and EOF")
    need(pin(raw) == expected, "complete decompressed physical Owner identity")
    return raw


def historical_custody(raw, native, reference):
    need(pin(raw) == CUSTODY, "complete original private-custody byte image")
    value = parse(raw)
    need(value["schema"] == "heptatorch.fixed215.complete-CI-custody.v2"
         and value["status"] == "PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX",
         "original complete fixed215 custody format")
    private, official, sources = (value[key] for key in (
        "whole_private_installation", "whole_official_member_comparisons", "whole_source_inputs"))
    need(len(private) == value["files"] == 17467
         and len(official) == value["official_members"] == 12567
         and len(sources) == 499, "all complete historical custody populations")
    need(value["all_complete_inputs_unchanged"] is True
         and value["original_file_modes_and_all_single_links_checked"] is True,
         "original recorded whole-file invariants")
    inode_ids = set()
    total_bytes = 0

    def record(row, path):
        need(set(row) == {"bytes", "sha256", "identity", "mode", "nlink", "path"},
             "entire recorded physical-file schema")
        valid_pin({k: row[k] for k in ("bytes", "sha256")})
        identity = row["identity"]
        need(type(identity) is list and len(identity) == 6
             and all(type(v) is int and v >= 0 for v in identity),
             "all recorded device/inode/size/mode/mtime/ctime values")
        need(row["path"] == path and row["nlink"] == 1
             and type(row["mode"]) is int and 0 <= row["mode"] <= 0o7777
             and stat.S_ISREG(identity[3]) and identity[2] == row["bytes"]
             and stat.S_IMODE(identity[3]) == row["mode"],
             "recorded exact path, mode, single link and byte extent")
        return identity[0], identity[1]

    for name, row in private.items():
        safe_relative(name)
        inode = record(row, value["private_prefix"] + "/" + name)
        need(inode not in inode_ids, "distinct original single-link private files")
        inode_ids.add(inode)
        total_bytes += row["bytes"]
    need(total_bytes == value["logical_bytes"] == 1143467578,
         "sum of all original complete private-file extents")
    for name, row in sources.items():
        need(name.startswith("/"), "absolute recorded original source path")
        record(row, name)
    wheel_mode_differences = []
    for name, row in official.items():
        safe_relative(name)
        need(set(row) == {"bytes", "sha256", "installed_original_CI_mode", "wheel_mode"},
             "complete original official-member comparison")
        valid_pin({k: row[k] for k in ("bytes", "sha256")})
        installed_name = "lib/python3.12/site-packages/" + name
        need(installed_name in private, "every official member in the full private census")
        target = private[installed_name]
        need(target["bytes"] == row["bytes"] and target["sha256"] == row["sha256"]
             and target["mode"] == row["installed_original_CI_mode"],
             "every whole official byte identity and installed mode")
        need(type(row["wheel_mode"]) is int and 0 <= row["wheel_mode"] <= 0o7777,
             "complete recorded wheel mode")
        if row["wheel_mode"] != row["installed_original_CI_mode"]:
            wheel_mode_differences.append(name)
    need(len(value["original_metadata"]) == 6, "all six original metadata identities")
    for row in value["original_metadata"].values():
        valid_pin(row)
    valid_pin(value["original_restoration_report"])
    fixed = native["reference"]
    need(fixed["custody"] == CUSTODY and fixed["original_custody_records"] == 17467
         and fixed["official_member_comparisons"] == 12567
         and fixed["original_environment"]["sha256"] == value["config_sha256"],
         "entire original native reference-custody binding")
    bound = {path: row for path, row in fixed["whole_actual_files"].items()
             if path.endswith("/complete-private-before.json")
             or path.endswith("/complete-private-after.json")}
    need(len(bound) == 2 and all(row == CUSTODY for row in bound.values()),
         "both complete original before/after records equal this byte image")
    process = fixed["process"]
    need(process["started"] is True and process["exit_code"] == 0
         and process["forced_cleanup"] is False and process["cleanup_errors"] == []
         and process["running_descendants_after_cleanup"] == []
         and process["stdout_EOF"] is True and process["stderr_EOF"] is True,
         "complete recorded original actual reference process termination")
    need(process["pid"] == fixed["same_actual_pid"] == reference["actual_process"]["pid"]
         and process["argv"] == reference["actual_process"]["argv"]
         and process["argv"][0] == value["private_prefix"] + "/bin/python3.12"
         and reference["actual_process"]["cwd"] == value["reference_repository"],
         "same recorded original reference PID, full argv and private environment")
    return dict(status="PASS_WHOLE_ARCHIVED_REFERENCE_CUSTODY_RECORD_JOIN",
        whole_image=CUSTODY, before_after_bindings=bound,
        complete_private_records=17467, complete_official_comparisons=12567,
        complete_source_records=499, private_logical_bytes=total_bytes,
        complete_original_metadata=value["original_metadata"],
        original_restoration_report=value["original_restoration_report"],
        original_environment=fixed["original_environment"],
        original_actual_pid=process["pid"], original_complete_argv=process["argv"],
        recorded_wheel_mode_differences=wheel_mode_differences,
        all_recorded_entries_checked=True,
        current_private_installation_rescanned_here=False,
        current_physical_custody_recreated_here=False,
        original_reference_process_or_torch_reexecuted_here=False)


def verify(config, physical, join, controls):
    root = Path(config["artifacts"])
    output = Path(config["output"])
    inputs = {}
    def fixed(name):
        row = config["inputs"][name]
        raw = read(row["path"])
        need(pin(raw) == row["pin"], "complete frozen input: " + name)
        inputs[name] = row
        return raw
    controls.verify_basis(fixed("original_protocol"), fixed("original_refusal_engine"))
    manifest_raw = fixed("manifest")
    need(pin(manifest_raw) == MANIFEST, "original full artifact manifest")
    manifest = parse(manifest_raw)
    need(manifest["schema"] == "heptatorch.singlelinear160.complete-existing-artifact-manifest.r156.v1"
         and manifest["source"] == dict(bytes=11157158, sha256=SOURCE)
         and manifest["native"] == dict(bytes=12558336, sha256=NATIVE)
         and manifest["artifact_files"] == len(manifest["files"]) == 11348
         and manifest["artifact_bytes"] == 413211294
         and manifest["unique_owner_files"] == len(manifest["owners"]) == 3452
         and manifest["logical_owner_bytes"] == 2238272448,
         "complete frozen artifact population and exact source/image")
    file_names = census(root)
    need(file_names == sorted(manifest["files"]), "no missing or extra physical archive files")
    actual_files = {}
    for name in file_names:
        expected = manifest["files"][name]
        need(set(expected) == {"bytes", "sha256", "mode"}, "complete manifest file row")
        path = root / name
        raw = read(path)
        actual = dict(**pin(raw), mode=stat.S_IMODE(path.lstat().st_mode))
        need(actual == expected, "whole artifact bytes and mode: " + name)
        actual_files[name] = actual
    need(sum(x["bytes"] for x in actual_files.values()) == 413211294,
         "complete artifact byte denominator")
    packed = fixed("archive")
    need(pin(packed) == ARCHIVE, "whole original portable archive")
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    archive_bytes = 0
    archive_sha = hashlib.sha256()
    tar_files = {}
    with tempfile.TemporaryFile(mode="w+b", dir=output) as archive_raw:
        pending = packed
        while True:
            fragment = decoder.decompress(pending, 1048576)
            archive_bytes += len(fragment)
            need(archive_bytes <= 425328640, "complete exact tar stream extent bound")
            archive_sha.update(fragment)
            archive_raw.write(fragment)
            pending = decoder.unconsumed_tail
            if decoder.eof:
                break
            need(fragment or pending, "complete gzip stream makes progress to original EOF")
        need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
             "one complete bounded gzip archive with CRC and EOF")
        fragment = decoder.flush()
        archive_bytes += len(fragment)
        archive_sha.update(fragment)
        archive_raw.write(fragment)
        need(archive_bytes == 425328640 and archive_bytes % 512 == 0,
             "complete exact tar block extent")
        need(archive_sha.hexdigest() == "3be71b3cf3968b519f35d2b831fb400d0476e2512b3254e2b87bc139149efd34",
             "complete original raw tar SHA256")
        archive_raw.seek(0)
        with tarfile.open(fileobj=archive_raw, mode="r:") as archive:
            for member in archive:
                name = safe_relative(member.name)
                need(member.isfile() and name not in tar_files
                     and name in manifest["files"] and not member.linkname,
                     "only unique expected regular tar members")
                stream = archive.extractfile(member)
                need(stream is not None, "complete regular tar member")
                raw = stream.read()
                need(len(raw) == member.size, "whole tar member data extent")
                row = dict(**pin(raw), mode=member.mode)
                need(row == actual_files[name], "every full tar member equals actual restored bytes")
                tar_files[name] = row
                last_end = (member.offset_data + member.size + 511) // 512 * 512
            archive_raw.seek(last_end)
            terminal = archive_raw.read()
            need(terminal and not any(terminal),
                 "complete zero-filled tar terminal blocks")
        need(tar_files == actual_files, "whole tar and restored file populations equal")
    archive_owners = {}
    for name, expected in manifest["owners"].items():
        safe_relative(name)
        valid_pin(expected)
        need(name.endswith("/" + expected["sha256"] + ".owner.xz")
             and name in actual_files, "complete physical Owner archive naming")
        raw = owner_bytes(read(root / name), expected)
        archive_owners[name] = pin(raw)
    need(sum(v["bytes"] for v in archive_owners.values()) == 2238272448,
         "every full Owner image decompressed and checked")
    joined = join.verify(Path(config["reports"]),
        Path(config["inputs"]["reference"]["path"]),
        Path(config["inputs"]["cases"]["path"]),
        Path(config["inputs"]["outer"]["path"]))
    write(output / "complete-report-identity.json", encode(joined))
    native = bounded_report.parse_complete(fixed("native"))
    pure = bounded_report.parse_complete(fixed("pure"))
    reference = parse(fixed("reference"))
    cases = parse(fixed("cases"))
    outer = parse(fixed("outer"))
    need(read(root / "report.json") == read(config["inputs"]["outer"]["path"])
         and read(root / "native160/execution/report.json") == read(config["inputs"]["native"]["path"])
         and read(root / "pure160/execution/report.json") == read(config["inputs"]["pure"]["path"]),
         "three full original report byte strings equal complete tar members")
    need(read(root / "inputs-before.json") == read(root / "inputs-after.json"),
         "all 469 original input census records unchanged")
    original_input_census = parse(read(root / "inputs-before.json"))
    need(len(original_input_census) == 469, "full original source/reference/cold input census")
    for row in original_input_census.values():
        valid_pin(row)
    process_rows = {}
    for mode in ("native160", "pure160"):
        process = parse(read(root / ("processes/" + mode + "/runner.json")))
        receipt = parse(read(root / ("processes/" + mode + "/receipt.json")))
        need(process == receipt == outer["processes"][mode],
             "whole original runner, receipt and outer process records equal")
        need(process["started"] is True and process["exit_code"] == 0
             and process["forced_cleanup"] is False and process["cleanup_errors"] == []
             and process["running_descendants_after_cleanup"] == []
             and process["stdout_EOF"] is True and process["stderr_EOF"] is True,
             "complete original process lifecycle")
        for stream in ("stdout", "stderr"):
            raw = read(root / ("processes/" + mode + "/runner." + stream))
            need(pin(raw) == dict(bytes=process[stream + "_bytes"],
                                  sha256=process[stream + "_sha256"]),
                 "complete original process stream and EOF")
        process_rows[mode] = process
    native_pids = {p["pid"] for p in process_rows["native160"]["tracked_processes"]}
    total = collections.Counter()
    case_reports = []
    for index, (sample, ref, item) in enumerate(zip(cases, reference["rows"], native["results"])):
        need(sample["id"] == ref["id"] == item["result"]["id"] == index,
             "entire case identity and order")
        prefix = "native160/execution/case-%03d/" % index
        directory = root / prefix
        def load(name):
            return parse(read(directory / name))
        request_raw, response_raw = (read(directory / ("raw/" + name + ".frames.bin"))
                                     for name in ("requests", "responses"))
        requests, responses = frames(request_raw, b"HTOWNR01"), frames(response_raw, b"HTOWNS01")
        endpoints, captures, mappings = (load(name) for name in (
            "all-frame-endpoints.json", "owners.json", "maps.json"))
        transport, finish = load("raw/transport.json"), load("finish.json")
        count = len(requests)
        need(count == len(responses) == len(endpoints) == len(transport["rows"])
             == transport["frames"] == finish["frames"] == item["transport"]["frames"],
             "every complete original frame count")
        need(len(captures) == finish["owner_reads"] == item["transport"]["owner_reads"]
             and len(mappings) == finish["mapping_reads"] == item["transport"]["mapping_reads"],
             "all original Owner and mapping read denominators")
        need(set(transport) == {"pid", "frames", "executable_sha256", "rows",
                                "exit_code", "responses_before_stdin_eof"}
             and transport["pid"] in native_pids and transport["exit_code"] == 0
             and transport["responses_before_stdin_eof"] is True
             and transport["executable_sha256"] == finish["executable_sha256"] == NATIVE,
             "actual captured child identity and complete transport termination")
        need(set(finish) == {"executable_sha256", "exit_code", "forced_cleanup",
                            "frames", "mapping_reads", "owner_reads", "stderr_EOF", "stdout_EOF"}
             and finish["exit_code"] == 0 and finish["forced_cleanup"] is False
             and finish["stdout_EOF"] is True and finish["stderr_EOF"] is True,
             "complete original child finish and both EOFs")
        cached = {}
        def owner(digest):
            if digest not in cached:
                name = prefix + digest + ".owner.xz"
                need(name in archive_owners and archive_owners[name]["bytes"] > 0,
                     "complete nonempty captured physical Owner image")
                cached[digest] = physical.Owner(owner_bytes(read(root / name), archive_owners[name]))
            return cached[digest]
        capture_set = set()
        last_frame = -1
        for capture in captures:
            need(set(capture) == {"frame", "length", "live", "pointer", "sha256"}
                 and all(type(capture[k]) is int for k in ("frame", "length", "live", "pointer"))
                 and last_frame <= capture["frame"] <= count
                 and capture["live"] == 1
                 and (capture["pointer"] == 0) == (capture["length"] == 0)
                 and 0 <= capture["pointer"] < 1 << 64,
                 "entire original Owner capture and exact frame order")
            last_frame = capture["frame"]
            name = prefix + capture["sha256"] + ".owner.xz"
            need(name in archive_owners and archive_owners[name]
                 == dict(bytes=capture["length"], sha256=capture["sha256"]),
                 "every complete Owner read resolves to full physical archive bytes")
            capture_set.add((capture["frame"], capture["length"], capture["live"],
                             capture["pointer"], capture["sha256"]))
        need(captures[0]["frame"] == 0 and captures[0]["length"] == 0
             and captures[-1]["frame"] == count, "complete session initial and final captures")
        previous = {k: captures[0][k] for k in ("length", "live", "pointer", "sha256")}
        frame_rows = []
        for frame, (request, response, endpoint, row) in enumerate(
                zip(requests, responses, endpoints, transport["rows"]), 1):
            need(set(endpoint) == {"before", "after", "request_sha256", "response_sha256"},
                 "entire original frame endpoint schema")
            need(endpoint["request_sha256"] == sha(request)
                 and endpoint["response_sha256"] == sha(response),
                 "complete actual request and response byte bindings")
            need(endpoint["before"] == previous, "adjacent full Owner endpoints")
            for which, at_frame in (("before", frame - 1), ("after", frame)):
                value = endpoint[which]
                need(set(value) == {"length", "live", "pointer", "sha256"}
                     and (at_frame, value["length"], value["live"], value["pointer"],
                          value["sha256"]) in capture_set,
                     "both endpoints equal complete actual Owner read records")
            need(set(row) == {"frame", "pid", "response_bytes", "stdin_open"}
                 and row["frame"] == frame and row["pid"] == transport["pid"]
                 and row["response_bytes"] == len(response) and row["stdin_open"] is True,
                 "every original response before input EOF")
            previous = endpoint["after"]
            frame_rows.append(dict(frame=frame, request=pin(request), response=pin(response),
                                   before=endpoint["before"], after=endpoint["after"]))
        need(previous == {k: captures[-1][k] for k in ("length", "live", "pointer", "sha256")},
             "last original frame equals final complete Owner read")
        last_map = -1
        for map_index, row in enumerate(mappings):
            need(set(row) == {"bytes", "frame", "path", "sha256"}
                 and row["path"] == "maps-%03d.txt" % map_index
                 and type(row["frame"]) is int and last_map <= row["frame"] <= count,
                 "all original mapping reads and frame order")
            last_map = row["frame"]
            need(pin(read(directory / row["path"])) == {k: row[k] for k in ("bytes", "sha256")},
                 "whole original mapping bytes")
        observations = item["result"]["complete_owner_contract"]["observations"]
        known = set()
        observation_rows = []
        for record in observations:
            need(any(c["sha256"] == record["owner_sha256"] for c in captures),
                 "every observation uses an original complete Owner read")
            nodes = owner(record["owner_sha256"]).verify_record(record)
            known.update(node[8] for node in nodes.values())
            observation_rows.append(dict(label=record["label"], owner_sha256=record["owner_sha256"],
                descriptors=len(nodes), descriptor_words=84 * len(nodes),
                live_rows=sum(len(rows) for rows in record["live_rows"].values()),
                complete_all84_words_and_all8_tables_match_physical_bytes=True))
        events = physical.join_reference_events(sample, ref, observations, owner, item["result"])
        control_join = controls.verify(sample, ref, item["result"], requests, responses,
            endpoints, mappings, lambda row: read(directory / row["path"]), observations, owner)
        reclaimed = owner(captures[-1]["sha256"]).verify_reclaimed(known)
        for mode in ("native160", "pure160"):
            name = mode + "/execution/result-%03d.json" % index
            need(read(root / name) == encode(item)
                 and pin(read(root / name)) == manifest["individual_reports"][name],
                 "whole actual individual report equals complete aggregate row")
        result = dict(id=index, captured_pid=transport["pid"],
            source_sha256=SOURCE, native_sha256=NATIVE,
            frames=count, owner_reads=len(captures), mapping_reads=len(mappings),
            original_transport=transport, original_finish=finish,
            complete_frame_byte_and_endpoint_joins=frame_rows,
            complete_physical_observation_joins=observation_rows,
            complete_actual_reference_event_joins=events,
            complete_control_frame_joins=control_join,
            final_reclamation=reclaimed, final_owner=previous,
            public_is_view_only_preserved_from_original_gate=True,
            interior_frame_family_invariance_claimed=False)
        write(output / ("case-%03d.json" % index), encode(result))
        case_reports.append(dict(id=index, report=pin(encode(result)),
            frames=count, owner_reads=len(captures), mapping_reads=len(mappings),
            observations=len(observations), reference_events=len(events),
            reference_snapshots=sum(len(x["complete_physical_snapshots"]) for x in events),
            native_constant_invariance_checks=sum(len(x["released_constant_internal_invariance_checks"]) for x in events),
            native_constant_postevent_snapshots=sum(len(x["complete_internal_constant_snapshots"]) for x in events),
            reclaimed_descriptors=reclaimed["known_descriptors"]))
        total.update(dict(frames=count, owner_reads=len(captures), mapping_reads=len(mappings),
            observations=len(observations), reference_events=len(events),
            reference_snapshots=sum(len(x["complete_physical_snapshots"]) for x in events),
            native_constant_invariance_checks=sum(len(x["released_constant_internal_invariance_checks"]) for x in events),
            native_constant_postevent_snapshots=sum(len(x["complete_internal_constant_snapshots"]) for x in events),
            descriptor_words=sum(x["descriptor_words"] for x in observation_rows),
            reclaimed_descriptors=reclaimed["known_descriptors"]))
    need(len(case_reports) == native["sessions"] == 160
         and total["frames"] == native["frames"] == 27556
         and total["owner_reads"] == native["owner_reads"] == 77092
         and total["mapping_reads"] == native["mapping_reads"] == 5392
         and total["observations"] == 6344 and total["reference_events"] == 480
         and total["descriptor_words"] == 2592576
         and total["native_constant_invariance_checks"] == 112
         and total["native_constant_postevent_snapshots"] == 64, "all complete physical join populations")
    custody = historical_custody(fixed("custody"), native, reference)
    write(output / "complete-reference-custody-join.json", encode(custody))
    need(census(root) == file_names, "complete unchanged archive file census on reread")
    for name in file_names:
        path = root / name
        need(dict(**pin(read(path)), mode=stat.S_IMODE(path.lstat().st_mode))
             == actual_files[name], "every artifact byte and mode independently reread")
    for name, row in inputs.items():
        need(pin(read(row["path"])) == row["pin"], "complete immutable input reread: " + name)
    return dict(status="PASS_SINGLE_LINEAR160_COMPLETE_ARCHIVE_PHYSICAL_OWNER_AND_FIXED_REFERENCE_JOIN",
        source_sha256=SOURCE, native_sha256=NATIVE, inputs=inputs,
        complete_archive=ARCHIVE, complete_manifest=MANIFEST,
        artifact_files=len(actual_files), artifact_bytes=413211294,
        whole_physical_owner_files=len(archive_owners), whole_physical_owner_bytes=2238272448,
        all_original_artifact_bytes_and_modes_reread=True,
        every_complete_gzip_lzma_and_frame_EOF_checked=True,
        all320_actual_individual_report_bytes_equal_aggregate=True,
        original_native_replay_report_identity=pin(encode(joined)),
        original_full_reference=join.PINS["reference"],
        whole_reference_custody=pin(encode(custody)),
        complete_custody_population=dict(private=17467, official=12567, source=499),
        complete_case_reports=case_reports, totals=dict(total),
        exact_integer_report_census=joined["integer_census"],
        original_reference_or_native_or_replay_executed_here=False,
        current_private_installation_rescanned_here=False,
        floating_point_expected_values_recomputed_here=False,
        new_private_reference_observations_for_released_constants_claimed=False,
        absent_reference_values_preserved_and_native_constant_invariance_checked=True,
        public_is_view_independently_rederived=False,
        original_full_gate_is_view_predicates_retained=True,
        interior_frame_family_invariance_claimed=False,
        source_lineage_or_numeric_qualification_transferred_to_other_images=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--config-sha256", required=True)
    args = parser.parse_args()
    config_raw = read(args.config)
    need(sha(config_raw) == args.config_sha256, "complete frozen execution config")
    config = parse(config_raw)
    directory = Path(__file__).resolve().parent
    for name, expected in config["code"].items():
        safe_relative(name)
        need(pin(read(directory / name)) == expected, "whole frozen reader module: " + name)
    attempted = collections.Counter()
    def audit(event, values):
        if event.startswith("socket.") or event.startswith("subprocess.") or event in (
                "os.system", "os.fork", "os.forkpty", "os.posix_spawn", "os.posix_spawnp",
                "os.exec", "pty.spawn"):
            attempted[event] += 1
            raise RuntimeError("data-only reader forbids external execution and network")
    sys.addaudithook(audit)
    sys.path.insert(0, str(directory))
    import physical_owner
    import join_reports
    import control_frames
    output = Path(config["output"])
    need(not output.exists(), "fresh independent physical-readback output directory")
    output.mkdir(mode=0o700, parents=True)
    try:
        report = verify(config, physical_owner, join_reports, control_frames)
        for name, expected in config["code"].items():
            need(pin(read(directory / name)) == expected, "whole frozen reader module reread")
        need(read(args.config) == config_raw, "entire execution config reread")
        need(not attempted, "no attempted network or child executions")
        report.update(reader_modules=config["code"], execution_config=pin(config_raw),
                      network_and_child_process_attempts=dict(attempted),
                      all_complete_inputs_reread_unchanged=True)
        write(output / "report.json", encode(report))
        print(json.dumps({k: report[k] for k in (
            "status", "artifact_files", "whole_physical_owner_files", "totals")}, sort_keys=True))
    except BaseException as exc:
        failure = dict(status="FAIL_PRESERVED", error=repr(exc), traceback=traceback.format_exc(),
                       reader_modules=config["code"], execution_config=pin(config_raw),
                       network_and_child_process_attempts=dict(attempted),
                       original_reference_or_native_or_replay_executed_here=False)
        write(output / "failure.json", encode(failure))
        raise


if __name__ == "__main__":
    main()

