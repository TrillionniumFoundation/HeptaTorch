#!/usr/bin/env python3
"""Original optimizer30 and durable diagnostics with exact native-backed lazy Adam binding; comparisons and Runtime methods unchanged."""
import argparse
import base64
import copy
import hashlib
import importlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

PREFIX = "continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/native-qualification-v1"
INPUT_SCHEMA = "heptatorch.optimizer.lazy-adam-state.actual-input.v1"
CHILD_SCHEMA = "heptatorch.training-unified.actual-observations.v1"
REPORT_SCHEMA = "heptatorch.optimizer.lazy-adam-state.actual-gate.v1"
OBSERVATION_FIXED = {
    "contract": {
        "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/observation_contract.py",
        "blob_sha": "a1e603672ddfdfa2927ba0a2f36e246f0a7f5cd6",
        "bytes": 18464,
        "sha256": "3263bb57301eb63fbb513326fa57e7bf14fcb2877d5cf22677873edf21d47c03"
    },
    "contract_derivation": {
        "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/contract-derivation.json",
        "blob_sha": "d8891790d8a6d4be3219717180f548a31df03f60",
        "bytes": 44059,
        "sha256": "774d11091dcd35967f454088a57b4a39d6c648bbe8c275a0f2b13098a4ed9c4c"
    },
    "source_controls": {
        "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/admission_controls.py",
        "blob_sha": "67003c90d337c6898cfcb27ad9b6d9c859dcdca5",
        "bytes": 36759,
        "sha256": "011cd74b821769b3fb06fed2ca495e8e103538c435ac9390e7e81cb113da03cf"
    },
    "held_input": {
        "path": "continuation/optimizer_typed_load_v1/closed-generator-observation-v1/input.json",
        "blob_sha": "535c20ac8dec75259c1d372cf0ab4ecc9fbd1429",
        "bytes": 5125,
        "sha256": "ce259bfdc1949a5bf4a177ee5dea5f435c6287180b25adecb630044c3960e39d"
    },
    "six_view_report": {
        "path": "continuation/actual_collector_terminal_recovery_v1/optimizer30-six-view-source/ddb285e00a82a72d11864db8229455346c63d5ea/decoded-complete-original-view-source-report.json",
        "blob_sha": "d45e6671fb9e77964689c5f940ac43c3bb07bdff",
        "bytes": 85498,
        "sha256": "fa4ab5114b19e186095071f679e2ce265e84598d6a43272e58654e768fb76f0e"
    }
}
ADMITTED_SOURCE_OUTPUT = {
    "schema": "heptatorch.optimizer30.admitted-generator-observation.source.v1",
    "status": "PASS_ACTUAL_ADMISSION_THREE_POSITIVE_FOURTEEN_NEGATIVE_SOURCE_ONLY",
    "source_only": True,
    "actual_CPython": True,
    "actual_native": False,
    "actual_Torch": False,
    "actual_HIA_compiler": False,
    "actual_optimizer_execution": False,
    "actual_tensor_math": False,
    "production_native_workflow_enabled": False,
    "old_failed_workflow_reclassified": False,
    "numerical_qualification_granted": False,
    "original_compare_population_executed": True,
    "original_compare_population_modified": False,
    "original_encoder_modified": False,
    "original_cases_modified": False,
    "positive_controls_passed": 3,
    "negative_controls_passed": 14,
    "total_controls_passed": 17,
    "synthetic_population_execution_count": 5,
    "actual_original_comparator_synthetic_successful_comparisons": 30,
    "complete_compiled_python_count": 11,
    "fixed_files_including_manifest": 18,
    "original_HELD13_report_required_before_wrapper": True,
    "actual_six_view_report_required_before_wrapper": True,
    "exact_original_names_guard_executed": True,
    "native_and_Torch_producer_modules_imported": False,
    "all_complete_historical_inputs_unchanged": True,
    "all_read_fixed_inputs_rechecked": True,
    "complete_retention_errors": [],
    "primary_present": False
}
PROGRESS_FIXED = {
    "journal": {
        "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/native-progress-v1/phase_progress.py",
        "blob_sha": "f7fffa1c0a5507b8e531b7bbb617a2d6bc3422a4",
        "bytes": 19614,
        "sha256": "19f4ea7742e33cfcd791a523644040f17abb8d9502eadaca6f2b4e00701748e9"
    },
    "observer": {
        "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/native-progress-v1/observe_progress.py",
        "blob_sha": "7bacfda600291b040d3ad6b774e50202ff54f5a7",
        "bytes": 7595,
        "sha256": "c5b2e5b131dfbf955ac594dbf575c2a0231941ccac4cfcafdc22c04f9b0db842"
    }
}
BOOTSTRAP = {
    "path": "tests/public_tensor_training_main3908_v1/common.py",
    "blob_sha": "e0977580621dbc7eea905ad0e0aabde87f81ce84",
    "bytes": 5097,
    "sha256": "ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0",
}

def need(value, message):
    if not value:
        raise ValueError("isolated original optimizer candidate: " + message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

def emit_complete_json(role,raw):
    """Transport every original JSON byte in bounded console rows."""
    full=identity(raw)
    count=(len(raw)+32767)//32768
    print(json.dumps(dict(schema="heptatorch.private-reference.complete-json-console-manifest.v1",
        role=role,complete_identity=full,part_count=count),sort_keys=True),flush=True)
    for ordinal,offset in enumerate(range(0,len(raw),32768)):
        part=raw[offset:offset+32768]
        print(json.dumps(dict(schema="heptatorch.private-reference.complete-json-console-part.v1",
            role=role,complete_identity=full,ordinal=ordinal,part_count=count,
            offset_bytes=offset,bytes=len(part),sha256=hashlib.sha256(part).hexdigest(),
            complete_base64=base64.b64encode(part).decode("ascii")),sort_keys=True),flush=True)
    print(json.dumps(dict(schema="heptatorch.private-reference.complete-json-console-end.v1",
        role=role,complete_identity=full,part_count=count,complete=True),sort_keys=True),flush=True)

def fixed(root,pin):
    path=(root/pin["path"]).absolute()
    need(path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),"canonical fixed source")
    raw=path.read_bytes()
    need(identity(raw)=={k:pin[k] for k in ("bytes","sha256","blob_sha")},"whole fixed source "+pin["path"])
    need(path.read_bytes()==raw,"whole stable source")
    return path,raw

def module(root,pin,name,register=False):
    path,raw=fixed(root,pin)
    need(name not in sys.modules,"fresh source module")
    value=types.ModuleType(name)
    value.__file__=str(path)
    if register:
        sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(path.read_bytes()==raw,"whole imported source unchanged")
    return value

def complete_error(error):
    return dict(type_module=type(error).__module__,type=type(error).__name__,
        message=str(error),traceback="".join(traceback.format_exception(error)),
        notes=list(getattr(error,"__notes__",[])))


def fresh(value):
    path = Path(value).absolute()
    need(path.resolve() == path and not path.exists() and not path.is_symlink(),
         "fresh canonical independent output")
    path.mkdir(mode=0o700, parents=True)
    need(path.resolve(strict=True) == path and path.is_dir(), "canonical created output")
    return path

def load_context(args, reference):
    root = args.repository.absolute()
    need(root.resolve(strict=True) == root and Path.cwd().resolve(strict=True) == root,
         "same canonical repository and actual working directory")
    base = module(root, BOOTSTRAP, "optimizer_self_reference_physical")
    input_path = args.input.absolute()
    need(input_path == root/PREFIX/"complete-inputs.json", "one fixed independent input path")
    raw, input_fact = base.whole(input_path)
    need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "complete caller-bound input")
    I = base.decode(raw)
    need(I["schema"] == INPUT_SCHEMA and I["population"] == "optimizer"
         and I["population_count"] == 30 and I["reference_processes"] == 1
         and I["native_processes"] == 2
         and I["supervisor_timeout_seconds"] == 600
         and I["actual_native_execution_requested"] is True
         and I["optimizer_candidate_loading_requested"] is True
         and I["canonical_installation_modified"] is False
         and I["original_comparator_modified"] is False
         and I["generic_address_normalization"] is False
         and I["versioned_observation_contract_requested"] is True,
         "exact original optimizer candidate and closed versioned observation scope")
    need(len(I["files"]) == I["source_files"]
         and len({row["path"] for row in I["files"]}) == len(I["files"]),
         "complete unique physical source population")
    registry = {row["path"]:row for row in I["files"]}
    need(I["program"]["path"] == PREFIX+"/run_optimizer_candidate.py"
         and Path(__file__).resolve(strict=True) == root/I["program"]["path"]
         and registry[I["program"]["path"]] == I["program"], "this exact source-bound program")
    for pin in I["files"]:
        fixed(root, pin)
    for role, pin in I["roles"].items():
        need(registry.get(pin["path"]) == pin, "all exact original module roles: " + role)
    adapter = module(root, I["roles"]["adapter"],
                     "optimizer_self_reference_original_adapter", True)
    adapter.environment(torch=reference)
    env = dict(producer=root, inputs=adapter.Inputs(), G=adapter.B,
               config=dict(production_files={}, basis_files=registry),
               diagnostic=dict(production_files={}, basis_files={}))
    for pin in I["files"]:
        env["inputs"].read(root/pin["path"], pin)
    env["inputs"].read(input_path, input_fact["identity"])
    def original(role):
        pin = I["roles"][role]
        return adapter.module(env, root/pin["path"], "optimizer_self_reference_" + role)
    C = original("training_common")
    spec = C.decode(env["inputs"].read(root/I["roles"]["original_contract"]["path"],
                                      I["roles"]["original_contract"]))
    need(spec["schema"] == "heptatorch.training3997.original-populations.execution-contract.v1"
         and spec["native_execution_enabled"] is False
         and spec["actual_native_qualification"] is None
         and spec["actual_Torch_qualification"] is None
         and spec["old_image_qualification_transferred"] is False,
         "complete historical declaration grants no current installation or native qualification")
    need(spec["populations"]["optimizer"] ==
         dict(count=I["population_count"], names=I["expected_case_names"])
         and spec["pinned_Torch_source_tag"] == I["pinned_Torch_source_tag"]
         and spec["pinned_Torch_source_files"] == I["pinned_Torch_source_files"],
         "original30 census and complete original four Torch source identities")
    for role in ("training_common", "backends", "observer", "readback"):
        pin = I["roles"][role]
        need(spec["production_files"][pin["path"]] == pin
             or spec["production_files"][pin["path"]] ==
                {key:value for key,value in pin.items() if key != "path"},
             "unchanged original execution source role " + role)
    need(spec["population_modules"]["optimizer_cases"] == I["roles"]["optimizer_cases"],
         "unchanged complete original optimizer cases")
    O, Q = original("observer"), original("optimizer_cases")
    modules = dict(observer=O, optimizer_cases=Q)
    need(O.names("optimizer", modules) == I["expected_case_names"]
         and O.COUNTS["optimizer"] == 30, "unchanged original names guard and full population")
    return dict(root=root, base=base, C=C, I=I, env=env, adapter=adapter,
                input_fact=input_fact, spec=spec, modules=modules,
                original=original, private=original("private_boundary"))

