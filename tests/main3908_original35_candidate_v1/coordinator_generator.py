"""Explicit Generator131 integration without a canonical800 build envelope.

The source and nine-process preparation phases are completed in their own
CPython processes before this coordinator is invoked. The original run uses the original explicit private Torch interpreter with -B
and keeps its 600-second bound. Pure qualification and final custody have separate
600-second controller bounds and separate receipts; neither is an original
tool/application process or a preparation deadline.
"""
import hashlib
from pathlib import Path
import sys
import types

from main3908_original35_candidate_v1 import context as candidate_context

NS = "tools/current_runtime/main3908_generator131_v1"
COMMON = {"bytes": 14643,
          "sha256": "dc3f3a1feb3af1184631e8fa329ff9a91bc894b86f24ac23a3ab2718def08bdf"}
RUN = {"bytes": 13734,
       "sha256": "1c55b5badb8d85bc91ea4eb900d55b2c28619dfea5d00f94b9d46a9919249ac8"}
CONTROLLER_TIMEOUT_SECONDS = {"qualify": 600, "custody": 600}
PRIVATE_RUN_PATH = "tools/current_runtime/main3908_original35_qualification_v1/generator-run.py"
PRIVATE_RUN = {"bytes":16508,"sha256":"6d81023965661f9d47578c8f6b7330daf2ad63e30b1d9623e09a24fd808b4252"}
PRIVATE_RUN_LEDGER = {"bytes":6498,"sha256":"d0513fafd4539ad246f90e1acb44d83682b18bd2d28bd3105bae37003d04b0fc"}


def need(value, message):
    if not value:
        raise ValueError("original35 Generator integration: " + message)


def load_common(repository, inputs):
    path = repository / NS / "common.py"
    raw = inputs.bind(path, COMMON["sha256"])
    need(len(raw) == COMMON["bytes"], "complete current Generator common")
    module = types.ModuleType("original35_main3908_generator_common")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def successful_process(receipt):
    return (receipt["started"] is True and receipt["exit_code"] == 0
            and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
            and receipt["stderr_bytes"] == 0 and not receipt.get("timed_out")
            and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors")
            and not receipt.get("running_descendants_after_cleanup")
            and not receipt.get("execution_error") and not receipt.get("error"))


