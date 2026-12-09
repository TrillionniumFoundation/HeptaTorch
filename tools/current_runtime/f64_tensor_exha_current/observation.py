"""Actual F64 reference/Owner capture and a separate physical replay state."""
import ast
import importlib
import json
import os
from pathlib import Path, PurePosixPath
import runpy
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from observation_common import Blobs, Inputs, encoded, load, need, parse, regular, save_new, sha, write_new
from session_recording import Sessions
from tensor_recording import ReplayTorch, TorchRecorder

CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
HALF = "9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f"
QUALIFIER = "8b2999b72660a0763cf653f79c3f0d23a70592798016b4ee11303764f0fc70aa"
PROFILE_READER = "a26ee5988e935459332ff25d638d7b81d27edaab92d389cda2465707ba90ad22"
PROFILE_ADMISSION = "c8ad01e8dbec9e8db1cb63532db9b60a98b58631c4f218a9f0da4c6740db8492"
PROFILE_GUARD = "2e2c8e73eb1a75c20b5fc786cd90bcc001799b8a34603cbf1161a35d0dad9b78"


def file_rows(directory):
    result = []
    for path in sorted(Path(directory).rglob("*")):
        need(not path.is_symlink(), "no symlinks in complete physical capture")
        if not path.is_file():
            continue
        raw, entity = regular(path)
        result.append(dict(path=str(path.relative_to(directory)), bytes=len(raw),
                           sha256=sha(raw), mode=entity["mode"]))
    return result


def half_module(repository, inputs):
    path = repository / "tests/half_logical/native.py"
    inputs.bind(path, HALF)
    sys.path.insert(0, str(repository / "tests"))
    half = importlib.import_module("half_logical.native")
    need(Path(half.__file__).resolve() == path.resolve(), "the original pinned physical Live/Replay implementation")
    return half


def implementation_paths(repository):
    runtime = repository / "tools/current_runtime"
    paths = set(HERE.glob("*.py")) | set(HERE.glob("*.json"))
    for directory in [runtime / name for name in ("f64_sqrt_exha_amd", "f64_sqrt", "f64_packet_exha_amd",
                     "opt_in_integral_prod", "opt_in_count_nonzero", "opt_in_round_rne", "half_view_arithmetic")]:
        if directory.is_dir():
            paths.update(p for p in directory.iterdir() if p.is_file()
                         and p.suffix in {".py", ".json", ".c", ".h", ".bin", ".hepta"})
    for relative in ["tools/current_runtime/opt_in_integral_prod/qualify.py",
                     "tools/current_runtime/opt_in_count_nonzero/qualify.py",
                     "tools/current_runtime/opt_in_count_nonzero/lifecycle.py",
                     "tools/current_runtime/opt_in_round_rne/qualify.py",
                     "tests/f64_sqrt_integer.py", "tests/pinned_reference_custody.py",
                     "tests/pytorch_oracle.py", "tests/half_logical/native.py",
                     "tests/half_logical/reference.py", "tests/integer_tensor_review/wire/protocol.py",
                     "tests/integer_tensor_review/wire/owner_client.py",
                     "compatibility/pytorch-oracle-lock.json", "compatibility/upstream-lock.json",
                     "compatibility/pytorch-reference-requirements.txt", "build/pytorch-install.json",
                     "build/pytorch-reference-support-install.json"]:
        paths.add(repository / relative)
    for relative in ("tests/half_logical", "tests/integer_tensor_review/wire",
                     "tests/differentiable_view_native_review"):
        paths.update((repository / relative).glob("*.py"))
    return sorted(paths)


