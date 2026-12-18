#!/usr/bin/env python3
"""Receive the complete original17 application failure reports without reexecuting computation."""
import argparse
import ast
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import tarfile
import traceback
import types
import zipfile

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]
CONTRACT_ID = {"bytes":68882,"sha256":"184b2cf0d165d37508c22ff5669a50b92d98c8b1c0c60406f8afc30edc74d8b7"}
P = H = CompleteXZ = None


def need(ok, reason):
    if not ok:
        raise AssertionError("fixed native17 read-only receipt: " + reason)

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
    need(contract["schema"] == "heptatorch.native17.actual-failure-reports.bounded-proof-parts-contract.v2"
         and contract["current_namespace"] == HERE.relative_to(ROOT).as_posix()
         and contract["run_id"] == 50291728808 and contract["job_id"] == 155123282862
         and contract["run_head"] == "116cd58bf11ff56512368cf1eb927b4e76f5fb91"
         and contract["artifact_id"] == 17234665546
         and contract["zip"] == dict(bytes=692278409, sha256="46fdbb2fa811ed04c0efa85798f0b6a6b6395ec72f0326baaa679ccdc55ff807")
         and contract["original_member_count"] == 59860 and contract["original_regular_file_bytes"] == 3040924563,
         "one exact immutable completed original application failure artifact")
    need(contract["limits"] == dict(read_only_job_minutes=30, maximum_original_zip_bytes=2147483648,
         maximum_tar_bytes=8589934592, maximum_selected_files=384,
         maximum_selected_member_bytes=67108864, maximum_all_group_raw_bytes=201326592,
         maximum_group_encoded_characters=16777216, xz_decoder_memory_bytes=1073741824),
         "every original complete container and read-only budget unchanged")
    need(contract["window_limits"] == dict(maximum_part_raw_bytes=1048576,
         maximum_part_encoded_characters=1400000, maximum_proof_bytes=1048576,
         maximum_window_encoded_characters=4194304, maximum_window_part_encoded_characters=3145728,
         maximum_windows=16, maximum_parallel_windows=3,
         maximum_handoff_raw_bytes=201326592, maximum_handoff_members=384),
         "every smaller complete window and total bound unchanged")
    ledger_raw, ledger_physical = read_stable(HERE / "source-ledger.json")
    ledger = parse_json(ledger_raw)
    need(ledger["contract"] == CONTRACT_ID and ledger["legacy_inputs"] == contract["legacy_source_pins"],
         "entire current source ledger and fixed original dependencies")
    need(set(ledger["own_files"]) == {contract["current_namespace"] + "/" + name for name in
         ("receive.py", "source-contract.json", "actual-failure.json", "README.md", "original-window-receiver.py")},
         "all five complete current source inputs")
    roots = ((ROOT, ledger["own_files"], "current"), (legacy, contract["legacy_source_pins"], "legacy"),
             (actual, contract["actual_source_pins"], "actual"), (baseline, contract["baseline_source_pins"], "baseline"))
    states, actual_states, all_raw = {}, {}, {}
    for root, pins, role in roots:
        need(root.is_absolute() and root.resolve(strict=True) == root, "fixed independent source checkout")
        for relative, wanted in sorted(pins.items()):
            canonical_member(relative)
            raw, physical = read_stable(root / relative, wanted)
            key = str(root / relative)
            need(key not in states, "each complete physical source once")
            states[key] = dict(identity=identity(raw), physical=physical, role=role, relative=relative)
            all_raw[(role, relative)] = raw
            target = output / "complete-sources" / role / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(raw)
            need(read_stable(target)[0] == raw, "every complete source independently retained")
            if relative.endswith(".py"):
                compile(raw, str(root / relative), "exec", dont_inherit=True, optimize=0)
            if role in ("actual", "baseline"):
                actual_states[role + "/" + relative] = states[key]
    need(len(contract["legacy_source_pins"]) == 8 and len(contract["actual_source_pins"]) == 23
         and len(contract["baseline_source_pins"]) == 17 and len(contract["whole_original_stage_inputs"]) == 39
         and len(contract["groups"]["sources"]["members"]) == 40 and contract["groups"]["manifest"]["members"] ==
             ["manifest.json", "checksums.json", "readback.json"],
         "all fixed original source roles and complete archive metadata")
    original_path = "tools/current_f32_small_reduce_failure_recovery_v1/receive.py"
    P = load_fixed(legacy / original_path, contract["legacy_source_pins"][original_path], "native17_fixed_original_container_reader")
    CompleteXZ = P.CompleteXZ
    old_contract, H, old_states, old_proof = P.source_proof(output / "original-source-gate")
    need(old_proof["status"] == "PASS_COMPLETE_OWNER69_READ_ONLY_RECEIVER_SOURCES_ONLY"
         and old_proof["original_predicates_changed"] is False and old_proof["archived_code_executed"] is False
         and old_proof["native_executed"] is False and old_proof["Torch_executed"] is False,
         "entire original source gate and original ZIP/XZ/TAR controls executed without archive computation")
    own_raw = all_raw[("current", contract["current_namespace"] + "/receive.py")]
    parent_raw = all_raw[("current", contract["current_namespace"] + "/original-window-receiver.py")]
    need(identity(parent_raw) == contract["original_window_receiver"]["identity"], "entire fixed parent window producer")
    derivation = P.whole_derivation(ledger["complete_source_derivation"], parent_raw, own_raw)
    own_defs, parent_defs = definitions(own_raw), definitions(parent_raw)
    for name, pin in ledger["unchanged_bootstrap_functions"].items():
        need(own_defs[name] == parent_defs[name] and identity(own_defs[name]) == pin, "whole unchanged bootstrap " + name)
    P.whole_derivation(ledger["stage_custody_derivation"],
        P.definitions(all_raw[("legacy", original_path)])["staged_source_custody"], own_defs["staged_source_custody"])
    capsule_raw = all_raw[("current", contract["current_namespace"] + "/actual-failure.json")]
    need(identity(capsule_raw) == contract["actual_failure_capsule"]["identity"], "entire actual final capture")
    capsule = parse_json(capsule_raw)
    need(capsule["run_id"] == contract["run_id"] and capsule["job_id"] == contract["job_id"]
         and capsule["run_head"] == contract["run_head"]
         and parse_json(capsule["complete_official_run_json"].encode("utf-8")) == contract["expected_run_metadata"]
         and parse_json(capsule["complete_official_jobs_json"].encode("utf-8"))["jobs"] == contract["expected_jobs"]
         and parse_json(capsule["complete_official_artifacts_json"].encode("utf-8"))["artifacts"] == contract["expected_artifacts_metadata"]
         and capsule["complete_application_archive_readback"] == contract["complete_actual_original_archive_readback"],
         "all full original terminal records and original whole archive receipt")
    prefix = "tests/rankn_double_matmul17_native3394_v1/"
    actual_contract = parse_json(all_raw[("actual", prefix + "contract.json")])
    need(actual_contract == contract["complete_original_application_contract"]
         and actual_contract["candidate_native"] is None and actual_contract["actual_native_run"] is None
         and actual_contract["actual_reference_run"] is None,
         "whole original application contract retains its original future unset fields")
    stage = {"staged-repository/" + p: v for p, v in actual_contract["original_stage_inputs"].items()}
    for name, pin in actual_contract["local_inputs"].items():
        stage["staged-repository/" + prefix + name] = pin
    stage["staged-repository/" + prefix + "contract.json"] = identity(all_raw[("actual", prefix + "contract.json")])
    common = "tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"
    stage["staged-repository/" + common] = contract["actual_source_pins"][common]
    need(stage == contract["whole_original_stage_inputs"], "all39 complete staged original source identities")
    fixtures = parse_json(all_raw[("actual", prefix + "fixtures.json")])
    need(identity(all_raw[("actual", prefix + "fixtures.json")]) == contract["original_fixture_identity"]
         and len(fixtures["cases"]) == 17 and [x["recipe"]["name"] for x in fixtures["cases"]] == contract["original_recipe_names"]
         and fixtures["cases"][15]["recipe"]["forward_refusal"] == dict(name="third", error=7),
         "every original recipe and the unchanged third-layer expected7")
    workflow_raw, workflow_physical = read_stable(ROOT / contract["current_workflow"])
    workflow = parse_json(workflow_raw)
    need(workflow["permissions"] == {"contents": "read", "actions": "read"}
         and set(workflow["jobs"]) == {"prepare", "windows"}
         and workflow["jobs"]["prepare"]["timeout-minutes"] == workflow["jobs"]["windows"]["timeout-minutes"] == 30
         and len(workflow["jobs"]["prepare"]["steps"]) == 10 and len(workflow["jobs"]["windows"]["steps"]) == 7
         and workflow["jobs"]["windows"]["strategy"]["fail-fast"] is False
         and workflow["jobs"]["windows"]["strategy"]["max-parallel"] == 3,
         "only bounded read-only original archive preparation and smaller handoff windows")
    states[str(HERE / "source-ledger.json")] = dict(identity=identity(ledger_raw), physical=ledger_physical, role="current", relative=contract["current_namespace"] + "/source-ledger.json")
    states[str(ROOT / contract["current_workflow"])] = dict(identity=identity(workflow_raw), physical=workflow_physical, role="current", relative=contract["current_workflow"])
    for key, row in states.items():
        raw, physical = read_stable(Path(key), row["identity"])
        need(physical == row["physical"], "every bound full source unchanged across all admission checks")
    save(output / "actual-original-source-identities.json", actual_states)
    save(output / "complete-source-identities.json", states)
    proof = dict(schema="heptatorch.native17.actual-failure-reports.source-proof.v1",
        status="PASS_COMPLETE_NATIVE17_READ_ONLY_WINDOW_SOURCES_ONLY",
        source_contract=CONTRACT_ID, source_ledger=identity(ledger_raw), current_receiver=identity(own_raw),
        complete_source_identities=states, complete_actual_stage_identities=stage,
        original_source_proof=identity(read_stable(output / "original-source-gate/source-proof.json")[0]),
        entire_original_source_gate_and_controls_executed=True, original_container_helpers_imported_unchanged=True,
        whole_source_forward_and_both_inverses=derivation, complete_original_fixture_identity=contract["original_fixture_identity"],
        all_original17_recipes_and_expected_errors_unchanged=True, any_original_artifact_received_by_source_checks=False,
        archived_code_executed=False, compiler_executed=False, native_executed=False, Torch_executed=False,
        original_qualifier_reexecuted=False, original_failure_reclassified=False, public_qualification="HOLD")
    save(output / "source-proof.json", proof)
    return contract, states, proof


