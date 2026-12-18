#!/usr/bin/env python3
"""Receive complete actual3206 success reports with bounded lossless file windows."""
import argparse
import ast
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tarfile
import traceback
import types
import zipfile

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]
CONTRACT_ID = {"bytes":64997,"sha256":"2d4ceb807ea443938623eb4347c861999bc7ccf2aa44773e12e2fb79fadb1361"}
P = H = CompleteXZ = None


def need(ok, reason):
    if not ok:
        raise AssertionError("fixed Owner69 read-only receipt: " + reason)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)

def parse_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "no duplicate JSON object key")
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def read_stable(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical actual input path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "independent ordinary complete input")
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    physical = {key: getattr(before, key) for key in fields}
    with path.open("rb") as stream:
        need(all(getattr(os.fstat(stream.fileno()), key) == value for key, value in physical.items()),
             "opened input is the observed complete physical file")
        raw = stream.read()
        need(all(getattr(os.fstat(stream.fileno()), key) == value for key, value in physical.items()),
             "complete input remains physically unchanged through EOF")
    after = path.lstat()
    need(physical == {key: getattr(after, key) for key in fields} and len(raw) == before.st_size,
         "all complete input bytes and physical fields remain unchanged")
    if expected is not None:
        need(identity(raw) == expected, "complete fixed input identity: " + str(path))
    return raw, physical

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(read_stable(path)[0] == raw, "whole independent report bytes through EOF")
    return identity(raw)

def definitions(raw):
    lines = raw.splitlines(keepends=True)
    tree = ast.parse(raw)
    answer = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            need(node.name not in answer, "unique complete top-level source definition")
            answer[node.name] = b"".join(lines[node.lineno - 1:node.end_lineno])
    return answer

def canonical_member(name):
    need(type(name) is str and name and "\0" not in name and "\\" not in name,
         "ordinary complete relative member name")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.as_posix() == name
         and not any(part in ("", ".", "..") for part in path.parts) and not name.endswith("/"),
         "canonical complete relative member path")
    return name

def stream_stable(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical complete streaming file")
    before = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    physical = {key: getattr(before, key) for key in fields}
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one ordinary complete streamed file")
    count, digest = 0, hashlib.sha256()
    with path.open("rb") as stream:
        need(physical == {key: getattr(os.fstat(stream.fileno()), key) for key in fields}, "same opened streaming file")
        while block := stream.read(1048576):
            count += len(block)
            need(count <= before.st_size, "bounded exact entire original extent")
            digest.update(block)
        need(physical == {key: getattr(os.fstat(stream.fileno()), key) for key in fields}, "same streaming file at EOF")
    fact = dict(bytes=count, sha256=digest.hexdigest())
    need(count == before.st_size and physical == {key: getattr(path.lstat(), key) for key in fields}, "complete stable streaming EOF")
    if expected is not None:
        need(fact == expected, "whole streamed identity")
    return fact, physical


def load_fixed(path, expected, name):
    raw, physical = read_stable(path, expected)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read_stable(path, expected) == (raw, physical), "fixed local module unchanged during import")
    return module


