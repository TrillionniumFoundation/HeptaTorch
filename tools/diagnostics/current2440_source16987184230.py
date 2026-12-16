#!/usr/bin/env python3
"""Verify the complete successful diagnostic artifact and export its exact current2440 HIA source for independent static review."""
import argparse
import ast
import base64
import collections
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import zipfile
import zlib

ARTIFACT = dict(id=16987184230, run_id=49776797928, job_id=153349396687,
    head_sha="cc354ba8214478d4925fe34edc7e60f62e03fb49", bytes=397663416,
    sha256="83ea830d938ec20b5b76608064dbfcd21cf17d3305abc631e730ea18156eb085")
SOURCE = dict(bytes=7567571,
    sha256="c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e")
NATIVE = dict(bytes=9187328,
    sha256="08e65d8207bf3908e0b1c826bc6d87d500e63a5d6455ddbb5d9eab3963dbe74a")
ORIGINAL_TAR = dict(bytes=6728058880,
    sha256="12b5035f9c02239d07be04c838f408cb47029028732a7b3596d04dc418719c28", members=67012)
DYNAMIC_ROOTS = ("incoming_contiguous_layout", "incoming_reshape_layout",
                 "incoming_zero_layout", "native_dropout_grad_layout")
ROOT = "readback/"
SELECTED = ROOT + "selected/"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FROZEN_FUNCTIONS = {
    "clone_state": {
        "bytes": 1199,
        "sha256": "ee7301418272b6c7c38e3183d3bf7461790aa5c6ded1d3df0b7532fc49a4ffb8"
    },
    "descriptor_page": {
        "bytes": 1221,
        "sha256": "4a99931d1f1f09330ddfee7763602ee9dc6cd817ef452a2949930cee22f89eb3"
    },
    "dptr": {
        "bytes": 475,
        "sha256": "627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038"
    },
    "entry": {
        "bytes": 19103,
        "sha256": "608ebc7c924f3d959fb0bfd3f3cfd9e6f04ee2b514d6edb956752cfc5adfb55a"
    },
    "getw": {
        "bytes": 809,
        "sha256": "ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a"
    },
    "graph_reset": {
        "bytes": 7186,
        "sha256": "7b9640361f1f8ebe7b7574cd10b9c1716e2d73aab58253ab6843838cda08d364"
    },
    "history_snapshot": {
        "bytes": 4674,
        "sha256": "c14f13f9c0984d1d6eae6ffcd84a58334f5166f8792283a908c628e47519ceee"
    },
    "incoming_contiguous_layout": {
        "bytes": 1652,
        "sha256": "9deb2fa4f1af185b14423507eb86e395216a512b157aa68ea19b45cfb9728549"
    },
    "incoming_reshape_layout": {
        "bytes": 8480,
        "sha256": "125a988a1bffd3f6bd0ae0fa0b7c0911feb878803d54d1347000c01f1560ead2"
    },
    "incoming_zero_layout": {
        "bytes": 2285,
        "sha256": "e49e252d8c6e0dc0554cf75bd88d6392e3bca53844cfb0e595e92da1a12f567a"
    },
    "init_state": {
        "bytes": 1061,
        "sha256": "8305c482c7c3837f32e0c8378bc5b036cc074c114d1a4cd8683f6c3626fcaae4"
    },
    "memory_fill": {
        "bytes": 390,
        "sha256": "b3aa298c637ee1a1e7aa09d38b39057b943d0f1afd8146dad464d057b507227f"
    },
    "native_dropout_grad_layout": {
        "bytes": 5218,
        "sha256": "aadbfc235b48c018fa5973db69ff1416b6323d9d7d7e8ea767ed51f8e122fe4d"
    },
    "object_address": {
        "bytes": 607,
        "sha256": "84dcf6bf58740d7859664891ed463c1024a46c75d13c1364d372eef319afd549"
    },
    "public_f64_empty_descriptor": {
        "bytes": 7757,
        "sha256": "a2b3b8bab74ba694533b879c2ad5de74936de2e0887ab9243a48546df482f0de"
    },
    "putw": {
        "bytes": 796,
        "sha256": "ad1771458252263f6f203cbf0780f949bba9288de5f367b088b908d6b851ba19"
    },
    "reply_error": {
        "bytes": 545,
        "sha256": "7773c67fa3f161dfb2f4bf5af1f28a57a498f2e008bd5db62a10618c4151954c"
    },
    "scalar_previous_typed_descriptor": {
        "bytes": 14438,
        "sha256": "41358513e833d2299683cdfe003221a15671f3562c65989a88059f74151710e8"
    },
    "so_state_init": {
        "bytes": 1012,
        "sha256": "87e91dae6ce04c09b7df9d1d253dd467d07227f6f56f2d12c7f0b86daa2d8011"
    },
    "state_header": {
        "bytes": 8930,
        "sha256": "1474cd592a1041c01c517e2bd27c206c07f826dfe498c1f4374212333633e980"
    }
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete current2440 source extraction: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def stable_key(info):
    return tuple(getattr(info, field) for field in
        ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink"))


def read(path, maximum):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and before.st_size <= maximum, "bounded ordinary single-link current input")
    raw = path.read_bytes()
    need(len(raw) == before.st_size and stable_key(before) == stable_key(path.lstat()),
         "complete input stable throughout reading")
    return raw


def file_identity(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link input artifact")
    digest, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        while True:
            block = stream.read(1 << 20)
            if not block:
                break
            digest.update(block)
            size += len(block)
    need(size == before.st_size and stable_key(before) == stable_key(path.lstat()),
         "complete artifact stable throughout hashing")
    return dict(bytes=size, sha256=digest.hexdigest())


def safe(name):
    path = PurePosixPath(name)
    need(name and not path.is_absolute() and str(path) == name
         and "\\" not in name and "\0" not in name
         and all(part not in (".", "..") for part in path.parts),
         "normalized contained complete member name")
    return path


def dump(path, value):
    with path.open("xb") as stream:
        stream.write(canonical(value) + b"\n")


def functions(raw):
    need(raw.startswith(HEADER), "complete actual HIA header")
    pattern = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
    matches = list(pattern.finditer(raw))
    result, at = {}, len(HEADER)
    for match in matches:
        name = match[1].decode("ascii")
        need(match.start() == at and name not in result, "each whole native function exactly once and in order")
        result[name] = match[0]
        at = match.end()
    need(at == len(raw) and len(result) == 2440
         and len(matches) == len(re.findall(rb"^fn ", raw, re.M))
         and HEADER + b"".join(result.values()) == raw,
         "all2440 functions consume and reconstruct every actual source byte")
    return result


def read_members(path):
    facts, retained, regular_count, total = {}, {}, 0, 0
    with zipfile.ZipFile(path) as bundle:
        infos = bundle.infolist()
        need(len(infos) <= 128, "bounded complete diagnostic member census")
        for info in infos:
            name = info.filename[:-1] if info.is_dir() else info.filename
            safe(name)
            need(name not in facts and not info.flag_bits & 1,
                 "unique unencrypted diagnostic member")
            mode = info.external_attr >> 16
            kind = stat.S_IFMT(mode)
            need(kind in (0, stat.S_IFDIR) if info.is_dir() else kind in (0, stat.S_IFREG),
                 "no diagnostic symlink or special-file extraction")
            need(info.file_size <= ORIGINAL_TAR["bytes"], "each member bounded by original evidence")
            wanted = (not info.is_dir() and
                (name in (ROOT + "diagnosis.json", ROOT + "selected-member-identities.json",
                          ROOT + "complete2440-function-identities.json", ROOT + "complete-manifest.json",
                          "official-artifact.json")
                 or name.endswith(".hepta")))
            if wanted:
                need(info.file_size <= 64 << 20, "bounded complete retained metadata or HIA input")
            digest, size, pieces = hashlib.sha256(), 0, []
            with bundle.open(info) as stream:
                while True:
                    block = stream.read(1 << 20)
                    if not block:
                        break
                    digest.update(block)
                    size += len(block)
                    if wanted:
                        pieces.append(block)
            need(size == info.file_size, "complete member through ZIP CRC and EOF")
            total += size
            need(total <= 2 * ORIGINAL_TAR["bytes"], "whole diagnostic uncompressed extent bounded")
            facts[name] = dict(bytes=size, sha256=digest.hexdigest(), mode=mode,
                kind="directory" if info.is_dir() else "file", crc32=info.CRC,
                compression=info.compress_type)
            if info.is_dir():
                need(size == 0, "empty directory entry")
            else:
                regular_count += 1
                if wanted:
                    raw = b"".join(pieces)
                    need(identity(raw) == {key: facts[name][key] for key in ("bytes", "sha256")},
                         "complete retained input equals streamed identity")
                    retained[name] = raw
        need(regular_count == 60, "all sixty actual diagnostic files, not a selected-only ZIP read")
    return facts, retained, total


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("zip", "metadata", "run", "jobs", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    inputs = {name: getattr(args, name).resolve(strict=True) for name in ("zip", "metadata", "run", "jobs")}
    output = args.output.resolve()
    need(not output.exists() and output not in inputs.values()
         and not any(output in path.parents for path in inputs.values()),
         "fresh independent output outside every retained input")
    self_path = Path(__file__).resolve(strict=True)
    self_raw = read(self_path, 1 << 20)
    ast.parse(self_raw, filename=str(self_path))
    initial = {name: read(inputs[name], 8 << 20) for name in ("metadata", "run", "jobs")}
    metadata, run, jobs = (json.loads(initial[name]) for name in ("metadata", "run", "jobs"))
    need(metadata["id"] == ARTIFACT["id"] and metadata["size_in_bytes"] == ARTIFACT["bytes"]
         and metadata["digest"] == "sha256:" + ARTIFACT["sha256"] and not metadata["expired"]
         and metadata["workflow_run"]["id"] == ARTIFACT["run_id"]
         and metadata["workflow_run"]["head_sha"] == ARTIFACT["head_sha"],
         "exact finalized diagnostic artifact and original receiving head")
    need(run["id"] == ARTIFACT["run_id"] and run["head_sha"] == ARTIFACT["head_sha"]
         and run["status"] == "completed" and run["conclusion"] == "success"
         and run["run_attempt"] == 1, "actual successful producer run")
    selected_jobs = [row for row in jobs["jobs"] if row["id"] == ARTIFACT["job_id"]]
    need(len(selected_jobs) == 1 and jobs["total_count"] == len(jobs["jobs"]) == 1,
         "complete unique actual producer job")
    job = selected_jobs[0]
    need(job["run_id"] == ARTIFACT["run_id"] and job["status"] == "completed"
         and job["conclusion"] == "success"
         and all(row["status"] == "completed" and row["conclusion"] == "success" for row in job["steps"]),
         "all actual producer steps succeeded")
    zip_identity = file_identity(inputs["zip"])
    need(zip_identity == {key: ARTIFACT[key] for key in ("bytes", "sha256")},
         "entire exact397663416-byte diagnostic ZIP")
    members, retained, total = read_members(inputs["zip"])
    for name in ("diagnosis.json", "selected-member-identities.json",
                 "complete2440-function-identities.json", "complete-manifest.json"):
        need(ROOT + name in retained, "complete diagnostic source record: " + name)
    diagnosis = json.loads(retained[ROOT + "diagnosis.json"])
    need(diagnosis["status"] == "PASS_COMPLETE_ORIGINAL_TYPED3104_PAGE_FAILURE_READBACK"
         and diagnosis["source"] == SOURCE and diagnosis["actual_native"] == NATIVE
         and diagnosis["actual_functions"] == 2440
         and diagnosis["full_original_members"] == ORIGINAL_TAR["members"]
         and diagnosis["original_tar"] == ORIGINAL_TAR
         and diagnosis["completed_native_cases"] == diagnosis["completed_native_sessions"] == 0
         and diagnosis["failure_case_index"] == 0 and diagnosis["original_FAILURE_preserved"]
         and diagnosis["selected_payloads_spooled_to_disk"]
         and diagnosis["complete_selected_payloads_rehashed_after_use"]
         and diagnosis["every_original_member_byte_mode_uid_gid_and_link_verified"]
         and diagnosis["all3104_actual_reference_rows_read"]
         and diagnosis["actual_reference_backwards"] == 24832
         and not diagnosis["original_failure_relabelled"]
         and not diagnosis["retained_code_imported"] and not diagnosis["retained_code_executed"]
         and not diagnosis["native_executed"] and not diagnosis["Torch_imported"]
         and not diagnosis["numerical_qualification_granted"],
         "complete actual source custody and original failed qualification preserved")
    need("official-artifact.json" in retained, "complete original producer artifact metadata retained")
    original_metadata = json.loads(retained["official-artifact.json"])
    original_artifact = diagnosis["original_artifact"]
    need(original_metadata["id"] == original_artifact["id"] == 16985185439
         and original_metadata["size_in_bytes"] == original_artifact["bytes"] == 3251174684
         and original_metadata["digest"] == "sha256:" + original_artifact["sha256"]
         and original_artifact["sha256"] == "3b57c746d3f13f3a04f51601dc9cf2521f2e931694d972f1c0a9b48079c4b0c3"
         and original_metadata["workflow_run"]["id"] == original_artifact["run_id"] == 49744537836
         and original_metadata["workflow_run"]["head_sha"] == original_artifact["head_sha"]
         and original_artifact["head_sha"] == "ff8f4c50b3cf43f26aa97c04b1625ac349ba41f7",
         "exact original failed3104 artifact identity is distinct from this successful diagnostic consumer")
    selected = json.loads(retained[ROOT + "selected-member-identities.json"])
    actual_selected = {name[len(SELECTED):]: {key: row[key] for key in ("bytes", "sha256")}
                       for name, row in members.items() if name.startswith(SELECTED) and row["kind"] == "file"}
    need(selected == actual_selected and len(selected) == diagnosis["selected_original_files"],
         "every selected original file retained and independently rehashed without omissions")
    manifest = json.loads(retained[ROOT + "complete-manifest.json"])
    index = {row["path"]: row for row in manifest["members"]}
    need(manifest["schema"] == "heptatorch-evidence-archive-v1"
         and manifest["qualification"] == "transport-only" and not manifest["missing_inputs"]
         and manifest["archive"]["sha256"] == ORIGINAL_TAR["sha256"]
         and manifest["archive"]["size"] == ORIGINAL_TAR["bytes"]
         and len(index) == len(manifest["members"]) == ORIGINAL_TAR["members"],
         "complete original67012-member manifest bound, without rereading or executing its native payload")
    for name, fact in selected.items():
        need(name in index and index[name]["kind"] == "file"
             and fact == dict(bytes=index[name]["size"], sha256=index[name]["sha256"]),
             "every diagnostic selected input matches its entire original member: " + name)
    source_paths = sorted(name for name, row in selected.items() if row == SOURCE)
    need(source_paths and all(SELECTED + name in retained for name in source_paths),
         "all actual complete aggregate copies retained")
    raw = retained[SELECTED + source_paths[0]]
    need(identity(raw) == SOURCE and all(retained[SELECTED + name] == raw for name in source_paths),
         "every byte of exact current c335 aggregate agrees across all retained copies")
    current = functions(raw)
    census = {name: identity(body) for name, body in current.items()}
    need(census == json.loads(retained[ROOT + "complete2440-function-identities.json"]),
         "independent full2440 function census equals retained producer census")
    callers = collections.defaultdict(set)
    direct = {}
    for name, body in current.items():
        direct[name] = sorted(set(value.decode("ascii") for value in
            re.findall(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"', body)))
        for callee in direct[name]:
            callers[callee].add(name)
    reverse = set(DYNAMIC_ROOTS)
    need(reverse <= set(current), "all four actual dynamic-rank/destination root functions")
    pending = list(reverse)
    while pending:
        name = pending.pop()
        for caller in callers[name]:
            if caller not in reverse:
                reverse.add(caller)
                pending.append(caller)
    primitive_writers = {name: identity(body) for name, body in current.items()
                         if re.search(rb"\bbuffer\.(?:store|fill_range|copy_range)\(", body)}
    direct_constant8_writes = {}
    for name, body in current.items():
        constants = dict(re.findall(rb'^\s+(\w+):u64 = const\(\) \{"value":(\d+)\}', body, re.M))
        sites = []
        for match in re.finditer(rb'^\s+.*? = call\(([^)]*)\) \{"function":"(putw|so_uput)"\}', body, re.M):
            arguments = match[1].split(b",")
            if len(arguments) >= 2 and constants.get(arguments[1]) == b"8":
                sites.append(dict(instruction=match[0].strip().decode("ascii"),
                                  callee=match[2].decode("ascii")))
        if sites:
            direct_constant8_writes[name] = dict(body=census[name], actual_sites=sites,
                Owner_header_buffer_identity_requires_callsite_review=True)
    primitive_operations = sorted(set(value.decode("ascii") for body in current.values()
        for value in re.findall(rb"\b(buffer\.[A-Za-z0-9_]+)\(", body)))
    literal4088 = sorted(name for name, body in current.items()
                        if re.search(rb'const\(\) \{"value":4088\}', body))
    ancestors = {name: dict(expected=expected, actual=census[name],
                           whole_body_equal=(expected == census[name]))
                 for name, expected in FROZEN_FUNCTIONS.items()}
    output.mkdir(parents=True, exist_ok=False)
    (output / "aggregate.hepta").write_bytes(raw)
    dump(output / "complete-diagnostic-member-identities.json", members)
    dump(output / "complete2440-function-identities.json", census)
    dump(output / "complete2440-callgraph.json", direct)
    dump(output / "complete-header-review-inputs.json", dict(
        exact_current_source=SOURCE, current_functions=2440,
        dynamic_destination_roots=list(DYNAMIC_ROOTS),
        complete_reverse_closure=sorted(reverse),
        complete_reverse_closure_bodies={name: census[name] for name in sorted(reverse)},
        complete_direct_buffer_writer_census=sorted(primitive_writers),
        complete_direct_buffer_writer_bodies=primitive_writers,
        all_buffer_primitive_operations=primitive_operations,
        complete_direct_constant8_write_census=direct_constant8_writes,
        literal4088_occurrences=literal4088, frozen_full_function_comparisons=ancestors,
        complete_dynamic_buffer_alias_and_rank_bound_review_performed=False,
        header4088_safety_not_established=True, numerical_qualification_granted=False))
    compressed_object = zlib.compressobj(9, zlib.DEFLATED, -15)
    packed = compressed_object.compress(raw) + compressed_object.flush()
    need(zlib.decompress(packed, -15) == raw, "whole lossless source transfer round trip")
    (output / "aggregate.deflate").write_bytes(packed)
    encoded = base64.b64encode(packed).decode("ascii")
    parts = [encoded[at:at + 16384] for at in range(0, len(encoded), 16384)]
    transfer = dict(schema="heptatorch.complete-hia-source-deflate-transfer.v1",
        encoding="base64-raw-deflate", source=SOURCE, compressed=identity(packed),
        base64_ascii=identity(encoded.encode("ascii")), chunks=len(parts), chunk_characters=16384)
    dump(output / "source-transfer.json", transfer)
    for name, original in initial.items():
        need(read(inputs[name], 8 << 20) == original, "complete official metadata unchanged after use")
    need(file_identity(inputs["zip"]) == zip_identity and read(self_path, 1 << 20) == self_raw,
         "complete original ZIP and current reader unchanged after all static analysis")
    need((output / "aggregate.hepta").read_bytes() == raw
         and (output / "aggregate.deflate").read_bytes() == packed,
         "whole emitted source and exact lossless transfer read back")
    report = dict(schema="heptatorch.current2440.source-extraction.v1",
        status="PASS_COMPLETE_CURRENT2440_SOURCE_EXTRACTION_NOT_HEADER_SAFETY",
        original_artifact=ARTIFACT, source=SOURCE, native=NATIVE,
        complete_actual_functions=2440, complete_diagnostic_regular_files=60,
        complete_diagnostic_members=len(members), complete_diagnostic_uncompressed_bytes=total,
        original_members_manifested=67012, all_original_selected_member_identities_match=True,
        complete_ancestor_function_comparisons=ancestors,
        complete_direct_constant8_write_census=direct_constant8_writes,
        dynamic_reverse_closure_functions=len(reverse), direct_primitive_writer_functions=len(primitive_writers),
        dynamic_writer_safety_review_still_required=True, header4088_safety_not_established=True,
        original_FAILURE_preserved=True, original_failure_relabelled=False,
        retained_code_imported=False, retained_code_executed=False, native_executed=False, Torch_imported=False,
        numerical_qualification_granted=False, current_reader=identity(self_raw),
        official_inputs={name: identity(value) for name, value in initial.items()},
        complete_source_transfer=transfer)
    dump(output / "report.json", report)
    print(json.dumps(report, sort_keys=True), flush=True)
    print(json.dumps(dict(status="COMPLETE_CURRENT2440_SOURCE_TRANSFER_BEGIN", transfer=transfer),
                     sort_keys=True), flush=True)
    for number, payload in enumerate(parts):
        print(json.dumps(dict(status="COMPLETE_CURRENT2440_SOURCE_TRANSFER_CHUNK",
            index=number, chunks=len(parts), data=payload), sort_keys=True), flush=True)
    print(json.dumps(dict(status="COMPLETE_CURRENT2440_SOURCE_TRANSFER_END", transfer=transfer),
                     sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