def admit_observation(context):
    C, I, env = context["C"], context["I"], context["env"]
    wanted = I["versioned_observation"]
    roles = {
        "contract": "observation_contract",
        "contract_derivation": "observation_contract_derivation",
        "source_controls": "observation_source_controls",
        "held_input": "observation_held_input",
        "six_view_report": "observation_six_view_report",
        "held_source_report": "observation_held_source_report",
        "admission_source_input": "observation_admission_source_input",
        "admission_source_report": "observation_admission_source_report",
    }
    need(set(wanted) == {"schema", *roles}
         and wanted["schema"] == "heptatorch.optimizer30.admitted-observation.numeric-gates.v1",
         "closed complete observation gate roles")
    need(all(wanted[key] == I["roles"][role] for key, role in roles.items())
         and all(wanted[key] == pin for key, pin in OBSERVATION_FIXED.items()),
         "exact immutable observation modules and fixed predecessor inputs")
    raw, facts = {}, {}
    for key in roles:
        pin = wanted[key]
        raw[key] = read_fixed(context, pin)
        reread, fact = C.whole(context["root"]/pin["path"])
        need(reread == raw[key]
             and identity(raw[key]) == {name: pin[name] for name in ("bytes", "sha256", "blob_sha")},
             "entire immutable observation input and original physical reader " + key)
        facts[key] = fact
    S = context["original"]("observation_source_controls")
    K = context["original"]("observation_contract")
    held_input = C.decode(raw["held_input"])
    held_value = C.decode(raw["held_source_report"])
    held_gate = S.verify_held_report(held_value, held_input)
    source_input = C.decode(raw["admission_source_input"])
    source_report = C.decode(raw["admission_source_report"])
    need(source_input["schema"] == "heptatorch.optimizer30.admitted-generator-observation.input.v1"
         and source_input["status"] == "SOURCE_CONTROLS_ONLY_NUMERICAL_QUALIFICATION_PENDING"
         and source_input["sources"]["program"] == wanted["source_controls"]
         and source_input["sources"]["actual_held_source_report"] == wanted["held_source_report"]
         and source_input["sources"]["actual_six_view_report"] == wanted["six_view_report"]
         and set(source_input["sources"]) == set(S.FIXED)|{"program","actual_held_source_report"}
         and all(source_input["sources"][role] == pin for role, pin in S.FIXED.items()),
         "complete SOURCE17 input is the exact current admitted contract and predecessor gate")
    registry = {pin["path"]: pin for pin in I["files"]}
    need(all(registry.get(pin["path"]) == pin for pin in source_input["sources"].values()),
         "every complete admitted SOURCE input belongs to current numeric custody")
    for key, expected in ADMITTED_SOURCE_OUTPUT.items():
        need(key in source_report and type(source_report[key]) is type(expected)
             and source_report[key] == expected,
             "complete actual SOURCE17 output field " + key)
    need(source_report["input"]["identity"] == S.pin_identity(wanted["admission_source_input"])
         and source_report["complete_input_copy"]["identity"] ==
             S.pin_identity(wanted["admission_source_input"]),
         "actual SOURCE17 complete fixed input binding")
    fixed = source_report["complete_fixed_inputs"]
    need(type(fixed) is list and len(fixed) == 17
         and len({row["role"] for row in fixed}) == 17
         and {row["role"]: row["pin"] for row in fixed} == source_input["sources"],
         "all actual SOURCE17 complete fixed source and report inputs")
    for row in fixed:
        need(row["complete_original_fact"]["identity"] == S.pin_identity(row["pin"])
             and row["complete_retained_copy"]["identity"] == S.pin_identity(row["pin"]),
             "all actual SOURCE17 complete original and retained identities")
    compiled = source_report["complete_compiled_python"]
    expected_python = {pin["path"]: pin for pin in source_input["sources"].values()
                       if pin["path"].endswith(".py")}
    need(type(compiled) is list and len(compiled) == 11
         and len({pin["path"] for pin in compiled}) == 11
         and {pin["path"]: pin for pin in compiled} == expected_python,
         "all actual SOURCE17 eleven complete Python inputs")
    positive, negative = source_report["positive_controls"], source_report["negative_controls"]
    need([row["control"] for row in positive] == list(S.POSITIVES)
         and [row["control"] for row in negative] == list(S.NEGATIVES)
         and len(positive) == 3 and len(negative) == 14
         and all(row["passed"] is True for row in positive+negative),
         "all actual SOURCE17 individual meaningful control records")
    need(source_report["complete_actual_HELD13_gate"]["pin"] == wanted["held_source_report"]
         and source_report["complete_actual_six_view_gate"]["pin"] == wanted["six_view_report"]
         and source_report["complete_single_binding_replay"]["edits"] == 1
         and source_report["complete_single_binding_replay"]["complete_forward"] is True
         and source_report["complete_single_binding_replay"]["complete_inverse"] is True
         and source_report["complete_single_binding_replay"]["unchanged_top_level_definitions"] == 15,
         "actual SOURCE17 preserves both real predecessor gates and the one-literal contract")
    admission = K.admit_original_view_replay(C, raw["six_view_report"])
    need(admission.identity == S.pin_identity(wanted["six_view_report"])
         and K.ADMITTED_REPLAY_REPORT == wanted["six_view_report"],
         "fresh actual admission from the complete fixed six-view report")
    gates = [
        dict(role="original-six-view-SOURCE", pin=wanted["six_view_report"],
             complete_file_fact=facts["six_view_report"], admitted_identity=admission.identity),
        dict(role="original-HELD13-SOURCE", pin=wanted["held_source_report"],
             complete_file_fact=facts["held_source_report"], validated=held_gate),
        dict(role="admitted17-SOURCE", pin=wanted["admission_source_report"],
             complete_file_fact=facts["admission_source_report"],
             complete_source_input=wanted["admission_source_input"],
             status=source_report["status"], positive=3, negative=14, total=17),
    ]
    context["observation"] = dict(module=K, module_pin=wanted["contract"],
        admission=admission, complete_actual_source_gates=gates)
    return dict(schema="heptatorch.optimizer30.admitted-observation.numeric-gate-receipt.v1",
        contract=wanted["contract"], source_controls=wanted["source_controls"],
        complete_actual_source_gates=gates,
        all_complete_inputs_bound_to_current_numeric_fixture=True,
        historical_failure_reclassified=False, source_reports_are_not_numerical_qualification=True)

def retain_native_journals(context, backend, report):
    C, inputs = context["C"], context["env"]["inputs"]
    O = context["modules"]["observer"]
    J = context["original"]("journal")
    for runtime,root in backend.runtimes:
        native=C.decode(inputs.read(root/"runtime.json"))
        state_row=C.decode(inputs.read(root/"runtime-state.json"))
        C.need(native["status"]=="CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
            and native["closed"] is True and native["broken_transport"] is False
            and native["native_exit_code"]==0 and not native["errors"]
            and native["source"]==report["source"] and native["native"]==report["native"]
            and native["original_Owner_source_unchanged"] is True,
            "complete unchanged Owner EOF/exit/transport semantics")
        saved=C.decode(inputs.read(root/"request-events-readback.json"))
        fresh=J.read_event_log(root/"request-events.jsonl",saved["identity"],require_terminal=True)
        inputs.read(root/"request-events.jsonl",saved["identity"])
        C.need(fresh==saved and fresh["complete_request_events"]==native["complete_request_events"]
            and fresh["started"]==fresh["finished"]==native["native_frames"]
            and fresh["open_ordinal"] is None,
            "all actual native request/response events have complete original terminals")
        report["complete_Owner_journals"].append(dict(
            root=str(root),runtime=native,terminal=state_row,complete_event_readback=fresh))
    C.need(len(backend.runtimes)==O.OWNER_COUNTS["optimizer"],
           "exact original population Owner count; training uses one Owner")

