#!/usr/bin/env python3
"""Current isfinite SOURCE admission and independent complete stopped-result acceptance."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import traceback
import types

FIXED = json.loads(r'''{"driver":{"path":"continuation/public_tensor_isfinite_v1/native-qualification-v1/driver.py","blob_sha":"c6fd507476345080c1135b45b0bf5ebdc72bbd9a","bytes":63941,"sha256":"dbd7ca1b0f1a9e0f9fe3da86eaeacd1745ac6126fd1b81efcbb4e66a3280e888"},"fixture":{"path":"continuation/public_tensor_isfinite_v1/native-qualification-v1/fixture-input.json","blob_sha":"72233bf277fda2e1f3a5966a46c02f53ccda751b","bytes":255644,"sha256":"d84f75d7fbad2719575aa2d4987aed8986c852d471f07ccf37d183e93d258d58"},"outer_wrapper":{"path":"continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py","blob_sha":"68fdaa77e091c9357d97de5adb90718eeee4fd92","bytes":31530,"sha256":"2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d"},"outer_input":{"path":"continuation/public_tensor_isfinite_v1/native-qualification-v1/native-workflow-v1/collector-supervision-input.json","blob_sha":"a33a638c3ae95068e799255a0501139c48e12e76","bytes":2337,"sha256":"125cdcbef3c6f269ba769fdc4967b0042d3525715c3e5b6b7476b796f5d8e0ae"},"owner_source":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/source_controls.py","blob_sha":"21eadf6254a9b803dfe4b067220e70d99af5e111","bytes":46255,"sha256":"c1323db6184bbca21a6a0f9e883aa13925e61fc1dda098481294353b0a895be2"},"owner_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/source-input.json","blob_sha":"73da5917cc16d749919c8dd58140707a1255aca4","bytes":39431,"sha256":"8fe323db6890fe5240c64b1d9e0752190374dbe291df6d9704c67acde9391439"}}''')
def need(value,message):
    if not value:
        raise ValueError("tensor frontend reference: "+message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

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

def fresh(path):
    path=path.absolute()
    need(path.resolve()==path and not path.exists(),"fresh canonical output")
    path.mkdir(parents=True)
    return path

def decode(raw):
    def pairs(items):
        result={}
        for key,value in items:
            need(key not in result,"no duplicate JSON key")
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON "+value)))


def context(args):
    root = args.repository.absolute()
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True),
         "one actual immutable frontend checkout")
    need(identity(Path(__file__).resolve(strict=True).read_bytes())["sha256"] == args.program_sha256,
         "complete caller-bound current native gate program")
    D = module(root,FIXED["driver"],"isfinite_native_gate_current_driver")
    I,pin,S = D.load(root,types.SimpleNamespace(fixture_sha256=FIXED["fixture"]["sha256"]))
    need(pin == FIXED["fixture"], "current complete separate numerical input")
    P = D.original(root)
    base,custody,env,private = P.boundary_environment(root,I,pin,"isfinite_native_gate",False)
    W = module(root,FIXED["outer_wrapper"],"isfinite_native_gate_original_outer")
    scope = args.scope.absolute()
    need(scope.resolve(strict=True) == scope and scope.is_dir()
         and not scope.is_relative_to(root), "separate actual same-job scope")
    for item in FIXED.values():
        env["inputs"].read(root/item["path"],item)
    return root,scope,D,I,pin,S,P,base,custody,env,private,W


def read_value(base,env,path,fact=None):
    raw,current = base.whole(path,None if fact is None else fact["identity"])
    need(fact is None or current == fact, "entire saved producer file physical fact")
    env["inputs"].bind(Path(path),current["identity"])
    return decode(raw),current,raw


def verify_source_results(root,scope,D,I,pin,S,base,custody,env):
    report,fact,raw = read_value(base,env,scope/"source-preflight/source-report.json")
    need(report["schema"] == "heptatorch.public-isfinite.finite-collector-source.v1"
         and report["status"] == "PASS_ACTUAL17_ISFINITE_COLLECTOR_SOURCE_ONLY"
         and report["fixture"] == pin and report["public_source_fixture"] == D.SOURCE
         and report["actual_CPython"] is True and report["source_only"] is True
         and report["passed_controls"] == len(report["controls"]) == 17
         and len({row["name"] for row in report["controls"]}) == 17
         and all(row["status"] == "PASS" and row["native_execution"] is False for row in report["controls"])
         and report["primary_present"] is False and report["complete_retention_errors"] == []
         and report["complete_file_count"] == len(I["files"]) == 588
         and report["compiled"] == [row for row in I["files"] if row["path"].endswith(".py")]
         and report["complete_python_count"] == len(report["compiled"]) == 238,
         "whole current17 SOURCE controls, complete declared sources and actual compiles")
    for field in ("actual_native","actual_Torch","actual_HIA_compiler","Runtime_constructed",
                  "Tensor_constructed","Owner_constructed","source_predictions_used_as_oracle",
                  "numerical_qualification_claimed","original485_qualification_transferred",
                  "full_domain_qualification"):
        need(report[field] is False,"current SOURCE-only scope " + field)
    custody.recorded_inputs(env,report["complete_original_inputs_after"])
    admission = D.verify_admission_source(base,custody,env,root,S,scope/"admission-source/source-report.json")
    need(admission == report["complete_current_admission_SOURCE_gate"],
         "entire current canonical SOURCE report and588-input finite report agree")
    small,small_fact,unused = read_value(base,env,scope/"source-preflight/admission-gate.json",
                                       report["complete_current_admission_gate_file"])
    need(small == admission, "small canonical gate is derived from the complete local report")
    owner = module(root,FIXED["owner_source"],"isfinite_native_gate_original_owner_source")
    OI = decode(fixed(root,FIXED["owner_input"])[1])
    checked,owner_fact,unused = read_value(base,env,scope/"owner-source/source-report.json")
    need(checked["schema"] == "heptatorch.scalar-index-owner-repair.actual-source-admission.v1"
         and checked["status"] == "PASS_ACTUAL_SCALAR_INDEX_OWNER_CPYTHON_SOURCE_ONLY"
         and checked["source_input"] == FIXED["owner_input"]
         and checked["component"] == S["owner_component"]
         and checked["candidate_owner"] == S["owner_source"]
         and checked["actual_CPython"] is True and checked["primary_present"] is False
         and checked["complete_retention_errors"] == []
         and checked["complete_defined_functions"] == 4047
         and checked["complete_exported_functions"] == 4030
         and checked["unchanged_units"] == 63 and len(checked["complete_unit_routes"]) == 64
         and checked["portable_rejection_control_count"] == len(checked["complete_portable_rejections"]) == 9
         and checked["original_plan_pin_boundary_control_count"] ==
             len(checked["complete_original_plan_pin_boundary_controls"]) == 10
         and checked["source_classifier_control_count"] ==
             len(checked["complete_classifier_source_controls"]) == 76
         and checked["source_classifier_positive_count"] == 7
         and checked["source_classifier_fallback_count"] == 69
         and checked["actual_HIA_source_control_flow_interpreted"] is True
         and checked["source_helper_replies_are_explicit_fixtures"] is True,
         "complete current c7 Owner SOURCE controls precede every HIA stage")
    for field in ("actual_HIA_compiler","actual_native","actual_Torch",
                  "full_PyTorch_qualification","native_qualification_granted"):
        need(checked[field] is False,"Owner SOURCE-only scope " + field)
    need(checked["compiled_python_inputs"] == [item for item in OI["files"] if item["path"].endswith(".py")]
         and checked["compiled_python_input_count"] == len(checked["compiled_python_inputs"]),
         "all complete original Owner source programs compiled")
    rows = checked["complete_source_inputs"]
    need(checked["complete_source_input_count"] == len(rows) == len(OI["files"])
         and [row["pin"] for row in rows] == sorted(OI["files"],key=lambda item:item["path"]),
         "complete Owner physical input population")
    for row in rows:
        body,physical = owner.read_whole(root,row["pin"])
        need(physical == row["physical"],"same original Owner physical helper and complete file")
        env["inputs"].read(root/row["pin"]["path"],row["pin"])
    for name,item in checked["complete_saved_outputs"].items():
        path = scope/"owner-source"/name
        need(item["path"] == name and Path(name).name == name,
             "closed current Owner supplemental source result path")
        body,current = base.whole(path)
        need(identity(body) == {key:item[key] for key in ("blob_sha","bytes","sha256")},
             "whole current Owner graph/SSA/typed/probe result")
        env["inputs"].bind(path,current["identity"])
    return dict(finite=dict(fact=fact,status=report["status"],controls=17,files=588,Python=238),
                canonical=admission,
                owner=dict(fact=owner_fact,status=checked["status"],classifier_controls=76,
                           positive=7,fallback=69,portable_rejections=9,plan_pin_controls=10,
                           full_inputs=len(rows)),
                reports_read_completely=True,stdout_used_as_complete_report=False,
                source_only=True,actual_native=False,actual_Torch=False)


def outer_arguments(root,scope,command):
    return types.SimpleNamespace(repository=root,cwd=root,
        input=root/FIXED["outer_input"]["path"],input_sha256=FIXED["outer_input"]["sha256"],
        output=scope/"outer",command=["--",*command])


def preflight(args):
    root,scope,D,I,pin,S,P,base,custody,env,private,W = context(args)
    out = fresh(scope/"native-preflight")
    report = dict(schema="heptatorch.public-isfinite.native-preflight.v1",status="ENTERED",
        fixture=pin,public_source_fixture=D.SOURCE,outer_input=FIXED["outer_input"],
        program=identity(Path(__file__).resolve(strict=True).read_bytes()),
        actual_CPython=True,source_only=True,actual_native=False,actual_Torch=False,
        actual_HIA_compiler=False,Runtime_constructed=False,Owner_constructed=False,
        numerical_qualification_claimed=False,full_domain_qualification=False,
        original485_qualification_transferred=False,controls=[],complete_retention_errors=[])
    primary = None
    try:
        report["whole_current_source_gates"] = verify_source_results(root,scope,D,I,pin,S,base,custody,env)
        command = [str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B",
                   str(root/FIXED["driver"]["path"]),"collect","--repository",str(root),
                   "--fixture-sha256",pin["sha256"],"--output",str(scope/"qualification")]
        admitted = W.load_context(outer_arguments(root,scope,command))
        need(admitted[1] == command and admitted[2] == root and admitted[3] == scope/"outer"
             and admitted[4] == decode(fixed(root,FIXED["outer_input"])[1])
             and admitted[5]["selected_collector"] == admitted[4]["collectors"][0],
             "actual unchanged outer admission binds this exact driver, input and scope")
        report["controls"].append(dict(name="actual-original-outer-input-admission",status="PASS",
            collector_started=False,complete_selected=admitted[5]["selected_collector"]))
        changes = (
            ("wrong-fixture-digest",lambda a:a.command.__setitem__(a.command.index("--fixture-sha256")+1,"0"*64)),
            ("unbound-original-collector",lambda a:a.command.__setitem__(5,str(root/FIXED["owner_source"]["path"]))),
            ("overlapping-outputs",lambda a:setattr(a,"output",scope/"qualification")),
            ("wrong-complete-input-digest",lambda a:setattr(a,"input_sha256","0"*64)),
            ("wrong-collector-repository",lambda a:a.command.__setitem__(a.command.index("--repository")+1,str(scope))),
        )
        for name,change in changes:
            a = outer_arguments(root,scope,list(command))
            change(a)
            try:
                W.load_context(a)
            except ValueError as error:
                report["controls"].append(dict(name=name,status="PASS",rejected=True,
                    complete_error=complete_error(error),collector_started=False))
            else:
                raise ValueError("changed original outer admission accepted: "+name)
        with tempfile.TemporaryDirectory(prefix="isfinite-native-gate-",dir=out) as temporary:
            path = Path(temporary)/"complete.bin"
            original = b"complete stopped source fixture\x00\xff\n"
            fact = base.write_bytes(path,original)
            need(base.whole(path)[1] == fact and base.whole(path)[0] == original,
                 "actual source file full byte and physical readback")
            report["controls"].append(dict(name="actual-file-whole-readback",status="PASS",
                actual_file_IO=True,native_fixture=False,identity=identity(original)))
            path.write_bytes(original+b"changed")
            try:
                base.whole(path,fact["identity"])
            except (ValueError,AssertionError) as error:
                report["controls"].append(dict(name="actual-file-change-rejected",status="PASS",
                    actual_file_IO=True,rejected=True,complete_error=complete_error(error)))
            else:
                raise ValueError("changed actual file accepted by original whole reader")
        need(len(report["controls"]) == 8 and all(row["status"] == "PASS" for row in report["controls"]),
             "eight actual source admission/file controls; no numerical fixture")
        report["status"] = "PASS_CURRENT_SOURCE_AND_EIGHT_OUTER_FILE_CONTROLS_ONLY"
    except BaseException as error:
        primary = error
        report["complete_primary"] = complete_error(error)
    finally:
        try:
            report["complete_original_inputs_after"] = env["inputs"].finish()
        except BaseException as error:
            report["complete_retention_errors"].append(complete_error(error))
            if primary is None: primary = error
            else: primary.add_note("current source custody also failed: "+repr(error))
        report["primary_present"] = primary is not None
        if primary is not None: report["status"] = "FAIL_CURRENT_ISFINITE_NATIVE_PREFLIGHT"
        fact = base.write(out/"source-report.json",report)
        need(base.whole(fact["path"])[1] == fact,"whole current preflight result")
        gate = dict(schema="heptatorch.public-isfinite.native-preflight-gate.v1",
            status=report["status"],report=fact,controls=len(report["controls"]),
            complete_source_reports_read=primary is None,source_only=True,
            actual_native=False,actual_Torch=False,primary_present=primary is not None)
        base.write(out/"gate.json",gate)
    if primary is not None: raise primary
    print(json.dumps(gate,sort_keys=True),flush=True)


def stopped_process(value,phase,cwd,limit,cleanup):
    need(value["schema"] == "heptatorch.collector.outer-supervision.receipt.v1"
         and value["phase"] == phase and value["cwd"] == str(cwd)
         and value["status"] == "ORIGINAL_PROCESS_COMPLETED"
         and value["started"] is True and value["launch_attempted"] is True
         and value["timed_out"] is False and value["forced_cleanup"] is False
         and value["complete_primary"] is None and value["complete_cleanup_errors"] == []
         and value["complete_original_cleanup_errors"] == []
         and value["running_descendants_after_cleanup"] == []
         and value["stream_writer_tree_quiescent"] is True and value["exit_code"] == 0
         and 0 < value["execution_seconds"] <= limit and value["cleanup_seconds"] == cleanup
         and value["capture"] == "direct-regular-files"
         and value["original_environment_inherited"] is True
         and value["live_console_mirroring"] is False
         and value["pipe_EOF_assertion_applicable"] is False
         and value["full_PyTorch_qualification"] is False
         and value["numerical_verdict_inferred"] is False,
         "whole original stopped process and strict execution/cleanup boundary")
    need(value["termination_method"] == "original-exact-PID-starttime-and-pidfd-signals"
         and type(value["pid"]) is int and value["pid"] > 0
         and value["tracked_processes"],"complete original actual process ownership evidence")


def verify_outer(root,scope,W,base,env):
    out = scope/"outer"
    final,final_fact,unused = read_value(base,env,out/"outer-receipt.json")
    execution,execution_fact,unused = read_value(base,env,out/"execution-receipt.json")
    phase,phase_fact,unused = read_value(base,env,out/"phase-progress.json")
    stopped_process(execution,"original-collector",root,3600,30)
    extras = {"fixed_limits","elapsed_before_seal_seconds","complete_stream_sealing","elapsed_seconds"}
    need(set(final) == set(execution)|extras and phase == final
         and final["status"] == "PASS_BOUNDED_ORIGINAL_COLLECTOR_EXECUTION"
         and final["fixed_limits"] == W.LIMITS
         and all(final[key] == value for key,value in execution.items() if key != "status"),
         "entire saved execution, final outer receipt and final progress agree")
    command = final["argv"]
    loaded = W.load_context(outer_arguments(root,scope,command))
    need(loaded[1] == command and loaded[2] == root and loaded[3] == out
         and loaded[5] == final["fixed_context"]
         and loaded[5]["original_collector_output"] == str(scope/"qualification")
         and loaded[5]["selected_collector"] == loaded[4]["collectors"][0],
         "entire original selected driver/input/argv/cwd/source context re-admitted")
    need(len(command) == 34 and command[1:4] == ["-I","-S","-B"]
         and command[4] == str(root/FIXED["driver"]["path"]) and command[5] == "collect"
         and command[6::2] == ["--repository","--fixture-sha256","--output","--python",
            "--source-report","--dtype-package","--dtype-installation","--dtype-qualification",
            "--native-repository","--build","--source","--base-source","--original-native",
            "--active-native-sha256"],
         "closed complete actual collector CLI with all original custody arguments")
    # The closed argument sequence has fourteen flag/value pairs after the six-word prefix.
    need(W.option(command,"--build") == str(scope/"native")
         and W.option(command,"--source") == str(scope/"candidate-source")
         and W.option(command,"--source-report") == str(scope/"source-preflight/source-report.json")
         and W.option(command,"--original-native") == str(scope/"original-native-contract.json"),
         "one same-execution source/build/reference scope")
    source_copies = final["complete_actual_execution_sources"]
    need(set(source_copies) == {name for name,raw,fact in loaded[6]},
         "all three complete original outer execution sources")
    for name,body,physical in loaded[6]:
        row = source_copies[name]
        need(row["original"] == physical
             and Path(row["copy"]["path"]) == out/"actual-execution-sources"/name,
             "exact original and copied source paths")
        copied,actual = W.whole_small(row["copy"]["path"],row["copy"]["identity"])
        need(actual == row["copy"] and copied == body,"whole original source copy remains exact")
    copied_map,copied_fact,unused = read_value(base,env,out/"actual-execution-sources/complete-source-copies.json")
    need(copied_map == source_copies,"whole source-copy receipt")
    seal = final["complete_stream_sealing"]
    need(seal["status"] == "COMPLETE_ORIGINAL_RAW_STREAMS" and seal["complete_error"] is None,
         "complete raw stream sealing succeeded within original60 seconds")
    worker = seal["complete_process"]
    stopped_process(worker,"complete-stream-seal",out,47,9)
    saved_worker,saved_worker_fact,unused = read_value(base,env,out/"seal-worker/execution-receipt.json")
    need(saved_worker == worker and worker["fixed_context"] is None,
         "entire actual bounded stream-seal worker receipt")
    request,request_fact = W.whole_small(out/"complete-seal-request.json")
    need(worker["argv"] == [command[0],"-I","-S","-B",str(root/FIXED["outer_wrapper"]["path"]),
        "--seal-request",str(out/"complete-seal-request.json"),
        "--seal-request-sha256",request_fact["identity"]["sha256"]],
        "exact original complete-stream worker invocation")
    manifest_raw,manifest_fact = W.whole_small(out/"complete-stream-seal.json")
    manifest = W.decode(manifest_raw)
    need(seal["complete_manifest"] == dict(fact=manifest_fact,value=manifest)
         and manifest["schema"] == "heptatorch.collector.outer-supervision.complete-stream-seal.v1"
         and manifest["status"] == "COMPLETE_ORIGINAL_RAW_STREAMS"
         and manifest["complete_request"] == request_fact
         and manifest["raw_bytes_changed"] is False and manifest["full_PyTorch_qualification"] is False
         and set(manifest["complete_streams"]) == {"stdout","stderr"},
         "whole complete stream manifest and request are still unchanged")
    request_value = W.decode(request)
    need(request_value == dict(schema="heptatorch.collector.outer-supervision.seal-request.v1",
         wrapper=FIXED["outer_wrapper"],streams=[dict(name=name,path=str(out/("collector."+name)),
         physical=manifest["complete_streams"][name]["physical"]) for name in ("stdout","stderr")],
         output=str(out)),"whole exact original stream seal request")
    for name in ("stdout","stderr"):
        fact = manifest["complete_streams"][name]
        need(Path(fact["path"]) == out/("collector."+name)
             and W.stream_fact(Path(fact["path"]),fact["physical"]) == fact,
             "complete original raw stream read to EOF with unchanged physical identity")
        raw,current = base.whole(out/"seal-worker"/("collector."+name))
        need(raw == b"","original complete seal worker emitted no unaccounted stream output")
        env["inputs"].bind(Path(current["path"]),current["identity"])
    return dict(final=final_fact,execution=execution_fact,phase_progress=phase_fact,
                sealed_streams=manifest["complete_streams"],complete_seal_worker=saved_worker_fact,
                complete_source_copies=copied_fact,argv=command,complete_context=loaded[5])


def join(args):
    root,scope,D,I,pin,S,P,base,custody,env,private,W = context(args)
    out = fresh(scope/"joint")
    report = dict(schema="heptatorch.public-isfinite.complete-finite-native-joint.v1",status="ENTERED",
        fixture=pin,public_source_fixture=D.SOURCE,outer_input=FIXED["outer_input"],
        actual_CPython=True,actual_native_execution_by_join=False,actual_Torch_execution_by_join=False,
        source_predictions_used_as_oracle=False,original485_qualification_transferred=False,
        full_domain_qualification=False,canonical_installation_modified=False,
        complete_retention_errors=[],complete_child_readbacks=[],complete_comparison_readbacks=[])
    primary = None
    try:
        source_gates = verify_source_results(root,scope,D,I,pin,S,base,custody,env)
        prior,prior_fact,unused = read_value(base,env,scope/"native-preflight/source-report.json")
        need(prior["schema"] == "heptatorch.public-isfinite.native-preflight.v1"
             and prior["status"] == "PASS_CURRENT_SOURCE_AND_EIGHT_OUTER_FILE_CONTROLS_ONLY"
             and prior["fixture"] == pin and prior["public_source_fixture"] == D.SOURCE
             and prior["program"] == identity(Path(__file__).resolve(strict=True).read_bytes())
             and prior["whole_current_source_gates"] == source_gates
             and prior["primary_present"] is False and prior["complete_retention_errors"] == []
             and len(prior["controls"]) == 8 and all(row["status"] == "PASS" for row in prior["controls"])
             and prior["source_only"] is True and prior["actual_native"] is False
             and prior["actual_Torch"] is False and prior["actual_HIA_compiler"] is False,
             "this complete current preflight preceded actual numerical execution")
        custody.recorded_inputs(env,prior["complete_original_inputs_after"])
        report["complete_current_source_gates"] = source_gates
        report["complete_same_job_preflight"] = prior_fact
        report["complete_original_outer_readback"] = verify_outer(root,scope,W,base,env)
        qualification = scope/"qualification"
        collected,collected_fact,unused = read_value(base,env,qualification/"collection-report.json")
        need(collected["schema"] == "heptatorch.public-isfinite.actual-finite-collection.v1"
             and collected["status"] == "PASS_FINITE_ISFINITE316_AND158_COLD_WITH_ALL_ORIGINAL_CUSTODY"
             and collected["fixture"] == pin and collected["public_source_fixture"] == D.SOURCE
             and collected["candidate"] == I["candidate"] and collected["component"] == I["component"]
             and collected["plan"] == I["plan"] and collected["suite"] == I["programs"]["suite"]
             and collected["complete_driver_identity"] == {k:FIXED["driver"][k] for k in ("bytes","sha256","blob_sha")}
             and collected["common_build_fixture"] == I["common_build_fixture"]
             and collected["primary_present"] is False and collected["errors"] == []
             and collected["complete_retention_errors"] == []
             and collected["per_child_timeout_seconds"] == 600
             and collected["original_supervisor"] == P.ROLES["process"],
             "entire exact finite collector result, never its summary alone")
        for field in ("actual_Torch_in_collector","Tensor_methods_simulated","classification_in_Python",
                      "source_predictions_used_as_oracle","canonical_installation_modified",
                      "old_image_qualification_transferred","original485_qualification_transferred",
                      "full_domain_qualification","candidate_installation_admitted"):
            need(collected[field] is False,"exact finite collection boundary " + field)
        copied,copy_fact = collected["complete_candidate_copy"]["value"],collected["complete_candidate_copy"]["fact"]
        need(D.recheck_copy(base,env,copied,copy_fact) == collected["complete_package_retention"],
             "all26 original/replaced and3 added package files remain unchanged")
        modules,plan,originals = D.helpers(root,I,base,custody,env)
        journal = custody.module(env,root/I["original_journal"]["path"],"isfinite_joint_original_journal")
        wire = custody.module(env,root/I["wire_protocol"]["path"],"isfinite_joint_original_wire")
        observer,observer_inputs = P.initialize_observer(root,I)
        expected = (("torch","torch",None),("native-a","native","a"),("native-b","native","b"))
        need(len(collected["complete_processes"]) == 3
             and [row["name"] for row in collected["complete_processes"]] == [row[0] for row in expected],
             "all three complete child populations exactly once")
        accepted = {}
        for row,(name,backend,side) in zip(collected["complete_processes"],expected):
            directory,child_out = qualification/"processes"/name,qualification/"children"/name
            need(row["backend"] == backend and row["side"] == side
                 and row["status"] == "PASS_COMPLETE_ACTUAL_CHILD_AND_ALL_READBACK",
                 "every actual child succeeded before independent replay")
            receipt,receipt_fact,unused = read_value(base,env,directory/"runner.json")
            need(receipt == row["complete_original_supervisor"],"whole original supervisor return")
            argv = row["argv"]
            flags = ["-I","-B"] if backend == "torch" else ["-I","-S","-B"]
            want = [argv[0],*flags,str(root/FIXED["driver"]["path"]),"child","--repository",str(root),
                    "--fixture-sha256",pin["sha256"],"--backend",backend,"--output",str(child_out)]
            if side is not None:
                want += ["--side",side,"--candidate-manifest",copy_fact["path"],
                         "--candidate-sha256",copy_fact["identity"]["sha256"]]
            expected_python = (W.option(report["complete_original_outer_readback"]["argv"],"--python")
                               if backend == "torch" else report["complete_original_outer_readback"]["argv"][0])
            need(argv == want and argv[0] == expected_python,
                 "complete original child CLI and exact isolated/source-bound interpreter")
            need(P.verify_process(base,custody,env,directory,receipt,argv,root) == row["complete_streams"],
                 "actual original supervisor and both complete byte streams reverified")
            retained,retained_fact,unused = read_value(base,env,row["complete_available_outputs"]["path"],
                                                       row["complete_available_outputs"])
            need(base.encode(P.preserve_child_outputs(base,directory,child_out,backend == "torch")) ==
                 base.encode(retained),"all original saved available output values re-read unchanged")
            observed,replayed,data = D.validate_actual_child(P,base,custody,env,private,root,I,pin,S,
                copied,copy_fact,modules,plan,originals,name,backend,side,directory,child_out,
                receipt,argv,journal,wire,observer)
            saved,saved_fact,unused = read_value(base,env,row["complete_independent_child_readback"]["path"],
                                                row["complete_independent_child_readback"])
            need(base.encode(saved) == base.encode(replayed),"whole original child replay agrees independently")
            frozen,frozen_fact,unused = read_value(base,env,row["complete_process_result"]["path"],
                                                  row["complete_process_result"])
            need(frozen == {key:value for key,value in row.items() if key != "complete_process_result"},
                 "whole final per-child result was retained without later mutation")
            accepted[name] = dict(suite=observed,readback=replayed,data=data)
            report["complete_child_readbacks"].append(dict(name=name,child=saved_fact,
                independently_replayed=True,complete_available=retained_fact,process=receipt_fact))
        pairs = (("native-a-reference","native-a","torch",False),
                 ("native-b-reference","native-b","torch",False),
                 ("native-cold-consistency","native-a","native-b",True))
        need(len(collected["complete_comparison_reports"]) == 3
             and [row["name"] for row in collected["complete_comparison_reports"]] == [r[0] for r in pairs],
             "all complete numerical and cold comparisons retained")
        for row,(name,left,right,cold) in zip(collected["complete_comparison_reports"],pairs):
            comparison = modules["suite"].compare_complete(base,accepted[left]["suite"],accepted[right]["suite"],
                accepted[left]["data"],accepted[right]["data"],plan,cold=cold)
            saved,saved_fact,saved_raw = read_value(base,env,qualification/("comparison-"+name+".json"),row["file"])
            need(saved_raw == base.encode(comparison)
                 and comparison["status"] == "PASS_ALL158_COMPLETE_STRICT_PUBLIC_ISFINITE_COMPARISONS"
                 and comparison["comparison_count"] == len(comparison["complete_comparisons"]) == 158
                 and all(item["equal"] for item in comparison["complete_comparisons"])
                 and row["comparison_count"] == 158 and row["status"] == comparison["status"]
                 and row["all_complete_strict_equal"] is True,
                 "complete unchanged raw-byte numerical comparison replay with no tolerance")
            report["complete_comparison_readbacks"].append(dict(name=name,file=saved_fact,
                complete_compared_rows=158,full_saved_body_equal=True))
        required = dict(actual_fixed_Torch_children=1,actual_native_children=2,
            actual_original_public_recipes_per_call_form=79,actual_public_call_forms=["tensor","functional"],
            actual_native_reference_comparisons=316,actual_native_cold_consistency_checks=158,
            actual_complete_empty_Owner_checks=318,actual_complete_native_checkpoint_replays=1582)
        need(all(collected[key] == value for key,value in required.items()),
             "all finite totals are backed by the complete accepted rows")
        bindings = [accepted[name]["readback"]["complete_actual_binding"] for name in ("native-a","native-b")]
        need(bindings == collected["complete_actual_bindings"] and
             [row["cold_side"] for row in bindings] == ["a","b"],
             "two original independently closed native cold sessions")
        custody.recorded_inputs(env,collected["complete_original_inputs_after"])
        report["complete_original_observer_inputs_after"] = observer_inputs.recheck()
        report.update(required)
        report["complete_collection"] = collected_fact
        report["complete_actual_bindings"] = bindings
        report["status"] = "PASS_COMPLETE_FINITE_ISFINITE316_158COLD_318EMPTY_1582CHECKPOINTS"
    except BaseException as error:
        primary = error
        report["complete_primary"] = complete_error(error)
    finally:
        try: report["complete_original_inputs_after"] = env["inputs"].finish()
        except BaseException as error:
            report["complete_retention_errors"].append(complete_error(error))
            if primary is None: primary = error
            else: primary.add_note("joint custody also failed: "+repr(error))
        report["primary_present"] = primary is not None
        if primary is not None: report["status"] = "FAIL_COMPLETE_FINITE_ISFINITE_JOINT"
        fact = base.write(out/"report.json",report)
        need(base.whole(fact["path"])[1] == fact,"whole independent final joint result retained")
        base.write(out/"gate.json",dict(status=report["status"],report=fact,
            actual_native_reference_comparisons=report.get("actual_native_reference_comparisons"),
            actual_native_cold_consistency_checks=report.get("actual_native_cold_consistency_checks"),
            actual_complete_empty_Owner_checks=report.get("actual_complete_empty_Owner_checks"),
            actual_complete_native_checkpoint_replays=report.get("actual_complete_native_checkpoint_replays"),
            full_domain_qualification=False,original485_qualification_transferred=False,
            primary_present=primary is not None))
    if primary is not None: raise primary
    print(json.dumps(dict(status=report["status"],native_reference_comparisons=316,
        native_cold_consistency_checks=158,empty_Owner_checks=318,checkpoints=1582,
        full_domain_qualification=False),sort_keys=True),flush=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode",choices=("preflight","join"))
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--scope",type=Path,required=True)
    parser.add_argument("--program-sha256",required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize,"actual unchanged isolated CPython3.12")
    {"preflight":preflight,"join":join}[args.mode](args)


if __name__ == "__main__":
    main()
