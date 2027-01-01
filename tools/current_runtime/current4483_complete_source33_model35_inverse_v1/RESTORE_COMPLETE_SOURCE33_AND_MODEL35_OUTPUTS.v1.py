#!/usr/bin/env python3
"""Reconstruct all nine original source33/model35 outputs from complete immutable proof streams."""
from __future__ import annotations
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import time
import types
import zlib

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def document(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))

def ident(row):
    return {key: row[key] for key in ("bytes", "sha256")}

def entity(st):
    return {"device": st.st_dev, "inode": st.st_ino, "mode": st.st_mode, "nlink": st.st_nlink,
            "uid": st.st_uid, "gid": st.st_gid, "bytes": st.st_size,
            "mtime_ns": st.st_mtime_ns, "ctime_ns": st.st_ctime_ns}

def whole(path, want):
    path = Path(path)
    need(path.is_absolute() and str(path) == os.path.normpath(str(path)), "absolute normalized source path")
    parents = []
    fd = None
    try:
        directory = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        parents.append(directory)
        for part in path.parts[1:-1]:
            directory = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            parents.append(directory)
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size == want["bytes"],
             "ordinary complete unique file")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(want["bytes"] + 1)
        after = os.fstat(fd)
        named = os.stat(path.name, dir_fd=directory, follow_symlinks=False)
        need(entity(before) == entity(after) == entity(named) and pin(raw) == ident(want),
             "whole EOF and all nine entity fields unchanged")
        code = git(raw)
        if "git_blob_sha" in want:
            need(code == want["git_blob_sha"], "whole Git identity")
        return raw, {"path": str(path), **pin(raw), "git_blob_sha": code, "entity": entity(after), "whole_EOF": True}
    finally:
        if fd is not None:
            os.close(fd)
        for directory in reversed(parents):
            os.close(directory)

PINS = {
    "runtime": {"bytes": 15674964, "sha256": "917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"},
    "source33_report": {"bytes": 21154, "sha256": "de12d58ececac8aef1fb1a8850606989ec3bcde02d3ff130695f8d2a55a80a39"},
    "model35_report": {"bytes": 11575, "sha256": "b5766b8ebb6166046d2df6e34e9f82561c512aafa423826b7446c701e78923f1"},
    "source33_zlib": {"bytes": 5151575, "sha256": "98ae4c47b54436b1232eca6c6d1c15a569ada3d7c3eb9a80453d6a7fbd6b4ff6"},
    "source33_decoded": {"bytes": 25986966, "sha256": "330512944509151cfa9f9e4868c1114d11534204b50956887ef9356b83723126"},
    "model35_zlib": {"bytes": 1688395, "sha256": "1356ea4a43033a8b447f56950e7581730342d82317768f8ebd992adf00006890"},
    "model35_decoded": {"bytes": 13158910, "sha256": "5c046928a8b53252cf43c7aeaa24146ad89074946aa008ecb2141143c38fea98"},
    "parser": {"bytes": 18797, "sha256": "e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c",
               "git_blob_sha": "bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376"},
}

def unpack(raw, expected):
    decoder = zlib.decompressobj()
    decoded = decoder.decompress(raw, 134217729)
    need(len(decoded) <= 134217728 and decoder.eof and not decoder.unused_data
         and not decoder.unconsumed_tail and decoder.flush() == b"", "original128MiB cap and strict single-stream zlib EOF")
    need(pin(decoded) == expected, "entire decoded canonical proof")
    value = document(decoded)
    need(enc(value) == decoded, "canonical JSON full inverse")
    return value

def apply_projections(runtime, rows):
    raw = runtime
    for row in rows:
        before, after = row["physical"]["text"].encode(), row["semantic"]["text"].encode()
        need(pin(before) == ident(row["physical"]) and pin(after) == ident(row["semantic"])
             and pin(raw) == row["before"] and before != after and raw.count(before) == 1, "whole forward projection preimage")
        at = raw.index(before)
        raw = raw[:at] + after + raw[at + len(before):]
        need(pin(raw) == row["after"], "whole forward projection result")
    forward = raw
    for row in reversed(rows):
        before, after = row["physical"]["text"].encode(), row["semantic"]["text"].encode()
        need(pin(raw) == row["after"] and raw.count(after) == 1, "whole inverse projection preimage")
        at = raw.index(after)
        raw = raw[:at] + before + raw[at + len(after):]
        need(pin(raw) == row["before"], "whole inverse projection result")
    need(raw == runtime, "entire physical source recovered by reverse projections")
    return forward

