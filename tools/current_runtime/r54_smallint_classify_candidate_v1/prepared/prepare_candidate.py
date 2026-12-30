"""Prepare a two-function HIA candidate from the exact current 110-file archive.

This performs source checks only.  It does not compile, run native code, or
transfer any qualification from the input archive to the candidate.
"""
from pathlib import Path
import hashlib
import json
import re
import tarfile
import types


CONTROL_ROOT = Path(__file__).resolve().parent
HERE = CONTROL_ROOT / "prepared-v2"
WORK = CONTROL_ROOT.parent
ARCHIVE = WORK / "type54-static/SOURCE.tar.xz"
INDEX = WORK / "type54-static/SOURCE_INDEX.json"
PREFIX = "source82/tools/current_runtime/source/"
RUNTIME = PREFIX + "runtime.hepta"
MANIFEST = PREFIX + "manifest.json"
BUILDER = "source82/tools/current_runtime/build.py"
BASE_RUNTIME = {"bytes": 15712633, "sha256": "8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395"}
BASE_ARCHIVE = {"bytes": 2585348, "sha256": "4017b0ce64d6187a5ff9fc9dba042a908d838475c43d044232e66c63083fa8c9"}
TARGETS = {
    "rankn_typed_classify_common_tensor": "scan3920v1_08",
    "rankn_typed_classify_layout": "scan3920v1_07",
}


def need(ok, text):
    if not ok:
        raise ValueError(text)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def write(name, raw):
    path = HERE / name
    if path.exists():
        need(path.read_bytes() == raw, "different existing output: " + name)
    else:
        path.write_bytes(raw)


def function(raw, name):
    match = re.search(rb"^fn " + name.encode() + rb"\([^\n]*\n.*?^end\n", raw, re.M | re.S)
    need(match is not None, "missing complete function " + name)
    return match.start(), match.group()


def edit(raw, before, after):
    before, after = before.encode(), after.encode()
    need(raw.count(before) == 1, "ambiguous edit")
    offset = raw.index(before)
    result = raw[:offset] + after + raw[offset + len(before):]
    row = {"offset": offset, "before_utf8": before.decode(), "after_utf8": after.decode(),
           "whole_before": pin(raw), "whole_after": pin(result)}
    need(result[:offset] + before + result[offset + len(after):] == raw, "inverse")
    return result, row


def derive_common(before):
    raw, first = edit(before,
        "fn rankn_typed_classify_common_tensor(s:mutbuf,left:u64,right:u64,action:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,left:u64,right:u64,action:u64)\n",
        "fn rankn_typed_classify_common_tensor(si_s:mutbuf,si_left:u64,si_right:u64,si_action:u64) -> (u64) effects(read,write,trap) entry(smallint_entry)\n"
        "block smallint_entry(si_s:mutbuf,si_left:u64,si_right:u64,si_action:u64)\n"
        "  si_dtype:u64 = call(si_s,si_left) {\"function\":\"tensor_dtype\"}\n"
        "  si_first:u64 = const() {\"value\":9}\n"
        "  si_last:u64 = const() {\"value\":12}\n"
        "  si_lower:bool = compare.ge(si_dtype,si_first)\n"
        "  si_upper:bool = compare.le(si_dtype,si_last)\n"
        "  si_small:bool = bool.and(si_lower,si_upper)\n"
        "  branch si_small admit_right(si_s,si_left,si_right,si_action) start(si_s,si_left,si_right,si_action)\n"
        "block start(s:mutbuf,left:u64,right:u64,action:u64)\n")
    raw, second = edit(raw,
        "block admit_right(ar_s:mutbuf,ar_left:u64,ar_right:u64,ar_action:u64)\n",
        "block admit_right(sr_s:mutbuf,sr_left:u64,sr_right:u64,sr_action:u64)\n"
        "  sr_dtype:u64 = call(sr_s,sr_right) {\"function\":\"tensor_dtype\"}\n"
        "  sr_first:u64 = const() {\"value\":9}\n"
        "  sr_last:u64 = const() {\"value\":12}\n"
        "  sr_lower:bool = compare.ge(sr_dtype,sr_first)\n"
        "  sr_upper:bool = compare.le(sr_dtype,sr_last)\n"
        "  sr_small:bool = bool.and(sr_lower,sr_upper)\n"
        "  branch sr_small geometry(sr_s,sr_left,sr_right,sr_action) legacy_admit_right(sr_s,sr_left,sr_right,sr_action)\n"
        "block legacy_admit_right(ar_s:mutbuf,ar_left:u64,ar_right:u64,ar_action:u64)\n")
    return raw, [first, second]


