#!/usr/bin/env python3
"""Keep the full old97 FAIL and independently qualify all97 on the assigned protocol."""
import argparse
import json
from pathlib import Path
import sys
import traceback
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding as b
import derive
from read import census

STAGES = ("complete-build-before", "original97-native", "original97-failure-pure",
          "original127-native", "original127-failure-pure", "successor97-native",
          "successor97-complete-pure", "complete-build-after")


def complete(receipt, directory, expected_exit=0):
    b.need(receipt["started"] is True and receipt["exit_code"] == expected_exit
           and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
           and receipt["stderr_bytes"] == 0 and not receipt.get("timed_out")
           and not receipt.get("forced_cleanup") and not receipt.get("execution_error")
           and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup")
           and not receipt.get("terminated_process_groups"),
           "complete actual phase, exact exit class, both EOFs, and no surviving child")
    b.need(json.loads(b.read(directory / "runner.json")) == receipt, "unchanged whole original process receipt")
    for name in ("stdout", "stderr"):
        raw = b.read(directory / ("runner." + name), receipt[name + "_sha256"])
        b.need(len(raw) == receipt[name + "_bytes"], "complete unmodified original process stream")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("build-report", "base-build-report", "common-build-report", "donor-parent-source", "torch-python", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--plan", action="store_true")
    a = parser.parse_args()
    b.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "complete assertions under an isolated interpreter")
    if a.plan:
        print(json.dumps(dict(status="PLAN_ONLY_NO_NATIVE_OR_TORCH", stages=STAGES,
            source_sha256=b.SOURCE, native_sha256=b.IMAGE, functions=2699, units=52,
            original_cases=97, explicit_successor_cases=97,
            sessions_per_complete_population=106, additional_original127_sessions=1,
            total_native_children=213, original_expected4_assertions_retained=[125, 127],
            planned_current_statuses={125: 1, 127: 10}, actual_current_statuses_observed=False,
            fresh_original_Torch_reference_populations=2, full_provenance_required=True,
            complete_original_OOM_controls_per_population=2, complete_original_FE_controls_per_population=12)))
        return 0
    out = a.output.resolve();out.mkdir(parents=True, exist_ok=False)
    (out / "derivations").mkdir()
    report = dict(schema="heptatorch.common2699.signbit97.explicit-successor.v1", status="FAIL",
                  source_sha256=b.SOURCE, native_sha256=b.IMAGE, processes=[],
                  native_executed=False, Torch_executed=False, full35_groups_qualified=False)
    try:
        sources_before = b.source_census()
        outer, parent, common, donor = [p.resolve(strict=True) for p in
            (a.build_report, a.base_build_report, a.common_build_report, a.donor_parent_source)]
        config = b.make_build_config(out, outer, parent, common, donor)
        for profile in ("original", "successor", "original127"):
            body, proof = derive.native(profile)
            (out / "derivations" / (profile + "-native.py")).write_bytes(body)
            b.dump(out / "derivations" / (profile + "-native-inverse.json"), proof)
        for profile, retained in (("original", False), ("original", True), ("successor", False)):
            body, proof = derive.runner(profile, retained)
            name = profile + ("-retained-pure" if retained else "")
            (out / "derivations" / (name + "-run.py")).write_bytes(body)
            b.dump(out / "derivations" / (name + "-run-inverse.json"), proof)
        process_path = b.ROOT / "tests/current_runtime_process.py"
        supervisor = b.s.module(b.s.original(str(process_path.relative_to(b.ROOT))), process_path,
                                 "signbit97_original_process_supervisor")

        def phase(name, command, expected_exit=0):
            b.need(name == STAGES[len(report["processes"])], "complete original ordered stage population")
            directory = out / ("process-" + name);directory.mkdir()
            result = supervisor.execute([str(x) for x in command], directory, 3600,
                                        cwd=b.ROOT, mirror_stderr=False)
            report["processes"].append(dict(name=name, directory=str(directory), process=result))
            complete(result, directory, expected_exit)

        flags = [sys.executable, "-I", "-S", "-B"]
        prefix = flags + [b.ROOT / "tests/common2699_original35_v1/build_recheck.py",
            "--binding-config", config, "--build-report", outer, "--source-sha256", b.SOURCE, "--native-sha256", b.IMAGE]
        before_path = out / "complete-build-before.json"
        phase(STAGES[0], prefix + ["--output", before_path])
        before_raw = b.read(before_path);checked = b.Inputs()
        before_contract = b.image.validate(json.loads(before_raw), outer, checked.bind)
        producers = b.source_census()
        for path in (out / "derivations").iterdir():
            producers[str(path)] = b.identity(b.read(path))
        context = out / "context.json"
        b.dump(context, dict(schema="heptatorch.common2699.signbit97.context.v1",
            source_sha256=b.SOURCE, native_sha256=b.IMAGE, producers=producers,
            outer_build_report=dict(path=str(outer), **b.identity(b.read(outer))),
            complete_build_before=dict(path=str(before_path), **b.identity(before_raw)),
            build_inputs=dict(path=str(config), **b.identity(b.read(config)))))
        build = outer.parent / "native"
        build_sha = b.sha(b.read(build / "build.json"))
        historical, successor = out / "original", out / "successor"
        for index, profile, execution, exit_code in ((1, "original", historical, 1),
                                                    (5, "successor", successor, 0)):
            phase(STAGES[index], flags + [b.HERE / "entry.py", "--context", context, "--profile", profile,
                "--build-directory", build, "--expected-build-sha256", build_sha,
                "--torch-python", a.torch_python.absolute(), "--output", execution], exit_code)
            report["native_executed"] = report["Torch_executed"] = True
            manifest = out / (profile + "-files.json")
            b.dump(manifest, dict(root=str(execution), files=census(execution)))
            phase(STAGES[index + 1], flags + [b.HERE / "read.py", "--context", context,
                "--profile", profile, "--execution", execution, "--manifest", manifest,
                "--output", out / (profile + "-pure")])
            if profile == "original":
                protocol = out / "original127"
                command = flags + [b.HERE / "protocol.py", "--context", context,
                    "--reference-execution", historical]
                phase(STAGES[3], command + ["--output", protocol])
                proto_manifest = out / "original127-files.json"
                b.dump(proto_manifest, dict(root=str(protocol), files=census(protocol)))
                phase(STAGES[4], command + ["--replay", protocol, "--manifest", proto_manifest,
                    "--output", out / "original127-pure"])
        historical_read = json.loads(b.read(out / "original-pure/report.json"))
        successor_read = json.loads(b.read(out / "successor-pure/report.json"))
        b.need(historical_read["status"] == "PASS_ALL97_AND_ORIGINAL_EXPECTED4_FAILURE_REPLAY"
               and historical_read["original_qualification"]["historical_expected4_failure_retained"] is True,
               "full old97 failure was retained and completely replayed")
        b.need(successor_read["status"] == "PASS_ALL97_ASSIGNED_PROTOCOL_AND_COMPLETE_ORIGINAL_OWNER_REPLAY"
               and successor_read["original_qualification"]["cases"] == 97
               and successor_read["original_qualification"]["native_sessions"] == 106
               and successor_read["original_qualification"]["additional_packet_controls"] == 13
               and successor_read["original_qualification"]["additional_allocation_recoveries"] == 2
               and successor_read["original_qualification"]["complete_ci_admission"] is True,
               "all original numerical, Owner, rollback, genuine OOM and strict reference checks")
        after_path = out / "complete-build-after.json"
        phase(STAGES[7], prefix + ["--output", after_path])
        after_raw = b.read(after_path)
        b.need(after_raw == before_raw and b.image.validate(json.loads(after_raw), outer, checked.bind) == before_contract,
               "all complete actual2699/2678/2671 build bytes and source inverses unchanged")
        for profile, execution in (("original", historical), ("successor", successor), ("original127", out / "original127")):
            b.need(json.loads(b.read(out / (profile + "-files.json")))["files"] == census(execution),
                   "complete native and reference population unchanged after all phases")
        b.need(b.source_census() == sources_before, "all complete frozen producers unchanged")
        checked.recheck()
        names = ["complete-build-before.json", "complete-build-after.json", "context.json", "build-inputs.json"]
        names += [p + "/report.json" for p in ("original", "original-pure", "original127", "original127-pure", "successor", "successor-pure")]
        names += [p + "-files.json" for p in ("original", "original127", "successor")]
        report.update(status="PASS_ALL97_EXPLICIT_SUCCESSOR_WITH_BOTH_ORIGINAL_EXPECTED4_FAILURES_RETAINED",
            cases=97, original_cases=97, total_native_children=213,
            original_expected4_classification="FAIL_RETAINED", actual_assigned_statuses={"125": 1, "127": 10},
            original_qualification=historical_read["original_qualification"],
            successor_qualification=successor_read["original_qualification"],
            artifacts={n: dict(path=str(out / n), **b.identity(b.read(out / n))) for n in names},
            sources=sources_before, all_inputs_unchanged=True, complete_three_build_contract=before_contract,
            no_previous_numerical_qualification_transferred=True)
    except BaseException as error:
        report["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        report["retained_partial_reports"] = {}
        for name in ("original", "successor", "original127"):
            path = out / name / "report.json"
            if path.is_file():
                raw = b.read(path);actual = json.loads(raw)
                report["retained_partial_reports"][name] = dict(path=str(path), **b.identity(raw))
                report["native_executed"] |= actual.get("native_executed") is True
                report["Torch_executed"] |= actual.get("Torch_executed") is True
    b.dump(out / "report.json", report)
    print(json.dumps({key: report.get(key) for key in ("status", "cases", "error")}))
    return 0 if report["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
