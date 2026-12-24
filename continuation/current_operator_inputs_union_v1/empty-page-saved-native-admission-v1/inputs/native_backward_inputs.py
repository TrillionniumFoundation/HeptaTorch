"""Actual selected-input backward; complete same-image original gates and stopped replay."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import traceback
import types
import warnings

PREFIX = "continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/inputs/"
FIXED = {
    "original_worker": {
        "path": "continuation/public_backward_retain_none_v1/saved-status-binding-v1/native_backward.py",
        "blob_sha": "a93f25c359f276b39082fadc4dd6739f7bef7e7f",
        "bytes": 56956,
        "sha256": "4148ea4d15916e79ab166ffd045c5893ee9a0bc6acfacb0c1d053b38c8b4c0bd"
    },
    "public_support": {
        "path": "continuation/client14_canonical_import_v1/native_public_worker.py",
        "blob_sha": "6c2d4f24b60ec1f19cfdf22ee2f6a9cd33466284",
        "bytes": 60975,
        "sha256": "2548d5bc8ea7dd83b7b9df464a35cf4c045ae29d78d7dec01c7eada3b3ab421c"
    },
    "owner_client": {
        "path": "tests/differentiable_view_native_review/owner_client.py",
        "blob_sha": "be3c2f608bea3971be3e0bd72a1322f5f64f2106",
        "bytes": 9780,
        "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
    },
    "observer": {
        "path": "tests/rankn_tensor/observer.py",
        "blob_sha": "6415e3e76c81a65e166edeacbcdbdfbeb94e8c1e",
        "bytes": 6156,
        "sha256": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"
    },
    "none_cases": {
        "path": "continuation/public_backward_retain_none_v1/native-v1/cases.py",
        "blob_sha": "0e7c7995a148ef176d83c7976a3e38522d693ed7",
        "bytes": 13332,
        "sha256": "6918eb54889ad46afc5e19e95e51eda46f7c18ddfb8b14032c1b2cd2546ed1e1"
    },
    "none_reference_input": {
        "path": "continuation/public_backward_retain_none_v1/terminal-contract-repair-v1/reference-input.json",
        "blob_sha": "94288d34684a7281e287510e23bf7d7857279d90",
        "bytes": 7416,
        "sha256": "371539ae834552eda77c4e1d349b13805cb438e3c98e3144be69c958dc00ae1d"
    },
    "none_reference": {
        "path": "continuation/public_backward_retain_none_v1/terminal-contract-repair-v1/reference_backward.py",
        "blob_sha": "9ec1075bcf23f10a4b71a0760f0e46c0b44f47cf",
        "bytes": 36977,
        "sha256": "7655a08461b66981abbeb4e4ad9f791f34420ca69e6f90e172eda21a9c4f5c82"
    },
    "cases": {
        "path": "continuation/public_backward_inputs_v1/native-v1/cases.py",
        "blob_sha": "3cbe324a6e7cf0e22707b0bd0bc3ed79a1877330",
        "bytes": 18060,
        "sha256": "ed61c2a056e75b53022f1c5642cfe725f9d860667bbf433688daf475657301cc"
    },
    "reference": {
        "path": "continuation/public_backward_inputs_v1/native-v1/reference_inputs.py",
        "blob_sha": "351acf63652c2e38144b62b5c95d963e1ecc450a",
        "bytes": 39600,
        "sha256": "01a89bea1db99902a4d6a23d688eec92a8f0742f1effd68a4b31bad6d6c1f009"
    },
    "reference_input": {
        "path": "continuation/public_backward_inputs_v1/native-v1/reference-input.json",
        "blob_sha": "82138b98780f61b443bb1386896be7f5b34f0539",
        "bytes": 7424,
        "sha256": "fde390b27b46057c776657d5cfaa39bd411c1c503a48b7d5c8611691a8309ad0"
    },
    "core": {
        "path": "continuation/public_backward_inputs_v1/reachable-blocks-v1/ordered-targets-v1/apply_repair.py",
        "blob_sha": "7a0a63528e867cc0b9c910a19c4b93843c9406e4",
        "bytes": 42876,
        "sha256": "97fc2362dd9eec8d4ab73b2fbc74dfb6fa529aa6a5643510e4c796b2fba76359"
    },
    "core_input": {
        "path": "continuation/public_backward_inputs_v1/reachable-blocks-v1/ordered-targets-v1/input.json",
        "blob_sha": "60fb03a100f063bdbbfa33291f1884941552bda9",
        "bytes": 63557,
        "sha256": "4b5aac276869b3b576eb1ed6e6efaa1d5776d4291da9fb1edfe99c830d7213c9"
    },
    "shared_admission": {
        "path": "continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/admission.py",
        "blob_sha": "ea922a9501f36c11ebb6dd97db4db0e3e707feb9",
        "bytes": 53158,
        "sha256": "11236d7bc5f5e43097943efc93cc6a2f85b15d226ffba94b0ae439212b2c9b9c"
    },
    "shared_input": {
        "path": "continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/input.json",
        "blob_sha": "db835c1d53bbc307af428e53227f6ba52f65a374",
        "bytes": 101642,
        "sha256": "6d1d1240fa12147e4a5b4a65b478e7adc4ab903eda3133beea7fac207eb1d7bb"
    },
    "none_native_input": {
        "path": "continuation/public_backward_retain_none_v1/saved-status-binding-v1/native-input.json",
        "blob_sha": "61362fea76d1d158f3dd89f39cc9c8341f70fe9c",
        "bytes": 2468,
        "sha256": "b8f619cd7db2c7333bf021f4c2fc4de7c9ce6e19b460cba8a6ffac9a86182aa5"
    }
}
REPORT_LIMIT_BYTES = 64 << 20
SCHEMA = "heptatorch.public-backward-inputs.actual-native.v1"
PASS = "PASS_ACTUAL_BACKWARD_INPUTS35_48_AND_ORIGINAL_NONE28_46"

def load_inputs(A, custody, I, repository, client_admission, binary, expected_binary_pin, *, producer_context):
    root = Path(repository).absolute()
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root,
           "exact complete current repository and native caller cwd")
    input_path = root / PREFIX / "native-input.json"
    input_raw = custody.read(input_path, limit=1 << 20)
    A.need(A.same(A.decode(input_raw), I)
           and I["schema"] == "heptatorch.public-backward-inputs.native-input.v1"
           and A.same(I["dependencies"], FIXED) and set(I["programs"]) == {"native"}
           and I["inputs_cases"] == 35 and I["inputs_backward_attempts"] == 48
           and I["inputs_all_steps"] == 57 and I["original_None_cases"] == 28
           and I["original_None_backward_attempts"] == 46 and I["original_None_refusals"] == 2,
           "whole fixed native input with both complete populations")
    own = I["programs"]["native"]
    A.need(own["path"] == PREFIX + "native_backward_inputs.py"
           and Path(__file__).absolute() == root / own["path"],
           "actual distinct native worker path")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    modules = {}
    for role in ("original_worker", "public_support", "owner_client", "observer",
                 "none_cases", "none_reference", "cases", "reference", "core", "shared_admission"):
        pin = FIXED[role]
        modules[role] = A.load_module(custody.read(root / pin["path"], pin, 1 << 20),
                                     root / pin["path"], "inputs_native_" + role)
    N, C = modules["original_worker"], modules["core"]
    A.need(A.same(N.FIXED, {role: FIXED[role] for role in N.FIXED})
           and A.same(N.CASES, FIXED["none_cases"])
           and A.same(N.REFERENCE_PROGRAM, FIXED["none_reference"])
           and A.same(N.REFERENCE_INPUT, FIXED["none_reference_input"]),
           "unchanged complete original None session, Owner and reference bindings")
    none_pin = FIXED["none_native_input"]
    none_native = A.decode(custody.read(root / none_pin["path"], none_pin, 1 << 20))
    A.need(none_native["schema"] == "heptatorch.public-backward-retain-none.native-input.v1"
           and set(none_native["programs"]) == {"native"}
           and A.same(none_native["programs"]["native"], FIXED["original_worker"])
           and A.same(none_native["dependencies"], N.FIXED)
           and A.same(none_native["cases"], FIXED["none_cases"])
           and A.same(none_native["core_input"], N.CORE_INPUT)
           and A.same(none_native["reference_program"], FIXED["none_reference"])
           and A.same(none_native["reference_input"], FIXED["none_reference_input"])
           and none_native["case_count"] == 28 and none_native["backward_attempts"] == 46
           and none_native["before_None_refusals"] == 2
           and none_native["HIA_modified"] is False,
           "exact fixed None-only Saved status successor; original populations and references preserved")
    for role in ("none_reference_input", "reference_input"):
        pin = FIXED[role]
        custody.read(root / pin["path"], pin, 1 << 20)
    core_pin = FIXED["core_input"]
    core_raw = custody.read(root / core_pin["path"], core_pin, 1 << 20)
    CI = A.decode(core_raw)
    A.need(A.same(CI["programs"]["apply"], FIXED["core"]),
           "whole same intended ordered-target SOURCE producer")
    bodies, unused_joint, NI = C.read_all(root, CI, custody)
    A.need(type(producer_context) is str and producer_context in ("child", "parent"),
           "explicit child or original-public-parent producer read role")
    consume = (modules["shared_admission"].consume if producer_context == "child"
               else modules["shared_admission"].consume_parent)
    shared = consume(A, custody, root, FIXED["shared_input"],
                     client_admission, binary, expected_binary_pin)
    UI = shared["producer_input"]
    A.need(A.same(UI["parents"]["ordered_client"]["program"], FIXED["core"])
           and A.same(UI["parents"]["ordered_client"]["input"], FIXED["core_input"])
           and A.same(UI["final_client14"], CI["expected_client14"])
           and shared["value"]["source_outputs"] == 506
           and shared["value"]["module_count"] == 53
           and shared["value"]["original_external_source_call_sites"] == 22398
           and shared["value"]["external_source_call_sites"] == 22463
           and shared["value"]["experimental_source_outputs"] == 86
           and shared["value"]["combined_source_outputs"] == 592
           and shared["value"]["all45_original_object_sources_exact"] is True,
           "explicit original acb9 plus experimental775 producer and complete ordered-client ancestry")
    source = shared["original_source_report"]
    client_source = shared["selected_evidence"]["final-client-source.json"]
    baseline = shared["selected_evidence"]["inputs-complete-source.json"]
    source_root = Path(shared["original_source_root"]).parent
    A.need(source["candidate"] == shared["original_source_root"]
           and source["client14"] == shared["original_client_root"]
           and A.same(source["complete_final_client14"], CI["expected_client14"])
           and A.same(source["complete_final_source71"], shared["value"]["complete_original_source71"])
           and client_source["status"] == "PASS_COMPLETE_OPERATOR_INPUTS_FINAL_CLIENT14_SOURCE_ONLY"
           and A.same(client_source["complete_final14"], CI["expected_client14"])
           and A.same(baseline["function_packet"], CI["function_packet"]),
           "final physical71/14 and original inputs projection explicitly bound")
    production = shared["experimental_source_report"]
    production_input = shared["experimental_source_input"]
    A.need(production["parent_source"] == shared["original_source_root"]
           and production["parent_client14"] == shared["original_client_root"]
           and production["candidate_source"] == shared["source_root"]
           and production["candidate_client14"] == shared["client_root"]
           and A.same(production["parent_source71"], source["complete_final_source71"])
           and A.same(production["after_source71"], shared["value"]["complete_final_source71"])
           and A.same(production["complete_unchanged_client14"], CI["expected_client14"])
           and A.same(production_input["candidate_client14"], CI["expected_client14"])
           and A.same(production_input["after_runtime"], shared["value"]["final_runtime"])
           and A.same(production_input["after_counts"], shared["value"]["runtime_counts"])
           and production["complete_structural_comparison"]["changed_functions"] == ["ua2019_entry"]
           and production["complete_structural_comparison"]["unchanged_functions"] == 4229
           and production["complete_structural_comparison"]["source_external_calls_after"] == 22463,
           "complete original506 projection and distinct current GC86 physical source and final14")
    none_program = CI["none_client"]["program"]
    none = A.load_module(bodies[none_program["path"]], root / none_program["path"],
                         "inputs_native_original_None_derivation")
    none14, none_source = none.derive_client14(A, custody, root, NI)
    delta = A.decode(bodies[CI["client_delta"]["path"]])
    expected = dict(none14)
    expected["heptatorch/_tensor.py"] = C.checked_delta(none14["heptatorch/_tensor.py"], delta["edits"])
    A.need(A.same({name: A.identity(raw) for name, raw in expected.items()}, CI["expected_client14"])
           and expected["heptatorch/_tensor.py"] == bodies[CI["final_tensor"]["path"]],
           "all14 client bytes reconstructed from complete original None derivation and exact four edits")
    client = {name: custody.read(A.relative(Path(shared["client_root"]), name), pin, 1 << 20)
              for name, pin in CI["expected_client14"].items()}
    A.need(A.same({name: A.identity(raw) for name, raw in client.items()}, CI["expected_client14"])
           and all(client[name] == expected[name] for name in expected),
           "whole final union9bf client equals unchanged ordered reconstruction")
    before = {name: custody.read(root / pin["path"], pin, 1 << 20)
              for name, pin in NI["client_before14"].items()}
    lp = NI["loader"]
    loader = A.load_module(bodies[lp["path"]], root / lp["path"], "inputs_native_actual_loader")
    controls = A.load_module(bodies[CI["programs"]["controls"]["path"]],
                             root / CI["programs"]["controls"]["path"], "inputs_native_current_controls")
    old_controls = A.load_module(bodies[NI["programs"]["controls"]["path"]],
                                 root / NI["programs"]["controls"]["path"], "inputs_native_original_None_controls")
    predecessor = A.load_module(bodies[CI["predecessor_controls"]["path"]],
                                root / CI["predecessor_controls"]["path"], "inputs_native_previous64_controls")
    client_controls = controls.client_controls(A, root, none14, client, loader, old_controls, delta,
                                               predecessor, bodies[CI["predecessor_tensor"]["path"]])
    A.need(A.same(client_controls, client_source["complete_None_and_inputs_controls"])
           and A.same(none_source, baseline["complete_original_None_SOURCE"]),
           "entire original108, old64, new64, ordered12 and all9 actual SOURCE mutations recomputed")
    custody.stable()
    return root, modules, loader, before, client, dict(
        report=shared["report"], value=shared["value"],
        original_source_report=shared["value"]["original_source_report"],
        experimental_source_report=shared["experimental_source_pin"],
        None_provider=FIXED["original_worker"], None_native_input=FIXED["none_native_input"],
        complete505_physical_output_custody=source["complete_output_file_custody"],
        complete_recomputed_client_controls=client_controls,
        selected_same_job_cold_image=shared["selected_image"],
        current_same_job_SOURCE_and_two_cold_authority="full parent run/read and BASE3 child consume; parent must repeat complete admission after this stopped native child")

def bind_references(A, custody, root, modules, references):
    A.need(type(references) is dict and set(references) == {"none", "inputs"},
           "both explicit complete same-job fixed Torch reference families")
    N = modules["original_worker"]
    values, readbacks = {}, {}
    for role, program_role, input_role in (
            ("none", "none_reference", "none_reference_input"),
            ("inputs", "reference", "reference_input")):
        descriptor = references[role]
        A.need(type(descriptor) is dict and set(descriptor) == {"path", "pin"},
               "complete named reference descriptor")
        N.exact_pin(A, descriptor["pin"])
        path = Path(descriptor["path"]).absolute()
        A.no_links(path)
        A.need(path.name == "reference.json" and path.resolve(strict=True) == path,
               "complete stopped family output path")
        raw = custody.read(path, descriptor["pin"], REPORT_LIMIT_BYTES)
        parent_raw = custody.read(path.parent / "report.json", limit=REPORT_LIMIT_BYTES)
        parent = A.decode(parent_raw)
        pin = FIXED[input_role]
        readback = modules[program_role].read_complete_reference(
            str(root), str(root / pin["path"]), pin["sha256"],
            parent["complete_preparation"]["reference_root"], path.parent)
        value = A.decode(raw)
        A.need(A.same(value, readback["family"]), "whole family equals complete original private stopped readback")
        if role == "none":
            original_modules = dict(modules, cases=modules["none_cases"])
            A.need(A.same(N.bind_reference(A, custody, original_modules, path, descriptor["pin"]), value),
                   "all unchanged original28/46 fixed reference predicates")
        else:
            K = modules["cases"]
            A.need(value["schema"] == "heptatorch.public-backward-inputs.actual-torch-reference.v1"
                   and value["status"] == "PASS_COMPLETE_ACTUAL_TORCH_BACKWARD_INPUTS35_48"
                   and A.same(value["cases_source"], FIXED["cases"])
                   and value["case_count"] == 35 and value["backward_attempts"] == 48
                   and value["observed_successes"] == 41 and value["observed_released_errors"] == 2
                   and value["observed_Saved_version_errors"] == 3 and value["observed_requires_grad_errors"] == 2
                   and value["actual_Torch_executed"] is True and value["actual_native_HIA"] is False
                   and value["native_numeric_qualification"] is False and value["full_PyTorch_qualification"] is False
                   and value["source_semantics_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
                   and value["actual_oracle_build_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
                   and len(value["cases"]) == 35, "all35 actual fixed-wheel selected-input rows and48 outcomes")
            for case, record in zip(K.case_plan(), value["cases"]):
                K.validate_case(record, case)
            A.need(sum(len(row["steps"]) for row in value["cases"]) == 57,
                   "all57 actual steps, including9 mutations/gradient actions")
        values[role], readbacks[role] = value, readback
    custody.stable()
    return values, readbacks


def native_api_class(N):
    class NativeInputsAPI(N.NativeAPI):
        def __init__(self, A, K, live, case):
            super().__init__(A, K, live, case)
            self.warning_records = []
            self.last_mode1_expected = None
            self.last_mode1_step = None
            self.last_retain_expected = []

        def call(self, label, operation):
            with warnings.catch_warnings(record=True) as captured:
                warnings.simplefilter("always")
                try:
                    return super().call(label, operation)
                finally:
                    self.warning_records.extend(dict(category=w.category.__name__,
                        message=str(w.message),filename=w.filename,lineno=w.lineno) for w in captured)

        def retains(self, value, label):
            result = self.call(label, lambda: value.retains_grad)
            self.A.need(type(result) is bool, "actual complete public retained-gradient flag")
            return result

        def retain(self, value, label):
            return self.call(label, value.retain_grad)

        def assign_grad(self, value, gradient, label):
            return self.call(label, lambda: setattr(value, "grad", gradient))

        def mode1_frames(self):
            frames, retains = [], []
            for row in self.last_backward_records:
                raw = bytes.fromhex(row["application_body_hex"])
                self.A.need(len(raw) >= 32, "whole actual selected-input public request")
                magic,count,length,reserved = struct.unpack_from("<8s3Q",raw)
                self.A.need(length == len(raw) and 32 + count * 64 <= length,
                            "complete original selected-input record length")
                for index in range(count):
                    command = list(struct.unpack_from("<8Q",raw,32+index*64))
                    if command[0] == 93:
                        self.A.need(magic == b"HTORCH03" and count == 1 and reserved == 0
                                    and length == 96, "one exact original retain_grad frame")
                        retains.append(command)
                    if command[0] == 142:
                        self.A.need(magic == b"HTORCH03" and count == 1 and reserved == 0
                                    and length == 96 and command == self.last_mode1_expected,
                                    "all eight real mode1 words match the actual public selected objects")
                        frames.append(row)
            self.A.need(retains == self.last_retain_expected,
                        "all actual native retain_grad requests match the ordered valid target prefix")
            return frames

        def backward_inputs(self, value, seed, retain, inputs, label):
            ordinal = int(label.removeprefix("step-"))
            self.A.need(label == "step-" + str(ordinal), "exact complete selected-input step label")
            step = self.case["steps"][ordinal]
            self.A.need(step["kind"] == "backward-inputs" and step["retain"] == retain,
                        "same complete original selected-input request")
            handles, requires = {}, {}
            for fact in self.snapshot_facts:
                if fact["label"].startswith("forward-"):
                    name = fact["label"][len("forward-"):]
                    self.A.need(name not in handles, "one complete original forward object snapshot")
                    handles[name] = int(fact["handle"])
                    requires[name] = fact["metadata"]["requires_grad"]
            targets = [handles[name] for name in step["targets"]]
            retain_word = 1 if retain == "True" else 0
            self.last_mode1_expected = [142,value._handle,0 if seed is None else seed._handle,
                targets[0],targets[1] if len(targets)==2 else 0,len(targets),retain_word,1]
            self.last_mode1_step = step
            self.last_retain_expected = []
            for name in step["targets"]:
                if not requires[name]:
                    break
                self.last_retain_expected.append([93,handles[name],0,0,0,0,0,0])
            args = dict(inputs=inputs)
            if seed is not None:
                args["gradient"] = seed
            if retain != "default":
                args["retain_graph"] = {"None":None,"False":False,"True":True}[retain]
            first = len(self.live.records)
            try:
                result = self.call(label + "-backward-inputs", lambda: value.backward(**args))
            finally:
                self.last_backward_records = self.live.records[first:]
            frames = self.mode1_frames()
            self.A.need(len(frames) == 1 and frames[0]["status"] == 0
                        and result is None, "one actual successful native mode1 backward")
            return result

        def classify_backward_error(self, error):
            frames = self.mode1_frames()
            if not frames:
                self.A.need(type(error) is RuntimeError
                            and str(error) == "can't retain_grad on Tensor that has requires_grad=False"
                            and self.last_mode1_step["expected"] == "requires-grad-error",
                            "exact public invalid-target refusal before any mode1 native frame")
                self.error_facts.append(dict(kind="requires-grad-error",
                    public_pre_dispatch_rejection=True,complete_backward_frames=[],
                    complete_public_observation_frames=self.last_backward_records))
                return "requires-grad-error"
            self.A.need(isinstance(error, RuntimeError) and len(frames) == 1,
                        "one complete original native mode1 failure")
            row = frames[0]
            self.A.need(type(row["status"]) is int and row["status"] in (6,10,12),
                        "only actual native Saved6/released10/no-gradient12 semantic failures")
            category = {6:"saved-version-error",10:"released-graph-error",12:"requires-grad-error"}[row["status"]]
            self.error_facts.append(dict(kind=category,original_native_error=row["status"],
                complete_backward_frame=row,exact_error_text_qualified=False))
            return category
    return NativeInputsAPI


def exercise_inputs(A,K,N,live,family):
    API = native_api_class(N)
    results = []
    for case,expected in zip(K.case_plan(),family["cases"]):
        api = API(A,K,live,case)
        live.current_api = api
        actual = K.execute_case(api,case)
        K.validate_case(actual,case)
        A.need(A.same(K.comparable(actual),K.comparable(expected)),
               "all35 complete actual selected/unselected gradient,retain,identity,version and error-state observations equal fixed Torch")
        value = dict(case_result=actual,actual_reference=expected,full_comparable_equality=True,
                     exact_error_text_qualified=False,actual_snapshot_facts=api.snapshot_facts,
                     actual_error_facts=api.error_facts)
        value["cleanup"] = api.cleanup()
        results.append(value)
        if isinstance(live,N.Live):
            modules_reference = live.modules["reference"]
            modules_reference.put_report(A,live.output / ("case-"+str(len(results)-1).zfill(2)+".json"),A.encode(value))
    A.need(len(results) == 35, "all35 selected-input native cases without skipping errors")
    return results

def verify_inputs_transport(A, modules, package, binary_pin, output, records, custody):
    N = sys.modules[package.__name__ + "._native"]
    names = ("requests.frames.bin", "responses.frames.bin", "frames.jsonl", "transport.json",
             "stderr.bin", "stdout-after-responses.bin")
    raw = {name: custody.read(output / "transport" / name, limit=64 << 20) for name in names}
    parse = modules["public_support"].parse_envelopes
    requests, responses = parse(A, raw["requests.frames.bin"], b"HTOWNR01"), parse(A, raw["responses.frames.bin"], b"HTOWNS01")
    A.need(raw["frames.jsonl"].endswith(b"\n"), "complete original transport journal")
    events = [A.decode(line) for line in raw["frames.jsonl"].splitlines()]
    summary = A.decode(raw["transport.json"])
    A.need(len(requests) == len(responses) == len(events) == len(records) + 1 <= 10000
           and summary["process_stopped"] is True and summary["clean_eof"] is True
           and type(summary["exit_code"]) is int and summary["exit_code"] == 0
           and summary["error"] is None and summary["cleanup_errors"] == []
           and summary["automatic_request_retry"] is False
           and summary["attempted_frames"] == summary["completed_frames"] == len(events)
           and type(summary["pid"]) is int and summary["pid"] > 0, "complete original stopped process, both EOFs, no retry")
    for key in ("binary_before", "binary_after"):
        A.need(A.same(summary[key], {k: binary_pin[k] for k in ("bytes","sha256")}),
               "whole caller-bound original native executable before and after")
    for name in names[:3]:
        pin = A.identity(raw[name])
        A.need(A.same(summary[name], {k: pin[k] for k in ("bytes","sha256")}), "entire original transport identity")
    for key, name in (("stderr","stderr.bin"), ("stdout_after_responses","stdout-after-responses.bin")):
        A.need(raw[name] == b"" and A.same(summary[key], {"bytes":0, "sha256":hashlib.sha256(b"").hexdigest()}),
               "complete terminal stdout/stderr retain both empty EOFs")
    backwards, retains, forward, decoded = [], [], 0, []
    allowed = {2,13,41,53,91,92,93,94,96,97,98,142,201,60082,60130,60133,60135,61139}
    for number, (request, response, event) in enumerate(zip(requests, responses, events), 1):
        body = request["body"]
        expected = N.encode_packet([(60082,0,1)]) if number == 1 else bytes.fromhex(records[number-2]["application_body_hex"])
        A.need(body == expected and len(body) >= 32, "whole real public request retained")
        magic, count, length, versioned = struct.unpack_from("<8s3Q", body)
        A.need(magic in (b"HTORCH03",b"HTINSP01") and length == len(body) and 1 <= count <= 2
               and versioned == (1 if magic == b"HTINSP01" else 0)
               and 32 + count * 64 <= length, "complete original ordinary/physical-inspection frame")
        commands = [list(struct.unpack_from("<8Q", body, 32 + index * 64)) for index in range(count)]
        A.need(all(command[0] in allowed for command in commands), "only original lifecycle public opcode domain")
        if magic == b"HTINSP01":
            A.need(count == 1 and commands[0][0] == 96 and commands[0][2] == 6 and length == 96,
                   "exact physical metadata inspection profile")
        for command in commands:
            if command[0] == 142:
                A.need(magic == b"HTORCH03" and count == 1 and length == 96 and versioned == 0
                       and command[5] in (1, 2) and command[6] in (0, 1) and command[7] == 1
                       and command[3] != 0 and (command[4] == 0 if command[5] == 1 else command[4] != 0),
                       "one original eight-word native mode1 selected-input request")
                backwards.append(command)
            if command[0] == 93:
                A.need(magic == b"HTORCH03" and count == 1 and length == 96 and versioned == 0
                       and command[1] != 0 and command[2:] == [0] * 6,
                       "one original complete retain_grad request")
                retains.append(command)
            if command[0] == 2:
                forward += 1
        rows, status = (), 0
        try:
            rows = N._parse_response(response["body"])
        except N.NativeError as error:
            status = error.status
        values = [dict(opcode=r.opcode,value=r.value,payload_hex=r.payload.hex()) for r in rows]
        A.need(set(event) == {"frame","request","response","status"}
               and type(event["frame"]) is int and event["frame"] == number
               and type(event["status"]) is int and event["status"] == status,
               "whole actual event bound to exact original response")
        for key, whole in (("request",request["raw"]),("response",response["raw"])):
            pin = A.identity(whole)
            A.need(A.same(event[key],{k:pin[k] for k in ("bytes","sha256")}),"complete envelope hash equality")
        if number == 1:
            A.need(status == 0 and values == [dict(opcode=60082,value=2,payload_hex="")],
                   "actual initialization acknowledgement retained")
        else:
            record = records[number-2]
            A.need(record["frame_start"] == number-1 and record["frame_end"] == number
                   and record["status"] == status and A.same(record["rows"],values),
                   "entire successful or refused response agrees with its actual observation")
        decoded.append(dict(frame=number, commands=commands, status=status, rows=values,
                            request=A.identity(request["raw"]),response=A.identity(response["raw"])))
    A.need(len(backwards) == 46 and forward == 56 and len(retains) == 59,
           "all actual56 forward,46 mode1 native and59 retain commands; two of48 public attempts refuse before142")
    return dict(summary=summary, complete_frames=decoded, backward_commands=backwards,
                retain_commands=retains, public_backward_attempts=48,
                actual_selected_input_protocol=True), [response["body"] for response in responses]

def run_inputs_phase(A, custody, modules, loader, client, root, binary, binary_pin, output, family):
    N = modules["original_worker"]
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.public-backward-inputs.actual-session.v1",
        status="ENTERED_ONCE", case_count=35, backward_attempts=48, total_steps=57, actual_native_HIA=False,
        binary=dict(path=str(binary), **binary_pin), client14={n:A.identity(b) for n,b in client.items()},
        cases=[], complete_records=[], complete_owners=[], primary_failure=None, retention_failures=[])
    live = primary = None
    package_name = "backward_inputs_current"
    with loader.import_client(client, root, package_name) as package:
        try:
            live = N.Live(A, custody, modules, package, binary, binary_pin, output)
            report["actual_native_HIA"] = True
            report["cases"] = exercise_inputs(A, modules["cases"], N, live, family)
        except BaseException as error:
            primary = error
            report["primary_failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
            A.put(output / "FAILURE.json", A.encode(report["primary_failure"]))
            if live is not None and getattr(live, "current_api", None) is not None:
                api = live.current_api
                report["partial_case"] = api.partial_case
                report["partial_snapshot_facts"] = api.snapshot_facts
                report["partial_error_facts"] = api.error_facts
                try:
                    report["failure_cleanup"] = api.cleanup()
                except BaseException as closing:
                    report["retention_failures"].append(dict(type=type(closing).__name__, message=str(closing),
                                                            traceback=traceback.format_exc()))
        finally:
            if live is not None:
                try:
                    live.close()
                except BaseException as error:
                    report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                            traceback=traceback.format_exc()))
                    if primary is None:
                        primary = error
                report["complete_records"], report["complete_owners"] = live.records, live.owners
            try:
                report["complete_files_before_report"] = N.output_files(A, custody, output)
            except BaseException as error:
                report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                        traceback=traceback.format_exc()))
                if primary is None:
                    primary = error
            transport_path = output / "transport/transport.json"
            if transport_path.is_file():
                try:
                    terminal = A.decode(custody.read(transport_path, limit=4 << 20))
                    A.need(type(terminal["attempted_frames"]) is int
                           and A.same(terminal["binary_before"], {k:binary_pin[k] for k in ("bytes","sha256")}),
                           "actual failed-session execution evidence")
                    report["actual_native_HIA"] = terminal["attempted_frames"] > 0
                except BaseException as error:
                    report["retention_failures"].append(dict(type=type(error).__name__,message=str(error),
                                                            traceback=traceback.format_exc()))
                    if primary is None:
                        primary = error
            report["status"] = "PASS_COMPLETE_ACTUAL_BACKWARD_INPUTS_SESSION" if primary is None else "FAIL_ACTUAL_BACKWARD_INPUTS_SESSION"
            modules["reference"].put_report(A, output / "report.json", A.encode(report))
    if primary is not None:
        raise primary
    return read_inputs_phase(A, custody, modules, loader, client, root, binary, binary_pin, output, family)

def read_inputs_phase(A, custody, modules, loader, client, root, binary, binary_pin, output, family):
    N = modules["original_worker"]
    raw = custody.read(output / "report.json", limit=REPORT_LIMIT_BYTES)
    report = A.decode(raw)
    A.need(report["schema"] == "heptatorch.public-backward-inputs.actual-session.v1"
           and report["status"] == "PASS_COMPLETE_ACTUAL_BACKWARD_INPUTS_SESSION"
           and report["case_count"] == 35 and report["backward_attempts"] == 48
           and report["total_steps"] == 57 and report["actual_native_HIA"] is True
           and report["primary_failure"] is None and report["retention_failures"] == []
           and A.same(report["binary"], dict(path=str(binary), **binary_pin))
           and A.same(report["client14"], {n:A.identity(b) for n,b in client.items()})
           and len(report["cases"]) == 35, "entire actual stopped session and fixed sources")
    files = N.output_files(A, custody, output, excluding=("report.json",))
    A.need(A.same(files, report["complete_files_before_report"]), "all whole actual session files retained unchanged")
    package_name = "backward_inputs_current"
    with loader.import_client(client, root, package_name) as package:
        transport, responses = verify_inputs_transport(A, modules, package, binary_pin, output,
                                                         report["complete_records"], custody)
        read_owner = N.owner_reader(A, custody, modules, output, report["complete_owners"], files)
        replay = N.Replay(A, modules, package, binary, binary_pin, output, report["complete_records"],
                        report["complete_owners"], read_owner, responses)
        try:
            values = exercise_inputs(A, modules["cases"], N, replay, family)
        finally:
            replay.close()
        replay.finish()
        A.need(A.same(values, report["cases"]), "entire actual public case/Owner/error/lifetime evidence exactly replayed")
    for ordinal, value in enumerate(values):
        body = custody.read(output / ("case-" + str(ordinal).zfill(2) + ".json"), limit=8 << 20)
        A.need(A.same(A.decode(body), value), "whole original per-case file equals replayed actual result")
    custody.stable()
    return dict(report=dict(path=str(output / "report.json"), **A.identity(raw)), case_count=35, backward_attempts=48, total_steps=57,
        complete_cases=values, complete_transport=transport, complete_original_files=files,
        all_Owner_bytes_replayed=True, all_frames_replayed=True, no_process_started_by_reader=True,
        full_PyTorch_qualification=False)

def verify_stopped_prefix(A, modules, package, binary_pin, output, records, custody):
    N = sys.modules[package.__name__ + "._native"]
    names = ("requests.frames.bin", "responses.frames.bin", "frames.jsonl", "transport.json",
             "stderr.bin", "stdout-after-responses.bin")
    raw = {name: custody.read(output / "transport" / name, limit=64 << 20) for name in names}
    parse = modules["public_support"].parse_envelopes
    requests, responses = parse(A, raw["requests.frames.bin"], b"HTOWNR01"), parse(A, raw["responses.frames.bin"], b"HTOWNS01")
    A.need(raw["frames.jsonl"].endswith(b"\n"), "complete original transport journal")
    events = [A.decode(line) for line in raw["frames.jsonl"].splitlines()]
    summary = A.decode(raw["transport.json"])
    A.need(len(requests) == len(responses) == len(events) == len(records) + 1 <= 10000
           and summary["process_stopped"] is True and summary["clean_eof"] is True
           and type(summary["exit_code"]) is int and summary["exit_code"] == 0
           and summary["error"] is None and summary["cleanup_errors"] == []
           and summary["automatic_request_retry"] is False
           and summary["attempted_frames"] == summary["completed_frames"] == len(events)
           and type(summary["pid"]) is int and summary["pid"] > 0, "complete original stopped process, both EOFs, no retry")
    for key in ("binary_before", "binary_after"):
        A.need(A.same(summary[key], {k: binary_pin[k] for k in ("bytes","sha256")}),
               "whole caller-bound original native executable before and after")
    for name in names[:3]:
        pin = A.identity(raw[name])
        A.need(A.same(summary[name], {k: pin[k] for k in ("bytes","sha256")}), "entire original transport identity")
    for key, name in (("stderr","stderr.bin"), ("stdout_after_responses","stdout-after-responses.bin")):
        A.need(raw[name] == b"" and A.same(summary[key], {"bytes":0, "sha256":hashlib.sha256(b"").hexdigest()}),
               "complete terminal stdout/stderr retain both empty EOFs")
    backwards, retains, forward, decoded = [], [], 0, []
    allowed = {2,13,41,53,57,58,91,92,93,94,96,97,98,142,201,60082,60130,60133,60135,61139}
    for number, (request, response, event) in enumerate(zip(requests, responses, events), 1):
        body = request["body"]
        expected = N.encode_packet([(60082,0,1)]) if number == 1 else bytes.fromhex(records[number-2]["application_body_hex"])
        A.need(body == expected and len(body) >= 32, "whole real public request retained")
        magic, count, length, versioned = struct.unpack_from("<8s3Q", body)
        A.need(magic in (b"HTORCH03",b"HTINSP01") and length == len(body) and 1 <= count <= 2
               and versioned == (1 if magic == b"HTINSP01" else 0)
               and 32 + count * 64 <= length, "complete original ordinary/physical-inspection frame")
        commands = [list(struct.unpack_from("<8Q", body, 32 + index * 64)) for index in range(count)]
        A.need(all(command[0] in allowed for command in commands), "only original lifecycle public opcode domain")
        if magic == b"HTINSP01":
            A.need(count == 1 and commands[0][0] == 96 and commands[0][2] == 6 and length == 96,
                   "exact physical metadata inspection profile")
        for command in commands:
            if command[0] == 142:
                A.need(magic == b"HTORCH03" and count == 1 and length == 96 and versioned == 0
                       and command[5] in (1, 2) and command[6] in (0, 1) and command[7] == 1
                       and command[3] != 0 and (command[4] == 0 if command[5] == 1 else command[4] != 0),
                       "one original eight-word native mode1 selected-input request")
                backwards.append(command)
            if command[0] == 93:
                A.need(magic == b"HTORCH03" and count == 1 and length == 96 and versioned == 0
                       and command[1] != 0 and command[2:] == [0] * 6,
                       "one original complete retain_grad request")
                retains.append(command)
            if command[0] == 2:
                forward += 1
        rows, status = (), 0
        try:
            rows = N._parse_response(response["body"])
        except N.NativeError as error:
            status = error.status
        values = [dict(opcode=r.opcode,value=r.value,payload_hex=r.payload.hex()) for r in rows]
        A.need(set(event) == {"frame","request","response","status"}
               and type(event["frame"]) is int and event["frame"] == number
               and type(event["status"]) is int and event["status"] == status,
               "whole actual event bound to exact original response")
        for key, whole in (("request",request["raw"]),("response",response["raw"])):
            pin = A.identity(whole)
            A.need(A.same(event[key],{k:pin[k] for k in ("bytes","sha256")}),"complete envelope hash equality")
        if number == 1:
            A.need(status == 0 and values == [dict(opcode=60082,value=2,payload_hex="")],
                   "actual initialization acknowledgement retained")
        else:
            record = records[number-2]
            A.need(record["frame_start"] == number-1 and record["frame_end"] == number
                   and record["status"] == status and A.same(record["rows"],values),
                   "entire successful or refused response agrees with its actual observation")
        decoded.append(dict(frame=number, commands=commands, status=status, rows=values,
                            request=A.identity(request["raw"]),response=A.identity(response["raw"])))
    return dict(summary=summary, complete_frames=decoded, backward_commands=backwards,
                retain_commands=retains, observed_forward_commands=forward,
                complete_existing_records_verified=True, original_numeric_gates_not_replaced=True,
                native_numeric_qualification=False, full_PyTorch_qualification=False,
                purpose="stopped-process evidence only; a failed phase remains failed"), [response["body"] for response in responses]


def freeze(A, value):
    return A.decode(A.encode(value))


def phase_summary(A, value, readback_file):
    return dict(report=value["report"], complete_stopped_readback=readback_file,
                complete_stopped_value=A.identity(A.encode(value)),
                all_Owner_bytes_replayed=value["all_Owner_bytes_replayed"],
                all_frames_replayed=value["all_frames_replayed"],
                no_process_started_by_reader=value["no_process_started_by_reader"],
                cases=len(value["complete_cases"]))


def numerical_projection(modules, phases):
    K, old = modules["cases"], modules["none_cases"]
    return dict(original_None_before=[
        dict(case=row["case"], error=row["error"], new_frames=row["new_frames"],
             whole_owner_unchanged=row["whole_owner_unchanged"])
        for row in phases["before"]["complete_cases"]],
        original_None_after=[old.comparable(row["case_result"])
                             for row in phases["after"]["complete_cases"]],
        selected_inputs=[K.comparable(row["case_result"])
                         for row in phases["inputs"]["complete_cases"]])


def read_phase_stop(A, custody, modules, loader, client, root, binary, binary_pin,
                    output, name, failure):
    """Whole stopped evidence for a failed phase; no numerical or Owner-zero admission."""
    N = modules["original_worker"]
    A.need(name in ("before", "after", "inputs")
           and type(failure) is dict and set(failure) == {"type", "message", "traceback"}
           and all(type(value) is str for value in failure.values()),
           "one preserved complete phase failure")
    raw = custody.read(output / "report.json", limit=REPORT_LIMIT_BYTES)
    report = A.decode(raw)
    inputs = name == "inputs"
    schema = ("heptatorch.public-backward-inputs.actual-session.v1" if inputs else
              "heptatorch.public-backward-retain-none.actual-session.v1")
    statuses = (("PASS_COMPLETE_ACTUAL_BACKWARD_INPUTS_SESSION", "FAIL_ACTUAL_BACKWARD_INPUTS_SESSION")
                if inputs else ("PASS_COMPLETE_ACTUAL_BACKWARD_SESSION", "FAIL_ACTUAL_BACKWARD_SESSION"))
    A.need(report["schema"] == schema and report["status"] in statuses
           and report["actual_native_HIA"] is True
           and A.same(report["binary"], dict(path=str(binary), **binary_pin))
           and A.same(report["client14"], {n:A.identity(b) for n,b in client.items()}),
           "whole original failed or reader-refused phase and exact client/image identities")
    if inputs:
        A.need(report["case_count"] == 35 and report["backward_attempts"] == 48
               and report["total_steps"] == 57, "unchanged selected-input population")
    else:
        A.need(report["original_before_client"] is (name == "before"),
               "unchanged original None phase identity")
    files = N.output_files(A, custody, output, excluding=("report.json",))
    A.need(A.same(files, report["complete_files_before_report"]),
           "every original phase file retained byte-for-byte before stop-only admission")
    with loader.import_client(client, root, "backward_inputs_stop_" + name) as package:
        transport, unused_responses = verify_stopped_prefix(
            A, modules, package, binary_pin, output, report["complete_records"], custody)
        read_owner = N.owner_reader(A, custody, modules, output, report["complete_owners"], files)
        for item in report["complete_owners"]:
            read_owner(item)
    custody.read(binary, binary_pin, 64 << 20)
    custody.stable()
    return dict(schema="heptatorch.public-backward-inputs.failed-phase-stop.v1",
        status="PASS_COMPLETE_STOP_EVIDENCE_ONLY_FAILED_PHASE_REMAINS_FAILED",
        phase=name, failure=failure, report=dict(path=str(output / "report.json"), **A.identity(raw)),
        original_status=report["status"], original_primary_failure=report["primary_failure"],
        original_retention_failures=report["retention_failures"],
        complete_transport=transport, complete_owners=report["complete_owners"],
        complete_original_files=files, all_retained_Owner_carriers_read=True,
        complete_existing_frames_and_both_EOFs_verified=True, stopped=True,
        safe_to_start_independent_next_phase=True, no_process_started_by_reader=True,
        original_Owner_zero_and_numeric_gates_not_relaxed=True,
        native_numeric_qualification=False, full_PyTorch_qualification=False)


def run_native(A, custody, I, repository, binary, expected_binary_pin,
               references, output, client_admission):
    root, modules, loader, before, client, source = load_inputs(
        A, custody, I, repository, client_admission, binary, expected_binary_pin,
        producer_context="child")
    N, R = modules["original_worker"], modules["reference"]
    N.exact_pin(A, expected_binary_pin)
    output, binary = Path(output).absolute(), Path(binary).absolute()
    A.no_links(output.parent)
    A.need(not output.exists() and not output.is_symlink() and output.parent.is_dir()
           and not output.is_relative_to(root) and not root.is_relative_to(output),
           "fresh external output for one complete same-image lifecycle gate")
    custody.read(binary, expected_binary_pin, 64 << 20)
    families, complete_refs = bind_references(A, custody, root, modules, references)
    output.mkdir(mode=0o700)
    source_fact = R.put_report(A, output / "source-admission.json", A.encode(source))
    reference_facts = {
        name: R.put_report(A, output / ("reference-" + name + "-complete-readback.json"), A.encode(value))
        for name, value in complete_refs.items()}
    report = dict(schema=SCHEMA, status="ENTERED_ONCE", input=I,
        client_admission=client_admission, complete_source_admission=source_fact,
        references=references, complete_reference_readbacks=reference_facts,
        binary=dict(path=str(binary), **expected_binary_pin), phases={}, primary_failure=None,
        phase_attempts=[], phase_failures=[], stopped_phase_names=[],
        all_started_phases_stopped=False,
        retention_failures=[], actual_native_HIA=False, native_numeric_qualification=False,
        full_PyTorch_qualification=False, HIA_source_authority="caller verified same-job53-unit two-cold image")
    primary, values = None, {}
    original_modules = dict(modules, cases=modules["none_cases"], reference=modules["none_reference"])
    try:
        for name, function, selected_client, selected_modules, family, extra in (
                ("before", N.run_phase, before, original_modules, families["none"], (True,)),
                ("after", N.run_phase, client, original_modules, families["none"], (False,)),
                ("inputs", run_inputs_phase, client, modules, families["inputs"], ())):
            report["phase_attempts"].append(name)
            try:
                returned = function(A, custody, selected_modules, loader, selected_client, root, binary,
                                    expected_binary_pin, output / name, family, *extra)
                returned = freeze(A, returned)
                read_function = read_inputs_phase if name == "inputs" else N.read_phase
                readback = freeze(A, read_function(A, custody, selected_modules, loader, selected_client,
                    root, binary, expected_binary_pin, output / name, family, *extra))
                A.need(A.same(returned, readback), "complete immediate pure stopped readback equals frozen native return: " + name)
                values[name] = readback
                fact = R.put_report(A, output / (name + "-complete-readback.json"), A.encode(readback))
                report["phases"][name] = phase_summary(A, readback, fact)
                report["stopped_phase_names"].append(name)
            except BaseException as error:
                failure = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
                report["phase_failures"].append(dict(phase=name, failure=failure))
                if primary is None:
                    primary = error
                    report["primary_failure"] = failure
                entry = dict(status="FAIL_PRESERVED_STOP_NOT_PROVEN", failure=failure,
                             safe_to_start_independent_next_phase=False)
                report["phases"][name] = entry
                try:
                    stopped = freeze(A, read_phase_stop(A, custody, selected_modules, loader, selected_client,
                        root, binary, expected_binary_pin, output / name, name, failure))
                    fact = R.put_report(A, output / (name + "-failed-stop-readback.json"), A.encode(stopped))
                    entry.update(status="FAIL_PRESERVED_COMPLETE_STOP_PROVEN",
                                 complete_stopped_readback=fact,
                                 complete_stopped_value=A.identity(A.encode(stopped)),
                                 safe_to_start_independent_next_phase=True)
                    report["stopped_phase_names"].append(name)
                except BaseException as stop_error:
                    entry["stop_evidence_failure"] = dict(type=type(stop_error).__name__,
                        message=str(stop_error), traceback=traceback.format_exc())
                    break
        report["all_started_phases_stopped"] = (
            report["phase_attempts"] == report["stopped_phase_names"] and bool(report["phase_attempts"]))
        if primary is not None:
            raise primary
        A.need(report["phase_attempts"] == ["before", "after", "inputs"]
               and report["all_started_phases_stopped"] and report["phase_failures"] == [],
               "all original and selected-input phase gates passed independently")
        report["complete_numerical_observations"] = numerical_projection(modules, values)
        report["native_numeric_qualification"] = True
    except BaseException as error:
        if primary is None:
            primary = error
            report["primary_failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        R.put_report(A, output / "FAILURE.json", A.encode(report["primary_failure"]))
    finally:
        retained = {}
        for name in ("before", "after", "inputs"):
            path = output / name / "report.json"
            if path.is_file():
                try:
                    raw = custody.read(path, limit=REPORT_LIMIT_BYTES)
                    value = A.decode(raw)
                    expected_schema = ("heptatorch.public-backward-inputs.actual-session.v1" if name == "inputs"
                                       else "heptatorch.public-backward-retain-none.actual-session.v1")
                    A.need(value["schema"] == expected_schema and type(value["actual_native_HIA"]) is bool,
                           "complete original actual per-session execution fact")
                    retained[name] = dict(path=str(path), **A.identity(raw))
                    report["actual_native_HIA"] |= value["actual_native_HIA"]
                except BaseException as error:
                    report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                            traceback=traceback.format_exc()))
                    if primary is None:
                        primary = error
        report["retained_session_reports"] = retained
        try:
            report["complete_output_files_before_report"] = N.output_files(A, custody, output)
            custody.stable()
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                    traceback=traceback.format_exc()))
            if primary is None:
                primary = error
        if primary is not None:
            report["native_numeric_qualification"] = False
            if report["primary_failure"] is None:
                report["primary_failure"] = report["retention_failures"][0]
        report["status"] = PASS if primary is None else "FAIL_ACTUAL_PUBLIC_BACKWARD_INPUTS"
        R.put_report(A, output / "report.json", A.encode(report))
    if primary is not None:
        raise primary
    return read_native(A, custody, I, repository, binary, expected_binary_pin,
                       references, output, client_admission)


def read_native(A, custody, I, repository, binary, expected_binary_pin,
                references, output, client_admission, *, producer_context="child"):
    root, modules, loader, before, client, source = load_inputs(
        A, custody, I, repository, client_admission, binary, expected_binary_pin,
        producer_context=producer_context)
    N, R = modules["original_worker"], modules["reference"]
    N.exact_pin(A, expected_binary_pin)
    output, binary = Path(output).absolute(), Path(binary).absolute()
    A.no_links(output)
    custody.read(binary, expected_binary_pin, 64 << 20)
    families, complete_refs = bind_references(A, custody, root, modules, references)
    raw = custody.read(output / "report.json", limit=REPORT_LIMIT_BYTES)
    report = A.decode(raw)
    A.need(report["schema"] == SCHEMA and report["status"] == PASS
           and report["primary_failure"] is None and report["retention_failures"] == []
           and report["phase_attempts"] == report["stopped_phase_names"] == ["before", "after", "inputs"]
           and report["phase_failures"] == [] and report["all_started_phases_stopped"] is True
           and report["actual_native_HIA"] is True and report["native_numeric_qualification"] is True
           and report["full_PyTorch_qualification"] is False
           and A.same(report["input"], I) and A.same(report["client_admission"], client_admission)
           and A.same(report["references"], references)
           and A.same(report["binary"], dict(path=str(binary), **expected_binary_pin)),
           "complete same-image input, SOURCE, references and native gate report")
    source_raw = custody.read(output / "source-admission.json",
                             report["complete_source_admission"], REPORT_LIMIT_BYTES)
    A.need(A.same(A.decode(source_raw), source)
           and A.same(report["complete_source_admission"],
                      dict(path=str(output / "source-admission.json"), **A.identity(source_raw))),
           "entire source admission readback value and all original identities unchanged")
    reference_facts = {}
    for name, value in complete_refs.items():
        path = output / ("reference-" + name + "-complete-readback.json")
        reference_raw = custody.read(path, report["complete_reference_readbacks"][name], REPORT_LIMIT_BYTES)
        A.need(A.same(A.decode(reference_raw), value), "entire original private stopped reference readback unchanged")
        reference_facts[name] = dict(path=str(path), **A.identity(reference_raw))
    A.need(A.same(reference_facts, report["complete_reference_readbacks"]),
           "both complete fixed private readback files retained")
    values, phases = {}, {}
    original_modules = dict(modules, cases=modules["none_cases"], reference=modules["none_reference"])
    for name, function, selected_client, selected_modules, family, extra in (
            ("before", N.read_phase, before, original_modules, families["none"], (True,)),
            ("after", N.read_phase, client, original_modules, families["none"], (False,)),
            ("inputs", read_inputs_phase, client, modules, families["inputs"], ())):
        value = freeze(A, function(A, custody, selected_modules, loader, selected_client, root, binary,
                                   expected_binary_pin, output / name, family, *extra))
        path = output / (name + "-complete-readback.json")
        complete = custody.read(path, report["phases"][name]["complete_stopped_readback"], REPORT_LIMIT_BYTES)
        A.need(A.same(A.decode(complete), value) and complete == A.encode(value),
               "whole stopped native return file exactly reproduced, including all Owner/transport observations")
        fact = dict(path=str(path), **A.identity(complete))
        values[name] = value
        phases[name] = phase_summary(A, value, fact)
    A.need(A.same(phases, report["phases"])
           and A.same(report["retained_session_reports"], {n: value["report"] for n, value in values.items()}),
           "all three unchanged complete per-session readbacks and whole report identities")
    projection = numerical_projection(modules, values)
    A.need(A.same(projection, report["complete_numerical_observations"])
           and len(projection["original_None_before"]) == 2
           and len(projection["original_None_after"]) == 28
           and len(projection["selected_inputs"]) == 35
           and sum(len(row["steps"]) for row in projection["selected_inputs"]) == 57,
           "both original pre-dispatch refusals, all28/46 and all35/48 with every57 state observation")
    files = N.output_files(A, custody, output, excluding=("report.json",))
    A.need(A.same(files, report["complete_output_files_before_report"]), "whole final physical native output roster and all bytes stable")
    custody.stable()
    return dict(schema="heptatorch.public-backward-inputs.stopped-native.v1",
        status="PASS_COMPLETE_STOPPED_BACKWARD_INPUTS35_48_AND_NONE28_46",
        report=dict(path=str(output / "report.json"), **A.identity(raw)), phases=phases,
        complete_source_admission=report["complete_source_admission"],
        complete_reference_readbacks=reference_facts, complete_numerical_observations=projection,
        complete_files=files, actual_native_HIA=True, native_numeric_qualification=True,
        full_PyTorch_qualification=False, no_process_started_by_reader=True,
        source_image_authority="caller must separately verify complete same-job SOURCE receipts and both53-unit cold builds")


def read_failed_native(A, custody, I, repository, binary, expected_binary_pin,
                references, output, client_admission, *, producer_context="child"):
    root, modules, loader, before, client, source = load_inputs(
        A, custody, I, repository, client_admission, binary, expected_binary_pin,
        producer_context=producer_context)
    N, R = modules["original_worker"], modules["reference"]
    N.exact_pin(A, expected_binary_pin)
    output, binary = Path(output).absolute(), Path(binary).absolute()
    A.no_links(output)
    custody.read(binary, expected_binary_pin, 64 << 20)
    families, complete_refs = bind_references(A, custody, root, modules, references)
    raw = custody.read(output / "report.json", limit=REPORT_LIMIT_BYTES)
    report = A.decode(raw)
    A.need(report["schema"] == SCHEMA and report["status"] == "FAIL_ACTUAL_PUBLIC_BACKWARD_INPUTS"
           and type(report["primary_failure"]) is dict
           and report["all_started_phases_stopped"] is True
           and report["phase_attempts"] == report["stopped_phase_names"]
           and 1 <= len(report["phase_attempts"]) <= 3
           and report["phase_attempts"] == ["before", "after", "inputs"][:len(report["phase_attempts"])]
           and report["actual_native_HIA"] is True and report["native_numeric_qualification"] is False
           and report["full_PyTorch_qualification"] is False
           and A.same(report["input"], I) and A.same(report["client_admission"], client_admission)
           and A.same(report["references"], references)
           and A.same(report["binary"], dict(path=str(binary), **expected_binary_pin)),
           "complete same-image input, SOURCE, references and native gate report")
    source_raw = custody.read(output / "source-admission.json",
                             report["complete_source_admission"], REPORT_LIMIT_BYTES)
    A.need(A.same(A.decode(source_raw), source)
           and A.same(report["complete_source_admission"],
                      dict(path=str(output / "source-admission.json"), **A.identity(source_raw))),
           "entire source admission readback value and all original identities unchanged")
    reference_facts = {}
    for name, value in complete_refs.items():
        path = output / ("reference-" + name + "-complete-readback.json")
        reference_raw = custody.read(path, report["complete_reference_readbacks"][name], REPORT_LIMIT_BYTES)
        A.need(A.same(A.decode(reference_raw), value), "entire original private stopped reference readback unchanged")
        reference_facts[name] = dict(path=str(path), **A.identity(reference_raw))
    A.need(A.same(reference_facts, report["complete_reference_readbacks"]),
           "both complete fixed private readback files retained")
    A.need(set(report["phases"]) == set(report["phase_attempts"])
           and type(report["phase_failures"]) is list,
           "only the ordered actually attempted independent phases are retained")
    failures = {}
    for row in report["phase_failures"]:
        A.need(set(row) == {"phase", "failure"} and row["phase"] in report["phases"]
               and row["phase"] not in failures, "each original phase failure recorded once")
        failures[row["phase"]] = row["failure"]
    original_modules = dict(modules, cases=modules["none_cases"], reference=modules["none_reference"])
    values, retained = {}, {}
    for name in report["phase_attempts"]:
        selected_client = before if name == "before" else client
        selected_modules = modules if name == "inputs" else original_modules
        if name in failures:
            entry = report["phases"][name]
            A.need(entry["status"] == "FAIL_PRESERVED_COMPLETE_STOP_PROVEN"
                   and entry["safe_to_start_independent_next_phase"] is True
                   and A.same(entry["failure"], failures[name]),
                   "failed phase retained without numerical admission")
            value = freeze(A, read_phase_stop(A, custody, selected_modules, loader, selected_client,
                root, binary, expected_binary_pin, output / name, name, failures[name]))
            path = output / (name + "-failed-stop-readback.json")
            complete = custody.read(path, entry["complete_stopped_readback"], REPORT_LIMIT_BYTES)
            A.need(complete == A.encode(value) and A.same(A.decode(complete), value)
                   and A.same(entry["complete_stopped_value"], A.identity(complete)),
                   "whole original failed-phase stop proof reproduced after all independent phases")
        else:
            function = read_inputs_phase if name == "inputs" else N.read_phase
            family = families["inputs" if name == "inputs" else "none"]
            extra = () if name == "inputs" else (name == "before",)
            value = freeze(A, function(A, custody, selected_modules, loader, selected_client,
                root, binary, expected_binary_pin, output / name, family, *extra))
            path = output / (name + "-complete-readback.json")
            complete = custody.read(path, report["phases"][name]["complete_stopped_readback"], REPORT_LIMIT_BYTES)
            A.need(complete == A.encode(value) and A.same(A.decode(complete), value)
                   and A.same(report["phases"][name],
                              phase_summary(A, value, dict(path=str(path), **A.identity(complete)))),
                   "successful independent phase still satisfies every original numerical and Owner gate")
        retained[name] = value["report"]
        values[name] = dict(path=str(path), **A.identity(complete))
    A.need(A.same(retained, report["retained_session_reports"]),
           "all complete actual per-session report identities retained")
    files = N.output_files(A, custody, output, excluding=("report.json",))
    A.need(A.same(files, report["complete_output_files_before_report"]),
           "whole failed image output roster and every byte stable")
    custody.stable()
    return dict(schema="heptatorch.public-backward-inputs.failed-native-stop.v1",
        status="FAIL_PRESERVED_ALL_STARTED_PHASES_STOPPED",
        report=dict(path=str(output / "report.json"), **A.identity(raw)),
        phase_attempts=report["phase_attempts"], phase_failures=report["phase_failures"],
        primary_failure=report["primary_failure"], retention_failures=report["retention_failures"],
        complete_phase_readbacks=values, retained_session_reports=retained,
        complete_source_admission=report["complete_source_admission"],
        complete_reference_readbacks=reference_facts, complete_files=files,
        all_started_phases_stopped=True, safe_to_start_independent_next_image=True,
        actual_native_HIA=True, native_numeric_qualification=False, full_PyTorch_qualification=False,
        no_process_started_by_reader=True)


def source_controls(A, N, K):
    """Finite Python packet/serialization checks only; no HIA process or gradient model."""
    API = native_api_class(N)
    handles = [(1 << 32) | (1 << 24) | (31 + index) for index in range(3)]
    first, second, output = handles
    expected = [142, output, 0, first, 0, 1, 0, 1]
    retain = [93, first, 0, 0, 0, 0, 0, 0]
    def packet(words, *, magic=b"HTORCH03", count=1, length=96, reserved=0):
        return magic + struct.pack("<3Q", count, length, reserved) + struct.pack("<8Q", *words)
    def check(rows, required, expected_words):
        api = API.__new__(API)
        api.A = A
        api.last_backward_records = [dict(application_body_hex=raw.hex()) for raw in rows]
        api.last_mode1_expected = expected_words
        api.last_retain_expected = required
        return api.mode1_frames()
    positives = [
        ("one-retained-target", [packet(retain), packet(expected)], [retain], expected, 1),
        ("before142-refusal-prefix", [packet(retain)], [retain], expected, 0),
        ("before-first-target-refusal", [], [], expected, 0),
        ("duplicate-target-prefix", [packet(retain), packet(retain),
             packet([142,output,0,first,first,2,1,1])], [retain,retain],
             [142,output,0,first,first,2,1,1], 1),
    ]
    complete = []
    for name, rows, required, words, result_count in positives:
        actual = check(rows, required, words)
        A.need(len(actual) == result_count, "complete positive original packet boundary")
        complete.append(dict(name=name, status="PASS", complete_frames_hex=[r.hex() for r in rows],
                             mode1_records=actual))
    changed = []
    for label, word, value in (("wrong-mode",7,0),("wrong-target",3,second),("wrong-retain",6,1),
                                ("wrong-count",5,2),("wrong-seed",2,second)):
        words = list(expected)
        words[word] = value
        changed.append((label,[packet(retain),packet(words)],[retain],expected))
    changed.extend([
        ("wrong-original-magic",[packet(retain),packet(expected,magic=b"HTINSP01")],[retain],expected),
        ("wrong-reserved",[packet(retain),packet(expected,reserved=1)],[retain],expected),
        ("wrong-whole-length",[packet(retain),packet(expected,length=95)],[retain],expected),
        ("short-header",[b"\0" * 24],[],expected),
        ("missing-retain",[packet(expected)],[retain],expected),
        ("duplicate-retain",[packet(retain),packet(retain),packet(expected)],[retain],expected),
        ("wrong-retain-handle",[packet([93,second,0,0,0,0,0,0]),packet(expected)],[retain],expected),
    ])
    refused = []
    for name, rows, required, words in changed:
        try:
            check(rows, required, words)
        except (ValueError, struct.error) as error:
            refused.append(dict(name=name, status="REJECTED",
                complete_frames_hex=[r.hex() for r in rows],
                error_type=type(error).__name__, error_message=str(error)))
        else:
            raise ValueError("changed actual protocol boundary accepted: " + name)
    A.need(len(complete) == 4 and len(refused) == 12, "all16 actual adapter-format controls")
    plan = K.case_plan()
    counts = {}
    for case in plan:
        for step in case["steps"]:
            counts[step["kind"]] = counts.get(step["kind"], 0) + 1
    A.need(len(plan) == 35 and sum(counts.values()) == 57 and counts ==
           {"backward-inputs":48,"reset-grad":2,"assign-grad":2,"retain-grad":1,"mutate-no-grad":4},
           "all original35/48/57 steps remain complete")
    owner = N.owner_cleanup_source_controls(A)
    return dict(schema="heptatorch.public-backward-inputs.native-format-source.v1",
        status="PASS_COMPLETE_BACKWARD_INPUTS_NATIVE_FORMAT_SOURCE_ONLY",
        complete_four_positive_controls=complete, complete_twelve_rejections=refused,
        native_format_total=16, complete_original_owner_diagnostic_controls=owner,
        original_case_plan=A.identity(A.encode(plan)), case_count=35, all_steps=57,
        backward_attempts=48, complete_action_census=counts,
        actual_CPython=True, synthetic_packet_boundary=True, actual_HIA=False,
        actual_Torch=False, native_numeric_qualification=False, full_PyTorch_qualification=False)


def bootstrap(repository):
    root = Path(repository).absolute()
    pin = FIXED["core"]
    path = root / pin["path"]
    before = path.lstat()
    if path.is_symlink() or not path.is_file() or before.st_nlink != 1 or before.st_size > 1 << 20:
        raise ValueError("complete fixed SOURCE utility must be one bounded regular file")
    raw = path.read_bytes()
    identity = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                    bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if identity != {key:pin[key] for key in identity}:
        raise ValueError("whole fixed SOURCE utility identity")
    A = types.ModuleType("inputs_native_fixed_SOURCE_utility")
    A.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.no_links(root)
    A.no_links(path)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and A.fields(before) == A.fields(path.lstat())
           and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
           and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0 and __debug__, "same actual fixed isolated unoptimized CPython context")
    custody = A.Custody()
    A.need(custody.read(path,pin,1<<20) == raw, "complete fixed utility whole guarded read")
    return A,custody,root


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("run","read","source"))
    p.add_argument("--repository", required=True)
    p.add_argument("--input", required=True)
    p.add_argument("--input-sha256", required=True)
    p.add_argument("--binary")
    p.add_argument("--binary-pin")
    p.add_argument("--references")
    p.add_argument("--client-admission")
    p.add_argument("--output", required=True)
    args = p.parse_args()
    A,custody,root = bootstrap(args.repository)
    path = Path(args.input).absolute()
    A.need(path == root / PREFIX / "native-input.json", "exact complete native input path")
    raw = custody.read(path,limit=1<<20)
    A.need(A.identity(raw)["sha256"] == args.input_sha256, "whole caller-bound native input SHA")
    I = A.decode(raw)
    output = Path(args.output).absolute()
    if args.mode == "source":
        A.need(A.same(I["dependencies"],FIXED) and I["programs"]["native"]["path"] == PREFIX+"native_backward_inputs.py"
               and Path(__file__).absolute() == root / I["programs"]["native"]["path"],
               "actual full SOURCE worker identity")
        custody.read(Path(__file__).absolute(),I["programs"]["native"],1<<20)
        loaded = {}
        for role in ("original_worker","cases"):
            pin=FIXED[role]
            loaded[role]=A.load_module(custody.read(root/pin["path"],pin,1<<20),
                                      root/pin["path"],"inputs_format_"+role)
        A.no_links(output.parent)
        A.need(not output.exists() and not output.is_symlink() and output.parent.is_dir()
               and not output.is_relative_to(root), "fresh external SOURCE observation output")
        output.mkdir(mode=0o700)
        value=source_controls(A,loaded["original_worker"],loaded["cases"])
        fact=A.put(output/"report.json",A.encode(value))
        custody.stable()
        print(json.dumps(dict(status=value["status"],report=fact,native_format_total=16),sort_keys=True),flush=True)
        return
    A.need(all(value is not None for value in (args.binary,args.binary_pin,args.references,args.client_admission)),
           "all actual binary/reference/client-admission inputs required")
    call=run_native if args.mode=="run" else read_native
    value=call(A,custody,I,root,Path(args.binary).absolute(),A.decode(args.binary_pin.encode()),
               A.decode(args.references.encode()),output,A.decode(args.client_admission.encode()))
    print(json.dumps(dict(status=value["status"],report=value["report"]),sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
