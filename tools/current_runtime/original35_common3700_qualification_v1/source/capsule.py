#!/usr/bin/env python3
"""Complete-source capsule for the original qualification file reader."""
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
FIXED = {
    "basis-qualification.py": (7806, "f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6"),
    "basis-build.py": (18770, "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"),
    "builder_bridge.py": (11069, "8e3fbdd09e7452ae04cd462f0c0d27badba9cb4d6fe93f000956db0606aedca9"),
    "inspect_stack.py": (4962, "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"),
    "actual-profile.json": (5312, "92e0770c9619181f5563c55a9b06a1d8a276447ffd64edf34fd8a16827611f67"),
    "actual-source-manifest.json": (6316, "98dacd2545dfac2894c24f3f1128af1de1e9e4e96e326062cf59d1c008dd0d6f"),
    "original-first-build.json": (54502, "78495ad9113aa8cbb88ec3c83a1f17a872c731cbaf7845a7f6196c402e815c68"),
    "original-second-build.json": (54504, "d53e3a9463fa72fc0e2f905b21ca493d691e0177b4cc4950ffae2cc22630edf3"),
}
SOURCE = "e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"
IMAGE = "020fe49aa06cf8374357cb3d828c7577bcdafe72866171805f3ac4c45a857ba6"
BUILD = Path("/tmp/HeptaTorch-combined-core3700-native-H-v1/native-sampled-v1/build")
PROFILE_ROOT = Path("/tmp/HeptaTorch-original35-common3700-full-profile-H-v3")
OUTPUT_ROOT = Path("/tmp/HeptaTorch-original35-common3700-qualification-H-v1")
SCHEMA = "heptatorch.original35.current3700.original-qualification-source.v1"


def need(ok, message):
    if not ok:
        raise ValueError("original qualification capsule: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(raw):
    return {"bytes": len(raw), "sha256": sha(raw)}


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def identity(value):
    return (value.st_dev, value.st_ino, value.st_mode, value.st_size,
            value.st_mtime_ns, value.st_ctime_ns)


def read(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path,
         "canonical source path: " + str(path))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and stat.S_IMODE(before.st_mode) == 0o644,
         "complete regular single-link 0644 source: " + str(path))
    raw = path.read_bytes()
    need(identity(before) == identity(path.lstat()), "source unchanged during complete read")
    if expected is not None:
        if isinstance(expected, str):
            need(sha(raw) == expected, "entire expected source digest")
        else:
            need(pin(raw) == expected, "entire expected source bytes and digest")
    return raw


