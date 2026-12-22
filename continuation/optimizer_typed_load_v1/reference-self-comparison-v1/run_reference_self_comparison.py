#!/usr/bin/env python3
"""Two genuine fixed-Torch optimizer30 processes; preserve the original exact comparison."""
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

PREFIX = "continuation/optimizer_typed_load_v1/reference-self-comparison-v1"
INPUT_SCHEMA = "heptatorch.optimizer.reference-self-comparison-input.v1"
CHILD_SCHEMA = "heptatorch.optimizer.reference-self-comparison-child.v1"
REPORT_SCHEMA = "heptatorch.optimizer.reference-self-comparison.v1"
BOOTSTRAP = {
    "path": "tests/public_tensor_training_main3908_v1/common.py",
    "blob_sha": "e0977580621dbc7eea905ad0e0aabde87f81ce84",
    "bytes": 5097,
    "sha256": "ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0",
}

def need(value, message):
    if not value:
        raise ValueError("original optimizer reference self-comparison: " + message)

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
         and I["population_count"] == 30 and I["reference_processes"] == 2
         and I["supervisor_timeout_seconds"] == 600
         and I["actual_native_execution_requested"] is False
         and I["optimizer_candidate_loaded"] is False
         and I["original_comparator_modified"] is False
         and I["address_normalization"] is False, "exact reference-only scope")
    need(len(I["files"]) == I["source_files"]
         and len({row["path"] for row in I["files"]}) == len(I["files"]),
         "complete unique physical source population")
    registry = {row["path"]:row for row in I["files"]}
    need(I["program"]["path"] == PREFIX+"/run_reference_self_comparison.py"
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

def child(args):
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
        reference_only=True, population="optimizer", population_count=30,
        actual_CPython=True, actual_native=False, full_Optimizer_qualified=False,
        native_qualification_granted=False, optimizer_candidate_loaded=False,
        original_comparator_modified=False, address_normalization=False,
        original_names_guard_modified=False, original_scenarios_modified=False,
        expected_reference_processes=2, actual_completed_reference_processes=0,
        complete_observations=[], complete_retention_errors=[],
        original_strict_comparison=dict(entered=False, returned=False))
    context = None
    primary = None
    failures = []
    try:
        context = load_context(args, False)
        C, I, env = (context[key] for key in ("C", "I", "env"))
        root = context["root"]
        interpreter = args.python.absolute()
        C.need(interpreter.resolve(strict=True) == interpreter and interpreter.is_file()
            and not interpreter.is_symlink(), "actual private copied interpreter")
        python_raw, python_fact = C.whole(interpreter)
        report["actual_private_interpreter"] = python_fact
        env["inputs"].read(interpreter, python_fact["identity"])
        report["complete_fixed_input"] = context["input_fact"]
        report["complete_fixed_sources"] = I["files"]
        report["complete_original_contract"] = I["roles"]["original_contract"]
        report["expected_case_names"] = context["modules"]["observer"].names(
            "optimizer", context["modules"])
        report["original_comparator"] = I["roles"]["readback"]
        supervisor = context["original"]("process")
        reader = context["original"]("readback")
        script = Path(__file__).resolve(strict=True)
        for side in ("a", "b"):
            process_dir = out/"processes"/side
            process_dir.mkdir(parents=True, exist_ok=False)
            child_out = out/"children"/side
            argv = [str(interpreter), "-I", "-B", str(script), "child",
                    "--repository", str(root), "--input", str(args.input.absolute()),
                    "--input-sha256", args.input_sha256, "--side", side,
                    "--output", str(child_out)]
            row = dict(side=side, argv=argv, status="ENTERED",
                       complete_original_supervisor=None)
            report["complete_observations"].append(row)
            error = None
            receipt = None
            try:
                row["complete_pre_spawn_intent"] = context["adapter"].process_intent(
                    env, process_dir, argv, 600)
                try:
                    receipt = supervisor.execute(argv, process_dir, 600, cwd=root)
                    row["supervisor_call_returned"] = True
                except BaseException as caught:
                    row["supervisor_call_returned"] = False
                    row["complete_supervisor_error"] = complete_error(caught)
                    error = caught
                saved_raw, saved_fact = C.whole(process_dir/"runner.json")
                saved = C.decode(saved_raw)
                row["complete_original_supervisor"] = saved
                row["complete_original_supervisor_fact"] = saved_fact
                emit_complete_json("reference-"+side+"-original-runner", saved_raw)
                row["complete_streams"] = {}
                for channel in ("stdout", "stderr"):
                    raw, fact = C.whole(process_dir/("runner."+channel))
                    row["complete_streams"][channel] = fact
                    emit_complete_json("reference-"+side+"-original-"+channel, raw)
                    C.need(fact["identity"] == dict(
                        bytes=saved[channel+"_bytes"], sha256=saved[channel+"_sha256"]),
                        "whole original reference process stream")
                    env["inputs"].read(process_dir/("runner."+channel), fact["identity"])
                if (child_out/"report.json").is_file():
                    raw, fact = C.whole(child_out/"report.json")
                    value = C.decode(raw)
                    row["complete_child_report"] = dict(fact=fact, value=value)
                    emit_complete_json("reference-"+side+"-complete-child-report", raw)
                    env["inputs"].read(child_out/"report.json", fact["identity"])
                C.need(error is None and receipt == saved,
                       "original bounded supervisor returned the entire saved receipt")
                C.need(saved["argv"] == argv and saved["timeout_seconds"] == 600
                    and saved["started"] is True and saved["exit_code"] == 0
                    and saved["stdout_EOF"] is True and saved["stderr_EOF"] is True
                    and saved["forced_cleanup"] is False
                    and not saved.get("timed_out") and not saved.get("execution_error")
                    and not saved.get("error") and saved["cleanup_errors"] == []
                    and saved["running_descendants_after_cleanup"] == []
                    and saved["terminated_process_groups"] == []
                    and saved["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
                    "complete unchanged original600s/normal-exit/EOF/cleanup boundary")
                C.need("complete_child_report" in row, "complete original child report present")
                validate_child(context, row, row["complete_child_report"]["value"],
                               process_dir, child_out, argv)
                row["status"] = "PASS_COMPLETE_FIXED_TORCH_OPTIMIZER30_REFERENCE"
                report["actual_completed_reference_processes"] += 1
            except BaseException as caught:
                if error is not None and error is not caught:
                    error.add_note("reference result readback also failed: " + repr(caught))
                    caught = error
                row["status"] = "FAIL_REFERENCE_PROCESS_OR_READBACK"
                row["complete_primary"] = complete_error(caught)
                failures.append(caught)
            finally:
                try:
                    row["immutable_readback_fact"] = C.write(
                        out/"readbacks"/(side+".json"), copy.deepcopy(row))
                except BaseException as caught:
                    row["readback_storage_error"] = complete_error(caught)
                    failures.append(caught)
        if failures:
            for extra in failures[1:]:
                failures[0].add_note("additional reference failure: " + repr(extra))
            raise failures[0]
        C.need(report["actual_completed_reference_processes"] == 2,
               "both fresh full original reference populations completed")
        left, right = [row["complete_child_report"]["value"]
                       for row in report["complete_observations"]]
        C.need(left["actual_process"]["pid"] != right["actual_process"]["pid"]
            and left["actual_process"]["argv"] != right["actual_process"]["argv"]
            and left["actual_process"]["python"] == right["actual_process"]["python"],
            "two independent original supervised processes with the same copied interpreter")
        Q = context["modules"]["optimizer_cases"]
        comparisons = []
        report["complete_comparison_observations"] = comparisons
        for ordinal, (a, b) in enumerate(zip(left["cases"], right["cases"])):
            av, bv = Q.comparison_view(a), Q.comparison_view(b)
            exact = C.encode(av) == C.encode(bv)
            delta = differences(C, av, bv)
            C.need(exact is (not delta), "complete diagnostic leaf differences agree with original encoding")
            comparisons.append(dict(ordinal=ordinal, case=a["id"], exact=exact,
                complete_left_original_view=av, complete_right_original_view=bv,
                complete_differences=delta))
        C.need(len(comparisons) == 30 and [row["case"] for row in comparisons] ==
               context["modules"]["observer"].names("optimizer", context["modules"]),
               "all original thirty comparison views retained before the unchanged comparator")
        comparison_value = dict(schema="heptatorch.optimizer.reference-self-comparison-views.v1",
            population="optimizer", cases=30, original_projection=I["roles"]["optimizer_cases"],
            address_normalization=False, complete_comparisons=comparisons)
        fact = C.write(out/"complete-original-comparison-views.json", comparison_value)
        report["complete_comparison_views_fact"] = fact
        emit_complete_json("complete-original-comparison-views", C.whole(fact["path"])[0])
        strict = report["original_strict_comparison"]
        strict["entered"] = True
        strict_primary = None
        try:
            complete = reader.compare_population(
                C, "optimizer", left, right, context["modules"])
        except BaseException as error:
            strict_primary = error
            strict.update(status="FAIL_ORIGINAL_EXACT_REFERENCE_SELF_COMPARISON",
                          complete_original_error=complete_error(error))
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
            raise
        else:
            strict.update(returned=True, complete_original_return=complete,
                          status="PASS_ORIGINAL_EXACT_REFERENCE_SELF_COMPARISON")
            C.need(len(complete) == 30 and all(row["exact"] for row in comparisons),
                   "original full comparison returned without any altered values")
        finally:
            try:
                strict_fact = C.write(out/"original-strict-comparator-result.json", strict)
                report["original_strict_comparator_fact"] = strict_fact
                emit_complete_json("original-strict-comparator-result", C.whole(strict_fact["path"])[0])
            except BaseException as storage_error:
                report["complete_retention_errors"].append(dict(
                    stage="original-comparator-result-retention",
                    complete_error=complete_error(storage_error)))
                if strict_primary is None:
                    raise
                strict_primary.add_note("original comparator result retention also failed: " + repr(storage_error))
                strict["complete_original_error"] = complete_error(strict_primary)
        report["status"] = "PASS_ORIGINAL_EXACT_REFERENCE_SELF_COMPARISON"
    except BaseException as error:
        primary = error
        strict = report["original_strict_comparison"]
        report["status"] = (
            "FAIL_ORIGINAL_EXACT_REFERENCE_SELF_COMPARISON"
            if strict.get("status") == "FAIL_ORIGINAL_EXACT_REFERENCE_SELF_COMPARISON" else
            "FAIL_COMPLETE_REFERENCE_RETENTION" if strict["returned"] else
            "FAIL_REFERENCE_COLLECTION_BEFORE_ORIGINAL_COMPARISON")
    finally:
        if context is not None:
            try:
                report["complete_inputs_after"] = context["env"]["inputs"].recheck()
            except BaseException as error:
                report["complete_retention_errors"].append(dict(
                    stage="complete-input-recheck", complete_error=complete_error(error)))
                if primary is None:
                    primary = error
                    report["status"] = "FAIL_COMPLETE_REFERENCE_RETENTION"
                else:
                    primary.add_note("complete final input recheck also failed: " + repr(error))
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
                emit_complete_json("collector-complete-report", C.whole(out/"report.json")[0])
                files = {}
                for path in sorted(out.rglob("*")):
                    info = path.lstat()
                    C.need(not path.is_symlink()
                        and (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)),
                        "complete canonical regular output population")
                    if path.is_file():
                        files[path.relative_to(out).as_posix()] = C.whole(path)[1]
                C.write(out/"custody.json", dict(
                    schema="heptatorch.optimizer.reference-self-comparison-output-custody.v1",
                    complete_files=files, files=len(files),
                    bytes=sum(value["identity"]["bytes"] for value in files.values()),
                    self_exclusions=["custody.json"]))
                emit_complete_json("complete-output-custody", C.whole(out/"custody.json")[0])
        except BaseException as error:
            if primary is None:
                raise
            primary.add_note("complete actual reference output custody also failed: " + repr(error))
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
    for name in ("collect", "child"):
        command = commands.add_parser(name, allow_abbrev=False)
        for option in ("repository", "input", "output"):
            command.add_argument("--"+option, type=Path, required=True)
        command.add_argument("--input-sha256", required=True)
        if name == "collect":
            command.add_argument("--python", type=Path, required=True)
        else:
            command.add_argument("--side", choices=("a", "b"), required=True)
    args = parser.parse_args()
    if args.command == "collect":
        need(sys.flags.no_site and "torch" not in sys.modules,
             "reference-only supervisor has no Torch or native engine")
        collect(args)
        need("torch" not in sys.modules, "Torch remains in two fresh children")
    else:
        need(not sys.flags.no_site, "original private Torch child retains -I -B")
        child(args)

if __name__ == "__main__":
    main()