def failure_official(helper, contract, token, output, label):
    prefix = "/actions/runs/" + str(contract["run_id"])
    run = helper.api_json(contract, prefix, token, output / (label + "-run.json"))
    need(encoded(run) == encoded(contract["expected_run_metadata"])
         and run["run_attempt"] == contract["run_attempt"] == 1
         and run["head_sha"] == contract["run_head"]
         and run["path"] == contract["workflow_path"]
         and run["status"] == "completed" and run["conclusion"] == "failure",
         "the entire fixed actual original failed run remains unchanged")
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
         "the one exact whole fixed original application failure archive")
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
    for group, declared in sorted(contract["groups"].items()):
        spec = dict(declared)
        if group == "reports":
            spec["members"] = report_names(contract, manifest["files"])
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
                chunks = [] if name == "staged-repository/stage-custody.json" else None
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

def staged_source_custody(raw, manifest, contract):
    need(type(raw) is bytes, "the entire original staging report was read from the actual TAR")
    stage = parse_json(raw)
    need(set(stage) == {"schema", "status", "baseline_commit", "files", "original_inputs_unchanged",
                        "native_executed", "Torch_executed"}
         and stage["schema"] == "heptatorch.current-f32-small-reduce.stage.v1"
         and stage["status"] == "PASS_EXACT_INDEPENDENT_STAGE"
         and stage["baseline_commit"] == contract["complete_original_application_contract"]["baseline_commit"]
         and stage["original_inputs_unchanged"] is True and stage["native_executed"] is False
         and stage["Torch_executed"] is False
         and {"staged-repository/" + name for name in stage["files"]} == set(contract["whole_original_stage_inputs"]),
         "complete original independent staging report and exact source population")
    for relative, row in stage["files"].items():
        name = "staged-repository/" + canonical_member(relative)
        saved = manifest["files"][name]
        need(set(row) == {"identity", "original_path", "original_physical", "current_path", "current_physical"}
             and row["identity"] == saved["identity"] == contract["whole_original_stage_inputs"][name]
             and row["current_physical"] == saved["physical"]
             and row["current_path"] == contract["original_manifest_root"] + "/" + name
             and set(row["original_physical"]) == set(row["current_physical"])
             and all(type(value) is int for value in row["original_physical"].values())
             and stat.S_ISREG(row["original_physical"]["st_mode"])
             and row["original_physical"]["st_nlink"] == 1
             and row["original_physical"]["st_size"] == row["identity"]["bytes"]
             and stat.S_IMODE(row["original_physical"]["st_mode"]) == saved["mode"]
             and (row["original_physical"]["st_dev"], row["original_physical"]["st_ino"]) !=
                 (row["current_physical"]["st_dev"], row["current_physical"]["st_ino"]),
             "all complete archived source identities and original independent stage-copy physical facts")
        need(type(row["original_path"]) is str and PurePosixPath(row["original_path"]).is_absolute()
             and row["original_path"].endswith("/" + relative), "exact original source path role")
    return dict(status="PASS_COMPLETE_ORIGINAL_ARCHIVED_STAGE_CUSTODY",
        original_stage_report=identity(raw), complete_fixed_source_count=len(stage["files"]),
        complete_fixed_source_identities=contract["whole_original_stage_inputs"],
        historical_original_paths_reopened_in_current_process=False,
        historical_original_code_executed=False, native_executed=False, Torch_executed=False)


