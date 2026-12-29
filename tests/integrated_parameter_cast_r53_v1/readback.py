#!/usr/bin/env python3
"""Read every archived byte, fresh compiler result and original native case trace."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import tarfile
import types


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def module(name, path, raw):
    value = types.ModuleType(name)
    value.__file__ = path
    exec(compile(raw, path, "exec"), value.__dict__)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh independent readback receipt")
    archive_raw, index_compressed = args.archive.read_bytes(), args.index.read_bytes()
    index_raw = gzip.decompress(index_compressed)
    index = json.loads(index_raw)
    need(index["schema"] == "heptatorch.integrated-parameter-cast.complete-records.r53.v1"
         and pin(archive_raw) == index["archive"], "complete exact archive identity")
    files = {}
    with tarfile.open(fileobj=io.BytesIO(archive_raw), mode="r:xz") as archive:
        for member in archive:
            name = PurePosixPath(member.name)
            need(member.isfile() and not member.sparse and not name.is_absolute()
                 and ".." not in name.parts and str(name) == member.name
                 and member.name not in files and member.name in index["files"],
                 "safe unique indexed archive member")
            raw = archive.extractfile(member).read()
            need(pin(raw) == index["files"][member.name], "complete original archived bytes")
            files[member.name] = raw
    need(set(files) == set(index["files"]) and len(files) == index["complete_members"]
         and sum(len(r) for r in files.values()) == index["decoded_bytes"], "complete member and byte census")
    source_index = json.loads(files["source/SOURCE_INDEX.json"])
    source_report = json.loads(files["source/REPORT.json"])
    source_files = {n[len("source/candidate/"):]: pin(raw) for n, raw in files.items()
                    if n.startswith("source/candidate/")}
    need(source_files == source_index["files"] and len(source_files) == 110
         and source_index["unit_count"] == 64, "all complete actual source and client files")
    need(source_report["status"] == "PASS_INTEGRATED_PARAMETER_CAST_SOURCE_ONLY"
         and source_report["all110_exact_inverse"] and source_report["all64_original14_passed"]
         and source_report["all_native_ssa_passed"] and source_report["all_declarations_unique"]
         and source_report["all_operand_bindings_passed"], "all current source qualification gates")
    parent = json.loads(files["source/BASE_INDEX.original.json"])
    inverse = {n[len("source/candidate/"):]: raw for n, raw in files.items()
               if n.startswith("source/candidate/")}
    prefix = "source82/tools/current_runtime/source/"
    recipe = "controllers/tools/current_runtime/integrated_parameter_cast_r53_v1/"
    patch = json.loads(files[recipe + "PATCH_SPEC.json"])
    need({r["name"] for r in patch["functions"]} == set(source_report["physical_owners"])
         and len(patch["functions"]) == 2, "exact whole two-function inverse population")
    for owner, declarations in source_report["imported_declarations"].items():
        anchor = re.search(rb"^exports\([^\n]+\)\n", inverse[owner], re.M).group(0)
        added = anchor + declarations.encode()
        need(inverse[owner].count(added) == 1, "unique complete added import block")
        inverse[owner] = inverse[owner].replace(added, anchor, 1)
    for row in reversed(patch["functions"]):
        before, after = (files[recipe + row[side]["path"]] for side in ("before", "after"))
        for side, raw in (("before", before), ("after", after)):
            need(pin(raw) == {k: row[side][k] for k in ("bytes", "sha256")}, "whole-function recipe identity")
        for path in (prefix + "runtime.hepta", source_report["physical_owners"][row["name"]]):
            need(inverse[path].count(after) == 1, "complete unique HIA function postimage")
            inverse[path] = inverse[path].replace(after, before, 1)
    inverse[prefix + "manifest.json"] = files["source/BASE_MANIFEST.json"]
    need({name: pin(raw) for name, raw in inverse.items()} == parent["files"]
         and pin(files["source/BASE_INDEX.original.json"]) == source_report["parent_index"],
         "independent complete 110-file inverse to the selected highcomplex parent")
    native = pin(files["cold/native/heptatorch"])
    cold = json.loads(files["cold/COLD_PROCESS.json"])
    build = json.loads(files["cold/native/build.json"])
    manifest = json.loads(files["source/candidate/" + prefix + "manifest.json"])
    original = json.loads(files["controllers/tests/integrated_compat_r53_v1/FROZEN_INPUTS.json"])
    limits = original["limits"]
    need(cold["status"] == "PASS_INTEGRATED_PARAMETER_CAST_COLD_ONLY"
         and build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["objects_reused"] is False
         and build["all_inputs_unchanged"] and cold["all110_unchanged"]
         and cold["source_index"] == pin(files["source/SOURCE_INDEX.json"]), "one complete actual fresh build")
    need(len(limits) == 14 and limits == source_index["limits"] == cold["limits"] == build["limits"]
         and native == cold["native"] == index["native"]
         == {"bytes": build["native_bytes"], "sha256": build["native_sha256"]}
         and native["bytes"] <= limits["image_bytes"], "all original limits and exact actual image")
    need(build["compiler_sha256"] == original["toolchain"]["stack-module-compiler"]["sha256"]
         and build["linker_sha256"] == original["toolchain"]["stack-linker-session"]["sha256"],
         "original complete compiler and linker identities")
    need(build["manifest_sha256"] == source_files[prefix + "manifest.json"]["sha256"]
         and build["source_sha256"] == source_files[prefix + "runtime.hepta"]["sha256"],
         "cold build consumed the complete selected source and manifest")
    need(len(build["units"]) == len(manifest["units"]) == 64 and len(build["processes"]) == 65,
         "complete fresh 64 compiler and one linker census")
    for unit, expected, process in zip(build["units"], manifest["units"], build["processes"]):
        source = files["source/candidate/" + prefix + expected["path"]]
        obj = files["cold/native/" + unit["name"] + ".o"]
        need(unit["name"] == expected["name"] == process["name"]
             and pin(source) == {"bytes": process["input_bytes"], "sha256": process["input_sha256"]}
             and pin(source)["sha256"] == unit["source_sha256"] == expected["sha256"],
             "each compiler consumed the complete physical source unit")
        need(pin(obj) == {"bytes": unit["object_bytes"], "sha256": unit["object_sha256"]}
             == {"bytes": process["stdout_bytes"], "sha256": process["stdout_sha256"]}
             and files["cold/native/" + unit["name"] + ".stderr"] == b"",
             "complete native object and stderr bytes")
        need(len(source) <= limits["source_bytes"]
             and all(unit[key] <= limits[key] for key in ("functions", "blocks", "instructions", "object_bytes")),
             "all physical source and native object capacity records")
    need(all(p["started"] and p["exit_code"] == 0 and p["stdout_EOF"] and p["stderr_EOF"]
             and p["stderr_bytes"] == 0 and p["stderr_sha256"] == pin(b"")["sha256"]
             for p in build["processes"]), "all compiler/linker processes reached clean EOF")
    need(build["processes"][-1]["name"] == "link"
         and native == {"bytes": build["processes"][-1]["stdout_bytes"],
                        "sha256": build["processes"][-1]["stdout_sha256"]}, "complete original linker stdout")
    stack = build["stack"]
    need(build["processes"][-1]["input_bytes"] <= limits["link_bytes"]
         and stack["reserved_helper_and_startup_bytes"] == limits["stack_reserve_bytes"]
         and stack["maximum_path_bytes"] <= limits["stack_path_bytes"]
         and stack["required_stack_bytes"] <= limits["stack_bytes"], "original link and stack capacity gates")
    frozen = json.loads(files["controllers/tests/integrated_parameter_cast_r53_v1/FROZEN_INPUTS.json"])
    old_frozen = json.loads(files["controllers/tests/integrated_typed_owner_r53_v1/FROZEN_INPUTS.json"])
    plans = json.loads(files["controllers/tests/integrated_typed_owner_r53_v1/FIXED_PLANS.json"])
    for name, identity in frozen["files"].items():
        need(pin(files["controllers/" + name]) == identity, "all complete unchanged frozen controllers")
    checked, total_frames, native_processes = [], 0, 0
    populations = [("before", "parameter33", 29),
                   ("qualification/parameter33", "parameter33", 33)]
    for group, suite, expected_passed in populations:
        spec, plan = old_frozen["suites"][suite], plans[suite]
        reader_path = spec["reader"]
        reader_raw = files["controllers/" + reader_path]
        need(pin(reader_raw) == old_frozen["files"][reader_path], "exact original R52 native wire reader")
        reader = module("_cast_archive_" + suite, reader_path, reader_raw)
        inspect = reader.inspect_session if suite == "parameter33" else reader.inspect
        wrapper = json.loads(files[group + "/REPORT.json"])
        for role in frozen["roles"]:
            directory = group + "/" + role + "/"
            local = {n[len(directory):]: raw for n, raw in files.items() if n.startswith(directory)}
            report = json.loads(local["report.json"])
            need(local["plan.json"] == encode(plan) and pin(local["plan.json"]) == spec["plan"]
                 and [r["case"] for r in report["cases"]] == plan,
                 "complete unchanged original case plan and ordering")
            need(report["runner"] == old_frozen["files"][spec["runner"]]
                 and report["native"] == wrapper["native"] and report["all_inputs_unchanged"]
                 and report["passed"] == expected_passed and report["total"] == spec["cases"],
                 "original actual case counts and input custody")
            if group != "before":
                role_sources = {Path(n).name: p for n, p in source_files.items() if n.startswith(role + "/")}
                need(report["native"] == native and report["sources"] == role_sources, "same exact successor image and client")
            frames, failures = 0, []
            for row in report["cases"]:
                name = row["case"]["name"]
                need(json.loads(local[name + ".json"]) == row, "complete case equals aggregate")
                need(local[name + "/stderr.bin"] == b""
                     and local[name + "/stdout-after-responses.bin"] == b"",
                     "native stderr and trailing stdout remain empty")
                frames += inspect(local, name, row, report["native"])
                native_processes += 1
                if row["status"] != "PASS":
                    failures.append(name)
            need(frames == report["frames"] and len(report["cases"]) - len(failures) == report["passed"],
                 "all raw frame and actual pass counts")
            if group == "before":
                need(set(failures) == {"float16_strided", "bfloat16_strided", "float32_control_source0", "float32_control_source1"},
                     "all original four failures remain failures")
            else:
                need(not failures, "every original successor case passed")
            total_frames += frames
            checked.append({"group": group, "suite": suite, "role": role, "passed": report["passed"],
                            "total": report["total"], "frames": frames, "failures": failures,
                            "native": report["native"], "report": pin(local["report.json"])})
    need(native_processes == 132 and len(checked) == 4, "66 original baseline and 66 current native processes")
    record = {"schema": "heptatorch.integrated-parameter-cast.complete-readback.r53.v1", "status": "PASS",
              "archive": pin(archive_raw), "index": {"compressed": pin(index_compressed), "uncompressed": pin(index_raw)},
              "complete_members": len(files), "decoded_bytes": index["decoded_bytes"], "native": native,
              "all64_compiler_outputs_read_back": True, "all65_build_processes_complete": True,
              "all110_source_client_files_read_back": True, "all14_original_limits_preserved": True,
              "independent110_inverse_passed": True,
              "native_process_records": native_processes, "native_frame_pairs": total_frames,
              "populations": checked, "original_failures_preserved": True, "full680_qualified": False,
              "full_pytorch_rewrite_complete": False}
    with args.output.open("xb") as stream:
        stream.write(encode(record))
    print(json.dumps({k: record[k] for k in ("status", "complete_members", "decoded_bytes", "native_process_records", "native_frame_pairs")}, sort_keys=True))


if __name__ == "__main__":
    main()
