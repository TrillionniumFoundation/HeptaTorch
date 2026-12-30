#!/usr/bin/env python3
"""Independent byte/ABI review of the fixed small-integer classification patch."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import resource
import signal
import tarfile

ROOT = Path("/workspace/scratch/d5c0a953b5f8/smallint-independent-review-v1")
ARCHIVE = Path("/workspace/scratch/d5c0a953b5f8/type54-static/SOURCE.tar.xz")
def need(ok, message):
    if not ok:
        raise ValueError(message)
def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
def enc(x):
    return (json.dumps(x, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
def obj(raw):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            need(k not in result, "duplicate key")
            result[k] = v
        return result
    return json.loads(raw, object_pairs_hook=unique)
def read(name):
    return (ROOT / name).read_bytes()
def verify_pin(raw, row):
    need(pin(raw) == {"bytes": row["bytes"], "sha256": row["sha256"]}, "whole byte pin")
def replace_at(raw, e, reverse=False):
    old = e["after_utf8" if reverse else "before_utf8"].encode()
    new = e["before_utf8" if reverse else "after_utf8"].encode()
    verify_pin(raw, e["whole_after" if reverse else "whole_before"])
    at = e["offset"]
    need(raw[at:at + len(old)] == old, "exact positioned edit")
    out = raw[:at] + new + raw[at + len(old):]
    verify_pin(out, e["whole_before" if reverse else "whole_after"])
    return out
def sig_text(sig):
    return [[x.decode() for x in part] for part in sig]

def main():
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))
    signal.alarm(60)
    p_raw, support_raw, prep_raw, builder_raw = [read(n) for n in (
        "PATCH.json", "SUPPORT.json", "PREPARATION_REPORT.json", "ORIGINAL_BUILD.py")]
    p, support, prep = map(obj, (p_raw, support_raw, prep_raw))
    expected_inputs = obj(read("INPUT_PINS.json"))
    for n, raw in zip(("PATCH.json", "SUPPORT.json", "PREPARATION_REPORT.json", "ORIGINAL_BUILD.py"),
                      (p_raw, support_raw, prep_raw, builder_raw)):
        verify_pin(raw, expected_inputs[n])
    archive_raw = ARCHIVE.read_bytes()
    verify_pin(archive_raw, p["baseline_archive"])
    before = {}
    with tarfile.open(ARCHIVE, "r:xz") as archive:
        for member in archive:
            need(member.isfile() and member.name not in before, "110 unique regular source members")
            need(member.name in p["all110_before"], "fixed source member")
            raw = archive.extractfile(member).read()
            verify_pin(raw, p["all110_before"][member.name])
            before[member.name] = raw
    need(set(before) == set(p["all110_before"]) and len(before) == 110, "entire original 110")
    verify_pin(ARCHIVE.read_bytes(), p["baseline_archive"])
    after = dict(before)
    function_relations = []
    for name, f in p["functions"].items():
        old, new = f["before_utf8"].encode(), f["after_utf8"].encode()
        verify_pin(old, f["before"])
        verify_pin(new, f["after"])
        forward = old
        for e in f["edits"]:
            forward = replace_at(forward, e)
        need(forward == new, "complete function forward")
        inverse = new
        for e in reversed(f["edits"]):
            inverse = replace_at(inverse, e, True)
        need(inverse == old, "complete function inverse")
        function_relations.append({"name": name, "owner": f["owner"], "before": pin(old),
                                   "after": pin(new), "edits": len(f["edits"]),
                                   "full_forward_and_inverse": True})
    for e in p["whole_file_edits"]:
        after[e["path"]] = replace_at(after[e["path"]], e)
    manifest_path = "source82/tools/current_runtime/source/manifest.json"
    need(before[manifest_path] == p["manifest_before_utf8"].encode(), "whole original manifest")
    after[manifest_path] = p["manifest_after_utf8"].encode()
    need(set(after) == set(p["all110_after"]), "complete after members")
    for name, raw in after.items():
        verify_pin(raw, p["all110_after"][name])
    changed = sorted(n for n in before if before[n] != after[n])
    need(changed == sorted(p["changed_files"]) == sorted(prep["changed_files"]) and len(changed) == 4,
         "exact runtime manifest and two physical units")
    restored = dict(after)
    restored[manifest_path] = p["manifest_before_utf8"].encode()
    for e in reversed(p["whole_file_edits"]):
        restored[e["path"]] = replace_at(restored[e["path"]], e, True)
    need(all(restored[n] == raw for n, raw in before.items()), "entire 110 inverse")
    del restored, archive_raw
    spec = importlib.util.spec_from_file_location("fixed_original_smallint_builder", ROOT / "ORIGINAL_BUILD.py")
    M = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(M)
    need(M.LIMITS == prep["original_limits"] and len(M.LIMITS) == 14, "all original 14 limits")
    runtime_path = "source82/tools/current_runtime/source/runtime.hepta"
    old = M.parse_source(before[runtime_path])
    new = M.parse_source(after[runtime_path])
    need(len(old["definitions"]) == len(new["definitions"]) == 4470, "4470 exact population")
    need(old["signatures"] == new["signatures"], "all aggregate ABIs")
    changed_functions = sorted(n for n in old["definitions"] if old["definitions"][n] != new["definitions"][n])
    need(changed_functions == sorted(p["functions"]), "exact two changed bodies and no new function")
    for n, row in support.items():
        verify_pin(row["text"].encode(), row)
        need(old["definitions"][n] == new["definitions"][n] == row["text"].encode(), "whole fixed support body")
    need(len(support) == 27, "entire 27 support population")
    oldmanifest, newmanifest = obj(before[manifest_path]), obj(after[manifest_path])
    need(len(oldmanifest["units"]) == len(newmanifest["units"]) == 64, "64 units")
    unit_rows = []
    for a, b in zip(oldmanifest["units"], newmanifest["units"]):
        need(a["name"] == b["name"] and a["path"] == b["path"], "original 64 unit order")
        path = "source82/tools/current_runtime/source/" + a["path"]
        need(pin(before[path])["sha256"] == a["sha256"], "original unit whole bytes")
        need(pin(after[path])["sha256"] == b["sha256"], "current unit whole bytes")
        old_headers = {m[1].decode(): (M.signature(m), m[5] == b"external()")
                       for m in M.HEADER.finditer(before[path])}
        new_headers = {m[1].decode(): (M.signature(m), m[5] == b"external()")
                       for m in M.HEADER.finditer(after[path])}
        need(old_headers == new_headers, "whole unit declarations / types / effects / imports")
        old_export = re.search(rb"^exports\(.*\)$", before[path], re.M)
        new_export = re.search(rb"^exports\(.*\)$", after[path], re.M)
        need(old_export and new_export and old_export[0] == new_export[0], "whole exact ordered exports")
        if path in changed:
            op, np = M.parse_source(before[path], True), M.parse_source(after[path], True)
            need(op["imports"] == np["imports"] and op["signatures"] == np["signatures"],
                 "original unit parser ABI check")
            for n, body in np["definitions"].items():
                need(body == new["definitions"][n], "every changed-unit complete body against aggregate")
        unit_rows.append({"name": a["name"], "before": pin(before[path]), "after": pin(after[path]),
                          "declarations": len(old_headers), "exact_ABI_imports_ordered_exports": True})
    for which, parsed in (("before", old), ("after", new)):
        need(all(parsed[k] == prep[which][k] for k in ("functions", "blocks", "instructions")),
             "complete original parser counts")
    common_old = old["definitions"]["rankn_typed_classify_common_tensor"]
    common_new = new["definitions"]["rankn_typed_classify_common_tensor"]
    geometry_marker = b"block geometry("
    old_suffix, new_suffix = [raw[raw.index(geometry_marker):] for raw in (common_old, common_new)]
    need(old_suffix == new_suffix, "entire geometry allocation Bool descriptor fill validation error suffix")
    layout_old = old["definitions"]["rankn_typed_classify_layout"]
    layout_new = new["definitions"]["rankn_typed_classify_layout"]
    marker = b"  branch v12 integral("
    layout_tail = layout_old[layout_old.index(marker):]
    need(layout_tail == layout_new[layout_new.index(marker):], "complete old layout branch bodies")
    callers = {target: sorted(n for n, targets in new["calls"].items() if target in targets)
               for target in p["functions"]}
    need(callers["rankn_typed_classify_common_tensor"] == ["rankn_typed_classify_command"]
         and callers["rankn_typed_classify_layout"] == ["rankn_typed_classify_common_tensor"],
         "complete public unary caller population")
    command = new["definitions"]["rankn_typed_classify_command"]
    need(b"binary(ll_o,ll_s,ll_at,ll_action,startnode,left,left)" in command
         and b'{"function":"rankn_lookup"}' in command
         and b'{"function":"rankn_created_result"}' in command, "validated same-node operands and original finish")
    widths = [{"dtype": d, "bytes": 1 << ((1245614225090 >> (3 * d)) & 7)} for d in range(18)]
    need([x["bytes"] for x in widths[9:13]] == [1, 1, 2, 4], "all four existing integer widths")
    need(b'{"value":1245614225090}' in new["definitions"]["dtype_width"], "actual fixed width table")
    roots = ("rankn_minmax_layout", "rankn_clone_common_layout")
    closure = set()
    todo = list(roots)
    while todo:
        n = todo.pop()
        if n in closure:
            continue
        need(n in new["definitions"], "complete layout closure")
        closure.add(n)
        todo.extend(new["calls"][n] - closure)
    need(all(old["definitions"][n] == new["definitions"][n] for n in closure),
         "every complete layout dependency unchanged")
    source_evidence = {n: {"text": new["definitions"][n].decode(), **pin(new["definitions"][n])}
                       for n in sorted(set(roots) | {
                           "rankn_minmax_byte_stride", "rankn_minmax_compare", "rankn_minmax_operand_compare",
                           "rankn_minmax_permutation", "rankn_clone_common_compare", "rankn_clone_common_permutation",
                           "rankn_clone_common_reorder", "rankn_minmax_reorder",
                           "rankn_i64_default_equal", "rankn_i64_default_contiguous",
                           "rankn_i64_default_dense", "rankn_i64_default_channels_last"})}
    source_evidence_raw = enc({"schema": "independent.smallint.layout-source-evidence.v1",
                              "runtime": pin(before[runtime_path]), "functions": source_evidence})
    (ROOT / "LAYOUT_SOURCE_EVIDENCE.json").write_bytes(source_evidence_raw)
    result = {
        "schema": "independent.smallint.whole-byte-and-abi-review.v1",
        "status": "PASS_INDEPENDENT_STATIC_BYTE_AND_ABI_REVIEW_ONLY",
        "inputs": {n: pin(read(n)) for n in ("PATCH.json", "SUPPORT.json", "PREPARATION_REPORT.json", "ORIGINAL_BUILD.py")},
        "archive": p["baseline_archive"],
        "complete_110_input_pins": True, "complete_110_forward_and_inverse": True,
        "changed_files": changed, "function_relations": function_relations,
        "aggregate": {w: {k: m[k] for k in ("functions", "blocks", "instructions")}
                      for w, m in (("before", old), ("after", new))},
        "complete_4470_ABIs_equal": True, "unchanged_definitions": 4468,
        "all64_units": unit_rows, "support27": {n: pin(new["definitions"][n]) for n in sorted(support)},
        "common_geometry_and_owner_suffix": pin(old_suffix), "layout_original_tail": pin(layout_tail),
        "complete_callers": callers, "dtype_width_table": widths,
        "layout_closure": {n: pin(new["definitions"][n]) for n in sorted(closure)},
        "layout_source_evidence": pin(source_evidence_raw),
        "original14_limits": M.LIMITS,
        "scope": {"native_compiler": False, "native65": False, "native_semantics": False,
                  "Torch_oracle": False, "full_contract": False,
                  "source_only": True, "no_H_process": True,
                  "existing_public_caller_is_unary": True}
    }
    raw = enc(result)
    (ROOT / "ACTUAL_STATIC_REVIEW.json").write_bytes(raw)
    print(json.dumps({"status": result["status"], "functions": 4470, "units": 64, "support": 27,
                      "layout_closure": len(closure), "complete_110_inverse": True,
                      "result": pin(raw), "evidence": pin(source_evidence_raw)}, sort_keys=True))
if __name__ == "__main__":
    main()
