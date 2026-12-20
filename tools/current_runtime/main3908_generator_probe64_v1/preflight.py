#!/usr/bin/env python3
"""Restore fixed sources and check the independent64-object probe variant only."""
import argparse
import ast
import hashlib
import json
import lzma
import os
from pathlib import Path
import re
import resource
import sys
import tempfile
import traceback
import types

COMMON_PIN = {"bytes": 5801, "sha256": "263d47b52767c77bf7949ae606b87f11062d00ec42ca020ee6c4e6fe5c482d95"}
NS = "tools/current_runtime/main3908_generator_probe64_v1"
OUTPUT_NAME = "main3908-generator-probe64-source"
SOURCE_NS = "tools/current_runtime/main3884_call_forwarders_source_v1"


def bootstrap(package):
    path = package / NS / "common.py"
    raw = path.read_bytes()
    if {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()} != COMMON_PIN:
        raise ValueError("complete source-only common.py bootstrap pin")
    module = types.ModuleType("generator_probe64_common")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def input_rows(package, repository, contract, C):
    result = {}
    for scope, root, pins in (("package", package, contract["package_inputs"]),
                              ("parent", repository, contract["repository_inputs"])):
        for name, pin in pins.items():
            path = C.relative(root, name)
            raw, state = C.read(path, pin)
            if name.endswith(".py"):
                ast.parse(raw, filename=str(path))
                compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
            result[scope + ":" + name] = {"identity": C.identity(raw), "physical": state,
                                         "blob_sha": C.git_blob(raw)}
    C.need(len(result) == contract["input_count"]
           and sum(row["identity"]["bytes"] for row in result.values()) == contract["input_bytes"],
           "complete declared source input population")
    return result


def load_input(repository, contract, name, C):
    return C.read(C.relative(repository, name), contract["repository_inputs"][name])[0]


def load_current(package, contract, name, C):
    path = C.relative(package, NS + "/" + name)
    raw = C.read(path, contract["package_inputs"][NS + "/" + name])[0]
    return C.load_module(raw, path, "generator_probe64_" + name.replace(".", "_"))


def before(package, repository, output, contract, contract_pin, contract_state, C):
    C.need(output.is_dir() and sorted(path.name for path in output.iterdir()) == ["syntax.json"],
           "fresh output contains only the prior complete CPython syntax receipt")
    syntax = C.decode(C.read(output / "syntax.json")[0])
    C.need(syntax["status"] == "PASS_COMPLETE_CPYTHON_SYNTAX_ONLY"
           and syntax["native_executed"] is False
           and set(syntax["complete_files"]) == set(contract["Python_files"]),
           "all4 complete Python files compiled before source execution")
    rows = input_rows(package, repository, contract, C)
    for name, pin in syntax["complete_files"].items():
        C.need(pin == rows["package:" + name]["identity"],
               "syntax receipt binds the exact executed source " + name)
    C.write(output / "input-custody-before.json", {
        "schema": "heptatorch.main3908.generator-probe64.input-custody.v1",
        "phase": "before", "official_context": C.environment(),
        "contract": contract_pin, "contract_physical": contract_state,
        "fixed_parent_commit": contract["fixed_parent_commit"],
        "complete_inputs": rows, "compiled_all_declared_Python_sources": True,
        "scope": C.runtime_boundary(),
    })


