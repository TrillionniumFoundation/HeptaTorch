#!/usr/bin/env python3
"""Two fresh native Version/seed/alias observations using the exact main candidate admission."""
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

PREFIX = "continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/native-qualification-v1"
INPUT_SCHEMA = "heptatorch.permute-version.owned-leaf-native-input.v1"
CHILD_SCHEMA = "heptatorch.permute-version.seed-alias-native-child.v1"
REPORT_SCHEMA = "heptatorch.permute-version.seed-alias-native-collection.v1"

def need(value, message):
    if not value:
        raise ValueError("native seed-alias pressure: " + message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

def emit_complete_json(role,raw):
    """Transport every original JSON byte in bounded console rows."""
    full=identity(raw)
    count=(len(raw)+32767)//32768
    print(json.dumps(dict(schema="heptatorch.native-pressure16.complete-json-console-manifest.v1",
        role=role,complete_identity=full,part_count=count),sort_keys=True),flush=True)
    for ordinal,offset in enumerate(range(0,len(raw),32768)):
        part=raw[offset:offset+32768]
        print(json.dumps(dict(schema="heptatorch.native-pressure16.complete-json-console-part.v1",
            role=role,complete_identity=full,ordinal=ordinal,part_count=count,
            offset_bytes=offset,bytes=len(part),sha256=hashlib.sha256(part).hexdigest(),
            complete_base64=base64.b64encode(part).decode("ascii")),sort_keys=True),flush=True)
    print(json.dumps(dict(schema="heptatorch.native-pressure16.complete-json-console-end.v1",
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


def load_context(args, label):
    root = args.repository.absolute()
    need(root.resolve(strict=True) == root and Path.cwd().resolve(strict=True) == root
         and root == Path(__file__).resolve(strict=True).parents[4],
         "actual canonical repository and fixed native driver")
    path = args.input.absolute()
    need(path == root / PREFIX / "complete-inputs.json", "fixed separate16 input path")
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "whole explicit pressure input")
    pin = dict(path=path.relative_to(root).as_posix(), **identity(raw))
    fixed(root, pin)
    I = json.loads(raw)
    need(I["schema"] == INPUT_SCHEMA and I["status"] == "PENDING_ACTUAL_NATIVE_AND_REFERENCE"
         and I["case_count"] == 16 and I["native_processes"] == 2
         and I["original_54_cases_and_comparator_modified"] is False
         and I["numerical_snapshot_prediction_used_as_verdict"] is False
         and I["per_child_timeout_seconds"] == 600,
         "independent complete16 population without predicted outcomes")
    files = {p["path"]:p for p in I["files"]}
    need(len(files) == len(I["files"]), "complete unique native pressure source population")
    for p in I["files"]:
        fixed(root, p)
    for role, p in I["roles"].items():
        need(files[p["path"]] == p, "each whole role is in the fixed input " + role)
    need(root / I["roles"]["driver"]["path"] == Path(__file__).resolve(strict=True),
         "executing the exact pressure driver")
    D = module(root, I["roles"]["main_driver"], "pressure16_original_candidate_entry")
    need(args.fixture_sha256 == I["roles"]["main_fixture"]["sha256"],
         "same whole main candidate fixture")
    J, fixture = D.load_fixture(root, args)
    need(fixture == I["roles"]["main_fixture"]
         and J["programs"]["driver"] == I["roles"]["main_driver"]
         and J["source_construction"] == I["roles"]["source_construction"]
         and J["paired_cases"] == 27 and J["full_comparisons_planned"] == 54,
         "unchanged original54 entry and exact composed HIA source lineage")
    C, adapter, env, helper = D.boundary_environment(root, J, fixture, label, False)
    for p in [pin, *I["files"]]:
        env["inputs"].bind(root/p["path"], dict(bytes=p["bytes"], sha256=p["sha256"]))
    plan = json.loads(fixed(root, I["roles"]["plan"])[1])
    suite = module(root, I["roles"]["suite"], "pressure16_unchanged_suite")
    need(plan["schema"] == suite.PLAN_SCHEMA and len(plan["cases"]) == 16
         and plan["expected_case_names"] == I["expected_case_names"]
         and suite.SCHEMA == I["suite_report_schema"],
         "whole unchanged pressure plan and suite schema")
    native_adapter = module(root, I["roles"]["native_adapter"], "pressure16_counted_native_adapter")
    original = fixed(root, I["roles"]["original_native_adapter"])[1].decode("utf-8")
    derived = original
    for replacement in I["native_adapter_literal_replacements"]:
        need(derived.count(replacement["old"]) == 1, "unique original observer replacement")
        derived = derived.replace(replacement["old"], replacement["new"], 1)
    need(derived.encode("utf-8") == fixed(root, I["roles"]["native_adapter"])[1],
         "entire original observer preserved except declared final16 proof count")
    return dict(root=root, I=I, J=J, D=D, C=C, adapter=adapter, env=env,
                input_pin=pin, fixture=fixture, plan=plan, suite=suite,
                native_adapter=native_adapter)

def validate_suite(context, value, native):
    I, plan = context["I"], context["plan"]
    need(value["schema"] == I["suite_report_schema"]
         and value["status"] == "COMPLETE_ACTUAL_VERSION_SEED_ALIAS_OBSERVATIONS"
         and value["backend"] == ("native" if native else "torch")
         and value["actual_native_Tensor_execution"] is native
         and value["actual_fixed_Torch_execution"] is (not native)
         and value["complete_population_recorded"] is True
         and value["complete_case_plan"] == plan
         and value["errors"] == []
         and value["Tensor_methods_simulated"] is False
         and value["strict_cross_backend_comparison_performed"] is False
         and value["numerical_snapshot_prediction_used_as_verdict"] is False
         and value["native_numeric_qualification"] is False
         and value["full_PyTorch_qualification"] is False
         and value["original_54_cases_and_comparator_modified"] is False
         and [row["name"] for row in value["cases"]] == I["expected_case_names"],
         "complete actual16 observations without inferred qualification")
    for index, row in enumerate(value["cases"]):
        need(row["status"] == "ACTUAL_OUTCOMES_RECORDED"
             and row["complete_case_plan"] == plan["cases"][index]
             and row["error"] is None and not row.get("cleanup_errors")
             and row["source_prediction_used_as_verdict"] is False
             and row["native_numeric_qualification"] is False
             and all(x["status"] == "OBSERVED" for x in row["snapshots"])
             and all(x["status"] == "RETURNED" for x in row["cleanup"])
             and row["backward_operations"],
             "complete unchanged case observations and explicit cleanup")
        for operation in row["backward_operations"]:
            need(operation["status"] == "OUTCOME_RECORDED"
                 and operation["outcome"] in ("RETURNED", "RAISED")
                 and operation["source_prediction_used_as_verdict"] is False,
                 "each real backward outcome recorded")
            if native and operation["outcome"] == "RAISED":
                need(operation["actual_original_native_57_refusal"] is True
                     and operation["complete_failed_request_Owner_unchanged"] is True
                     and operation["owner_before"]["owner"] == operation["owner_after"]["owner"],
                     "actual public57 refusal preserves the complete Owner")
        if native:
            need(row["empty_after_case"]["complete_original_observer_proof"] ==
                 {"live_tensor_slots":0, "live_descriptors":[]},
                 "actual original empty Owner proof after every case")

def child(args):
    out = fresh(args.output)
    report = dict(schema=CHILD_SCHEMA, status="ENTERED", side=args.side,
        actual_CPython=True, actual_native=False, actual_Torch=False,
        full_PyTorch_qualification=False, native_numeric_qualification=False,
        Tensor_methods_simulated=False, original_54_cases_and_comparator_modified=False,
        numerical_snapshot_prediction_used_as_verdict=False, complete_retention_errors=[])
    context = runtime = api = registered = observer_inputs = returned = None
    primary = None
    errors = []
    try:
        context = load_context(args, "native-pressure16-"+args.side)
        C, D, env, root, J = (context[k] for k in ("C","D","env","root","J"))
        report["input"] = context["input_pin"]
        report["fixture"] = context["fixture"]
        report["suite"] = context["I"]["roles"]["suite"]
        report["plan"] = context["I"]["roles"]["plan"]
        report["original_candidate"] = J["candidate"]
        tensors, registered, copied, copy_fact = D.load_candidate(
            C, env, root, J, args.candidate_manifest.absolute(), args.candidate_sha256)
        report["complete_candidate_copy"] = dict(fact=copy_fact, value=copied)
        installed = copied["candidate_profile"]
        observer, observer_inputs = D.initialize_observer(root, J)
        report["native_constructor_entered"] = True
        runtime = tensors.Runtime(Path(installed["build"]),
            dtype_runtime=Path(installed["dtype_runtime_directories"][0 if args.side=="a" else 1]),
            repository=Path(installed["native_repository"]), side=args.side,
            journal=out/"original-runtime")
        report["actual_native"] = True
        report["complete_actual_admission"] = copy.deepcopy(runtime._proof)
        report["actual_native_image"] = copy.deepcopy(runtime._spec["native"])
        report["actual_process_pid"] = runtime._session.pid
        with runtime:
            api = context["native_adapter"].NativeAPI(C, out/"native-adapter", runtime, observer)
            api.checkpoint("before-all16-unchanged-pressure-cases")
            report["suite_entered"] = True
            returned = context["suite"].run_suite(api, context["plan"])
            report["suite_returned"] = True
        validate_suite(context, returned, True)
        report["complete_suite_report"] = returned
        report["complete_suite_report_fact"] = C.write(out/"complete-suite-report.json", returned)
        report["case_outputs"] = []
        for index, row in enumerate(returned["cases"]):
            report["case_outputs"].append(C.write(
                out/"cases"/(str(index).zfill(2)+"-"+row["name"]+".json"), row))
    except BaseException as error:
        primary = error
    finally:
        def retain(stage, action):
            nonlocal primary
            try:
                action()
            except BaseException as error:
                errors.append(dict(stage=stage, complete_error=complete_error(error)))
                if primary is None:
                    primary = error
                else:
                    primary.add_note(stage+" also failed: "+repr(error))
        if context is not None:
            C = context["C"]
            def progress():
                path = out/"native-adapter"/"suite-progress.json"
                if path.is_file():
                    raw, fact = C.whole(path)
                    value = C.decode(raw)
                    report["complete_last_suite_progress"] = value
                    report["complete_last_suite_progress_fact"] = fact
                    if returned is not None:
                        need(value == returned, "whole actual return equals durable final progress")
            retain("whole-original-suite-progress", progress)
        if runtime is not None:
            if not runtime.closed:
                retain("original-Runtime-close", runtime.close)
            if runtime._dtypes is not None and not runtime._dtypes._native._closed:
                retain("original-dtype-close", runtime._dtypes._native.close)
            report["original_Runtime_closed"] = runtime.closed
            report["original_dtype_closed"] = (runtime._dtypes is not None and runtime._dtypes._native._closed)
            if api is not None:
                def readback():
                    report["complete_original_native_readback"] = api.verify_after_close()
                retain("whole-original-runtime-readback", readback)
        if observer_inputs is not None:
            def observer_recheck():
                report["complete_observer_inputs"] = observer_inputs.recheck()
            retain("original-observer-inputs", observer_recheck)
        if registered is not None:
            def remove_modules():
                need(all(sys.modules.get(name) is value for name,value in registered.items()),
                     "original isolated module objects unchanged")
                for name in reversed(tuple(registered)):
                    del sys.modules[name]
                report["isolated_modules_removed"] = True
            retain("isolated-module-cleanup", remove_modules)
        if context is not None:
            def finish_inputs():
                report["complete_inputs_after"] = context["env"]["inputs"].finish()
            retain("whole-source-and-candidate-inputs", finish_inputs)
        report["primary_present"] = primary is not None
        report["complete_retention_errors"] = errors
        report["status"] = ("PASS_COMPLETE_ACTUAL_NATIVE16_OBSERVATIONS" if primary is None
                            else "FAIL_ACTUAL_NATIVE16_CHILD")
        if primary is not None:
            report["complete_primary"] = complete_error(primary)
        def save_child_report():
            if context is not None:
                C.write(out/"child-report.json", report)
            else:
                with (out/"child-report.json").open("x", encoding="utf-8") as stream:
                    json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
                    stream.write("\n"); stream.flush(); os.fsync(stream.fileno())
        retain("complete-child-report-write", save_child_report)
        report["primary_present"] = primary is not None
        report["status"] = ("PASS_COMPLETE_ACTUAL_NATIVE16_OBSERVATIONS" if primary is None
                            else "FAIL_ACTUAL_NATIVE16_CHILD")
        if primary is not None:
            report["complete_primary"] = complete_error(primary)
        retain("complete-child-final-console", lambda: emit_complete_json(
            "native16-"+args.side+"-final-child-report",
            (json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n").encode("utf-8")))
    if primary is not None:
        raise primary
    print(report["status"], flush=True)

def validate_child(context, value, child_out, side, manifest_fact):
    C, I, J = context["C"], context["I"], context["J"]
    expected = dict(schema=CHILD_SCHEMA, status="PASS_COMPLETE_ACTUAL_NATIVE16_OBSERVATIONS",
        side=side, input=context["input_pin"], fixture=context["fixture"],
        suite=I["roles"]["suite"], plan=I["roles"]["plan"], original_candidate=J["candidate"],
        actual_CPython=True, actual_native=True, actual_Torch=False, primary_present=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False,
        Tensor_methods_simulated=False, numerical_snapshot_prediction_used_as_verdict=False,
        original_54_cases_and_comparator_modified=False, complete_retention_errors=[],
        suite_entered=True, suite_returned=True, isolated_modules_removed=True,
        original_Runtime_closed=True, original_dtype_closed=True)
    need(all(type(value[k]) is type(v) and value[k] == v for k,v in expected.items()),
         "whole actual native child scope, outcomes and cleanup")
    need(value["complete_candidate_copy"]["fact"] == manifest_fact,
         "every child admitted the same complete isolated candidate copy")
    raw, fact = C.whole(child_out/"complete-suite-report.json")
    observed = C.decode(raw)
    validate_suite(context, observed, True)
    need(fact == value["complete_suite_report_fact"]
         and observed == value["complete_suite_report"]
         and observed == value["complete_last_suite_progress"],
         "whole original suite return and final durable progress")
    raw_progress, actual_progress = C.whole(
        child_out/"native-adapter"/"suite-progress.json",
        value["complete_last_suite_progress_fact"]["identity"])
    need(actual_progress == value["complete_last_suite_progress_fact"]
         and C.decode(raw_progress) == observed, "whole actual progress bytes")
    need(len(value["case_outputs"]) == 16, "all16 physical case records")
    for index, (row, case_fact) in enumerate(zip(observed["cases"], value["case_outputs"])):
        path = child_out/"cases"/(str(index).zfill(2)+"-"+row["name"]+".json")
        raw_case, again = C.whole(path, case_fact["identity"])
        need(again == case_fact and C.decode(raw_case) == row, "whole physical original case")
    proof = value["complete_original_native_readback"]
    need(proof["status"] == "PASS_COMPLETE_ORIGINAL_RUNTIME_AND_OWNER_READBACK"
         and proof["actual_original_runtime_terminal_checked"] is True
         and proof["original_Runtime_overridden"] is False
         and proof["original_Session_overridden"] is False
         and proof["Tensor_methods_simulated"] is False
         and len(proof["complete_empty_Owner_checks"]) == 16
         and len({x["label"] for x in proof["complete_empty_Owner_checks"]}) == 16,
         "complete original Runtime, frames, Owner and one proof per actual case")
    for key in ("runtime_report","runtime_state","original_event_readback","original_event_log",
                "original_transport","complete_requests","complete_responses"):
        f = proof[key]
        need(C.whole(f["path"], f["identity"])[1] == f, "whole original native readback " + key)
    for f in proof["complete_Owner_CAS_files"]:
        need(C.whole(f["path"], f["identity"])[1] == f, "whole retained actual Owner CAS")
    for index, empty in enumerate(proof["complete_empty_Owner_checks"]):
        need(empty == observed["cases"][index]["empty_after_case"],
             "every terminal Owner proof joins its exact unchanged case")
    context["adapter"].recorded_inputs(context["env"], value["complete_inputs_after"])
    return observed

def collect(args):
    out = fresh(args.output)
    report = dict(schema=REPORT_SCHEMA, status="ENTERED", complete_processes=[],
        actual_CPython=True, actual_Torch_in_collector=False, actual_native_in_collector=False,
        full_PyTorch_qualification=False, native_numeric_qualification=False,
        original_54_cases_and_comparator_modified=False,
        numerical_snapshot_prediction_used_as_verdict=False, complete_retention_errors=[])
    context = None
    failures = []
    primary = None
    try:
        context = load_context(args, "native-pressure16-collector")
        root, I, C, D, env, adapter = (context[k] for k in ("root","I","C","D","env","adapter"))
        report["input"] = context["input_pin"]
        report["fixture"] = context["fixture"]
        candidate = args.candidate_manifest.absolute()
        need(candidate.resolve(strict=True) == candidate and not candidate.is_symlink()
             and candidate.name == "candidate-copy-manifest.json", "same execution main candidate manifest")
        manifest_raw, manifest_fact = C.whole(candidate)
        manifest = C.decode(manifest_raw)
        need(manifest["candidate"] == context["J"]["candidate"]
             and manifest["component"] == context["J"]["component"]
             and manifest["candidate_profile"]["fixture"] == context["fixture"],
             "complete original main source/candidate fixture binding")
        report["complete_candidate_manifest"] = dict(fact=manifest_fact, value=manifest)
        env["inputs"].bind(candidate, manifest_fact["identity"])
        interpreter = Path(sys.executable).resolve(strict=True)
        interpreter_raw, interpreter_fact = C.whole(interpreter)
        env["inputs"].bind(interpreter, interpreter_fact["identity"])
        report["actual_native_interpreter"] = interpreter_fact
        supervisor = D.module(root, D.ROLES["process"], "pressure16_original_supervisor")
        for side in ("a", "b"):
            process_dir = out/"processes"/side
            process_dir.mkdir(parents=True, exist_ok=False)
            child_out = out/"children"/side
            argv = [str(interpreter), "-I", "-S", "-B", str(Path(__file__).resolve(strict=True)),
                "child", "--repository", str(root), "--input", str(args.input.absolute()),
                "--input-sha256", args.input_sha256, "--fixture-sha256", args.fixture_sha256,
                "--candidate-manifest", str(candidate), "--candidate-sha256", manifest_fact["identity"]["sha256"],
                "--side", side, "--output", str(child_out)]
            row = dict(side=side, argv=argv, status="ENTERED", complete_retention_errors=[])
            report["complete_processes"].append(row)
            error = receipt = row_primary = None
            readback_errors = []
            def capture_result(stage, action):
                try:
                    action()
                except BaseException as caught:
                    readback_errors.append(caught)
                    row["complete_retention_errors"].append(
                        dict(stage=stage, complete_error=complete_error(caught)))
            try:
                row["complete_pre_spawn_intent"] = adapter.process_intent(env, process_dir, argv, 600)
                try:
                    receipt = supervisor.execute(argv, process_dir, 600, cwd=root)
                except BaseException as caught:
                    error = caught
                    row["complete_supervisor_error"] = complete_error(caught)
                # Retain the actual interrupted child before applying the original strict process gate.
                for name, path in (
                    ("original_runner", process_dir/"runner.json"),
                    ("child_report", child_out/"child-report.json"),
                    ("last_suite_progress", child_out/"native-adapter"/"suite-progress.json")):
                    def capture_json(name=name, path=path):
                        if path.is_file():
                            raw, fact = C.whole(path)
                            row["complete_"+name] = dict(fact=fact, value=C.decode(raw))
                            emit_complete_json("native-"+side+"-"+name, raw)
                    capture_result("whole-"+name, capture_json)
                for channel in ("stdout","stderr"):
                    path = process_dir/("runner."+channel)
                    def capture_stream(channel=channel, path=path):
                        if path.is_file():
                            raw, fact = C.whole(path)
                            row["complete_original_"+channel] = fact
                            emit_complete_json("native-"+side+"-"+channel, raw)
                    capture_result("whole-"+channel, capture_stream)
                need(error is None and receipt is not None,
                     "unchanged original supervisor completed without an exception")
                row["complete_streams"] = D.verify_process(C, adapter, env, process_dir, receipt, argv, root)
                if readback_errors:
                    raise readback_errors[0]
                need(row["complete_original_runner"]["value"] == receipt,
                     "entire original process receipt unchanged")
                child_value = row["complete_child_report"]["value"]
                observed = validate_child(context, child_value, child_out, side, manifest_fact)
                row["complete_suite_report"] = observed
                row["status"] = "PASS_COMPLETE_ACTUAL_NATIVE16_PROCESS"
            except BaseException as caught:
                if error is not None and error is not caught:
                    error.add_note("complete result readback also failed: "+repr(caught))
                    caught = error
                row_primary = caught
                for extra in readback_errors:
                    if extra is not caught:
                        caught.add_note("additional complete result retention failure: "+repr(extra))
                row["status"] = "FAIL_ACTUAL_NATIVE16_PROCESS_OR_READBACK"
                row["complete_primary"] = complete_error(caught)
                failures.append(caught)
            finally:
                try:
                    row["complete_readback_fact"] = C.write(
                        out/"readbacks"/(side+".json"), copy.deepcopy(row))
                except BaseException as caught:
                    row["complete_retention_errors"].append(
                        dict(stage="whole-process-readback-write", complete_error=complete_error(caught)))
                    if row_primary is None:
                        row_primary = caught
                        failures.append(caught)
                    else:
                        row_primary.add_note("whole process readback write also failed: "+repr(caught))
                    row["status"] = "FAIL_ACTUAL_NATIVE16_PROCESS_OR_READBACK"
                    row["complete_primary"] = complete_error(row_primary)
        if failures:
            for extra in failures[1:]:
                failures[0].add_note("additional native pressure failure: "+repr(extra))
            raise failures[0]
        left, right = [r["complete_child_report"]["value"] for r in report["complete_processes"]]
        need(left["actual_process_pid"] != right["actual_process_pid"],
             "two independent live native child identities")
        need(left["actual_native_image"] == right["actual_native_image"]
             and C.whole(candidate, manifest_fact["identity"])[1] == manifest_fact,
             "same complete native image and unchanged full candidate copy")
        report["actual_completed_native_processes"] = 2
        report["actual_completed_cases"] = 32
        report["actual_empty_Owner_proofs"] = 32
        report["status"] = "PASS_COMPLETE_NATIVE16_OBSERVATIONS_PENDING_FIXED_TORCH_COMPARISON"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_NATIVE16_COLLECTION"
        report["complete_primary"] = complete_error(error)
    finally:
        def retain_final(stage, action):
            nonlocal primary
            try:
                action()
            except BaseException as caught:
                report["complete_retention_errors"].append(
                    dict(stage=stage, complete_error=complete_error(caught)))
                if primary is None:
                    primary = caught
                else:
                    primary.add_note(stage+" also failed: "+repr(caught))
                report["status"] = "FAIL_NATIVE16_COLLECTION_RETENTION"
                report["complete_primary"] = complete_error(primary)
                report["primary_present"] = True
        if context is not None:
            def finish_inputs():
                report["complete_inputs_after"] = context["env"]["inputs"].finish()
            retain_final("whole-input-finish", finish_inputs)
        report["primary_present"] = primary is not None
        if primary is not None:
            report["complete_primary"] = complete_error(primary)
        def save_collection_report():
            if context is not None:
                C.write(out/"collection-report.json", report)
            else:
                with (out/"collection-report.json").open("x", encoding="utf-8") as stream:
                    json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
                    stream.write("\n"); stream.flush(); os.fsync(stream.fileno())
        retain_final("whole-collection-report-write", save_collection_report)
        if context is not None:
            def save_custody():
                files = {}
                for path in sorted(out.rglob("*")):
                    info = path.lstat()
                    need(not path.is_symlink() and
                         (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)),
                         "complete regular output population")
                    if path.is_file():
                        files[path.relative_to(out).as_posix()] = C.whole(path)[1]
                C.write(out/"custody.json", dict(
                    schema="heptatorch.permute-version.native16-output-custody.v1",
                    complete_files=files, files=len(files),
                    bytes=sum(f["identity"]["bytes"] for f in files.values()),
                    self_exclusions=["custody.json"]))
                emit_complete_json("native16-complete-output-custody",
                                   C.whole(out/"custody.json")[0])
            retain_final("whole-output-custody", save_custody)
        # A write or console error remains secondary to the first actual failure.
        # Never replay an uncertain write or report a failed retention as successful.
        report["primary_present"] = primary is not None
        if primary is not None:
            report["complete_primary"] = complete_error(primary)
        retain_final("whole-final-collection-console", lambda: emit_complete_json(
            "native16-complete-collection-report",
            (json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n").encode("utf-8")))
    if primary is not None:
        raise primary
    print(report["status"], flush=True)

def main():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize and "torch" not in sys.modules,
         "actual isolated unoptimized no-site CPython3.12 without Torch in native caller")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("collect","child"):
        command = commands.add_parser(name, allow_abbrev=False)
        for option in ("repository","input","output","candidate-manifest"):
            command.add_argument("--"+option, type=Path, required=True)
        command.add_argument("--input-sha256", required=True)
        command.add_argument("--fixture-sha256", required=True)
        if name == "child":
            command.add_argument("--side", choices=("a","b"), required=True)
            command.add_argument("--candidate-sha256", required=True)
    args = parser.parse_args()
    {"collect":collect,"child":child}[args.command](args)
    need("torch" not in sys.modules, "fixed Torch remains in separate original reference children")

if __name__ == "__main__":
    main()
