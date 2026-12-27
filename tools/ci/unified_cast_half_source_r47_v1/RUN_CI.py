"""Run the fixed CDE822e/half18/source/client chain as new bounded CI stages.

Every product command is a published source-only CLI.  No HIA compiler, linker,
Torch process, native image or qualification population is launched here.
"""
import argparse
import ast
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time
import traceback
import types
import zlib

GROUPS = (("source82", "source82", 82), ("client14", "client14", 14),
          ("canonical_client14", "canonical-client14", 14))

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def ident(row):
    return {key: row[key] for key in ("bytes", "sha256")}

def unique(rows):
    result = {}
    for key, value in rows:
        need(key not in result, "duplicate JSON member")
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def absolute(value):
    return Path(os.path.abspath(os.fspath(value)))

def relative(name):
    path = Path(name)
    need(bool(name) and not path.is_absolute() and ".." not in path.parts
         and path.as_posix() == name, "normalized relative path required")
    return path

def no_links(path):
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
         "absolute non-symlink path required")

def read(path, expected=None):
    no_links(path)
    with path.open("rb") as source:
        before = os.fstat(source.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "regular single-link input required")
        raw = source.read()
        after = os.fstat(source.fileno())
    current = path.lstat()
    need(all(getattr(before, name) == getattr(after, name) == getattr(current, name)
             for name in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "input changed during complete read")
    if expected is not None:
        need(pin(raw) == ident(expected), "complete file identity: " + str(path))
    return raw

def entry(path):
    return dict(path=str(path), **pin(read(path)))

def put(path, value):
    raw = value if isinstance(value, bytes) else encode(value)
    no_links(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as destination:
        destination.write(raw)
        destination.flush()
        os.fsync(destination.fileno())
    need(read(path) == raw, "complete output readback")
    return dict(path=str(path), **pin(raw))

def members(root):
    no_links(root)
    need(root.is_dir(), "member directory required: " + str(root))
    names = set()
    for path in root.rglob("*"):
        no_links(path)
        mode = path.lstat().st_mode
        need(stat.S_ISDIR(mode) or stat.S_ISREG(mode), "ordinary member required")
        if stat.S_ISREG(mode):
            names.add(path.relative_to(root).as_posix())
    return names

def select(value, keys):
    for key in keys:
        value = value[key]
    return value

def capacity(root):
    value = os.statvfs(root)
    return dict(available_bytes=value.f_bavail * value.f_frsize,
                available_inodes=value.f_favail, block_size=value.f_frsize)

def verify_assembly(root, index, exact_paths=False):
    result = {}
    for group, directory, count in GROUPS:
        need(len(index[group]) == count, "complete source/client index population")
        folder = root / directory
        need(members(folder) == set(index[group]), "exact assembly members: " + group)
        result[group] = {}
        for name, expected in index[group].items():
            path = folder / relative(name)
            raw = read(path, expected)
            if exact_paths:
                need(expected["path"] == str(path), "current output path identity")
            result[group][name] = pin(raw)
    return result

def verify_final(out, cfg):
    combined_root = out / "combined"
    material_root = out / "half-clients"
    source_index = parse(read(combined_root / "STATIC_SOURCE_INDEX.json"))
    final_index = parse(read(material_root / "STATIC_SOURCE_INDEX.json"))
    need(source_index["schema"] == "r47.portable-combined-cast-half-view-source.v1",
         "exact combined source schema")
    need(final_index["schema"] == "r47.combined-source-unified-half-clients.v1",
         "exact integrated source schema")
    need(final_index["unit_count"] == source_index["unit_count"] == 64
         and final_index["limits"] == source_index["limits"] == cfg["limits"],
         "original64 and complete14 limits")
    for key in ("functions", "blocks", "instructions", "external_calls"):
        need(final_index[key] == source_index[key], "source aggregate unchanged")
    source = verify_assembly(combined_root / "candidate", source_index, True)
    final = verify_assembly(material_root / "candidate", final_index, True)
    need(source["source82"] == final["source82"], "all82 source identities unchanged")
    for name in source["source82"]:
        need(read(combined_root / "candidate/source82" / relative(name)) ==
             read(material_root / "candidate/source82" / relative(name)),
             "all82 source bytes unchanged")
    client_index = parse(read(material_root / "CLIENT_INDEX.json"))
    need(client_index["client_count"] == 28, "complete28 client output")
    for group in ("client14", "canonical_client14"):
        need(members(material_root / group) == set(client_index[group]),
             "complete standalone client members")
        for name, expected in client_index[group].items():
            body = read(material_root / group / relative(name), expected)
            need(pin(body) == final[group][name], "standalone and candidate client bytes")
    report = parse(read(material_root / "REPORT.json"))
    need(report["status"] == "PASS_CLIENT_SOURCE_AND_SYNTAX_ONLY"
         and report["complete_client28_forward_inverse"]
         and report["source82_unchanged"] and report["integrated_candidate"]
         and report["original_source_gate"] is not None, "actual integrated source gates")
    need(report["compiler_executed"] is False and report["native_executed"] is False
         and report["original_native_results_transferred"] is False
         and report["full_SOURCE"] is None, "source-only qualification boundary")
    for key in ("actual_cold", "actual_native", "actual_full_SOURCE"):
        need(final_index[key] is None, "no inherited native qualification")
    return dict(source_index=entry(combined_root / "STATIC_SOURCE_INDEX.json"),
                final_index=entry(material_root / "STATIC_SOURCE_INDEX.json"),
                client_index=entry(material_root / "CLIENT_INDEX.json"),
                final_report=entry(material_root / "REPORT.json"),
                source_files=82, client_files=28, all82_byte_equal=True,
                all28_standalone_and_candidate_equal=True, original14_limits=cfg["limits"],
                compiler_executed=False, native_executed=False, full_SOURCE_admission=None)

def verify_fill(out, cfg, repo):
    before_root, after_root = out / "half-clients", out / "bfloat16-fill"
    before_index = parse(read(before_root / "STATIC_SOURCE_INDEX.json"))
    after_index = parse(read(after_root / "STATIC_SOURCE_INDEX.json"))
    need(before_index["schema"] == "r47.combined-source-unified-half-clients.v1"
         and after_index["schema"] == "r47.bf16-cast-nograd-fill-source.v1",
         "explicit before-fill and after-fill schemas")
    need(before_index["unit_count"] == after_index["unit_count"] == 64
         and before_index["limits"] == after_index["limits"] == cfg["limits"],
         "fill preserves all64 and original14 limits")
    spec_path = cfg["bfloat16_fill"]["spec"]
    spec = parse(read(repo / relative(spec_path), cfg["repository_inputs"][spec_path]))
    expected_changes = sorted(["tools/current_runtime/source/runtime.hepta",
                               "tools/current_runtime/source/manifest.json", spec["owner"]])
    need(len(set(expected_changes)) == 3, "one runtime, one owner and one manifest")
    before = verify_assembly(before_root / "candidate", before_index, True)
    after = verify_assembly(after_root / "candidate", after_index, True)
    changed = []
    for name in before["source82"]:
        left = read(before_root / "candidate/source82" / relative(name))
        right = read(after_root / "candidate/source82" / relative(name))
        if left != right:
            changed.append(name)
    need(sorted(changed) == expected_changes, "only three exact fill source members change")
    for group, directory, count in GROUPS[1:]:
        need(before[group] == after[group], "all28 client identities unchanged by fill")
        for name in before[group]:
            need(read(before_root / "candidate" / directory / relative(name)) ==
                 read(after_root / "candidate" / directory / relative(name)),
                 "all28 client bytes unchanged by fill")
    increments = {"functions": 0, "blocks": 2, "instructions": 17, "external_calls": 1}
    for key, increment in increments.items():
        need(after_index[key] == before_index[key] + increment,
             "exact fill aggregate increment: " + key)
    report_path = after_root / "REPORT.json"
    report = parse(read(report_path))
    need(report["status"] == "PASS_EXACT_BF16_FILL_SOURCE_ONLY"
         and report["changed_functions"] == [spec["function"]]
         and sorted(report["changed_source_members"]) == expected_changes
         and report["all28_clients_unchanged"], "actual one-function fill source report")
    need(report["original_parent_gate"] is not None
         and report["original64_source_gate"] is not None, "actual original fill source gates")
    for key in increments:
        need(report["original_parent_gate"][key] == before_index[key]
             and report["original64_source_gate"][key] == after_index[key],
             "actual gate counts agree with both output indexes")
    need(report["compiler_executed"] is False and report["native_executed"] is False
         and report["original318_qualification"] is None
         and report["image_size_unmeasured"] is True, "fill source-only qualification boundary")
    for key in ("actual_cold", "actual_native", "actual_full_SOURCE"):
        need(after_index[key] is None, "no transferred fill native qualification")
    capacity_cfg = cfg["bf16_capacity_owner"]
    contract_path = capacity_cfg["contract"]
    contract = parse(read(repo / relative(contract_path), cfg["repository_inputs"][contract_path]))
    need(contract["schema"] == "r47.bf16-fill-capacity-owner-commutation.v1"
         and contract["owner"] == spec["owner"] and contract["function"] == spec["function"]
         and contract["source_variant"] == report["source_variant"] == "CDE_E_preserved",
         "actual exact BF16 capacity-owner variant")
    corners = {}
    for key in ("original_before", "original_after", "capacity_before", "capacity_after"):
        row = contract["corners"][key]
        need(pin(row["whole_utf8"].encode()) == ident(row), "whole BF16 owner corner")
        corners[key] = ident(row)
    need(read(before_root / "candidate/source82" / relative(spec["owner"])) ==
         contract["corners"]["capacity_before"]["whole_utf8"].encode()
         and read(after_root / "candidate/source82" / relative(spec["owner"])) ==
         contract["corners"]["capacity_after"]["whole_utf8"].encode(),
         "actual complete relocated owner before and after")
    capacity_fact = dict(schema="r47.bf16-fill-capacity-owner-fact.v1", owner=spec["owner"],
                         original_variant="CDE_E_preserved", corners=corners, capacity_steps=7,
                         complete_owner_forward_inverse=True, exact_commuting_square=True,
                         original_BF16_function_edits_unchanged=True, original64_and14_required=True)
    need(report["owner_capacity_composition"] == capacity_fact
         and report["owner_capacity_contract"] == entry(repo / relative(contract_path)),
         "actual exact capacity-owner result and contract")
    identity_row = report["inverse_identity"]
    identity = parse(read(absolute(identity_row["path"]), identity_row))
    need(identity["file"] == report["inverse"], "one exact BF16 source inverse")
    decompressor = zlib.decompressobj()
    packed = read(absolute(report["inverse"]["path"]), report["inverse"])
    raw_inverse = decompressor.decompress(packed) + decompressor.flush()
    need(decompressor.eof and not decompressor.unused_data
         and pin(raw_inverse) == identity["decoded"], "complete BF16 inverse decoding")
    inverse = parse(raw_inverse)
    need(inverse["schema"] == "r47.bf16-fill-complete82-inverse.v1"
         and inverse["all82_inverse"] and inverse["all28_clients_unchanged"]
         and inverse["function_specification"] == spec
         and inverse["owner_capacity_composition"] == capacity_fact
         and inverse["owner_capacity_contract"] == contract
         and inverse["complete_parent_index"] == before_index,
         "complete original BF16 source proof with exact capacity composition")
    need(set(inverse["source82"]) == set(before["source82"]), "all82 BF16 inverse members")
    for name, row in inverse["source82"].items():
        need(row["before"] == before["source82"][name]
             and row["after"] == after["source82"][name], "complete BF16 inverse identities")
        if name in changed:
            need(row["whole_before_utf8"].encode() ==
                 read(before_root / "candidate/source82" / relative(name))
                 and row["whole_after_utf8"].encode() ==
                 read(after_root / "candidate/source82" / relative(name)),
                 "complete changed BF16 inverse bytes")
        else:
            need(set(row) == {"before", "after"} and row["before"] == row["after"],
                 "unchanged BF16 inverse member")
    return dict(before_fill_index=entry(before_root / "STATIC_SOURCE_INDEX.json"),
                after_fill_index=entry(after_root / "STATIC_SOURCE_INDEX.json"),
                fill_report=entry(report_path), changed_source_members=expected_changes,
                owner_capacity_composition=capacity_fact, whole_source_inverse=report["inverse"],
                changed_function=spec["function"], source_files=82, client_files=28,
                all28_clients_byte_equal=True, original14_limits=cfg["limits"],
                exact_source_count_increments=increments, native_image_size_measured=False,
                compiler_executed=False, native_executed=False, full_SOURCE_admission=None)

def verify_format(out, cfg, repo):
    before_root, after_root = out / "bfloat16-fill", out / "half-channels-last"
    before_index_path = before_root / "STATIC_SOURCE_INDEX.json"
    after_index_path = after_root / "STATIC_SOURCE_INDEX.json"
    before_index, after_index = parse(read(before_index_path)), parse(read(after_index_path))
    need(before_index["schema"] == "r47.bf16-cast-nograd-fill-source.v1"
         and after_index["schema"] == "r47.half-channels-last-direct-cast-source.v1",
         "explicit before-format and after-format source schemas")
    need(before_index["unit_count"] == after_index["unit_count"] == 64
         and before_index["limits"] == after_index["limits"] == cfg["limits"],
         "format preserves all64 and original14 limits")
    spec_path = cfg["half_channels_last"]["spec"]
    spec = parse(read(repo / relative(spec_path), cfg["repository_inputs"][spec_path]))
    need(spec["schema"] == "r47.half-channels-last-direct-cast-complete-source.v1"
         and spec["frontend"]["complex_target_extension_enabled"] is False
         and spec["entry_scope"]["frontend_complex_extension_enabled"] is False,
         "fixed real-only format specification")
    functions = spec["functions"]
    need(sorted(functions) == sorted(cfg["half_channels_last"]["functions"])
         and len(functions) == 3, "exact three format functions")
    expected_changes = sorted({
        "tools/current_runtime/source/runtime.hepta",
        "tools/current_runtime/source/manifest.json",
        *(row["owner"] for row in functions.values()),
    })
    need(len(expected_changes) == 5, "runtime, manifest and three distinct owners")
    before = verify_assembly(before_root / "candidate", before_index, True)
    after = verify_assembly(after_root / "candidate", after_index, True)
    changed = []
    for name in before["source82"]:
        left = read(before_root / "candidate/source82" / relative(name))
        right = read(after_root / "candidate/source82" / relative(name))
        if left != right:
            changed.append(name)
    need(sorted(changed) == expected_changes, "only five exact format source members change")
    client_changes = {}
    for role, group, directory in (("matching", "client14", "client14"),
                                    ("canonical", "canonical_client14", "canonical-client14")):
        row = spec["frontend"]["roles"][role]
        changed_client = []
        for name in before[group]:
            left = read(before_root / "candidate" / directory / relative(name))
            right = read(after_root / "candidate" / directory / relative(name))
            if left != right:
                changed_client.append(name)
            if name == "heptatorch/_tensor.py":
                need(pin(left) == ident(row["parent_file"])
                     and pin(right) == ident(row["candidate_file"]),
                     "whole fixed before/after format Tensor source")
                old = row["whole_before_method_utf8"].encode()
                new = row["whole_after_method_utf8"].encode()
                need(pin(old) == ident(row["before"]) and pin(new) == ident(row["after"])
                     and len(old) == 5021 and len(new) == 6230,
                     "exact complete format methods")
                need(left.count(old) == right.count(new) == 1
                     and left.replace(old, new, 1) == right
                     and right.replace(new, old, 1) == left,
                     "whole frontend file forward and inverse")
            else:
                need(left == right, "other26 client bytes unchanged")
            ast.parse(left, filename=group + "/before/" + name)
            ast.parse(right, filename=group + "/after/" + name)
        need(changed_client == ["heptatorch/_tensor.py"], "only one Tensor file per client")
        client_changes[group] = changed_client
    increments = {"functions": 0, "blocks": 9, "instructions": 117}
    for key, increment in increments.items():
        need(after_index[key] == before_index[key] + increment,
             "exact format aggregate increment: " + key)
    report_path = after_root / "REPORT.json"
    report = parse(read(report_path))
    need(report["status"] == "PASS_EXACT_HALF_CHANNELS_LAST_DIRECT_CAST_SOURCE_ONLY"
         and report["changed_functions"] == sorted(functions)
         and sorted(report["changed_source_members"]) == expected_changes
         and report["changed_client_files"] == client_changes
         and report["complete82_and28_forward_inverse"] is True
         and report["all26_other_clients_unchanged"] is True
         and report["all28_Python_AST_parsed"] is True,
         "actual complete format source/client report")
    need(report["original18797_builder_source_gate_executed"] is True
         and report["original_parent_gate"] is not None
         and report["original64_source_gate"] is not None
         and report["original14limits"] == cfg["limits"],
         "actual original format source gates")
    for key in ("functions", "blocks", "instructions", "external_calls"):
        need(report["original_parent_gate"][key] == before_index[key]
             and report["original64_source_gate"][key] == after_index[key],
             "format gate counts agree with both actual source indexes")
    need(report["blocks_added"] == 9 and report["instructions_added"] == 117
         and report["no_new_functions"] is True
         and report["external_call_sites_added"] ==
             after_index["external_calls"] - before_index["external_calls"],
         "complete format increment and unchanged definition population")
    need(report["no_added_scan19_edge"] is True
         and report["complex_sibling_enabled"] is False
         and report["complex_frontend_extension_enabled"] is False,
         "no scan19 cycle or complex extension")
    need(report["input_source_schema"] == before_index["schema"]
         and report["input_source_index"] == entry(before_index_path)
         and after_index["parent_index"] == entry(before_index_path),
         "exact actual before-format index binding")
    for key in ("compiler_executed", "linker_executed", "native_executed",
                "Torch_executed", "historical_job_replayed"):
        need(report[key] is False, "format source-only execution boundary: " + key)
    for key in ("actual_cold", "actual_native", "full_SOURCE_admission",
                "original2819_qualification", "original3043_qualification"):
        need(report[key] is None, "no transferred format qualification: " + key)
    for key in ("actual_cold", "actual_native", "actual_full_SOURCE"):
        need(after_index[key] is None, "no transferred native source index qualification")
    need(report["image_size_unmeasured"] is True, "no fabricated compiled image measurement")
    return dict(before_format_index=entry(before_index_path),
                after_format_index=entry(after_index_path), format_report=entry(report_path),
                changed_source_members=expected_changes, changed_functions=sorted(functions),
                changed_client_files=client_changes, source_files=82, client_files=28,
                other26_clients_byte_equal=True, complete_two_Tensor_forward_inverse=True,
                original14_limits=cfg["limits"], exact_source_count_increments=increments,
                no_added_scan19_edge=True, complex_sibling_enabled=False,
                complex_frontend_extension_enabled=False, native_image_size_measured=False,
                compiler_executed=False, native_executed=False, full_SOURCE_admission=None)

def exact_edits(raw, changes, reverse=False):
    for change in reversed(changes) if reverse else changes:
        before = change["after" if reverse else "before"].encode()
        after = change["before" if reverse else "after"].encode()
        need(bool(before) and raw.count(before) == 1, "unique complete source edit")
        raw = raw.replace(before, after, 1)
    return raw

def indexed_bytes(root, index):
    identities = verify_assembly(root, index, True)
    data = {group: {name: read(root / directory / relative(name), expected)
                    for name, expected in index[group].items()}
            for group, directory, _ in GROUPS}
    return identities, data

def verify_complex(out, cfg, repo):
    before_root, after_root = out / "half-channels-last", out / "half-complex"
    before_path = before_root / "STATIC_SOURCE_INDEX.json"
    after_path = after_root / "STATIC_SOURCE_INDEX.json"
    before_raw, after_raw = read(before_path), read(after_path)
    before_index, after_index = parse(before_raw), parse(after_raw)
    need(before_index["schema"] == "r47.half-channels-last-direct-cast-source.v1"
         and after_index["schema"] == "r47.half-complex-draft-source-index.v2",
         "exact format-to-complex index schemas")
    counts = after_index["counts"]
    need(set(counts) == {"functions", "blocks", "instructions", "unit_count",
                         "external_calls"}, "complete nested complex counts")
    need(before_index["unit_count"] == counts["unit_count"] == 64
         and before_index["limits"] == after_index["limits"] == cfg["limits"],
         "complex all64 and original14 limits")
    spec_path = cfg["half_complex"]["spec"]
    spec = parse(read(repo / relative(spec_path), cfg["repository_inputs"][spec_path]))
    before_ids, before = indexed_bytes(before_root / "candidate", before_index)
    after_ids, after = indexed_bytes(after_root / "assembly", after_index)
    builder_path = "tools/current_runtime/build.py"
    need(before["source82"][builder_path] == after["source82"][builder_path]
         and pin(after["source82"][builder_path]) == ident(spec["builder"])
         and spec["builder"]["bytes"] == 18797,
         "complex uses complete unchanged original18797 builder")
    report_path = after_root / "REPORT.json"
    report = parse(read(report_path))
    need(report["schema"] == "r47.half-complex-source-draft-apply.v2"
         and report["status"] == "PASS_SOURCE_CHECKED_NATIVE_NOT_RUN"
         and report["source_only"] is True
         and report["base_index"] == entry(before_path)
         and report["candidate_index"] == entry(after_path)
         and report["limits"] == cfg["limits"]
         and report["all_read_inputs_unchanged"] is True,
         "actual complete complex stage binding")
    parent_check = parse(read(after_root / "PARENT_SOURCE_CHECK.json"))
    need(parent_check["limits"] == cfg["limits"]
         and parent_check["checked"] and report["source_check"],
         "actual parent and candidate original source checks")
    need(read(after_root / "PARENT_INDEX.json") == before_raw,
         "original format index bytes preserved")
    source_record = report["complete_source_inverse"]
    source_path = after_root / "COMPLETE_SOURCE82_INVERSE.json"
    need(source_record == entry(source_path), "complete complex source inverse identity")
    source = parse(read(source_path, source_record))
    need(source["all82_forward_inverse"] is True
         and source["source82_before"] == before_index["source82"]
         and source["source82_after"] == after_index["source82"],
         "whole82 complex inverse indexes")
    journal = source["byte_edit_journal"]
    need(isinstance(journal, list) and journal, "nonempty exact complex edit journal")
    current = dict(before["source82"])
    for edit in journal:
        name, offset = edit["path"], edit["offset"]
        need(name in current and type(offset) is int and offset >= 0,
             "explicit complex journal location")
        old = base64.b64decode(edit["before_base64"], validate=True)
        new = base64.b64decode(edit["after_base64"], validate=True)
        raw = current[name]
        need(pin(raw) == ident(edit["before"])
             and offset <= len(raw) and raw[offset:offset + len(old)] == old,
             "complete complex journal preimage")
        current[name] = raw[:offset] + new + raw[offset + len(old):]
        need(pin(current[name]) == ident(edit["after"]), "complex journal whole after")
    need(current == after["source82"], "all82 complex journal forward")
    for edit in reversed(journal):
        name, offset = edit["path"], edit["offset"]
        old = base64.b64decode(edit["before_base64"], validate=True)
        new = base64.b64decode(edit["after_base64"], validate=True)
        raw = current[name]
        need(pin(raw) == ident(edit["after"])
             and raw[offset:offset + len(new)] == new, "complex journal inverse preimage")
        current[name] = raw[:offset] + old + raw[offset + len(new):]
        need(pin(current[name]) == ident(edit["before"]), "complex journal whole before")
    need(current == before["source82"], "all82 complex journal reverse")
    expected_functions = (set(spec["whole_replacements"]) | set(spec["shared_call_edits"])
                          | {spec["fill_increment"]["target_function"]})
    functions = source["functions"]
    need(len(functions) == len(expected_functions)
         and {row["function"] for row in functions} == expected_functions,
         "all exact complex function replacements")
    runtime_path = "tools/current_runtime/source/runtime.hepta"
    for row in functions:
        name, owner = row["function"], row["owner"]
        old, new = row["whole_before_utf8"].encode(), row["whole_after_utf8"].encode()
        need(pin(old) == ident(row["before"]) and pin(new) == ident(row["after"])
             and old.split(b"\n", 1)[0] == new.split(b"\n", 1)[0],
             "whole complex function body and ABI")
        need(before["source82"][owner].count(old) == 1
             and before["source82"][runtime_path].count(old) == 1
             and after["source82"][owner].count(new) == 1
             and after["source82"][runtime_path].count(new) == 1,
             "same complete aggregate and owner function")
        need(exact_edits(old, row["exact_edits"]) == new
             and exact_edits(new, row["exact_edits"], True) == old,
             "all complete complex body inverses")
        if name in spec["whole_replacements"]:
            fixed = spec["whole_replacements"][name]
            need(old == fixed["whole_before"].encode()
                 and new == fixed["whole_after"].encode()
                 and row["exact_edits"] == fixed["edits"], "fixed complex complete body")
        elif name in spec["shared_call_edits"]:
            need(row["exact_edits"] == spec["shared_call_edits"][name],
                 "five shared calls preserve complete current parent bodies")
    fill = spec["fill_increment"]
    need(source["fill_already_present"] is False, "new frozen complex32 fill stage")
    fill_rows = [row for row in functions if row["function"] == fill["target_function"]]
    need(len(fill_rows) == 1 and fill_rows[0]["exact_edits"] == fill["exact_edits"],
         "frozen complex32 exact edits")
    matches = [row for row in fill["variants"]
               if row["whole_before"] == fill_rows[0]["whole_before_utf8"]
               and row["whole_after"] == fill_rows[0]["whole_after_utf8"]]
    need(len(matches) == 1 and source["fill_variant"] == matches[0]["name"],
         "complete frozen complex32 variant")
    move = spec["move_existing_function"]
    need(source["relocated_function"] == move, "exact pure-helper relocation record")
    moved = move["whole_original_utf8"].encode()
    old_owner = "tools/current_runtime/source/units/" + move["from"] + ".hepta"
    new_owner = "tools/current_runtime/source/units/" + move["to"] + ".hepta"
    need(pin(moved) == ident(move["identity"])
         and before["source82"][old_owner].count(moved) == 1
         and after["source82"][old_owner].count(moved) == 0
         and before["source82"][new_owner].count(moved) == 0
         and after["source82"][new_owner].count(moved) == 1
         and before["source82"][runtime_path].count(moved) == 1
         and after["source82"][runtime_path].count(moved) == 1,
         "pure helper same complete body and only ownership changes")
    helpers = source["new_helpers"]
    need(len(helpers) == len(spec["new_helpers"]) == 7
         and {row["name"] for row in helpers} == set(spec["new_helpers"]),
         "complete seven complex helpers")
    for row in helpers:
        fixed = spec["new_helpers"][row["name"]]
        body = row["whole_after_utf8"].encode()
        need(body == fixed["text"].encode() and row["owner"] == fixed["owner"]
             and pin(body) == ident(fixed) == ident(row)
             and after["source82"][row["owner"]].count(body) == 1
             and after["source82"][runtime_path].count(body) == 1,
             "new helper complete owner/aggregate identity")
    need(counts["functions"] == before_index["functions"] + 7,
         "only seven new aggregate definitions")
    client_path = after_root / "COMPLETE_CLIENT28_INVERSE.json"
    need(report["complete_client_inverse"] == entry(client_path),
         "complete complex client inverse identity")
    client_inverse = parse(read(client_path, report["complete_client_inverse"]))
    need(set(client_inverse) == {"matching", "canonical"}, "complete two-client inverse")
    client_changes = {}
    for role, group, _ in (("matching", "client14", "client14"),
                            ("canonical", "canonical_client14", "canonical-client14")):
        front_path = cfg["half_complex"]["frontends"][role]
        front = parse(read(repo / relative(front_path), cfg["repository_inputs"][front_path]))
        row = client_inverse[role]
        need(row["member"] == "heptatorch/_tensor.py" and row["delta"] == front
             and row["full14_forward_inverse"] is True, "exact whole complex frontend")
        changes = []
        for name in before[group]:
            left, right = before[group][name], after[group][name]
            ast.parse(left, filename=group + "/before/" + name)
            ast.parse(right, filename=group + "/after/" + name)
            if left != right:
                changes.append(name)
            if name == "heptatorch/_tensor.py":
                need(left == front["whole_before"].encode()
                     and right == front["whole_after"].encode()
                     and pin(left) == ident(front["before"])
                     and pin(right) == ident(front["after"])
                     and exact_edits(left, front["edits"]) == right
                     and exact_edits(right, front["edits"], True) == left,
                     "complete complex Tensor forward and inverse")
            else:
                need(left == right, "other26 complex clients unchanged")
        need(changes == ["heptatorch/_tensor.py"]
             and row["unchanged13"] == sorted(n for n in before[group]
                                              if n != "heptatorch/_tensor.py"),
             "only two complex Tensor files change")
        client_changes[group] = changes
    for key in ("compiler_executed", "linker_executed", "native_executed",
                "reference_executed"):
        need(report[key] is False, "complex source-only execution: " + key)
    for key in ("actual318", "cold65", "native_image_size"):
        need(report[key] is None, "no complex native qualification: " + key)
    for key in ("actual_cold", "actual_native", "original318"):
        need(after_index[key] is None, "no transferred complex index qualification")
    need(after_index["qualification"] == "SOURCE_ENVELOPE_AND_DAG_ONLY",
         "explicit complex source-only index qualification")
    need(read(before_path) == before_raw and read(after_path) == after_raw,
         "complex keeps original index bytes unchanged")
    return dict(before_complex_index=entry(before_path), after_complex_index=entry(after_path),
                complex_report=entry(report_path), source_inverse=entry(source_path),
                client_inverse=entry(client_path), before110=before_ids, after110=after_ids,
                complete82_and28_forward_inverse=True, unchanged_other26_clients=True,
                original_builder=ident(spec["builder"]), original14_limits=cfg["limits"],
                original64_source_gate_executed=True, complete_graph_prerequisite=True,
                original_complex32_fill_variant=source["fill_variant"],
                compiler_executed=False, native_executed=False, full_SOURCE_admission=None)

def verify_generic_fill(out, cfg, repo):
    before_root, after_root = out / "half-complex", out / "generic-fill"
    before_path, after_path = (before_root / "STATIC_SOURCE_INDEX.json",
                              after_root / "STATIC_SOURCE_INDEX.json")
    before_raw, after_raw = read(before_path), read(after_path)
    before_index, after_index = parse(before_raw), parse(after_raw)
    need(before_index["schema"] == "r47.half-complex-draft-source-index.v2"
         and after_index["schema"] == "r47.generic-tocopy-nograd-fill.source-index.v1",
         "exact complex-to-generic-fill schemas")
    counts = before_index["counts"]
    need(counts["unit_count"] == after_index["unit_count"] == 64
         and before_index["limits"] == after_index["limits"] == cfg["limits"],
         "generic fill all64 and original14 limits")
    spec_path = cfg["generic_fill"]["spec"]
    spec = parse(read(repo / relative(spec_path), cfg["repository_inputs"][spec_path]))
    before_ids, before = indexed_bytes(before_root / "assembly", before_index)
    after_ids, after = indexed_bytes(after_root / "candidate", after_index)
    report_path = after_root / "REPORT.json"
    report = parse(read(report_path))
    need(report["status"] == after_index["status"] == "PASS_ORIGINAL_SOURCE_CHECKS_ONLY"
         and report["index"] == entry(after_path)
         and after_index["parent_index"] == entry(before_path)
         and report["all28_unchanged"] is True,
         "generic fill exact original complex index and current report")
    expected_changes = sorted({
        "tools/current_runtime/source/runtime.hepta",
        "tools/current_runtime/source/manifest.json", *spec["changed_owner_paths"]})
    need(len(expected_changes) == 5
         and sorted(report["changed_files"]) == expected_changes,
         "generic fill runtime, manifest and exact three owners")
    changed = sorted(name for name in before["source82"]
                     if before["source82"][name] != after["source82"][name])
    need(changed == expected_changes, "only five generic-fill source members change")
    for group, _, _ in GROUPS[1:]:
        need(before[group] == after[group], "all28 generic-fill client bytes unchanged")
        for name, raw in after[group].items():
            ast.parse(raw, filename=group + "/" + name)
    packed_path = after_root / "COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib"
    need(report["inverse"] == entry(packed_path), "generic complete inverse compressed pin")
    packed = read(packed_path, report["inverse"])
    decoder = zlib.decompressobj()
    decoded = decoder.decompress(packed) + decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
         "complete single generic inverse stream")
    inverse_identity_path = after_root / "INVERSE_IDENTITY.json"
    need(report["inverse_identity"] == entry(inverse_identity_path),
         "generic inverse identity record")
    inverse_identity = parse(read(inverse_identity_path, report["inverse_identity"]))
    need(inverse_identity["compressed"] == entry(packed_path)
         and inverse_identity["decoded"] == pin(decoded),
         "generic entire decoded inverse identity")
    proof = parse(decoded)
    need(proof["schema"] == "r47.generic-fill.whole-source-and-clients-inverse.v1"
         and proof["parent_index"] == before_index
         and proof["specification"] == spec
         and proof["all82_forward_inverse"] is True
         and proof["all28_unchanged"] is True,
         "generic whole proof binds exact original complex index")
    need(set(proof["groups"]) == {group for group, _, _ in GROUPS},
         "generic complete110 inverse group membership")
    for group, _, count in GROUPS:
        record = proof["groups"][group]
        need(len(before[group]) == len(after[group]) == count
             and record["before"] == before_ids[group]
             and record["after"] == after_ids[group]
             and record["whole_inverse"] is True, "generic whole group pins")
        changes = record["changed"]
        need(set(changes) == {name for name in before[group]
                             if before[group][name] != after[group][name]},
             "generic exact changed group members")
        current = dict(before[group])
        for name, row in changes.items():
            old, new = row["whole_before_utf8"].encode(), row["whole_after_utf8"].encode()
            need(current[name] == old and pin(old) == ident(row["before"])
                 and pin(new) == ident(row["after"]), "generic whole file preimage")
            current[name] = new
        need(current == after[group], "generic whole group forward")
        for name, row in reversed(list(changes.items())):
            need(current[name] == row["whole_after_utf8"].encode(),
                 "generic whole inverse preimage")
            current[name] = row["whole_before_utf8"].encode()
        need(current == before[group], "generic whole group reverse")
    current = dict(before["source82"])
    for op in proof["operations"]:
        name, offset = op["path"], op["offset"]
        old, new = op["removed_utf8"].encode(), op["inserted_utf8"].encode()
        need(name in current and type(offset) is int and 0 <= offset <= len(current[name])
             and current[name][offset:offset + len(old)] == old,
             "generic exact source splice preimage")
        current[name] = current[name][:offset] + new + current[name][offset + len(old):]
    need(current == after["source82"], "generic complete operation forward")
    for op in reversed(proof["operations"]):
        name, offset = op["path"], op["offset"]
        old, new = op["removed_utf8"].encode(), op["inserted_utf8"].encode()
        need(current[name][offset:offset + len(new)] == new,
             "generic exact source splice inverse")
        current[name] = current[name][:offset] + old + current[name][offset + len(new):]
    need(current == before["source82"], "generic complete operation reverse")
    original_gate, final_gate = proof["original_source_gate"], proof["candidate_source_gate"]
    for key in ("functions", "blocks", "instructions", "external_calls"):
        need(original_gate[key] == counts[key]
             and final_gate[key] == after_index[key]
             and report["source_gate"][key] == after_index[key],
             "generic original18797 gate counts bind both indexes")
    for key, delta in spec["expected_delta"].items():
        need(after_index[key] - counts[key] == delta, "exact generic source count increment")
    need(original_gate["limits"] == final_gate["limits"] == cfg["limits"]
         and report["source_gate"]["limits"] == cfg["limits"],
         "generic gate keeps all original14 limits")
    expected_owners = dict(proof["old_owners"])
    relocation = spec["relocation"]
    expected_owners[relocation["function"]] = relocation["new_owner"]
    need(proof["new_owners"] == expected_owners
         and report["relocation"] == relocation,
         "only declared same-ABI complex fill owner move")
    variants = spec["functions"]["native_f32_nograd_fill_admit_v1"]["variants"]
    need(report["variant"] == proof["variant"] == "CDE"
         and report["variant"] in variants, "current CDE frozen6/13 parent")
    for key in ("compiler_executed", "linker_executed", "native_executed", "Torch_executed"):
        need(report[key] is False, "generic source-only execution: " + key)
    for key in ("actual_cold", "actual_native", "original_Torch_qualification",
                "full_SOURCE_admission"):
        need(report[key] is None, "no generic native qualification: " + key)
    for key in ("actual_cold", "actual_native", "actual_source"):
        need(after_index[key] is None, "no inherited generic index qualification")
    need(report["image_bytes_unmeasured"] is True
         and read(before_path) == before_raw and read(after_path) == after_raw,
         "original index bytes retained and native image unmeasured")
    return dict(before_generic_fill_index=entry(before_path),
                after_generic_fill_index=entry(after_path), generic_fill_report=entry(report_path),
                complete_inverse=entry(packed_path), inverse_identity=entry(inverse_identity_path),
                before110=before_ids, after110=after_ids, all28_clients_byte_equal=True,
                complete82_and28_forward_inverse=True, changed_source_members=expected_changes,
                relocation=relocation, original64_source_gate_executed=True,
                original14_limits=cfg["limits"], exact_source_count_increments=spec["expected_delta"],
                compiler_executed=False, native_executed=False, full_SOURCE_admission=None)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repository", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, "invoke /usr/bin/python3 -I -S -B")
    repo, out = absolute(args.repository), absolute(args.output)
    code = absolute(__file__).parent
    for path in (repo, code, out):
        no_links(path)
    need(repo.is_dir() and not out.exists() and out != repo
         and repo not in out.parents and out not in repo.parents,
         "fresh output outside checkout required")
    out.mkdir(parents=True)
    result = dict(schema="r47.unified-cast-half-source.new-ci.v1", status="PREPARING",
                  stages=[], new_CI_execution=True, original_ai395_readback=False,
                  original_jobs_restarted=False, compiler_executed=False,
                  linker_executed=False, native_executed=False, Torch_executed=False,
                  cold_qualification=None, native_qualification=None,
                  full_SOURCE_admission=None, historical_qualification_transferred=False,
                  started_time_ns=time.time_ns(), initial_capacity=capacity(out))
    cfg = None
    try:
        identity = {key: os.environ.get(name, "") for key, name in
                    (("run_id", "GITHUB_RUN_ID"), ("run_attempt", "GITHUB_RUN_ATTEMPT"),
                     ("commit", "GITHUB_SHA"), ("workflow", "GITHUB_WORKFLOW"),
                     ("repository", "GITHUB_REPOSITORY"))}
        need(re.fullmatch("[0-9]+", identity["run_id"])
             and re.fullmatch("[0-9]+", identity["run_attempt"])
             and re.fullmatch("[0-9a-f]{40}", identity["commit"]),
             "actual GitHub run identity required")
        need(identity["repository"] == "TrillionniumFoundation/HeptaTorch",
             "fixed repository")
        head = subprocess.run(["/usr/bin/git", "-C", str(repo), "rev-parse", "HEAD"],
                              capture_output=True, check=True, timeout=15)
        need(not head.stderr and head.stdout.decode().strip() == identity["commit"],
             "actual checked-out commit")
        result.update(identity=identity, host=dict(uname=list(os.uname()),
                      python=sys.version, executable=sys.executable))
        need(Path("/sys/fs/cgroup/cgroup.controllers").is_file(), "cgroup v2 required")
        sudo = subprocess.run(["/usr/bin/sudo", "-n", "true"],
                              capture_output=True, timeout=10)
        need(sudo.returncode == 0, "passwordless system-service supervisor required")
        lock = parse(read(code / "LOCK.json"))
        manifest = parse(read(code / "PACKAGE_MANIFEST.json", lock["manifest"]))
        need(members(code) == set(manifest["files"]) | {"PACKAGE_MANIFEST.json", "LOCK.json"},
             "complete exact CI package membership")
        for name, expected in manifest["files"].items():
            read(code / relative(name), expected)
        cfg = parse(read(code / "INPUTS.json"))
        need(cfg["stage_count"] == len(cfg["stages"]) == 13, "fixed thirteen-stage chain")
        need(len(cfg["limits"]) == 14, "complete original limit population")
        fixed = {name: read(repo / relative(name), expected)
                 for name, expected in cfg["repository_inputs"].items()}
        for name, expected in cfg["scripts"].items():
            body = read(code / relative(name), expected)
            if name.endswith(".py"):
                ast.parse(body, filename=name)
        revision = parse(read(code / "CONTROL_REVISION.json"))
        need(revision["whole_after_utf8"].encode() == read(code / "RUN_CI.py")
             and pin(read(code / "RUN_CI.py")) == revision["after"],
             "complete current orchestrator recorded")
        need(pin(revision["whole_before_utf8"].encode()) == revision["before"],
             "complete prior orchestrator recorded")
        projected = revision["whole_before_utf8"]
        for change in revision["changes"]:
            need(projected.count(change["before"]) == 1, "unique control forward preimage")
            projected = projected.replace(change["before"], change["after"], 1)
        need(projected == revision["whole_after_utf8"], "whole control forward")
        for change in reversed(revision["changes"]):
            need(projected.count(change["after"]) == 1, "unique control inverse preimage")
            projected = projected.replace(change["after"], change["before"], 1)
        need(projected == revision["whole_before_utf8"], "whole control inverse")
        need(revision["original_cgroup_helper_unchanged"]
             and revision["original_stage_entry_unchanged"],
             "unchanged supervisor and observation contracts")
        parent_revision_raw = read(code / "PRESERVED_SUPPORT_STAGE7_REVISION.json",
                                   {"bytes": 387903, "sha256": "8f626846d5c5f2dc7d71841cb4cc28a95a3bb3897051eb776add6263523f469a"})
        parent_revision = parse(parent_revision_raw)
        need(revision["parent_stage7_V4_revision"] == pin(parent_revision_raw)
             and parent_revision["whole_after_utf8"] == revision["whole_before_utf8"]
             and parent_revision["whole_after_inputs_utf8"] == revision["whole_before_inputs_utf8"]
             and parent_revision["whole_after_readme_utf8"] == revision["whole_before_readme_utf8"]
             and parent_revision["whole_after_workflow_utf8"] == revision["whole_before_workflow_utf8"],
             "complete two-stage control predecessor")
        for before_key, after_key, changes_key in (
                ("whole_before_utf8", "whole_after_utf8", "changes"),
                ("whole_before_inputs_utf8", "whole_after_inputs_utf8", "inputs_changes"),
                ("whole_before_readme_utf8", "whole_after_readme_utf8", "readme_changes"),
                ("whole_before_workflow_utf8", "whole_after_workflow_utf8", "workflow_changes")):
            text = parent_revision[before_key]
            for change in parent_revision[changes_key]:
                need(text.count(change["before"]) == 1, "unique preserved V4 control preimage")
                text = text.replace(change["before"], change["after"], 1)
            need(text == parent_revision[after_key], "complete preserved V4 control forward")
            for change in reversed(parent_revision[changes_key]):
                need(text.count(change["after"]) == 1, "unique preserved V4 control inverse")
                text = text.replace(change["after"], change["before"], 1)
            need(text == parent_revision[before_key], "complete preserved V4 control inverse")
        previous_cfg = parse(revision["whole_before_inputs_utf8"].encode())
        published_cfg = parse(parent_revision["whole_before_inputs_utf8"].encode())
        need(parent_revision["published_before_commit"] ==
             "5475867f9ca08c4a7a192796fdee896b0e489c32"
             and previous_cfg["stage_count"] == len(previous_cfg["stages"]) ==
             published_cfg["stage_count"] == len(published_cfg["stages"]) == 13,
             "fixed complete published CI13 and V4 predecessor")
        projection = cfg["saved_axis_projection"]
        need(projection["namespace"] ==
             "tools/current_runtime/combined_cast_half_view_projection_r47_v2", "fixed sibling source namespace")
        need(projection == previous_cfg["saved_axis_projection"] == published_cfg["saved_axis_projection"],
             "complete original V2 saved-axis input contract unchanged")
        capacity_projection = cfg["capacity_projection"]
        support_binding = cfg["support_binding"]
        need(capacity_projection == previous_cfg["capacity_projection"]
             and support_binding == previous_cfg["support_binding"]
             and capacity_projection["namespace"] ==
             "tools/current_runtime/combined_cast_half_view_capacity_r47_v3"
             and support_binding["namespace"] ==
             "tools/current_runtime/combined_cast_half_view_support_r47_v4",
             "complete V4 capacity and support input contracts unchanged")
        published_stages = json.loads(json.dumps(published_cfg["stages"]))
        need(published_stages[6]["name"] == "combined-source"
             and published_stages[6]["script"] ==
             projection["namespace"] + "/COMPOSE_RESTORED_SOURCE_V2.py",
             "exact published V2 stage7 entry")
        published_stages[6]["script"] = support_binding["namespace"] + "/COMPOSE_RESTORED_SOURCE_V4.py"
        need(previous_cfg["stages"] == published_stages
             and parent_revision["stage7_revision"]["whole_before"] == published_cfg["stages"][6]
             and parent_revision["stage7_revision"]["whole_after"] == previous_cfg["stages"][6],
             "preserved exact stage7-only predecessor")
        expected_stages = json.loads(json.dumps(previous_cfg["stages"]))
        bf16_capacity = cfg["bf16_capacity_owner"]
        need(expected_stages[9]["name"] == "bfloat16-fill"
             and expected_stages[9]["script"] == bf16_capacity["original_entry"],
             "exact original stage10 BF16 entry")
        expected_stages[9]["script"] = bf16_capacity["namespace"] + "/APPLY_SOURCE.py"
        need(cfg["stages"] == expected_stages
             and revision["stage10_revision"]["whole_before"] == previous_cfg["stages"][9]
             and revision["stage10_revision"]["whole_after"] == cfg["stages"][9],
             "only stage10 script changes; all13 other fields preserved")
        need(revision["whole_after_inputs_utf8"].encode() == read(code / "INPUTS.json"),
             "complete current input configuration recorded")
        for name, expected in previous_cfg["repository_inputs"].items():
            need(cfg["repository_inputs"][name] == expected,
                 "every original99 repository input identity preserved")
        projection_declaration = parse(fixed[projection["declaration"]])
        need((projection_declaration["timeout_seconds"],
              projection_declaration["memory_max_bytes"]) ==
             (cfg["stages"][6]["timeout_seconds"],
              cfg["stages"][6]["memory_max_bytes"]) == (180, 2147483648)
             and projection_declaration["entry"] == "COMPOSE_RESTORED_SOURCE_V2.py",
             "same180s/2GiB and explicit sibling entry declaration")
        capacity_declaration = parse(fixed[capacity_projection["declaration"]])
        capacity_spec = parse(fixed[capacity_projection["spec"]])
        support_declaration = parse(fixed[support_binding["declaration"]])
        support_contract = parse(fixed[support_binding["contract"]])
        need((capacity_declaration["resources"]["timeout_seconds"],
              capacity_declaration["resources"]["memory_max_bytes"]) ==
             (support_declaration["resources"]["timeout_seconds"],
              support_declaration["resources"]["memory_max_bytes"]) ==
             (cfg["stages"][6]["timeout_seconds"],
              cfg["stages"][6]["memory_max_bytes"]) == (180, 2147483648)
             and capacity_declaration["entry"] ==
             capacity_projection["namespace"] + "/COMPOSE_RESTORED_SOURCE_V3.py"
             and support_declaration["entry"] == cfg["stages"][6]["script"],
             "same180s/2GiB and exact V3/V4 declarations")
        need(capacity_spec["fixed_original_limits"] == cfg["limits"]
             and pin(fixed[projection["namespace"] + "/COMPOSE_RESTORED_SOURCE_V2.py"]) ==
             ident(capacity_spec["parent_entry"])
             and pin(fixed[projection["original_source_helper"]]) ==
             ident(capacity_spec["retained_original_helper"]),
             "complete V2 and original helper retained; original14 limits")
        need(support_contract["schema"] == "r47.complete-original-support-export-abi-binding.v1"
             and pin(fixed[capacity_projection["namespace"] + "/COMPOSE_RESTORED_SOURCE_V3.py"]) ==
             ident(support_contract["parent_entry"])
             and pin(fixed[capacity_projection["spec"]]) ==
             ident(support_contract["capacity_spec"])
             and ident(support_contract["original_builder"]) ==
             {"bytes": 18797, "sha256": "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
             and set(support_contract["support_sources"]) == {"rng03", "owners"},
             "complete frozen V3 and original support ABI contract")
        for support_name, support_row in support_contract["support_sources"].items():
            need(support_row["member"] ==
                 "tools/current_runtime/source/units/" + support_name + ".hepta"
                 and pin(support_row["whole_utf8"].encode()) == ident(support_row),
                 "whole pinned support source")
        bf16_declaration = parse(fixed[bf16_capacity["declaration"]])
        bf16_contract = parse(fixed[bf16_capacity["contract"]])
        need(bf16_declaration["schema"] == "r47.bf16-capacity-owner-source-cli.v1"
             and (bf16_declaration["resources"]["timeout_seconds"],
                  bf16_declaration["resources"]["memory_max_bytes"]) ==
             (cfg["stages"][9]["timeout_seconds"], cfg["stages"][9]["memory_max_bytes"]) ==
             (180, 2147483648)
             and bf16_declaration["expected_status"] == cfg["stages"][9]["expected_status"]
             and bf16_declaration["argv"][4] ==
             "{repository}/" + cfg["stages"][9]["script"],
             "same180s/2GiB and complete BF16 sibling declaration")
        need(bf16_contract["original_specification"] ==
             ident(cfg["repository_inputs"][cfg["bfloat16_fill"]["spec"]])
             and bf16_contract["original_entry"] ==
             ident(cfg["repository_inputs"][bf16_capacity["original_entry"]])
             and bf16_contract["capacity_specification"] ==
             ident(cfg["repository_inputs"][capacity_projection["spec"]])
             and pin(fixed[bf16_capacity["namespace"] + "/PATCH_SPEC.json"]) ==
             ident(cfg["repository_inputs"][cfg["bfloat16_fill"]["spec"]]),
             "unchanged BF16 product specification and fixed capacity contract")
        for name in ("ORIGINAL_CGROUP_RUNNER.py", "STAGE_ENTRY.py"):
            need(cfg["scripts"][name] == previous_cfg["scripts"][name],
                 "original supervisor and observer script identities")
        need(sum(row["timeout_seconds"] for row in cfg["stages"]) == 2640,
             "original2280 plus two180-second stages")
        need(revision["whole_after_workflow_utf8"].encode() ==
             fixed[cfg["workflow"]], "complete current workflow identity")
        helper_body = read(code / "ORIGINAL_CGROUP_RUNNER.py",
                           cfg["scripts"]["ORIGINAL_CGROUP_RUNNER.py"])
        stage_body = read(code / "STAGE_ENTRY.py", cfg["scripts"]["STAGE_ENTRY.py"])
        need(pin(helper_body) == cfg["supervisor_origin"]["helper"]
             and pin(stage_body) == cfg["supervisor_origin"]["stage_entry"],
             "whole original supervisor and stage observer")
        old_calls = {}
        for node in ast.walk(ast.parse(helper_body)):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id == "bound" and len(node.args) >= 5
                    and isinstance(node.args[0], ast.Constant)):
                old_calls[node.args[0].value] = (
                    ast.literal_eval(node.args[3]), ast.literal_eval(node.args[4]))
        half_parent = parse(fixed[cfg["half_pipeline_inputs"]])
        need(len(half_parent["stages"]) == 5, "complete original half pipeline")
        resources = []
        for stage in cfg["stages"]:
            provenance = stage["budget_provenance"]
            current = (stage["timeout_seconds"], stage["memory_max_bytes"])
            if provenance["kind"] == "original_half_cli":
                row = next(row for row in half_parent["original_budgets"]
                           if row["name"] == provenance["original_name"])
                document = parse(read(repo / relative(row["document"]), row["document_identity"]))
                value = select(document, row["selector"])
                if row["json_string"]:
                    value = parse(value)
                need(current == (value["timeout_seconds"], value["memory_max_bytes"])
                     == (row["timeout_seconds"], row["memory_max_bytes"]),
                     "complete original half CLI resources")
                original_stage = next(row for row in half_parent["stages"]
                                      if row["name"] == provenance["original_name"])
                need(stage["published_half_stage"] == original_stage,
                     "whole published half stage contract")
                resources.append(dict(name=stage["name"], resource=value,
                                      document=entry(repo / row["document"]),
                                      selector=row["selector"], origin=provenance))
            elif provenance["kind"] == "published_cast_runner":
                need(current == old_calls[provenance["original_name"]],
                     "original published cast source-stage resources")
                resources.append(dict(name=stage["name"], timeout_seconds=current[0],
                                      memory_max_bytes=current[1], origin=provenance))
            else:
                need(provenance["kind"] == "new_source_stage"
                     and current == (180, 2147483648),
                     "explicit new180s/2GiB source-stage declaration")
                resources.append(dict(name=stage["name"], timeout_seconds=current[0],
                                      memory_max_bytes=current[1], origin=provenance,
                                      historical_execution_claimed=False))
                if "declaration" in provenance:
                    declaration = parse(fixed[provenance["declaration"]])
                    need(current == (declaration["timeout_seconds"],
                                     declaration["memory_max_bytes"]),
                         "new source stage matches its complete package declaration")
                    resources[-1]["declaration"] = entry(
                        repo / relative(provenance["declaration"]))
        put(out / "RESOURCE_BINDINGS.json", resources)
        put(out / "INPUTS.json", read(code / "INPUTS.json"))
        put(out / "CONTROL_REVISION.json", read(code / "CONTROL_REVISION.json"))
        module = types.ModuleType("_original_bounded_source_stage_supervisor")
        module.__file__ = str(code / "ORIGINAL_CGROUP_RUNNER.py")
        sys.modules[module.__name__] = module
        exec(compile(helper_body, module.__file__, "exec"), module.__dict__)
        need(callable(module.run_bounded), "original bounded supervisor")
        states = {}
        names = [stage["name"] for stage in cfg["stages"]]
        need(len(set(names)) == 13, "unique exact stage names")
        for stage in cfg["stages"]:
            name = stage["name"]
            need(all(parent in states for parent in stage["dependencies"]),
                 "stage dependency must precede consumer")
            record = dict(name=name, status="PREPARING", resource=resources[len(states)],
                          dependencies=stage["dependencies"], initial_capacity=capacity(out))
            try:
                bad = [parent for parent in stage["dependencies"] if states[parent] != "PASS"]
                if bad:
                    record.update(status="SKIPPED_DEPENDENCY", failed_dependencies=bad,
                                  actual_execution=False)
                else:
                    command = ["/usr/bin/python3", "-I", "-S", "-B",
                               str(repo / relative(stage["script"]))]
                    content_arguments = []
                    for item in stage["arguments"]:
                        if isinstance(item, str):
                            need(item.startswith("--"), "literal CLI option required")
                            command.append(item)
                        elif isinstance(item, dict) and set(item) == {"sha256_of_output"}:
                            digest_path = out / relative(item["sha256_of_output"])
                            digest_pin = entry(digest_path)
                            content_arguments.append(dict(
                                argv_index=len(command), source=digest_pin))
                            command.append(digest_pin["sha256"])
                        else:
                            need(set(item) == {"root", "path"}
                                 and item["root"] in ("repository", "output"),
                                 "explicit repository/output argument")
                            base = repo if item["root"] == "repository" else out
                            command.append(str(base / relative(item["path"])))
                    plan = dict(name=name, argv=command, stdin=None, cwd=str(repo),
                                timeout_seconds=stage["timeout_seconds"],
                                memory_max_bytes=stage["memory_max_bytes"],
                                script=entry(repo / stage["script"]),
                                new_CI_execution=True, original_job_restarted=False,
                                dependencies=stage["dependencies"])
                    if content_arguments:
                        plan["content_arguments"] = content_arguments
                    control = put(out / "controls" / (name + ".json"), plan)
                    record.update(control=control, actual_execution=True)
                    receipt, actual = module.run_bounded(
                        name, command, None, stage["timeout_seconds"],
                        stage["memory_max_bytes"], repo, out, code, identity)
                    record.update(receipt=receipt, exit_code=actual["exit_code"])
                    need(actual["observed_cgroup"] is not None
                         and actual["output_complete"] and not actual["supervisor_timeout"]
                         and actual["error"] is None, "complete bounded stage result")
                    need(actual["exit_code"] == 0, "source stage returned nonzero")
                    destination = out / relative(stage["output"])
                    report_path = destination / relative(stage["report"])
                    report = parse(read(report_path))
                    need(report["status"] == stage["expected_status"],
                         "exact source-stage terminal report")
                    record["report"] = entry(report_path)
                    if stage.get("expected_source_index"):
                        index = parse(fixed[stage["expected_source_index"]])
                        record["assembly_verified"] = verify_assembly(
                            out / relative(stage["output_assembly"]), index)
                    if name == "combined-source":
                        need(report["compiler_executed"] is False
                             and report["native_executed"] is False
                             and report["full_SOURCE_admission"] is None
                             and report["repair_half_orders_all82_equal"],
                             "source-only two-parent original gate")
                        projection_spec = parse(fixed[cfg["saved_axis_projection"]["spec"]])
                        need(report["view_projection_v2"] == dict(
                            function=projection_spec["function"], before=projection_spec["before"],
                            after=projection_spec["after"], all_eleven_preimages_checked=True,
                            original_helper=projection_spec["original_composer"]),
                            "actual exact saved-axis-preserving stage7 projection")
                        K = parse(fixed[cfg["capacity_projection"]["spec"]])
                        SK = parse(fixed[cfg["support_binding"]["contract"]])
                        current_index = parse(read(Path(report["source_index"]["path"]), report["source_index"]))
                        current_metrics = parse(read(Path(report["pre_gate_metrics"]["path"]), report["pre_gate_metrics"]))
                        expected_support = dict(
                            original_builder=SK["original_builder"],
                            support_sources={row["member"]: ident(row)
                                             for row in SK["support_sources"].values()},
                            complete64_import_ABIs_checked=True,
                            local_support_private_names_resolved_locally=True,
                            global_export_count=current_index["functions"] +
                                sum(len(row["exports"]) for row in SK["support_sources"].values()),
                            before_overcapacity_units_inventoried_only=True,
                            after_original_unit_parser_used=True)
                        moves = K["functions"]
                        expected_capacity = dict(
                            functions=[row["name"] for row in moves],
                            changed_unit_paths=sorted(K["units"]), runtime_unchanged=True,
                            all_existing_functions_and_ABIs_unchanged=True,
                            exact_owner_changes={row["name"]: dict(
                                before=row["from"], after=row["to"]) for row in moves},
                            complete_unit_inverses=True, all82_inverse=True,
                            all_core_and_support_edges_unchanged=True,
                            external_calls_delta=K["expected_external_call_delta"]["total"],
                            unit_metrics_before={p: row["metrics_before"] for p, row in K["units"].items()},
                            unit_metrics_after={p: row["metrics_after"] for p, row in K["units"].items()},
                            support_binding_v4=expected_support,
                            original14_limits=cfg["limits"], compiler_executed=False,
                            native_executed=False)
                        need(report["capacity_projection_v3"] == expected_capacity
                             and report["support_binding_v4"] == expected_support,
                             "actual exact capacity and complete support ABI projections")
                        need(current_index["limits"] == cfg["limits"]
                             and current_index["unit_count"] == 64
                             and report["original64_source_gate"]["global_exports"] ==
                                 expected_support["global_export_count"]
                             and len(report["original64_source_gate"]["module_dependencies"]) == 64,
                             "current V4 source index64/14 and complete exports/dependencies")
                        for member, row in K["units"].items():
                            physical = out / "combined/candidate/source82" / relative(member)
                            need(current_index["source82"][member]["path"] == str(physical)
                                 and ident(current_index["source82"][member]) == ident(row["after"])
                                 and pin(read(physical, row["after"])) == ident(row["after"]),
                                 "complete capacity target unit bytes")
                            need(all(current_metrics[member][key] == row["metrics_after"][key]
                                     for key in ("bytes", "signatures", "blocks", "instructions"))
                                 and current_metrics[member]["violations"] == [],
                                 "actual capacity target metrics within original limits")
                        for row in SK["support_sources"].values():
                            physical = out / "combined/candidate/source82" / relative(row["member"])
                            need(current_index["source82"][row["member"]]["path"] == str(physical)
                                 and ident(current_index["source82"][row["member"]]) == ident(row)
                                 and read(physical, row) == row["whole_utf8"].encode(),
                                 "actual complete unchanged support sources")
                        record["capacity_projection_v3"] = expected_capacity
                        record["support_binding_v4"] = expected_support
                    if name == "unified-half-clients":
                        record["integration"] = verify_final(out, cfg)
                        result["before_fill_integration"] = record["integration"]
                    if name == "bfloat16-fill":
                        record["integration"] = verify_fill(out, cfg, repo)
                        result["after_fill_integration"] = record["integration"]
                        result["integration"] = record["integration"]
                    if name == "half-channels-last":
                        record["integration"] = verify_format(out, cfg, repo)
                        result["after_format_integration"] = record["integration"]
                        result["integration"] = record["integration"]
                    if name == "half-complex":
                        record["integration"] = verify_complex(out, cfg, repo)
                        result["after_complex_integration"] = record["integration"]
                        result["integration"] = record["integration"]
                    if name == "generic-fill":
                        record["integration"] = verify_generic_fill(out, cfg, repo)
                        result["after_generic_fill_integration"] = record["integration"]
                        result["integration"] = record["integration"]
                    record["status"] = "PASS"
            except BaseException as error:
                record.update(status="FAIL", error=dict(type=type(error).__name__,
                              text=str(error), traceback=traceback.format_exc()))
            finally:
                record["final_capacity"] = capacity(out)
                record["finished_time_ns"] = time.time_ns()
                result["stages"].append(record)
                states[name] = record["status"]
                put(out / "stage-results" / (name + ".json"), record)
        need(len(result["stages"]) == 13, "all thirteen stage dispositions recorded")
        result["status"] = ("PASS_NEW_CI_COMBINED_SOURCE_CLIENTS_FORMAT_COMPLEX_AND_GENERIC_FILL"
                            if all(value == "PASS" for value in states.values())
                            else "FAIL_NEW_CI_SOURCE_OR_CLIENT_STAGE")
        result["stage_states"] = states
        result["all_original_product_CLIs_unchanged"] = True
        for name, original in fixed.items():
            need(read(repo / relative(name)) == original, "repository input changed")
        result["input_files_unchanged"] = True
    except BaseException as error:
        result.update(status="FAIL_NEW_CI_PREPARATION_OR_COLLECTION",
                      error=dict(type=type(error).__name__, text=str(error),
                                 traceback=traceback.format_exc()))
    finally:
        result["finished_time_ns"] = time.time_ns()
        result["final_capacity"] = capacity(out)
        try:
            rows = []
            for name in sorted(members(out)):
                if name in ("ARTIFACT_INDEX.json", "FINAL_REPORT.json"):
                    continue
                path = out / relative(name)
                rows.append(dict(relative_path=name, **entry(path)))
            index = dict(schema="r47.new-ci-complete-output-index.v1", files=rows,
                         file_count=len(rows), total_bytes=sum(row["bytes"] for row in rows),
                         excludes=["ARTIFACT_INDEX.json", "FINAL_REPORT.json"],
                         includes_failures=True, raw_outputs_preserved=True)
            result["artifacts"] = put(out / "ARTIFACT_INDEX.json", index)
        except BaseException as error:
            result.update(status="FAIL_NEW_CI_ARTIFACT_COLLECTION",
                          collection_error=dict(type=type(error).__name__, text=str(error),
                                                traceback=traceback.format_exc()))
        report = put(out / "FINAL_REPORT.json", result)
        print(json.dumps(dict(status=result["status"], report=report,
                              stages=len(result["stages"]), new_CI_execution=True,
                              compiler_executed=False, native_executed=False),
                         sort_keys=True), flush=True)
    return 0 if result["status"] == "PASS_NEW_CI_COMBINED_SOURCE_CLIENTS_FORMAT_COMPLEX_AND_GENERIC_FILL" else 1

if __name__ == "__main__":
    raise SystemExit(main())