def restored_probe(repository, output, contract, C):
    fixture = contract["original_generator"]
    archive_path = fixture["archive"]["path"]
    manifest_path = fixture["manifest"]["path"]
    archive = load_input(repository, contract, archive_path, C)
    manifest_raw = load_input(repository, contract, manifest_path, C)
    manifest = C.decode(manifest_raw)
    C.need(manifest["schema"] == fixture["manifest_schema"]
           and manifest["file_count"] == len(manifest["files"]) == 62
           and manifest["payload_bytes"] == 709160
           and sum(row["bytes"] for row in manifest["files"].values()) == 709160,
           "complete original62-file generator source manifest")
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ,
                                   memlimit=fixture["xz_memory_bytes"])
    expanded = decoder.decompress(archive, max_length=fixture["maximum_tar_bytes"] + 1)
    C.need(decoder.eof and decoder.unused_data == b""
           and len(expanded) <= fixture["maximum_tar_bytes"],
           "single complete fixed XZ stream and bounded original TAR")
    expanded_identity = C.identity(expanded)
    del expanded, decoder
    helper_name = fixture["restore_helper"]
    helper_path = C.relative(repository, helper_name)
    helper = C.load_module(load_input(repository, contract, helper_name, C),
                           helper_path, "generator_probe64_original_restore")
    observations = {}

    class Reads:
        def bind(self, path, expected=None):
            value, state = C.read(Path(path).absolute())
            C.need(expected is None or C.identity(value)["sha256"] == expected,
                   "full original restoration input")
            key = str(Path(path).absolute())
            row = {"identity": C.identity(value), "physical": state}
            C.need(key not in observations or observations[key] == row,
                   "original restoration input unchanged across complete reads")
            observations[key] = row
            return value

    with tempfile.TemporaryDirectory(prefix="generator-probe64-restore-",
                                     dir=output.parent) as temporary:
        destination = Path(temporary).resolve(strict=True) / "original"
        helper.restore(repository, destination, fixture["directory"],
                       fixture["archive"]["sha256"], fixture["manifest"]["sha256"],
                       fixture["manifest_schema"], Reads(), embedded_manifest=True)
        rows = []
        pins = dict(manifest["files"])
        pins["package-manifest.json"] = {
            "bytes": len(manifest_raw), "sha256": C.identity(manifest_raw)["sha256"], "mode": 0o644}
        for name in sorted(pins):
            pin = pins[name]
            value, state = C.read(C.relative(destination, name), pin)
            C.need(int(state["st_mode"]) & 0o7777 == pin["mode"],
                   "complete original restored mode")
            rows.append({"path": name, "identity": C.identity(value),
                         "mode": pin["mode"], "physical": state})
        C.need(len(rows) == 63, "all62 originals and exact embedded manifest")
        embedded = C.read(destination / "package-manifest.json")[0]
        C.need(embedded == manifest_raw, "embedded and external manifest complete bytes")
        probe = C.read(destination / "probe.hia", fixture["probe"])[0]
        frozen = C.read(destination / "frozen/probe.hia", fixture["frozen_probe"])[0]
        source04 = C.read(destination / "parent-source04/probe.hia", fixture["probe"])[0]
        source04_frozen = C.read(destination / "parent-source04/frozen/probe.hia",
                                fixture["frozen_probe"])[0]
        C.need(probe == source04 and frozen == source04_frozen,
               "both whole original lineage copies of probe source")
    old, new = b"putw", b"cg_putw"
    matches = list(re.finditer(rb"(?<![A-Za-z_0-9])putw(?![A-Za-z_0-9])", frozen))
    C.need(len(matches) == frozen.count(old) == 4 and new not in frozen,
           "exact four original putw names")
    C.need(frozen.replace(old, new) == probe and probe.count(new) == 4
           and probe.replace(new, old) == frozen,
           "complete original four-name probe transformation and inverse")
    edits = []
    shift = 0
    for match in matches:
        edits.append({"before_start": match.start(), "before_end": match.end(),
                      "after_start": match.start() + shift,
                      "after_end": match.start() + shift + len(new),
                      "before": "putw", "after": "cg_putw"})
        shift += len(new) - len(old)
    C.write(output / "restoration.json", {
        "schema": "heptatorch.main3908.generator-probe64.original-restore.v1",
        "archive": fixture["archive"], "manifest": fixture["manifest"],
        "whole_original_manifest": manifest_raw.decode("ascii"),
        "expanded_TAR": expanded_identity, "complete_original63_files": rows,
        "complete_restore_read_custody": observations,
        "only_four_probe_name_edits": edits, "complete_probe_inverse": C.identity(frozen),
        "original_probe": C.identity(probe), "frozen_probe": C.identity(frozen),
        "archived_Python_or_HIA_executed": False,
    })
    return probe, frozen, edits