def native_child(args):
    out = fresh(args.output)
    report = dict(schema=CHILD_SCHEMA, status="ENTERED", population="optimizer",
        backend="native", side=args.side, actual_CPython=True,
        actual_native_executed=False, actual_Torch_executed=False,
        reference_only=False, optimizer_candidate_loaded=False,
        old_image_qualification_transferred=False, full_Optimizer_qualified=False,
        original_comparator_modified=False, address_normalization=False,
        cases=[], case_outputs=[], complete_Owner_journals=[],
        complete_cleanup=[], complete_retention_errors=[])
    context = backend = registered = copied = None
    progress = progress_module = None
    primary = None
    try:
        progress_module = module(args.repository.absolute(), PROGRESS_FIXED["journal"],
                                 "optimizer_actual_native_phase_writer")
        progress = progress_module.PhaseJournal(out/"native-progress.jsonl",
            progress_module.CASE_NAMES, execution_kind="ACTUAL_NATIVE_CHILD_PHASES")
        def accept_context(value):
            nonlocal context, C, I, env
            context = value
            C, I, env = (context[key] for key in ("C", "I", "env"))
        context = progress.call("load-context", lambda: load_context(args, False),
                                handoff=accept_context)
        C, I, env = (context[key] for key in ("C", "I", "env"))
        C.need(tuple(I["expected_case_names"]) == progress_module.CASE_NAMES
            and I["native_Owners_per_process"] == 4
            and I["roles"]["progress_journal"] == PROGRESS_FIXED["journal"]
            and I["roles"]["progress_observer"] == PROGRESS_FIXED["observer"],
            "exact source-bound diagnostic writer and unchanged30/four-Owner population")
        report["complete_fixed_input"] = context["input_fact"]
        report["source_population"] = I["expected_case_names"]
        report["actual_source_profile"] = context["spec"]["runtime_source_profile"]
        binding = context["original"]("candidate_binding")
        need(args.candidate_manifest is not None and args.candidate_sha256,
             "explicit candidate manifest required for every native child")
        def accept_candidate(value):
            nonlocal ht, registered, copied, copied_fact, imports
            ht, registered, copied, copied_fact, imports = value
        ht, registered, copied, copied_fact, imports = progress.call("candidate-import",
            lambda: binding.load_candidate(
                context, args.candidate_manifest.absolute(), args.candidate_sha256),
            handoff=accept_candidate)
        report["complete_candidate_copy"] = dict(fact=copied_fact, value=copied)
        report["complete_actual_imports"] = imports
        report["optimizer_candidate_loaded"] = True
        installed = copied["original_installation"]["value"]
        B = context["original"]("backends")
        report["native_constructor_entered"] = True
        report["actual_native_executed"] = None
        TimedBackend = progress_module.timed_backend(B.NativeBackend, progress)
        def accept_backend(value):
            nonlocal backend
            backend = value
        backend = progress.call("initial-Runtime-constructor", lambda: TimedBackend(
            ht, Path(installed["native_gate"]),
            Path(installed["dtype_runtime_directories"][0 if args.side == "a" else 1]),
            Path(installed["native_source_repository"]), args.side, out/"native", C),
            handoff=accept_backend)
        report["actual_native_executed"] = True
        report["native"] = backend.runtime._spec["native"]
        report["source"] = backend.runtime._spec["source"]
        C.need(report["source"] == context["spec"]["candidate_source"]
            and report["native"] == installed["native"],
            "the original independently admitted source and actual image")
        def persist(ordinal, name, value):
            fact = C.write(out/"cases"/(str(ordinal).zfill(2)+"-"+name+".json"), value)
            report["cases"].append(value)
            report["case_outputs"].append(fact)
            return fact
        progress_observer = context["original"]("progress_observer")
        observed = progress.call("original-population", lambda: progress_observer.observe(
            "optimizer", backend, context["modules"], persist, C, report, progress))
        report["complete_population_observation"] = observed
        C.need(report["cases"] == [row["complete_result"] for row in observed["complete_original_cases"]]
            and report["case_outputs"] == [row["complete_durable_case_receipt"]
                                          for row in observed["complete_original_cases"]]
            and len(report["cases"]) == len(report["case_outputs"]) == 30,
            "all original30 complete native cases and durable receipt mirrors")
        for case in report["cases"]:
            C.need(type(case["assertions"]) is list and case["assertions"]
                and all(row["passed"] is True for row in case["assertions"]),
                "original nonempty complete public assertions")
        for runtime, owner_root in backend.runtimes:
            C.need(runtime._spec["optimizer_sources"]["_optimizer/loading.py"] ==
                   {"bytes":I["loading_candidate"]["bytes"], "sha256":I["loading_candidate"]["sha256"]}
                and runtime._spec["native"] == installed["native"]
                and runtime._proof["Optimizer_application_qualified"] is False,
                "every actual Owner has candidate loading identity and unchanged low-level-only proof")
    except BaseException as error:
        primary = error
    finally:
        def retain(stage, action):
            nonlocal primary
            try:
                action()
            except BaseException as error:
                report["complete_retention_errors"].append(
                    dict(stage=stage, complete_error=complete_error(error)))
                if primary is None:
                    primary = error
                else:
                    primary.add_note(stage+" also failed: "+repr(error))
        if backend is not None:
            retain("original-backend-final-close",
                   lambda: progress.cleanup("backend-close", lambda: backend.close(primary)))
            for ordinal, (runtime, owner_root) in enumerate(backend.runtimes):
                dtype_native = getattr(getattr(runtime, "_dtypes", None), "_native", None)
                if dtype_native is not None and not dtype_native._closed:
                    retain("original-dtype-close-"+str(ordinal),
                           lambda: progress.cleanup("dtype-close", dtype_native.close))
                report["complete_cleanup"].append(dict(
                    owner=str(owner_root), Runtime_closed=runtime.closed,
                    original_dtype_closed=dtype_native is not None and dtype_native._closed))
            retain("complete-original-Owner-journals", lambda: progress.cleanup(
                "original-Owner-journals", lambda: retain_native_journals(context, backend, report)))
        if context is not None and copied is not None:
            def verify_copy():
                value, fact = binding.recheck_copy(context, args.candidate_manifest.absolute(),
                                                   args.candidate_sha256)
                C.need(value == copied, "entire original and candidate package unchanged after execution")
                report["complete_candidate_copy_after"] = fact
            retain("whole-candidate-package-readback",
                   lambda: progress.cleanup("candidate-copy-recheck", verify_copy))
        if registered is not None:
            def remove_modules():
                C.need(all(sys.modules.get(name) is value for name, value in registered.items()),
                       "actual imported public module objects remain identical")
                for name in reversed(tuple(registered)):
                    del sys.modules[name]
                report["isolated_candidate_modules_removed"] = True
            retain("actual-candidate-module-cleanup",
                   lambda: progress.cleanup("candidate-module-cleanup", remove_modules))
        if context is not None:
            def finish_inputs():
                report["complete_inputs_after"] = context["env"]["inputs"].recheck()
            retain("complete-input-recheck",
                   lambda: progress.cleanup("input-recheck", finish_inputs))
            report["complete_inputs"] = context["env"]["inputs"].rows
        if progress is not None:
            def finish_progress():
                value, writer_fact = progress.finish(primary is None)
                if context is not None:
                    raw, fact = context["C"].whole(progress.path)
                    context["C"].need(progress_module.identity(raw) == writer_fact["identity"]
                        and writer_fact["path"] == fact["path"]
                        and writer_fact["physical"] == fact["physical"]
                        and value == progress_module.read_progress(
                            raw, I["expected_case_names"], require_success=primary is None),
                        "whole original-physical and phase-writer readbacks agree by complete bytes")
                else:
                    raw, fact = progress_module.whole(progress.path)
                report["complete_phase_progress"] = dict(
                    fact=fact, phase_writer_fact=writer_fact, value=value)
            retain("durable-native-phase-readback", finish_progress)
            retain("durable-native-phase-descriptor-close", progress.abort)
        report["status"] = ("PASS_COMPLETE_UNIFIED_OPTIMIZER_NATIVE"
                            if primary is None else "FAIL_NATIVE_CHILD")
        report["primary_present"] = primary is not None
        if primary is not None:
            report["complete_primary"] = complete_error(primary)
        try:
            if context is not None:
                context["C"].write(out/"report.json", report)
            else:
                with (out/"report.json").open("x", encoding="utf-8") as stream:
                    json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
                    stream.write("\n")
                    stream.flush()
                    os.fsync(stream.fileno())
        except BaseException as error:
            if primary is None:
                raise
            primary.add_note("complete native child report also failed: "+repr(error))
    if primary is not None:
        raise primary
    print(report["status"], flush=True)

