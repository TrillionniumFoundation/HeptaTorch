#!/usr/bin/env python3
"""Read both actual joint3836 builds through both complete original file readers."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
BAD = ("timed_out", "forced_cleanup", "execution_error", "cleanup_errors",
       "terminated_process_groups", "running_descendants_after_cleanup")

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def save(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)

def module(path, raw, name):
    obj = types.ModuleType(name)
    obj.__file__ = str(path)
    sys.modules[name] = obj
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), obj.__dict__)
    return obj

def source_gate(expected):
    raw = (HERE / "source-lock.json").read_bytes()
    need(pin(raw)["sha256"] == expected, "explicit complete prepared source lock")
    lock = json.loads(raw)
    need(lock["schema"] == "heptatorch.original35.joint3836.complete-file-reader-source.v1", "reader source schema")
    rows = {row["path"]: row for row in lock["files"]}
    need(len(rows) == len(lock["files"]), "unique complete source population")
    need({p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}
         == set(rows) | {"source-lock.json"}, "closed complete source package")
    sources = {}
    for relative, row in rows.items():
        p = HERE / relative
        need(not p.is_symlink() and p.stat().st_nlink == 1
             and stat.S_IMODE(p.stat().st_mode) == row["mode"] == 0o644, "original source modes")
        data = p.read_bytes()
        need(pin(data) == {key: row[key] for key in ("bytes", "sha256")}, "whole source bytes")
        sources[relative] = data
    sources["source-lock.json"] = raw
    return sources

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--expected-source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original isolated no-site no-bytecode assertion execution")
    sources = source_gate(args.expected_source_lock_sha256)
    policy = json.loads(sources["reader-policy.json"])
    profile = policy["profile"]
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.original35.joint3836.original-file-reader-admission.v1",
        status="FAIL_ORIGINAL_FILE_READER_ADMISSION", numerical_qualification_granted=False,
        original35_qualified=False, same_image_F64_1124_1175_qualified=False,
        original14_Owner_qualified=False, process_memory_accessed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False)
    try:
        P = module(HERE / "basis-common3700-profile.py", sources["basis-common3700-profile.py"],
                   "joint3836_unchanged_original_physical_input_reader")
        inputs = P.Inputs()
        for relative, raw in sources.items():
            need(inputs.bind(HERE / relative, pin(raw)["sha256"]) == raw, "all complete bound source bytes")
        qpath = HERE / "tools/current_runtime/qualification.py"
        Q = module(qpath, sources["tools/current_runtime/qualification.py"], "joint3836_original_qualification")
        need(Q.SOURCE == profile["source_sha256"] and Q.IMAGE == profile["native_sha256"]
             and Q.FUNCTIONS == profile["functions"] == 3632 and Q.UNITS == profile["units"] == 31,
             "the actual projected source and image bind every original qualification predicate")
        gpath = HERE / "tools/current_runtime/unified_cpu/qualify.py"
        G = module(gpath, sources["tools/current_runtime/unified_cpu/qualify.py"], "joint3836_unchanged_original_generic_reader")
        need(pin(sources["tools/current_runtime/unified_cpu/qualify.py"])["sha256"]
             == "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b", "whole original generic reader")
        bridge_path = HERE / "tools/current_runtime" / policy["namespace"] / "builder_bridge.py"
        bridge = module(bridge_path, inputs.bind(bridge_path), "joint3836_complete_original_producer_bridge")
        manifest_raw = inputs.bind(Path(profile["source_manifest"]), policy["manifest"]["sha256"])
        need(pin(manifest_raw) == policy["manifest"], "complete actual partition manifest")
        manifest = json.loads(manifest_raw)
        buildroot = Path(policy["build_root"])
        pairraw = inputs.bind(buildroot / "paired.json", policy["pair"]["sha256"])
        need(pin(pairraw) == policy["pair"], "complete actual pair receipt")
        pair = json.loads(pairraw)
        need(pair["schema"] == "heptatorch.joint3836-retain800.paired-native.v1"
             and pair["status"] == "PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY"
             and pair["all_inputs_unchanged"] and pair["all_products_whole_bytes_and_modes_identical"]
             and pair["original_phase_timeout_seconds"] == 1200
             and pair["original_native_image_limit_bytes"] == 16777216,
             "entire original pair status and original bounds")
        need(pair["source"] == {key: policy["full_source"][key] for key in ("bytes", "sha256")}
             and pair["projected_source"] == policy["projected"] and pair["native"] == policy["native"],
             "distinct full source, actual projection, and actual image identities")
        need(pair["canonical"] == policy["canonical"] and pair["projection_package"] == policy["projection_package"],
             "complete canonical800 and retained projection package identities")
        for path, want in pair["inputs"].items():
            need(pin(inputs.bind(Path(path), want["sha256"])) == want, "complete actual pair input")
        results, readers = [], []
        for label, directory, wanted in zip(("first", "second"),
                (Path(profile["build_directory"]), Path(profile["second_build_directory"])), policy["builds"], strict=True):
            I = P.Inputs()
            started = time.monotonic()
            built = Q.admit_build(directory, I.bind, wanted["sha256"])
            original = I.values[directory / "build.json"]
            need(pin(original) == wanted and built == json.loads(original), "entire original receipt returned unchanged")
            expected_paths = bridge.expected_physical_paths(HERE, directory, Path(profile["source_manifest"]), manifest)
            need(sorted(I.records) == expected_paths and len(expected_paths) == 142,
                 "all142 distinct original source/object/link/producer file roles")
            generic_built, physical = G.admit_build(HERE, directory)
            need(generic_built == built, "the entire unchanged independent generic reader agrees")
            for path, raw in physical.items():
                need(I.bind(path, pin(raw)["sha256"]) == raw, "all original generic-reader physical files agree")
            for path, want in built["inputs"].items():
                need(pin(inputs.bind(Path(path), want["sha256"])) == want,
                     "every actual original producer input is independently read without path translation")
            I.recheck()
            save(out / (label + "-original-build.readback.json"), original)
            results.append(dict(name=label, elapsed_seconds=time.monotonic()-started,
                original_receipt=pin(original), all142_original_physical_roles_read=True,
                original_qualification_physical_paths=expected_paths,
                original_generic_reader_sha256=pin(sources["tools/current_runtime/unified_cpu/qualify.py"])["sha256"],
                whole_generic_and_qualification_receipts_equal=True,
                compiler_linker_processes=len(built["processes"]), complete_inputs=dict(I.records),
                complete_physical_identities={str(p):list(v) for p,v in I.identities.items()}))
            readers.append(I)
            print(json.dumps(dict(build=label, original_readers="PASS", roles=142,
                compiler_linker_processes=len(built["processes"])), sort_keys=True), flush=True)
        first, second = Path(profile["build_directory"]), Path(profile["second_build_directory"])
        names = ["runtime.hepta", "manifest.json", "heptatorch", "link.request.bin", "link.stderr",
                 "toolchain/stack-module-compiler", "toolchain/stack-linker-session"]
        names += [row["name"] + suffix for row in manifest["units"] for suffix in (".hepta", ".o", ".stderr")]
        need(len(names) == len(set(names)) == 100, "all3U+7 original product roles")
        products = []
        for directory in (first, second):
            need({p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file()}
                 == set(names) | {"build.json"}, "all actual native output files without omissions")
        for name in names:
            left, right = first / name, second / name
            raw = inputs.bind(left)
            need(inputs.bind(right) == raw, "whole identical independent product " + name)
            a, b = left.stat(), right.stat()
            need((a.st_dev, a.st_ino) != (b.st_dev, b.st_ino), "independently created current physical products")
            need(stat.S_IMODE(a.st_mode) == stat.S_IMODE(b.st_mode), "complete product modes agree")
            if name == "heptatorch":
                need(a.st_mode & 0o111 and os.access(left, os.X_OK) and os.access(right, os.X_OK), "actual executable images")
            products.append(dict(path=name, **pin(raw), mode=stat.S_IMODE(a.st_mode),
                whole_bytes_equal=True, independent_current_file_identities=True))
        selected = {row["path"]: row for row in products}
        need(pair["products_count"] == len(pair["products"]) == 66, "all original pair products")
        for row in pair["products"]:
            need(all(selected[row["path"]][key] == row[key] for key in ("bytes", "sha256", "mode")),
                 "all66 original paired product facts independently verified")
        for I in readers:
            I.recheck()
        inputs.recheck()
        need(source_gate(args.expected_source_lock_sha256) == sources, "all source bytes and modes unchanged")
        report.update(status="PASS_ORIGINAL_BUILD_READERS_CURRENT3836_FILES_ONLY", source=pair["source"],
            actual_projected_source=pair["projected_source"], native=pair["native"], functions=3632,
            unprojected_functions=3836, units=31, original_reader_results=results,
            complete_products=products, products_per_build=100, all66_original_selected_products_verified=True,
            all64_original_compiler_linker_receipts_read=True, all_original_fourteen_compile_limits_preserved=True,
            whole_inverse_records=json.loads(sources["whole-file-inverses.json"]),
            complete_source_lock=pin(sources["source-lock.json"]), complete_bound_inputs=inputs.records,
            all_complete_inputs_reread_unchanged=True, original_build_json_modified=False,
            original_source_capacity_profile_admission_still_required=True,
            whole35_preparation_and_same_image_numeric_gates_still_required=True)
    except BaseException:
        report["error"] = traceback.format_exc()
        save(out / "report.json", enc(report))
        raise
    save(out / "report.json", enc(report))
    print(json.dumps({key:report[key] for key in ("status", "functions", "unprojected_functions", "units",
        "products_per_build", "native", "original35_qualified")}, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