def restore_parent_union(current_raw, rows, parent_pin, semantic_pin):
    current = document(current_raw)
    need(enc(current) == current_raw and len(rows) == 2
         and [row["function"] for row in rows] == ["getw", "so_uget"], "complete new union and exactly two ordered projections")
    parent = copy.deepcopy(current)
    need(parent.pop("parent_owner_union157") == parent_pin, "explicit parent union identity")
    projection = parent.pop("semantic_projection")
    need(projection["functions"] == ["getw", "so_uget"]
         and projection["previous_projected_bodies"] == 33 and projection["current_projected_bodies"] == 35
         and projection["all_physical_function_bodies"] == 4483 and projection["unprojected_physical_bodies"] == 4448
         and projection["original_VM_changed"] is False and projection["original_fixture_pins_changed"] is False
         and projection["Core_grant"] is False and projection["full_SOURCE_admission"] is None,
         "complete explicit semantic projection contract")
    parent["schema"] = "heptatorch.current4483.original4456.complete-owner-union-spec.v1"
    parent["current_semantic"] = semantic_pin
    for row in reversed(rows):
        item = parent["functions"][row["function"]]
        need(item["after"] == row["semantic"]
             and item["exact_edits"][-1] == {"before": row["physical"]["text"], "after": row["semantic"]["text"]},
             "whole last primitive edit")
        item["exact_edits"].pop()
        item["after"] = copy.deepcopy(row["physical"])
    result = enc(parent)
    need(pin(result) == parent_pin, "full canonical parent union bytes exactly reconstructed")
    return result

def positioned_inverse(semantic, union, relation):
    need(len(union["functions"]) == 157 and len(union["new_helpers"]) == 27
         and relation["whole_after"] == pin(semantic) and relation["full_forward_inverse"] is True,
         "entire157/27 positioned relation")
    raw = semantic
    steps = relation["steps"]
    need(len(steps) == 184 and len({(x["kind"], x["name"]) for x in steps}) == 184,
         "all157 replacements and27 removals")
    for step in steps:
        need(pin(raw) == step["before"], "whole positioned inverse input")
        at = step["offset"]
        need(type(at) is int and 0 <= at <= len(raw), "bounded real insertion offset")
        if step["kind"] == "function":
            row = union["functions"][step["name"]]
            removed, inserted = row["after"]["text"].encode(), row["before"]["text"].encode()
            need(pin(removed) == step["removed"] and pin(inserted) == step["inserted"], "complete function endpoint identity")
        else:
            need(step["kind"] == "helper", "known inverse operation")
            removed = union["new_helpers"][step["name"]]["text"].encode()
            inserted = b""
            need(pin(removed) == step["removed"], "complete helper identity")
        need(at + len(removed) <= len(raw) and raw[at:at + len(removed)] == removed and raw.count(removed) == 1,
             "one complete positioned body")
        raw = raw[:at] + inserted + raw[at + len(removed):]
        need(pin(raw) == step["after"], "whole positioned inverse output")
    baseline = raw
    need(pin(baseline) == relation["whole_before"] == union["parent_runtime"], "entire original4456 baseline")
    for step in reversed(steps):
        need(pin(raw) == step["after"], "whole positional replay input")
        at = step["offset"]
        need(type(at) is int and 0 <= at <= len(raw), "bounded replay offset")
        if step["kind"] == "helper":
            inserted = union["new_helpers"][step["name"]]["text"].encode()
            removed = b""
        else:
            row = union["functions"][step["name"]]
            removed, inserted = row["before"]["text"].encode(), row["after"]["text"].encode()
        need(at + len(removed) <= len(raw) and raw[at:at + len(removed)] == removed, "whole replay preimage")
        raw = raw[:at] + inserted + raw[at + len(removed):]
        need(pin(raw) == step["before"], "whole positional replay output")
    need(raw == semantic, "whole semantic source reconstructed from original baseline")
    return baseline

def check_union(baseline, semantic, union):
    need(len(baseline) == 4456 and len(semantic) == 4483, "whole source dictionaries")
    result = dict(baseline)
    for name, row in union["functions"].items():
        before, after = row["before"]["text"].encode(), row["after"]["text"].encode()
        need(result[name] == before and pin(before) == ident(row["before"]) and pin(after) == ident(row["after"]),
             "full original/current union function identity")
        raw = before
        for edit in row["exact_edits"]:
            a, b = edit["before"].encode(), edit["after"].encode()
            need(a and raw.count(a) == 1, "single exact forward fragment")
            raw = raw.replace(a, b, 1)
        need(raw == after, "complete function edit sequence")
        for edit in reversed(row["exact_edits"]):
            a, b = edit["before"].encode(), edit["after"].encode()
            need(b and raw.count(b) == 1, "single exact reverse fragment")
            raw = raw.replace(b, a, 1)
        need(raw == before, "whole function inverse")
        result[name] = after
    for name, row in union["new_helpers"].items():
        value = row["text"].encode()
        need(name not in result and pin(value) == ident(row), "unique complete helper")
        result[name] = value
    need(result == semantic, "all4483 complete function bodies reconstructed")