def execute_process(context, row, argv, directory, child_report, role):
    C, env = context["C"], context["env"]
    row.update(argv=argv, complete_original_supervisor=None, complete_streams={},
               complete_process_retention_errors=[])
    receipt = None
    primary = None
    try:
        directory.mkdir(parents=True, exist_ok=False)
        row["complete_pre_spawn_intent"] = context["adapter"].process_intent(
            env, directory, argv, 600)
        supervisor = context.get("supervisor")
        if supervisor is None:
            supervisor = context["original"]("process")
            context["supervisor"] = supervisor
        receipt = supervisor.execute(argv, directory, 600, cwd=context["root"])
        row["supervisor_call_returned"] = True
    except BaseException as error:
        primary = error
        row["supervisor_call_returned"] = False
        row["complete_supervisor_error"] = complete_error(error)
    def retain(name, action):
        nonlocal primary
        try:
            action()
        except BaseException as error:
            row["complete_process_retention_errors"].append(
                dict(stage=name, complete_error=complete_error(error)))
            if primary is None:
                primary = error
            else:
                primary.add_note(name+" also failed: "+repr(error))
    def runner():
        raw, fact = C.whole(directory/"runner.json")
        row["complete_original_supervisor_fact"] = fact
        emit_complete_json(role+"-original-runner", raw)
        row["complete_original_supervisor"] = C.decode(raw)
        env["inputs"].read(directory/"runner.json", fact["identity"])
    retain("complete-original-runner", runner)
    for channel in ("stdout", "stderr"):
        def stream(channel=channel):
            raw, fact = C.whole(directory/("runner."+channel))
            row["complete_streams"][channel] = fact
            emit_complete_json(role+"-original-"+channel, raw)
            env["inputs"].read(directory/("runner."+channel), fact["identity"])
        retain("complete-original-"+channel, stream)
    if row.get("backend") == "native":
        def phase_progress():
            path = child_report.parent/"native-progress.jsonl"
            raw, fact = C.whole(path)
            progress_module = context["original"]("progress_journal")
            value = progress_module.read_progress(raw, context["I"]["expected_case_names"])
            row["complete_phase_progress"] = dict(fact=fact, value=value)
            env["inputs"].read(path, fact["identity"])
            emit_complete_json(role+"-complete-native-phase-progress", raw)
        retain("complete-native-phase-progress", phase_progress)
    def report():
        raw, fact = C.whole(child_report)
        row["complete_child_report"] = dict(fact=fact)
        emit_complete_json(role+"-complete-child-report", raw)
        row["complete_child_report"]["value"] = C.decode(raw)
        env["inputs"].read(child_report, fact["identity"])
    retain("complete-child-report", report)
    try:
        saved = row["complete_original_supervisor"]
        C.need(primary is None and receipt == saved, "entire original supervisor receipt returned")
        C.need(saved["argv"] == argv and saved["timeout_seconds"] == 600
            and saved["started"] is True and saved["exit_code"] == 0
            and saved["stdout_EOF"] is True and saved["stderr_EOF"] is True
            and saved["forced_cleanup"] is False and not saved.get("timed_out")
            and not saved.get("execution_error") and not saved.get("error")
            and saved["cleanup_errors"] == [] and saved["running_descendants_after_cleanup"] == []
            and saved["terminated_process_groups"] == []
            and saved["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
            "original600s successful full EOF and process-tree cleanup predicates")
        for channel in ("stdout", "stderr"):
            fact = row["complete_streams"][channel]
            C.need(fact["identity"] == dict(bytes=saved[channel+"_bytes"],
                                           sha256=saved[channel+"_sha256"]),
                   "complete original stream identity")
        context["adapter"].check_process(env, directory, saved, argv, 600, context["root"])
        if row.get("backend") == "native":
            phases = row["complete_phase_progress"]["value"]
            C.need(phases["terminal_success"] is True
                and phases["actual_pid"] == saved["pid"]
                and phases["execution_kind"] == "ACTUAL_NATIVE_CHILD_PHASES"
                and phases["complete_final_state"]["completed_cases"] == 30
                and phases["complete_final_state"]["completed_owners"] == 4,
                "all timed original calls ended in this successful original worker")
        C.need(row["complete_process_retention_errors"] == [] and
               "value" in row["complete_child_report"], "all original outputs retained before validation")
    except BaseException as error:
        if primary is None:
            primary = error
        elif primary is not error:
            primary.add_note("complete process validation also failed: "+repr(error))
    if primary is not None:
        row["complete_primary"] = complete_error(primary)
    return primary

def source(args):
    out = fresh(args.output)
    report = dict(schema="heptatorch.optimizer.lazy-adam-state.actual-source-preflight.v1",
        status="ENTERED", actual_CPython=True, actual_native=False, actual_Torch=False,
        actual_HIA=False, actual_Runtime_constructed=False, actual_Tensor_operations=False,
        original_phase_controls_run_with_exact_parent_context=True,
        compiled=[], complete_retention_errors=[])
    context = None
    primary = None
    try:
        context = load_context(args, False)
        C, I, env = context["C"], context["I"], context["env"]
        report["complete_fixed_input"] = context["input_fact"]
        binding_controls = context["original"]("lazy_binding_controls")
        parent_phase = binding_controls.parent_phase_context(context)
        phase_controls = context["original"]("progress_controls")
        phase_output = fresh(out/"native-phase-source-controls")
        phase_returned = phase_controls.run(parent_phase, phase_output)
        phase_raw, phase_fact = C.whole(phase_output/"report.json")
        phase_value = C.decode(phase_raw)
        C.need(phase_value == phase_returned
            and phase_value["schema"] == "heptatorch.optimizer30.native-phase.actual-source-controls.v1"
            and phase_value["status"] == "PASS_ACTUAL_DURABLE_PHASE_SOURCE_CONTROLS_ONLY"
            and phase_value["actual_total_controls"] == 18
            and phase_value["actual_emitter_file_controls"] == 2
            and phase_value["actual_positive_controls"] == 6
            and phase_value["actual_rejection_controls"] == 12
            and phase_value["actual_marker_failure_controls"] == 2
            and phase_value["acquired_resource_handoff_before_marker_failure"] is True
            and phase_value["all_original_cleanup_callbacks_run_after_marker_failure"] is True
            and phase_value["original_callback_exception_preserved_after_marker_failure"] is True
            and phase_value["source_only"] is True
            and phase_value["actual_CPython"] is True
            and phase_value["actual_native"] is False
            and phase_value["actual_Torch"] is False
            and phase_value["actual_HIA"] is False
            and phase_value["actual_Runtime_constructed"] is False
            and phase_value["actual_Tensor_operations"] is False
            and phase_value["primary_present"] is False
            and phase_value["complete_retention_errors"] == [],
            "actual18 bounded phase source/file controls, no native inference")
        report["complete_phase_source_controls"] = dict(fact=phase_fact, value=phase_value)
        report["phase_SOURCE_controls"] = 18
        binding = context["original"]("candidate_binding")
        binding.verify_binding(context)
        binding_output = fresh(out/"lazy-adam-binding-source-controls")
        binding_returned = binding_controls.run(context, binding_output)
        binding_raw, binding_fact = C.whole(binding_output/"report.json")
        binding_value = C.decode(binding_raw)
        C.need(binding_value == binding_returned, "entire actual binding17 SOURCE return")
        binding_controls.binding_report_contract(context, binding_value)
        report["complete_lazy_binding_source_controls"] = dict(fact=binding_fact, value=binding_value)
        report["lazy_binding_SOURCE_controls"] = 17
        for pin in I["files"]:
            if pin["path"].endswith(".py"):
                path, raw = fixed(context["root"], pin)
                compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
                report["compiled"].append(pin)
        report["complete_observation_admission"] = admit_observation(context)
        controls = context["original"]("boundary_controls")
        output = fresh(out/"boundary-source-controls")
        returned = controls.run_controls(
            fixed(context["root"], I["roles"]["private_boundary"])[1],
            C.decode(fixed(context["root"], I["boundary_component"])[1]), output)
        raw, fact = C.whole(output/"report.json")
        report["complete_boundary_source_controls"] = dict(fact=fact, value=C.decode(raw))
        emit_complete_json("original32-boundary-source-controls", raw)
        C.need(C.decode(raw) == returned and
               returned["status"] == "PASS32_CONTROLLED_PROCESS_REAL_FILE_IO_SOURCE_ONLY"
            and returned["successful_cases"] == 32 and returned["retention_errors"] == [],
            "all original32 boundary controls remain unchanged")
        directory = out/"process-writer-reader-smoke"
        directory.mkdir()
        argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B", "-c", "pass"]
        context["adapter"].process_intent(env, directory, argv, 600)
        supervisor = context["original"]("process")
        context["supervisor"] = supervisor
        receipt = supervisor.execute(argv, directory, 600, cwd=context["root"])
        report["complete_smoke_process"] = receipt
        context["adapter"].check_process(env, directory, receipt, argv, 600, context["root"])
        C.need(C.decode(C.whole(directory/"runner.json")[0]) == receipt,
               "original actual intent/writer/supervisor/reader round trip")
        control = I["source_controls"]
        control_input = C.decode(read_fixed(context, control["input"]))
        C.need(control_input["program"] == control["program"]
            and len(control_input["expected_case_names"]) == 35, "exact frozen SOURCE35 input")
        argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
            str(context["root"]/control["program"]["path"]),
            "--repository", str(context["root"]),
            "--input", str(context["root"]/control["input"]["path"]),
            "--output", str(out/"optimizer-source-controls")]
        row = dict(status="ENTERED")
        report["complete_optimizer_source_process"] = row
        error = execute_process(context, row, argv, out/"optimizer-source-process",
                                out/"optimizer-source-controls/source-report.json", "optimizer-source35")
        if error is not None:
            raise error
        value = row["complete_child_report"]["value"]
        C.need(value["schema"] == "heptatorch.optimizer.typed-load.recursive-container-source-controls.v1"
            and value["status"] == "PASS_RECURSIVE_CONTAINER_SOURCE_CONTROLS"
            and value["complete_control_count"] == len(value["checks"]) == 35
            and [x["name"] for x in value["checks"]] == control_input["expected_case_names"]
            and all(x["status"] == "PASS" for x in value["checks"])
            and value["actual_CPython"] is True and value["actual_native"] is False
            and value["actual_HIA"] is False and value["actual_Torch_import"] is False
            and value["actual_Tensor_operations"] is False
            and value["complete_original_method_bodies_executed"] is True
            and value["real_Python_container_constructors"] is True
            and value["actual_threading_RLock"] is True
            and value["native_transaction_and_scalar_constructor_recording_seams"] is True
            and value["original_cases_or_comparators_modified"] is False
            and value["original_strict_case21_22_PASS_claimed"] is False
            and value["string_addresses_normalized"] is False
            and value["code_qualnames_modified"] is False
            and value["original_process_error"] is None and value["original_exit_code"] == 0,
            "complete actual35 SOURCE-only controls with unchanged finite fixture boundaries")
        row["status"] = "PASS_COMPLETE_SOURCE35"
        lazy = I["lazy_adam_binding"]
        argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
            str(context["root"]/lazy["lazy_source_program"]["path"]),
            "--repository", str(context["root"]),
            "--input", str(context["root"]/lazy["lazy_source_input"]["path"]),
            "--output", str(out/"lazy-adam-original-source-controls"),
            "--self-sha256", lazy["lazy_source_program"]["sha256"]]
        lazy_row = dict(status="ENTERED")
        report["complete_lazy_state_source_process"] = lazy_row
        error = execute_process(context, lazy_row, argv, out/"lazy-adam-original-source-process",
            out/"lazy-adam-original-source-controls/source-report.json", "lazy-adam-original-source20")
        if error is not None:
            raise error
        report["complete_lazy_state_source_contract"] = binding_controls.lazy_source_contract(
            context, lazy_row["complete_child_report"]["value"])
        lazy_row["status"] = "PASS_COMPLETE_ORIGINAL_LAZY_STATE_SOURCE20"
        report.update(status="PASS_LAZY_ADAM_ORIGINAL_SOURCE_AND_CURRENT_BINDING_ONLY",
                      optimizer_SOURCE_controls=35, boundary_SOURCE_controls=32,
                      actual_supervised_smoke_processes=1, lazy_state_SOURCE_controls=20)
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_OPTIMIZER_SOURCE_PREFLIGHT"
    finally:
        if context is not None:
            try:
                report["complete_inputs_after"] = context["env"]["inputs"].recheck()
            except BaseException as error:
                report["complete_retention_errors"].append(complete_error(error))
                if primary is None:
                    primary = error
                    report["status"] = "FAIL_OPTIMIZER_SOURCE_PREFLIGHT"
                else:
                    primary.add_note("source input recheck also failed: "+repr(error))
        if primary is not None:
            report["complete_primary"] = complete_error(primary)
        try:
            if context is not None:
                context["C"].write(out/"source-report.json", report)
                emit_complete_json("optimizer-source-preflight", context["C"].encode(report))
            else:
                with (out/"source-report.json").open("x", encoding="utf-8") as stream:
                    json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
                    stream.write("\n")
                    stream.flush()
                    os.fsync(stream.fileno())
        except BaseException as error:
            if primary is None:
                raise
            primary.add_note("complete SOURCE report also failed: "+repr(error))
    if primary is not None:
        raise primary
    print(report["status"], flush=True)

