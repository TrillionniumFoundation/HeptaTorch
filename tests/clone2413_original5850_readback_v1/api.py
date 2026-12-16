#!/usr/bin/env python3
"""Bind the historical failed fifth stage and the separately supervised pure recovery."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
_path = HERE / "sources.py"
_raw = _path.read_bytes()
assert len(_raw) == 17591 and hashlib.sha256(_raw).hexdigest() == "6b24e0883bda98ebab66ab259eb4d0fbf7d85d0056b99c923823ec199db8cc67"
_spec = importlib.util.spec_from_file_location("clone5850_complete_recovery_sources", _path)
sources = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), sources.__dict__)
assert _path.read_bytes() == _raw

PACKAGE_NAMES = {
    "archive.py", "predicates.py", "source-edits.json", "sources.py", "api.py",
    "negative.py", "forward.py", "autograd.py", "join.py", "check.py", "read.py",
    "README.md", "workflow.yml",
}
STAGES = ("forward-custody", "autograd-custody", "gradient-control", "forward", "autograd", "join")


def admission():
    relative = "tests/clone2413_triangle_autograd_v1/admission.py"
    return sources.load(sources.ORIGINAL_ROOT / relative, "clone5850_original_AD_admission",
                        sources.ORIGINAL_PINS[relative])


class RecoveryAPI:
    def __init__(self, directory):
        self.directory = sources.external(directory)
        self.application = sources.ORIGINAL_TEMP / "application"
        self.evidence = sources.ORIGINAL_TEMP / "evidence"
        self.AD_original = self.evidence / "autograd/triangle-qualification"
        self.AD_reference = self.evidence / "autograd/triangle-reference/observed"
        self.binary = self.application / "native/heptatorch"
        self.candidate = self.application / "candidate.json"

    def custody_path(self, name):
        sources.need(name in ("forward", "autograd"), "one complete original custody reader")
        return self.directory / (name + "-reference-custody.json")

    def argv(self, name):
        python = [sys.executable, "-I", "-S", "-B"]
        if name in ("forward-custody", "autograd-custody"):
            family = "clone2413_triangle_v1" if name == "forward-custody" else "clone2413_triangle_autograd_v1"
            reference = self.evidence / ("triangle-reference/observed" if name == "forward-custody"
                                        else "autograd/triangle-reference/observed")
            return python + [str(sources.ORIGINAL_ROOT / "tests" / family / "reference_custody.py"),
                "--evidence", str(self.evidence), "--reference", str(reference),
                "--output", str(self.custody_path(name.removesuffix("-custody")))]
        if name == "gradient-control":
            return python + [str(HERE / "negative.py"), "--runtime", str(self.binary),
                "--build-report", str(self.candidate), "--native", str(self.AD_original / "native"),
                "--reference", str(self.AD_reference), "--output", str(self.directory / "gradient-control")]
        if name in ("forward", "autograd"):
            evidence = self.evidence if name == "forward" else self.evidence / "autograd"
            return python + [str(HERE / (name + ".py")), "--application", str(self.application),
                "--evidence", str(evidence), "--output", str(self.directory / (name + "-qualification.json"))]
        sources.need(name == "join", "one explicitly enumerated pure consumer")
        return python + [str(HERE / "join.py"), str(self.application), str(self.evidence), str(self.directory)]

    def bind_consumer(self, inputs):
        path = self.directory / "consumer-source-inputs.json"
        report = inputs.json(path)
        sources.need(report["schema"] == "heptatorch.clone5850.actual-consumer-inputs.v1"
                     and report["consumer_directory"] == str(HERE)
                     and set(report["files"]) == set(report["modes"]) == PACKAGE_NAMES,
                     "whole current staged consumer source census")
        for name, expected in report["files"].items():
            sources.need((HERE / name).is_file() and not (HERE / name).is_symlink()
                         and stat.S_IMODE((HERE / name).stat().st_mode) == report["modes"][name],
                         "all actual consumer files and modes remain unchanged")
            inputs.read(HERE / name, expected)
            sources.pinned(HERE / name, expected)
        preflight = inputs.json(self.directory / "source-preflight.json")
        sources.need(preflight["status"] == "PASS_COMPLETE_CLONE5850_RETAINED_SOURCE_INVERSES"
                     and preflight["rejected_actual_CodeType_replacements"] ==
                         ["negative", "forward", "autograd"]
                     and preflight["native_executed"] is preflight["Torch_executed"] is False
                     and preflight["original_reports_rewritten"] is False,
                     "complete real source and actual CodeType replacement controls")
        current = inputs.json(self.directory / "derived/source-inverses.json")
        sources.need(current == preflight["complete_current_inverses"],
                     "same complete materialized source inverses")
        for name in sources.NAMES:
            raw, proof = sources.derive(name)
            expected = dict(**proof, actual_compiled_filename=str(self.directory / "derived" / (name + ".py")))
            sources.need(current[name] == expected, "entire current source inverse is independently reproducible")
            inputs.read(self.directory / "derived" / (name + ".py"), sources.identity(raw))
        for path, expected in preflight["original"]["complete_original_sources"].items():
            inputs.read(path, expected)
        return dict(source_inventory=sources.identity(inputs.read(self.directory / "consumer-source-inputs.json")),
                    preflight=sources.identity(inputs.read(self.directory / "source-preflight.json")),
                    derived=sources.identity(inputs.read(self.directory / "derived/source-inverses.json")))

    def restoration(self, inputs):
        report = inputs.json(self.directory / "restoration/report.json")
        sources.need(report["status"] == "PASS_COMPLETE_ORIGINAL_CLONE5850_ARCHIVE_RESTORATION"
                     and report["artifact"]["id"] == 16967703480
                     and report["artifact"]["run_id"] == 49713170190
                     and report["artifact"]["head_sha"] == "3dea3b6685d8b2f0cb7af0806266e84fc163eedf"
                     and report["members"] == report["archive"]["members"] == 188962
                     and report["every_original_member_unchanged"] is True
                     and report["every_original_hardlink_preserved"] is True
                     and report["original_mode_and_mtime_ns_restored"] is True
                     and report["original_inode_numbers_or_ctime_restored_claimed"] is False
                     and report["producer_reports_rewritten"] is False
                     and report["compiler_or_native_or_torch_executed"] is False,
                     "the complete exact retained producer was restored without report rewriting")
        inputs.read(self.directory / "restoration/original-manifest.json", report["original_manifest"])
        return sources.identity(inputs.read(self.directory / "restoration/report.json"))

    def old_failure(self, inputs, build):
        old = inputs.json(self.AD_original / "report.json")
        sources.need(old["status"] == "FAIL" and old["build"] == build
                     and [row["name"] for row in old["stages"]] ==
                         ["native", "replay", "resource-native", "resource-replay"]
                     and "stages_completed" not in old and "complete_inputs" not in old
                     and "all_inputs_unchanged" not in old
                     and "actual supervised process completed with both EOFs and no cleanup" in old["traceback"],
                     "unchanged historical full-run failure after four completed original stages")
        directory = self.AD_original / "processes/gradient-control"
        receipt = inputs.json(directory / "runner.json")
        old_argv = [sys.executable, "-I", "-S", "-B",
            str(sources.ORIGINAL_ROOT / "tests/clone2413_triangle_autograd_v1/negative.py"),
            "--runtime", str(self.binary), "--build-report", str(self.candidate),
            "--native", str(self.AD_original / "native"), "--reference", str(self.AD_reference),
            "--output", str(self.AD_original / "gradient-control")]
        sources.need(receipt["argv"] == old_argv and receipt["timeout_seconds"] == 900
                     and receipt["started"] is True and receipt["exit_code"] == 1
                     and receipt["stdout_EOF"] is receipt["stderr_EOF"] is True
                     and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
                     and not receipt.get("execution_error") and not receipt["cleanup_errors"]
                     and not receipt["running_descendants_after_cleanup"]
                     and not receipt["terminated_process_groups"],
                     "actual original fifth process exited one after its inner180-second timeout")
        for channel in ("stdout", "stderr"):
            inputs.read(directory / ("runner." + channel),
                dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]))
        stderr = inputs.read(directory / "runner.stderr")
        sources.need(b"subprocess.TimeoutExpired" in stderr and b"timed out after 180 seconds" in stderr
                     and not (self.AD_original / "gradient-control/report.json").exists(),
                     "historical timeout is retained as failure, never treated as gradient rejection")
        return dict(aggregate=sources.identity(inputs.read(self.AD_original / "report.json")),
            process=sources.identity(inputs.read(directory / "runner.json")),
            stdout=sources.identity(inputs.read(directory / "runner.stdout")),
            stderr=sources.identity(stderr), actual_original_argv=old_argv,
            original_inner_timeout_seconds=180, original_outer_timeout_seconds=900,
            original_exit_code=1, original_run_conclusion="failure",
            original_failure_reclassified=False, old_PASS_report_fabricated=False)

    def process(self, inputs, name):
        sources.need(name in STAGES, "one actual new pure consumer process")
        directory = self.directory / "processes" / name
        receipt = inputs.json(directory / "runner.json")
        sources.need(receipt["argv"] == self.argv(name)
                     and receipt["timeout_seconds"] == 2400, "exact actual new pure consumer invocation and budget")
        proof = admission().completed(receipt, directory, inputs)
        return receipt, proof

    def execution(self, inputs, name, receipt):
        raw, proof = sources.derive(name)
        path = self.directory / (name + "-execution.json")
        report = inputs.json(path)
        code_path = self.directory / "derived" / (name + ".py")
        code = compile(raw, str(code_path), "exec", dont_inherit=True, optimize=0)
        values = sources.predicates()
        functions = {value.co_name: values.code_identity(value)
                     for value in code.co_consts if type(value) is types.CodeType}
        declared = set(sources.definitions(raw))
        sources.need(report["status"] == "PASS_COMPLETE_ACTUAL_DERIVED_CONSUMER_EXECUTION"
                     and report["name"] == name and report["pid"] == receipt["pid"]
                     and report["argv"] == receipt["argv"] and report["script_argv"] == receipt["argv"][4:]
                     and report["python"] == str(Path(receipt["argv"][0]).resolve(strict=True))
                     and report["actual_compiled_filename"] == str(code_path)
                     and report["logical_original_file"] == proof["logical_file"]
                     and report["complete_source_inverse"] ==
                         dict(**proof, actual_compiled_filename=str(code_path))
                     and report["compiled_module_CodeType"] == values.code_identity(code)
                     and report["complete_callable_CodeTypes"] ==
                         {key: functions[key] for key in declared}
                     and report["same_actual_CodeType_objects_after_execution"] is True
                     and report["all19_public_CodeType_fields_bound"] is True
                     and report["complete_nested_constants_and_tables_bound"] is True
                     and report["original_source_rewritten"] is False
                     and report["native_executed"] is report["Torch_executed"] is False,
                     "actual whole derived source, all CodeTypes, real process and explicit logical original context")
        inputs.read(code_path, sources.identity(raw))
        return sources.identity(inputs.read(path))

    def complete_negative(self, inputs, binary, candidate, reference, original, build):
        sources.need((binary, candidate, reference, original) ==
                     (self.binary, self.candidate, self.AD_reference, self.AD_original),
                     "one exact retained application, complete native population and actual reference")
        consumer = self.bind_consumer(inputs)
        restored = self.restoration(inputs)
        history = self.old_failure(inputs, build)
        receipt, process = self.process(inputs, "gradient-control")
        execution = self.execution(inputs, "negative", receipt)
        control = inputs.json(self.directory / "gradient-control/report.json")
        sources.need(control["status"] == "PASS_CHANGED_GRADIENT_REJECTED"
                     and control["reader_exit_code"] == 1
                     and control["native_executed"] is control["torch_executed"] is False
                     and control["original_evidence_unchanged"] is True
                     and control["other_private_files_unchanged"] is True,
                     "new actual pure reader rejected the changed gradient, without timeout qualification")
        return dict(directory=str(self.directory / "gradient-control"), control=control,
            process=process, actual_execution=execution, historical_failed_process=history,
            whole_consumer_sources=consumer, whole_archive_restoration=restored,
            actual_new_supervisor_argv=receipt["argv"], actual_new_pid=receipt["pid"],
            current_inner_timeout_seconds=1800, current_outer_timeout_seconds=2400,
            same_complete_original_source_ELF_and_native_reports=True,
            original_numerical_Owner_resource_predicates_changed=False)

    def join_inputs(self, inputs, forward, autograd):
        consumer = self.bind_consumer(inputs)
        restored = self.restoration(inputs)
        history = self.old_failure(inputs, autograd["build"])
        recovered = self.complete_negative(inputs, self.binary, self.candidate,
            self.AD_reference, self.AD_original, autograd["build"])
        sources.need(autograd["recovered_gradient_control"] == recovered
                     and autograd["original_producer_conclusion"] == "failure"
                     and autograd["original_completed_stage_count"] == 4
                     and autograd["new_pure_gradient_control_stage_count"] == 1
                     and autograd["recovered_gradient_control_host_timeout_seconds"] == 1800
                     and autograd["recovered_gradient_control_outer_timeout_seconds"] == 2400,
                     "whole separately recovered AD qualification and historical failure stay explicit")
        processes, executions = {}, {}
        for name in STAGES[:-1]:
            receipt, processes[name] = self.process(inputs, name)
            if name in ("gradient-control", "forward", "autograd"):
                execution_name = "negative" if name == "gradient-control" else name
                executions[name] = self.execution(inputs, execution_name, receipt)
        for name, qualification in (("forward", forward), ("autograd", autograd)):
            sources.need(sources.identity(inputs.read(self.custody_path(name))) ==
                         qualification["reference_custody"], "same complete new pure custody report")
        return dict(original_run=49713170190, original_job=153138391950,
            original_run_conclusion="failure", original_failure_reclassified=False,
            original_completed_forward_stages=5, original_completed_AD_stages=4,
            new_completed_pure_gradient_control_stages=1, old_PASS_report_fabricated=False,
            complete_source_inverses=consumer, original_archive_restoration=restored,
            actual_historical_failed_process=history, actual_current_pure_processes=processes,
            actual_current_complete_source_executions=executions,
            new_gradient_reader_inner_timeout_seconds=1800,
            new_gradient_reader_outer_timeout_seconds=2400,
            every_original_native_limit_unchanged=True,
            no_original_file_or_receipt_rewritten=True,
            native_or_Torch_executed_by_this_consumer=False)