PROOF_NAMES = (
    "complete-fixed-ZIP-readback.json", "complete-fixed-TAR-readback.json",
    "complete-original-stage-custody.json", "complete-fixed-group-census.json",
    "complete-official-custody.json", "source-admission/source-proof.json",
    "source-admission/original-source-gate/source-proof.json",
    "source-admission/actual-original-source-identities.json",
    "complete-report-structure.json", "complete-preparation-receipt.json",
)


def report_names(contract, manifest_names):
    names = sorted(manifest_names)
    need(len(names) == len(set(names)), "complete original manifest names without duplicates")
    patterns = [re.compile(value) for value in contract["complete_report_selection_patterns"]]
    selected = [name for name in names if any(pattern.fullmatch(name) for pattern in patterns)]
    need(set(contract["groups"]["reports"]["members"]) <= set(selected),
         "every fixed required complete original application and reference report exists")
    for name in names:
        canonical_member(name)
        need(not any(name.startswith(prefix) for prefix in contract["original_unreached_prefixes"]),
             "the original failed execution did not produce unreached pure or qualifier artifacts")
        if name.startswith("application/native/") and name.endswith((".json", ".jsonl")) and "/owner-cas/" not in name:
            need(name in selected, "no original native case report or recorded history omitted by selection")
    need(len(selected) <= contract["limits"]["maximum_selected_files"],
         "every selected report within unchanged whole-file population budget")
    return selected


def original_wire_frames(raw, magic):
    at, bodies = 0, []
    while at < len(raw):
        need(at + 16 <= len(raw), "entire original outer wire header")
        observed, length = struct.unpack_from("<8sQ", raw, at)
        need(observed == magic and 32 <= length <= 1048576 and at + 16 + length <= len(raw),
             "original complete bounded outer frame and magic")
        bodies.append(raw[at + 16:at + 16 + length])
        at += 16 + length
    need(at == len(raw), "whole original wire file EOF")
    return bodies