def load(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def validate_recorded(profile, manifest, builds):
    """Validate complete recorded source roles; this is not a physical build admission."""
    need(profile["schema"] == "heptatorch.successor.actual-two-cold-profile.v1"
         and profile["source_sha256"] == SOURCE and profile["native_sha256"] == IMAGE
         and profile["functions"] == 3700 and profile["units"] == 32,
         "one exact previously observed current3700 source and image")
    need(profile["numerical_qualification_granted"] is False
         and profile["historical_native_PASS_transferred"] is False,
         "profile carries no numerical or historical runtime qualification")
    need(profile["build_directory"] == str(BUILD / "native-first")
         and profile["second_build_directory"] == str(BUILD / "native-second")
         and profile["source_manifest"] == str(BUILD / "partition/manifest.json"),
         "real separate original build roots and original partition manifest")
    need(profile["manifest_sha256"] == FIXED["actual-source-manifest.json"][1]
         and profile["build_sha256"] == FIXED["original-first-build.json"][1]
         and profile["second_build_sha256"] == FIXED["original-second-build.json"][1],
         "all three exact original report pins")
    need(manifest["runtime"]["sha256"] == SOURCE and manifest["runtime"]["functions"] == 3700
         and len(manifest["units"]) == 32 and len(builds) == 2,
         "whole recorded aggregate and actual unit denominator")
    names = [entry["name"] for entry in manifest["units"]]
    need(len(set(names)) == 32 and profile["object_order"] == names
         and set(profile["object_sha256"]) == set(names),
         "complete ordered object and source census")
    for built, directory in zip(builds, (BUILD / "native-first", BUILD / "native-second"), strict=True):
        need(built["schema"] == "heptatorch.complete-runtime-build.v1"
             and built["status"] == "PASS_NATIVE_BUILD_ONLY"
             and built["source_sha256"] == SOURCE and built["native_sha256"] == IMAGE
             and built["manifest_sha256"] == profile["manifest_sha256"]
             and built["functions"] == 3700 and built["units_planned"] == 32
             and len(built["units"]) == 32 and len(built["processes"]) == 33,
             "the original complete build receipt and its actual denominators")
        need([row["name"] for row in built["units"]] == names
             and [row["name"] for row in built["processes"]] == names + ["link"],
             "complete compiler and linker order")
        need(built["objects_reused"] is False and built["all_inputs_unchanged"] is True
             and all(built[key] is False for key in (
                 "runtime_qualified", "full_pytorch_rewrite_complete", "historical_runtime_executed",
                 "result_executable_executed", "torch_executed")),
             "every original build-only scope flag remains false")
        for entry, unit, process in zip(manifest["units"], built["units"], built["processes"][:-1], strict=True):
            need(entry["path"] == "units/" + entry["name"] + ".hepta"
                 and unit["source_sha256"] == entry["sha256"]
                 and unit["object_sha256"] == profile["object_sha256"][entry["name"]],
                 "each complete source role and independently observed original object")
            path = BUILD / "partition" / entry["path"]
            need(type(process["input_bytes"]) is int and process["input_bytes"] > 0
                 and process["input_sha256"] == entry["sha256"]
                 and built["inputs"].get(str(path)) == dict(bytes=process["input_bytes"], sha256=entry["sha256"]),
                 "both original receipts bind the real partition unit path")
    need(builds[0]["units"] == builds[1]["units"], "both complete ordered original unit receipts agree")


def derive(files):
    bridge = load(HERE / "builder_bridge.py", files["builder_bridge.py"],
                  "original35_current3700_whole_builder_bridge")
    def bound(path, expected=None):
        path = Path(path)
        need(path.parent == HERE and path.name in files, "source derivation has a closed complete input")
        raw = read(path, expected)
        need(raw == files[path.name], "source derivation consumes the complete locked bytes")
        return raw
    profile = json.loads(files["actual-profile.json"])
    build_raw, build_inverse = bridge.staged_builder(bound)
    recipe, qualification_inverse = bridge.qualification_recipe(
        files["basis-qualification.py"], profile, bound)
    edits = [(r["label"], r["before"], r["after"]) for r in recipe["replacements"]]
    qualification_raw, repeated_inverse = bridge.derive(files["basis-qualification.py"], edits)
    need(repeated_inverse == qualification_inverse
         and len(qualification_inverse["edits"]) == 5 and len(build_inverse["edits"]) == 4,
         "the original complete five qualification and four builder source inverses")
    return bridge, qualification_raw, build_raw, qualification_inverse, build_inverse, recipe


def undo(actual, proof, original):
    need(pin(actual) == proof["derived"] and pin(original) == proof["original"],
         "whole inverse endpoints")
    restored = actual
    for row in reversed(proof["edits"]):
        offset, before, after = row["offset"], row["before"].encode(), row["after"].encode()
        need(restored[offset:offset + len(after)] == after, "whole inverse exact byte context")
        restored = restored[:offset] + before + restored[offset + len(after):]
    need(restored == original and proof["whole_original_inverse"] is True,
         "every original byte is recovered")
    return restored


def verify(expected_lock):
    need(__debug__ and not sys.flags.optimize, "all original Python assertions enabled")
    lock_raw = read(HERE / "source-lock.json", expected_lock)
    lock = json.loads(lock_raw)
    need(lock["schema"] == SCHEMA, "explicit source-only capsule schema")
    names = set(lock["files"])
    need(all(Path(name).name == name and name not in ("source-lock.json", ".", "..") for name in names),
         "flat closed source capsule")
    actual = {p.name for p in HERE.iterdir() if p.is_file()}
    need(actual == names | {"source-lock.json"} and all(p.is_file() for p in HERE.iterdir()),
         "all complete capsule files without additions or omissions")
    files = {name: read(HERE / name, expected) for name, expected in lock["files"].items()}
    for name, (size, digest) in FIXED.items():
        need(pin(files[name]) == dict(bytes=size, sha256=digest), "complete frozen predecessor: " + name)
    profile = json.loads(files["actual-profile.json"])
    manifest = json.loads(files["actual-source-manifest.json"])
    builds = [json.loads(files[name]) for name in ("original-first-build.json", "original-second-build.json")]
    validate_recorded(profile, manifest, builds)
    bridge, qraw, braw, qi, bi, recipe = derive(files)
    need(qraw == files["derived-qualification.py"] and braw == files["derived-build.py"],
         "only full declared source adaptations are present")
    need(enc(qi) == files["qualification-inverse.json"]
         and enc(bi) == files["builder-inverse.json"],
         "complete source inverse records agree byte for byte")
    undo(qraw, qi, files["basis-qualification.py"])
    undo(braw, bi, files["basis-build.py"])
    before = ast.parse(files["basis-qualification.py"])
    after = ast.parse(qraw)
    old_functions = {n.name: ast.dump(n, include_attributes=False)
                     for n in before.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    new_functions = {n.name: ast.dump(n, include_attributes=False)
                     for n in after.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    need(set(old_functions) == set(new_functions)
         and [n for n in old_functions if old_functions[n] != new_functions[n]] == ["admit_build"],
         "the original qualification entry and all other complete functions remain")
    for name, raw in files.items():
        if name.endswith(".py"):
            compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    policy = json.loads(files["policy.json"])
    need(policy["schema"] == "heptatorch.original35.current3700.original-qualification-policy.v1"
         and policy["profile_root"] == str(PROFILE_ROOT)
         and policy["profile_repository"] == str(PROFILE_ROOT / "repository")
         and policy["output_root"] == str(OUTPUT_ROOT)
         and policy["candidate_repository"] == str(OUTPUT_ROOT / "qualification-admission/candidate-repository"),
         "independent explicit source repository and fresh qualification output")
    source_map = policy["original_profile_sources"]
    need(len(source_map) == 75 and len(policy["physical_copy_sources"]) == 24,
         "all actual source51 and original physical source24 remain bound")
    need(all(not Path(p).is_absolute() and ".." not in Path(p).parts
             and Path(p).as_posix() == p for p in source_map),
         "all original source roles are complete repository-relative paths")
    active = "tools/current_runtime/original35_common3700_profile_v3/profile.py"
    callback = "tools/current_runtime/original35_common3700_source_inverse_v1/"
    need(policy["original_profile_script"] == dict(path=active, pin=dict(
             bytes=21998, sha256="db32d5497feed66a2441056e467a20d1f70529d437ab01f88072d33504f45a3c"))
         and source_map[active] == policy["original_profile_script"]["pin"]
         and source_map[callback + "source_inverse.py"]["sha256"] == policy["callback_sha256"]
         and source_map[callback + "source-lock.json"]["sha256"] == policy["callback_lock_sha256"],
         "all active source and callback entry pins agree before any child")
    for key, relative, size, digest in (
        ("actual_profile_report", "report.json", 26909,
         "1c2dddbff0a02a00ce0d34ea534a6ed752118bfa3b4a26b7d5fc2ba73bec77d0"),
        ("actual_profile", "actual-profile/profile.json", 5312,
         "92e0770c9619181f5563c55a9b06a1d8a276447ffd64edf34fd8a16827611f67"),
        ("actual_admission", "actual-profile/admission.json", 954135,
         "755e3b17ccab2f2e554b21414a34696d536d576289f63f0ac73716636b88c96f"),
    ):
        need(policy[key] == dict(path=str(PROFILE_ROOT / relative), pin=dict(bytes=size, sha256=digest)),
             "complete original actual admission identity: " + key)
    planned = [bridge.expected_physical_paths(
        Path(policy["candidate_repository"]), Path(profile[key]),
        Path(profile["source_manifest"]), manifest)
        for key in ("build_directory", "second_build_directory")]
    need(all(len(paths) == len(set(paths)) == 146 for paths in planned)
         and len(set(planned[0]) | set(planned[1])) == 250,
         "all original source, object, link, process-stream and producer file roles remain distinct")
    for name, raw in files.items():
        need(read(HERE / name) == raw, "every complete capsule source reread unchanged")
    need(read(HERE / "source-lock.json") == lock_raw, "whole source lock unchanged")
    return files, policy, bridge, dict(
        schema=SCHEMA, status="PASS_COMPLETE_ORIGINAL_QUALIFICATION_READER_SOURCE_ONLY",
        sources={name: pin(raw) for name, raw in files.items()}, source_lock=pin(lock_raw),
        complete_qualification_inverse=qi, complete_builder_inverse=bi,
        original_recipe=recipe, original_profile_sources=source_map,
        original_physical_build_roles=planned, source_only_role_census=[146, 146, 250],
        actual_candidate_build_file_admission_performed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        process_memory_accessed=False, original_fourteen_field_qualification=False,
        original35_numerically_qualified=False, same_image_F64_prerequisite_still_required=True,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