def source_admission(output, legacy, actual, baseline):
    global P, H, CompleteXZ
    output.mkdir(parents=True, exist_ok=False)
    contract_raw, contract_physical = read_stable(HERE / "source-contract.json", CONTRACT_ID)
    contract = parse_json(contract_raw)
    need(contract["schema"] == "heptatorch.current3206.success-reports.bounded-window-contract.v1"
         and contract["current_namespace"] == HERE.relative_to(ROOT).as_posix()
         and contract["run_id"] == 50265253324 and contract["job_id"] == 155033555670
         and contract["run_head"] == "9dddce8d1dd3fc0b4d7626c432573468b9867bb2"
         and contract["artifact_id"] == 17216583986
         and contract["zip"] == dict(bytes=765142897, sha256="50751057ba3c36522367e1bb941342490a3039916e3acf50eae69829e04572b2")
         and contract["original_member_count"] == 60671 and contract["original_regular_file_bytes"] == 3594754041,
         "one exact immutable original successful native artifact")
    need(contract["limits"] == dict(read_only_job_minutes=30, maximum_original_zip_bytes=2147483648,
         maximum_tar_bytes=8589934592, maximum_selected_files=384,
         maximum_selected_member_bytes=67108864, maximum_all_group_raw_bytes=201326592,
         maximum_group_encoded_characters=16777216, xz_decoder_memory_bytes=1073741824),
         "all original complete container and read-only budgets")
    need(contract["window_limits"] == dict(maximum_part_raw_bytes=1048576,
         maximum_part_encoded_characters=1400000, maximum_proof_bytes=1048576,
         maximum_window_encoded_characters=4194304, maximum_window_part_encoded_characters=3145728,
         maximum_windows=16, maximum_parallel_windows=3,
         maximum_handoff_raw_bytes=201326592, maximum_handoff_members=384),
         "strict smaller windows within every original inline/member/total bound")
    ledger_raw, ledger_physical = read_stable(HERE / "source-ledger.json")
    ledger = parse_json(ledger_raw)
    need(ledger["contract"] == CONTRACT_ID and ledger["legacy_inputs"] == contract["legacy_source_pins"],
         "whole current source ledger and all fixed original dependencies")
    need(set(ledger["own_files"]) == {contract["current_namespace"] + "/" + name for name in
         ("receive.py", "source-contract.json", "actual-success.json", "README.md", "original-qualifier.py")},
         "all and only five complete current source inputs")
    states, actual_states = {}, {}
    roots = ((ROOT, ledger["own_files"], "current"),
             (legacy, contract["legacy_source_pins"], "legacy"),
             (actual, contract["actual_source_pins"], "actual"),
             (baseline, contract["baseline_source_pins"], "baseline"))
    all_raw = {}
    for root, pins, role in roots:
        need(root.is_absolute() and root.resolve(strict=True) == root, "fixed independent source checkout")
        for relative, wanted in sorted(pins.items()):
            canonical_member(relative)
            raw, physical = read_stable(root / relative, wanted)
            key = str(root / relative)
            need(key not in states, "each complete physical input once")
            states[key] = dict(identity=identity(raw), physical=physical, role=role, relative=relative)
            all_raw[(role, relative)] = raw
            target = output / "complete-sources" / role / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(raw)
            need(read_stable(target)[0] == raw, "every current source independently retained in full")
            if relative.endswith(".py"):
                compile(raw, str(root / relative), "exec", dont_inherit=True, optimize=0)
            if role in ("actual", "baseline"):
                actual_states[role + "/" + relative] = states[key]
    need(len(contract["legacy_source_pins"]) == 8 and len(contract["actual_source_pins"]) == 19
         and len(contract["baseline_source_pins"]) == 17
         and len(contract["whole_original_stage_inputs"]) == 35
         and {name: len(spec["members"]) for name, spec in contract["groups"].items()}
             == {"reports": 14, "sources": 36, "manifest": 3},
         "exact original stage and complete selected report populations")
    original_path = "tools/current_f32_small_reduce_failure_recovery_v1/receive.py"
    P = load_fixed(legacy / original_path, contract["legacy_source_pins"][original_path], "current3206_fixed_original_container_reader")
    CompleteXZ = P.CompleteXZ
    old_contract, H, old_states, old_proof = P.source_proof(output / "original-source-gate")
    need(old_proof["status"] == "PASS_COMPLETE_OWNER69_READ_ONLY_RECEIVER_SOURCES_ONLY"
         and old_proof["original_predicates_changed"] is False
         and old_proof["archived_code_executed"] is False
         and old_proof["native_executed"] is False and old_proof["Torch_executed"] is False,
         "entire original source gate and original ZIP/XZ/TAR controls retained")
    own_raw = all_raw[("current", contract["current_namespace"] + "/receive.py")]
    own_defs = definitions(own_raw)
    need(b"\n".join(row["complete_source"].encode("ascii") for row in ledger["complete_source_assembly"]) == own_raw,
         "every complete receiving module byte follows the frozen whole-source assembly")
    parent_defs = P.definitions(all_raw[("legacy", original_path)])
    for name, row in ledger["derived_functions"].items():
        before = parent_defs[row["original_name"]]
        after = own_defs[name]
        P.whole_derivation(row["derivation"], before, after)
    for name, pin in ledger["unchanged_bootstrap_functions"].items():
        need(own_defs[name] == parent_defs[name] and identity(own_defs[name]) == pin,
             "entire original bootstrap helper unchanged")
    capsule_raw = all_raw[("current", contract["current_namespace"] + "/actual-success.json")]
    need(identity(capsule_raw) == contract["actual_success_capsule"]["identity"], "entire actual official success capture")
    capsule = parse_json(capsule_raw)
    for name, raw in capsule["complete_official"].items():
        need(identity(raw.encode("utf-8")) == capsule["complete_official_identities"][name], "all complete actual official captured bytes")
    need(capsule["run"] == contract["run_id"] and capsule["job"] == contract["job_id"]
         and capsule["head"] == contract["run_head"]
         and parse_json(capsule["complete_official"]["run.json"].encode()) == contract["expected_run_metadata"]
         and parse_json(capsule["complete_official"]["jobs.json"].encode())["jobs"] == contract["expected_jobs"]
         and parse_json(capsule["complete_official"]["artifacts.json"].encode())["artifacts"] == contract["expected_artifacts_metadata"]
         and capsule["complete_JSON_records"][-1] == contract["complete_actual_original_archive_readback"],
         "whole actual current original terminal metadata and archive result")
    old_qualifier = all_raw[("current", contract["current_namespace"] + "/original-qualifier.py")]
    new_qualifier = all_raw[("actual", "tests/current_f32_opcode69_view_native_v1/qualify.py")]
    bridge = contract["original_qualifier_bridge"]
    a, b = bridge["before"].encode(), bridge["after"].encode()
    need(identity(old_qualifier) == bridge["original"] and identity(new_qualifier) == bridge["current"]
         and old_qualifier.count(a) == new_qualifier.count(b) == 1
         and old_qualifier.replace(a, b) == new_qualifier
         and new_qualifier.replace(b, a) == old_qualifier,
         "complete original qualifier restored by only its reference namespace substitution")
    for name in ("tensor_equal", "reference_scope", "compare", "private_environment"):
        need(definitions(old_qualifier)[name] == definitions(new_qualifier)[name],
             "entire original qualification predicate unchanged")
    actual_contract = parse_json(all_raw[("actual", "tests/current_f32_opcode69_view_native_v1/contract.json")])
    need(actual_contract == contract["complete_original_application_contract"], "complete actual original application contract")
    stage = {"stage/" + p: v for p, v in actual_contract["original_stage_inputs"].items()}
    for name, pin in actual_contract["local_inputs"].items():
        stage["stage/tests/current_f32_opcode69_view_native_v1/" + name] = pin
    stage["stage/tests/current_f32_opcode69_view_native_v1/contract.json"] = identity(all_raw[("actual", "tests/current_f32_opcode69_view_native_v1/contract.json")])
    stage["stage/tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"] = actual_contract["producer_inputs"]["tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"]
    need(stage == contract["whole_original_stage_inputs"], "all35 complete original staged inputs derived from the actual constructor")
    workflow_raw, workflow_physical = read_stable(ROOT / contract["current_workflow"])
    workflow = parse_json(workflow_raw)
    need(workflow["permissions"] == {"contents": "read", "actions": "read"}
         and set(workflow["jobs"]) == {"prepare", "windows"}
         and workflow["jobs"]["prepare"]["timeout-minutes"] == workflow["jobs"]["windows"]["timeout-minutes"] == 30
         and workflow["jobs"]["windows"]["strategy"]["fail-fast"] is False
         and workflow["jobs"]["windows"]["strategy"]["max-parallel"] == 3,
         "bounded read-only preparation and smaller immutable artifact windows")
    states[str(HERE / "source-ledger.json")] = dict(identity=identity(ledger_raw), physical=ledger_physical, role="current", relative=contract["current_namespace"] + "/source-ledger.json")
    states[str(ROOT / contract["current_workflow"])] = dict(identity=identity(workflow_raw), physical=workflow_physical, role="current", relative=contract["current_workflow"])
    need(read_stable(HERE / "source-contract.json") == (contract_raw, contract_physical), "entire contract stable")
    for key, row in states.items():
        raw, physical = read_stable(Path(key), row["identity"])
        need(physical == row["physical"], "all bound complete source files unchanged")
    save(output / "actual-original-source-identities.json", actual_states)
    save(output / "complete-source-identities.json", states)
    proof = dict(schema="heptatorch.current3206.success-reports.source-proof.v1",
        status="PASS_COMPLETE_CURRENT3206_READ_ONLY_WINDOW_SOURCES_ONLY",
        source_contract=CONTRACT_ID, source_ledger=identity(ledger_raw), current_receiver=identity(own_raw),
        complete_source_identities=states, complete_actual_stage_identities=stage,
        original_source_proof=identity(read_stable(output / "original-source-gate/source-proof.json")[0]),
        entire_original_source_gate_and_controls_executed=True,
        original_container_helpers_imported_unchanged=True,
        derived_whole_function_count=len(ledger["derived_functions"]),
        whole_original_qualifier_inverse=True, all_original14_tensor_fields_unchanged=True,
        any_original_artifact_received_by_source_checks=False, archived_code_executed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        original_failure_reclassified=False, public_qualification="HOLD")
    save(output / "source-proof.json", proof)
    return contract, states, proof