def read_fixed(context, pin):
    path, raw = fixed(context["root"], pin)
    context["env"]["inputs"].read(path, pin)
    return raw

def validate_native_child(context, row, value, child_out):
    C, I, env = context["C"], context["I"], context["env"]
    C.need(value["complete_phase_progress"]["fact"] == row["complete_phase_progress"]["fact"]
        and value["complete_phase_progress"]["value"] == row["complete_phase_progress"]["value"]
        and value["complete_phase_progress"]["value"]["terminal_success"] is True,
        "complete child phase bytes and original physical fact survive process exit")
    C.need(value["schema"] == CHILD_SCHEMA and value["side"] == row["side"]
        and value["population"] == "optimizer" and value["backend"] == "native"
        and value["actual_CPython"] is True and value["actual_native_executed"] is True
        and value["actual_Torch_executed"] is False and value["optimizer_candidate_loaded"] is True
        and value["primary_present"] is False and value["full_Optimizer_qualified"] is False
        and value["original_comparator_modified"] is False and value["address_normalization"] is False
        and value["complete_retention_errors"] == [] and value["isolated_candidate_modules_removed"] is True,
        "actual isolated candidate native process and exact scope")
    copied = value["complete_candidate_copy"]["value"]
    installed = copied["original_installation"]["value"]
    C.need(value["complete_candidate_copy"] == context["candidate_copy"]
        and value["complete_candidate_copy_after"] == context["candidate_copy"]["fact"],
        "both native children execute the same exact complete isolated copy")
    readers = context.get("native_readers")
    if readers is None:
        readers = {name:context["original"](name) for name in ("readback", "journal", "wire")}
        context["native_readers"] = readers
    actual, readback = readers["readback"].read_worker(
        C, env["inputs"], context["spec"], child_out, readers["journal"], readers["wire"],
        context["modules"], installed["native"], context["spec"]["candidate_source"],
        "optimizer", row["side"])
    C.need(C.encode(actual) == C.encode(value)
        and readback["cases"] == 30 and readback["actual_Original_Owners"] == 4
        and readback["old_image_qualification_transferred"] is False,
        "entire unchanged original optimizer native wire and semantic readback")
    row["complete_original_native_readback"] = readback
    C.need(len(value["complete_cleanup"]) == 4
        and all(item["Runtime_closed"] is True and item["original_dtype_closed"] is True
                for item in value["complete_cleanup"]),
        "every original Tensor Runtime and qualified dtype Owner has actually closed")
    context["adapter"].recorded_inputs(env, value["complete_inputs_after"])
    C.need(value["complete_inputs_after"] == value["complete_inputs"],
           "all complete native child inputs remain unchanged")

