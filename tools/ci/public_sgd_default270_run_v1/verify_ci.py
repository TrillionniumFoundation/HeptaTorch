#!/usr/bin/env python3
"""Bind the finite default270 migration's sources and physical results.

This reader never starts native or Torch. The two existing complete parent
source readers run in separate real cold-Python processes. Their source and
artifact predicates are unchanged; this gate binds their actual result files.
"""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core


def old_source_record(current):
    values = current["physical"]
    return dict(bytes=current["bytes"], sha256=current["sha256"],
        git_blob_sha1=current["git_blob_sha1"], mode=core.stat.S_IMODE(values[3]),
        physical=[values[0], values[1], values[3], values[2], values[5], values[6], values[4]])


def parent_sources(repository, root, config, kind, phase, expected_config_sha256, frozen):
    role = config["parents"][kind]
    path = root / "source-checks" / (kind + "-" + phase + ".json")
    raw, record = core.stable(path)
    result = json.loads(raw)
    wanted_argv = [str(repository / core.OUTER / "read_sources.py"),
        "--repository", str(repository), "--root", str(root),
        "--expected-config-sha256", expected_config_sha256,
        "--kind", kind, "--phase", phase]
    core.need(result["schema"] == "heptatorch.public-state.default270.parent-source-proof.v1"
        and result["status"] == "PASS_COMPLETE_ORIGINAL_PARENT_SOURCE" and result["phase"] == phase
        and result["argv"] == wanted_argv
        and result["orig_argv"][1:] == ["-I", "-S", "-B"] + wanted_argv
        and result["native_executed"] is False and result["Torch_executed"] is False,
        "full actual original source-reader result and truthful argument suffix")
    complete = result["complete"]
    core.need(complete["schema"] == "heptatorch.public-state.default270.parent-source-read.v1"
        and complete["kind"] == kind and complete["current_fixed_sources"] == frozen
        and complete["native_executed"] is False and complete["Torch_executed"] is False,
        "same complete fixed sources in both isolated original source readers")
    parent = complete["parent_complete"]
    core.need(parent["source_count"] == role["complete_generated_source_count"]
        and parent["native_executed"] is False and parent["Torch_executed"] is False,
        "entire87 or172 current whole source count")
    prepared, prepared_record = core.stable(root / (kind + "-preparation.json"))
    core.need(prepared_record == complete["original_preparation"]
        and json.loads(prepared)["derivation"] == parent["exact_generated_derivation"],
        "entire actual source preparation record")
    for name, expected in parent["complete_records"].items():
        current = core.stable(repository / name)[1]
        core.need(old_source_record(current) == expected,
            "all original seven physical source identity words without rounding: " + name)
    population = set()
    for member in (repository / role["package"]).rglob("*"):
        state = member.lstat()
        core.need(not core.stat.S_ISLNK(state.st_mode), "no prepared source aliases")
        if core.stat.S_ISDIR(state.st_mode):
            continue
        core.need(core.stat.S_ISREG(state.st_mode) and state.st_nlink == 1,
            "ordinary complete prepared source population")
        population.add(member.relative_to(repository).as_posix())
    declared = {name for name in parent["complete_records"] if name.startswith(role["package"] + "/")}
    core.need(population == declared and len(declared) == role["generated_members"],
        "all and only the original ten or45 prepared members")
    if phase == "after":
        previous = json.loads(core.stable(root / "source-checks" / (kind + "-before.json"))[0])
        core.need(previous["complete"] == complete,
            "every complete parent source result equals its original before proof")
    return dict(report=record, complete=complete)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--expected-config-sha256", required=True)
    parser.add_argument("--phase", choices=("initial", "before", "after"), required=True)
    args = parser.parse_args()
    core.need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
        and sys.dont_write_bytecode and sys.version_info[:2] == (3, 12),
        "real unchanged isolated cold Python3.12 source/record verifier")
    repository, root = args.repository.absolute(), args.root.absolute()
    core.need(repository.resolve(strict=True) == repository
        and root.parent.resolve(strict=True) == root.parent and not root.is_relative_to(repository),
        "canonical repository and independent actual result root")
    config, frozen = core.inputs(repository, args.expected_config_sha256)
    if args.phase == "initial":
        core.need(not os.path.lexists(root), "fresh result namespace")
        for role in config["parents"].values():
            core.need(not os.path.lexists(repository / role["package"]),
                "both generated namespaces must be absent before actual SOURCE and cold")
        root.mkdir()
        (root / "source-checks").mkdir()
        core.put(root / "initial-inputs.json", core.encode(frozen), 0o600)
        print(json.dumps(dict(status="PASS_DEFAULT270_COMPLETE_INITIAL_SOURCES",
            source_count=frozen["source_count"], Python_AST=len(frozen["Python_AST_and_compile_only"]),
            native_executed=False, Torch_executed=False), sort_keys=True), flush=True)
        return 0
    core.need(root.resolve(strict=True) == root
        and json.loads(core.stable(root / "initial-inputs.json")[0]) == frozen,
        "all initial fixed source bytes and metadata unchanged")
    proofs = {kind: parent_sources(repository, root, config, kind, args.phase,
                                   args.expected_config_sha256, frozen)
              for kind in ("inherited", "owned")}
    activations = {}
    generated_sources = {}
    for kind, role in config["parents"].items():
        activations[kind] = json.loads(core.stable(
            repository / role["package"] / "candidate-binding.json")[0])
        for member in (repository / role["package"]).rglob("*"):
            if member.is_file():
                name = member.relative_to(repository).as_posix()
                generated_sources[name] = core.stable(member)[1]
    fields = ("state", "repository", "formal_source", "first", "second", "pair_path",
              "source", "actual_elf", "complete_receipts", "functions", "units_per_build",
              "dual_compile_link_processes", "complete_artifacts")
    authority = {name: activations["inherited"][name] for name in fields}
    core.need(all(activations["owned"][name] == value for name, value in authority.items())
        and authority["state"] == "BOUND_FROM_COMPLETE_SAME_RUN_2090_SOURCE_AND_DUAL_COLD"
        and authority["functions"] == 2090 and authority["units_per_build"] == 38
        and authority["dual_compile_link_processes"] == 78 and authority["complete_artifacts"] == 120
        and authority["source"] == config["candidate_source"]
        and authority["repository"] == str(repository)
        and authority["formal_source"] == str(root / "formal/source")
        and authority["first"] == str(root / "formal/first")
        and authority["second"] == str(root / "formal/second")
        and authority["pair_path"] == str(root / "formal/pair.json")
        and len(generated_sources) == 55,
        "both entire actual SOURCE and two cold builds activate the same finite entry")
    source_state = dict(schema="heptatorch.public-state.default270.complete-sources.v1",
        fixed=frozen, generated=generated_sources, actual_authority=authority,
        complete_fixed_count=frozen["source_count"], generated_count=55,
        original_inherited_source_count=87, original_owned_source_count=172,
        numerical_qualification_transferred=False)
    if args.phase == "before":
        for name in ("oracle", "qualification", "source-inputs-before.json", "postcheck.json",
                     "post-read.json", "post-replay"):
            core.need(not os.path.lexists(root / name), "new execution or postcheck output " + name)
        core.put(root / "source-inputs-before.json", core.encode(source_state), 0o600)
        print(json.dumps(dict(status="PASS_BOTH_ACTUAL_PARENT_SOURCES_DEFAULT270_UNEXECUTED",
            fixed_sources=frozen["source_count"], generated_sources=55, functions=2090,
            units=38, artifacts=120, actual_native=authority["actual_elf"],
            native_executed=False, Torch_executed=False), sort_keys=True), flush=True)
        return 0
    errors = []
    result = dict(schema="heptatorch.public-state.default270.complete-postcheck.v1", status="RUNNING",
        argv=list(sys.argv), orig_argv=list(sys.orig_argv), source_state=source_state,
        original_parent_proofs=proofs, Version_exceptions_allowed=0,
        original_public_state283="PRESERVED_HISTORICAL_DIFFERENT_API",
        default_application_changed=False, all35_qualification=False, other34_groups_transferred=False,
        native_executed=False, Torch_executed=False, old64866_replayed=False)
    try:
        core.need(json.loads(core.stable(root / "source-inputs-before.json")[0]) == source_state,
            "all fixed and55 generated sources unchanged from before to after")
        raw, qualification_record = core.stable(root / "qualification/qualification.json")
        qualification = json.loads(raw)
        pure_raw, pure_record = core.stable(root / "post-read.json")
        pure = json.loads(pure_raw)
        core.need(qualification["schema"] == pure["schema"]
            == "heptatorch.public-state.default270.supervised.v1"
            and qualification["status"] == "PASS_SUPERVISED_CURRENT270_PUBLIC_STATE_MIGRATION"
            and qualification["phase"] == "execute"
            and qualification["native_started"] is True and qualification["Torch_started"] is True
            and pure["status"] == "PASS_PURE_CURRENT270_PUBLIC_STATE_REREAD"
            and pure["phase"] == "reread" and pure["native_started"] is False and pure["Torch_started"] is False
            and pure["original_supervised_report"] == core.pin(raw)
            and qualification["physical_readback"] == pure["physical_readback"]
            and qualification["comparison"] == pure["comparison"]
            and qualification["runner"] == pure["runner"]
            and qualification["command"] == pure["command"],
            "one actual migrated run and its complete independent pure replay")
        for observed in (qualification, pure):
            core.need(observed["error"] is None and observed["changed_inputs"] == []
                and observed["source_inputs_before"] == observed["source_inputs_after"] == frozen
                and observed["actual_authority"] == authority
                and observed["Version_exceptions_allowed"] == 0
                and observed["old64866_replayed"] is False
                and observed["all35_qualification"] is False
                and observed["default_application_changed"] is False,
                "complete unchanged actual execution and finite qualification scope")
        compared = qualification["comparison"]
        core.need(compared["cases"] == 270 and compared["unchanged_consumers"] == 267
            and compared["migrated_SGD_consumers"] == 3 and compared["legacy_frames"] == 281
            and compared["refusal_pairs"] == 14 and compared["native_sessions"] == 270
            and compared["oracle_provenance_checks"] == 11
            and compared["actual_Torch_reference"] is True
            and compared["original_SGD_compared_values"] == 63
            and compared["original_SGD_steps"] == 18
            and compared["Version_exceptions_allowed"] == 0,
            "all mathematical values, actual lifetimes and original failures strictly retained")
        result.update(qualification=qualification_record, physical_reread=pure_record,
            comparison=compared, actual_authority=authority)
    except BaseException as caught:
        traceback.print_exc(file=sys.stderr)
        errors.append(dict(type=type(caught).__name__, message=str(caught), traceback=traceback.format_exc()))
    current = core.inputs(repository, args.expected_config_sha256)[1]
    if current != frozen:
        errors.append(dict(stage="final-whole-sources", error="complete source identity changed"))
    result.update(errors=errors,
        status="PASS_DEFAULT270_REAL_RETURNED_STATE_AND_ALL_ORIGINAL_MATH" if not errors
               else "FAIL_DEFAULT270_POSTCHECK",
        all_original_partial_results_retained=True)
    core.put(root / "postcheck.json", core.encode(result), 0o600)
    print(json.dumps({name: result[name] for name in
        ("schema", "status", "Version_exceptions_allowed", "original_public_state283",
         "default_application_changed", "all35_qualification", "native_executed",
         "Torch_executed", "old64866_replayed", "errors")}, sort_keys=True), flush=True)
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