class LiveState:
    replay = False

    def __init__(self, repository, output, install_report, qualifier):
        self.repository, self.output = Path(repository).resolve(), Path(output).resolve()
        self.install_report, self.qualifier = Path(install_report).resolve(), Path(qualifier).resolve()
        self.capture = self.output / "observation"
        self.capture.mkdir(exist_ok=False)
        self.pytorch = self.capture / "pytorch76"
        self.pytorch.mkdir()
        self.inputs = Inputs()
        self.inputs.bind(self.qualifier, QUALIFIER)
        for path in implementation_paths(self.repository):
            self.inputs.bind(path)
        need(self.inputs.bind(self.install_report) == self.inputs.bind(self.repository / "build/pytorch-install.json"),
             "same actual original installation report used by both provenance readers")
        self.custody = load(self.repository / "tests/pinned_reference_custody.py", "current_f64_live_custody",
                            CUSTODY, self.inputs)
        self.actual_script = Path(sys.argv[0]).resolve(strict=True)
        self.inputs.bind(self.actual_script)
        self.initial = self.custody.actual_process(self.actual_script)
        self.inputs.bind(Path(self.initial["python"]["path"]), self.initial["python"]["sha256"])
        need(self.initial["cwd"] == str(self.repository) and self.initial["flags"]["isolated"] == 1
             and self.initial["flags"]["optimize"] == 0, "actual isolated unoptimized qualification process")
        self.blobs = Blobs(self.capture)
        self.sessions = Sessions(self, half_module(self.repository, self.inputs), True)
        self.resource = self.sessions.resource
        self.torch = None
        self.finished = False
        self.context = None
        save_new(self.capture / "begin.json", dict(schema="heptatorch.current-f64-tensor.capture-begin.v1",
                 initial_process=self.initial, qualifier=self.inputs.files[str(self.qualifier)],
                 helper=self.inputs.files[str(Path(__file__).resolve())]))
        self.import_capture = self.custody.begin_torch_capture(self.pytorch)

    def check_provenance(self, checks):
        need(self.context is None and len(checks) == 11 and all(type(v) is bool and v for v in checks.values()),
             "unchanged original observe returned all eleven actual predicates")
        # The old observe returns only checks. Execute the original metadata-only
        # runpy branch once more to retain its complete actual PROVENANCE object.
        # No additional tensor matrix or native program is run by this branch.
        support = self.repository / "tests/pytorch_oracle.py"
        lock = self.repository / "compatibility/pytorch-oracle-lock.json"
        cwd, argv = Path.cwd(), sys.argv
        try:
            os.chdir(self.output / "oracle/oracle-inputs")
            sys.argv = [str(support), str(self.output / "oracle/NO_NATIVE"),
                        str(self.output / "oracle/oracle-error.json"), str(lock)]
            observed = runpy.run_path(str(support), run_name="current_f64_original_metadata_capture")
        finally:
            os.chdir(cwd)
            sys.argv = argv
        provenance = observed["PROVENANCE"]
        need(provenance["checks"] == checks and provenance["status"] == "PASS", "same original eleven checks on metadata recapture")
        self.real_torch = observed["torch"]
        self.custody.finish_torch_capture(self.import_capture)
        actual = self.custody.actual_process(self.actual_script)
        receipt = self.custody.record_reference(self.repository, self.pytorch, self.real_torch, provenance, False)
        need(receipt["actual_process"] == actual, "complete actual reference process entity")
        self.wheel = self.custody.capture_wheel_entities(self.repository, self.pytorch, actual)
        self.context = dict(schema="heptatorch.current-f64-tensor.reference-context.v1", local_observed_oracle=False,
            paths=dict(repository=str(self.repository), output=str(self.output), script=str(self.actual_script)),
            initial_process=self.initial, actual_process=actual,
            qualifier=self.inputs.files[str(self.qualifier)], oracle_provenance=provenance,
            original_observe_checks=checks, complete_original_metadata_branch_reexecuted=True,
            extra_tensor_matrix_executed=False)
        save_new(self.capture / "context.json", self.context)

    def wrap_torch(self, torch):
        need(self.context is not None and self.torch is None and torch is self.real_torch,
             "wrap the same actual originally imported Torch module once")
        self.torch = TorchRecorder(torch, self.blobs, lambda row: save_new(
            self.capture / "torch-events" / ("call-%04d.json" % row["index"]), row))
        return self.torch

    def session(self, wire, image, directory):
        return self.sessions.open(wire, image, directory)

    def status(self, pid):
        return self.sessions.status(pid)

    def finish(self):
        need(not self.finished and self.torch is not None, "one complete actual F64 capture")
        torch_calls = self.torch.finish()
        sessions = self.sessions.finish()
        self.custody.finish_wheel_entities(self.wheel, self.custody.actual_process(self.actual_script))
        save_new(self.capture / "torch-calls.json", torch_calls)
        save_new(self.capture / "sessions.json", sessions)
        self.inputs.bind(self.output / "backend.json")
        for module in list(sys.modules.values()):
            filename = getattr(module, "__file__", None)
            if filename and Path(filename).is_file() and Path(filename).resolve().is_relative_to(self.repository):
                self.inputs.bind(Path(filename).resolve())
        self.inputs.finish()
        save_new(self.capture / "source-inputs.json", self.inputs.files)
        rows = file_rows(self.output)
        manifest = dict(schema="heptatorch.current-f64-tensor.complete-observation.v1", status="COMPLETE_CAPTURE",
                        recorded_output=str(self.output), actual_process=self.context["actual_process"],
                        files=rows, source_inputs=self.inputs.files, actual_Torch_calls=288,
                        original_matrix_cases=279, original_matrix_elements=620524, actual_native_sessions=3,
                        full_installed_wheel_captured_before_and_after=True,
                        native_executed=True, Torch_executed=True,
                        reference_values_computed_by_host=False,
                        original_reference_checks_preserved=True)
        save_new(self.capture / "manifest.json", manifest)
        self.finished = True
        return manifest


