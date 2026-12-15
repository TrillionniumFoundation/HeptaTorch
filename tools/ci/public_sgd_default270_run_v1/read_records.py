#!/usr/bin/env python3
"""Reread every actual migrated270 record and repeat all three owned replays.

This module does not import Torch or start a candidate. The legacy267 whole
physical reader loop and all14 original refusal predicates come from the
frozen complete archive derivation. Every new owned replay uses original bytes.
"""
import json
from pathlib import Path
import sys

import core


def read_complete(repository, directory, build_sha, inherited_sha, owned_sha,
                  group, process_directory, expected_command, replay_output, context, built):
    config, frozen, entry, own_table, own_records, gate, bound = context
    report_raw = bound.bind(group / "qualification.json")
    report = json.loads(report_raw)
    core.need(report["schema"] == "heptatorch.public-state.default270-entry.v1"
        and report["status"] == "PASS_CURRENT270_WITH_THREE_REAL_PUBLIC_STATE_CONSUMERS"
        and report["prepare_only"] is False and report["error"] is None
        and report["actual_new_native_and_Torch"] is True
        and report["source_sha256"] == core.SOURCE and report["original_cases"] == 270
        and report["migrated_SGD_consumers"] == 3 and report["Version_exceptions_allowed"] == 0
        and report["default_runtime_changed"] is False and report["all35_qualification"] is False
        and report["old_public_state283"] == "PRESERVED_HISTORICAL_DIFFERENT_API"
        and report["actual_old_run64866_replayed"] is False
        and report["changed_inputs"] == report["inherited_changed"] == report["owned_changed"] == []
        and report["all_partial_outputs_preserved"] is True,
        "actual newly completed finite migration, not preparation or historical qualification")
    core.need(report["actual_orig_argv"] == expected_command
        and report["actual_argv"] == expected_command[2:],
        "the real Torch interpreter argv without rewritten execution metadata")
    process_raw = bound.bind(process_directory / "runner.json")
    runner = json.loads(process_raw)
    gate.read_runner(process_directory, runner, expected_command, bound)
    core.need(runner["timeout_seconds"] == config["process_timeout_seconds"] == 1800,
        "the original complete outer270 execution deadline")
    core.need(report["same_run_admission_before"] == built,
        "all original full SOURCE, both cold reports and actual build identity")
    actual_authority = core.authority(repository, config, entry, directory, built, bound)
    core.need(actual_authority == report["authority"], "entire same-run activation record")
    inherited_raw = bound.bind(repository / core.INHERITED / "source-contract.json", inherited_sha)
    owned_raw = bound.bind(repository / core.OWNED / "source-contract.json", owned_sha)
    core.need(core.pin(inherited_raw) == report["inherited_contract"]
        and core.pin(owned_raw) == report["owned_contract"], "both actual complete generated contracts")
    owned_table = json.loads(owned_raw)
    owned = repository / core.OWNED
    sys.path[:0] = [str(repository / core.ADAPTER), str(owned)]
    common = core.load(owned / "common.py", "common", owned_table["runtime_files"]["common.py"])
    core.need(common.ROOT == repository and common.HERE == owned
        and common.SOURCE == core.SOURCE and common.IMAGE == built["native_sha256"]
        and common.IMAGE_BYTES == built["native_bytes"], "same current owned support and real image")
    record_io = core.load(owned / "record_io.py", "record_io", owned_table["runtime_files"]["record_io.py"])
    owned_inputs = record_io.Inputs()
    admission = core.load(owned / "admission.py", "public_state_physical_owned_admission",
                          owned_table["runtime_files"]["admission.py"])
    core.need(admission.contract(owned_sha, owned_inputs) == owned_table,
        "all45 current generated sources and original unchanged predicates")
    _, bodies = gate.bind_build(directory, build_sha, bound)
    roles = entry.owned_role_admission(owned, bodies, owned_inputs)
    core.need(roles == report["owned_release_roles"], "entire thirteen actual public release roles")
    helper = core.checked_module(repository, core.ADAPTER + "/archive_adapter.py",
                                  "public_state_physical_whole_deriver", config)
    ancestry = repository / core.ADAPTER / "ancestry"
    first_proof = json.loads(core.stable(ancestry / "first-oracle-derivation.json",
                               own_table["files"]["ancestry/first-oracle-derivation.json"])[0])
    parent_oracle = core.stable(ancestry / "pytorch_oracle.parent.py",
                               own_table["files"]["ancestry/pytorch_oracle.parent.py"])[0]
    first_oracle = core.stable(ancestry / "pytorch_oracle.first.py",
                              own_table["files"]["ancestry/pytorch_oracle.first.py"])[0]
    oracle, oracle_inverse = helper.derive_oracle(parent_oracle, first_oracle, first_proof)
    old_runner = core.stable(ancestry / "run.py", own_table["files"]["ancestry/run.py"])[0]
    runner_body, runner_inverse = helper.derive_runner(old_runner)
    old_reader = core.stable(ancestry / "admission270.py",
                             own_table["files"]["ancestry/admission270.py"])[0]
    reader_body, reader_inverse = helper.derive_reader(old_reader)
    core.need(report["derived_oracle"] == core.pin(oracle)
        and report["derived_runner"] == core.pin(runner_body)
        and report["derived_physical_reader"] == core.pin(reader_body),
        "whole fixed derived sources, exact original predicates preserved")
    derivation_raw = bound.bind(group / "whole-source-derivation.json")
    derivation = json.loads(derivation_raw)
    core.need(derivation["oracle"] == oracle_inverse and derivation["runner"] == runner_inverse
        and derivation["physical_reader"] == reader_inverse
        and derivation["full_original_archive_separately_retained"] is True
        and derivation["truthful_physical_oracle_path"] is True
        and derivation["sys_orig_argv_unchanged"] is True
        and derivation["runtime_rebindings"] == [
            "prepare.owner_module", "prepare.admission_module", "prepare.source_admission"],
        "all complete source inverses and actual execution path")
    derived = group / "derived-archive"
    expected = set(derivation["derived_archive"]) | {"admission_public270.py", "pytorch_oracle.public-state.py"}
    actual = set()
    for path in derived.rglob("*"):
        state = path.lstat()
        core.need(not core.stat.S_ISLNK(state.st_mode), "no derived source aliases")
        if core.stat.S_ISDIR(state.st_mode):
            continue
        core.need(core.stat.S_ISREG(state.st_mode) and state.st_nlink == 1, "ordinary derived source")
        actual.add(path.relative_to(derived).as_posix())
    core.need(actual == expected, "entire actual generated archive population")
    for name, original in derivation["derived_archive"].items():
        core.need(core.stable(derived / name)[1] == original, "full original derived archive identity " + name)
        if name != "run.py":
            core.need(bound.bind(derived / name) == bound.bind(group / "original-archive" / name),
                "every other original archive member unchanged")
    for name, body in (("run.py", runner_body), ("pytorch_oracle.public-state.py", oracle),
                        ("admission_public270.py", reader_body)):
        core.need(bound.bind(derived / name) == body, "whole actually executed derived file " + name)
    core.need(bound.bind(group / "execution/executed-public-state-oracle.py") == oracle,
        "complete real oracle file copied before execution")
    reader = core.load(derived / "admission_public270.py", "public_state_final_record_reader", core.pin(reader_body))
    actual_report = json.loads(bound.bind(group / "execution/report.json"))
    verification = reader.qualify_public270(actual_report, build_sha, group / "execution", bound,
                                            directory / "heptatorch", replay_output)
    core.need(verification == report["physical_readback"],
        "the entire original physical-read result reproduced, including every dynamic owned record")
    core.need(verification["cases"] == 270 and verification["unchanged_consumers"] == 267
        and verification["migrated_SGD_consumers"] == 3 and verification["legacy_frames"] == 281
        and verification["refusal_pairs"] == 14 and verification["native_sessions"] == 270
        and verification["oracle_provenance_checks"] == 11 and verification["actual_Torch_reference"] is True
        and verification["original_SGD_compared_values"] == 63 and verification["original_SGD_steps"] == 18
        and verification["Version_exceptions_allowed"] == 0,
        "all270 mathematical rows, full267 legacy records and strict three-state lifetimes")
    core.rebind_record_sets(report, entry, bound, owned_inputs)
    core.need(gate.bind_build(directory, build_sha, bound)[0] == built
        and gate.contract(inherited_sha, bound) == json.loads(inherited_raw)
        and admission.contract(owned_sha, owned_inputs) == owned_table
        and entry.source_contract(config["adapter_contract"]["sha256"])[0] == own_table,
        "all whole admissions, original helper sources and candidate artifacts unchanged after replay")
    core.need(bound.recheck() == [] and owned_inputs.recheck() == [],
        "every original source and physical result unchanged through pure reread")
    return dict(schema="heptatorch.public-state.default270.full-record-reread.v1",
        status="PASS_COMPLETE_CURRENT270_PUBLIC_STATE_RECORDS",
        actual_entry_report=core.pin(report_raw), actual_runner=core.pin(process_raw),
        source_derivation=core.pin(derivation_raw), complete_comparison=verification,
        actual_authority=actual_authority, all_inherited_inputs=bound.records,
        all_owned_inputs=owned_inputs.records, all_entry_inputs=report["inputs"],
        native_executed=False, Torch_executed=False, old64866_replayed=False,
        old283_history="PRESERVED_DIFFERENT_API", Version_exceptions_allowed=0)
