"""Archive all complete attempted native evidence and inputs, preserving earlier failures and the original archive/readback programs."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "56fa893ae88835a6adbebb3d5be32a05245c5b7a96b31a8ceebb97ac31f48f13":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("public32_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

import argparse
import os
import traceback


def inspect_inputs(base, contract):
    observed, failures = {}, []
    for root, group in ((base, "base_inputs"), (HERE, "local_inputs"), (common.ROOT, "repository_inputs")):
        for name, expected in contract[group].items():
            path = common.relative(root, name)
            try:
                raw, fact = read(path)
                observed[str(path)] = dict(expected=expected, actual=identity(raw), file=fact,
                                          whole_identity_equal=identity(raw) == expected)
                if identity(raw) != expected:
                    failures.append(dict(path=str(path), reason="whole identity differs"))
            except BaseException as error:
                failures.append(dict(path=str(path), type=type(error).__name__, reason=str(error)))
    return dict(schema="heptatorch.public32.prearchive-whole-input-observation.v1",
                complete_observed_inputs=observed, input_failures=failures,
                qualification="transport-only", earlier_failure_conclusions_changed=False)


def execute(root, base, output, contract, contract_sha):
    output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.public32.complete-native-archive-transport.v1",
                  status="IN_PROGRESS", qualification="transport-only",
                  numerical_or_runtime_success_inferred=False, earlier_failure_conclusions_changed=False,
                  runtime_qualified=False, full_pytorch_rewrite_complete=False)
    save(output / "result.json", result)
    try:
        contract_raw, contract_fact = read(HERE / "contract.json")
        need(identity(contract_raw)["sha256"] == contract_sha and decode(contract_raw) == contract,
             "exact committed contract identity provided by the pinned workflow")
        inputs = common.Inputs()
        helpers = {
            "tests/current_runtime_process.py": dict(bytes=9586, sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),
            "tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py": dict(bytes=47620, sha256="17456ce937635a5fe69ab15e16153a3108ba4ed94ee6aea451f0b39e6f609810"),
            "tools/archive_evidence.py": dict(bytes=10190, sha256="5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796"),
            "tools/current_runtime/nested_options_logical_v1/archive_check.py": dict(bytes=11302, sha256="7d40f61924b2963d7e0fe9a0f0ecbf2f94c72ec1b1be44ff1b4a4f25f2c6a8e8"),
        }
        for path, expected in helpers.items():
            need(contract["base_inputs"][path] == expected, "unchanged original complete archive and supervision interfaces")
            inputs.read(base / path, expected)
        supervisor = inputs.module(base / "tests/current_runtime_process.py",
                                   "public32_archive_original_supervisor", helpers["tests/current_runtime_process.py"])
        old = inputs.module(base / "tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py",
                           "public32_archive_original_receipt_checks",
                           helpers["tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py"])
        root.mkdir(parents=True, exist_ok=True)
        need(root.resolve(strict=True) == root and output.resolve(strict=True) == output,
             "canonical disjoint actual evidence and transport output")
        need(root != output and root not in output.parents and output not in root.parents,
             "archive output and its running logs cannot mutate the selected actual evidence tree")
        inspected = inspect_inputs(base, contract)
        need(not (root / "prearchive-input-observation.json").exists(), "never overwrite an earlier archive attempt")
        save(root / "prearchive-input-observation.json", inspected)
        result["prearchive_input_observation"] = identity(read(root / "prearchive-input-observation.json")[0])
        result["fixed_input_failures_retained"] = inspected["input_failures"]
        if (root / "run.json").is_file():
            run = decode(read(root / "run.json")[0])
            result["actual_run_status"] = run.get("status")
            result["earlier_failed_phases"] = run.get("failed_phases", [])
        else:
            result["actual_run_status"] = "NO_ACTUAL_STAGE_REGISTRY"
            result["earlier_failed_phases"] = []
        roots = {"current": str(common.ROOT), "base": str(base), "actual": str(root.parent)}
        includes = ["actual/" + root.name,
                    "current/" + str(HERE.relative_to(common.ROOT)),
                    "current/" + contract["workflow_path"]]
        includes += ["current/" + path for path in sorted(contract["repository_inputs"])]
        includes += ["base/" + path for path in sorted(contract["base_inputs"])]
        need(len(includes) == len(set(includes)), "each complete input selected once without overlap")
        root_args = [item for label, path in roots.items() for item in ("--root", label + "=" + path)]
        bundle = output / "bundle"
        argv = [sys.executable, "-I", "-S", "-B", str(base / "tools/archive_evidence.py"),
                "--output", str(bundle)] + root_args
        argv += [item for name in includes for item in ("--include", name)]
        directory = output / "processes/archive"
        directory.mkdir(parents=True)
        receipt = supervisor.execute(argv, directory, contract["outer_phase_timeout_seconds"], cwd=base)
        result["complete_original_archive_receipt"] = receipt
        old.check_receipt(receipt, directory)
        need(receipt["argv"] == argv and receipt["timeout_seconds"] == 1800,
             "actual complete original archiver process and unchanged phase timeout")
        manifest = decode(read(bundle / "manifest.json")[0])
        need(manifest["requested_inputs"] == includes and manifest["source_roots"] == roots
             and manifest["qualification"] == "transport-only",
             "whole actual archive manifest includes every requested source and actual evidence tree")
        selected = ["actual/" + root.name + "/" + path for path in (
            "toolchain/hepta-stack-budget/native/stack-module-compiler",
            "linker32/generator-session-linker32",
            "linker16/generator-session-linker-image16",
            "cold/a/native/heptatorch", "cold/b/native/heptatorch")]
        argv = [sys.executable, "-I", "-S", "-B",
                str(base / "tools/current_runtime/nested_options_logical_v1/archive_check.py"),
                "--bundle", str(bundle)] + root_args
        argv += [item for name in selected for item in ("--member", name)]
        argv += ["--output", str(output / "complete-archive-readback.json")]
        directory = output / "processes/readback"
        directory.mkdir(parents=True)
        receipt = supervisor.execute(argv, directory, contract["outer_phase_timeout_seconds"], cwd=base)
        result["complete_original_readback_receipt"] = receipt
        old.check_receipt(receipt, directory)
        need(receipt["argv"] == argv and receipt["timeout_seconds"] == 1800,
             "actual entire original archive readback command and unchanged phase timeout")
        checked = decode(read(output / "complete-archive-readback.json")[0])
        need(checked["status"] == "PASS_COMPLETE_SEQUENTIAL_ARCHIVE_READBACK"
             and checked["all_declared_member_payloads_and_modes_verified"] is True
             and checked["selected_native_original_bytes_hashes_modes_and_extents_equal"] is True
             and checked["single_sequential_archive_readback_pass"] is True
             and checked["earlier_failure_conclusions_changed"] is False
             and checked["native_executed"] is False and checked["runtime_qualified"] is False
             and checked["full_pytorch_rewrite_complete"] is False,
             "all original complete archive payload, permission, extent and native byte readback gates")
        if result["actual_run_status"] == "PASS_COMPLETE_FINITE_SOURCE_NATIVE_AND_PURE_ONLY":
            need(checked["missing_selected_native_paths"] == [] and
                 set(checked["selected_native_binaries"]) == set(selected),
                 "all successful finite native outputs are actually present in the complete archive")
        need(read(HERE / "contract.json") == (contract_raw, contract_fact),
             "whole committed execution contract unchanged through transport")
        result.update(status="PASS_COMPLETE_ACTUAL_NATIVE_ARCHIVE_TRANSPORT_ONLY",
                      archive_manifest=identity(read(bundle / "manifest.json")[0]),
                      checksums=identity(read(bundle / "SHA256SUMS")[0]),
                      complete_archive=checked["archive"], complete_members=checked["complete_members"],
                      missing_requested_inputs=manifest["missing_inputs"],
                      missing_selected_native_paths=checked["missing_selected_native_paths"],
                      all_declared_members_checked=True, complete_archive_readback=checked,
                      complete_unchanged_original_helpers=inputs.finish())
        return result
    except BaseException as error:
        result.update(status="FAIL_COMPLETE_NATIVE_ARCHIVE_TRANSPORT",
                      execution_error=dict(type=type(error).__name__, message=str(error)))
        common.write_new(output / "failure.txt", traceback.format_exc().encode())
        raise
    finally:
        save(output / "result.json", result)


def main():
    common.environment()
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "root", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--contract-sha256", required=True)
    args = parser.parse_args()
    base, root, output = args.base.absolute(), args.root.absolute(), args.output.absolute()
    need(base.resolve(strict=True) == base, "canonical fixed original native baseline")
    contract = decode(read(HERE / "contract.json")[0])
    result = execute(root, base, output, contract, args.contract_sha256)
    print(common.canonical({key: result[key] for key in
        ("status", "actual_run_status", "complete_archive", "complete_members",
         "missing_selected_native_paths", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