def original_sources(repository, output, contract, C, composer):
    builder_path = contract["builder_path"]
    builder = C.load_module(load_input(repository, contract, builder_path, C),
                           C.relative(repository, builder_path), "generator_probe64_original_builder")
    C.need(builder.LIMITS == contract["original_builder_limits"],
           "whole original builder caps unchanged")
    plan = C.decode(load_input(repository, contract, contract["plan_path"], C))
    native = C.decode(load_input(repository, contract, contract["native_contract_path"], C))
    C.need(native["source_parts"] == contract["source_parts"]
           and native["limits"] == contract["original_native_limits"]
           and native["source_partition_limits"] == builder.LIMITS
           and native["source_packing_limits"] == contract["packing_limits"],
           "whole original native/source contract fields")
    C.need(plan["source"] == contract["source"]
           and plan["units_planned"] == 64 and plan["complete_function_count"] == 3908
           and plan["source_call_prediction"]["all_calls"] == 43583
           and plan["source_call_prediction"]["external_calls"] == 32732
           and plan["source_call_prediction"]["original_strict_threshold"] == 32768
           and plan["unchanged_original_builder_limits"] == builder.LIMITS
           and plan["unchanged_original_packing_limits"] == contract["packing_limits"],
           "fixed complete source plan and unchanged budgets")
    parts, position = [], 0
    for ordinal, part in enumerate(contract["source_parts"]):
        C.need(part["ordinal"] == ordinal and part["offset"] == position,
               "complete original aggregate part order")
        value = load_input(repository, contract, part["path"], C)
        C.need(C.identity(value) == {key: part[key] for key in ("bytes", "sha256")}
               and C.git_blob(value) == part["blob_sha"], "whole original source part")
        parts.append(value)
        position += len(value)
    aggregate = b"".join(parts)
    del parts
    C.need(position == len(aggregate) and C.identity(aggregate) == contract["source"],
           "complete original aggregate from all five immutable parts")
    source_root = C.relative(repository, SOURCE_NS)
    manifest_raw = load_input(repository, contract, SOURCE_NS + "/manifest.json", C)
    manifest = C.decode(manifest_raw)
    C.need(manifest_raw.decode("ascii") == plan["manifest_raw"]
           and C.identity(manifest_raw) == plan["manifest_identity"]
           and manifest == plan["manifest"], "whole fixed original manifest")
    virtual = builder.relative(source_root, manifest["runtime"]["path"])

    def bind(path, expected=None):
        if path == virtual:
            C.need(expected == contract["source"]["sha256"], "virtual aggregate complete SHA")
            return aggregate
        value = C.read(path)[0]
        relative = path.relative_to(repository).as_posix()
        pin = contract["repository_inputs"][relative]
        C.need(C.identity(value) == {key: pin[key] for key in ("bytes", "sha256")}
               and C.git_blob(value) == pin["blob_sha"]
               and (expected is None or C.identity(value)["sha256"] == expected),
               "complete original physical source unit " + relative)
        return value

    actual_aggregate, units, summary = builder.check_sources(manifest, source_root, bind)
    C.need(actual_aggregate == aggregate and len(units) == 64
           and summary["functions"] == summary["complete_core_bodies_matched"] == 3908
           and summary["module_dependencies"] == plan["module_dependencies"]
           and summary["global_exports"] == plan["global_exports"] == 3919,
           "unchanged original check_sources complete result")
    records, body_order = [], []
    C.need(len(plan["unit_roster"]) == len(plan["unit_storage_receipts"]) == 64,
           "complete64 original source storage mappings")
    for ordinal, ((entry, raw, parsed), expected, storage) in enumerate(zip(
            units, plan["unit_roster"], plan["unit_storage_receipts"])):
        row, metric, bodies = composer.unit_facts(
            builder, raw, parsed, entry["name"], entry["path"], C)
        C.need(row == expected and metric == plan["complete_unit_call_metrics"][ordinal],
               "whole original unit ABI/cost/call facts " + entry["name"])
        C.need(storage["ordinal"] == ordinal and storage["name"] == entry["name"]
               and storage["path"] == entry["path"]
               and C.identity(raw) == {key: storage[key] for key in ("bytes", "sha256")}
               and C.git_blob(raw) == storage["blob_sha"],
               "whole original source-storage blob mapping")
        records.append({"name": entry["name"], "path": entry["path"],
                        "raw": raw, "parsed": parsed})
        if 0 < ordinal < 63:
            body_order.extend(parsed["definitions"])
    topological = plan["whole_original_topological_function_order"]
    positions = {name: index for index, name in enumerate(topological)}
    C.need(len(body_order) == len(positions) == len(topological) == 3908
           and set(body_order) == set(topological),
           "all3908 original core definitions and independent topological order")
    for record in records[1:-1]:
        for name, targets in record["parsed"]["calls"].items():
            C.need(all(target not in positions or positions[target] < positions[name]
                       for target in targets),
                   "actual original per-function call DAG " + name)
    complete = composer.check_global(builder, records, C, contract["packing_limits"], 32768)
    C.need(complete["complete_unit_roster"] == plan["unit_roster"]
           and complete["module_dependencies"] == plan["module_dependencies"]
           and complete["global_exports"] == 3919
           and complete["total_native_defined_functions"] == plan["total_native_defined_functions"] == 3936
           and complete["source_call_prediction"]["all_calls"] == 43583
           and complete["source_call_prediction"]["external_calls"] == 32732,
           "all original scoped definitions, providers, DAG and call-site population")
    C.write(output / "original-source.json", {
        "schema": "heptatorch.main3908.generator-probe64.original-source.v1",
        "source": C.identity(aggregate), "aggregate_is_reassembled_in_memory": True,
        "aggregate_physical_file_claimed": False,
        "complete_original_source_parts": contract["source_parts"],
        "whole_original_manifest": manifest_raw.decode("ascii"),
        "original_check_sources_summary": summary,
        "original_check_sources_called_without_native_main": True,
        "complete_original_facts": complete,
        "original64_cold_build_inputs_modified": False,
        "original_support_pins": builder.SUPPORT,
    })
    del aggregate, actual_aggregate
    return builder, records, plan, complete