class PreparedGenerator:
    def __init__(self, repository, build, build_sha, root, stack_build, sources, inputs, torch_python):
        need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
             and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
             and __debug__, "isolated CPython3.12 for every controller phase")
        need(isinstance(inputs, candidate_context.ScopedInputs), "explicit shared candidate scope")
        self.repository, self.build, self.build_sha = Path(repository), Path(build), build_sha
        self.root, self.stack_build = Path(root), Path(stack_build)
        self.outer, self.sources = inputs, sources
        self.C = C = load_common(self.repository, inputs)
        self.inputs = C.Inputs(inputs.bind)
        self.torch_python = Path(torch_python).absolute()
        self.torch_identity = C.identity(self.inputs.bind(self.torch_python.resolve(strict=True)))
        self.context_path, self.context, unused = candidate_context.context_value(
            inputs.candidate_context, self.inputs.bind)
        need(Path(self.context["repository"]) == self.repository,
             "Generator and all other suites use the identical repository")
        for path in (self.repository, self.build, self.root, self.stack_build,
                     sources["candidate"], sources["original26"], sources["package"]):
            need(path.is_absolute() and path.resolve(strict=True) == path and path.is_dir(),
                 "explicit canonical Generator input directory")
        need(all(not self.root.is_relative_to(path) and not path.is_relative_to(self.root)
                 for path in (self.repository, self.build, self.stack_build,
                              sources["candidate"], sources["original26"], sources["package"])),
             "prepared Generator output is separate from every original input")
        need(not (self.root / "application").exists()
             and not (self.root / "phase-run.json").exists()
             and not (self.root / "qualification.json").exists()
             and not (self.root / "phase-qualify.json").exists()
             and not (self.root / "custody.json").exists()
             and not (self.root / "phase-custody.json").exists(),
             "source/preparation-only root has no previous application attempt")
        self.spec = C.contract(self.repository, self.inputs)
        self.source_gate = C.actual_source_gate(self.repository, self.spec, self.inputs)
        current, built = C.context(self.repository, self.context_path, self.inputs, self.spec)
        need(current.build == self.build
             and built["source_sha256"] == candidate_context.SOURCE
             and built["native_sha256"] == candidate_context.IMAGE
             and C.identity(self.inputs.bind(self.build / "build.json"))["sha256"] == build_sha,
             "same complete actual cold image and build as the other34 suites")
        inputs.accept_admission(current.proof)
        self.package, self.preparation = self.root / "source/qualifier", self.root / "preparation"
        self.source = C.local_module("source.py", self.spec["package_inputs"]["source.py"],
                                     self.inputs, "original35_generator_source")
        self.source_proof = self.source.verify(self.repository, self.package, self.spec, self.inputs)
        source_phase, source_raw = self.phase_report("source")
        need(source_phase["complete_result"]["status"] == "PASS_COMPLETE_CPYTHON_SOURCE_AND_API_ONLY"
             and source_phase["complete_result"]["complete_source_proof"] == self.source_proof
             and source_phase["complete_result"]["native_executed"] is False
             and source_phase["complete_result"]["Torch_executed"] is False,
             "complete unchanged source phase, without numerical qualification")
        self.preparation_raw = self.inputs.bind(self.preparation / "preparation.json")
        preparation_phase, preparation_phase_raw = self.phase_report("prepare")
        need(preparation_phase["complete_result"] == C.decode(self.preparation_raw),
             "entire preparation phase is the original complete preparation result")
        readback = C.local_module("preparation_readback.py",
                                  self.spec["package_inputs"]["preparation_readback.py"],
                                  self.inputs, "original35_generator_preparation_readback")
        self.preparation_proof = readback.readback(
            self.repository, self.context_path, self.package, self.preparation,
            self.spec, self.inputs, C.identity(self.preparation_raw)["sha256"])
        need(self.preparation_proof["status"] == "PASS_COMPLETE_NINE_PREPARATION_PROCESSES_ONLY"
             and self.preparation_proof["actual_preparation_processes"] == 9
             and self.preparation_proof["actual_objects"] == 64
             and self.preparation_proof["original11_compiles_claimed"] == 0
             and self.preparation_proof["original71_processes_claimed"] == 0
             and self.preparation_proof["original131_qualified"] is False,
             "nine real preparations are separate from the original11/71/131")
        current.recheck()
        self.inputs.recheck()
        self.controller_receipts = {}
        self.finished = False
        self.admission = {
            "schema": "heptatorch.main3908.original35.generator-prepared-input.v1",
            "root": str(self.root), "package": str(self.package),
            "historical_canonical800_package": str(sources["package"]),
            "historical_package_used_as_current_native_envelope": False,
            "context": C.identity(self.inputs.bind(self.context_path)),
            "actual_build": C.identity(self.inputs.bind(self.build / "build.json")),
            "complete_current_build_admission": current.proof,
            "complete_source_proof": self.source_proof,
            "source_phase": C.identity(source_raw),
            "preparation_phase": C.identity(preparation_phase_raw),
            "preparation": C.identity(self.preparation_raw),
            "complete_preparation_readback": self.preparation_proof,
            "separate_preparation_processes": 9,
            "preparation_outer_deadline_inferred": False,
            "original_run_timeout_seconds": 600,
            "private_Torch_run_interpreter": {"requested": str(self.torch_python),
                "resolved_entity": str(self.torch_python.resolve(strict=True)),
                "identity": self.torch_identity, "flags": ["-B"],
                "complete_original_Torch_provenance_still_required": True},
            "separate_controller_timeout_seconds": dict(CONTROLLER_TIMEOUT_SECONDS),
            "original131_qualified": False,
        }

    def phase_report(self, name):
        C = self.C
        raw = self.inputs.bind(self.root / ("phase-" + name + ".json"))
        report = C.decode(raw)
        need(report["schema"] == "heptatorch.main3908.generator131.phase.v1"
             and report["phase"] == name and report["status"] == "PASS"
             and report["error"] is None
             and type(report["complete_inputs"]) is dict and report["complete_inputs"]
             and report["after"] == {key: True for key in report["complete_inputs"]},
             "whole successful explicitly selected Generator phase " + name)
        for filename, before in report["complete_inputs"].items():
            value, after = C.regular(Path(filename), before["identity"])
            need(after == before and self.inputs.bind(Path(filename)) == value,
                 "complete seven-field phase custody " + name + ": " + filename)
        return report, raw

    def command(self, phase):
        need(phase in ("run", "qualify", "custody"), "only remaining distinct controller phases")
        if phase == "run":
            script = self.repository / PRIVATE_RUN_PATH
            expected, python, flags = PRIVATE_RUN, self.torch_python, ["-B"]
            self.inputs.bind(script.with_name("generator-run-edits.json"), PRIVATE_RUN_LEDGER)
            extra = ["--torch-python", str(self.torch_python),
                     "--expected-torch-python-sha256", self.torch_identity["sha256"],
                     "--expected-torch-python-bytes", str(self.torch_identity["bytes"]),
                     "--controller-edits-sha256", PRIVATE_RUN_LEDGER["sha256"]]
        else:
            script = self.repository / NS / "run.py"
            expected, python, flags, extra = RUN, Path(sys.executable), ["-I", "-S", "-B"], []
        raw = self.inputs.bind(script, expected)
        need(len(raw) == expected["bytes"], "entire explicitly selected Generator controller")
        self.inputs.bind(python.resolve(strict=True))
        return [str(python), *flags, str(script),
                "--phase", phase, "--repository", str(self.repository),
                "--candidate-context", str(self.context_path),
                "--candidate", str(self.sources["candidate"]),
                "--original-package-root", str(self.sources["original26"]),
                "--stack-build", str(self.stack_build), "--output", str(self.root),
                "--side", self.context["side"], *extra]

    def execute_controller(self, phase, execution, execute):
        need(phase in CONTROLLER_TIMEOUT_SECONDS and phase not in self.controller_receipts,
             "one separate qualification/custody controller invocation")
        execution = Path(execution)
        execution.mkdir(parents=True, exist_ok=False)
        receipt = execute(self.command(phase), execution, CONTROLLER_TIMEOUT_SECONDS[phase])
        self.controller_receipts[phase] = receipt
        # The unchanged supervisor writes the complete receipt even on failure.
        terminal = self.inputs.bind(execution / "runner.json")
        need(self.C.decode(terminal) == receipt, "entire original controller terminal")
        for stream in ("stdout", "stderr"):
            raw = self.inputs.bind(execution / ("runner." + stream))
            need(self.C.identity(raw) == {"bytes": receipt[stream + "_bytes"],
                                         "sha256": receipt[stream + "_sha256"]},
                 "entire controller stream " + phase + "/" + stream)
        need(successful_process(receipt), "complete isolated Generator controller " + phase)
        return self.phase_report(phase)

    def qualify(self, report, execution, execute):
        run_phase, unused = self.phase_report("run")
        need(run_phase["complete_result"]["status"] == "PASS_ORIGINAL131_PRODUCER_ONLY"
             and run_phase["complete_result"]["complete_original_report"] == report
             and run_phase["complete_result"]["whole_result"] == self.C.identity(
                 self.inputs.bind(self.root / "application/report.json"))
             and run_phase["complete_result"]["full_readback_required"] is True,
             "whole run phase and unmodified application report precede qualification")
        private = run_phase["private_run_interpreter"]
        need(private == {
                "requested": str(self.torch_python), "actual_sys_executable": str(self.torch_python),
                "resolved_entity": str(self.torch_python.resolve(strict=True)), "identity": self.torch_identity,
                "complete_original_argv": self.command("run"), "isolated": 0, "no_site": 0,
                "dont_write_bytecode": 1, "complete_original_Torch_provenance_still_required": True},
             "actual original private Torch interpreter, invocation and whole executable")
        need(run_phase["complete_controller_derivation"] == {
                "original": RUN, "current": PRIVATE_RUN, "ledger": PRIVATE_RUN_LEDGER,
                "whole_coordinate_inverse": True, "changed_definitions": ["main"],
                "original_run_phase_body_unchanged": True, "private_Torch_oracle_body_unchanged": True},
             "complete private-run controller source derivation without numeric changes")
        phase, unused = self.execute_controller("qualify", execution, execute)
        C = self.C
        raw = self.inputs.bind(self.root / "qualification.json")
        saved = C.decode(raw)
        need(saved == phase["complete_result"]
             and saved["schema"] == "heptatorch.main3908.generator131.actual-qualification.v1"
             and saved["status"] == "PASS_COMPLETE_CURRENT3908_ORIGINAL_GENERATOR131"
             and saved["source"] == self.spec["candidate_source"]
             and saved["native"] == self.spec["candidate_native"]
             and saved["original_report"] == C.identity(
                 self.inputs.bind(self.root / "application/report.json"))
             and saved["canonical800_production_changed"] is False
             and saved["other_original35_groups_qualified"] is False,
             "entire independently saved original131 qualification")
        with self.source.fixture_modules(self.repository, self.spec, self.inputs):
            reader = C.local_module("reader.py", self.spec["package_inputs"]["reader.py"],
                                     self.inputs, "original35_complete_generator_reader")
            counts = reader.qualify_generator131(
                report, self.repository, self.build, self.build_sha, self.root / "application",
                self.package, self.sources["candidate"], self.sources["original26"],
                self.preparation, self.preparation / "stack-build", self.context_path, self.inputs)
        need(counts == saved["complete_original_readback"]
             and counts["cases"] == 131 and counts["entry_tool_and_probe_processes"] == 71
             and counts["dispatcher_probe_processes"] == 31
             and counts["separate_preparation_processes"] == 9,
             "complete original reader repeated independently; original denominators unchanged")
        self.inputs.recheck()
        return counts

    def custody(self, execution, execute):
        need(self.finished is False, "one final Generator custody phase")
        self.finished = True
        phase, phase_raw = self.execute_controller("custody", execution, execute)
        C = self.C
        raw = self.inputs.bind(self.root / "custody.json")
        report = C.decode(raw)
        need(report == phase["complete_result"]
             and report["schema"] == "heptatorch.main3908.generator131.complete-custody.v1"
             and report["self_exclusions"] == ["custody.json", "phase-custody.json"]
             and report["source"] == self.spec["candidate_source"]
             and report["native"] == self.spec["candidate_native"]
             and report["failure_records_are_preserved"] is True,
             "complete original Generator result custody, including failures")
        population = set()
        for path in self.root.rglob("*"):
            need(not path.is_symlink() and (path.is_dir() or path.is_file()),
                 "regular entire Generator tree")
            if path.is_file():
                population.add(path.relative_to(self.root).as_posix())
        need(population == set(report["complete_files"]) | set(report["self_exclusions"])
             and report["file_count"] == len(report["complete_files"])
             and report["bytes"] == sum(row["identity"]["bytes"]
                                       for row in report["complete_files"].values()),
             "complete output census with only the original two self exclusions")
        for relative, before in report["complete_files"].items():
            path = C.path(self.root, relative)
            value, after = C.regular(path, before["identity"])
            need(before == after and self.inputs.bind(path) == value,
                 "all Generator outputs retain complete bytes and seven physical fields")
        self.inputs.recheck()
        return {"complete_custody": report,
                "custody_report": C.identity(raw), "custody_phase": C.identity(phase_raw),
                "separate_controller_receipts": dict(self.controller_receipts),
                "original11_71_131_denominators_modified": False}
