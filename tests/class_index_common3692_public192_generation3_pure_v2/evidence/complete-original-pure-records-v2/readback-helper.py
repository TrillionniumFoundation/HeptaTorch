#!/usr/bin/env python3
"""Read and verify the complete original 7402 public ND192 records.

This does not launch Torch, native code, the original source producers, or
private-memory observers. Restored files keep original bytes/modes; their local
inodes are new. Historical physical integers remain only in the raw capsules.
"""
import argparse
import base64
import collections
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import zlib

HERE = Path(__file__).resolve().parent
FIELDS = ["dtype", "element_size", "shape", "strides", "numel",
          "storage_bytes", "storage_offset", "version", "requires_grad",
          "is_leaf", "retains_grad", "logical_hex"]

def need(value, why):
    if not value:
        raise AssertionError(why)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def fullpin(raw):
    result = pin(raw)
    result["git_blob"] = hashlib.sha1(
        b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
    return result

def checked(raw, expected, why):
    actual = fullpin(raw)
    need(all(actual.get(k) == v for k, v in expected.items()
             if k in actual), why)
    need("bytes" in expected and "sha256" in expected, why + " complete pin")
    return raw

def gunzip(raw, expected):
    obj = zlib.decompressobj(31)
    decoded = obj.decompress(raw) + obj.flush()
    need(obj.eof and not obj.unused_data and not obj.unconsumed_tail,
         "one complete gzip member, CRC32, ISIZE, and EOF")
    return checked(decoded, expected, "whole original uncompressed capsule")

def unpack(raw, spec):
    checked(raw, spec["gzip"], "complete original gzip")
    decoded = gunzip(raw, spec["raw"])
    document = json.loads(decoded)
    need(document["schema"] ==
         "heptatorch.complete-original-report-content-capsule.v1",
         "original capsule schema")
    need(len(document["files"]) == spec["files"], "complete file population")
    need(len(document["contents_base64"]) == spec["contents"],
         "complete distinct content population")
    contents = {}
    for digest, text in document["contents_base64"].items():
        data = base64.b64decode(text, validate=True)
        need(base64.b64encode(data).decode("ascii") == text,
             "canonical complete member encoding")
        need(hashlib.sha256(data).hexdigest() == digest, "whole content SHA256")
        contents[digest] = data
    for name, record in document["files"].items():
        logical = PurePosixPath(name)
        need(logical.is_absolute() and str(logical) == name and
             ".." not in logical.parts and "." not in logical.parts,
             "canonical original absolute member path")
        need(record["content_sha256"] == record["sha256"],
             "whole original content identity")
        checked(contents[record["content_sha256"]], record,
                "whole original member bytes")
        physical = record["physical"]
        need(type(physical["st_ino"]) is int and
             type(physical["st_dev"]) is int and
             type(physical["st_mtime_ns"]) is int and
             type(physical["st_ctime_ns"]) is int,
             "original physical integers are lossless")
        need(physical["st_size"] == record["bytes"] and
             physical["st_nlink"] == 1 and
             stat.S_ISREG(physical["st_mode"]) and
             stat.S_IMODE(physical["st_mode"]) == record["mode"],
             "original physical single-link regular file and mode")
        need(record["mode"] in (0o600, 0o644), "actual original file modes")
    need(set(contents) == {r["content_sha256"]
                           for r in document["files"].values()},
         "no unreferenced or omitted content")
    return document, contents, decoded

def archive_from_parts(spec):
    parts = []
    for record in spec["parts"]:
        data = checked((HERE / record["path"]).read_bytes(),
                       record, "whole exact base64 part")
        need(data.endswith(b"\n") and b"\n" not in data[:-1],
             "one canonical base64 line per part")
        parts.append(data[:-1])
    text = b"".join(parts)
    raw = base64.b64decode(text, validate=True)
    need(base64.b64encode(raw) == text, "whole canonical archive encoding")
    return checked(raw, spec["gzip"], "complete reassembled original gzip")

def write_new(root, relative, raw, mode):
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                 mode)
    try:
        with os.fdopen(fd, "wb") as output:
            output.write(raw)
        os.chmod(target, mode)
        st = target.lstat()
        need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and
             stat.S_IMODE(st.st_mode) == mode and target.read_bytes() == raw,
             "complete restored copy bytes and mode")
    except BaseException:
        # A failed copy is retained for review. No original path is modified.
        raise