def controls(builder, composer, owner, probe, joint, ledger, records, contract, C):
    results = []

    def reject(name, operation):
        try:
            operation()
        except (ValueError, UnicodeError, TypeError) as error:
            results.append({"name": name, "status": "EXPECTED_REJECTION",
                            "exception_type": type(error).__name__, "message": str(error)})
        else:
            raise ValueError("required source control accepted: " + name)

    parsed_owner = builder.parse_source(owner, unit=True)
    C.need(composer.abi_map(parsed_owner["imports"], C)
           == records[-1]["expected_original_imports"], "positive real21-import bytes ABI bridge")
    results.append({"name": "complete_original21_import_ABI", "status": "PASS"})
    reject("ABI_string_token_not_bytes", lambda: composer.abi((("readbuf",), (), ()), C))
    reject("ABI_non_ASCII_bytes", lambda: composer.abi(((b"\xff",), (), ()), C))
    split = composer.split_source(builder, probe, C)
    step = next(row for row in split["records"] if row["name"] == "step")
    match = builder.HEADER.match(step["raw"])
    parameters = match[2].split(b",")
    parameter_name, parameter_type = parameters[0].split(b":")
    changed_type = b"mutbuf" if parameter_type != b"mutbuf" else b"readbuf"
    parameters[0] = parameter_name + b":" + changed_type
    changed_header = step["raw"][:match.start(2)] + b",".join(parameters) + step["raw"][match.end(2):]
    changed_probe = probe[:step["start"]] + changed_header + probe[step["end"]:]
    reject("mismatched_local_step_ABI",
           lambda: composer.compose_sources(builder, owner, changed_probe, C))
    export_end = len(split["module"]) + len(split["exports"])
    duplicate = probe[:export_end] + step["raw"] + probe[export_end:]
    reject("duplicate_original_external",
           lambda: composer.compose_sources(builder, owner, duplicate, C))
    reject("original65_object_shape_not_allowed",
           lambda: composer.check_global(builder, records + [records[-1]], C,
                                         contract["packing_limits"], 32768))
    altered = bytes([joint[0] ^ 1]) + joint[1:]
    reject("changed_complete_joint_bytes", lambda: composer.check_inverse(altered, ledger, C))
    C.need(len(results) == 7 and composer.check_inverse(joint, ledger, C),
           "all7 targeted real-source controls and unchanged final source")
    return {"schema": "heptatorch.main3908.generator-probe64.source-controls.v1",
            "status": "PASS_TARGETED_ORIGINAL_SOURCE_CONTROLS",
            "complete_controls": results, "native_executed": False}


