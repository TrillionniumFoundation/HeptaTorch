#!/usr/bin/env python3
"""Reconstruct an existing failed report as exact data; execute no subject code."""
import argparse
import base64
import hashlib
import gzip
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import time
import zlib

MAX_FILE = 128 * 1024 * 1024
GZIP_PIN = {"bytes": 1667866, "sha256": "e409ebd89ad885952bdd1ba1e3c288fd7fd70d7815c5cb67e93d10377e4a16ec"}
RAW_PIN = {"bytes": 90748439, "sha256": "8df22a77f9fa392db933e42504419d67ec46c6e635a6abddb8cce49a79dca1ff"}
REMOTE_PATH = "/data/heptatorch-ng6-singlelinear160-failure-transport-r156-v1/complete-native-report.json.gz"
VERSION = "2067:8650779:1667866:1797617326215451583:1797617326215451583"
SOURCE = "b753218da1294f561fe1f30659121ac32884c63bbe20d7a73185bbf3d0e3f05e"
NATIVE = "65137821c392096a084912089177388a11b5103acdee2e15554d6dbb6820fa43"
FAIL_IDS = [126, 128, 132, 134]
CAPSULE_PIN = {"bytes": 1074218, "sha256": "2f4c5ffed531f0232233068df9aa90335f0fd828280fc0006a1ae847a75b62b4"}
CODEC_PIN = {"bytes": 6723, "sha256": "42a0d16a11cc353ddd74af66f2ae301557bb70c97ae56e4e841fb910459ac7d9"}
AUDIT = {"process_attempts": 0, "network_attempts": 0, "torch_import_attempts": 0}
CHECKS = 0


def need(condition, label):
    global CHECKS
    CHECKS += 1
    if not condition:
        raise ValueError(label)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def audit(event, args):
    if event.startswith("subprocess.") or event in ("os.system", "os.fork", "os.forkpty", "os.posix_spawn", "os.exec", "pty.spawn"):
        AUDIT["process_attempts"] += 1
        raise RuntimeError("data-only reader blocks process execution")
    if event.startswith("socket."):
        AUDIT["network_attempts"] += 1
        raise RuntimeError("data-only reader blocks network")
    if event == "import" and args and (args[0] == "torch" or args[0].startswith("torch.")):
        AUDIT["torch_import_attempts"] += 1
        raise RuntimeError("data-only reader blocks Torch")


sys.addaudithook(audit)


def read(path, expected=None):
    path = Path(path)
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1, "regular nonlinked input " + str(path))
    need(0 <= first.st_size <= MAX_FILE, "bounded complete file " + str(path))
    with path.open("rb") as stream:
        raw = stream.read(first.st_size + 1)
        need(stream.read(1) == b"", "whole file EOF " + str(path))
    last = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_mode")
    need(tuple(getattr(first, k) for k in fields) == tuple(getattr(last, k) for k in fields), "stable read " + str(path))
    need(len(raw) == first.st_size, "whole file length " + str(path))
    if expected is not None:
        need(pin(raw) == expected, "whole bytes and SHA256 " + str(path))
    return raw


def relative(root, name):
    p = PurePosixPath(name)
    need(type(name) is str and not p.is_absolute() and p.parts and all(x not in ("", ".", "..") for x in p.parts), "plain relative input path")
    result = root.joinpath(*p.parts)
    need(result.resolve() == result.absolute(), "no symlink path components " + name)
    return result


