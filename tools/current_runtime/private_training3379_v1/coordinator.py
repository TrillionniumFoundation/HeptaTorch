#!/usr/bin/env python3
"""Reconstruct both fixed parents from complete Git inputs, export them, then construct the source-only3379 union."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[2]
FIXED_COMMIT = "137438748dd3aef7f19f4b908606554e713de928"
GRAFT_ID = {"bytes":31685,"sha256":"26d2ff2930bd9c447ae4d3fc99473e40282e927d2a855045bf19717473740c1b"}
PLAN_ID = {"bytes":14984,"sha256":"3515b43b6c53431e5a52261bd2643c09b3ce18616a8f2a6b4b24b6b1cebb8ec7"}
TRANSPORT_PATH = "tools/explicit2492_short32_failure_recovery_v1/recover.py"
TRANSPORT_ID = {"bytes":51045,"sha256":"b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"}
MAXIMUM_INLINE_CHARACTERS = 16777216

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical complete source input")
    before = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete source file")
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, name) == getattr(after, name) for name in fields),
         "complete original physical bytes stable through EOF")
    if expected is not None:
        need(pin(raw) == expected, "whole fixed source identity: " + str(path))
    return raw

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(read(path) == raw, "entire independent report readback")
    return pin(raw)

def module(path, name, expected):
    raw = read(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(read(path) == raw, "complete trusted current source module unchanged")
    return value

def current_sources(output):
    ledger_raw = read(HERE / "source-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.private-training3379.complete-current-source-pins.v1"
         and ledger["fixed_original_commit"] == FIXED_COMMIT,
         "complete source-only current package")
    namespace = HERE.relative_to(ROOT).as_posix()
    required = {namespace + "/" + name for name in ("coordinator.py", "graft.py", "merge-plan.json",
                "inputs-lock.json", "README.md", "original-input-receipt.json")}
    required.add(TRANSPORT_PATH)
    need(set(ledger["current_sources"]) == required, "complete exact current source population")
    current = {}
    for relative, expected in ledger["current_sources"].items():
        source = ROOT / relative
        raw = read(source, expected)
        current[str(source)] = expected
        destination = output / "current-sources" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(raw)
        need(read(destination) == raw, "every complete current source retained")
        if relative.endswith(".py"):
            compile(raw, str(source), "exec", dont_inherit=True, optimize=0)
    need(ledger["current_sources"][HERE.relative_to(ROOT).as_posix() + "/graft.py"] == GRAFT_ID
         and ledger["current_sources"][HERE.relative_to(ROOT).as_posix() + "/merge-plan.json"] == PLAN_ID
         and ledger["current_sources"][TRANSPORT_PATH] == TRANSPORT_ID,
         "entire new constructor, full plan and unchanged original transport helper")
    for relative in (HERE.relative_to(ROOT).as_posix() + "/source-edits.json",
                     ".github/workflows/hia-private-training3379-source.yml"):
        raw = read(ROOT / relative)
        current[str(ROOT / relative)] = pin(raw)
        destination = output / "current-sources" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(raw)
        need(read(destination) == raw, "whole current workflow and source ledger retained")
    workflow = json.loads(read(ROOT / ".github/workflows/hia-private-training3379-source.yml"))
    need(workflow["permissions"] == {"contents":"read","actions":"read"}
         and set(workflow["jobs"]) == {"source"} and len(workflow["jobs"]["source"]["steps"]) == 7
         and workflow["jobs"]["source"]["timeout-minutes"] == 60,
         "one bounded read-only source workflow with the two explicit checkouts")
    need(workflow["jobs"]["source"]["steps"][2]["with"]["ref"] == FIXED_COMMIT,
         "original source checkout is bound to its actual immutable commit")
    save(output / "complete-current-inputs.json", current)
    return current

def fixed_inputs(fixed, output, plan):
    raw = read(HERE / "inputs-lock.json", plan["complete_original_input_lock"])
    lock = json.loads(raw)
    need(lock["fixed_commit"] == FIXED_COMMIT and len(lock["files"]) == 960,
         "all955 original fixed inputs and the five original top-level locks")
    actual = {}
    for relative, expected in lock["files"].items():
        path = fixed / relative
        source = read(path, expected)
        need(path.is_relative_to(fixed), "whole original input remains in the fixed checkout")
        actual[str(path)] = expected
        destination = output / "fixed-original-sources" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(source)
        need(read(destination) == source, "each complete original input retained independently")
    save(output / "complete-fixed-inputs.json", dict(fixed_commit=FIXED_COMMIT,
        complete_files=actual, full_file_count=960, complete_bytes=sum(row["bytes"] for row in actual.values()),
        all_full_bytes_verified=True, all_full_bytes_retained=True))
    return lock, actual

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3,12), "unoptimized isolated CPython3.12 -I -S -B")
    arguments = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    arguments.add_argument("--fixed-checkout", type=Path, required=True)
    arguments.add_argument("--output", type=Path, required=True)
    args = arguments.parse_args()
    fixed = args.fixed_checkout.resolve(strict=True)
    output = args.output.absolute()
    temporary = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    need(output == output.resolve() and output.is_relative_to(temporary)
         and not output.is_relative_to(fixed) and not output.exists() and not output.is_symlink(),
         "one fresh source-only directory outside the immutable checkout")
    output.mkdir(parents=True)
    evidence = output / "evidence"
    evidence.mkdir()
    started = time.monotonic()
    execution = dict(schema="heptatorch.private-training3379.source-only-reconstruction.execution.v1",
        status="FAIL_COMPLETE_PARENT_RECONSTRUCTION_OR_3379_SOURCE",
        current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
        fixed_original_commit=FIXED_COMMIT, stages=[], complete_exported_streams=[],
        complete_encoded_characters=0, complete_fixed_parents_reconstructed=False,
        complete_fixed_parent_streams_exported=False, complete3379_source_constructed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        existing3368_native_F64SGD56_reference108_replayed=False,
        previous_parent_qualification_transferred=False, original_source_producers_modified=False,
        original600_and2400_second_child_limits_changed=False,
        original3150_memory_disk_output_reserves_changed=False,
        default_runtime_changed=False, full_pytorch_rewrite_complete=False, public_qualification="HOLD")
    failed = False
    try:
        current = current_sources(evidence)
        plan = json.loads(read(HERE / "merge-plan.json", PLAN_ID))
        lock, originals = fixed_inputs(fixed, evidence, plan)
        process_path = fixed / "tools/current_runtime/unified_profiles_r126_v1/process.py"
        process = module(process_path, "private_training3379_original_complete_process",
                         lock["files"]["tools/current_runtime/unified_profiles_r126_v1/process.py"])
        transport = module(ROOT / TRANSPORT_PATH, "private_training3379_original_complete_byte_transport", TRANSPORT_ID)
        def phase(label, script, argv, seconds, report_path, expected_status, source_path, expected_source, functions):
            need(seconds in (600,2400), "only original source-child timeout values")
            if script.is_relative_to(fixed):
                relative = script.relative_to(fixed).as_posix()
                read(script, lock["files"][relative])
            else:
                need(script == HERE / "graft.py", "only the one new constructor outside fixed sources")
                read(script, GRAFT_ID)
            logs = output / "processes" / label
            logs.mkdir(parents=True, exist_ok=False)
            command = [sys.executable, "-I", "-S", "-B", str(script), *map(str, argv)]
            save(logs / "request.json", dict(argv=command, cwd=str(fixed), timeout_seconds=seconds,
                source_only=True, native_compiler_or_HIA_execution_requested=False))
            terminal = process.execute(command, logs, seconds, cwd=fixed, mirror_stderr=True)
            save(logs / "terminal.json", terminal)
            entry = dict(name=label, complete_request=pin(read(logs / "request.json")),
                         complete_terminal=pin(read(logs / "terminal.json")), terminal=terminal)
            execution["stages"].append(entry)
            for channel in ("stdout","stderr"):
                need(pin(read(logs / ("runner." + channel))) ==
                     dict(bytes=terminal[channel + "_bytes"], sha256=terminal[channel + "_sha256"]),
                     "all complete process output bytes and both EOF identities: " + label)
            need(terminal["started"] and terminal["exit_code"] == 0 and terminal["stdout_EOF"] and terminal["stderr_EOF"]
                 and terminal["stderr_bytes"] == 0
                 and not any(terminal.get(name) for name in ("timed_out","execution_error","forced_cleanup",
                     "cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),
                 "every original complete process predicate: " + label)
            report_raw = read(report_path)
            report = json.loads(report_raw)
            source = read(source_path, expected_source)
            need(report["status"] == expected_status and report["functions"] == functions
                 and report["source"] == pin(source), "complete original source and admission: " + label)
            entry.update(complete_source=pin(source), complete_report=pin(report_raw), report_path=str(report_path))
            print(json.dumps(dict(status="COMPLETE_SOURCE_CONSTRUCTION_PHASE", phase=label,
                source=pin(source), functions=functions, complete_report=pin(report_raw),
                native_executed=False, public_qualification="HOLD"), sort_keys=True), flush=True)
            return report
        def emit(member, path, role, expected=None):
            raw = read(path, expected)
            rows = transport.binary_chunks(member, raw, role)
            count = sum(len(row["encoded"]) for row in rows)
            need(execution["complete_encoded_characters"] + count <= MAXIMUM_INLINE_CHARACTERS,
                 "all complete original source streams fit the fixed16MiB inline bound; no stream truncated")
            receipt = dict(member=member, role=role, complete_identity=pin(raw),
                           compressed_identity=rows[0]["compressed_identity"], chunks=len(rows),
                           encoded_characters=count, all12_original_chunk_fields_preserved=True)
            for row in rows:
                print(json.dumps(row, sort_keys=True, separators=(",",":")), flush=True)
            execution["complete_exported_streams"].append(receipt)
            execution["complete_encoded_characters"] += count
            return receipt

        root = fixed / "tools/current_runtime"
        private = output / "private3335"
        phase("complete-original3335", root / "portable3335_r138_v1/compose.py",
            ["--output", private], 2400, private / "source-admission.json", "PASS_COMPLETE_CHECKOUT_SOURCE",
            private / "aggregate.hepta", plan["parents"]["private3335"], 3335)
        retained = output / "original3150"
        original3150 = dict(bytes=10302012, sha256="c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3")
        phase("complete-original3150-source-only", root / "current_f64_retained_optimizer_checkout_v1/build.py",
            ["--project", fixed, "--source-only", "--output", retained], 2400,
            retained / "report.json", "PASS_CHECKOUT_SOURCE_ONLY", retained / "source/aggregate.hepta", original3150, 3150)
        source3150 = retained / "source/aggregate.hepta"
        ancestors = retained / "ancestors"
        old = {name: retained / ("parent" + name) / "aggregate.hepta"
               for name in ("3131","3143","3146","3147")}
        common_args = ["--parent3125", ancestors / "3125.hepta",
            "--chain-parent", ancestors / "3118.hepta", "--saved-donor", ancestors / "3061.hepta",
            "--seed-parent", ancestors / "2812.hepta", "--base3112", ancestors / "3112.hepta"]
        training_common = ["--parent3147", old["3147"], "--parent3146", old["3146"],
                           "--parent3143", old["3143"], "--parent3131", old["3131"], *common_args]
        produced = {}
        small = [
            ("empty3152", "current_f64_sgd_empty_v1", 3152,
             dict(bytes=10305105, sha256="281c6a06c73978cab0b4c4bd7c2aebb9495ba66ac76fdeb0337b6ead815152e3")),
            ("strided3151", "current_f64_sgd_strided_v1", 3151,
             dict(bytes=10302617, sha256="3093c9717719a0eca3552d2f087e12e606030e7fad6613fd6b2140d2a3548b00")),
            ("parameterNaN3151", "current_f64_sgd_parameter_nan_v1", 3151,
             dict(bytes=10303788, sha256="23586dda1812e468f875b2cff0e9face38bb750874d0ea7726cd7db248249063"))]
        for label, namespace, functions, expected in small:
            target = output / label
            phase(label, root / namespace / "compose.py",
                ["--parent", source3150, *training_common, "--output", target], 600,
                target / "source-admission.json", "PASS_COMPLETE_SOURCE_INVERSE",
                target / "aggregate.hepta", expected, functions)
            produced[label] = target / "aggregate.hepta"
        binary = output / "binary3161"
        phase("binary3161", root / "f64_binary_ad_v1/compose.py",
            ["--parent", old["3147"], "--parent3146", old["3146"], "--parent3143", old["3143"],
             "--parent3131", old["3131"], *common_args, "--output", binary], 600,
            binary / "source-admission.json", "PASS_COMPLETE_SOURCE_INVERSE", binary / "aggregate.hepta",
            dict(bytes=10346908, sha256="b67fb776f1e55ed7529b75dd6a83303a006916c324d47f57949f3a417ad693eb"), 3161)
        union_args = ["--strided-source", produced["strided3151"], "--binary-source", binary / "aggregate.hepta",
                      "--parent3150", source3150, *training_common]
        union3167 = output / "union3167"
        phase("union3167", root / "f64_training_union_v1/compose.py",
            ["--parent", produced["empty3152"], *union_args, "--output", union3167], 600,
            union3167 / "source-admission.json", "PASS_COMPLETE_SOURCE_INVERSE", union3167 / "aggregate.hepta",
            dict(bytes=10354807, sha256="78da6325064c97f3626aafeb6baf564feae41c0ddfccdd348bf5bf4fd07d1e88"), 3167)
        union3168 = output / "union3168"
        phase("union3168", root / "f64_training_union_v2/compose.py",
            ["--parent", union3167 / "aggregate.hepta", "--parameter-nan-source", produced["parameterNaN3151"],
             "--parent3152", produced["empty3152"], *union_args, "--output", union3168], 600,
            union3168 / "source-admission.json", "PASS_COMPLETE_SOURCE_INVERSE", union3168 / "aggregate.hepta",
            dict(bytes=10356583, sha256="d3d3815178172ee96f92abf9bfb8eac4462a744469c4b09ba7c9c385dc2d4a09"), 3168)
        common3227 = private / "predecessor3324/baseline3294/common3227/aggregate.hepta"
        joint3324 = private / "predecessor3324/aggregate.hepta"
        read(common3227, plan["parents"]["common3227"])
        read(joint3324, plan["parents"]["joint3324"])
        union3271 = output / "union3271"
        phase("union3271", root / "f64_training_rankn_union_v1/compose.py",
            ["--base", ancestors / "3112.hepta", "--training", union3168 / "aggregate.hepta",
             "--rankn", common3227, "--output", union3271], 600,
            union3271 / "source-admission.json", "PASS_COMPLETE_TRAINING_RANKN3271_SOURCE_ONLY",
            union3271 / "aggregate.hepta", plan["parents"]["training3271"], 3271)
        union3368 = output / "union3368"
        phase("union3368", root / "f64_training_joint3368_v2/compose.py",
            ["--base", common3227, "--training", union3271 / "aggregate.hepta", "--rankn", joint3324,
             "--output", union3368], 600, union3368 / "source-admission.json",
            "PASS_COMPLETE_TRAINING_JOINT3368_SOURCE_ONLY",
            union3368 / "aggregate.hepta", plan["parents"]["training3368"], 3368)
        parent_paths = dict(private3335=private / "aggregate.hepta", training3368=union3368 / "aggregate.hepta",
                           joint3324=joint3324, training3271=union3271 / "aggregate.hepta", common3227=common3227)
        execution["complete_fixed_parents_reconstructed"] = True
        # Export all fixed original whole sources before any new3379 check can fail.
        for name, path in parent_paths.items():
            emit("parents/" + name + ".hepta", path, "complete-fixed-original-parent-source", plan["parents"][name])
        execution["complete_fixed_parent_streams_exported"] = True
        save(evidence / "complete-original-parent-export.json",
             dict(parents=plan["parents"], streams=execution["complete_exported_streams"],
                  every_source_exported_before_new_constructor=True, new3379_source_generated=False,
                  compiler_executed=False, native_executed=False, Torch_executed=False, public_qualification="HOLD"))
        candidate = output / "candidate3379"
        argv = ["--fixed-checkout", fixed]
        for name, path in parent_paths.items():
            argv.extend(("--" + name, path))
        argv.extend(("--output", candidate))
        report = phase("new-source3379", HERE / "graft.py", argv, 600,
            candidate / "source-admission.json", "PASS_COMPLETE_PRIVATE_VERSION_AND_TRAINING3379_SOURCE_ONLY",
            candidate / "aggregate.hepta", None, 3379)
        execution["complete3379_source_constructed"] = True
        execution["complete3379_source"] = report["source"]
        emit("candidate3379/aggregate.hepta", candidate / "aggregate.hepta",
             "complete-new-private-training-source", report["source"])
        for filename, role in (
            ("source-admission.json", "complete-new-private-training-source-admission"),
            ("complete-two-parent-source-inverses.json", "complete-two-parent-source-inverses"),
            ("complete-transitive-source-closure.json", "complete-private-transitive-source-closure")):
            emit("candidate3379/" + filename, candidate / filename, role)
        for absolute, expected in {**current, **originals}.items():
            read(Path(absolute), expected)
        final = dict(schema="heptatorch.private-training3379.complete-source-only-construction.v1",
            status="PASS_COMPLETE_FIXED_PARENTS_AND_NEW3379_SOURCE_ONLY",
            fixed_original_commit=FIXED_COMMIT, whole_original_inputs=960, original_input_bytes=31409200,
            parents=plan["parents"], source=report["source"], functions=3379,
            complete_new_source_admission=pin(read(candidate / "source-admission.json")),
            complete_processes=execution["stages"], all_complete_current_and_original_inputs_unchanged=True,
            all_five_original_parent_sources_exported_before_new_check=True,
            all600_and2400_second_child_limits_unchanged=True, original3150_resource_profile_unchanged=True,
            complete_source_export_before_final_inventory=list(execution["complete_exported_streams"]),
            compiler_executed=False, native_executed=False, Torch_executed=False,
            existing3368_native_F64SGD56_reference108_replayed=False,
            previous_numerical_or_atomicity_qualification_transferred=False,
            default_runtime_changed=False, full_pytorch_rewrite_complete=False, public_qualification="HOLD")
        save(evidence / "complete-source-construction.json", final)
        emit("complete-source-construction.json", evidence / "complete-source-construction.json",
             "complete-source-only-construction-receipt")
        inventory = dict(schema="heptatorch.private-training3379.complete-source-export-inventory.v1",
            complete_stream_count_including_this_inventory=11,
            complete_streams_before_this_inventory=list(execution["complete_exported_streams"]),
            fixed_inline_limit=MAXIMUM_INLINE_CHARACTERS, any_raw_stream_truncated=False,
            original_parent_sources_reconstructed_and_exported=True, current_source_generated_and_exported=True,
            native_or_numerical_qualification_claimed=False, public_qualification="HOLD")
        save(evidence / "complete-source-export-inventory.json", inventory)
        emit("complete-source-export-inventory.json", evidence / "complete-source-export-inventory.json",
             "complete-source-only-export-inventory")
        need(len(execution["complete_exported_streams"]) == 11 and len(execution["stages"]) == 11,
             "all eleven complete source phases and all eleven complete original-byte streams")
        execution["status"] = "PASS_COMPLETE_FIXED_PARENTS_AND_NEW3379_SOURCE_EXPORT_ONLY"
        print(json.dumps(execution, sort_keys=True, separators=(",",":")), flush=True)
    except BaseException as error:
        failed = True
        execution["failure"] = dict(type=type(error).__name__, message=str(error), complete_traceback=traceback.format_exc())
        raise
    finally:
        execution["elapsed_seconds"] = time.monotonic() - started
        try:
            save(output / "current-source-execution.json", execution)
        except BaseException:
            if not failed:
                raise
            traceback.print_exc(file=sys.stderr)

if __name__ == "__main__":
    main()