def compose(package, repository, output, contract, C):
    before_record = C.decode(C.read(output / "input-custody-before.json")[0])
    C.need(input_rows(package, repository, contract, C) == before_record["complete_inputs"],
           "all inputs unchanged before source composition")
    composer = load_current(package, contract, "compose.py", C)
    builder, records, plan, original = original_sources(repository, output, contract, C, composer)
    probe, frozen, rename_edits = restored_probe(repository, output, contract, C)
    owner = records[-1]["raw"]
    C.need(records[-1]["name"] == "owners"
           and C.identity(owner) == contract["Owner_source"], "complete original Owner last unit")
    joint, parsed_joint, ledger = composer.compose_sources(builder, owner, probe, C)
    C.need(composer.check_inverse(joint, ledger, C), "complete independent inverse guard")
    ledger["complete_sources"]["frozen_probe"] = {
        "identity": C.identity(frozen), "complete_text": frozen.decode("ascii")}
    ledger["original_four_probe_name_edits"] = rename_edits
    C.write_bytes(output / "source/owners.hepta", owner)
    C.write_bytes(output / "source/probe.hia", probe)
    C.write_bytes(output / "source/owners_probe.hepta", joint)
    C.write(output / "composition.json", ledger)
    variant = list(records[:-1]) + [
        {"name": "owners_probe", "path": "source/owners_probe.hepta",
         "raw": joint, "parsed": parsed_joint,
         "expected_original_imports": plan["unit_roster"][-1]["imports"]}]
    complete = composer.check_global(builder, variant, C, contract["packing_limits"], 32768)
    C.need(complete["complete_unit_roster"][:-1] == original["complete_unit_roster"][:-1]
           and complete["complete_unit_call_metrics"][:-1] == original["complete_unit_call_metrics"][:-1]
           and complete["complete_body_bindings"][:-1] == original["complete_body_bindings"][:-1],
           "all63 original unit bodies/ABIs/calls exactly unchanged")
    for name, old_body in records[-1]["parsed"]["definitions"].items():
        C.need(parsed_joint["definitions"][name] == old_body
               and parsed_joint["signatures"][name] == records[-1]["parsed"]["signatures"][name],
               "whole original Owner definition and ABI " + name)
    probe_parsed = builder.parse_source(probe, unit=True)
    probe_row, probe_metric, probe_bodies = composer.unit_facts(
        builder, probe, probe_parsed, "original_standalone_probe", "source/probe.hia", C)
    expected_all = original["source_call_prediction"]["all_calls"] + probe_metric["all_call_sites"]
    expected_external = (original["source_call_prediction"]["external_calls"]
                         + probe_metric["predicted_external_call_sites"]
                         - ledger["original_probe_step_calls"])
    C.need(complete["source_call_prediction"]["all_calls"] == expected_all
           and complete["source_call_prediction"]["external_calls"] == expected_external
           and complete["total_native_defined_functions"] == 3937
           and complete["global_exports"] == 3920,
           "actual variant population and only step-call locality changes")
    C.need(len(variant) == 64 and len(records) + 1 == 65
           and complete["complete_unit_roster"][-1]["functions"] == 11,
           "63 unchanged units plus one11-body joint unit")
    plan_result = {
        "schema": "heptatorch.main3908.generator-probe64.qualification-source-plan.v1",
        "status": "PASS_COMPLETE_QUALIFICATION_SOURCE_ONLY",
        "scope": C.runtime_boundary(), "parent_source": contract["source"],
        "original_plan": contract["repository_inputs"][contract["plan_path"]],
        "complete_original64_unit_storage": plan["unit_storage_receipts"],
        "unchanged63_inputs": plan["unit_storage_receipts"][:-1],
        "joint_source": C.identity(joint),
        "complete_variant_source_facts": complete,
        "complete_original_standalone_probe_facts": {
            "unit": probe_row, "calls": probe_metric, "bodies": probe_bodies},
        "original_owner_unit_unchanged_as_original_input": contract["Owner_source"],
        "original_reordered_service_unit_order": [
            row["name"] for row in reversed(plan["unit_roster"])],
        "original_separate_probe_compile_retained": True,
        "joint_compile_is_separate_preparation_not_original71_event": True,
        "original_cold_manifest_is_not_replaced": True,
        "object_bytes_limit": contract["original_builder_limits"]["object_bytes"],
        "actual_joint_object_bytes": None,
        "actual_joint_image": None,
    }
    C.write(output / "qualification-plan.json", plan_result)
    C.write(output / "controls.json", controls(
        builder, composer, owner, probe, joint, ledger, variant, contract, C))
    C.write(output / "source-check.json", {
        "schema": "heptatorch.main3908.generator-probe64.source-check.v1",
        "status": "PASS_COMPLETE_ORIGINAL_AND_JOINT_SOURCES_ONLY",
        "source": contract["source"], "joint_source": C.identity(joint),
        "complete_original64_sources_checked": True,
        "original3908_core_bodies_equal": True,
        "all10_Owner_bodies_equal": True, "complete_original_probe_body_equal": True,
        "all_original63_units_unchanged": True,
        "original_aggregate_copies_written": 0,
        "whole_original_builder_LIMITS": builder.LIMITS,
        "original_packing_limits": contract["packing_limits"],
        "actual_source_call_prediction": complete["source_call_prediction"],
        "actual_joint_unit": complete["complete_unit_roster"][-1],
        "original11_compile_count_is_not_reexecuted": True,
        "original71_process_count_is_not_reexecuted": True,
        "scope": C.runtime_boundary(), "audit_counters": dict(C.COUNTERS),
    })