def save(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(read(path, pin(raw)) == raw, "full output readback " + str(path))
    return pin(raw)


def tool_payload(wrapper, label):
    need(type(wrapper) is dict and wrapper.get("isError") is False, label + " original nonerror wrapper")
    content = wrapper["content"]
    need(type(content) is list and len(content) == 1 and content[0]["type"] == "text", label + " one original text response")
    return json.loads(content[0]["text"])


def integer(value, label):
    need(type(value) is int and value >= 0, "nonnegative integer " + label)
    return value


def normalize_indices(prefix, tail):
    rows = []
    for r in prefix["all_attempts"]:
        rows.append(dict(group="prefix", part=r["part"], attempt=r["attempt"],
            path="transport/prefix/" + r["name"], blob=r["blob"], pin=r["response"],
            status=r["status"], success="chunk" in r, chunk=r.get("chunk")))
    for r in tail["responses"]:
        success = r["status"] == "COMPLETE_VERIFIED_CHUNK"
        chunk = dict(offset=r["offset"], next_offset=r["next_offset"], eof=r["eof"],
            bytes=r["chunk_bytes"], sha256=r["chunk_sha256"], version=r["expected_version"]) if success else None
        rows.append(dict(group="tail", part=r["part"], attempt=r["attempt"],
            path="transport/tail/" + r["name"], blob=r["blob"], pin=r["response_pin"],
            status=r["status"], success=success, chunk=chunk))
    return rows


def source_capture_census(packet, runtime, report, codec):
    """Verify recorded path/pin relationships; do not execute captured sources."""
    files = packet["files"]
    source_index = codec.parse(files["probe/source-index.json"]["text"])
    need(len(source_index["files"]) == 65, "original65 source-index members")
    for name, expected in source_index["files"].items():
        need(pin(files["probe/" + name]["text"].encode()) == expected, "whole capsule source-index member " + name)
    need(pin(files["probe/source-index.json"]["text"].encode()) == packet["source_manifest"], "whole original source manifest")
    original = codec.parse(files["probe/original277-source-pins.json"]["text"])
    need(len(original) == 277, "complete original277 recorded census")
    repository = "/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch"
    here = packet["root"] + "/probe"
    expected = {repository + "/" + name: expected_pin for name, expected_pin in original.items()}
    expected.update({here + "/" + name: expected_pin for name, expected_pin in source_index["files"].items()})
    expected[here + "/source-index.json"] = packet["source_manifest"]
    reference = runtime["reference_root"] + "/source"
    expected.update({reference + "/" + name: expected_pin for name, expected_pin in runtime["reference_source_files"].items()})
    expected[reference + "/source-index.json"] = runtime["reference_source_manifest"]
    expected.update(runtime["fixed215_source_files"])
    expected[runtime["environment_path"]] = runtime["environment"]
    cold_paths = {runtime["cold_root"] + "/" + name for name in runtime["cold_source_files"]}
    paths = set(expected) | cold_paths
    actual = report["source_files"]
    need(type(actual) is dict and len(actual) == len(paths), "entire recorded source capture census size")
    need(set(actual) == {"source-%04d/%s" % (i, PurePosixPath(path).name) for i, path in enumerate(sorted(paths, key=Path))}, "whole sorted original source capture keys")
    checked = 0
    for i, path in enumerate(sorted(paths, key=Path)):
        name = "source-%04d/%s" % (i, PurePosixPath(path).name)
        row = actual[name]
        need(set(row) == {"actual_source_path", "bytes", "sha256"} and row["actual_source_path"] == path, "exact recorded source path " + name)
        if path in expected:
            need({k: row[k] for k in ("bytes", "sha256")} == expected[path], "recorded source pin agrees with complete capsule " + name)
            checked += 1
    return dict(recorded_paths=len(paths), recorded_pins_independently_joined=checked,
        other_recorded_cold_source_pins_preserved=len(paths)-checked,
        captured_original_physical_source_files_reopened_here=False,
        subject_source_modules_imported_or_executed=False)


def number_census(value, codec):
    result = dict(integers=0, integers_larger_than_2pow53=0, maximum_integer_bits=0,
                  decimal_tokens=0, booleans=0, nulls=0)
    pending = [iter((value,))]
    while pending:
        try:
            item = next(pending[-1])
        except StopIteration:
            pending.pop()
            continue
        if type(item) is dict:
            pending.append(iter(item.values()))
        elif isinstance(item, list):
            pending.append(iter(item))
        elif type(item) is bool:
            result["booleans"] += 1
        elif type(item) is int:
            result["integers"] += 1
            result["integers_larger_than_2pow53"] += int(abs(item) > 2**53)
            result["maximum_integer_bits"] = max(result["maximum_integer_bits"], abs(item).bit_length())
        elif type(item) is codec.TokenDecimal:
            result["decimal_tokens"] += 1
        elif item is None:
            result["nulls"] += 1
        else:
            need(type(item) is str, "every JSON value has exact supported type")
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    started = time.monotonic_ns()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__, "Python -I -S -B and assertions enabled")
    config_raw = read(a.config)
    need(hashlib.sha256(config_raw).hexdigest() == a.sha256, "complete externally frozen config SHA")
    config = json.loads(config_raw)
    need(config["schema"] == "heptatorch.failed160.complete-lossless-reader.r157.v6", "separate data-only reader")
    root = a.config.absolute().parent
    need(root == Path(config["input_root"]), "exact local input root")
    need(a.output.absolute() == Path(config["output_root"]), "exact new output root")
    read(Path(__file__), config["reader"])
    inputs = {}
    for name, expected in config["inputs"].items():
        inputs[name] = read(relative(root, name), {k: expected[k] for k in ("bytes", "sha256")})
    import resource
    progress_path = root/"progress-v6.jsonl"
    progress = progress_path.open("xb")
    progress_start = time.monotonic_ns()
    def checkpoint(phase, **details):
        row = dict(phase=phase, elapsed_nanoseconds=time.monotonic_ns()-progress_start,
            maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, **details)
        progress.write((json.dumps(row, sort_keys=True)+"\n").encode())
        progress.flush()
        os.fsync(progress.fileno())
    checkpoint("input_binding_complete", inputs=len(inputs))
    codec_raw = inputs["exact_json.py"]
    need(pin(codec_raw) == CODEC_PIN, "whole independently checked exact JSON codec")
    stream_raw = inputs["exact_json_stream.py"]
    stream_inverse = json.loads(inputs["exact-json-stream-inverse.json"])
    need(stream_inverse["original"]["source"].encode() == codec_raw
        and {k: stream_inverse["original"][k] for k in ("bytes", "sha256")} == CODEC_PIN,
        "complete original codec retained in streaming whole inverse")
    need(pin(stream_raw) == stream_inverse["effective"], "complete frozen streaming codec")
    original_encode = stream_inverse["original_encode"]
    effective_encode = original_encode
    need(codec_raw.decode().endswith(original_encode), "entire original encode function")
    for edit in stream_inverse["edits"]:
        need(effective_encode.count(edit["before"]) == edit["count"], "complete streaming edit cardinality")
        effective_encode = effective_encode.replace(edit["before"], edit["after"])
    need(effective_encode == stream_inverse["iterencode"]
        and stream_raw == codec_raw + b"\n\n" + effective_encode.encode(),
        "all original parser/encoder bytes unchanged; entire internal emit preserved")
    for edit in reversed(stream_inverse["edits"]):
        need(effective_encode.count(edit["after"]) == edit["count"], "complete streaming inverse cardinality")
        effective_encode = effective_encode.replace(edit["after"], edit["before"])
    need(effective_encode == original_encode, "whole streaming encoder inverse exact")
    spec = importlib.util.spec_from_file_location("failed160_exact_json", relative(root, "exact_json_stream.py"))
    codec = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(codec)
    prefix = codec.parse(inputs["inputs/prefix-index.json"])
    tail = codec.parse(inputs["inputs/tail-index.json"])
    rows = normalize_indices(prefix, tail)
    need(rows == config["responses"], "complete original40 response rows preserved without omitted failures")
    need(len(rows) == 40 and len({row["path"] for row in rows}) == 40, "all40 distinct response files")
    good = [r for r in rows if r["success"]]
    errors = [r for r in rows if not r["success"]]
    need(len(good) == 26 and len(errors) == 14, "26 success plus14 preserved transport errors")
    need([r["part"] for r in sorted(good, key=lambda r: r["part"])] == list(range(26)), "every ordered chunk exactly once")
    need(tail["source"]["path"] == REMOTE_PATH and tail["source"]["version"] == VERSION
        and tail["source"]["size"] == GZIP_PIN["bytes"] and tail["source"]["sha256"] == GZIP_PIN["sha256"], "original full transport identity")
    pieces = []
    chunk_records = []
    for row in sorted(good, key=lambda r: r["part"]):
        raw = inputs[row["path"]]
        need(pin(raw) == row["pin"], "original full chunk response pin")
        payload = tool_payload(codec.parse(raw), "chunk%d" % row["part"])
        at = row["part"] * 65536
        size = min(65536, GZIP_PIN["bytes"] - at)
        need(payload["path"] == REMOTE_PATH and payload["version"] == VERSION and payload["size"] == GZIP_PIN["bytes"], "same immutable original file")
        need(payload["offset"] == at and payload["next_offset"] == at + size and payload["eof"] is (row["part"] == 25), "complete contiguous offset and exact final EOF")
        data = base64.b64decode(payload["data_base64"], validate=True)
        need(len(data) == size and hashlib.sha256(data).hexdigest() == payload["chunk_sha256"], "actual decoded chunk SHA")
        need(row["chunk"] == dict(offset=at, next_offset=at+size, eof=row["part"] == 25,
            bytes=size, sha256=payload["chunk_sha256"], version=VERSION), "complete original chunk metadata")
        pieces.append(data)
        chunk_records.append(dict(part=row["part"], offset=at, bytes=size, sha256=payload["chunk_sha256"], response=pin(raw), original_blob=row["blob"]))
    for row in errors:
        need(pin(inputs[row["path"]]) == row["pin"] and codec.parse(inputs[row["path"]])["isError"] is True, "every original read error remains present")
    packed = b"".join(pieces)
    need(pin(packed) == GZIP_PIN, "complete1667866-byte original gzip SHA")
    d = zlib.decompressobj(16 + zlib.MAX_WBITS)
    raw = d.decompress(packed, RAW_PIN["bytes"] + 1)
    need(len(raw) <= RAW_PIN["bytes"] and not d.unconsumed_tail, "bounded original gzip expansion")
    raw += d.flush()
    need(d.eof and not d.unused_data and not d.unconsumed_tail, "one complete gzip member CRC and EOF, no extra data")
    need(pin(raw) == RAW_PIN, "complete90748439-byte original report SHA")
    checkpoint("whole_gzip_and_raw_SHA_verified")
    stream_spec = importlib.util.spec_from_file_location("failed160_stream_report", relative(root, "stream_report.py"))
    streaming = importlib.util.module_from_spec(stream_spec)
    stream_spec.loader.exec_module(streaming)
    report = streaming.parse_report(raw, codec)
    checkpoint("complete_report_spans_indexed")
    offset = 0
    block = bytearray()
    encoded_hash = hashlib.sha256()
    for token in codec.iterencode(report, pretty=True):
        block.extend(token)
        if len(block) >= 65536:
            need(raw[offset:offset+len(block)] == block, "entire exact JSON encoding chunk equals original bytes")
            encoded_hash.update(block)
            offset += len(block)
            block.clear()
    block.extend(b"\n")
    need(raw[offset:offset+len(block)] == block, "complete final exact JSON encoding bytes and LF")
    encoded_hash.update(block)
    offset += len(block)
    need(offset == len(raw) and encoded_hash.hexdigest() == RAW_PIN["sha256"],
        "every original JSON integer/decimal token and pretty-layout byte roundtrips exactly")
    del block
    checkpoint("whole_exact_byte_roundtrip_complete")

    packet_raw = inputs["inputs/original-native160-capsule.json"]
    need(pin(packet_raw) == CAPSULE_PIN, "original first-attempt74-file capsule")
    packet = codec.parse(packet_raw)
    need(len(packet["files"]) == 74, "complete original74 source files")
    for name, row in packet["files"].items():
        need(pin(row["text"].encode()) == {k: row[k] for k in ("bytes", "sha256")}, "whole original capsule member " + name)
    runtime = codec.parse(packet["files"]["probe/runtime-config.json"]["text"])
    cases = codec.parse(packet["files"]["probe/cases.json"]["text"])
    need(len(cases) == 160 and [r["id"] for r in cases] == list(range(160)), "complete original literal160 population")
    need(runtime["source"]["sha256"] == SOURCE and runtime["native"]["sha256"] == NATIVE, "original source and image identities")
    need(report["schema"] == "heptatorch.f64-singlelinear160-r156.native.v1"
        and report["status"] == "FAIL_160_F64_ADD_SUB_CASES_RETAINED" and report["mode"] == "native", "retain original failed native report status")
    need(report["source_sha256"] == SOURCE and report["native_sha256"] == NATIVE, "same source and image in report")
    need(report["cases"] == report["sessions"] == 160 and report["failed_cases"] == 4
        and len(report["results"]) == 160, "all160 recorded sessions and four failures")
    need(report["reference_cases"] == 160 and report["reference_events"] == 480 and report["reference_backwards"] == 408, "original reference denominator retained")
    need(report["all160_forward_and_declared_backward_lifecycle_equivalence_claimed"] is False
        and report["native_executed_here"] is True and report["Torch_executed_here"] is False
        and report["full_pytorch_rewrite_complete"] is False, "original report scope remains failure with no full-equivalence claim")
    sentinel_keys = ("actual_backward_calls", "genuine_Saved_errors", "successful_backward_calls", "actual_mutations", "prefix_rollbacks")
    need(all(type(report[k]) is int and report[k] == 0 for k in sentinel_keys), "preserve original any-failure zero sentinels without interpreting them as no execution")
    source_census = source_capture_census(packet, runtime, report, codec)
    checkpoint("complete_original_source_census_joined")

    streams = tool_payload(codec.parse(inputs["inputs/original-data-copy-streams.json"]), "original608e streams")
    need(streams["job_id"] == "1a28a575352-774e-608e", "original data-copy job identity")
    for name, size in (("stdout", 5364), ("stderr", 0)):
        value = streams[name]
        content = bytes.fromhex(value["bytes_hex"])
        need(len(content) == size == value["size"] == value["next_offset"] and value["offset"] == 0 and value["eof"] is True, "complete original " + name + " EOF")
        need(content == value["text"].encode(), "original " + name + " raw bytes equal original text")
    copy = codec.parse(bytes.fromhex(streams["stdout"]["bytes_hex"]))
    need(copy["status"] == "COMPLETE_ORIGINAL_FAILING_RUN_PRESERVED" and copy["aggregate"] == dict(gzip=GZIP_PIN, raw=RAW_PIN, path=REMOTE_PATH), "original copy report joins same complete aggregate")

    a.output.mkdir(parents=True, exist_ok=False)
    save(a.output/"complete-native-report.json.gz", packed)
    need(read(a.output/"complete-native-report.json.gz", GZIP_PIN) == packed,
        "exact original gzip delivery includes every previously verified raw byte")
    checkpoint("complete_original_gzip_written_and_reread")
    failures, passed, records = [], [], []
    totals = dict(frames=0, owner_reads=0, mapping_reads=0)
    successful_backward_calls = 0
    successful_events = 0
    for index, (record, sample) in enumerate(zip(report["results"], cases)):
        need(set(record) == {"result", "transport"} and record["result"]["id"] == index == sample["id"], "complete ordered result/transport pair")
        result, transport = record["result"], record["transport"]
        for key in totals:
            totals[key] += integer(transport[key], "case%d %s" % (index, key))
        if result["status"] == "FAIL_NATIVE_F64_BINARY_CASE":
            need(index in FAIL_IDS and set(result) == {"id", "status", "error_type", "error", "traceback"}, "complete original failure record")
            need(result["error_type"] == "ValueError" and result["error"] == "same actual private accumulated TensorImpl left", "unchanged original assertion failure")
            failures.append(dict(id=index, name=sample["name"], error=result["error"], traceback=result["traceback"]))
        else:
            need(result["status"] == "PASS_BOUNDED_F64_BINARY_AD_CASE" and result["scope"] == "single_grad_same_shape", "original recorded bounded success")
            need(result["actual_events"] == len(sample["actions"]) == len(result["events"]), "all declared events in recorded successful case")
            need([e["action"] for e in result["events"]] == sample["actions"] and all(e["status"] == "success" for e in result["events"]), "unchanged recorded event order and successful statuses")
            need(result["genuine_saved_errors"] == sample["error_events"] == 0, "original add/sub has no expected Saved errors")
            need(result["actual_backward_calls"] == sum(x.startswith("backward_") for x in sample["actions"]), "recorded successful case backward count")
            successful_backward_calls += result["actual_backward_calls"]
            successful_events += result["actual_events"]
            passed.append(index)
        if index % 20 == 0: checkpoint("case_before_encoding", index=index)
        record_raw = codec.encode(record, pretty=True) + b"\n"
        path = "records/record-%03d.json.gz" % index
        encoded_record = gzip.compress(record_raw, compresslevel=9, mtime=0)
        record_pin = save(a.output/path, encoded_record)
        physical_record = read(a.output/path, record_pin)
        unpacked_record = gzip.decompress(physical_record)
        need(unpacked_record == record_raw and codec.parse(unpacked_record) == record,
            "entire independently split record gzip/CRC/EOF and exact bytes roundtrip")
        records.append(dict(id=index, path=path, pin=record_pin, uncompressed=pin(record_raw), status=result["status"], frames=transport["frames"], owner_reads=transport["owner_reads"], mapping_reads=transport["mapping_reads"]))
    need([x["id"] for x in failures] == FAIL_IDS and len(passed) == 156, "exact original156 successes and4 failures retained")
    need(failures == copy["failures"], "every complete original608e failure id/name/error/traceback equals full report")
    need(all(totals[k] == report[k] for k in totals), "complete160 transport totals equal report")
    checkpoint("all160_case_records_complete")
    numbers = number_census(report, codec)
    checkpoint("complete_exact_number_census")
    save(a.output/"derived-case-records-index.json", codec.encode(records, pretty=True)+b"\n")
    save(a.output/"original-four-failures.json", codec.encode(failures, pretty=True)+b"\n")
    for name, original in inputs.items():
        need(read(relative(root, name), pin(original)) == original, "whole frozen input unchanged after read " + name)
    need(read(a.config) == config_raw and read(Path(__file__), config["reader"]) == Path(__file__).read_bytes(), "reader/config unchanged after complete read")
    need(all(v == 0 for v in AUDIT.values()), "no process/network/Torch attempt")
    checkpoint("all_frozen_inputs_reread")
    progress.close()
    output = dict(
        schema="heptatorch.failed160.complete-lossless-readback.r157.v1",
        status="PASS_COMPLETE_FAILED_NATIVE160_REPORT_LOSSLESS_DATA_READBACK",
        original_report_status=report["status"], original_failure_preserved=True,
        original_report=RAW_PIN, original_gzip=GZIP_PIN,
        source_sha256=SOURCE, native_sha256=NATIVE,
        response_files=40, successful_parts=26, preserved_transport_errors=14,
        chunks=chunk_records, cases=160, recorded_passes=156, recorded_failures=4,
        failed_case_ids=FAIL_IDS, original_failure_traces_exact=True,
        original_any_failure_zero_sentinels={k: report[k] for k in sentinel_keys},
        original_zero_sentinels_are_not_no_execution_counts=True,
        completed_successful_case_records_only=dict(cases=156, backward_calls=successful_backward_calls, events=successful_events),
        failed_case_partial_backward_count_not_inferred=True,
        transports_recorded_totals=totals, numbers=numbers,
        exact_json_whole_byte_roundtrip=True, complete_gzip_crc_and_eof=True,
        exact_json_streaming_encoder_whole_inverse_exact=True,
        full_aggregate_encoding_compared_in_bounded_fragments=True,
        complete_results_array_decoded_one_case_at_a_time=True,
        result_sequence_reparsed_from_exact_original_spans=True,
        complete_original_capsule_files=74, source_capture=source_census,
        all_frozen_inputs_reread_unchanged=True, derived_complete_case_record_files=records,
        delivery_uses_lossless_gzip=True, full_uncompressed_report_written_here=False,
        all160_derived_record_gzip_files_whole_uncompressed_bytes_reread=True,
        original_individual_case_files_physically_reopened=False,
        original_raw_frames_or_Owner_files_replayed_or_physically_reread=False,
        original_data_copy_job="1a28a575352-774e-608e",
        original_data_copy_both_streams_complete=True,
        original_data_copy_authoritative_terminal_recovered_here=False,
        new_runtime_or_reference_or_numeric_qualification=False,
        subject_modules_imported_or_executed=False, audit=AUDIT,
        checks=CHECKS, elapsed_nanoseconds=time.monotonic_ns()-started)
    save(a.output/"report.json", codec.encode(output, pretty=True)+b"\n")
    print(json.dumps({k: output[k] for k in ("status","cases","recorded_passes","recorded_failures","response_files","exact_json_whole_byte_roundtrip")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