def validate_full_report_syntax(contract, output, groups):
    selected = groups["reports"]["files"]
    def whole(name):
        need(name in selected, "whole original selected report " + name)
        return read_stable(output / "selected" / name, selected[name]["identity"])[0]
    def value(name):
        return parse_json(whole(name))
    def jsonl(name):
        raw = whole(name)
        need(not raw or raw.endswith(b"\n"), "entire original JSONL through final LF")
        rows = [parse_json(line) for line in raw.splitlines()]
        need(all(type(row) is dict for row in rows), "complete original JSONL objects")
        return rows
    syntax = {}
    for name in selected:
        if name.endswith(".json"):
            raw = whole(name)
            document = parse_json(raw)
            syntax[name] = dict(identity=identity(raw), root_type=type(document).__name__,
                complete_top_level_fields=sorted(document) if type(document) is dict else None,
                entire_JSON_parsed_with_duplicate_and_nonfinite_refusal=True)
            del document, raw
        elif name.endswith(".jsonl"):
            rows = jsonl(name)
            syntax[name] = dict(identity=selected[name]["identity"], complete_JSONL_records=len(rows),
                entire_JSONL_parsed_with_duplicate_and_nonfinite_refusal=True)
            del rows
    fixture_name = "staged-repository/tests/rankn_double_matmul17_native3394_v1/fixtures.json"
    fixture_raw = read_stable(output / "selected" / fixture_name, contract["original_fixture_identity"])[0]
    fixture = parse_json(fixture_raw)
    need(len(fixture["cases"]) == 17, "complete original seventeen fixtures")
    app = value("application/report.json")
    native = value("application/native/report.json")
    reference = value("application/reference/report.json")
    binding = value("application/cold-binding/binding.json")
    need(app["schema"] == "heptatorch.rankn-double-matmul17.application.v1"
         and app["status"] == "FAIL_BOUNDED_ACTUAL_APPLICATION"
         and app["native_executed"] is True and app["Torch_executed"] is True
         and app["runtime_qualified"] is False and app["full_pytorch_rewrite_complete"] is False
         and app["qualification"] == "HOLD" and "actual_qualification" not in app,
         "original application remains the actual recorded failure")
    need(native["schema"] == "heptatorch.rankn-double-matmul17.native.v1"
         and native["status"] == "FAIL_NATIVE_TRAJECTORIES"
         and native["native_executed"] is True and native["Torch_executed"] is False
         and native["numerical_qualified"] is False and native["runtime_qualified"] is False
         and native["qualification"] == "HOLD"
         and native["binding_identity"] == selected["application/cold-binding/binding.json"]["identity"]
         and binding["status"] == "PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING"
         and binding["native_application_qualified"] is False,
         "original native failure and separate successful build binding")
    failure = contract["original_known_failure"]
    need(native["failure"]["type"] == failure["type"] and native["failure"]["message"] == failure["message"],
         "the full original native failure is the exact actually logged assertion")
    need(reference["schema"] == "heptatorch.rankn-double-matmul17.reference.v1"
         and reference["status"] == "PASS_ALL_SEVENTEEN_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORIES"
         and reference["Torch_executed"] is True and reference["native_executed"] is False
         and reference["allow_unverified_local"] is False and reference["actual_threads"] == 1
         and reference["cpu_capability"] == reference["c10_cpu_capability"] == "AVX2"
         and reference["actual_version"] == "2.15.0+cpu"
         and reference["actual_git_version"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and reference["complete_official_wheel_after_numerical_program"] is True
         and len(reference["oracle_provenance"]["checks"]) == 11
         and all(type(v) is bool and v for v in reference["oracle_provenance"]["checks"].values()),
         "entire original actual pinned reference status and exact11 original predicates")
    reference_rows = reference["trajectories"]
    need(len(reference_rows) == 17, "all actual reference trajectories received")
    reference_population = []
    for index, (row, item) in enumerate(zip(reference_rows, fixture["cases"])):
        need(row["schema"] == "heptatorch.rankn-double-matmul17.actual-reference-trajectory.v1"
             and row["name"] == item["recipe"]["name"] and row["recipe"] == item["recipe"]
             and row["actual_Torch_tensor_operations_executed"] is True
             and row["native_executed"] is False and row["HIA_executed"] is False
             and row["no_Torch_error_codes_fabricated"] is True
             and row["source_model_or_reference_bits_not_substituted_for_actual_Torch"] is True
             and [o["label"] for o in row["observations"]] == item["plan"]["complete_tensor_observation_labels"],
             "each entire original actual reference recipe and all observations in original order")
        reference_population.append(dict(index=index, name=row["name"], complete_observations=len(row["observations"]),
            complete_negative_events=row["negative_events"], entire_trajectory_canonical_identity=identity(encoded(row).encode("ascii")),
            actual_Torch_tensor_operations_executed=True))
    need(sum(len(row["observations"]) for row in reference_rows) == 331
         and sum("actual_exception" in event for row in reference_rows for event in row["negative_events"]) == 17
         and sum(event.get("wire_protocol_refusal_not_translated_to_Torch") is True
                 for row in reference_rows for event in row["negative_events"]) == 1
         and reference["complete_original_recipes"] == 17 and reference["complete_tensor_observations"] == 331
         and reference["actual_semantic_reference_exceptions"] == 17
         and reference["native_wire_refusals_retained_without_Torch_translation"] == 1,
         "original complete331 reference observations and all semantic/wire boundary counts")
    attempt_rows = native["cases"]
    need(type(attempt_rows) is list and 1 <= len(attempt_rows) <= 34, "actual attempted native population")
    attempted, case_reports, wire_checks = {}, [], []
    complete_order = [(variant, index) for variant in ("a", "b") for index in range(17)]
    for ordinal, row in enumerate(attempt_rows):
        variant, index = complete_order[ordinal]
        item = fixture["cases"][index]
        need((row["variant"], row["index"]) == (variant, index) and row["name"] == item["recipe"]["name"],
             "every actual original native case follows the fixed complete execution order")
        need((variant, index) not in attempted, "one original native attempt per case and image")
        attempted[(variant, index)] = row
        directory = "application/native/" + variant + "/%02d/" % index
        case_name = directory + "report.json"
        case = value(case_name)
        need(encoded(case) == encoded(row), "entire per-case native report equals its original embedded report")
        frames = jsonl(directory + "frames.jsonl")
        requests = original_wire_frames(whole(directory + "transport/requests.frames.bin"), b"HTOWNR01")
        responses = original_wire_frames(whole(directory + "transport/responses.frames.bin"), b"HTOWNS01")
        need(len(frames) == len(requests) == len(responses) and frames, "all actual public frames and both full raw wire files")
        for number, (frame, request, response) in enumerate(zip(frames, requests, responses), 1):
            need(frame["frame"] == number and frame["request_sha256"] == identity(request)["sha256"]
                 and frame["response_sha256"] == identity(response)["sha256"],
                 "every original recorded frame matches all raw request and response bytes")
            magic, version, count, status = struct.unpack_from("<8s3Q", response)
            need(magic == b"HTORSP03" and version == 3 and status == frame["actual_status"],
                 "original actual transaction status from complete response")
            if status:
                need(count == 0 and len(response) == 32 and frame["owner_unchanged"] is True,
                     "actual failed frame publishes no results and preserves original complete Owner witness")
            else:
                at = 32
                for ignored in range(count):
                    need(at + 32 <= len(response), "entire successful response record header")
                    opcode, error, result, size = struct.unpack_from("<4Q", response, at)
                    at += 32
                    need(error == 0 and at + size <= len(response), "complete original response payload")
                    at += size
                need(at == len(response), "entire successful response EOF")
            need(request[:8] == b"HTORCH03" and struct.unpack_from("<Q", request, 16)[0] == len(request),
                 "complete original public request declared extent")
        witnesses = jsonl(directory + "owner-witnesses.jsonl")
        live = jsonl(directory + "owner-live.jsonl")
        need(len(witnesses) == len(live) and all(
            all(a[key] == b[key] for key in ("label", "frame", "sha256", "length", "pointer", "pid"))
            and b["live"] == 1 for a, b in zip(witnesses, live)),
            "all actual recorded complete Owner identities and live observations in original order")
        if ordinal + 1 < len(attempt_rows):
            need(row["status"] == "PASS_NATIVE_TRAJECTORY", "every earlier completed original native trajectory")
        if row["status"] == "PASS_NATIVE_TRAJECTORY":
            need(row["native_executed"] is True and row["launch_attempted"] is True
                 and row["original_finish_returned"] is True and row["exit_code"] == 0
                 and row["stdout_EOF"] is True and row["stderr_EOF"] is True
                 and row["stderr_bytes"] == row["stdout_after_final_complete_response_bytes"] == 0
                 and row["cleanup_changed_success"] is False and row["frames"] == len(frames)
                 and row["owner_observations"] == len(witnesses)
                 and all(f["actual_status"] == f["expected_status"] for f in frames),
                 "original successful trajectory retains full finish and all exact original observations")
            trajectory_name = directory + "trajectory.json"
            need(row["trajectory_identity"] == selected[trajectory_name]["identity"], "entire recorded native trajectory hash")
            trajectory = value(trajectory_name)
            need(trajectory["schema"] == "heptatorch.rankn-double-matmul17.native-trajectory.v1"
                 and trajectory["recipe"] == item["recipe"] and trajectory["name"] == row["name"]
                 and trajectory["source"] == contract["complete_original_application_contract"]["source"]
                 and trajectory["public_frames"] == item["plan"]["public_frames"] == len(frames)
                 and trajectory["owner_observations"] == item["plan"]["owner_observations"] == len(witnesses)
                 and [o["label"] for o in trajectory["observations"]] == item["plan"]["complete_tensor_observation_labels"]
                 and trajectory["expected_Owner_bytes_injected"] is False
                 and trajectory["source_growth_trials_sent_as_native_requests"] is False,
                 "whole original native trajectory, fixture and image source")
            transport = value(directory + "transport/transport.json")
            need(transport["exit_code"] == 0 and transport["frames"] == len(frames)
                 and transport["executable_sha256"] == row["runtime_identity"]["sha256"]
                 and transport["responses_before_stdin_eof"] is True,
                 "whole unchanged successful transport receipt")
            del trajectory, transport
        else:
            need(ordinal + 1 == len(attempt_rows) and row["status"] == "FAIL_NATIVE_TRAJECTORY"
                 and row["failure"]["type"] == failure["type"] and row["failure"]["message"] == failure["message"]
                 and index == failure["fixture_index"] and row["native_executed"] is True,
                 "the final attempted case retains the actually observed original error")
            last = frames[-1]
            need(last["label"] == "forward:third" and last["expected_status"] == 7 and last["actual_status"] == 9
                 and all(f["actual_status"] == f["expected_status"] for f in frames[:-1])
                 and directory + "trajectory.json" not in selected,
                 "entire original failed trajectory stops exactly at9 versus original7")
            failure_name = directory + "failure-custody/report.json"
            custody = value(failure_name)
            need(encoded(custody) == encoded(row["failure_only_pipe_custody"])
                 and custody["original_exception_type"] == failure["type"]
                 and custody["original_exception_message"] == failure["message"]
                 and custody["success_path_changed"] is False and custody["original_failure_reclassified"] is False
                 and custody["cleanup_is_separate_from_original_result"] is True
                 and custody["complete_original_stdout_reconstruction_claimed"] is False,
                 "complete failure custody preserves its exact original completeness claims")
        case_reports.append(dict(index=index, variant=variant, name=row["name"], status=row["status"],
            launch_attempted=row["launch_attempted"], native_executed=row["native_executed"],
            complete_report_identity=selected[case_name]["identity"], complete_public_frames=len(frames),
            complete_owner_identity_observations=len(witnesses)))
        wire_checks.append(dict(index=index, variant=variant,
            request_file=selected[directory + "transport/requests.frames.bin"]["identity"],
            response_file=selected[directory + "transport/responses.frames.bin"]["identity"],
            all_recorded_frames_whole_wire_bound=True, full_public_frames=len(frames)))
        del case, frames, requests, responses, witnesses, live
    expected_population = [dict(variant=side, index=index, name=fixture["cases"][index]["recipe"]["name"],
        status=attempted[(side, index)]["status"] if (side, index) in attempted else "NOT_EXECUTED_AFTER_EARLIER_FAILURE",
        launch_attempted=attempted[(side, index)]["launch_attempted"] if (side, index) in attempted else False)
        for side, index in complete_order]
    unattempted = [row for row in expected_population if row["status"] == "NOT_EXECUTED_AFTER_EARLIER_FAILURE"]
    need(native["complete_original_execution_population"] == expected_population
         and native["unattempted_original_cases"] == unattempted
         and native["completed_successful_processes"] == sum(row["status"] == "PASS_NATIVE_TRAJECTORY" for row in attempt_rows)
         and attempt_rows[-1]["status"] == "FAIL_NATIVE_TRAJECTORY",
         "all34 actual original native case statuses, failures and explicit unexecuted remainder")
    manifest_cases = {name.rsplit("/", 1)[0] for name in selected if re.fullmatch(r"application/native/[ab]/(?:0[0-9]|1[0-6])/report\.json", name)}
    need(manifest_cases == {"application/native/" + row["variant"] + "/%02d" % row["index"] for row in attempt_rows},
         "complete original per-case report population equals actual attempts")
    for role, successful, timeout in (("native", False, 1800), ("reference", True, 300)):
        directory = "application/processes/" + role + "/"
        process = value(directory + "runner.json")
        terminal = value(directory + ("terminal.json" if role == "native" else "process.json"))
        need(process == terminal and process["started"] is True and process["stdout_EOF"] is True
             and process["stderr_EOF"] is True and process["timeout_seconds"] == timeout
             and process["exit_code"] == (0 if successful else 1),
             "entire original successful reference or failed native supervising receipt and EOF")
        for channel in ("stdout", "stderr"):
            need(selected[directory + "runner." + channel]["identity"] ==
                 dict(bytes=process[channel + "_bytes"], sha256=process[channel + "_sha256"]),
                 "complete original supervised output bytes through EOF")
    return dict(schema="heptatorch.native17.actual-failure-reports.complete-JSON-structure.v1",
        status="PASS_COMPLETE_ORIGINAL_FAILURE_REPORT_BYTES_AND_POPULATIONS_ONLY",
        original_application_status=app["status"], original_native_status=native["status"],
        original_reference_status=reference["status"], complete_report_syntax=syntax,
        complete_actual_native_case_reports=case_reports, complete_original_execution_population=expected_population,
        complete_unattempted_original_cases=unattempted, complete_reference_population=reference_population,
        complete_original_native_wire_checks=wire_checks, original_failure=failure,
        all_original_report_bytes_retained_for_window_transfer=True,
        complete_original_predicate_reexecution_claimed=False, original_qualifier_reexecuted=False,
        archived_code_executed=False, native_executed=False, Torch_executed=False,
        actual_native_results_recomputed=False, actual_Torch_results_recomputed=False,
        original_failure_reclassified=False, public_qualification="HOLD")


def pack_complete_windows(contract, output, handoff, groups, tar_readback):
    handoff.mkdir(parents=True, exist_ok=False)
    part_bound = contract["window_limits"]["maximum_part_raw_bytes"]
    part_directory = handoff / "parts"
    part_directory.mkdir()
    files, parts, window_groups, pending, pending_encoded, total = [], [], [], [], 0, 0
    for group in ("reports", "sources", "manifest"):
        spec = contract["groups"][group]
        for name in groups[group]["files"]:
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
                    member = "native17-original-window/%06d" % number
                    chunks = H.binary_chunks(member, raw, "native17-original-file-byte-window")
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
                        path=relative, stream_member=member, stream_role="native17-original-file-byte-window",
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
    need(len(files) == sum(group["file_count"] for group in groups.values()) and len(parts) <= contract["limits"]["maximum_selected_files"]
         and total == sum(value["file_bytes"] for value in groups.values())
         and total <= contract["limits"]["maximum_all_group_raw_bytes"]
         and 1 <= len(window_groups) <= contract["window_limits"]["maximum_windows"],
         "entire fixed original population and all windows within the original whole raw budget")
    need([i for group in window_groups for i in group["parts"]] == list(range(len(parts))),
         "each complete original part assigned exactly once in global order")
    return dict(files=files, parts=parts, groups=window_groups, complete_original_bytes=total,
                complete_report_members=list(groups["reports"]["files"]))


def proof_part_rows(raw, number, prefix, contract):
    need(type(raw) is bytes and type(number) is int and number >= 0
         and prefix in ("native17-preparation", "native17-window"),
         "one complete fixed-role proof and explicit transport phase")
    limits = contract["window_limits"]
    bound = limits["maximum_proof_bytes"]
    need(bound == limits["maximum_part_raw_bytes"] == 1048576
         and len(raw) <= contract["limits"]["maximum_selected_member_bytes"],
         "whole logical proof uses original selected-file bound and unchanged one-MiB byte parts")
    role = ("native17-whole-preparation-proof-byte-part" if prefix == "native17-preparation"
            else "native17-whole-window-proof-byte-part")
    rows, payloads, cursor = [], [], 0
    count = max(1, (len(raw) + bound - 1) // bound)
    for index in range(count):
        payload = raw[cursor:cursor + bound]
        member = "%s/proof/%02d/%06d" % (prefix, number, index)
        chunks = H.binary_chunks(member, payload, role)
        encoded_size = sum(len(chunk["encoded"]) for chunk in chunks)
        need(len(payload) <= bound and encoded_size <= limits["maximum_part_encoded_characters"],
             "one complete proof byte part stays inside every original raw/encoded part bound")
        rows.append(dict(index=index, offset=cursor, identity=identity(payload),
            path="proofs/%02d/%06d.bin" % (number, index),
            stream_member=member, stream_role=role,
            chunks=len(chunks), encoded_characters=encoded_size))
        payloads.append(payload)
        cursor += len(payload)
    need(cursor == len(raw) and b"".join(payloads) == raw,
         "all original proof bytes covered once, including exact original EOF")
    return dict(identity=identity(raw), parts=rows), payloads


def check_proof_parts(row, number, prefix, contract, physical=False):
    need(type(row) is dict and set(row) ==
         ({"identity", "parts", "original_received_physical"} if physical else {"identity", "parts"}),
         "whole fixed logical proof record without unknown fields")
    fact = row["identity"]
    need(type(fact) is dict and set(fact) == {"bytes", "sha256"}
         and type(fact["bytes"]) is int and 0 <= fact["bytes"] <= contract["limits"]["maximum_selected_member_bytes"]
         and type(fact["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}", fact["sha256"]) is not None,
         "complete original logical proof identity within unchanged selected-file bound")
    bound = contract["window_limits"]["maximum_proof_bytes"]
    need(bound == contract["window_limits"]["maximum_part_raw_bytes"] == 1048576
         and prefix in ("native17-preparation", "native17-window")
         and type(number) is int and number >= 0,
         "unchanged proof-part bound and one fixed phase")
    parts, offset, wanted = row["parts"], 0, {}
    need(type(parts) is list and len(parts) == max(1, (fact["bytes"] + bound - 1) // bound),
         "exact complete proof partition count")
    role = ("native17-whole-preparation-proof-byte-part" if prefix == "native17-preparation"
            else "native17-whole-window-proof-byte-part")
    for index, part in enumerate(parts):
        need(type(part) is dict and set(part) == {"index", "offset", "identity", "path",
             "stream_member", "stream_role", "chunks", "encoded_characters"},
             "complete individual proof part record")
        length = min(bound, fact["bytes"] - offset)
        pin = part["identity"]
        need(type(pin) is dict and set(pin) == {"bytes", "sha256"} and type(pin["bytes"]) is int
             and pin["bytes"] == length and type(pin["sha256"]) is str
             and re.fullmatch(r"[0-9a-f]{64}", pin["sha256"]) is not None
             and type(part["index"]) is int and part["index"] == index
             and type(part["offset"]) is int and part["offset"] == offset
             and part["path"] == "proofs/%02d/%06d.bin" % (number, index)
             and part["stream_member"] == "%s/proof/%02d/%06d" % (prefix, number, index)
             and part["stream_role"] == role,
             "every contiguous proof byte interval, whole part pin and exact role")
        size = part["encoded_characters"]
        need(type(size) is int and 0 < size <= contract["window_limits"]["maximum_part_encoded_characters"]
             and size % 4 == 0 and type(part["chunks"]) is int
             and part["chunks"] == (size + 16383) // 16384,
             "whole proof part original codec population")
        need(part["path"] not in wanted, "each proof part path exactly once")
        wanted[part["path"]] = pin
        offset += length
    need(offset == fact["bytes"], "whole logical proof exact EOF")
    if physical:
        old = row["original_received_physical"]
        need(type(old) is dict and set(old) == {"st_dev", "st_ino", "st_mode", "st_size",
             "st_mtime_ns", "st_ctime_ns", "st_nlink"}
             and all(type(value) is int for value in old.values())
             and old["st_size"] == fact["bytes"] and stat.S_ISREG(old["st_mode"])
             and old["st_nlink"] == 1,
             "unchanged complete source-proof physical receipt")
    return wanted


def read_complete_proof(directory, row, number, prefix, contract, physical=False):
    check_proof_parts(row, number, prefix, contract, physical)
    parts, complete = [], hashlib.sha256()
    for part in row["parts"]:
        raw, observed = read_stable(directory / part["path"], part["identity"])
        need(len(raw) <= contract["window_limits"]["maximum_proof_bytes"],
             "every received proof part retains original one-MiB bound")
        parts.append(raw)
        complete.update(raw)
    raw = b"".join(parts)
    need(identity(raw) == row["identity"] and complete.hexdigest() == row["identity"]["sha256"],
         "all complete original proof bytes independently reconstructed before any JSON or semantic use")
    return raw


def finish_handoff(contract, output, handoff, split, proof, tar_readback):
    custody = dict(schema="heptatorch.native17.actual-failure-reports.complete-preparation.v1",
        status="PASS_COMPLETE_ORIGINAL_NATIVE17_CONTAINER_AND_WINDOW_PREPARATION",
        original_run=contract["run_id"], original_job=contract["job_id"], original_head=contract["run_head"],
        original_artifact=contract["artifact_id"], original_ZIP=contract["zip"],
        original_manifest=contract["known_zip_member_pins"]["manifest.json"],
        complete_original_TAR=tar_readback["whole_TAR"],
        original_file_count=59860, original_regular_file_bytes=3040924563,
        complete_selected_files=len(split["files"]), complete_selected_original_bytes=split["complete_original_bytes"],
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
        row, payloads = proof_part_rows(raw, number, "native17-preparation", contract)
        row["original_received_physical"] = physical
        check_proof_parts(row, number, "native17-preparation", contract, physical=True)
        need(len(members) + len(row["parts"]) + 1 <= contract["window_limits"]["maximum_handoff_members"]
             and sum(pin["bytes"] for pin in members.values()) + len(raw)
                 <= contract["window_limits"]["maximum_handoff_raw_bytes"],
             "all complete proof parts retain original whole handoff member and raw-byte budgets")
        for part, payload in zip(row["parts"], payloads, strict=True):
            destination = handoff / part["path"]
            destination.parent.mkdir(parents=True, exist_ok=True)
            need(part["path"] not in members, "one fixed proof part path without overlap")
            with destination.open("xb") as stream:
                stream.write(payload)
            destination.chmod(0o400)
            need(read_stable(destination, part["identity"])[0] == payload,
                 "whole immutable proof part independently copied")
            members[part["path"]] = part["identity"]
        need(read_complete_proof(handoff, row, number, "native17-preparation", contract, physical=True) == raw,
             "the full original proof is restored byte-for-byte before transfer")
        need(read_stable(output / name) == (raw, physical),
             "the complete source proof remains physically unchanged after partitioning")
        proofs[name] = row
    index = dict(schema="heptatorch.native17.actual-failure-reports.complete-window-index.v2",
        status="COMPLETE_ALL_ORIGINAL_NATIVE17_FILE_WINDOWS",
        source_contract=CONTRACT_ID, fixed_original_run=contract["run_id"], fixed_original_job=contract["job_id"],
        fixed_original_head=contract["run_head"], fixed_original_artifact=contract["artifact_id"],
        fixed_original_ZIP=contract["zip"], fixed_original_manifest=contract["known_zip_member_pins"]["manifest.json"],
        whole_original_TAR=tar_readback["whole_TAR"]["identity"],
        complete_original_files=split["files"], complete_original_bytes=split["complete_original_bytes"],
         complete_report_members=split["complete_report_members"],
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
    streams = [("native17-preparation/index.json", index_raw, "native17-complete-window-index")]
    for name, row in proofs.items():
        for part in row["parts"]:
            streams.append((part["stream_member"], read_stable(handoff / part["path"], part["identity"])[0],
                            part["stream_role"]))
    encoded_streams = [H.binary_chunks(name, raw, role) for name, raw, role in streams]
    encoded_total = sum(len(row["encoded"]) for rows in encoded_streams for row in rows)
    need(len(streams) <= contract["window_limits"]["maximum_handoff_members"]
         and encoded_total <= contract["window_limits"]["maximum_window_encoded_characters"],
         "all complete preparation proofs fit the unchanged smaller log window before any emission")
    for rows in encoded_streams:
        for row in rows:
            print(encoded(row), flush=True)
    result = dict(status="COMPLETE_NATIVE17_WINDOW_PREPARATION", index_identity=index_identity,
        windows=[row["index"] for row in split["groups"]], window_count=len(split["groups"]),
        part_count=len(split["parts"]), original_files=len(split["files"]), original_bytes=split["complete_original_bytes"],
        complete_handoff_members=len(actual), handoff_raw_bytes=sum(v["bytes"] for v in actual.values()),
        complete_preparation_streams=len(streams), complete_logical_preparation_proofs=len(proofs),
        complete_preparation_proof_parts=sum(len(row["parts"]) for row in proofs.values()), encoded_characters=encoded_total,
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
        before = failure_official(H, contract, token, output, "official-before")
        save(output / "whole-original-ZIP-download.json", H.download(contract, token, zip_path))
        raw, original_physical = read_stable(zip_path, contract["zip"])
        zip_readback = P.whole_zip(raw, contract["zip_members"], contract["known_zip_member_pins"], contract["zip"]["bytes"], output)
        save(output / "complete-fixed-ZIP-readback.json", zip_readback)
        del raw
        manifest, groups, census = window_metadata_and_selection(contract, output / "complete-members")
        save(output / "complete-fixed-group-census.json", census)
        selected = [name for spec in groups.values() if spec["kind"] == "tar" for name in spec["files"]]
        need(len(selected) == len(set(selected)) == groups["reports"]["file_count"] + 40,
             "all complete actual original reports and forty original source/custody files")
        xz_path = output / "complete-members/evidence.tar.xz"
        tar_readback, stage_raw = window_complete_tar(xz_path, manifest, selected, contract, output)
        save(output / "complete-fixed-TAR-readback.json", tar_readback)
        stage_proof = staged_source_custody(stage_raw, manifest, contract)
        save(output / "complete-original-stage-custody.json", stage_proof)
        after = failure_official(H, contract, token, output, "official-after")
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
    need((artifact_id, artifact_bytes, artifact_sha256) ==
         (17261616827, 13477070, "289269f461d90aef2b0fab892f1500954ae465424af9e972e5e2cbe51c81cf16"),
         "only the fixed complete attempt1 handoff for original failed window4")
    value = H.api_json(contract, "/actions/artifacts/" + str(artifact_id), token, output / (label + ".json"))
    expected = parse_json(b'{"id":17261616827,"node_id":"MDg6QXJ0aWZhY3QxNzI2MTYxNjgyNw==","name":"native17-complete-report-windows-50358303128-1","size_in_bytes":13477070,"url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/17261616827","archive_download_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/17261616827/zip","expired":false,"digest":"sha256:289269f461d90aef2b0fab892f1500954ae465424af9e972e5e2cbe51c81cf16","created_at":"2026-12-18T19:42:13Z","updated_at":"2026-12-18T19:42:13Z","expires_at":"2027-01-17T19:42:11Z","workflow_run":{"id":50358303128,"repository_id":1458991568,"head_repository_id":1458991568,"head_branch":"hia/continuation-20261215","head_sha":"8fafa9b245784c34829e4a192eb52e045af1c456"}}')
    need(value == expected and value["expired"] is False
         and value["id"] == artifact_id and value["size_in_bytes"] == artifact_bytes
         and value["digest"] == "sha256:" + artifact_sha256
         and value["name"] == "native17-complete-report-windows-50358303128-1"
         and value["workflow_run"]["id"] == 50358303128
         and value["workflow_run"]["head_sha"] == "8fafa9b245784c34829e4a192eb52e045af1c456"
         and value["workflow_run"]["head_branch"] == "hia/continuation-20261215",
         "whole original finalized handoff metadata; the new recovery run remains a different origin")
    return value


def validate_window_index(contract, value):
    need(value["schema"] == "heptatorch.native17.actual-failure-reports.complete-window-index.v2"
         and value["status"] == "COMPLETE_ALL_ORIGINAL_NATIVE17_FILE_WINDOWS"
         and value["source_contract"] == CONTRACT_ID
         and value["fixed_original_run"] == contract["run_id"] and value["fixed_original_job"] == contract["job_id"]
         and value["fixed_original_head"] == contract["run_head"] and value["fixed_original_artifact"] == contract["artifact_id"]
         and value["fixed_original_ZIP"] == contract["zip"]
         and value["fixed_original_manifest"] == contract["known_zip_member_pins"]["manifest.json"],
         "complete window index bound to the immutable actual native archive")
    files, parts, groups = value["complete_original_files"], value["complete_parts"], value["windows"]
    reports = value["complete_report_members"]
    need(type(reports) is list and reports == report_names(contract, reports),
         "complete ordered fixed-pattern report roles in the immutable index")
    wanted = [(spec["kind"], name, group) for group in ("reports", "sources", "manifest")
              for spec in (contract["groups"][group],)
              for name in (reports if group == "reports" else spec["members"])]
    need(len(files) == len(wanted) == len(reports) + 43 and len(parts) <= 384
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
                 and part["stream_member"] == "native17-original-window/%06d" % cursor
                 and part["stream_role"] == "native17-original-file-byte-window"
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
        proof_members = check_proof_parts(row, number, "native17-preparation", contract, physical=True)
        need(not (set(proof_members) & set(expected_members)), "no overlapping complete proof part paths")
        expected_members.update(proof_members)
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
        preparation = parse_json(read_complete_proof(output / "complete-members",
            index["complete_transport_proofs"]["complete-preparation-receipt.json"],
            PROOF_NAMES.index("complete-preparation-receipt.json"), "native17-preparation", contract, physical=True))
        need(preparation["status"] == "PASS_COMPLETE_ORIGINAL_NATIVE17_CONTAINER_AND_WINDOW_PREPARATION"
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
        save(output / "complete-handoff-official-custody.json", dict(status="PASS_COMPLETE_ORIGINAL_RUN_HANDOFF_CUSTODY",
            before=before, after=after, every_original_record_unchanged=True,
            complete_index=index_identity, original_container_downloaded_by_window=False))
    finally:
        del token
    streams = [("native17-window/index.json", index_raw, "native17-complete-window-index")]
    for number in chosen["parts"]:
        row = index["complete_parts"][number]
        part_raw, physical = read_stable(output / "complete-members" / row["path"], row["identity"])
        chunks = H.binary_chunks(row["stream_member"], part_raw, row["stream_role"])
        need(len(chunks) == row["chunks"] and sum(len(x["encoded"]) for x in chunks) == row["encoded_characters"],
             "exact complete prepared codec population")
        streams.append((row["stream_member"], part_raw, row["stream_role"]))
    current_proof_names = ("complete-handoff-ZIP-readback.json", "complete-handoff-official-custody.json", "source-admission/source-proof.json")
    current_proofs = {}
    proof_directory = output / "window-proof-parts"
    proof_directory.mkdir()
    for number, name in enumerate(current_proof_names):
        proof_raw, physical = read_stable(output / name)
        row, payloads = proof_part_rows(proof_raw, number, "native17-window", contract)
        check_proof_parts(row, number, "native17-window", contract)
        current_proofs[name] = row
        for part, payload in zip(row["parts"], payloads, strict=True):
            destination = proof_directory / part["path"]
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as stream:
                stream.write(payload)
            destination.chmod(0o400)
            need(read_stable(destination, part["identity"])[0] == payload,
                 "whole current proof part independently copied")
            streams.append((part["stream_member"], payload, part["stream_role"]))
        need(read_complete_proof(proof_directory, row, number, "native17-window", contract) == proof_raw
             and read_stable(output / name) == (proof_raw, physical),
             "entire current proof restored without any changed byte or physical source")
    inventory = dict(schema="heptatorch.native17.actual-failure-reports.window-inventory.v2",
        status="COMPLETE_ORIGINAL_NATIVE17_FILE_WINDOW", group_index=group_index,
        fixed_original_run=contract["run_id"], fixed_original_job=contract["job_id"], fixed_original_head=contract["run_head"],
        fixed_original_artifact=contract["artifact_id"], fixed_original_ZIP=contract["zip"],
        complete_index=index_identity, complete_handoff=source_contract["zip"], handoff_artifact_id=handoff_id,
        complete_part_indexes=chosen["parts"], complete_parts=[index["complete_parts"][i] for i in chosen["parts"]],
        complete_transport_proofs=current_proofs, original_container_downloaded_by_window=False,
        original_qualifier_reexecuted=False, native_executed=False, Torch_executed=False, public_qualification="HOLD")
    save(output / "complete-window-inventory.json", inventory)
    inventory_raw = read_stable(output / "complete-window-inventory.json")[0]
    need(len(inventory_raw) <= contract["window_limits"]["maximum_proof_bytes"],
         "the complete part inventory stays inside the unchanged direct-proof bound")
    streams.append(("native17-window/complete-window-inventory.json",
                    inventory_raw, "native17-whole-window-proof"))
    retained = output / "window-payloads"
    retained.mkdir()
    wanted = [("index.json", output / "complete-members/index.json")]
    wanted += [(row["path"], output / "complete-members" / row["path"])
               for row in (index["complete_parts"][i] for i in chosen["parts"])]
    wanted += [(part["path"], proof_directory / part["path"])
               for row in current_proofs.values() for part in row["parts"]]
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
         and len(streams) <= contract["window_limits"]["maximum_handoff_members"]
         and sum(len(raw) for name, raw, role in streams) <= contract["window_limits"]["maximum_handoff_raw_bytes"]
         and total <= contract["window_limits"]["maximum_window_encoded_characters"] <= 16777216,
         "entire window and all proofs fit before emitting any binary chunks")
    for rows in encoded_streams:
        for row in rows:
            print(encoded(row), flush=True)
    result = dict(status="PASS_COMPLETE_NATIVE17_REPORT_WINDOW_ONLY", group_index=group_index,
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
    execution = dict(schema="heptatorch.native17.actual-failure-reports.read-only-execution.v1",
        status="FAIL_NATIVE17_BOUNDED_REPORT_RECEIPT", phase=args.phase,
        current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
        native_executed=False, Torch_executed=False, archived_code_executed=False,
        original_qualifier_reexecuted=False, original_failure_reclassified=False, public_qualification="HOLD")
    failed = False
    try:
        contract, states, proof = source_admission(output / "source-admission",
            args.legacy.absolute(), args.actual.absolute(), args.baseline.absolute())
        if args.phase == "check":
            execution["status"] = "PASS_COMPLETE_NATIVE17_READ_ONLY_WINDOW_SOURCES_ONLY"
        elif args.phase == "prepare":
            need(args.handoff is not None, "explicit fresh separate handoff destination")
            handoff = args.handoff.absolute()
            need(handoff.resolve() == handoff and handoff.is_relative_to(temporary)
                 and not handoff.exists() and not handoff.is_symlink()
                 and not handoff.is_relative_to(output) and not output.is_relative_to(handoff),
                 "separate immutable complete handoff")
            execution["complete_preparation"] = prepare(contract, output, handoff)
            execution["status"] = "PASS_COMPLETE_NATIVE17_WINDOW_PREPARATION_ONLY"
        else:
            need(type(args.index_bytes) is int and 0 < args.index_bytes <= 1048576
                 and type(args.index_sha256) is str and re.fullmatch(r"[0-9a-f]{64}", args.index_sha256),
                 "whole same-preparation index identity")
            execution["complete_window"] = receive_window(contract, output,
                args.handoff_id, args.handoff_sha256, args.handoff_bytes,
                dict(bytes=args.index_bytes, sha256=args.index_sha256), args.window_index)
            execution["status"] = "PASS_COMPLETE_NATIVE17_REPORT_WINDOW_ONLY"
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
