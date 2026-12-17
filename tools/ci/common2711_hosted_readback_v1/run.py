#!/usr/bin/env python3
"""Read a fixed successful hosted run; never execute its native runtime or Torch."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import traceback

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("common2711_readback_run_common", HERE / "common.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
PHASES = ("download", "transport", "restore", "join")


def limits():
    return dict(schema="heptatorch.common2711.hosted-readback.resources.v1",
                group="fixed2711-official-read-only-restoration-and-join",
                startup_disk_bytes=8 << 30, disk_reserve_bytes=2 << 30,
                startup_memory_bytes=3 << 30, memory_reserve_bytes=2 << 30,
                group_output_cap_bytes=4 << 30, stop_before_group_bytes=7 << 29,
                sample_interval_seconds=2, timeout_seconds=1800,
                includes_original_ZIPs_and_full_restored_workdir=True,
                native_or_Torch_execution_permitted=False,
                original_resource_profiles_modified=False)


def worker(root, phase):
    if phase == "join":
        module = C.load(HERE / "join.py", "common2711_full_original_evidence_join")
        result = module.execute(root)
    else:
        module = C.load(HERE / "transport.py", "common2711_official_full_transport")
        result = getattr(module, {"download": "download", "transport": "read_all", "restore": "restore"}[phase])(root)
    print(json.dumps(dict(phase=phase, status=result["status"],
                         native_executed=False, Torch_executed=False), sort_keys=True))


def complete_process(receipt, directory):
    C.need(receipt["started"] is True and receipt["exit_code"] == 0
           and receipt["stdout_EOF"] is receipt["stderr_EOF"] is True
           and receipt["stderr_bytes"] == 0 and not receipt["forced_cleanup"]
           and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"]
           and not receipt["terminated_process_groups"] and receipt.get("resource_violation") is None,
           "complete new read-only process, two stream EOF, exact cleanup and resource success")
    for channel in ("stdout", "stderr"):
        C.need(C.identity(directory / ("runner." + channel))
               == dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]),
               "every complete new supervisor stream")


def execute(root):
    C.need(not root.exists(), "fresh read-only proof root")
    workspace = Path(os.environ["GITHUB_WORKSPACE"]).absolute()
    C.need(workspace == C.HOST.parent and workspace.resolve() == workspace
           and root.parent == workspace and root != C.HOST and not C.HOST.exists(),
           "fresh owned runner with the exact original workdir available")
    fixed, before = C.lock(), C.source_census()
    resource = C.load(C.ROOT / "tools/ci/common2699_original_groups_v1/resource.py",
                      "common2711_readback_complete_resource_supervisor")
    budget = limits()
    root.mkdir()
    (root / "proof").mkdir()
    C.save(root / "proof/source-before.json", before)
    for relative, expected in before.items():
        source, target = C.ROOT / relative, root / "proof/producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        C.need(C.identity(target) == expected, "every complete new read-only producer retained")
    initial = resource.observation(workspace, workspace)
    C.save(root / "proof/resource-startup.json", dict(profile=budget, observation=initial))
    C.need(resource.violation(initial, budget, startup=True) is None,
           "explicit read-only8GiB disk/3GiB memory startup before any download")
    results = []
    try:
        for phase in PHASES:
            observed = resource.observation(workspace, workspace)
            C.save(root / "proof/resources" / (phase + "-before.json"), observed)
            C.need(resource.violation(observed, budget) is None,
                   "continuous read-only disk/memory/whole-output guard before each phase")
            command = [sys.executable, "-I", "-S", "-B", str(HERE / "run.py"),
                       "--worker", phase, "--output", str(root)]
            process = root / "proof/processes" / phase
            executor = resource
            if phase == "download":
                environment_adapter = C.load(HERE / "download_resource.py",
                    "common2711_private_download_environment_adapter")
                executor, environment_proof = environment_adapter.derive(resource)
                C.save(root / "proof/download-environment-inverse.json", environment_proof)
            receipt = executor.execute(command, process, budget["timeout_seconds"],
                                       workspace, workspace, budget)
            C.save(process / "request.json", dict(argv=command, phase=phase, timeout_seconds=budget["timeout_seconds"]))
            C.save(process / "process.json", receipt)
            complete_process(receipt, process)
            observed = resource.observation(workspace, workspace)
            C.save(root / "proof/resources" / (phase + "-after.json"), observed)
            stage_resource = json.loads((process / "resource-report.json").read_bytes())
            C.need(resource.violation(observed, budget) is None
                   and stage_resource["profile"] == budget
                   and stage_resource["actual_process_resource_violation"] is None
                   and stage_resource["final_resource_violation"] is None,
                   "all actual two-second read-only resource observations and final phase bounds")
            results.append(dict(phase=phase, process=C.identity(process / "process.json"),
                                resource=C.identity(process / "resource-report.json")))
        final = json.loads((root / "proof/original-join/report.json").read_bytes())
        C.need(final["status"] == "PASS_OFFICIAL_COMMON2711_ALL_19_STAGES_AND_COMPLETE_ORIGINAL_READERS",
               "the final whole original nineteen-stage join actually completed")
        after = C.source_census()
        C.need(after == before, "all new whole-source inputs unchanged")
        C.save(root / "proof/source-after.json", after)
        C.save(root / "proof/report.json", dict(
            status="PASS_FIXED_OFFICIAL2711_COMPLETE_SEVEN_ZIPS_PAX_RESTORATION_AND_19_STAGE_JOIN",
            original_run_id=fixed["run_id"], original_head_sha=fixed["head_sha"], phases=results,
            complete_original_join=C.identity(root / "proof/original-join/report.json"),
            source_before=C.identity(root / "proof/source-before.json"),
            source_after=C.identity(root / "proof/source-after.json"),
            all_sources_unchanged=True, new_read_only_resource_profile=budget,
            no_native_or_Torch_reexecution=True, prior_local137_join_qualified=False,
            original_reports_paths_or_claims_rewritten=False, full_pytorch_rewrite_complete=False))
        print(json.dumps(dict(status="PASS_FIXED_OFFICIAL2711_COMPLETE_SEVEN_ZIPS_PAX_RESTORATION_AND_19_STAGE_JOIN",
                              original_run_id=fixed["run_id"], original_stages=19,
                              native_executed=False, Torch_executed=False), sort_keys=True))
    except BaseException:
        C.save(root / "proof/failure.json", dict(
            status="FAIL_READ_ONLY_ATTEMPT_ALL_RECEIVED_ORIGINAL_BYTES_PRESERVED",
            traceback=traceback.format_exc(), completed_phases=results,
            input_before=before, resource_profile=budget, native_executed=False,
            Torch_executed=False, original_inputs_removed=False))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--execute", action="store_true")
    mode.add_argument("--worker", choices=PHASES)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.output.absolute()
    C.need(root == root.resolve(), "literal output path without symlink aliases")
    if args.worker:
        worker(root, args.worker)
    else:
        execute(root)


if __name__ == "__main__":
    main()
