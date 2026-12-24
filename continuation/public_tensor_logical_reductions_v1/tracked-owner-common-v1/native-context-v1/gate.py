#!/usr/bin/env python3
"""Supervise the complete isolated F64 no-AD mean native build process."""

BUILD_SCOPE = "CURRENT_SAME_JOB_SOURCE_REQUIRED_SUPERVISED_BUILD_ONLY"

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

PREFIX="continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/"
SUPERVISOR={"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
FIXED_CONTEXT_BRIDGE = json.loads("{\"path\":\"continuation/current_job_supervised_context_v1/context_bridge.py\",\"blob_sha\":\"9df5bfdc81669ae450016ddbb8729c11fb785349\",\"bytes\":27137,\"sha256\":\"1893fabd9931960c11afd80baf9871f0cf1e0fa88bdef8b16ea141d26279afd9\"}")
FIXED_CONTEXT_REQUEST = json.loads("{\"path\":\"continuation/current_job_supervised_context_v1/context_request.py\",\"blob_sha\":\"2010c38663a85fdf9c8ee692094a0fe224f169cc\",\"bytes\":17831,\"sha256\":\"c0ebdc7f039ed62469f71432d51ac7910468911285fed951790f3f21b62c7fdc\"}")
STATUSES={"build":"PASS_LOGICAL_TRACKED_COMMON_OWNER_TWO_COLD_AND_ORIGINAL_PROBE_PREPARATION"}

def need(ok,label):
    if not ok:
        raise AssertionError("F64 no-AD mean outer build gate: "+label)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

def decode(raw):
    def object_pairs(pairs):
        result={}
        for key,value in pairs:
            need(key not in result,"no duplicate JSON object key")
            result[key]=value
        return result
    def nonfinite(value):
        raise ValueError("non-finite JSON constant "+value)
    return json.loads(raw,object_pairs_hook=object_pairs,parse_constant=nonfinite)

def physical(path):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path and path.is_file()
        and not path.is_symlink(),"canonical complete regular file "+str(path))
    def fact(info):
        return dict(device=info.st_dev,inode=info.st_ino,mode=info.st_mode,
                    links=info.st_nlink,size=info.st_size,
                    mtime_ns=info.st_mtime_ns,ctime_ns=info.st_ctime_ns)
    before=fact(path.stat())
    raw=path.read_bytes()
    need(fact(path.stat())==before and len(raw)==before["size"],"whole file stable during read "+str(path))
    return raw,dict(path=str(path),identity=identity(raw),stat=before)

def fixed(root,pin):
    need(isinstance(pin,dict) and type(pin.get("path")) is str,"whole fixed source pin")
    path=Path(pin["path"])
    need(not path.is_absolute() and path.as_posix()==pin["path"] and path.parts and all(x not in (".","..") for x in path.parts),
         "canonical repository relative input")
    raw,fact=physical(root/path)
    need(all(type(pin.get(k)) is type(fact["identity"][k]) and pin[k]==fact["identity"][k]
             for k in ("bytes","sha256","blob_sha")),"whole source three identities "+pin["path"])
    return raw,fact