def check_public_records(files, contents, base):
    def get(relative):
        name = base + "/" + relative
        record = files[name]
        return contents[record["content_sha256"]]
    worker_raw = checked(get("observed/pure/report.json"), {
        "bytes": 844626,
        "sha256": "131fe7469ab534df3cff1e7c5be6914c8e5cc63e3dde81627fc32336c5a870cc"
    }, "complete original worker")
    worker = json.loads(worker_raw)
    need(worker["status"] ==
         "PASS_ALL_PUBLIC_SPATIAL192_EXACT_FIELDS_AND_COMPLETE_TRAFFIC",
         "original worker status")
    for key, value in {"cases": 192, "backward_cycles": 384, "snapshots": 2850,
                       "frames": 9444, "compared_fields": 34200}.items():
        need(worker[key] == value, "unchanged original " + key)
    need(worker["public_tensor_fields"] == FIELDS, "all twelve original fields")
    for key in ["all_fixed_reference_fields_retained",
                "all_original_mathematical_cases_preserved",
                "all_original_resources_admitted", "every_public_frame_replayed",
                "historical_fixed_reference_unchanged",
                "public_numerical_qualification_granted",
                "reference_environment_rebound"]:
        need(worker[key] is True, "original successful gate " + key)
    for key in ["NaN_payloads_normalized", "Torch_executed",
                "native_executed", "host_expected_numeric_values_computed",
                "numerical_tolerance_used", "old_current_custody_restored",
                "original_fourteen_field_qualification", "process_memory_accessed",
                "reference_recollected", "signed_zero_normalized",
                "full_PyTorch_rewrite_complete"]:
        need(worker[key] is False, "unchanged qualification boundary " + key)
    need(worker["audit"] == {"Torch_import_attempts": 0, "process_attempts": 0},
         "original pure execution audit")
    need(len(worker["all_inputs"]) == 2371,
         "all original physical input records preserved")
    expected_image = {
        "source": {"bytes": 11877133, "sha256":
          "24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"},
        "native": {"bytes": 13447168, "sha256":
          "57d0ac5576d3826a56d928a10256dffa767d20473d5e534531c4663c04532ac5"},
        "pair": {"bytes": 119595, "sha256":
          "911768b2174f03498a0f67b51f268e89ff859d91f806ba263ac8ca70f6ccb4e1"}}
    for key, expected in expected_image.items():
        need(all(worker[key][k] == v for k, v in expected.items()),
             "this exact image " + key)
    actual = get("observed/pure/actual-public-field-comparison.json")
    replay = get("observed/pure/replayed-public-field-comparison.json")
    need(actual == replay, "two original complete comparison bytes identical")
    checked(actual, {"bytes": 943, "sha256":
       "2e07119600cf07ff50876a9a361af95175019c498bf6739d56d14ad2bebeeb10"},
       "whole comparison")
    compare = json.loads(actual)
    need(compare["status"] == "PASS_ALL_PUBLIC_SPATIAL192_FIELDS" and
         compare["all_twelve_public_fields"] == FIELDS and
         compare["compared_fields"] == 34200 and
         compare["compared_snapshots"] == 2850 and
         compare["reference_cycles"] == 384 and compare["cases"] == 192,
         "original complete comparison counts")
    for key in ["differences", "failed_native_cases", "failed_native_rejections"]:
        need(compare[key] == [], "complete original empty failure list " + key)
    traffic_raw = checked(get("observed/pure/complete-public-traffic-replay.json"),
         {"bytes": 234938, "sha256":
          "742139a2867fac861aa2fa559270772607bb6598ae7c46ef195e46f85d6079c3"},
         "complete original traffic proof")
    traffic = json.loads(traffic_raw)
    need(traffic["status"] == "PASS_ALL_ORIGINAL_NORMAL_PUBLIC_FRAMES_REPLAYED"
         and traffic["cases"] == 192 and traffic["frames"] == 9444 and
         len(traffic["cases_proofs"]) == 192,
         "every original public frame replayed")
    cycles = snapshots = frames = 0
    for i in range(192):
        case = json.loads(get("observed/pure/case-%03d/report.json" % i))
        need(case["status"] == "PASS_PUBLIC_NATIVE_OBSERVATION" and
             case["error"] is None and case["contract_failures"] == [],
             "complete original case " + str(i))
        need(case["only_public_protocol_used"] is True,
             "ordinary public case protocol")
        for key in ["Torch_executed", "native_executed", "process_memory_accessed",
                    "original_fourteen_field_Owner_qualification"]:
            need(case[key] is False, "pure replay scope " + key)
        cycles += len(case["cycles"])
        snapshots += case["snapshot_count"]
        frames += case["frames"]
    need((cycles, snapshots, frames) == (384, 2850, 9444),
         "all 192 original case reports complete")
    return {"cases": 192, "cycles": cycles, "snapshots": snapshots, "frames": frames,
            "compared_fields": 34200, "public_fields": 12, **expected_image}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reference-archive", required=True, type=Path,
                    help="exact complete-originals.json.gz from immutable 332500")
    ap.add_argument("--output", required=True, type=Path,
                    help="new directory for copies; original H paths are never written")
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    spec = json.loads((HERE / "reassembly.json").read_bytes())
    archives = {"actual72c5": checked(a.reference_archive.read_bytes(),
                  spec["archives"]["actual72c5"]["gzip"], "fixed reference archive")}
    for name in ["actual7402", "actual7402_nested"]:
        archives[name] = archive_from_parts(spec["archives"][name])
    unpacked = {name: unpack(raw, spec["archives"][name])
                for name, raw in archives.items()}
    files, contents = {}, {}
    duplicate_names = []
    for name in ["actual7402", "actual7402_nested"]:
        document, member_contents, decoded = unpacked[name]
        write_new(a.output, name + ".json.gz", archives[name], 0o644)
        write_new(a.output, name + ".json", decoded, 0o644)
        for path, record in document["files"].items():
            if path in files:
                need(files[path] == record, "same original duplicate physical record")
                duplicate_names.append(path)
            files[path] = record
        for digest, raw in member_contents.items():
            need(digest not in contents or contents[digest] == raw,
                 "identical complete duplicate content")
            contents[digest] = raw
    need(len(files) == 380 and len(duplicate_names) == 1 and
         duplicate_names[0] == spec["original_pure_root"] + "/observed/pure/report.json",
         "exact 32 + 349 - 1 whole original file union")
    inventory_flags_false = 0
    for name in ["actual7402", "actual7402_nested"]:
        for row in unpacked[name][0]["output_inventory"]:
            need(row["path"] in files, "all nested inventory paths actually archived")
            record = files[row["path"]]
            need(row["bytes"] == record["bytes"] and row["mode"] == record["mode"],
                 "complete inventory entry agrees with whole original file")
            inventory_flags_false += int(row["archived"] is False)
    modes = collections.Counter(row["mode"] for row in files.values())
    need(modes == {0o600: 219, 0o644: 161}, "all exact original modes retained")
    for path, record in files.items():
        write_new(a.output, "files/" + path.lstrip("/"),
                  contents[record["content_sha256"]], record["mode"])
    result = check_public_records(files, contents, spec["original_pure_root"])
    book = json.loads((HERE / "lossless-original-SDK-reassembly.json").read_bytes())
    count = total = 0
    for name, document in book["documents"].items():
        text = document["template"]
        for binding in document["bindings"]:
            raw = archives[binding["archive"]][binding["offset"]:
                              binding["offset"] + binding["bytes"]]
            need(len(raw) == binding["bytes"] and
                 hashlib.sha256(raw).hexdigest() == binding["binary_sha256"],
                 "original SDK binary range from exact original archive")
            encoded = base64.b64encode(raw).decode("ascii")
            need(len(encoded) == binding["base64_bytes"] and
                 text.count(binding["marker"]) == binding["occurrences"],
                 "original SDK payload occurrence population")
            text = text.replace(binding["marker"], encoded)
        raw = checked(text.encode("utf-8"), document["whole_original"],
                      "whole reconstructed original SDK JSON bytes")
        write_new(a.output, "original-SDK/" + name + ".json", raw, 0o644)
        count += 1
        total += len(raw)
    need(count == book["original_SDK_documents"] and
         total == book["complete_original_SDK_bytes"],
         "complete original SDK documents, no truncation")
    result.update({
        "schema": "heptatorch.complete-7402-original-records-readback.v1",
        "status": "PASS_COMPLETE_ORIGINAL_FILES_AND_PUBLIC192_JOIN",
        "unique_original_files": len(files), "mode_counts": dict(modes),
        "all_original_inventoried_files_present": True,
        "inventory_archived_flags_false_retained": inventory_flags_false,
        "inventory_flags_are_exporter_directory_time_snapshots": True,
        "original_SDK_documents": count, "original_SDK_bytes": total,
        "all_original_physical_integers_preserved": True,
        "restored_copy_inodes_are_not_original_inodes": True,
        "all_2371_worker_input_records_preserved": True,
        "all_2371_physical_inputs_reread_locally": False,
        "new_native_or_Torch_execution": False,
        "old_current_custody_restored": False,
        "original_fourteen_field_qualification": False,
        "full_PyTorch_rewrite_complete": False})
    raw = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode("utf-8")
    write_new(a.output, "readback-report.json", raw, 0o644)
    print(raw.decode("utf-8"), end="")

if __name__ == "__main__":
    main()