def after(package, repository, output, contract, contract_pin, contract_state, C):
    before_record = C.decode(C.read(output / "input-custody-before.json")[0])
    rows = input_rows(package, repository, contract, C)
    C.need(rows == before_record["complete_inputs"]
           and contract_pin == before_record["contract"]
           and contract_state == before_record["contract_physical"],
           "all source bytes and complete physical custody unchanged")
    C.write(output / "input-custody-after.json", {
        "schema": "heptatorch.main3908.generator-probe64.input-custody.v1",
        "phase": "after", "official_context": C.environment(),
        "contract": contract_pin, "contract_physical": contract_state,
        "complete_inputs": rows, "all_inputs_unchanged": True,
        "scope": C.runtime_boundary(),
    })
    names = ("restoration.json", "original-source.json", "composition.json",
             "qualification-plan.json", "controls.json", "source-check.json")
    reports = {name: C.decode(C.read(output / name)[0]) for name in names}
    check = reports["source-check.json"]
    plan = reports["qualification-plan.json"]
    complete = plan["complete_variant_source_facts"]
    C.need(check["status"] == "PASS_COMPLETE_ORIGINAL_AND_JOINT_SOURCES_ONLY"
           and check["actual_source_call_prediction"] == complete["source_call_prediction"]
           and complete["source_call_prediction"]["external_calls"] < 32768
           and len(complete["complete_unit_roster"]) == 64
           and reports["controls.json"]["status"] == "PASS_TARGETED_ORIGINAL_SOURCE_CONTROLS",
           "complete source result and strict original caps")
    composer = load_current(package, contract, "compose.py", C)
    joint = C.read(output / "source/owners_probe.hepta")[0]
    C.need(composer.check_inverse(joint, reports["composition.json"], C),
           "full persisted composition source inverse")
    for key, path in (("owners", "source/owners.hepta"), ("probe", "source/probe.hia"),
                      ("joint", "source/owners_probe.hepta")):
        raw = C.read(output / path)[0]
        declared = reports["composition.json"]["complete_sources"][key]
        C.need(raw == declared["complete_text"].encode("ascii")
               and C.identity(raw) == declared["identity"],
               "complete persisted source text and bytes " + key)
    complete_reports = {name: C.identity(C.read(output / name)[0]) for name in
                        ("input-custody-before.json",) + names + ("input-custody-after.json",)}
    C.need(all(value == 0 for value in C.COUNTERS.values()), "no native, Torch or network attempt")
    C.write(output / "result.json", {
        "schema": "heptatorch.main3908.generator-probe64.result.v1",
        "status": "PASS_COMPLETE_GENERATOR_PROBE64_SOURCE_PREFLIGHT_ONLY",
        "official_context": C.environment(), "source_publication": os.environ["GITHUB_SHA"],
        "fixed_parent_commit": contract["fixed_parent_commit"], "contract": contract_pin,
        "complete_reports": complete_reports,
        "parent_source": contract["source"], "joint_source": C.identity(joint),
        "actual_source_call_prediction": complete["source_call_prediction"],
        "complete_units": 64, "all_inputs_unchanged": True,
        "scope": C.runtime_boundary(), "audit_counters": dict(C.COUNTERS),
    })


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("before", "compose", "after"), required=True)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    package = args.package.resolve(strict=True)
    C = bootstrap(package)
    sys.addaudithook(C.audit)
    C.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and __debug__ and sys.flags.isolated and sys.flags.no_site
           and sys.flags.dont_write_bytecode and not sys.flags.optimize,
           "isolated CPython3.12 with original debug checks")
    workspace = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    repository = args.repository.resolve(strict=True)
    output = args.output.absolute()
    C.need(package == workspace and repository == workspace / ".generator-probe64-parent"
           and output == Path(os.environ["RUNNER_TEMP"]).resolve(strict=True) / OUTPUT_NAME,
           "fixed checkout and fresh output roots")
    try:
        raw, state = C.read(package / NS / "contract.json")
        C.need(re.fullmatch(r"[0-9a-f]{64}", args.contract_sha256) is not None
               and C.identity(raw)["sha256"] == args.contract_sha256,
               "workflow-pinned whole source contract")
        contract, pin = C.decode(raw), C.identity(raw)
        C.need(contract["schema"] == "heptatorch.main3908.generator-probe64.source-contract.v1"
               and contract["fixed_parent_commit"] == C.PARENT
               and contract["namespace"] == NS
               and contract["native_execution_enabled"] is False
               and os.environ["GITHUB_REPOSITORY"] == contract["repository"]
               and os.environ["GITHUB_REF"] in contract["allowed_refs"]
               and re.fullmatch(r"[0-9a-f]{40}", os.environ["GITHUB_SHA"]),
               "fixed source-only contract and official job context")
        limits = contract["source_process_limits"]
        resource.setrlimit(resource.RLIMIT_AS, (limits["address_space_bytes"],) * 2)
        resource.setrlimit(resource.RLIMIT_CPU, (limits["cpu_seconds"],) * 2)
        resource.setrlimit(resource.RLIMIT_FSIZE, (limits["maximum_output_file_bytes"],) * 2)
        if args.phase == "before":
            before(package, repository, output, contract, pin, state, C)
        elif args.phase == "compose":
            compose(package, repository, output, contract, C)
        else:
            after(package, repository, output, contract, pin, state, C)
        print(json.dumps({"status": "PASS_SOURCE_PHASE_ONLY", "phase": args.phase,
                          "qualification": "HOLD", "native_executed": False}, sort_keys=True),
              flush=True)
        return 0
    except Exception as error:
        output.mkdir(parents=True, exist_ok=True)
        failure = {"schema": "heptatorch.main3908.generator-probe64.failure.v1",
                   "status": "FAIL", "phase": args.phase,
                   "exception_type": type(error).__name__, "error": str(error),
                   "complete_traceback": traceback.format_exc(),
                   "official_context": C.environment(), "scope": C.runtime_boundary(),
                   "audit_counters": dict(C.COUNTERS)}
        name = "failure.json" if not (output / "failure.json").exists() else args.phase + "-failure.json"
        C.write(output / name, failure)
        print(failure["complete_traceback"], file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