def compare_original_pair(context, report, out, label, left, right):
    C, I = context["C"], context["I"]
    Q, reader = context["modules"]["optimizer_cases"], context["original"]("readback")
    observation = context["observation"]
    K, admission = observation["module"], observation["admission"]
    row = dict(label=label, population="optimizer", cases=30,
               raw_views_address_normalization=False, generic_address_normalization=False,
               complete_comparisons=[],
               versioned_observation_contract=observation["module_pin"],
               complete_actual_source_gates=observation["complete_actual_source_gates"],
               complete_versioned_observation_receipt={},
               versioned_strict_comparison=dict(entered=False, returned=False))
    report["complete_comparison_pairs"].append(row)
    for ordinal, (a, b) in enumerate(zip(left["cases"], right["cases"])):
        av, bv = Q.comparison_view(a), Q.comparison_view(b)
        exact = C.encode(av) == C.encode(bv)
        delta = differences(C, av, bv)
        C.need(exact is (not delta), "diagnostic differences agree with unchanged original encoding")
        row["complete_comparisons"].append(dict(ordinal=ordinal, case=a["id"], exact=exact,
            complete_left_original_view=av, complete_right_original_view=bv,
            complete_differences=delta))
    C.need(len(row["complete_comparisons"]) == 30
        and [r["case"] for r in row["complete_comparisons"]] == I["expected_case_names"],
        "all thirty exact original comparison views retained before the comparator")
    view_path = out/"comparisons"/(label+"-complete-views.json")
    fact = C.write(view_path, dict(schema="heptatorch.optimizer.typed-load.complete-comparison-views.v1",
        label=label, original_projection=I["roles"]["optimizer_cases"],
        address_normalization=False, complete_comparisons=row["complete_comparisons"]))
    row["complete_comparison_views_fact"] = fact
    emit_complete_json(label+"-complete-original-comparison-views", C.whole(view_path)[0])
    strict = row["versioned_strict_comparison"]
    retention = row["complete_versioned_observation_receipt"]
    strict["entered"] = True
    primary = None
    try:
        complete = K.compare_population_versioned(
            C, reader, left, right, context["modules"], admission, retention)
    except BaseException as error:
        primary = error
        strict.update(status="FAIL_VERSIONED_ORIGINAL30_OPTIMIZER_COMPARISON",
                      complete_comparison_error=complete_error(error))
        cursor = error.__traceback__
        frames = []
        while cursor is not None:
            if cursor.tb_frame.f_code is reader.compare_population.__code__:
                local = cursor.tb_frame.f_locals
                frames.append(dict(function="compare_population",
                    filename=cursor.tb_frame.f_code.co_filename, line=cursor.tb_lineno,
                    expected=copy.deepcopy(local.get("expected")),
                    complete_original_partial_return=copy.deepcopy(local.get("complete")),
                    complete_current_left_case=copy.deepcopy(local.get("a")),
                    complete_current_right_case=copy.deepcopy(local.get("b")),
                    complete_current_left_view=copy.deepcopy(local.get("left")),
                    complete_current_right_view=copy.deepcopy(local.get("right"))))
            cursor = cursor.tb_next
        strict["complete_original_comparison_frames"] = frames
    else:
        strict.update(returned=True, complete_original_return=complete,
                      status="PASS_VERSIONED_ORIGINAL30_OPTIMIZER_COMPARISON")
        try:
            C.need(len(complete) == 30
                   and [item["case"] for item in complete] == I["expected_case_names"]
                   and all(item["exact"] is True for item in complete)
                   and all(item["exact"] is True for item in row["complete_comparisons"]
                           if item["case"] not in K.CASES)
                   and retention["status"] == "PASS_VERSIONED_COMPLETE_ORIGINAL30_COMPARISON"
                   and retention["complete_original_cases_unchanged"] is True
                   and retention["complete_retention_errors"] == [],
                   "all original30 strict encoded comparisons and untouched other28 raw views")
            receipts = retention["complete_projection_receipts"]
            C.need(len(receipts) == 4 and [item["case"] for item in receipts] ==
                   [K.CASES[0], K.CASES[0], K.CASES[1], K.CASES[1]],
                   "exact four whole source-owned observation receipts")
            strict["complete_four_original_view_inverses"] = []
            for ordinal, receipt in enumerate(receipts):
                index = I["expected_case_names"].index(receipt["case"])
                side = "left" if ordinal % 2 == 0 else "right"
                original_view = row["complete_comparisons"][index][
                    "complete_"+side+"_original_view"]
                projected = complete[index]["complete_compared_view"]
                restored = K._restore(C, projected, receipt)
                C.need(C.encode(restored) == C.encode(original_view),
                       "complete raw original view recovered from actual compared view")
                strict["complete_four_original_view_inverses"].append(dict(
                    case=receipt["case"], side=side, exact=True,
                    complete_original_view_identity=K._identity(C.encode(original_view)),
                    complete_restored_view_identity=K._identity(C.encode(restored))))
        except BaseException as error:
            primary = error
            row["complete_postcomparison_validation_error"] = complete_error(error)
    finally:
        for suffix, value, fact_key, output_role in (
                ("versioned-observation-receipt", retention, "complete_versioned_receipt_fact",
                 "complete-versioned-observation-receipt"),
                ("versioned-strict-result", strict, "versioned_strict_comparator_fact",
                 "complete-versioned-original-comparator-result")):
            try:
                path = out/"comparisons"/(label+"-"+suffix+".json")
                saved_fact = C.write(path, value)
                row[fact_key] = saved_fact
                emit_complete_json(label+"-"+output_role, C.whole(path)[0])
            except BaseException as error:
                report["complete_retention_errors"].append(dict(
                    stage=label+"-"+suffix+"-retention", complete_error=complete_error(error)))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("complete versioned result retention also failed: "+repr(error))
                    strict["complete_primary_error_after_retention"] = complete_error(primary)
    return primary

def reference_child(args):
    out = fresh(args.output)
    report = dict(schema=CHILD_SCHEMA, status="ENTERED",
        population="optimizer", backend="reference", side=args.side,
        actual_CPython=True, actual_Torch_executed=False, actual_native_executed=False,
        reference_only=True, full_Optimizer_qualified=False,
        native_qualification_granted=False, optimizer_candidate_loaded=False,
        original_comparator_modified=False, address_normalization=False,
        cases=[], case_outputs=[], complete_Owner_journals=[],
        complete_cleanup=[], complete_retention_errors=[])
    context = backend = state = None
    primary = None
    try:
        context = load_context(args, True)
        C, I, env = (context[key] for key in ("C", "I", "env"))
        report["complete_fixed_input"] = context["input_fact"]
        report["complete_fixed_sources"] = I["files"]
        report["original_contract"] = I["roles"]["original_contract"]
        report["source_population"] = I["expected_case_names"]
        B = context["original"]("backends")
        state = context["private"].begin(env, out, Path(__file__).resolve(strict=True))
        torch, provenance = state["torch"], state["provenance"]
        report["actual_Torch_executed"] = True
        report["complete_private_binding"] = copy.deepcopy(state["binding"])
        report["oracle_provenance"] = copy.deepcopy(provenance)
        report["actual_process"] = copy.deepcopy(state["binding"]["actual_process"])
        C.need(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
            and all(type(x) is bool and x for x in provenance["checks"].values())
            and str(torch.__version__) == "2.15.0+cpu"
            and torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
            and torch.backends.cpu.get_cpu_capability() == torch._C._get_cpu_capability() == "AVX2"
            and torch.get_num_threads() == 1,
            "original11 provenance requirements and fixed CPU dispatch")
        reference_sources = []
        report["complete_original_Torch_optimizer_sources"] = reference_sources
        torch_root = Path(torch.__file__).resolve(strict=True).parent
        for pin in I["pinned_Torch_source_files"]:
            name = pin["path"]
            C.need(name.startswith("torch/optim/") and name.endswith(".py"),
                   "exact original optimizer module path")
            actual_module = importlib.import_module(name[:-3].replace("/", "."))
            actual_path = Path(actual_module.__file__).resolve(strict=True)
            expected_path = torch_root/name.removeprefix("torch/")
            C.need(actual_path == expected_path, "actual original optimizer source origin")
            actual_raw = env["inputs"].read(actual_path, pin)
            C.need(identity(actual_raw) ==
                   {key:pin[key] for key in ("blob_sha", "bytes", "sha256")},
                   "complete actual four-source identity including Git bytes")
            reference_sources.append(dict(source_tag=I["pinned_Torch_source_tag"],
                original_repository="pytorch/pytorch", original_path=name,
                actual_path=str(actual_path), whole_identity=C.identity(actual_raw),
                complete_source_utf8=actual_raw.decode("utf-8")))
        backend = B.TorchBackend(torch)
        def persist(ordinal, name, value):
            fact = C.write(out/"cases"/(str(ordinal).zfill(2)+"-"+name+".json"), value)
            report["cases"].append(value)
            report["case_outputs"].append(fact)
            return fact
        observed = context["modules"]["observer"].observe(
            "optimizer", backend, context["modules"], persist, C, report)
        report["complete_population_observation"] = observed
        C.need(report["cases"] == [row["complete_result"] for row in observed["complete_original_cases"]]
            and report["case_outputs"] ==
                [row["complete_durable_case_receipt"] for row in observed["complete_original_cases"]]
            and len(report["cases"]) == len(report["case_outputs"]) == 30,
            "all complete original optimizer30 case and receipt mirrors")
        for value in report["cases"]:
            C.need(type(value["assertions"]) is list and value["assertions"]
                and all(row["passed"] is True for row in value["assertions"]),
                "original nonempty complete public assertions")
        backend.close()
        report["complete_cleanup"].append(dict(stage="original-backend-close-after-population",
                                                returned=True))
    except BaseException as error:
        primary = error
    finally:
        if backend is not None:
            try:
                backend.close(primary)
                report["complete_cleanup"].append(dict(stage="original-backend-final-close",
                                                        returned=True))
            except BaseException as error:
                report["complete_cleanup"].append(dict(stage="original-backend-final-close",
                    returned=False, complete_error=complete_error(error)))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("original backend finalization also failed: " + repr(error))
        if state is not None:
            try:
                context["private"].finish(state)
                report["complete_private_finish"] = dict(
                    actual_process_unchanged=True, original_wheel_finish_returned=True)
            except BaseException as error:
                report["complete_private_finish"] = dict(
                    returned=False, complete_error=complete_error(error))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("original private reference finalization also failed: " + repr(error))
        if context is not None:
            try:
                report["complete_inputs_after"] = context["env"]["inputs"].recheck()
            except BaseException as error:
                report["complete_retention_errors"].append(dict(
                    stage="complete-input-recheck", complete_error=complete_error(error)))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("complete source input recheck also failed: " + repr(error))
            report["complete_inputs"] = context["env"]["inputs"].rows
        report["status"] = ("PASS_COMPLETE_UNIFIED_OPTIMIZER_FIXED_REFERENCE"
                            if primary is None else "FAIL_REFERENCE_CHILD")
        report["primary_present"] = primary is not None
        if primary is not None:
            report["complete_primary"] = complete_error(primary)
        try:
            if context is not None:
                context["C"].write(out/"report.json", report)
            else:
                with (out/"report.json").open("x", encoding="utf-8") as stream:
                    json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
                    stream.write("\n")
                    stream.flush()
                    os.fsync(stream.fileno())
        except BaseException as error:
            if primary is None:
                raise
            primary.add_note("complete child report also failed: " + repr(error))
    if primary is not None:
        raise primary
    print(report["status"], flush=True)

