#!/usr/bin/env python3
"""Run complete build-before, original147, full pure replay, and build-after."""
import argparse
import json
from pathlib import Path
import sys
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding as b
import capture
import derive


def complete(receipt, directory):
    b.need(receipt["started"] is True and receipt["exit_code"] == 0
           and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
           and receipt["stderr_bytes"] == 0 and not receipt.get("timed_out")
           and not receipt.get("forced_cleanup") and not receipt.get("execution_error")
           and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup"),
           "whole successful supervised phase with no surviving child")
    for name in ("stdout", "stderr"):
        raw = b.read(directory / ("runner." + name), receipt[name + "_sha256"])
        b.need(len(raw) == receipt[name + "_bytes"], "complete phase stream: " + name)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("build-report", "base-build-report", "common-build-report", "donor-parent-source", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--plan", action="store_true")
    a = p.parse_args()
    b.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated complete original assertions")
    if a.plan:
        print(json.dumps(dict(status="PLAN_ONLY_NO_NATIVE_OR_TORCH",
            stages=["complete-build-before", "original-logical147-native", "complete-owner-pure", "complete-build-after"],
            source_sha256=b.SOURCE, native_sha256=b.IMAGE, functions=2699, units=52,
            required_prior_builds=[2678, 2671], cases=147, packet_controls=18,
            allocation_controls=2, native_children=150,
            original_inner_native_timeout_seconds=900,
            native_execution_performed=False, Torch_execution_performed=False)))
        return 0
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / "derivations").mkdir()
    report = dict(schema="heptatorch.common2699.logical147.full-suite.v1", status="RUNNING",
        source_sha256=b.SOURCE, native_sha256=b.IMAGE, processes=[],
        native_executed=False, Torch_executed=False, all35_groups_qualified=False,
        full_pytorch_rewrite_complete=False)
    code = 0
    try:
        sources_before = b.source_census()
        outer, parent, common, donor = [path.resolve(strict=True) for path in
                                       (a.build_report, a.base_build_report, a.common_build_report, a.donor_parent_source)]
        config = b.make_build_config(out, outer, parent, common, donor)
        for name, replay in (("qualify", False), ("native", False), ("native", True)):
            body, proof = derive.derive(name, replay=replay)
            suffix = name + ("-pure" if replay else "")
            with (out / "derivations" / (suffix + ".py")).open("xb") as stream:
                stream.write(body)
            b.dump(out / "derivations" / (suffix + "-inverse.json"), proof)
        process_path = b.ROOT / "tests/current_runtime_process.py"
        supervisor = b.module(b.original(str(process_path.relative_to(b.ROOT))), process_path,
                              "logical147_original_exact_process_supervisor")

        def phase(name, command, timeout=1800):
            directory = out / ("process-" + name)
            directory.mkdir()
            value = supervisor.execute([str(x) for x in command], directory, timeout,
                                       cwd=b.ROOT, mirror_stderr=False)
            report["processes"].append(dict(name=name, directory=str(directory), process=value))
            complete(value, directory)
            return value

        flags = [sys.executable, "-I", "-S", "-B"]
        rechecker = b.ROOT / "tests/common2699_original35_v1/build_recheck.py"
        prefix = flags + [rechecker, "--binding-config", config, "--build-report", outer,
                          "--source-sha256", b.SOURCE, "--native-sha256", b.IMAGE]
        before_path = out / "complete-build-before.json"
        phase("complete-build-before", prefix + ["--output", before_path])
        before_raw = b.read(before_path)
        before = json.loads(before_raw)
        checked = b.Inputs()
        contract_before = b.image.validate(before, outer, checked.bind)
        producers = b.source_census()
        for path in sorted((out / "derivations").iterdir()):
            producers[str(path)] = b.identity(b.read(path))
        context_path = out / "context.json"
        b.dump(context_path, dict(schema="heptatorch.common2699.logical147.context.v1",
            source_sha256=b.SOURCE, native_sha256=b.IMAGE,
            outer_build_report=dict(path=str(outer), **b.identity(b.read(outer))),
            complete_build_before=dict(path=str(before_path), **b.identity(before_raw)),
            build_inputs=dict(path=str(config), **b.identity(b.read(config))), producers=producers))
        execution = out / "original"
        phase("original-logical147-native", flags + [b.HERE / "entry.py", "--context", context_path,
              "--build-directory", outer.parent / "native", "--output", execution])
        report["native_executed"] = True
        native = json.loads(b.read(execution / "report.json"))
        qualified, qualifier_inverse = b.final_qualifier(
            native, b.sha(b.read(outer.parent / "native/build.json")), execution, checked)
        manifest_path = out / "native-files.json"
        native_census = capture.census(execution)
        b.dump(manifest_path, dict(schema="heptatorch.logical147.complete-execution-census.v1",
                                  root=str(execution), files=native_census))
        pure_output = out / "pure"
        phase("complete-owner-pure", flags + [b.HERE / "read.py", "--context", context_path,
              "--execution", execution, "--manifest", manifest_path, "--output", pure_output])
        pure = json.loads(b.read(pure_output / "report.json"))
        b.need(pure["status"] == "PASS_ALL147_ORIGINAL_PREDICATES_AND_COMPLETE_CAPTURED_OWNERS"
               and pure["cases"] == 147 and pure["packet_controls"] == 18 and pure["allocation_controls"] == 2
               and pure["counts"]["sessions"] == 150 and pure["counts"]["frames"] == native["frames"]
               and pure["original_final_qualifier"] == qualified
               and pure["every_original_observed_owner_consumed"] is True
               and pure["every_native_frame_consumed"] is True
               and pure["all_original_case_control_and_resource_predicates_reexecuted"] is True
               and pure["native_executed"] is False and pure["Torch_executed"] is False,
               "whole original pure replay on the same image")
        after_path = out / "complete-build-after.json"
        phase("complete-build-after", prefix + ["--output", after_path])
        after_raw = b.read(after_path)
        contract_after = b.image.validate(json.loads(after_raw), outer, checked.bind)
        b.need(after_raw == before_raw and contract_after == contract_before,
               "complete three-build admission and all source bytes unchanged before/after")
        b.need(capture.census(execution) == native_census and b.source_census() == sources_before,
               "every original execution file and complete producer unchanged after all four phases")
        checked.recheck()
        artifacts = {name: dict(path=str(path), **b.identity(b.read(path))) for name, path in
            (("native", execution / "report.json"), ("pure", pure_output / "report.json"),
             ("before", before_path), ("after", after_path), ("native_files", manifest_path),
             ("context", context_path), ("build_inputs", config))}
        report.update(status="PASS_COMMON2699_COMPLETE_LOGICAL147_AND_ALL_CAPTURED_OWNER_REPLAY",
            cases=147, packet_controls=18, allocation_controls=2, native_children=150,
            original_final_qualifier=qualified, original_final_qualifier_source=qualifier_inverse,
            original_owner_counts=pure["counts"], artifacts=artifacts,
            complete_three_build_contract=contract_before, all_inputs_unchanged=True,
            sources=sources_before, checked_inputs=checked.rows,
            no_historical_numerical_qualification_transferred=True,
            original_numeric_owner_error_rollback_and_oom_predicates_preserved=True,
            new_Torch_execution=False)
    except BaseException as error:
        report.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error),
                                                traceback=traceback.format_exc()))
        # Preserve any original partial report without relabelling its status.
        original_report = out / "original/report.json"
        if original_report.is_file():
            actual = json.loads(b.read(original_report))
            report["native_executed"] = actual.get("native_executed")
            report["original_partial_report"] = dict(path=str(original_report), **b.identity(b.read(original_report)))
        code = 1
    b.dump(out / "report.json", report)
    print(json.dumps({k: report.get(k) for k in ("status", "cases", "original_owner_counts", "error")}))
    return code


if __name__ == "__main__":
    raise SystemExit(main())