def plain(value):
    if type(value) is bytes:
        return value.decode("ascii")
    if type(value) in (tuple, list):
        return [plain(x) for x in value]
    if type(value) is dict:
        return {key: plain(item) for key, item in value.items()}
    return value

def reconstruct(runtime, z33, z35, parser_raw, report33_raw, report35_raw):
    for role, raw in (("runtime", runtime), ("source33_zlib", z33), ("model35_zlib", z35),
                      ("parser", parser_raw), ("source33_report", report33_raw), ("model35_report", report35_raw)):
        need(pin(raw) == ident(PINS[role]), "complete immutable inverse input: " + role)
    p33, p35 = unpack(z33, PINS["source33_decoded"]), unpack(z35, PINS["model35_decoded"])
    r33, r35 = document(report33_raw), document(report35_raw)
    need(r33["status"] == "PASS_COMPLETE_SOURCE_CONSTRUCTION_MAC_DIAGNOSTIC_ONLY"
         and r33["model_executed"] is False and r33["Core_grant"] is False
         and r33["full_SOURCE_admission"] is None, "original33 actual source-only record")
    need(r35["status"] == "PASS_COMPLETE_EXPLICIT35_SOURCE_CONSTRUCTION_ONLY"
         and r35["original_Owner_model_executed"] is False and r35["Core_grant"] is False
         and r35["full_SOURCE_admission"] is None, "original35 actual source-only record")
    need(p33["current_physical"] == p35["actual_physical"] == PINS["runtime"]
         and p35["parent_source_relation"] == PINS["source33_decoded"], "whole fixed physical and parent-proof identity")
    rows33, rows35 = p33["complete33_projections"], p35["all35_complete_projection_bodies_and_stages"]
    need(len(rows33) == 33 and len(rows35) == 35 and rows35[:33] == rows33
         and len({x["function"] for x in rows35}) == 35, "verbatim entire33 prefix and two additional projections")
    semantic33, semantic35 = apply_projections(runtime, rows33), apply_projections(runtime, rows35)
    need(pin(semantic33) == p33["current_semantic"] == p35["parent_semantic33"]
         and pin(semantic35) == p35["current_semantic35"], "whole reconstructed semantic outputs")
    union35_raw = p35["complete_current_model_union_utf8"].encode()
    need(pin(union35_raw) == p35["current_union157"], "complete embedded canonical model35 union")
    union33_raw = restore_parent_union(union35_raw, rows35[33:], p35["parent_union157"], pin(semantic33))
    need(pin(union33_raw) == p33["current_union"], "whole parent union inverse")
    u33, u35 = document(union33_raw), document(union35_raw)
    baseline33 = positioned_inverse(semantic33, u33, p33["complete_current_positioned_inverse"])
    baseline35 = positioned_inverse(semantic35, u35, p35["complete_model35_positioned_union_inverse"])
    need(baseline33 == baseline35 and pin(baseline33) == p33["original4456_baseline"] == p35["original4456_baseline"],
         "same entire original4456 baseline from both independent positioned inverse paths")
    need(p35["all147_original_prefix_records_preserved"] == p33["all147_original_function_edit_prefixes"]
         and len(p35["all157_complete_edit_prefixes"]) == 157, "all original147 and157 prefix records retained")
    for row in p35["all157_complete_edit_prefixes"]:
        name = row["function"]
        need(pin(enc(u33["functions"][name])) == row["whole_parent_row"]
             and pin(enc(u35["functions"][name])) == row["whole_current_row"]
             and u35["functions"][name]["exact_edits"][:row["original_edit_count"]] == u33["functions"][name]["exact_edits"]
             and row["complete_original_prefix_preserved"] is True, "complete157 exact edit prefixes")
    need(u33["new_helpers"] == u35["new_helpers"] and len(u33["new_helpers"]) == 27, "all27 complete helpers unchanged")
    ast.parse(parser_raw)
    M = types.ModuleType("_complete_source_output_inverse_fixed_parser")
    M.__file__ = "ACTIVE_SOURCE_BUILDER.py"
    exec(compile(parser_raw, M.__file__, "exec"), M.__dict__)
    physical = M.parse_source(runtime)
    s33, s35, base = (M.parse_source(x) for x in (semantic33, semantic35, baseline33))
    need(physical["functions"] == s33["functions"] == s35["functions"] == 4483 and base["functions"] == 4456,
         "complete source populations from original parser")
    need(M.LIMITS == p33["original14_limits"] == p35["original14_limits"], "all original14 parser limits")
    need(physical["signatures"] == s33["signatures"] == s35["signatures"], "all4483 original ABI and effects")
    for parsed, counts in ((physical, p35["physical_counts"]), (s33, p35["semantic33_counts"]),
                           (s35, p35["semantic35_counts"])):
        need({key: parsed[key] for key in ("functions", "blocks", "instructions")} == counts, "all full source counts")
    check_union(base["definitions"], s33["definitions"], u33)
    check_union(base["definitions"], s35["definitions"], u35)
    old_rows = p33["whole_current_semantic_function_rows"]
    new_rows = p35["all4483_body_ABI_call_rows"]
    need(len(old_rows) == len(new_rows) == 4483 and len({x["function"] for x in old_rows}) == 4483
         and len({x["function"] for x in new_rows}) == 4483, "entire source inventories")
    for row in old_rows:
        name = row["function"]
        need(s33["definitions"][name] == row["text"].encode()
             and pin(s33["definitions"][name]) == ident(row)
             and plain(s33["signatures"][name]) == row["signature"]
             and sorted(s33["calls"][name]) == row["calls"], "every source33 body ABI and call set")
    for row in new_rows:
        name = row["function"]
        need(pin(physical["definitions"][name]) == row["physical"]
             and pin(s33["definitions"][name]) == row["semantic33"]
             and pin(s35["definitions"][name]) == row["semantic35"]
             and plain(s35["signatures"][name]) == row["signature"]
             and sorted(s35["calls"][name]) == row["calls"]
             and row["same_physical_body"] is (s35["definitions"][name] == physical["definitions"][name]),
             "every source35 physical/semantic body ABI and call set")
    certificate = p35["complete_source_owned_primitive_certificate"]
    certificate_raw = (json.dumps(certificate, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
    need(pin(certificate_raw) == {"bytes": 230857, "sha256": "36ebac466d0557d3e63e8682616101a166b3479d223e4701dc4cab3018660cfe"},
         "complete unchanged actual word-reader source certificate")
    need(p35["original8_and_additional24_constructor_refusals"] == {
        "original8": p33["original8_construction_mutations"],
        "additional24": p33["additional24_construction_mutations"]}, "whole original construction refusal records")
    refusals33 = enc({"original8": p33["original8_construction_mutations"],
                      "additional24": p33["additional24_construction_mutations"]})
    refusals35 = enc({"original8": p35["original8_and_additional24_constructor_refusals"]["original8"],
                      "additional24": p35["original8_and_additional24_constructor_refusals"]["additional24"],
                      "model35_original8": p35["original8_algorithms_on_model35"],
                      "projection_consumer12": p35["additional12_projection_consumer_refusals"]})
    entries = [
        ("source33/CURRENT4483_SEMANTIC_VIEW.hepta", semantic33, r33["outputs"]["CURRENT4483_SEMANTIC_VIEW.hepta"]),
        ("source33/CURRENT4483_OWNER_UNION_SPEC.json", union33_raw, r33["outputs"]["CURRENT4483_OWNER_UNION_SPEC.json"]),
        ("source33/ORIGINAL4456_BASELINE.hepta", baseline33, r33["outputs"]["ORIGINAL4456_BASELINE.hepta"]),
        ("source33/COMPLETE_SOURCE_RELATION.json.zlib", z33, r33["outputs"]["COMPLETE_SOURCE_RELATION.json.zlib"]["compressed"]),
        ("source33/ALL_ORIGINAL8_AND_ADDITIONAL24_REFUSALS.json", refusals33, r33["outputs"]["ALL_ORIGINAL8_AND_ADDITIONAL24_REFUSALS.json"]),
        ("model35/CURRENT4483_SEMANTIC_VIEW35.hepta", semantic35, r35["outputs"]["semantic35"]),
        ("model35/CURRENT4483_OWNER_UNION_MODEL35.json", union35_raw, r35["outputs"]["union157"]),
        ("model35/COMPLETE_TWO_PRIMITIVE_SOURCE_PROJECTION.json.zlib", z35, r35["outputs"]["proof"]["compressed"]),
        ("model35/ORIGINAL_CONSTRUCTION_AND_PROJECTION_REFUSALS.json", refusals35, r35["outputs"]["refusals"]),
    ]
    need(len({x[0] for x in entries}) == 9 and len({x[2]["path"] for x in entries}) == 9,
         "all nine independent original output roles")
    for name, raw, row in entries:
        need(pin(raw) == ident(row) and git(raw) == row["git_blob_sha"] and row["whole_EOF"] is True,
             "complete reconstructed output equals the actual original reported bytes: " + name)
    need(set(r33["outputs"]["COMPLETE_SOURCE_RELATION.json.zlib"]) == {"compressed", "decoded"}
         and set(r35["outputs"]["proof"]) == {"compressed", "decoded"}
         and r33["outputs"]["COMPLETE_SOURCE_RELATION.json.zlib"]["decoded"] == PINS["source33_decoded"]
         and r35["outputs"]["proof"]["decoded"] == PINS["model35_decoded"], "both original packed contracts unchanged")
    return entries

def main():
    parser = argparse.ArgumentParser()
    for name in ("runtime", "source33-proof", "model35-proof", "source33-report", "model35-report", "parser", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--verify-original-entities", action="store_true")
    args = parser.parse_args()
    start, cpu = time.monotonic(), time.process_time()
    roles = {"runtime": args.runtime, "source33_zlib": args.source33_proof, "model35_zlib": args.model35_proof,
             "source33_report": args.source33_report, "model35_report": args.model35_report, "parser": args.parser}
    values, records = {}, {}
    for role, path in roles.items():
        values[role], records[role] = whole(path, PINS[role])
    entries = reconstruct(values["runtime"], values["source33_zlib"], values["model35_zlib"], values["parser"],
                          values["source33_report"], values["model35_report"])
    for role, path in roles.items():
        raw, row = whole(path, PINS[role])
        need(row == records[role] and raw == values[role], "all complete unchanged input entities")
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=False)
    (out / "source33").mkdir()
    (out / "model35").mkdir()
    outputs = []
    for name, raw, original in entries:
        actual_original = None
        if args.verify_original_entities:
            original_raw, actual_original = whole(original["path"], original)
            need(original_raw == raw and actual_original == original, "actual original full bytes and nine fields unchanged")
        path = out / name
        with path.open("xb") as stream:
            stream.write(raw)
        back, fresh = whole(path, original)
        need(back == raw, "actual controlled reconstruction readback")
        if actual_original is not None:
            need((fresh["entity"]["device"], fresh["entity"]["inode"]) !=
                 (actual_original["entity"]["device"], actual_original["entity"]["inode"]),
                 "new independently created output entity")
        outputs.append({"name": name, "original_observation": original,
                        "actual_original_whole_readback": actual_original,
                        "new_reconstructed_entity": fresh, "whole_byte_equal": True,
                        "new_controlled_reconstruction_performed_now": True,
                        "unobserved_historical_copy_event_claimed": False})
    if args.verify_original_entities:
        for (name, raw, original), row in zip(entries, outputs):
            final_raw, final = whole(original["path"], original)
            need(final_raw == raw and final == row["actual_original_whole_readback"], "all nine original entities stable after reconstruction")
    report = {
        "schema": "heptatorch.complete-nine-source33-model35-outputs-reconstruction.v1",
        "status": "PASS_COMPLETE_NINE_ORIGINAL_OUTPUT_BYTE_INVERSE",
        "complete_input_entities": records, "complete_output_relations": outputs,
        "output_count": 9, "logical_output_bytes": sum(len(x[1]) for x in entries),
        "actual_original_entities_read_completely": bool(args.verify_original_entities),
        "all_current_physical4483_ABIs_and_call_inventories": True,
        "original147_and157_edit_prefixes_retained": True,
        "whole_source33_and_model35_positioned_inverses": True,
        "all_original_refusal_records_preserved": True,
        "both_original_packed_two_field_contracts_and128MiB_caps": True,
        "elapsed_seconds": time.monotonic() - start, "CPU_seconds": time.process_time() - cpu,
        "Owner_model_executed": False, "Core_models_started": False, "native_executed": False,
        "Core_grant": False, "full_SOURCE_admission": None,
    }
    raw = enc(report)
    path = out / "REPORT.json"
    with path.open("xb") as stream:
        stream.write(raw)
    back, row = whole(path, pin(raw))
    need(back == raw, "whole inverse report readback")
    print(json.dumps({"status": report["status"], "report": row, "outputs": 9,
                     "logical_output_bytes": report["logical_output_bytes"]}, sort_keys=True, separators=(",", ":")))

if __name__ == "__main__":
    main()