def differences(C, left, right, path=()):
    """Every differing original comparison leaf; no value or address normalization."""
    if C.encode(left) == C.encode(right):
        return []
    if type(left) is not type(right):
        return [dict(path=list(path), kind="type", left=left, right=right,
                     left_type=type(left).__name__, right_type=type(right).__name__)]
    if isinstance(left, dict):
        result = []
        for key in sorted(set(left) | set(right)):
            if key not in left or key not in right:
                result.append(dict(path=list(path)+( [key] ),
                    kind="missing-field", left_present=key in left,
                    right_present=key in right,
                    left=left.get(key), right=right.get(key)))
            else:
                result.extend(differences(C, left[key], right[key], path+(key,)))
        return result
    if isinstance(left, list):
        result = []
        if len(left) != len(right):
            result.append(dict(path=list(path), kind="length",
                               left=len(left), right=len(right)))
        for index, (a, b) in enumerate(zip(left, right)):
            result.extend(differences(C, a, b, path+(index,)))
        if len(left) != len(right):
            result.append(dict(path=list(path), kind="unpaired-tail",
                               left=left[min(len(left),len(right)):],
                               right=right[min(len(left),len(right)):]))
        return result
    return [dict(path=list(path), kind="value", left=left, right=right)]

def validate_child(context, row, value, process_dir, child_out, argv):
    C, I, env = (context[key] for key in ("C", "I", "env"))
    C.need(value["schema"] == CHILD_SCHEMA and value["side"] == row["side"]
        and value["population"] == "optimizer" and value["backend"] == "reference"
        and value["status"] == "PASS_COMPLETE_UNIFIED_OPTIMIZER_FIXED_REFERENCE"
        and value["actual_CPython"] is True and value["actual_Torch_executed"] is True
        and value["actual_native_executed"] is False
        and value["reference_only"] is True and value["primary_present"] is False
        and value["full_Optimizer_qualified"] is False
        and value["native_qualification_granted"] is False
        and value["optimizer_candidate_loaded"] is False
        and value["original_comparator_modified"] is False
        and value["address_normalization"] is False
        and value["complete_retention_errors"] == [],
        "complete actual fixed-Torch-only child and preserved scope")
    expected = context["modules"]["observer"].names("optimizer", context["modules"])
    C.need(value["source_population"] == expected == I["expected_case_names"]
        and [case["id"] for case in value["cases"]] == expected
        and len(value["cases"]) == len(value["case_outputs"]) == 30,
        "both original names guard and complete original case population")
    complete = value["complete_population_observation"]
    progress = value["complete_population_progress"]
    C.need(complete["population"] == "optimizer" and complete["cases"] == 30
        and complete["actual_native"] is False and complete["actual_Torch"] is True
        and complete["full_training_qualified"] is False
        and complete["complete_original_cases"] == progress
        and len(progress) == 30
        and value["cases"] == [entry["complete_result"] for entry in progress]
        and value["case_outputs"] == [entry["complete_durable_case_receipt"] for entry in progress],
        "entire original population/progress/result/receipt mirrors")
    case_reads = []
    row["complete_case_readbacks"] = case_reads
    for ordinal, (name, case, fact, entry) in enumerate(
            zip(expected, value["cases"], value["case_outputs"], progress)):
        path = child_out/"cases"/(str(ordinal).zfill(2)+"-"+name+".json")
        raw, actual_fact = C.whole(path, fact["identity"])
        case_reads.append(dict(ordinal=ordinal, id=name, original_fact=fact,
                               actual_fact=actual_fact))
        C.need(fact == actual_fact and C.decode(raw) == case
            and C.encode(case) == raw and fact["path"] == str(path)
            and entry["ordinal"] == ordinal and entry["id"] == name
            and entry["status"] == "COMPLETE_CASE_SAVED"
            and case["status"] == "PASS_FINITE_ACTUAL_MODULE_OPTIMIZER_SCENARIO"
            and case["backend"] == "pinned-Torch"
            and type(case["assertions"]) is list and case["assertions"]
            and all(assertion["passed"] is True for assertion in case["assertions"]),
            "entire unchanged physical original case and nonempty assertions")
        env["inputs"].read(path, fact["identity"])
    reference_sources = value["complete_original_Torch_optimizer_sources"]
    C.need(len(reference_sources) == len(I["pinned_Torch_source_files"]) == 4,
           "all original optimizer source bodies retained")
    for pin, observed in zip(I["pinned_Torch_source_files"], reference_sources):
        raw = observed["complete_source_utf8"].encode("utf-8")
        C.need(observed["original_path"] == pin["path"]
            and observed["original_repository"] == "pytorch/pytorch"
            and observed["source_tag"] == I["pinned_Torch_source_tag"]
            and identity(raw) == {key:pin[key] for key in ("blob_sha","bytes","sha256")}
            and observed["whole_identity"] == C.identity(raw),
            "complete original four-source installed Torch equality")
        C.need(env["inputs"].read(observed["actual_path"], pin) == raw,
               "actual imported optimizer modules remain unchanged")
    context["adapter"].recorded_inputs(env, value["complete_inputs_after"])
    C.need(value["complete_inputs_after"] == value["complete_inputs"],
           "the original child recorded complete physical inputs after finalization")
    custody = context["private"].read(
        env, child_out, process_dir, row["complete_original_supervisor"], argv, 600)
    row["complete_private_custody_readback"] = custody
    C.need(custody["status"] == "PASS"
        and custody["original_eleven_checks_unchanged"] is True
        and custody["actual_process"] == value["actual_process"]
        and value["complete_private_binding"]["actual_process"] == value["actual_process"]
        and value["complete_private_finish"] == dict(
            actual_process_unchanged=True, original_wheel_finish_returned=True),
        "entire original private reference readback and final process equality")