def derive_layout(before):
    return edit(before,
        "  v12:bool = bool.or(v9,v11)\n",
        "  original_integral:bool = bool.or(v9,v11)\n"
        "  small_first:u64 = const() {\"value\":9}\n"
        "  small_last:u64 = const() {\"value\":12}\n"
        "  small_lower:bool = compare.ge(v7,small_first)\n"
        "  small_upper:bool = compare.le(v7,small_last)\n"
        "  small_integral:bool = bool.and(small_lower,small_upper)\n"
        "  v12:bool = bool.or(original_integral,small_integral)\n")


def main():
    HERE.mkdir(exist_ok=True)
    archive_raw = ARCHIVE.read_bytes()
    need(pin(archive_raw) == BASE_ARCHIVE, "archive pin")
    index_raw = INDEX.read_bytes()
    index = json.loads(index_raw)
    originals = {}
    with tarfile.open(ARCHIVE, "r:xz") as archive:
        members = archive.getmembers()
        need(len(members) == 110 and all(m.isfile() for m in members), "110 regular members")
        need(len({m.name for m in members}) == 110, "unique archive members")
        need({m.name for m in members} == set(index["files"]), "complete archive closed set")
        for member in members:
            raw = archive.extractfile(member).read()
            need(pin(raw) == index["files"][member.name], "member pin: " + member.name)
            originals[member.name] = raw
    need(pin(originals[RUNTIME]) == BASE_RUNTIME, "runtime pin")
    need(originals[RUNTIME] == (WORK / "sgd-original3043-performance-audit-v1/runtime.hepta").read_bytes(), "independent current runtime copy")
    builder = types.ModuleType("original_current_builder")
    builder.__file__ = str(HERE / "original_build.py")
    exec(compile(originals[BUILDER], builder.__file__, "exec"), builder.__dict__)
    before_manifest = json.loads(originals[MANIFEST])
    need(len(before_manifest["units"]) == 64 and len(builder.LIMITS) == 14, "original 64/14")
    virtual_root = Path("/complete-current-source")
    def check(manifest, files):
        def bind(path, expected):
            name = PREFIX + str(path.relative_to(virtual_root))
            raw = files[name]
            need(hashlib.sha256(raw).hexdigest() == expected, "bound source " + name)
            return raw
        return builder.check_sources(manifest, virtual_root, bind)
    _, before_units, before_summary = check(before_manifest, originals)
    modified = dict(originals)
    function_rows, whole_edits = {}, []
    for name, owner in TARGETS.items():
        offset, before = function(originals[RUNTIME], name)
        if name == "rankn_typed_classify_common_tensor":
            after, edits = derive_common(before)
        else:
            after, one = derive_layout(before)
            edits = [one]
        unit_path = PREFIX + "units/" + owner + ".hepta"
        need(function(originals[unit_path], name)[1] == before, "aggregate/owner full body")
        for path in [RUNTIME, unit_path]:
            modified[path], row = edit(modified[path], before.decode(), after.decode())
            whole_edits.append({"path": path, **row})
        function_rows[name] = {"owner": owner, "runtime_offset": offset,
            "before": pin(before), "after": pin(after), "before_utf8": before.decode(),
            "after_utf8": after.decode(), "edits": edits}
        write(name + ".before.hepta", before)
        write(name + ".after.hepta", after)
    after_manifest = json.loads(originals[MANIFEST])
    after_manifest["name"] = "heptatorch-r54-smallint-classify-candidate-v1"
    parsed = builder.parse_source(modified[RUNTIME])
    after_manifest["runtime"]["sha256"] = pin(modified[RUNTIME])["sha256"]
    for key in ("functions", "blocks", "instructions"):
        after_manifest["runtime"][key] = parsed[key]
    need("expected_native_sha256" not in after_manifest, "candidate must not inherit native pin")
    for row in after_manifest["units"]:
        path = PREFIX + row["path"]
        if modified[path] != originals[path]:
            row["sha256"] = pin(modified[path])["sha256"]
            need("expected_object_sha256" not in row, "candidate must not inherit object pin")
    modified[MANIFEST] = enc(after_manifest)
    _, after_units, after_summary = check(after_manifest, modified)
    need(before_summary["module_dependencies"] == after_summary["module_dependencies"], "dependency graph changed")
    need(before_summary["functions"] == after_summary["functions"] == 4470, "complete definitions")
    need(before_summary["global_exports"] == after_summary["global_exports"], "global provider population")
    for (_, _, b), (_, _, a) in zip(before_units, after_units):
        need(b["signatures"] == a["signatures"] and b["exports"] == a["exports"], "complete ABI/import/export identity")
    original_parsed = builder.parse_source(originals[RUNTIME])
    changed_functions = sorted(n for n in parsed["definitions"] if parsed["definitions"][n] != original_parsed["definitions"][n])
    need(changed_functions == sorted(TARGETS), "exact two changed functions")
    need(original_parsed["definitions"]["rankn_mixed_compare_admit"] == parsed["definitions"]["rankn_mixed_compare_admit"], "shared comparison admission changed")
    changed_paths = sorted(p for p in originals if originals[p] != modified[p])
    need(changed_paths == sorted([RUNTIME, MANIFEST, PREFIX + "units/scan3920v1_07.hepta", PREFIX + "units/scan3920v1_08.hepta"]), "exact four changed files")
    support_names = ["rankn_mixed_compare_admit", "tensor_dtype", "dptr", "getw", "so_uget", "so_data_base", "object_address", "terror", "rankn_typed_classify_command", "rankn_typed_classify_fill", "rankn_typed_classify_value", "rankn_typed_classify_emit_response", "rankn_lookup", "rankn_created_result", "rankn_make_descriptor", "rankn_minmax_layout", "rankn_clone_common_layout", "rankn_half_classify_layout", "rankn_f32_classify_layout", "rankn_f64_classify_layout", "rankn_f32_classify_value", "rankn_f64_classify_value", "rankn_f16_classify_value", "rankn_bf16_classify_value", "typed_load", "typed_store", "dtype_width"]
    support = {n: {**pin(original_parsed["definitions"][n]), "text": original_parsed["definitions"][n].decode()} for n in support_names}
    for path in changed_paths:
        if path != RUNTIME:
            write(Path(path).name + ".before", originals[path])
            write(Path(path).name + ".after", modified[path])
    write("ORIGINAL_BUILD.py", originals[BUILDER])
    write("SUPPORT_FUNCTIONS.json", enc(support))
    patch = {"schema": "heptatorch.r54.smallint-classify.source-patch.v1", "baseline_archive": BASE_ARCHIVE,
        "baseline_index": pin(index_raw), "baseline_runtime": BASE_RUNTIME, "functions": function_rows,
        "whole_file_edits": whole_edits, "manifest_before_utf8": originals[MANIFEST].decode(),
        "manifest_after_utf8": modified[MANIFEST].decode(), "changed_files": {p: {"before": pin(originals[p]), "after": pin(modified[p])} for p in changed_paths},
        "all110_before": {p: pin(v) for p, v in originals.items()}, "all110_after": {p: pin(v) for p, v in modified.items()},
        "qualification": {"source_only": True, "native": None, "original65": None, "reference": None, "full_contract": False}}
    write("PATCH_WITH_WHOLE_INVERSES.json", enc(patch))
    report = {"schema": "heptatorch.r54.smallint-classify.source-preparation.v1", "status": "PASS_SOURCE_PREPARATION_ONLY",
        "before": before_summary, "after": after_summary, "original_limits": builder.LIMITS,
        "exact_changed_functions": changed_functions, "changed_files": changed_paths, "unchanged_files": 106,
        "all64_abis_exports_imports_identical": True, "all4470_definitions_matched_to_owners": True,
        "shared_mixed_comparison_unchanged": True, "native_image_limit": 16777216,
        "baseline_image_bytes": 16773120, "baseline_remaining_bytes": 4096,
        "new_image_size": None, "local_source_parser_is_not_native_hia_compiler": True,
        "complete_input_archive_final_pin": pin(ARCHIVE.read_bytes())}
    need(report["complete_input_archive_final_pin"] == BASE_ARCHIVE, "final complete archive reread")
    write("SOURCE_PREPARATION_REPORT.json", enc(report))
    print(json.dumps({"status": report["status"], "runtime": pin(modified[RUNTIME]),
        "counts": {k: after_summary[k] for k in ("functions", "blocks", "instructions", "global_exports")},
        "changed_files": changed_paths, "patch": pin(enc(patch))}, sort_keys=True))


if __name__ == "__main__":
    main()