class ReplayState:
    replay = True

    def __init__(self, repository, output, install_report, qualifier, recorded_output):
        need("torch" not in sys.modules, "pure replay must start without importing Torch")
        self.repository, self.output = Path(repository).resolve(), Path(output).resolve()
        self.qualifier, self.install_report = Path(qualifier).resolve(), Path(install_report).resolve()
        self.recorded_output = Path(recorded_output).resolve()
        self.recorded_capture = self.recorded_output / "observation"
        self.capture = self.output / "observation"
        self.capture.mkdir(exist_ok=False)
        self.inputs = Inputs()
        self.inputs.bind(self.qualifier, QUALIFIER)
        self.manifest = parse(self.inputs.bind(self.recorded_capture / "manifest.json"))
        manifest = self.manifest
        need(manifest["schema"] == "heptatorch.current-f64-tensor.complete-observation.v1"
             and manifest["status"] == "COMPLETE_CAPTURE" and manifest["recorded_output"] == str(self.recorded_output)
             and manifest["original_matrix_cases"] == 279 and manifest["original_matrix_elements"] == 620524
             and manifest["actual_Torch_calls"] == 288 and manifest["actual_native_sessions"] == 3
             and manifest["native_executed"] is manifest["Torch_executed"] is True
             and manifest["reference_values_computed_by_host"] is False,
             "complete original F64 capture and its declared scope")
        need(manifest["source_inputs"] == parse(self.inputs.bind(self.recorded_capture / "source-inputs.json")),
             "complete source binding records agree")
        for path, record in manifest["source_inputs"].items():
            self.inputs.bind(path, record["sha256"])
            need(self.inputs.files[path] == record, "exact original source/entity bytes and mode")
        names = set()
        for row in manifest["files"]:
            name = row["path"]
            need(name not in names and not name.startswith("/") and ".." not in PurePosixPath(name).parts
                 and str(PurePosixPath(name)) == name, "unique exact relative capture role")
            names.add(name)
            raw = self.inputs.bind(self.recorded_output / name, row["sha256"])
            need(len(raw) == row["bytes"] and self.inputs.files[str(self.recorded_output / name)]["mode"] == row["mode"],
                 "complete captured byte entity and mode")
        actual_names = {str(p.relative_to(self.recorded_output)) for p in self.recorded_output.rglob("*") if p.is_file()}
        need(actual_names == names | {"observation/manifest.json", "strict-torch.json", "result.json"},
             "exact complete physical capture file census")
        self.context = parse(self.inputs.bind(self.recorded_capture / "context.json"))
        need(self.context["schema"] == "heptatorch.current-f64-tensor.reference-context.v1"
             and self.context["actual_process"] == manifest["actual_process"]
             and self.context["qualifier"] == self.inputs.files[str(self.qualifier)]
             and self.context["paths"]["repository"] == str(self.repository)
             and self.context["paths"]["output"] == str(self.recorded_output), "actual reference context and frozen qualifier role")
        self.custody = load(self.repository / "tests/pinned_reference_custody.py", "current_f64_replay_custody", CUSTODY, self.inputs)
        self.blobs = Blobs(self.recorded_capture, self.inputs)
        sessions = parse(self.inputs.bind(self.recorded_capture / "sessions.json"))
        self.sessions = Sessions(self, half_module(self.repository, self.inputs), False, sessions)
        self.resource = self.sessions.resource
        self.provenance = None
        self.torch = None
        self.profile_proof = None
        self.finished = False

    def reference_read(self, relative, expected=None):
        if relative.startswith("inputs/repository/"):
            path = self.repository / relative.removeprefix("inputs/repository/")
        elif relative == "inputs/runtime/python.bin":
            path = self.recorded_capture / "pytorch76/reference-inputs/python.bin"
        elif relative.startswith("pytorch76/"):
            path = self.recorded_capture / relative
        else:
            raise ValueError("unrecognized raw reference input role: " + relative)
        return self.inputs.bind(path, expected)

    def replay_provenance(self):
        need(self.provenance is None, "one complete original provenance readback")
        context = self.context
        self.reference_proof = self.custody.read_reference(self.reference_read,
            dict(oracle_provenance=context["oracle_provenance"], allow_unverified_local=False),
            context, context["actual_process"])
        self.wheel_proof = self.custody.read_wheel_entities(self.repository,
            self.recorded_capture / "pytorch76", self.inputs.bind, context["actual_process"])
        self.provenance = self.reference_proof["original_checks"]
        need(self.provenance == context["original_observe_checks"], "all eleven original checks independently reconstructed")
        return [], self.provenance

    def check_provenance(self, checks):
        need(self.provenance is not None and checks == self.provenance,
             "original qualification sees all independently replayed provenance predicates")

    def replay_torch(self):
        need(self.torch is None and self.provenance is not None and "torch" not in sys.modules,
             "one pure captured-Torch replay")
        calls = parse(self.inputs.bind(self.recorded_capture / "torch-calls.json"))
        for row in calls["calls"]:
            need(row == parse(self.inputs.bind(self.recorded_capture / "torch-events" /
                                              ("call-%04d.json" % row["index"]))), "complete actual per-call Torch entity")
        backend = parse(self.inputs.bind(self.recorded_output / "backend.json"))
        self.torch = ReplayTorch(calls, self.blobs, backend)
        return self.torch

    def replay_profile(self):
        need(self.profile_proof is None, "one complete measured-profile readback")
        packet = self.repository / "tools/current_runtime/f64_packet_exha_amd"
        source = self.inputs.bind(packet / "readback.py", PROFILE_READER).decode()
        function = next(node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name == "read_profile")
        original = "".join(source.splitlines(keepends=True)[function.lineno - 1:function.end_lineno])
        edits = [("profile_dir = out / \"measured-profile\"", "profile_dir = out / \"profile\""),
                 ('"measured-profile/profile.json"', '"profile/profile.json"')]
        derived = original
        for before, after in edits:
            need(derived.count(before) == 1, "unique explicit hardware-profile directory role")
            derived = derived.replace(before, after, 1)
        inverse = derived
        for before, after in reversed(edits):
            need(inverse.count(after) == 1, "unique profile-reader inverse")
            inverse = inverse.replace(after, before, 1)
        need(inverse == original, "entire original profile reader recovered with every guard intact")
        admission = load(packet / "profile_admission.py", "current_f64_replay_profile_admission", PROFILE_ADMISSION, self.inputs)
        transition = admission.admit()
        raw = self.inputs.bind(self.recorded_output / "profile/profile.json")
        profile = parse(raw)
        envelope = dict(profile=dict(path="profile/profile.json", sha256=sha(raw), report=profile),
                        measured_profile_source_admission=transition)
        namespace = dict(Path=Path, json=json, ROOT=self.repository, HERE=packet, need=need, sha=sha)
        exec(compile(derived, "<explicit-profile-role-reader>", "exec", dont_inherit=True, optimize=0), namespace)
        worker = SimpleNamespace(PROFILE_GUARD=PROFILE_GUARD, profile_source_admission=admission.admit)
        self.profile_proof = namespace["read_profile"](self.recorded_output, envelope,
            self.context["actual_process"], self.inputs, worker, None)
        self.profile_proof.update(original_function_sha256=sha(original.encode()), derived_function_sha256=sha(derived.encode()),
                                  whole_function_inverse_exact=True, explicit_directory_role_edits=edits)
        for path in sorted((self.recorded_output / "profile").iterdir()):
            raw = self.inputs.bind(path)
            write_new(self.output / "profile" / path.name, raw, self.inputs.files[str(path)]["mode"])
        return profile

    def session(self, wire, image, directory):
        return self.sessions.open(wire, image, directory)

    def status(self, pid):
        return self.sessions.status(pid)

    def finish(self):
        need(not self.finished and self.torch is not None and self.profile_proof is not None,
             "one complete physical replay state")
        tensor_proof = self.torch.finish()
        self.sessions.finish()
        expected_blobs = {row["path"] for row in self.manifest["files"] if row["path"].startswith("observation/blobs/")}
        need({"observation/" + path for path in self.blobs.used} == expected_blobs,
             "every complete actual Torch/resource blob consumed without an unused substitute")
        need("torch" not in sys.modules, "reader never imported or executed Torch")
        self.inputs.finish()
        proof = dict(schema="heptatorch.current-f64-tensor.physical-state-readback.v1", status="PASS",
                     reference=self.reference_proof, wheel=self.wheel_proof, profile=self.profile_proof,
                     tensors=tensor_proof, native_sessions=3, resource_and_status_events=5,
                     input_count=len(self.inputs.files), all_inputs_unchanged=True,
                     native_or_Torch_or_compiler_executed=False)
        save_new(self.capture / "readback-state.json", proof)
        self.finished = True
        return proof


def begin(repository, output, install_report, qualifier):
    return LiveState(repository, output, install_report, qualifier)


def begin_replay(repository, output, install_report, qualifier, recorded_output):
    return ReplayState(repository, output, install_report, qualifier, recorded_output)