def collect(args):
    out = fresh(args.output)
    report = dict(schema=REPORT_SCHEMA, status="ENTERED",
        population="optimizer", population_count=30, actual_CPython=True,
        actual_native=False, actual_Torch=False, full_Optimizer_qualified=False,
        candidate_installation_admitted=False, canonical_installation_modified=False,
        original_comparator_modified=False, generic_address_normalization=False,
        versioned_observation_contract_requested=True,
        original_names_guard_modified=False, original_scenarios_modified=False,
        expected_reference_processes=1, expected_native_processes=2,
        actual_completed_reference_processes=0, actual_completed_native_processes=0,
        complete_observations=[], complete_comparison_pairs=[], complete_retention_errors=[])
    context = None
    primary = None
    failures = []
    try:
        context = load_context(args, False)
        C, I, env = context["C"], context["I"], context["env"]
        root = context["root"]
        source_raw, source_fact = C.whole(args.source_report.absolute())
        source = C.decode(source_raw)
        report["complete_source_preflight"] = dict(fact=source_fact, value=source)
        C.need(source["schema"] == "heptatorch.optimizer.lazy-adam-state.actual-source-preflight.v1"
            and source["status"] == "PASS_LAZY_ADAM_ORIGINAL_SOURCE_AND_CURRENT_BINDING_ONLY"
            and source["optimizer_SOURCE_controls"] == 35 and source["boundary_SOURCE_controls"] == 32
            and source["actual_supervised_smoke_processes"] == 1
            and source["actual_CPython"] is True and source["actual_native"] is False
            and source["actual_Torch"] is False and source["complete_retention_errors"] == []
            and source["complete_fixed_input"] == context["input_fact"],
            "complete actual SOURCE preflight precedes this separate native experiment")
        phase_source = source["complete_phase_source_controls"]
        phase_raw, phase_fact = C.whole(phase_source["fact"]["path"])
        phase_value = C.decode(phase_raw)
        C.need(phase_fact == phase_source["fact"] and phase_value == phase_source["value"]
            and source["phase_SOURCE_controls"] == 18
            and phase_value["schema"] == "heptatorch.optimizer30.native-phase.actual-source-controls.v1"
            and phase_value["status"] == "PASS_ACTUAL_DURABLE_PHASE_SOURCE_CONTROLS_ONLY"
            and phase_value["actual_total_controls"] == 18
            and phase_value["actual_emitter_file_controls"] == 2
            and phase_value["actual_positive_controls"] == 6
            and phase_value["actual_rejection_controls"] == 12
            and phase_value["actual_marker_failure_controls"] == 2
            and phase_value["acquired_resource_handoff_before_marker_failure"] is True
            and phase_value["all_original_cleanup_callbacks_run_after_marker_failure"] is True
            and phase_value["original_callback_exception_preserved_after_marker_failure"] is True
            and phase_value["source_only"] is True
            and phase_value["actual_native"] is False
            and phase_value["actual_Torch"] is False
            and phase_value["actual_HIA"] is False
            and phase_value["actual_Runtime_constructed"] is False
            and phase_value["primary_present"] is False
            and phase_value["complete_retention_errors"] == [],
            "whole actual current phase SOURCE precedes unchanged original numeric collection")
        env["inputs"].read(phase_source["fact"]["path"], phase_fact["identity"])
        context["adapter"].recorded_inputs(env, source["complete_inputs_after"])
        env["inputs"].read(args.source_report.absolute(), source_fact["identity"])
        report["complete_observation_admission"] = admit_observation(context)
        C.need(source["complete_observation_admission"] == report["complete_observation_admission"],
               "current SOURCE and collection share all exact actual observation gate facts")
        lazy_controls = context["original"]("lazy_binding_controls")
        report["complete_current_lazy_state_SOURCE_admission"] = lazy_controls.readback_source_gates(
            context, source)
        binding = context["original"]("candidate_binding")
        copied, copied_fact = binding.stage_candidate(context, args.installation.absolute(), out)
        context["candidate_copy"] = report["complete_candidate_copy"] = dict(fact=copied_fact, value=copied)
        interpreter = args.python.absolute()
        C.need(interpreter.resolve(strict=True) == interpreter and interpreter.is_file()
            and not interpreter.is_symlink(), "actual private copied reference interpreter")
        native_python = Path(sys.executable).resolve(strict=True)
        C.need(native_python != interpreter, "separate original system and private reference interpreter paths")
        for label, path in (("reference", interpreter), ("native", native_python)):
            unused, fact = C.whole(path)
            report[label+"_interpreter"] = fact
            env["inputs"].read(path, fact["identity"])
        report["complete_fixed_input"] = context["input_fact"]
        report["complete_fixed_sources"] = I["files"]
        report["expected_case_names"] = I["expected_case_names"]
        report["original_comparator"] = I["roles"]["readback"]
        script = Path(__file__).resolve(strict=True)
        observed = {}
        jobs = [("reference", "a", interpreter), ("native", "a", native_python),
                ("native", "b", native_python)]
        for backend, side, executable in jobs:
            label = "reference" if backend == "reference" else "native-"+side
            process_dir, child_out = out/"processes"/label, out/"children"/label
            flags = ["-I", "-B"] if backend == "reference" else ["-I", "-S", "-B"]
            argv = [str(executable), *flags, str(script), "child",
                "--repository", str(root), "--input", str(args.input.absolute()),
                "--input-sha256", args.input_sha256, "--backend", backend,
                "--side", side, "--output", str(child_out)]
            if backend == "native":
                argv.extend(["--candidate-manifest", copied_fact["path"],
                             "--candidate-sha256", copied_fact["identity"]["sha256"]])
            row = dict(label=label, backend=backend, side=side, status="ENTERED")
            report["complete_observations"].append(row)
            error = execute_process(context, row, argv, process_dir, child_out/"report.json", label)
            child_value = row.get("complete_child_report", {}).get("value")
            if isinstance(child_value, dict):
                report["execution_flags_from_complete_child_reports"] = True
                if child_value.get("actual_native_executed") is True:
                    report["actual_native"] = True
                elif child_value.get("actual_native_executed") is None and not report["actual_native"]:
                    report["actual_native"] = None
                if child_value.get("actual_Torch_executed") is True:
                    report["actual_Torch"] = True
            try:
                if error is not None:
                    raise error
                value = row["complete_child_report"]["value"]
                if backend == "reference":
                    validate_child(context, row, value, process_dir, child_out, argv)
                    report["actual_completed_reference_processes"] += 1
                    report["actual_Torch"] = True
                else:
                    validate_native_child(context, row, value, child_out)
                    report["actual_completed_native_processes"] += 1
                    report["actual_native"] = True
                observed[label] = value
                row["status"] = "PASS_COMPLETE_ORIGINAL_OPTIMIZER30_"+backend.upper()
            except BaseException as caught:
                row["status"] = "FAIL_ORIGINAL_PROCESS_OR_READBACK"
                row["complete_primary"] = complete_error(caught)
                failures.append(caught)
            finally:
                try:
                    row["immutable_readback_fact"] = C.write(
                        out/"readbacks"/(label+".json"), copy.deepcopy(row))
                except BaseException as caught:
                    row["readback_storage_error"] = complete_error(caught)
                    failures.append(caught)
        if failures:
            for extra in failures[1:]:
                failures[0].add_note("additional actual optimizer process failure: "+repr(extra))
            raise failures[0]
        C.need(report["actual_completed_native_processes"] == 2
            and report["actual_completed_reference_processes"] == 1
            and len({row["complete_original_supervisor"]["pid"]
                     for row in report["complete_observations"]}) == 3,
            "three distinct fresh successful original optimizer30 workers")
        for label, left, right in (
                ("native-a-to-reference", "native-a", "reference"),
                ("native-b-to-reference", "native-b", "reference"),
                ("native-a-to-native-b", "native-a", "native-b")):
            try:
                error = compare_original_pair(context, report, out, label, observed[left], observed[right])
                if error is not None:
                    failures.append(error)
            except BaseException as error:
                failures.append(error)
        if failures:
            for extra in failures[1:]:
                failures[0].add_note("additional versioned original30 comparison failure: "+repr(extra))
            raise failures[0]
        C.need(len(report["complete_comparison_pairs"]) == 3
            and all(row["versioned_strict_comparison"]["returned"] is True
                    and row["versioned_strict_comparison"]["status"] ==
                        "PASS_VERSIONED_ORIGINAL30_OPTIMIZER_COMPARISON"
                    and len(row["versioned_strict_comparison"]["complete_original_return"]) == 30
                    and len(row["versioned_strict_comparison"]["complete_four_original_view_inverses"]) == 4
                    and all(item["exact"] is True for item in
                            row["versioned_strict_comparison"]["complete_four_original_view_inverses"])
                    and row["complete_versioned_observation_receipt"]["complete_original_cases_unchanged"] is True
                    and row["complete_versioned_observation_receipt"]["complete_retention_errors"] == []
                    for row in report["complete_comparison_pairs"]),
            "all90 strict versioned original30 comparisons and all12 whole raw-view inverses")
        report["complete_versioned_original30_comparisons"] = 90
        report["complete_original_raw_view_inverses"] = 12
        report["actual_original_Tensor_Owners"] = 8
        report["status"] = "PASS_FINITE_VERSIONED_CANDIDATE_OPTIMIZER30_TWO_COLD_AND_FIXED_TORCH_ONLY"
    except BaseException as error:
        primary = error
        original_failed = any(row["versioned_strict_comparison"].get("status") ==
                              "FAIL_VERSIONED_ORIGINAL30_OPTIMIZER_COMPARISON"
                              for row in report["complete_comparison_pairs"])
        report["status"] = ("FAIL_VERSIONED_ORIGINAL30_OPTIMIZER_COMPARISON" if original_failed else
            "FAIL_OPTIMIZER_COLLECTION_OR_RETENTION")
    finally:
        if context is not None:
            try:
                report["complete_inputs_after"] = context["env"]["inputs"].recheck()
            except BaseException as error:
                report["complete_retention_errors"].append(dict(
                    stage="complete-input-recheck", complete_error=complete_error(error)))
                if primary is None:
                    primary = error
                    report["status"] = "FAIL_COMPLETE_OPTIMIZER_RETENTION"
                else:
                    primary.add_note("complete final input recheck also failed: "+repr(error))
            report["complete_actual_input_reads"] = context["env"]["inputs"].rows
        report["primary_present"] = primary is not None
        if primary is not None:
            report["complete_primary"] = complete_error(primary)
        try:
            if context is None:
                with (out/"report.json").open("x", encoding="utf-8") as stream:
                    json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
                    stream.write("\n")
                    stream.flush()
                    os.fsync(stream.fileno())
            else:
                C = context["C"]
                C.write(out/"report.json", report)
                emit_complete_json("optimizer-collector-complete-report", C.whole(out/"report.json")[0])
                files = {}
                for path in sorted(out.rglob("*")):
                    info = path.lstat()
                    C.need(not path.is_symlink()
                        and (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)),
                        "complete canonical regular candidate output population")
                    if path.is_file():
                        files[path.relative_to(out).as_posix()] = C.whole(path)[1]
                C.write(out/"custody.json", dict(
                    schema="heptatorch.optimizer.typed-load.actual-output-custody.v1",
                    complete_files=files, files=len(files),
                    bytes=sum(value["identity"]["bytes"] for value in files.values()),
                    self_exclusions=["custody.json"]))
                emit_complete_json("complete-candidate-output-custody", C.whole(out/"custody.json")[0])
        except BaseException as error:
            if primary is None:
                raise
            primary.add_note("complete optimizer output custody also failed: "+repr(error))
    if primary is not None:
        raise primary
    print(report["status"], flush=True)

def main():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
        and sys.flags.isolated and sys.flags.dont_write_bytecode
        and __debug__ and not sys.flags.optimize,
        "actual isolated unoptimized CPython3.12 with assertions")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("source", "collect", "child"):
        command = commands.add_parser(name, allow_abbrev=False)
        for option in ("repository", "input", "output"):
            command.add_argument("--"+option, type=Path, required=True)
        command.add_argument("--input-sha256", required=True)
        if name == "collect":
            for option in ("python", "installation", "source-report"):
                command.add_argument("--"+option, type=Path, required=True)
        elif name == "child":
            command.add_argument("--backend", choices=("native", "reference"), required=True)
            command.add_argument("--side", choices=("a", "b"), required=True)
            command.add_argument("--candidate-manifest", type=Path)
            command.add_argument("--candidate-sha256")
    args = parser.parse_args()
    if args.command in ("source", "collect"):
        need(sys.flags.no_site and "torch" not in sys.modules
             and "heptatorch" not in sys.modules, "supervisor has no Tensor engine")
        (source if args.command == "source" else collect)(args)
        need("torch" not in sys.modules and "heptatorch" not in sys.modules,
             "all Tensor execution remains in the actual fresh children")
    elif args.backend == "native":
        need(sys.flags.no_site, "original native child retains -I -S -B")
        native_child(args)
    else:
        need(not sys.flags.no_site, "original private Torch child retains -I -B")
        reference_child(args)

if __name__ == "__main__":
    main()