def module_from_raw(raw,path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    need(spec is not None and spec.loader is not None,"original module spec")
    module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def error_record(error):
    return dict(type=type(error).__name__,message=str(error),
                traceback="".join(traceback.format_exception(error)))

def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode("utf-8")
    with Path(path).open("xb") as stream:
        stream.write(raw)
    reread,fact=physical(path)
    need(reread==raw and decode(reread)==value,"complete gate report write and readback")
    return fact

def bind_terminal(directory,receipt,argv,report):
    saved_raw,saved_fact=physical(directory/"runner.json")
    saved=decode(saved_raw)
    if receipt is not None:
        need(saved==receipt,"entire original supervisor returned and saved receipt")
    result=dict(complete_original_receipt=saved,complete_original_receipt_fact=saved_fact,complete_streams={})
    for name in ("stdout","stderr"):
        raw,fact=physical(directory/("runner."+name))
        need(type(saved[name+"_bytes"]) is int and len(raw)==saved[name+"_bytes"]
             and hashlib.sha256(raw).hexdigest()==saved[name+"_sha256"],
             "entire original "+name+" stream")
        result["complete_streams"][name]=fact
    report["complete_supervised_terminal"]=result
    return result

def require_success(saved,argv,budget):
    need(saved["argv"]==argv and type(saved["timeout_seconds"]) is int and saved["timeout_seconds"]==budget,
         "exact original process command and phase budget")
    need(saved["started"] is True and saved["stdout_EOF"] is True and saved["stderr_EOF"] is True
         and saved["forced_cleanup"] is False and saved["stderr_mirrored"] is True
         and not saved.get("timed_out") and not saved.get("execution_error")
         and type(saved["exit_code"]) is int and saved["exit_code"]==0
         and saved["cleanup_errors"]==[] and saved["running_descendants_after_cleanup"]==[]
         and saved["terminated_process_groups"]==[]
         and saved["termination_method"]=="exact-PID-starttime-and-pidfd-signals",
         "unchanged full original EOF zero-exit and process cleanup predicates")

def observed_pair(value):
    need(type(value) is dict and type(value.get("bytes")) is int and value["bytes"]>0
         and type(value.get("sha256")) is str and len(value["sha256"])==64
         and all(x in "0123456789abcdef" for x in value["sha256"]),"whole observed bytes and SHA256")
    return dict(bytes=value["bytes"],sha256=value["sha256"])

def validate_build_directory(directory,fixture_identity,outer):
    raw,fact=physical(directory/"result.json")
    result=decode(raw)
    need(result["schema"]=="heptatorch.public-logical-reductions.tracked-common.actual-build.v1"
         and result["status"]==STATUSES["build"]
         and result["fixture_input"]==observed_pair(fixture_identity)
         and result["native_application_executed"] is False
         and result["historical_native_qualification_transferred"] is False
         and result["original_production_owners_unchanged"] is False
         and result["exact_owner_successor_verified"] is True
         and result["owner_component"] == {"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"0fff0a64173adfeb64a5fe7f42c738d2d4a2efc8","bytes":83478,"sha256":"cb53df7f677ba5c7f382ce80fc2618562503cc8e7a2131b11961f90617e53159"}
         and result["all63_predecessor_non_owner_units_unchanged"] is True
         and result["error"] is None
         and result["complete_inputs_after"]==result["complete_inputs"],
         "whole successful SOURCE-bound build and original Owner preparation")
    need(type(result["actual_cold_processes"]) is int and result["actual_cold_processes"]==130
         and len(result["cold"])==2 and len(result["private_probe_preparation_processes"])==2,
         "all130 cold compiler processes and two separate original Owner preparation processes")
    image=observed_pair(result["image"])
    need(image["bytes"]<=16777216 and all(row["image"]==image for row in result["cold"]),
         "two cold images equal exact complete image16")
    reads=[]
    for ordinal,side in enumerate(("a","b")):
        cold=directory/"cold"/side
        build_raw,build_fact=physical(cold/"build.json")
        built=decode(build_raw)
        need(observed_pair(build_fact["identity"])==result["cold"][ordinal]["build"]
             and built["status"]=="PASS_NATIVE_BUILD_ONLY" and built["all_inputs_unchanged"] is True
             and built["functions"]==4019 and built["units_planned"]==64
             and len(built["units"])==64 and len(built["processes"])==65,
             "whole original65-process64-unit cold report "+side)
        image_raw,image_fact=physical(cold/"heptatorch")
        need(observed_pair(image_fact["identity"])==image
             and image_raw[:6]==b"\x7fELF\x02\x01"
             and built["native_bytes"]==image["bytes"] and built["native_sha256"]==image["sha256"],
             "complete actual cold ELF image readback "+side)
        reads.append(dict(side=side,complete_build_report=dict(fact=build_fact,value=built),
                          complete_image=image_fact))
    for row in result["private_probe_preparation_processes"]:
        need(row["started"] is True and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and type(row["exit_code"]) is int and row["exit_code"]==0
             and not row.get("timed_out") and not row.get("error")
             and row["stderr"]==dict(bytes=0,sha256=hashlib.sha256(b"").hexdigest()),
             "complete original Owner preparation tool process")
    old=outer.get("complete_build_input")
    current=dict(fact=fact,value=result,complete_cold_readbacks=reads)
    need(old is None or old==current,"entire successful build unchanged between validation reads")
    outer["complete_build_input"]=current
    return result

def validate_child(phase,result,args,fixture,fixture_identity,outer):
    need(phase=="build","this independent outer gate only supervises actual compilation")
    built=validate_build_directory(args.output.absolute(),fixture_identity,outer)
    need(result==built,"complete build child return equals physical successful build")
    need(result["current_build_source_authorization"]==outer["current_build_source_authorization"],
         "complete child current SOURCE authorization equals this independent outer gate")
    outer["candidate_application_executed"]=False
    outer["native_fixture_qualification_granted"]=False

def historical_process(value):
    need(type(value) is dict and set(value) == {
        "pid", "parent_pid", "start_ticks", "cwd", "executable", "argv"},
        "closed saved original producer process")
    need(type(value["pid"]) is type(value["parent_pid"]) is type(value["start_ticks"]) is int
         and value["pid"] > 1 and value["parent_pid"] >= 1 and value["start_ticks"] > 0
         and type(value["argv"]) is list and len(value["argv"]) >= 5
         and all(type(part) is str and part and "\0" not in part for part in value["argv"]),
         "exact complete historical process fields without a new-reader PID")
    for key in ("cwd", "executable"):
        path = Path(value[key])
        need(path.is_absolute() and path.resolve(strict=True) == path,
             "canonical saved original process path")
    return value


def current_context_modules(root):
    bridge_raw, bridge_fact = fixed(root, FIXED_CONTEXT_BRIDGE)
    request_raw, request_fact = fixed(root, FIXED_CONTEXT_REQUEST)
    bridge = module_from_raw(bridge_raw, root / FIXED_CONTEXT_BRIDGE["path"], "common_build_complete_context_bridge")
    request = module_from_raw(request_raw, root / FIXED_CONTEXT_REQUEST["path"], "common_build_complete_context_request")
    return bridge, request, bridge_fact, request_fact


def common_context_sources(root, fixture, fixture_raw):
    pins = dict(bridge=fixture["dependencies"]["current_context_bridge"],
        context_request=fixture["dependencies"]["current_context_request"],
        supervisor=SUPERVISOR, gate=fixture["programs"]["gate"], build=fixture["programs"]["build"],
        fixture=dict(path=PREFIX + "fixture-input.json", **identity(fixture_raw)),
        source_guard=fixture["dependencies"]["current_build_source_gate"])
    need(pins["bridge"] == FIXED_CONTEXT_BRIDGE and pins["context_request"] == FIXED_CONTEXT_REQUEST,
         "both exact complete readonly context modules")
    return {name: dict(pin, path=str(root / pin["path"])) for name,pin in pins.items()}


def read_stopped_build_context(report, argv, original_receipt, *, supervised_context=None):
    """Read the complete stopped common bridge; caller process evidence is not returned."""
    need(type(report) is dict and report["phase"] == "build"
         and report["status"] == "PASS_LOGICAL_TRACKED_COMMON_OWNER_SUPERVISED_BUILD"
         and report["primary_present"] is False and report["complete_retention_errors"] == []
         and report["argv"] == argv and report["original_supervisor"] == SUPERVISOR
         and report["process_seconds"] == 1800,
         "complete successful original common outer report for stopped-context readback")
    root = Path(__file__).resolve(strict=True).parents[4]
    B, R, bridge_fact, request_module_fact = current_context_modules(root)
    if supervised_context is None:
        fields = {key: os.environ[key] for key in B.CONTEXT_FIELDS}
    else:
        current = R.verify_request(supervised_context)
        fields = dict(current["context"])
    need(set(fields) == set(B.CONTEXT_FIELDS)
         and all(type(value) is str and value and "\0" not in value for value in fields.values()),
         "all fourteen current actual fields independently bound for historical context")
    root_expected = Path(fields["GITHUB_WORKSPACE"]) / ".native-active"
    need(root == root_expected and root.resolve(strict=True) == root,
         "complete stopped common gate still belongs to its exact active checkout")
    gate_directory = Path(fields["UNION_SCOPE"]) / "native/build-gate"
    build_directory = Path(fields["UNION_SCOPE"]) / "native/build"
    fixed_record_path = gate_directory / "parent-context/record.json"
    fixed_request_path = gate_directory / "parent-context/request.json"
    context = report["current_supervised_context"]
    need(type(context) is dict and set(context) == {
        "record", "request", "complete_parent_verification", "complete_parent_verification_after"},
         "closed complete original common parent context witness")
    record_pin, request_pin = context["record"], context["request"]
    B.checked_pin(record_pin, absolute=True)
    B.checked_pin(request_pin, absolute=True)
    need(record_pin["path"] == str(fixed_record_path) and request_pin["path"] == str(fixed_request_path),
         "exact current run original common readonly context paths")
    saved_request, request_fact = B.readonly_record(request_pin)
    R.request_value(saved_request, request_pin["path"])
    record, record_fact = B.readonly_record(record_pin)
    fixture_raw, fixture_fact = physical(root / PREFIX / "fixture-input.json")
    fixture = decode(fixture_raw)
    need(B.same_value(report["complete_fixture_identity"], fixture_fact)
         and report["fixture_sha256"] == identity(fixture_raw)["sha256"]
         and B.same_value(report["own_pin"], fixture["programs"]["gate"]),
         "whole original gate fixture and own source binding")
    own_raw, own_fact = fixed(root, fixture["programs"]["gate"])
    need(own_raw == Path(__file__).read_bytes(), "entire actual stopped-context reader gate body")
    sources = common_context_sources(root, fixture, fixture_raw)
    source_facts = B.checked_sources(sources)
    expected_request = dict(schema=R.SCHEMA, request_path=str(fixed_request_path), record=record_pin,
        producer_root=str(root), producer_pin=fixture["programs"]["gate"],
        purpose="common-build", sources=sources)
    need(B.same_value(saved_request, expected_request), "every complete original production request field")
    need(type(record) is dict and set(record) == {
        "schema", "purpose", "record_path", "producer_root", "producer_pin", "producer",
        "selected_context_fields", "sources", "children", "authority",
        "actual_environment_modified", "unselected_parent_environment_retained", "original_supervisor_unchanged"},
         "closed entire historical common parent record")
    producer = record["producer"]
    need(type(producer) is dict and set(producer) == {"process", "program", "interpreter", "context"}
         and B.same_value(producer["context"], fields),
         "saved producer has exactly the independently verified current fourteen fields")
    parent_process = historical_process(producer["process"])
    script, script_offset = B.argv_program(parent_process)
    need(parent_process["cwd"] == str(root)
         and script == root / fixture["programs"]["gate"]["path"]
         and parent_process["argv"][1:script_offset] == ["-I", "-S", "-B"]
         and B.same_value(producer["program"], source_facts["gate"]["fact"]),
         "whole historical original common producer command and current program")
    unused, interpreter_fact = B.whole(parent_process["executable"])
    need(B.same_value(producer["interpreter"], interpreter_fact),
         "entire original common producer interpreter still unchanged")
    tail = parent_process["argv"][script_offset + 1:]
    need(tail and tail[0] == "build" and len(tail[1:]) % 2 == 0,
         "complete original common parent argument pairs")
    arguments = {}
    for index in range(1, len(tail), 2):
        key, value = tail[index:index+2]
        need(key not in arguments and key.startswith("--"), "one exact original parent argument")
        arguments[key] = value
    names = ("base-source", "source", "compiler", "session-linker", "runtime-linker", "runtime-tool-report")
    need(set(arguments) == {"--repository", "--fixture", "--fixture-sha256", "--child-report",
                            "--active-native-sha256", "--output", "--gate-output"}
                          | {"--" + name for name in names}
         and arguments["--repository"] == str(root)
         and arguments["--fixture"] == str(root / PREFIX / "fixture-input.json")
         and arguments["--fixture-sha256"] == fixture_fact["identity"]["sha256"]
         and arguments["--child-report"] == "result.json"
         and arguments["--output"] == str(build_directory)
         and arguments["--gate-output"] == str(gate_directory),
         "all complete original common producer arguments and exact job output paths")
    expected_argv = [parent_process["executable"], "-I", "-S", "-B", sources["build"]["path"],
                     "--fixture-sha256", arguments["--fixture-sha256"],
                     "--active-native-sha256", arguments["--active-native-sha256"]]
    for name in names:
        expected_argv += ["--" + name, arguments["--" + name]]
    expected_argv += ["--output", str(build_directory),
        "--parent-context-record", record_pin["path"], "--parent-context-record-sha256", record_pin["sha256"],
        "--parent-context-request", request_pin["path"], "--parent-context-request-sha256", request_pin["sha256"]]
    need(B.same_value(argv, expected_argv), "every exact original build argument and both whole readonly context identities")
    template_argv = list(expected_argv)
    template_argv[-5] = B.RECORD_SHA_TOKEN
    template_argv[-1] = B.FILE_SHA_PREFIX + "request}"
    template = dict(role="common-build", argv=template_argv, cwd=str(root), program="build",
                    dynamic_files=dict(request=str(fixed_request_path)))
    need(B.same_value(B.checked_children([template], record_pin["path"], source_facts), [template]),
         "whole exact original clean-supervisor child template")
    expected_record = dict(schema=B.SCHEMA, purpose="common-build", record_path=str(fixed_record_path),
        producer_root=str(root), producer_pin=fixture["programs"]["gate"], producer=producer,
        selected_context_fields=list(B.CONTEXT_FIELDS), sources=source_facts, children=[template],
        authority=dict(B.AUTHORITY), actual_environment_modified=False,
        unselected_parent_environment_retained=False, original_supervisor_unchanged=True)
    need(B.same_value(record, expected_record), "entire readonly original common parent record")
    expanded_template, expanded_argv, dynamic = B.expanded_child(record, record_pin, "common-build")
    need(B.same_value(expanded_template, template) and B.same_value(expanded_argv, argv)
         and B.same_value(dynamic, dict(request=request_fact)),
         "whole original common request argument expansion and retained physical identity")
    scope = R.checked_scope(B, saved_request, dict(context=fields))
    shared = dict(request=dict(pin=request_pin, fact=request_fact),
        record=dict(pin=record_pin, fact=record_fact), producer=producer, sources=source_facts, scope=scope)
    parent_bridge = dict(schema=B.SCHEMA + ".verified", status="PASS_ACTUAL_PARENT_CONTEXT_ONLY",
        context=fields, record=dict(pin=record_pin, fact=record_fact), producer=producer,
        consumer=dict(producer, initial_environment=None), role="parent", sources=source_facts,
        child_template=None, authority=dict(B.AUTHORITY))
    expected_parent = dict(schema=R.SCHEMA + ".verified", status="PASS_COMPLETE_PRODUCTION_PARENT_CONTEXT_ONLY",
        context=fields, shared=shared, process=parent_bridge["consumer"], role="parent",
        complete_bridge_verification=parent_bridge, authority=dict(B.AUTHORITY))
    need(B.same_value(context["complete_parent_verification"], expected_parent)
         and B.same_value(context["complete_parent_verification_after"], expected_parent),
         "every original parent request verification field before and after construction")
    terminal_report = {}
    terminal = bind_terminal(gate_directory / "process", original_receipt, argv, terminal_report)
    need(B.same_value(terminal, report["complete_supervised_terminal"]),
         "entire original common supervisor result and both saved raw streams")
    require_success(terminal["complete_original_receipt"], argv, 1800)
    receipt = terminal["complete_original_receipt"]
    child_raw, child_fact = physical(build_directory / "result.json")
    child = decode(child_raw)
    need(B.same_value(report["complete_child_report"], dict(fact=child_fact, value=child))
         and child["status"] == STATUSES["build"]
         and B.same_value(child["current_build_source_authorization"], report["current_build_source_authorization"]),
         "entire original common child report and unchanged stable build authorization")
    child_context = child["current_supervised_context"]
    need(type(child_context) is dict and set(child_context) == {
        "record", "request", "complete_child_verification", "complete_child_verification_after"}
         and B.same_value(child_context["record"], record_pin)
         and B.same_value(child_context["request"], request_pin),
         "same whole readonly original parent record and request consumed by build child")
    verified = child_context["complete_child_verification"]
    process = historical_process(verified["process"]["process"])
    tracked = [row for row in receipt["tracked_processes"] if row["pid"] == process["pid"]]
    need(type(receipt["pid"]) is int and process["pid"] == receipt["pid"]
         and process["parent_pid"] == parent_process["pid"] and len(tracked) == 1
         and type(tracked[0]["start_ticks"]) is int
         and tracked[0]["start_ticks"] == process["start_ticks"] >= parent_process["start_ticks"]
         and all(type(tracked[0][key]) is int for key in ("pid", "ppid", "start_ticks", "process_group", "session"))
         and tracked[0]["ppid"] == parent_process["pid"]
         and tracked[0]["process_group"] == tracked[0]["session"] == process["pid"]
         and process["argv"] == argv and process["cwd"] == str(root)
         and process["executable"] == parent_process["executable"],
         "actual original supervised child PID, start time, parent, full argv, cwd and executable")
    child_consumer = dict(process=process, program=source_facts["build"]["fact"],
        interpreter=interpreter_fact, initial_environment=dict(B.BASE_ENVIRONMENT))
    child_bridge = dict(parent_bridge, consumer=child_consumer, role="common-build",
        child_template=dict(template=template, expanded_argv=argv, complete_dynamic_files=dynamic))
    expected_child = dict(expected_parent, process=child_consumer, role="common-build",
                          complete_bridge_verification=child_bridge)
    need(B.same_value(verified, expected_child)
         and B.same_value(child_context["complete_child_verification_after"], expected_child),
         "entire original BASE3 child request and live-parent verification before and after both cold builds")
    need(B.same_value(B.readonly_record(record_pin), (record, record_fact))
         and B.same_value(B.readonly_record(request_pin), (saved_request, request_fact))
         and B.same_value(B.checked_sources(sources), source_facts)
         and B.same_value(physical(build_directory / "result.json")[1], child_fact),
         "all original readonly context, sources and child report unchanged through stopped readback")
    for before in report["source_inputs"]:
        need(B.same_value(physical(Path(before["path"]))[1], before), "complete original common gate input still unchanged")
    need(B.same_value(report["complete_source_inputs_after"], report["source_inputs"]),
         "entire saved common gate input readback equal its original before population")
    return dict(schema="heptatorch.tracked-common.complete-stopped-build-context.v1",
        status="PASS_COMPLETE_STOPPED_COMMON_BUILD_CONTEXT_ONLY",
        current_public_context=fields, original_parent_record=dict(pin=record_pin,fact=record_fact,value=record),
        original_request=dict(pin=request_pin,fact=request_fact,value=saved_request),
        original_parent_verification=expected_parent, original_child_verification=expected_child,
        complete_original_supervised_terminal=terminal, complete_original_child_report=child_fact,
        complete_original_source_inputs=report["source_inputs"],
        complete_original_source_inputs_after=report["complete_source_inputs_after"],
        current_consumer_PID_included=False, stopped_parent_required_live=False,
        actual_native_application=False, numerical_qualification_granted=False,
        full_PyTorch_qualification=False)


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("phase",choices=("build",))
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--fixture",type=Path,required=True)
    parser.add_argument("--fixture-sha256",required=True)
    parser.add_argument("--child-report",required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--gate-output",type=Path,required=True)
    parser.add_argument("--active-native-sha256")
    for name in ("base-source","source","compiler","session-linker","runtime-linker","runtime-tool-report"):
        parser.add_argument("--"+name,type=Path)
    args=parser.parse_args()
    root=args.repository.absolute()
    need(root.resolve(strict=True)==root and Path.cwd().resolve(strict=True)==root
         and root==Path(__file__).resolve(strict=True).parents[4],"exact repository and original process cwd")
    need(len(args.fixture_sha256)==64 and all(x in "0123456789abcdef" for x in args.fixture_sha256),
         "complete caller fixture SHA256")
    need(args.child_report=="result.json",
         "exact original child report filename for phase")
    output=args.output.absolute()
    gate=args.gate_output.absolute()
    need(gate.parent.resolve(strict=True)==gate.parent and not gate.exists()
         and not gate.is_symlink(),"fresh canonical outer gate directory")
    need(output.parent.resolve(strict=True)==output.parent and not output.exists()
         and not output.is_symlink() and output!=gate,"fresh separate canonical child output")
    gate.mkdir()
    budget=1800
    process_dir=gate/"process"
    process_dir.mkdir()
    report=dict(schema="heptatorch.public-logical-reductions.tracked-common.complete-supervised-build.v1",phase=args.phase,
        status="ENTERED",fixture_sha256=args.fixture_sha256,original_supervisor=SUPERVISOR,
        process_seconds=budget,actual_CPython=True,actual_native=False,actual_Torch=False,
        numeric_qualification=False,full_PyTorch_qualification=False,
        source_inputs=[],complete_retention_errors=[])
    primary=None
    retained=[]
    receipt=None
    argv=None
    child_report_path=output/args.child_report
    try:
        fixture_path=args.fixture.absolute()
        need(fixture_path.resolve(strict=True)==fixture_path
             and fixture_path==root/PREFIX/"fixture-input.json","fixed fixture under isolated candidate prefix")
        fixture_raw,fixture_fact=physical(fixture_path)
        need(fixture_fact["identity"]["sha256"]==args.fixture_sha256,"complete fixture caller digest")
        fixture=decode(fixture_raw)
        need(type(fixture) is dict and fixture.get("schema")=="heptatorch.public-logical-reductions.tracked-common.native-fixture-input.v1"
             and fixture.get("status")=="PENDING_ACTUAL_SOURCE_AND_NATIVE","complete fixed isolated fixture object")
        admission_pin=fixture["dependencies"]["current_build_source_gate"]
        admission_raw,admission_fact=fixed(root,admission_pin)
        admission=module_from_raw(admission_raw,root/admission_pin["path"],"current_common_build_SOURCE_admission")
        report["current_build_source_authorization"]=admission.require_current_source(root,fixture,fixture_raw)
        retained.append(admission_fact)
        report["complete_fixture_identity"]=fixture_fact
        retained.append(fixture_fact)
        own_pin=fixture["programs"]["gate"]
        need(own_pin["path"]==PREFIX+"gate.py","fixed own gate role")
        own_raw,own_fact=fixed(root,own_pin)
        need(root/own_pin["path"]==Path(__file__).resolve(strict=True),"actual outer gate is fixed fixture body")
        report["own_pin"]=own_pin
        retained.append(own_fact)
        child_pin=fixture["programs"][args.phase]
        need(child_pin["path"]==PREFIX+args.phase+".py","fixed child phase role")
        child_raw,child_fact=fixed(root,child_pin)
        compile(child_raw,str(root/child_pin["path"]),"exec",dont_inherit=True,optimize=0)
        retained.append(child_fact)
        supervisor_raw,supervisor_fact=fixed(root,SUPERVISOR)
        retained.append(supervisor_fact)
        supervisor=module_from_raw(supervisor_raw,root/SUPERVISOR["path"],"nested_original_process_supervisor")
        interpreter=Path(sys.executable).resolve(strict=True)
        argv=[str(interpreter),"-I","-S","-B",str(root/child_pin["path"]),
              "--fixture-sha256",args.fixture_sha256]
        need(type(args.active_native_sha256) is str and len(args.active_native_sha256)==64
             and all(x in "0123456789abcdef" for x in args.active_native_sha256),
             "whole active native contract SHA256")
        argv+=["--active-native-sha256",args.active_native_sha256]
        for name in ("base-source","source","compiler","session-linker","runtime-linker","runtime-tool-report"):
            path=getattr(args,name.replace("-","_"))
            need(path is not None,"required actual build input "+name)
            path=path.absolute()
            need(path.resolve(strict=True)==path,"canonical actual build input "+name)
            argv+=["--"+name,str(path)]
        argv+=["--output",str(output)]
        B,R,bridge_fact,request_module_fact=current_context_modules(root)
        retained.extend([bridge_fact,request_module_fact])
        sources=common_context_sources(root,fixture,fixture_raw)
        need(gate==Path(os.environ["UNION_SCOPE"])/"native/build-gate"
             and output==Path(os.environ["UNION_SCOPE"])/"native/build",
             "exact common two-cold output and original supervised gate paths")
        context_directory=gate/"parent-context"
        context_directory.mkdir(mode=0o700)
        record_path=context_directory/"record.json"
        request_path=context_directory/"request.json"
        template_argv=argv+["--parent-context-record",str(record_path),
            "--parent-context-record-sha256",B.RECORD_SHA_TOKEN,
            "--parent-context-request",str(request_path),
            "--parent-context-request-sha256",B.FILE_SHA_PREFIX+"request}"]
        template=dict(role="common-build",argv=template_argv,cwd=str(root),program="build",
                      dynamic_files=dict(request=str(request_path)))
        record_pin=B.create_parent_record(record_path,producer_root=root,producer_pin=own_pin,
            purpose="common-build",sources=sources,children=[template])
        request_pin=R.create_request(request_path,record_pin=record_pin,producer_root=root,
            producer_pin=own_pin,purpose="common-build",sources=sources)
        parent_verification=R.verify_request(request_pin,record_path=str(record_path),
                                             record_sha256=record_pin["sha256"])
        command=B.child_command(record_pin,producer_root=root,producer_pin=own_pin,
            purpose="common-build",sources=sources,role="common-build")
        need(command["cwd"]==str(root) and command["role"]=="common-build"
             and B.same_value(command["record"],record_pin),
             "complete original supervised command belongs to its actual producer")
        argv=command["argv"]
        report["current_supervised_context"]=dict(record=record_pin,request=request_pin,
            complete_parent_verification=parent_verification)
        retained.extend([physical(record_path)[1],physical(request_path)[1]])
        report["argv"]=argv
        report["source_inputs"]=retained
        receipt=supervisor.execute(argv,process_dir,budget,cwd=root)
        report["complete_supervised_terminal"]=bind_terminal(process_dir,receipt,argv,report)
        require_success(report["complete_supervised_terminal"]["complete_original_receipt"],argv,budget)
        raw,fact=physical(child_report_path)
        result=decode(raw)
        report["complete_child_report"]=dict(fact=fact,value=result)
        need(type(result) is dict and result.get("status")==STATUSES[args.phase],
             "complete successful original child report status")
        validate_child(args.phase,result,args,fixture,fixture_fact["identity"],report)
        need(admission.require_current_source(root,fixture,fixture_raw)==report["current_build_source_authorization"],
             "complete same-job SOURCE authorization unchanged through supervised construction")
        parent_after=R.verify_request(request_pin,record_path=str(record_path),record_sha256=record_pin["sha256"])
        need(B.same_value(parent_after,parent_verification),
             "entire actual parent and original clean child context unchanged through complete construction")
        report["current_supervised_context"]["complete_parent_verification_after"]=parent_after
        report["actual_native"]=False
        report["actual_native_build_tools"]=True
        report["status"]="PASS_LOGICAL_TRACKED_COMMON_OWNER_SUPERVISED_"+args.phase.upper()
    except BaseException as error:
        primary=error
        report["status"]="FAIL_LOGICAL_TRACKED_COMMON_OWNER_SUPERVISED_"+args.phase.upper()
        report["complete_primary"]=error_record(error)
    finally:
        failures=[]
        def retain(stage,action):
            try:
                action()
            except BaseException as error:
                failures.append(error)
                report["complete_retention_errors"].append(dict(stage=stage,exception=error_record(error)))
                if primary is not None:
                    primary.add_note("nested outer gate "+stage+" also failed: "+repr(error))
        def retain_process():
            if argv is not None and (process_dir/"runner.json").is_file():
                bind_terminal(process_dir,receipt,argv,report)
        def retain_child():
            if child_report_path.is_file():
                raw,fact=physical(child_report_path)
                value=decode(raw)
                existing=report.get("complete_child_report")
                need(existing is None or existing==dict(fact=fact,value=value),
                     "entire child report remains unchanged through outer gate")
                report["complete_child_report"]=dict(fact=fact,value=value)
                report["actual_native_reported_by_child"]=value.get("actual_native") if isinstance(value,dict) else None
        def retain_inputs():
            after=[]
            for before in retained:
                unused,fact=physical(Path(before["path"]))
                need(fact==before,"whole original fixed input unchanged "+before["path"])
                after.append(fact)
            report["complete_source_inputs_after"]=after
        retain("original-full-process-receipt-and-streams",retain_process)
        retain("whole-original-child-report",retain_child)
        retain("whole-fixed-input-readback",retain_inputs)
        report["primary_present"]=primary is not None
        def retain_context():
            report["complete_stopped_build_context"]=read_stopped_build_context(report,argv,receipt)
        if primary is None and not failures:
            retain("whole-stopped-parent-child-readonly-context",retain_context)
        if failures:
            report["status"]="FAIL_LOGICAL_TRACKED_COMMON_OWNER_COMPLETE_RETENTION"
        try:
            report_fact=save(gate/"report.json",report)
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete outer gate report retention failed: "+repr(error))
                raise primary from error
            raise
    print(json.dumps(dict(status=report["status"],phase=args.phase,
        complete_report=report_fact["identity"],actual_native=report["actual_native"],
        actual_Torch=False,numeric_qualification=False),sort_keys=True),flush=True)
    if primary is not None:
        raise primary
    if failures:
        raise failures[0]

if __name__=="__main__":
    main()