def success_official(helper, contract, token, output, label):
    prefix = "/actions/runs/" + str(contract["run_id"])
    run = helper.api_json(contract, prefix, token, output / (label + "-run.json"))
    need(encoded(run) == encoded(contract["expected_run_metadata"])
         and run["run_attempt"] == contract["run_attempt"] == 1
         and run["head_sha"] == contract["run_head"]
         and run["path"] == contract["workflow_path"]
         and run["status"] == "completed" and run["conclusion"] == "success",
         "the entire fixed actual original successful run remains unchanged")
    populations = {}
    for kind, expected in (("jobs", contract["expected_jobs"]),
                           ("artifacts", contract["expected_artifacts_metadata"])):
        rows, totals = [], []
        for page in range(1, 21):
            suffix = prefix + "/" + kind + "?per_page=100&page=" + str(page)
            value = helper.api_json(contract, suffix, token,
                output / (label + "-" + kind + "-" + str(page) + ".json"))
            need(type(value["total_count"]) is int and type(value[kind]) is list,
                 "complete official population response")
            totals.append(value["total_count"])
            rows.extend(value[kind])
            if len(value[kind]) < 100:
                break
        else:
            need(False, "complete original official population reached EOF")
        need(len(set(totals)) == 1 and totals[0] == len(rows)
             and len({row["id"] for row in rows}) == len(rows)
             and encoded(sorted(rows, key=lambda row: row["id"]))
                 == encoded(sorted(expected, key=lambda row: row["id"])),
             "every full original " + kind + " record and population census remains unchanged")
        populations[kind] = rows
        save(output / (label + "-complete-" + kind + ".json"), rows)
    artifact = next(row for row in populations["artifacts"] if row["id"] == contract["artifact_id"])
    need(artifact["name"] == contract["artifact_name"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["expired"] is False
         and artifact["workflow_run"]["id"] == contract["run_id"]
         and artifact["workflow_run"]["head_sha"] == contract["run_head"],
         "the one exact whole fixed successful native archive")
    return dict(run=run, jobs=populations["jobs"], artifacts=populations["artifacts"],
                fixed_artifact=artifact)

def window_metadata_and_selection(contract, directory):
    metadata = {}
    for name in ("manifest.json", "checksums.json", "readback.json"):
        raw, physical = read_stable(directory / name, contract["known_zip_member_pins"].get(name))
        metadata[name] = dict(raw=raw, physical=physical, value=parse_json(raw), identity=identity(raw))
    manifest, checksums, readback = (metadata[name]["value"]
        for name in ("manifest.json", "checksums.json", "readback.json"))
    need(readback == contract["complete_actual_original_archive_readback"]
         and checksums == {"archive": contract["known_zip_member_pins"]["evidence.tar.xz"],
                           "manifest": metadata["manifest.json"]["identity"]}
         and metadata["checksums.json"]["identity"] == readback["checksums"]
         and metadata["manifest.json"]["identity"] == readback["manifest"],
         "complete original archived metadata and original whole-log readback agree")
    need(set(manifest) == {"schema", "root", "files", "file_count", "file_bytes"}
         and manifest["schema"] == contract["original_manifest_schema"]
         and manifest["root"] == contract["original_manifest_root"]
         and type(manifest["files"]) is dict
         and manifest["file_count"] == len(manifest["files"]) == contract["original_member_count"]
         and manifest["file_bytes"] == contract["original_regular_file_bytes"],
         "exact whole original ordinary-file manifest and original physical root")
    physical_fields = {"st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns"}
    total = 0
    for name, row in manifest["files"].items():
        canonical_member(name)
        need(set(row) == {"identity", "physical", "mode"}
             and set(row["identity"]) == {"bytes", "sha256"}
             and type(row["identity"]["bytes"]) is int and row["identity"]["bytes"] >= 0
             and type(row["identity"]["sha256"]) is str and len(row["identity"]["sha256"]) == 64
             and all(character in "0123456789abcdef" for character in row["identity"]["sha256"])
             and set(row["physical"]) == physical_fields
             and all(type(value) is int for value in row["physical"].values())
             and row["physical"]["st_size"] == row["identity"]["bytes"]
             and stat.S_ISREG(row["physical"]["st_mode"]) and row["physical"]["st_nlink"] == 1
             and type(row["mode"]) is int and row["mode"] == stat.S_IMODE(row["physical"]["st_mode"]),
             "every entire original manifest identity, mode and physical record")
        total += row["identity"]["bytes"]
    need(total == manifest["file_bytes"], "all original file bytes counted without a selected-only shortcut")
    for name, expected in contract["whole_original_stage_inputs"].items():
        need(name in manifest["files"] and manifest["files"][name]["identity"] == expected,
             "every complete archived original source retains its independently received fixed identity")
    groups, population, selected_total, selected_parts = {}, set(), 0, 0
    for group, spec in sorted(contract["groups"].items()):
        need(spec["kind"] in ("tar", "zip")
             and len(spec["members"]) == len(set(spec["members"])), "whole fixed group population")
        values = {}
        for name in spec["members"]:
            canonical_member(name)
            key = spec["kind"] + ":" + name
            need(key not in population, "each entire selected original file appears in exactly one fixed group")
            population.add(key)
            if spec["kind"] == "tar":
                need(name in manifest["files"], "entire fixed requested original TAR member exists: " + name)
                row = manifest["files"][name]
                fact = row["identity"]
                values[name] = dict(identity=fact, original_physical=row["physical"], original_mode=row["mode"])
            else:
                need(name in metadata, "whole fixed original ZIP metadata selection")
                fact = metadata[name]["identity"]
                values[name] = dict(identity=fact, received_physical=metadata[name]["physical"])
            part_bound = contract["window_limits"]["maximum_part_raw_bytes"]
            part_count = max(1, (fact["bytes"] + part_bound - 1) // part_bound)
            need(part_bound == 1048576 and part_bound <= contract["limits"]["maximum_selected_member_bytes"]
                 and part_count <= contract["limits"]["maximum_selected_files"],
                 "each complete exported byte window stays within the original member bound")
            selected_parts += part_count
            selected_total += fact["bytes"]
        groups[group] = dict(kind=spec["kind"], files=values,
                            file_count=len(values), file_bytes=sum(row["identity"]["bytes"] for row in values.values()))
    need(len(population) <= selected_parts <= contract["limits"]["maximum_selected_files"]
         and selected_total <= contract["limits"]["maximum_all_group_raw_bytes"],
         "all fixed groups together retain the fixed file-count and complete raw-byte budgets")
    return manifest, groups, dict(schema="heptatorch.current-f32-small-reduce.failure-recovery.group-census.v1",
        exact_original_manifest=metadata["manifest.json"]["identity"],
        original_file_count=manifest["file_count"], original_file_bytes=manifest["file_bytes"],
        entire_disjoint_group_population=groups, all_group_files=len(population), all_group_bytes=selected_total, all_group_parts=selected_parts,
        selected_members_truncated=False, public_qualification="HOLD")

def window_complete_tar(path, manifest, selected, contract, output):
    rows, expected_names = manifest["files"], sorted(manifest["files"])
    need(set(selected) <= set(rows), "every full selected TAR member belongs to the original complete manifest")
    source = CompleteXZ(path, contract["known_zip_member_pins"]["evidence.tar.xz"],
        contract["limits"]["maximum_tar_bytes"], contract["limits"]["xz_decoder_memory_bytes"])
    seen, kept, total, last_end, custody = [], {}, 0, 0, None
    try:
        with tarfile.open(fileobj=source, mode="r|", bufsize=tarfile.RECORDSIZE) as archive:
            for member in archive:
                name = canonical_member(member.name)
                need(len(seen) < len(expected_names) and name == expected_names[len(seen)]
                     and member.offset == last_end and member.offset_data >= member.offset + 512
                     and member.offset_data % 512 == 0 and member.type == tarfile.REGTYPE
                     and member.sparse is None and not member.linkname and not archive.pax_headers
                     and set(member.pax_headers) <= {"mtime", "path"},
                     "every original ordinary TAR member, PAX header and physical extent in fixed producer order")
                row = rows[name]
                need(member.size == row["identity"]["bytes"] and member.mode == row["mode"],
                     "every whole original TAR declared length and original mode")
                extracted = archive.extractfile(member)
                need(extracted is not None, "one complete original ordinary TAR payload stream")
                destination = output / "selected" / name
                target = None
                chunks = [] if name == "stage/stage-custody.json" else None
                if name in selected:
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    need(destination.resolve() == destination and not destination.exists()
                         and not destination.is_symlink(), "fresh complete selected TAR destination")
                    target = destination.open("xb")
                count, sha = 0, hashlib.sha256()
                try:
                    with extracted:
                        while block := extracted.read(1 << 20):
                            count += len(block)
                            need(count <= member.size, "no original TAR payload byte beyond its exact extent")
                            sha.update(block)
                            if target is not None:
                                target.write(block)
                            if chunks is not None:
                                need(count <= contract["limits"]["maximum_selected_member_bytes"],
                                     "bounded whole original stage custody report")
                                chunks.append(block)
                finally:
                    if target is not None:
                        target.close()
                fact = dict(bytes=count, sha256=sha.hexdigest())
                need(fact == row["identity"], "every original payload SHA256 and length through full member EOF: " + name)
                if name in selected:
                    destination.chmod(row["mode"])
                    saved, physical = stream_stable(destination, fact)
                    need(saved["bytes"] == count and stat.S_IMODE(physical["st_mode"]) == row["mode"],
                         "entire selected original payload independently read back with its original mode")
                    kept[name] = dict(identity=fact, received_physical=physical,
                                      original_physical=row["physical"], original_mode=row["mode"])
                if chunks is not None:
                    custody = b"".join(chunks)
                    need(identity(custody) == fact, "whole original staging custody payload")
                need(archive.fileobj.tell() == member.offset_data + member.size,
                     "entire ordinary TAR payload ended at its declared physical offset")
                padding = archive.fileobj.read((-member.size) % 512)
                need(len(padding) == (-member.size) % 512 and not any(padding),
                     "complete original zero payload padding before the next header")
                total += count
                seen.append(name)
                last_end = member.offset_data + ((member.size + 511) // 512) * 512
        whole = source.finish(last_end)
        need(seen == expected_names and total == manifest["file_bytes"] and set(kept) == set(selected),
             "every complete original member, all original payload bytes and all selected files through EOF")
    finally:
        source.close()
    return dict(schema="heptatorch.current-f32-small-reduce.failure-recovery.whole-TAR-readback.v1",
        status="PASS_COMPLETE_FIXED_ORIGINAL_TAR_BYTES_ONLY", whole_TAR=whole,
        original_file_count=len(seen), original_regular_file_bytes=total,
        original_manifest_file_count=manifest["file_count"], all_original_payloads_whole_rehashed=True,
        all_original_names_modes_order_and_sizes_verified=True,
        complete_selected_files=kept, selected_file_count=len(kept),
        other_original_payloads_read_in_full_but_not_retained_in_current_output=True,
        original_live_paths_not_reopened_here=True, archived_code_executed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        original_qualifier_reexecuted=False, original_failure_reclassified=False,
        public_qualification="HOLD"), custody

PROOF_NAMES = (
    "complete-fixed-ZIP-readback.json", "complete-fixed-TAR-readback.json",
    "complete-original-stage-custody.json", "complete-fixed-group-census.json",
    "complete-official-custody.json", "source-admission/source-proof.json",
    "source-admission/original-source-gate/source-proof.json",
    "source-admission/actual-original-source-identities.json",
    "complete-report-structure.json", "complete-preparation-receipt.json",
)


def validate_full_report_syntax(contract, output, groups):
    expected = {
        "application/pure/report.json": ("heptatorch.current-f32-small-reduce.native-pure.v1", "PASS_ALL_ORIGINAL_NATIVE_BYTES_AND_EOF"),
        "application/reference/report.json": ("heptatorch.current-f32-small-reduce.reference.v1", "PASS_ALL_THIRTEEN_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORIES"),
        "application/native/report.json": ("heptatorch.current-f32-small-reduce.native.v1", "PASS_ALL_THIRTEEN_PAIRED_NATIVE_TRAJECTORIES"),
        "application/cold-binding/binding.json": (None, "PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING"),
        "application/qualification/report.json": ("heptatorch.current-f32-small-reduce.qualification.v1", "PASS_ACTUAL_BOUNDED_F32_5_TO_7_ORDER_AND_BOUNDARIES"),
        "application/report.json": ("heptatorch.current-f32-small-reduce.application.v1", "PASS_ACTUAL_13_CASE_BOUNDED_F32_NATIVE_AND_REFERENCE"),
    }
    records, qualification_canonical, embedded_canonical = {}, None, None
    for name, (schema, status) in expected.items():
        raw, physical = read_stable(output / "selected" / name, groups["reports"]["files"][name]["identity"])
        value = parse_json(raw)
        need(type(value) is dict and value["status"] == status, "whole original successful report conclusion")
        if schema is not None:
            need(value["schema"] == schema, "complete original report schema")
        extra = {}
        if name == "application/pure/report.json":
            need(value["public_frames"] == 232 and value["complete_owner_observations"] == 244
                 and value["original_refusals"] == 6 and len(value["trajectories"]) == 26
                 and value["native_executed_by_reader"] is False and value["Torch_executed_by_reader"] is False,
                 "original complete26 native trajectories and all232/244/6 evidence populations")
            extra = dict(trajectories=26, public_frames=232, owner_observations=244, original_refusals=6)
        elif name == "application/reference/report.json":
            need(len(value["trajectories"]) == 13 and value["Torch_executed"] is True
                 and value["native_executed"] is False and value["allow_unverified_local"] is False
                 and value["cpu_capability"] == value["c10_cpu_capability"] == "AVX2"
                 and value["actual_threads"] == 1 and value["actual_version"] == "2.15.0+cpu"
                 and value["actual_git_version"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
                 "all13 original pinned AVX2 reference trajectories")
            extra = dict(trajectories=13, actual_version=value["actual_version"], cpu_capability="AVX2")
        elif name == "application/qualification/report.json":
            need(value["runtime_qualified"] is False and value["full_pytorch_rewrite_complete"] is False
                 and value["native_executed_by_reader"] is False and value["Torch_executed_by_reader"] is False
                 and value["bounded_finite_reduction_qualified"] is True
                 and value["actual_native_executed"] is True and value["actual_Torch_executed"] is True
                 and value["qualification"] == "PASS_BOUNDED_FINITE_13_TRAJECTORIES_ONLY",
                 "complete original finite qualification and unchanged global boundary")
            qualification_canonical = identity(encoded(value).encode("ascii"))
            extra = dict(complete_comparison=value["complete_comparison"],
                         complete_reference_custody_identity=identity(encoded(value["complete_reference_custody"]).encode("ascii")),
                         canonical_entire_report=qualification_canonical)
        elif name == "application/report.json":
            need(value["native_executed"] is True and value["Torch_executed"] is True
                 and value["runtime_qualified"] is False and value["full_pytorch_rewrite_complete"] is False
                 and value["qualification"] == "PASS_BOUNDED_FINITE_13_TRAJECTORIES_ONLY",
                 "actual original application status remains bounded")
            embedded_canonical = identity(encoded(value["actual_qualification"]).encode("ascii"))
            extra = dict(embedded_complete_qualification_canonical=embedded_canonical)
        records[name] = dict(identity=identity(raw), physical=physical, schema=value["schema"], status=value["status"],
                             entire_JSON_parsed_with_duplicate_and_nonfinite_refusal=True,
                             complete_top_level_fields=sorted(value), checked_original_scope=extra)
        del value, raw
    need(qualification_canonical == embedded_canonical, "entire embedded qualification object equals its complete original report")
    return dict(schema="heptatorch.current3206.success-reports.complete-JSON-structure.v1",
        status="PASS_COMPLETE_ORIGINAL_JSON_SYNTAX_AND_FIXED_STATUS_BINDINGS",
        complete_reports=records, complete_original_qualification_embedded_unchanged=True,
        all_original_report_bytes_retained_for_window_transfer=True,
        original_qualifier_reexecuted=False, archived_code_executed=False, native_executed=False,
        Torch_executed=False, complete_original_predicate_reexecution_claimed=False,
        public_qualification="HOLD")


def pack_complete_windows(contract, output, handoff, groups, tar_readback):
    handoff.mkdir(parents=True, exist_ok=False)
    part_bound = contract["window_limits"]["maximum_part_raw_bytes"]
    part_directory = handoff / "parts"
    part_directory.mkdir()
    files, parts, window_groups, pending, pending_encoded, total = [], [], [], [], 0, 0
    for group in ("reports", "sources", "manifest"):
        spec = contract["groups"][group]
        for name in spec["members"]:
            row = groups[group]["files"][name]
            path = output / ("selected" if spec["kind"] == "tar" else "complete-members") / name
            expected_physical = (tar_readback["complete_selected_files"][name]["received_physical"]
                if spec["kind"] == "tar" else row["received_physical"])
            before = path.lstat()
            fields = tuple(expected_physical)
            need(expected_physical == {key: getattr(before, key) for key in fields}
                 and before.st_size == row["identity"]["bytes"] and stat.S_ISREG(before.st_mode)
                 and before.st_nlink == 1 and path.resolve(strict=True) == path,
                 "entire selected physical original unchanged before splitting")
            count = max(1, (before.st_size + part_bound - 1) // part_bound)
            first, offset, whole = len(parts), 0, hashlib.sha256()
            with path.open("rb") as stream:
                need(expected_physical == {key: getattr(os.fstat(stream.fileno()), key) for key in fields}, "same opened complete selected original")
                for index in range(count):
                    length = min(part_bound, before.st_size - offset)
                    raw = stream.read(length)
                    need(len(raw) == length, "every exact original byte in the next contiguous bounded part")
                    whole.update(raw)
                    number = len(parts)
                    relative = "parts/%06d.bin" % number
                    target = handoff / relative
                    with target.open("xb") as destination:
                        destination.write(raw)
                    target.chmod(0o400)
                    fact = identity(raw)
                    need(read_stable(target, fact)[0] == raw, "whole fresh immutable part independently reread")
                    member = "current3206-original-window/%06d" % number
                    chunks = H.binary_chunks(member, raw, "current3206-original-file-byte-window")
                    encoded_size = sum(len(chunk["encoded"]) for chunk in chunks)
                    need(len(raw) <= part_bound and encoded_size <= contract["window_limits"]["maximum_part_encoded_characters"],
                         "one complete bounded raw/zlib window")
                    if pending and pending_encoded + encoded_size > contract["window_limits"]["maximum_window_part_encoded_characters"]:
                        window_groups.append(dict(index=len(window_groups), parts=pending, encoded_characters=pending_encoded))
                        pending, pending_encoded = [], 0
                    need(encoded_size <= contract["window_limits"]["maximum_window_part_encoded_characters"], "whole part fits one bounded log group")
                    pending.append(number)
                    pending_encoded += encoded_size
                    parts.append(dict(index=number, file_index=len(files), part_index=index,
                        offset=offset, original_file_identity=row["identity"], identity=fact,
                        path=relative, stream_member=member, stream_role="current3206-original-file-byte-window",
                        chunks=len(chunks), encoded_characters=encoded_size))
                    offset += len(raw)
                    total += len(raw)
                need(not stream.read(1) and expected_physical ==
                     {key: getattr(os.fstat(stream.fileno()), key) for key in fields}, "whole original physical file through exact EOF")
            need(offset == row["identity"]["bytes"] and dict(bytes=offset, sha256=whole.hexdigest()) == row["identity"]
                 and expected_physical == {key: getattr(path.lstat(), key) for key in fields},
                 "all parts cover the complete original file once and preserve its full SHA256")
            files.append(dict(index=len(files), original_archive=spec["kind"], original_path=name,
                original_group=group, identity=row["identity"], original_group_record=row,
                received_physical=expected_physical, first_part=first, part_count=count))
    if pending:
        window_groups.append(dict(index=len(window_groups), parts=pending, encoded_characters=pending_encoded))
    need(len(files) == 53 and len(parts) <= contract["limits"]["maximum_selected_files"]
         and total == sum(value["file_bytes"] for value in groups.values())
         and total <= contract["limits"]["maximum_all_group_raw_bytes"]
         and 1 <= len(window_groups) <= contract["window_limits"]["maximum_windows"],
         "entire fixed original population and all windows within the original whole raw budget")
    need([i for group in window_groups for i in group["parts"]] == list(range(len(parts))),
         "each complete original part assigned exactly once in global order")
    return dict(files=files, parts=parts, groups=window_groups, complete_original_bytes=total)


def finish_handoff(contract, output, handoff, split, proof, tar_readback):
    custody = dict(schema="heptatorch.current3206.success-reports.complete-preparation.v1",
        status="PASS_COMPLETE_ORIGINAL_CURRENT3206_CONTAINER_AND_WINDOW_PREPARATION",
        original_run=contract["run_id"], original_job=contract["job_id"], original_head=contract["run_head"],
        original_artifact=contract["artifact_id"], original_ZIP=contract["zip"],
        original_manifest=contract["known_zip_member_pins"]["manifest.json"],
        complete_original_TAR=tar_readback["whole_TAR"],
        original_file_count=60671, original_regular_file_bytes=3594754041,
        complete_selected_files=53, complete_selected_original_bytes=split["complete_original_bytes"],
        complete_part_count=len(split["parts"]), complete_window_count=len(split["groups"]),
        all_selected_logical_files_whole_hashed_before_and_after_splitting=True,
        no_original_byte_projected_omitted_reordered_or_rewritten=True,
        original_container_downloads=1, original_XZ_TAR_complete_scans=1,
        subsequent_windows_download_only_the_smaller_handoff=True,
        source_proof=identity(read_stable(output / "source-admission/source-proof.json")[0]),
        native_executed=False, Torch_executed=False, original_qualifier_reexecuted=False,
        original_failure_reclassified=False, public_qualification="HOLD")
    save(output / "complete-preparation-receipt.json", custody)
    proofs, members = {}, {row["path"]: row["identity"] for row in split["parts"]}
    for number, name in enumerate(PROOF_NAMES):
        raw, physical = read_stable(output / name)
        need(len(raw) <= contract["window_limits"]["maximum_proof_bytes"], "whole complete preparation proof within original proof bound")
        relative = "proofs/%02d.json" % number
        destination = handoff / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(raw)
        destination.chmod(0o400)
        need(read_stable(destination)[0] == raw, "whole original preparation proof independently copied")
        members[relative] = identity(raw)
        proofs[name] = dict(path=relative, identity=identity(raw), original_received_physical=physical)
    index = dict(schema="heptatorch.current3206.success-reports.complete-window-index.v1",
        status="COMPLETE_ALL_ORIGINAL_CURRENT3206_FILE_WINDOWS",
        source_contract=CONTRACT_ID, fixed_original_run=contract["run_id"], fixed_original_job=contract["job_id"],
        fixed_original_head=contract["run_head"], fixed_original_artifact=contract["artifact_id"],
        fixed_original_ZIP=contract["zip"], fixed_original_manifest=contract["known_zip_member_pins"]["manifest.json"],
        whole_original_TAR=tar_readback["whole_TAR"]["identity"],
        complete_original_files=split["files"], complete_original_bytes=split["complete_original_bytes"],
        complete_parts=split["parts"], windows=split["groups"], complete_transport_proofs=proofs,
        handoff_members=members, handoff_member_count=len(members) + 1,
        all_file_ranges_cover_exact_original_EOF=True, all_whole_original_file_SHA256_recomputed=True,
        no_original_data_parsed_projected_or_rewritten_in_transfer=True,
        archived_code_executed=False, native_executed=False, Torch_executed=False,
        original_qualifier_reexecuted=False, public_qualification="HOLD")
    index_raw = (json.dumps(index, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    need(len(index_raw) <= contract["window_limits"]["maximum_proof_bytes"]
         and len(members) + 1 <= contract["window_limits"]["maximum_handoff_members"]
         and sum(row["bytes"] for row in members.values()) + len(index_raw)
             <= contract["window_limits"]["maximum_handoff_raw_bytes"],
         "entire bounded handoff, all members and complete index")
    with (handoff / "index.json").open("xb") as stream:
        stream.write(index_raw)
    (handoff / "index.json").chmod(0o400)
    index_identity = identity(index_raw)
    need(read_stable(handoff / "index.json", index_identity)[0] == index_raw, "whole immutable window index")
    actual = {}
    for path in sorted(handoff.rglob("*")):
        if path.is_dir():
            need(path.resolve(strict=True) == path, "ordinary handoff directory")
            continue
        fact, physical = stream_stable(path)
        actual[path.relative_to(handoff).as_posix()] = fact
    need(actual == dict(members, **{"index.json": index_identity}), "all actual handoff files exactly once")
    streams = [("current3206-preparation/index.json", index_raw, "current3206-complete-window-index")]
    for name, row in proofs.items():
        streams.append(("current3206-preparation/" + name, read_stable(handoff / row["path"], row["identity"])[0],
                        "current3206-whole-preparation-proof"))
    encoded_streams = [H.binary_chunks(name, raw, role) for name, raw, role in streams]
    encoded_total = sum(len(row["encoded"]) for rows in encoded_streams for row in rows)
    need(encoded_total <= contract["window_limits"]["maximum_window_encoded_characters"],
         "all complete preparation proofs fit the unchanged smaller log window before any emission")
    for rows in encoded_streams:
        for row in rows:
            print(encoded(row), flush=True)
    result = dict(status="COMPLETE_CURRENT3206_WINDOW_PREPARATION", index_identity=index_identity,
        windows=[row["index"] for row in split["groups"]], window_count=len(split["groups"]),
        part_count=len(split["parts"]), original_files=53, original_bytes=split["complete_original_bytes"],
        complete_handoff_members=len(actual), handoff_raw_bytes=sum(v["bytes"] for v in actual.values()),
        complete_preparation_streams=len(streams), encoded_characters=encoded_total,
        original_container_downloads=1, original_TAR_complete_scans=1, native_executed=False, Torch_executed=False,
        public_qualification="HOLD")
    print(encoded(result), flush=True)
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as stream:
        stream.write("windows=" + encoded(result["windows"]) + "\n")
        stream.write("index_sha256=" + index_identity["sha256"] + "\n")
        stream.write("index_bytes=" + str(index_identity["bytes"]) + "\n")
    return result


def prepare(contract, output, handoff):
    token = os.environ.pop("GITHUB_TOKEN")
    zip_path = output.parent / (output.name + ".original.zip")
    need(not zip_path.exists() and not zip_path.is_symlink(), "fresh original immutable ZIP download")
    try:
        before = success_official(H, contract, token, output, "official-before")
        save(output / "whole-original-ZIP-download.json", H.download(contract, token, zip_path))
        raw, original_physical = read_stable(zip_path, contract["zip"])
        zip_readback = P.whole_zip(raw, contract["zip_members"], contract["known_zip_member_pins"], contract["zip"]["bytes"], output)
        save(output / "complete-fixed-ZIP-readback.json", zip_readback)
        del raw
        manifest, groups, census = window_metadata_and_selection(contract, output / "complete-members")
        save(output / "complete-fixed-group-census.json", census)
        selected = [name for spec in contract["groups"].values() if spec["kind"] == "tar" for name in spec["members"]]
        need(len(selected) == len(set(selected)) == 50, "all14 reports and36 original source files")
        xz_path = output / "complete-members/evidence.tar.xz"
        tar_readback, stage_raw = window_complete_tar(xz_path, manifest, selected, contract, output)
        save(output / "complete-fixed-TAR-readback.json", tar_readback)
        stage_proof = P.staged_source_custody(stage_raw, manifest, contract)
        save(output / "complete-original-stage-custody.json", stage_proof)
        after = success_official(H, contract, token, output, "official-after")
        need(encoded(before) == encoded(after), "all entire official native records unchanged through full receipt")
        save(output / "complete-official-custody.json", dict(status="PASS_COMPLETE_ORIGINAL_OFFICIAL_METADATA_BEFORE_AND_AFTER",
            before=before, after=after, every_original_record_unchanged=True, original_failure_reclassified=False))
        final_zip, final_physical = stream_stable(zip_path, contract["zip"])
        need(final_physical == original_physical, "whole original ZIP physically unchanged through final streamed EOF")
    finally:
        del token
    structure = validate_full_report_syntax(contract, output, groups)
    save(output / "complete-report-structure.json", structure)
    split = pack_complete_windows(contract, output, handoff, groups, tar_readback)
    result = finish_handoff(contract, output, handoff, split, structure, tar_readback)
    zip_path.unlink()
    xz_path.unlink()
    return result


def handoff_artifact(contract, token, output, artifact_id, artifact_sha256, artifact_bytes, label):
    need(type(artifact_id) is int and artifact_id > 0
         and type(artifact_bytes) is int and 0 < artifact_bytes <= contract["limits"]["maximum_original_zip_bytes"]
         and re.fullmatch(r"[0-9a-f]{64}", artifact_sha256) is not None,
         "one complete finalized handoff artifact identity")
    value = H.api_json(contract, "/actions/artifacts/" + str(artifact_id), token, output / (label + ".json"))
    run, attempt, head = int(os.environ["GITHUB_RUN_ID"]), int(os.environ["GITHUB_RUN_ATTEMPT"]), os.environ["GITHUB_SHA"]
    name = "current3206-complete-report-windows-%d-%d" % (run, attempt)
    need(value["id"] == artifact_id and value["size_in_bytes"] == artifact_bytes
         and value["digest"] == "sha256:" + artifact_sha256
         and value["name"] in (name, name + "-retry") and value["expired"] is False
         and value["workflow_run"]["id"] == run and value["workflow_run"]["head_sha"] == head
         and value["workflow_run"]["head_branch"] == "hia/continuation-20261215",
         "exact same-run, same-head finalized smaller handoff artifact")
    return value


def validate_window_index(contract, value):
    need(value["schema"] == "heptatorch.current3206.success-reports.complete-window-index.v1"
         and value["status"] == "COMPLETE_ALL_ORIGINAL_CURRENT3206_FILE_WINDOWS"
         and value["source_contract"] == CONTRACT_ID
         and value["fixed_original_run"] == contract["run_id"] and value["fixed_original_job"] == contract["job_id"]
         and value["fixed_original_head"] == contract["run_head"] and value["fixed_original_artifact"] == contract["artifact_id"]
         and value["fixed_original_ZIP"] == contract["zip"]
         and value["fixed_original_manifest"] == contract["known_zip_member_pins"]["manifest.json"],
         "complete window index bound to the immutable actual native archive")
    files, parts, groups = value["complete_original_files"], value["complete_parts"], value["windows"]
    wanted = [(spec["kind"], name, group) for group in ("reports", "sources", "manifest")
              for spec in (contract["groups"][group],) for name in spec["members"]]
    need(len(files) == len(wanted) == 53 and len(parts) <= 384
         and 1 <= len(groups) <= contract["window_limits"]["maximum_windows"],
         "complete fixed logical population and bounded windows")
    cursor, total = 0, 0
    for number, (row, roles) in enumerate(zip(files, wanted)):
        need(row["index"] == number and (row["original_archive"], row["original_path"], row["original_group"]) == roles
             and row["first_part"] == cursor and row["identity"] == row["original_group_record"]["identity"],
             "one exact ordered original file")
        extent = row["identity"]["bytes"]
        count = max(1, (extent + 1048575) // 1048576)
        need(type(extent) is int and extent >= 0 and row["part_count"] == count
             and cursor + count <= len(parts), "all bounded parts cover the exact logical extent")
        offset = 0
        for index in range(count):
            part = parts[cursor]
            length = min(1048576, extent - offset)
            need(part["index"] == cursor and part["file_index"] == number and part["part_index"] == index
                 and part["offset"] == offset and part["identity"]["bytes"] == length
                 and part["original_file_identity"] == row["identity"]
                 and part["path"] == "parts/%06d.bin" % cursor
                 and part["stream_member"] == "current3206-original-window/%06d" % cursor
                 and part["stream_role"] == "current3206-original-file-byte-window"
                 and type(part["encoded_characters"]) is int and 0 < part["encoded_characters"] <= 1400000,
                 "every exact contiguous original part once, without gaps or overlaps")
            need(value["handoff_members"][part["path"]] == part["identity"], "whole original part handoff pin")
            offset += length
            cursor += 1
        need(offset == extent, "exact logical EOF")
        total += extent
    need(cursor == len(parts) and total == value["complete_original_bytes"]
         and total <= contract["limits"]["maximum_all_group_raw_bytes"], "entire original selected byte population")
    flat = []
    for number, row in enumerate(groups):
        need(row["index"] == number and row["parts"] and all(type(v) is int for v in row["parts"]), "one complete window sequence")
        flat.extend(row["parts"])
        count = sum(parts[i]["encoded_characters"] for i in row["parts"])
        need(row["encoded_characters"] == count <= 3145728, "entire smaller window encoded budget")
    need(flat == list(range(len(parts))) and set(value["complete_transport_proofs"]) == set(PROOF_NAMES),
         "every original part and full preparation proof assigned exactly once")
    expected_members = {row["path"]: row["identity"] for row in parts}
    for number, name in enumerate(PROOF_NAMES):
        row = value["complete_transport_proofs"][name]
        need(row["path"] == "proofs/%02d.json" % number and row["identity"]["bytes"] <= 1048576,
             "exact whole preparation proof role")
        expected_members[row["path"]] = row["identity"]
    need(expected_members == value["handoff_members"]
         and value["handoff_member_count"] == len(expected_members) + 1 <= 384,
         "every complete handoff member without hidden payloads")
    return expected_members


def receive_window(contract, output, handoff_id, handoff_sha256, handoff_bytes, index_identity, group_index):
    token = os.environ.pop("GITHUB_TOKEN")
    zip_path = output.parent / (output.name + ".handoff.zip")
    need(not zip_path.exists() and not zip_path.is_symlink(), "fresh bounded handoff ZIP path")
    try:
        before = handoff_artifact(contract, token, output, handoff_id, handoff_sha256, handoff_bytes, "handoff-before")
        source_contract = dict(repository=contract["repository"], artifact_id=handoff_id,
                               zip=dict(bytes=handoff_bytes, sha256=handoff_sha256))
        save(output / "complete-handoff-download.json", H.download(source_contract, token, zip_path))
        raw, zip_physical = read_stable(zip_path, source_contract["zip"])
        with zipfile.ZipFile(io.BytesIO(raw), "r") as reader:
            index_infos = [row for row in reader.infolist() if row.filename == "index.json"]
            need(len(index_infos) == 1 and index_infos[0].file_size == index_identity["bytes"] <= 1048576
                 and index_infos[0].orig_filename == "index.json" and not index_infos[0].is_dir(),
                 "one bounded full index before complete physical ZIP validation")
            index_raw = reader.read(index_infos[0])
        need(identity(index_raw) == index_identity, "whole same-preparation immutable index")
        index = parse_json(index_raw)
        member_pins = validate_window_index(contract, index)
        member_pins = dict(member_pins, **{"index.json": index_identity})
        need(sum(row["bytes"] for row in member_pins.values()) <= contract["window_limits"]["maximum_handoff_raw_bytes"],
             "whole handoff raw population within original192MiB")
        zip_proof = P.whole_zip(raw, list(member_pins), member_pins, 1048576, output)
        save(output / "complete-handoff-ZIP-readback.json", zip_proof)
        del raw
        need(type(group_index) is int and 0 <= group_index < len(index["windows"]), "one exact emitted window")
        chosen = index["windows"][group_index]
        preparation = parse_json(read_stable(output / "complete-members" /
            index["complete_transport_proofs"]["complete-preparation-receipt.json"]["path"])[0])
        need(preparation["status"] == "PASS_COMPLETE_ORIGINAL_CURRENT3206_CONTAINER_AND_WINDOW_PREPARATION"
             and preparation["original_run"] == contract["run_id"]
             and preparation["original_job"] == contract["job_id"]
             and preparation["original_artifact"] == contract["artifact_id"]
             and preparation["original_ZIP"] == contract["zip"]
             and preparation["complete_original_TAR"]["identity"] == index["whole_original_TAR"]
             and preparation["complete_part_count"] == len(index["complete_parts"])
             and preparation["complete_window_count"] == len(index["windows"])
             and preparation["original_container_downloads"] == preparation["original_XZ_TAR_complete_scans"] == 1,
             "entire preparation receipt tied to all complete logical files and same archive")
        after = handoff_artifact(contract, token, output, handoff_id, handoff_sha256, handoff_bytes, "handoff-after")
        need(encoded(before) == encoded(after), "entire official handoff artifact metadata stable")
        final_identity, final_physical = stream_stable(zip_path, source_contract["zip"])
        need(final_physical == zip_physical, "whole exact handoff remains physically unchanged through EOF")
        save(output / "complete-handoff-official-custody.json", dict(status="PASS_COMPLETE_SAME_RUN_HANDOFF_CUSTODY",
            before=before, after=after, every_original_record_unchanged=True,
            complete_index=index_identity, original_container_downloaded_by_window=False))
    finally:
        del token
    streams = [("current3206-window/index.json", index_raw, "current3206-complete-window-index")]
    for number in chosen["parts"]:
        row = index["complete_parts"][number]
        part_raw, physical = read_stable(output / "complete-members" / row["path"], row["identity"])
        chunks = H.binary_chunks(row["stream_member"], part_raw, row["stream_role"])
        need(len(chunks) == row["chunks"] and sum(len(x["encoded"]) for x in chunks) == row["encoded_characters"],
             "exact complete prepared codec population")
        streams.append((row["stream_member"], part_raw, row["stream_role"]))
    current_proof_names = ("complete-handoff-ZIP-readback.json", "complete-handoff-official-custody.json", "source-admission/source-proof.json")
    current_proofs = {}
    for name in current_proof_names:
        proof_raw, physical = read_stable(output / name)
        need(len(proof_raw) <= 1048576, "one entire bounded window proof")
        member = "current3206-window/" + name
        current_proofs[name] = dict(identity=identity(proof_raw), stream_member=member,
                                   stream_role="current3206-whole-window-proof")
        streams.append((member, proof_raw, "current3206-whole-window-proof"))
    inventory = dict(schema="heptatorch.current3206.success-reports.window-inventory.v1",
        status="COMPLETE_ORIGINAL_CURRENT3206_FILE_WINDOW", group_index=group_index,
        fixed_original_run=contract["run_id"], fixed_original_job=contract["job_id"], fixed_original_head=contract["run_head"],
        fixed_original_artifact=contract["artifact_id"], fixed_original_ZIP=contract["zip"],
        complete_index=index_identity, complete_handoff=source_contract["zip"], handoff_artifact_id=handoff_id,
        complete_part_indexes=chosen["parts"], complete_parts=[index["complete_parts"][i] for i in chosen["parts"]],
        complete_transport_proofs=current_proofs, original_container_downloaded_by_window=False,
        original_qualifier_reexecuted=False, native_executed=False, Torch_executed=False, public_qualification="HOLD")
    save(output / "complete-window-inventory.json", inventory)
    streams.append(("current3206-window/complete-window-inventory.json",
                    read_stable(output / "complete-window-inventory.json")[0], "current3206-whole-window-proof"))
    retained = output / "window-payloads"
    retained.mkdir()
    wanted = [("index.json", output / "complete-members/index.json")]
    wanted += [(row["path"], output / "complete-members" / row["path"])
               for row in (index["complete_parts"][i] for i in chosen["parts"])]
    wanted += [(name, output / name) for name in current_proof_names]
    wanted.append(("complete-window-inventory.json", output / "complete-window-inventory.json"))
    for name, path in wanted:
        payload, physical = read_stable(path)
        destination = retained / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(payload)
        destination.chmod(0o400)
        need(read_stable(destination)[0] == payload, "whole window payload and proof independently retained")
    encoded_streams = [H.binary_chunks(name, raw, role) for name, raw, role in streams]
    total = sum(len(row["encoded"]) for rows in encoded_streams for row in rows)
    need(len({name for name, raw, role in streams}) == len(streams)
         and total <= contract["window_limits"]["maximum_window_encoded_characters"] <= 16777216,
         "entire window and all proofs fit before emitting any binary chunks")
    for rows in encoded_streams:
        for row in rows:
            print(encoded(row), flush=True)
    result = dict(status="PASS_COMPLETE_CURRENT3206_REPORT_WINDOW_ONLY", group_index=group_index,
        complete_index=index_identity, complete_parts=len(chosen["parts"]),
        complete_streams=len(streams), complete_encoded_characters=total,
        original_container_downloaded_by_window=False, handoff_artifact_id=handoff_id,
        all_original_window_bytes_transferred=True, native_executed=False, Torch_executed=False,
        all_windows_complete_inferred=False, public_qualification="HOLD")
    save(output / "current-window-execution.json", result)
    print(encoded(result), flush=True)
    zip_path.unlink()
    return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12), "isolated unoptimized CPython3.12 -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("check", "prepare", "window"), required=True)
    parser.add_argument("--legacy", type=Path, required=True)
    parser.add_argument("--actual", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--handoff", type=Path)
    parser.add_argument("--handoff-id", type=int)
    parser.add_argument("--handoff-sha256")
    parser.add_argument("--handoff-bytes", type=int)
    parser.add_argument("--index-sha256")
    parser.add_argument("--index-bytes", type=int)
    parser.add_argument("--window-index", type=int)
    args = parser.parse_args()
    temporary = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and output.is_relative_to(temporary)
         and not output.exists() and not output.is_symlink(), "one fresh bounded read-only output")
    output.mkdir(parents=True, exist_ok=False)
    execution = dict(schema="heptatorch.current3206.success-reports.read-only-execution.v1",
        status="FAIL_CURRENT3206_BOUNDED_REPORT_RECEIPT", phase=args.phase,
        current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
        native_executed=False, Torch_executed=False, archived_code_executed=False,
        original_qualifier_reexecuted=False, original_failure_reclassified=False, public_qualification="HOLD")
    failed = False
    try:
        contract, states, proof = source_admission(output / "source-admission",
            args.legacy.absolute(), args.actual.absolute(), args.baseline.absolute())
        if args.phase == "check":
            execution["status"] = "PASS_COMPLETE_CURRENT3206_READ_ONLY_WINDOW_SOURCES_ONLY"
        elif args.phase == "prepare":
            need(args.handoff is not None, "explicit fresh separate handoff destination")
            handoff = args.handoff.absolute()
            need(handoff.resolve() == handoff and handoff.is_relative_to(temporary)
                 and not handoff.exists() and not handoff.is_symlink()
                 and not handoff.is_relative_to(output) and not output.is_relative_to(handoff),
                 "separate immutable complete handoff")
            execution["complete_preparation"] = prepare(contract, output, handoff)
            execution["status"] = "PASS_COMPLETE_CURRENT3206_WINDOW_PREPARATION_ONLY"
        else:
            need(type(args.index_bytes) is int and 0 < args.index_bytes <= 1048576
                 and type(args.index_sha256) is str and re.fullmatch(r"[0-9a-f]{64}", args.index_sha256),
                 "whole same-preparation index identity")
            execution["complete_window"] = receive_window(contract, output,
                args.handoff_id, args.handoff_sha256, args.handoff_bytes,
                dict(bytes=args.index_bytes, sha256=args.index_sha256), args.window_index)
            execution["status"] = "PASS_COMPLETE_CURRENT3206_REPORT_WINDOW_ONLY"
        for name, row in states.items():
            raw, physical = read_stable(Path(name), row["identity"])
            need(physical == row["physical"], "every pinned source remains unchanged through the complete phase")
        print(encoded(execution), flush=True)
    except BaseException as error:
        failed = True
        execution["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        raise
    finally:
        try:
            save(output / "current-read-only-execution.json", execution)
        except BaseException:
            if not failed:
                raise
            traceback.print_exc(file=sys.stderr)


if __name__ == "__main__":
    main()
