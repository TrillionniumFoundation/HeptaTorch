#!/usr/bin/env python3
"""Supervise one fixed Torch oracle and re-read the original complete custody."""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C


def source_inputs(contract_sha256):
    env = C.sources(contract_sha256)
    modules = C.modules(env)
    C.need(C.ROOT / env["declaration"]["entry_points"]["runner"] == Path(__file__).resolve(),
           "actual complete reference runner source")
    return env, modules


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--reference-python", type=Path, required=True)
    parser.add_argument("--copied-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    env, modules = source_inputs(args.contract_sha256)
    inputs = env["inputs"]
    output = args.output.absolute()
    python = args.reference_python.absolute()
    copied = args.copied_manifest.absolute()
    C.need(output.resolve() == output and not output.exists(), "fresh complete oracle driver output")
    C.need(python.resolve(strict=True) == python and python.name == "python3.12"
           and python.parent.name == "bin", "the actual independent private interpreter")
    prefix = python.parent.parent
    C.need(copied.resolve(strict=True) == copied and not copied.is_relative_to(prefix)
           and not output.is_relative_to(prefix), "evidence outside immutable private installation")
    output.mkdir(parents=True)
    execution = output / "execution"
    execution.mkdir()
    observation = output / "reference"
    worker = C.ROOT / env["declaration"]["entry_points"]["worker"]
    argv = [str(python), "-I", "-B", str(worker),
            "--contract-sha256", args.contract_sha256, "--output", str(observation)]
    timeout = env["declaration"]["timeout_seconds"]
    report = dict(schema="heptatorch.f64-binary-deep-saved.supervised-reference.v1",
                  status="FAIL", contract=env["contract"], argv=argv,
                  fixed_reference_publication=C.FIXED_PUBLICATION,
                  complete_secondary_failures=[], complete_saved_outputs={},
                  actual_reference_executed=False, native_executed=False,
                  HIA_qualification_granted=False, old_numerical_populations_changed=False)
    process = worker_report = primary = None
    private_before = None
    try:
        inputs.bind(python)
        inputs.bind(copied)
        private_before = modules["verifier"].verify(
            prefix, prefix / "pytorch-reference-wheel.whl", copied)
        report["complete_private_environment_before"] = private_before
        C.save_exact(output / "private-environment-before.json", private_before)
        C.save_exact(execution / "intent.json",
                     dict(argv=argv, cwd=str(C.BASIS), timeout_seconds=timeout,
                          environment={"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8",
                                       "LC_ALL": "C.UTF-8"}))
        try:
            process = modules["supervisor"].execute(argv, execution, timeout, cwd=C.BASIS)
            report["complete_supervisor_return"] = process
            C.save_exact(execution / "process.json", process)
        except BaseException as exc:
            primary = exc
            report["complete_primary_failure"] = C.error(exc)
        finally:
            # Each actual file is attempted independently before a strict exit
            # predicate. A failed read cannot hide either stream or the worker.
            for label, path, is_json in (
                    ("runner_receipt", execution / "runner.json", True),
                    ("runner_stdout", execution / "runner.stdout", False),
                    ("runner_stderr", execution / "runner.stderr", False),
                    ("worker_report", observation / "report.json", True),
                    ("complete_observation", observation / "complete-observation.json", True)):
                try:
                    raw = inputs.bind(path)
                    item = dict(path=str(path), identity=C.identity(raw))
                    if is_json:
                        item["complete_value"] = C.decode(raw)
                    report["complete_saved_outputs"][label] = item
                    if label == "worker_report":
                        worker_report = item["complete_value"]
                        if worker_report.get("status") == "FAIL":
                            # Keep the bound child's error before attempting
                            # observation output that it never produced.
                            receipt = report["complete_saved_outputs"]["runner_receipt"]["complete_value"]
                            C.need(worker_report["schema"] ==
                                   "heptatorch.f64-binary-deep-saved.reference-worker.v1"
                                   and worker_report["contract"] == env["contract"]
                                   and worker_report["native_executed"] is False
                                   and worker_report["HIA_qualification_granted"] is False
                                   and type(process) is dict and receipt == process
                                   and receipt["argv"] == argv
                                   and receipt["timeout_seconds"] == timeout
                                   and receipt["started"] is True
                                   and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                                   and type(receipt["exit_code"]) is int and receipt["exit_code"] != 0,
                                   "same exact failed worker and complete supervised receipt")
                            for channel in ("stdout", "stderr"):
                                stream_identity = report["complete_saved_outputs"]["runner_" + channel]["identity"]
                                C.need(stream_identity == dict(
                                    bytes=receipt[channel + "_bytes"],
                                    sha256=receipt[channel + "_sha256"]),
                                    "both complete original failed-worker streams")
                            child_failure = worker_report["complete_primary_failure"]
                            C.need(type(child_failure) is dict and
                                   set(child_failure) == {"type", "message", "complete_traceback"}
                                   and all(type(child_failure[key]) is str for key in child_failure),
                                   "complete original child exception without reconstruction")
                            report["complete_original_worker_primary_failure"] = child_failure
                            if primary is None:
                                primary = ChildProcessError(
                                    "original Oracle worker failed; exact child exception is retained in report")
                                report["complete_primary_failure"] = child_failure
                                report["complete_primary_failure_origin"] = "exact-original-worker-report"
                            else:
                                report["complete_secondary_failures"].append(
                                    dict(stage="original-worker-primary-failure", error=child_failure))
                except BaseException as exc:
                    report["complete_secondary_failures"].append(
                        dict(stage="read-" + label, error=C.error(exc)))
                    if primary is None:
                        primary = exc
                        report["complete_primary_failure"] = C.error(exc)
        if primary is not None:
            raise primary.with_traceback(primary.__traceback__)
        C.need(process is not None and worker_report is not None, "complete actual process and worker")
        # This unchanged original reader rechecks zero exit, both EOF streams,
        # empty stderr, process identity, all eleven predicates and every wheel entity.
        original = modules["private"].read(env, observation, execution, process, argv, timeout)
        report["complete_original_private_custody_readback"] = original
        C.need(worker_report["schema"] == "heptatorch.f64-binary-deep-saved.reference-worker.v1"
               and worker_report["status"] == "OBSERVED_COMPLETE_FIXED_TORCH_REFERENCE_ONLY"
               and worker_report["contract"] == env["contract"]
               and worker_report["actual_Torch_executed"] is True
               and worker_report["native_executed"] is False
               and worker_report["HIA_qualification_granted"] is False
               and worker_report["original_private_finish_completed"] is True
               and worker_report["complete_secondary_failures"] == [],
               "complete real worker and original finish, no hidden infrastructure failure")
        binding = C.decode(inputs.bind(observation / "private-reference-custody/binding.json"))
        C.need(worker_report["complete_private_binding"] == binding and
               worker_report["oracle_provenance"] == binding["original_provenance"] and
               original["actual_process"] == binding["actual_process"],
               "same complete worker, fixed reference provenance and supervised process")
        complete = worker_report["complete_observation"]
        raw = inputs.bind(observation / "complete-observation.json",
                          worker_report["complete_observation_identity"])
        C.decode(raw)
        C.need(raw == C.encode(complete), "full serialized original observation return")
        C.recorded_inputs(env, worker_report["complete_inputs"])
        C.need(worker_report["complete_inputs_after"] == worker_report["complete_inputs"],
               "worker preserved every original input through observation")
        wanted = [(name, instrumented)
                  for name in ("direct_binary_root", "mse_root_over_same_binary_graph")
                  for instrumented in (False, True)]
        C.need(complete["status"] == "COMPLETE_FIXED_TORCH_DIAGNOSTIC_ONLY"
               and complete["case_count"] == 2 and complete["observation_count"] == 4
               and complete["trace_companion_count"] == 2
               and [(row["case_id"], row["instrumented"]) for row in complete["observations"]] == wanted
               and complete["defaults_restored"] is True and complete["native_executed"] is False
               and complete["numerical_qualification"] is False,
               "both real graphs and their complete tracing companions")
        report["complete_observation"] = complete
        report["actual_reference_executed"] = True
        report["all_source_expectations_observed"] = complete["all_source_expectations_observed"]
    except BaseException as exc:
        if primary is None:
            primary = exc
            report["complete_primary_failure"] = C.error(exc)
    finally:
        if private_before is not None:
            try:
                after = modules["verifier"].verify(
                    prefix, prefix / "pytorch-reference-wheel.whl", copied)
                report["complete_private_environment_after"] = after
                C.save_exact(output / "private-environment-after.json", after)
                C.need(after == private_before, "entire private reference environment remains unchanged")
            except BaseException as exc:
                report["complete_secondary_failures"].append(
                    dict(stage="original-private-environment-after", error=C.error(exc)))
                if primary is None:
                    primary = exc
                    report["complete_primary_failure"] = C.error(exc)
        try:
            report["complete_inputs_after"] = inputs.recheck()
        except BaseException as exc:
            report["complete_secondary_failures"].append(
                dict(stage="whole-driver-input-recheck", error=C.error(exc)))
            if primary is None:
                primary = exc
                report["complete_primary_failure"] = C.error(exc)
        report["complete_inputs"] = inputs.rows
        if primary is None:
            report["status"] = ("COMPLETE_FIXED_TORCH_REFERENCE_ONLY"
                                if report["all_source_expectations_observed"] else
                                "SEMANTIC_DIFFERENCE_OBSERVED")
        try:
            C.save_exact(output / "report.json", report)
        except BaseException as exc:
            if primary is not None:
                primary.add_note("whole driver report persistence also failed: " + repr(C.error(exc)))
            else:
                primary = exc
        # Complete small observation/error values are visible in the job log.
        # The complete custody and every raw stream remain in the archived tree.
        visible = dict(status=report["status"],
                       complete_primary_failure=report.get("complete_primary_failure"),
                       complete_secondary_failures=report["complete_secondary_failures"],
                       complete_observation=report.get("complete_observation",
                           None if worker_report is None else worker_report.get("complete_observation")),
                       native_executed=False, HIA_qualification_granted=False)
        print(C.encode(visible).decode("utf-8"), flush=True)
        if primary is not None:
            raise primary.with_traceback(primary.__traceback__)


if __name__ == "__main__":
    main()
