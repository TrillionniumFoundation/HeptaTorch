#!/usr/bin/env python3
"""Actual CPython source admission for the separate owned-leaf reference successor."""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

PREFIX = "continuation/f64_permute_gradient_layout_v1/owned-leaf-native-v1"
SCHEMA = "heptatorch.permute-version.owned-leaf.actual-source.v1"
INPUT_SCHEMA = "heptatorch.permute-version.owned-leaf.source-input.v1"
PASS = "PASS_ACTUAL_SOURCE_OWNED_LEAF_CONTRACT_ONLY"
CONTRACT = json.loads(r'''{"schema":"heptatorch.permute-version.owned-leaf-reference-constructor.v1","expression":"torch.tensor(flat_values,dtype).reshape(tuple(shape)).detach().requires_grad_(requested)","detached_before_requires_grad":true,"actual_constructor_guards":{"base_is_none":true,"is_leaf":true,"version":0,"requested_requires_grad_preserved":true},"original_reshape_view_factory_preserved_as_ancestor":true,"original_suite_plan_and_numeric_projection_unchanged":true,"extra_graph_observation_in_full16":false,"old_failure_reclassified":false,"historical_probe_used_as_new_execution":false}''')

def need(value, label):
    if not value:
        raise ValueError("owned-leaf SOURCE: " + label)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def physical(info):
    return {name:getattr(info,name) for name in
            ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}

def whole(path, pin=None):
    path=Path(path).absolute()
    before=path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
         and not path.is_symlink(), "whole canonical regular source")
    with path.open("rb") as stream:
        opened=os.fstat(stream.fileno())
        need(physical(opened)==physical(before), "same actual source inode")
        raw=stream.read()
        need(physical(os.fstat(stream.fileno()))==physical(opened), "stable complete source read")
    need(len(raw)==before.st_size and physical(path.lstat())==physical(before), "whole source EOF and stability")
    fact=dict(path=str(path), identity=identity(raw), physical=physical(before))
    if pin is not None:
        need(fact["identity"]=={key:pin[key] for key in ("blob_sha","bytes","sha256")},
             "all three complete source identities: "+str(path))
    return raw, fact

def save(path, value):
    path=Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    again,fact=whole(path)
    need(again==raw,"whole saved SOURCE bytes")
    return fact

def error(value):
    return dict(type_module=type(value).__module__,type=type(value).__name__,
                message=str(value),traceback="".join(traceback.format_exception(value)))

def region(raw,name):
    text=raw.decode("utf-8")
    nodes=[x for x in ast.parse(text).body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
    matches=[(i,x) for i,x in enumerate(nodes) if x.name==name]
    need(len(matches)==1,"one whole top-level definition "+name)
    i,node=matches[0]
    lines=text.splitlines(keepends=True)
    start=min([node.lineno]+[x.lineno for x in node.decorator_list])-1
    end=(min([nodes[i+1].lineno]+[x.lineno for x in nodes[i+1].decorator_list])-1
         if i+1<len(nodes) else len(lines))
    return "".join(lines[start:end]).encode("utf-8")

def replay_code(route, read):
    before=read(route["before"]["pin"])
    after=read(route["after"]["pin"])
    need(before==route["before"]["source"].encode("utf-8")
         and after==route["after"]["source"].encode("utf-8"),"complete code endpoints")
    current=before
    for edit in route["edits"]:
        old,new=edit["before"].encode("utf-8"),edit["after"].encode("utf-8")
        offset=edit["offset_bytes"]
        need(type(offset) is int and current.count(old)==1
             and current.find(old)==offset,"unique original literal and exact offset")
        current=current[:offset]+new+current[offset+len(old):]
    need(current==after,"entire literal forward route")
    for edit in reversed(route["edits"]):
        old,new=edit["before"].encode("utf-8"),edit["after"].encode("utf-8")
        offset=edit["offset_bytes"]
        need(current[offset:offset+len(new)]==new,"exact inverse literal")
        current=current[:offset]+old+current[offset+len(new):]
    need(current==before,"entire literal inverse route")
    for row in route["protected_complete_definitions"]:
        left,right=region(before,row["name"]),region(after,row["name"])
        need(left==right and identity(left)=={k:row[k] for k in ("blob_sha","bytes","sha256")},
             "complete original definition "+row["name"])
    return dict(role=route["role"],edits=len(route["edits"]),
                complete_forward_inverse=True,
                whole_protected_definitions=route["protected_complete_definitions"])

def apply_json(value, edits, inverse=False):
    value=copy.deepcopy(value)
    for source in reversed(edits) if inverse else edits:
        edit=copy.deepcopy(source)
        if inverse:
            edit["op"]={"add":"remove","remove":"add","replace":"replace"}[edit["op"]]
            edit["before"],edit["after"]=edit.get("after"),edit.get("before")
        target=value
        for key in edit["path"][:-1]:
            target=target[key]
        key=edit["path"][-1]
        if edit["op"]!="add":
            need(target[key]==edit["before"],"whole JSON patch original value")
        if edit["op"]=="remove":
            if type(target) is list:
                target.pop(key)
            else:
                del target[key]
        elif edit["op"]=="add":
            if type(target) is list:
                target.insert(key,edit["after"])
            else:
                need(key not in target,"new JSON key absent")
                target[key]=edit["after"]
        else:
            target[key]=edit["after"]
    return value

def replay_input(route, read):
    before,after=read(route["before"]["pin"]),read(route["after"]["pin"])
    need(before==route["before"]["source"].encode("utf-8")
         and after==route["after"]["source"].encode("utf-8"),"whole JSON endpoints")
    a,b=json.loads(before),json.loads(after)
    need(apply_json(a,route["json_edits"])==b
         and apply_json(b,route["json_edits"],True)==a,"full JSON forward/inverse")
    return dict(role=route["role"],edits=len(route["json_edits"]),complete_forward_inverse=True)

def bindings(I,R,N,O,original_R,original_N,original_O):
    need(R["schema"]=="heptatorch.permute-version.owned-leaf-reference-input.v1"
         and N["schema"]=="heptatorch.permute-version.owned-leaf-native-input.v1",
         "explicit successor input schemas")
    need(R["constructor_contract"]==N["reference_constructor_contract"]==CONTRACT,
         "one closed owned-leaf constructor contract")
    need(R["program"]==N["roles"]["reference_driver"]==I["programs"]["reference"]
         and N["roles"]["driver"]==I["programs"]["native"]
         and N["roles"]["comparator"]==I["programs"]["comparator"]
         and N["roles"]["reference_input"]==I["reference_input"],
         "all actual collector entry pins joined")
    need(R["population_count"]==N["case_count"]==16
         and R["reference_processes"]==N["reference_processes"]==N["native_processes"]==2
         and R["supervisor_timeout_seconds"]==N["per_child_timeout_seconds"]==600,
         "two real processes per side and entire original16")
    need(R["expected_case_names"]==N["expected_case_names"]==original_R["expected_case_names"]
         ==original_N["expected_case_names"],"unchanged ordered sixteen names")
    for role in ("suite","plan"):
        need(R["roles"][role]==N["roles"][role]==original_R["roles"][role]
             ==original_N["roles"][role],"original full suite/plan "+role)
    for role in ("main_fixture","main_driver","native_adapter","original_native_adapter","source_construction"):
        need(N["roles"][role]==original_N["roles"][role],"original native admission "+role)
    need(R["fixed_reference"]==N["fixed_reference"]==original_R["fixed_reference"]
         ==original_N["fixed_reference"],"unchanged fixed Torch wheel and source")
    for candidate, parent in ((R,original_R),(N,original_N)):
        table={pin["path"]:pin for pin in candidate["files"]}
        need(len(table)==len(candidate["files"]),"unique complete current source files")
        need(all(table.get(pin["path"])==pin for pin in parent["files"]),
             "every original source is physically retained")
        need(candidate["original_54_cases_and_comparator_modified"] is False
             and candidate["numerical_snapshot_prediction_used_as_verdict"] is False,
             "original numerical and main54 scope retained")
    need(O["schema"]==original_O["schema"] and O["limits"]==original_O["limits"]
         ==dict(execution_seconds=3600,cleanup_seconds=30,seal_seconds=60)
         and O["wrapper"]==original_O["wrapper"]==I["outer_wrapper"]
         and O["original_process"]==original_O["original_process"],"same complete outer and deadlines")
    need(type(O["collectors"]) is list and len(O["collectors"])==3
         and O["collectors"][0]==original_O["collectors"][0],"unchanged complete main54 bounded row")
    for current,old,driver,fixture in (
        (O["collectors"][1],original_O["collectors"][1],I["programs"]["native"],I["native_input"]),
        (O["collectors"][2],original_O["collectors"][2],I["programs"]["reference"],I["reference_input"])):
        expected=copy.deepcopy(old)
        expected["driver"],expected["fixture"]=driver,fixture
        need(current==expected and current["child_timeouts_seconds"]==[600,600],
             "exact scoped successor outer invocation")
    need(R["actual_probe_ancestry"]==N["actual_probe_ancestry"]==I["actual_probe_ancestry"]
         and R["actual_probe_ancestry"]["used_as_current_execution"] is False,
         "historical actual probe is ancestry only")
    return True

def history(I, read, plan, finding_override=None, probes_override=None):
    finding=(json.loads(read(I["actual_probe_ancestry"]["finding"]))
             if finding_override is None else finding_override)
    probes=([json.loads(read(pin)) for pin in I["actual_probe_ancestry"]["complete_child_observations"]]
            if probes_override is None else probes_override)
    need(finding["status"]=="ACTUAL_TWO_FIXED_REFERENCE_PROCESSES_REPRODUCE_HIDDEN_VIEW_BASE_GRADIENT_DISCONNECTION"
         and finding["actual_fresh_backward_calls"]==20
         and finding["actual_reference_children"]==2
         and finding["all_twenty_backward_calls_returned_without_exception"] is True
         and finding["original_failure_reclassified"] is False
         and finding["original_suite_plan_or_comparator_modified"] is False,
         "whole published historical finding")
    need(len(probes)==2,"both complete historical child probes")
    for probe in probes:
        need(probe["schema"]=="heptatorch.permute-version.seed-leaf-factory-probe.actual-observations.v1"
             and probe["status"]=="PASS_COMPLETE_FIXED_TORCH_FACTORY_OBSERVATIONS_ONLY"
             and probe["actual_Torch"] is True and probe["actual_native"] is False
             and probe["actual_backward_call_count"]==10
             and probe["actual_baseline_case_count"]==2
             and probe["actual_instrumented_case_count"]==8 and probe["errors"]==[]
             and probe["complete_original_plan"]==plan
             and probe["original_16_suite_modified"] is False
             and probe["original_54_suite_modified"] is False
             and probe["original_comparator_modified"] is False
             and probe["numerical_qualification"] is False,
             "complete observed historical scope without result transfer")
        need([row["original_ordinal"] for row in probe["baseline_cases"]]==[7,13]
             and len(probe["instrumented_cases"])==8,"historical baseline and fresh trial census")
        for row in probe["baseline_cases"]:
            observed=row["complete_report"]
            need(observed["added_graph_getters"] is False
                 and observed["original_run_case_unchanged"] is True
                 and observed["errors"]==[],"original uninstrumented baseline preserved")
            case=observed["cases"][0]
            need(case["complete_case_plan"]==plan["cases"][row["original_ordinal"]]
                 and case["error"] is None
                 and all(x["outcome"]=="RETURNED" for x in case["backward_operations"]),
                 "historical full original baseline outcome")
        for row in probe["instrumented_cases"]:
            observed=row["complete_report"]
            need(observed["actual_Torch"] is True and observed["actual_native"] is False
                 and observed["error"] is None
                 and observed["predicted_outcome_used"] is False
                 and all(x["outcome"]=="RETURNED" for x in observed["backward_operations"]),
                 "whole distinct historical instrumentation outcome")
    return dict(complete_child_probes=2,historical_baselines=4,historical_instrumented_cases=16,
                historical_backward_calls=20,transferred_to_new_execution=False)

def import_complete(root,pin,name,read):
    module=types.ModuleType(name)
    module.__file__=str(root/pin["path"])
    exec(compile(read(pin),module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def constructor_controls(reference):
    results=[]
    class RecordedValue:
        def __init__(self, owner, stage):
            self.owner,self.stage=owner,stage
            self._base=None if stage=="detached" else object()
            self.is_leaf=True
            self._version=0
            self.requires_grad=False
        def reshape(self, shape):
            self.owner.events.append(("reshape",shape))
            need(self.stage=="tensor","actual reshape order")
            return RecordedValue(self.owner,"reshape")
        def detach(self):
            self.owner.events.append(("detach",))
            need(self.stage=="reshape","actual detach order")
            result=RecordedValue(self.owner,"detached")
            self.owner.detached=result
            return result
        def requires_grad_(self, requested):
            self.owner.events.append(("requires_grad_",requested))
            need(self.stage=="detached","actual requires_grad after detach")
            self.requires_grad=requested
            fault=self.owner.fault
            if fault=="base": self._base=object()
            if fault=="leaf": self.is_leaf=False
            if fault=="version": self._version=1
            if fault=="version-bool": self._version=False
            if fault=="gradient-flag": self.requires_grad=not requested
            return self
    class ConstructorRecorder:
        def __init__(self,fault=None):
            self.fault,self.events,self.detached=fault,[],None
            self.float64=object()
        def tensor(self,values,dtype):
            need(dtype is self.float64,"exact dtype lookup forwarded")
            self.events.append(("tensor",list(values),"float64"))
            return RecordedValue(self,"tensor")
    cases=[("requested-false",False,None,False),("requested-true",True,None,False),
           ("non-bool-request",1,None,True),("nonempty-base",True,"base",True),
           ("nonleaf-result",True,"leaf",True),("nonzero-version",True,"version",True),
           ("bool-version",True,"version-bool",True),("changed-gradient-flag",True,"gradient-flag",True)]
    for name,requested,fault,reject in cases:
        backend=ConstructorRecorder(fault)
        api=reference.TorchAPI(None,None,backend)
        caught=None
        try:
            value=api.make([1],[0.5],"float64",requires_grad=requested)
        except ValueError as exc:
            caught=error(exc)
        need((caught is not None)==reject,"actual constructor SOURCE result "+name)
        if not reject:
            need(value is backend.detached and api.owned_leaf_constructor_checks==1
                 and backend.events==[("tensor",[0.5],"float64"),("reshape",(1,)),
                                      ("detach",),("requires_grad_",requested)],
                 "complete actual method call order and detached return")
        else:
            need(api.owned_leaf_constructor_checks==0,"failed constructor never records success")
            if name=="non-bool-request":
                need(backend.events==[],"invalid flag rejected before backend")
        results.append(dict(name=name,status="PASS",expected_rejection=reject,complete_error=caught,
                            actual_method_executed=True,controlled_constructor_recorder=True,
                            actual_Torch=False,actual_native=False,events=backend.events))
    return results

def source(args):
    root=args.repository.absolute()
    need(root.resolve(strict=True)==root and Path.cwd()==root,"actual canonical repository cwd")
    output=args.output.absolute()
    need(output.resolve()==output and not output.exists() and not output.is_symlink(),"fresh source output")
    output.mkdir(parents=True,mode=0o700)
    report=dict(schema=SCHEMA,status="ENTERED",actual_CPython=True,
                actual_native=False,actual_Torch=False,actual_HIA=False,
                actual_numerical_comparator=False,source_only=True,
                historical_execution_transferred=False,old_failure_reclassified=False,
                complete_controls=[],complete_retention_errors=[])
    primary=None
    cached={}
    original_modules=set(sys.modules)
    try:
        head=os.environ["GITHUB_SHA"]
        need(len(head)==40 and all(x in "0123456789abcdef" for x in head)
             and (root/".git/HEAD").read_bytes()==(head+"\n").encode("ascii"),
             "actual detached current-commit checkout")
        report["actual_invocation_commit"]=head
        input_path=args.input.absolute()
        need(input_path==root/PREFIX/"source-input.json","one fixed SOURCE input path")
        raw,input_fact=whole(input_path)
        need(hashlib.sha256(raw).hexdigest()==args.input_sha256,"caller-bound whole SOURCE input")
        I=json.loads(raw)
        need(I["schema"]==INPUT_SCHEMA and I["status"]=="PENDING_ACTUAL_SOURCE_AND_NATIVE"
             and I["constructor_contract"]==CONTRACT,"closed current source scope")
        fixed={p["path"]:p for p in I["files"]}
        need(len(fixed)==len(I["files"])==I["source_files"],"complete unique source census")
        def read(pin):
            need(fixed.get(pin["path"])==pin,"fixed full physical input pin")
            if pin["path"] not in cached:
                value,fact=whole(root/pin["path"],pin)
                cached[pin["path"]]=(value,fact)
            return cached[pin["path"]][0]
        need(I["checker"]["path"]==PREFIX+"/check_source.py"
             and root/I["checker"]["path"]==Path(__file__).resolve(strict=True),
             "actual source checker identity")
        compiled=[]
        for pin in I["files"]:
            value=read(pin)
            if pin["path"].endswith(".py"):
                compile(value,str(root/pin["path"]),"exec",dont_inherit=True,optimize=0)
                compiled.append(pin)
        need(len(compiled)==I["complete_Python_files"],"complete Python program census")
        embedded=json.loads(read(I["workflow_embedded_python"]))
        need(embedded["schema"]=="heptatorch.permute-version.owned-leaf.complete-workflow-Python.v1"
             and embedded["complete_embedded_Python"]==I["complete_embedded_Python"]==23
             and embedded["source_workflow_body_ordinals"]==[0],
             "all original and successor workflow Python bodies")
        compiled_embedded=[]
        for row in embedded["bodies"]:
            body=row["source"].encode("utf-8")
            need(identity(body)==row["identity"] and row["ordinal"]==len(compiled_embedded),
                 "complete ordered embedded Python source")
            compile(body,embedded["workflow_path"]+"#"+str(row["ordinal"]),"exec",
                    dont_inherit=True,optimize=0)
            compiled_embedded.append(dict(ordinal=row["ordinal"],identity=row["identity"]))
        need(len(compiled_embedded)==23,"all complete generated workflow Python compiled")
        report["complete_compiled_embedded"]=compiled_embedded
        report["complete_embedded_Python_count"]=len(compiled_embedded)
        P=json.loads(read(I["derivation"]))
        need(P["schema"]=="heptatorch.permute-version.owned-leaf.code-input-derivation.v1"
             and P["constructor_contract"]==CONTRACT,"whole source derivation contract")
        report["complete_code_routes"]=[replay_code(row,read) for row in P["code_routes"]]
        report["complete_input_routes"]=[replay_input(row,read) for row in P["input_routes"]]
        need([row["edits"] for row in report["complete_code_routes"]]==[12,2,8]
             and [len(row["whole_protected_definitions"]) for row in report["complete_code_routes"]]==[9,13,35],
             "all exact original code routes and protection counts")
        R,N,O=[json.loads(read(I[key])) for key in ("reference_input","native_input","outer_input")]
        original_R,original_N,original_O=[json.loads(read(I["parents"][key]))
                                         for key in ("reference_input","native_input","outer_input")]
        def admit(r=R,n=N,o=O):
            return bindings(I,r,n,o,original_R,original_N,original_O)
        need(admit(),"real complete current input/outer joins")
        report["complete_controls"].append(dict(name="complete-current-bindings",status="PASS",expected_rejection=False))
        edits=[
          ("old-reference-schema","R",["schema"],original_R["schema"]),
          ("no-detach-contract","R",["constructor_contract","detached_before_requires_grad"],False),
          ("added-graph-access","R",["constructor_contract","extra_graph_observation_in_full16"],True),
          ("old-reference-driver","N",["roles","reference_driver"],original_N["roles"]["reference_driver"]),
          ("fifteen-cases","N",["case_count"],15),
          ("one-native-process","N",["native_processes"],1),
          ("raised-child-timeout","N",["per_child_timeout_seconds"],601),
          ("changed-main-fixture","N",["roles","main_fixture","sha256"],"0"*64),
          ("changed-suite","N",["roles","suite","sha256"],"0"*64),
          ("changed-reference-input","N",["roles","reference_input","sha256"],"0"*64),
          ("raised-outer-timeout","O",["limits","execution_seconds"],3601),
          ("raised-second-child-timeout","O",["collectors",1,"child_timeouts_seconds",1],601),
          ("wrong-outer-native-input","O",["collectors",1,"fixture","sha256"],"0"*64),
          ("changed-main54-row","O",["collectors",0,"child_timeouts_seconds",0],601)]
        for name,label,path,replacement in edits:
            variants={"R":copy.deepcopy(R),"N":copy.deepcopy(N),"O":copy.deepcopy(O)}
            target=variants[label]
            for key in path[:-1]: target=target[key]
            target[path[-1]]=replacement
            caught=None
            try: bindings(I,variants["R"],variants["N"],variants["O"],original_R,original_N,original_O)
            except ValueError as exc: caught=error(exc)
            need(caught is not None,"real rejected malformed binding "+name)
            report["complete_controls"].append(dict(name=name,status="PASS",expected_rejection=True,complete_error=caught))
        plan=json.loads(read(N["roles"]["plan"]))
        report["complete_historical_probe_admission"]=history(I,read,plan)
        comparator=import_complete(root,I["programs"]["comparator"],"owned_leaf_source_actual_comparator",read)
        args_context=argparse.Namespace(repository=root,input=root/I["native_input"]["path"],
            input_sha256=I["native_input"]["sha256"],
            main_fixture_sha256=N["roles"]["main_fixture"]["sha256"])
        context=comparator.load_contexts(args_context)
        need(context["I"]==N and context["reference_context"]["I"]==R
             and context["R"].CONSTRUCTOR_CONTRACT==CONTRACT
             and context["N"].INPUT_SCHEMA==N["schema"]
             and context["R"].INPUT_SCHEMA==R["schema"],"actual complete native/reference loader entry joins")
        report["actual_original_context_loaders_executed"]=True
        report["complete_controls"].extend(constructor_controls(context["R"]))
        report["complete_context_source_rechecks"]={
            label:context[label]["env"]["inputs"].recheck()
            for label in ("native_context","reference_context")}
        report["complete_original_field_contract"]=comparator.field_contract()
        report["actual_numeric_comparison_called"]=False
        for row in P["code_routes"]:
            need(read(row["before"]["pin"])==row["before"]["source"].encode("utf-8")
                 and read(row["after"]["pin"])==row["after"]["source"].encode("utf-8"),
                 "all whole code endpoints retained after actual imports")
        report["complete_fixed_input"]=input_fact
        report["complete_compiled_Python"]=compiled
        report["complete_source_files"]=I["files"]
        report["binding_control_count"]=15
        report["constructor_control_count"]=8
        report["total_control_count"]=len(report["complete_controls"])
        need(report["total_control_count"]==23
             and sum(x["expected_rejection"] for x in report["complete_controls"])==20
             and all(x["status"]=="PASS" for x in report["complete_controls"]),
             "three positive and twenty negative actual source controls")
        emitter_raw=read(I["emitter"])
        protected=I["emitter_protected_block"]
        block=protected["source"].encode("utf-8")
        need(emitter_raw.count(block)==1 and identity(block)=={key:protected[key] for key in ("blob_sha","bytes","sha256")}
             and len(block)==7236,"complete original bounded emitter functions")
        emitter=import_complete(root,I["emitter"],"owned_leaf_source_actual_emitter",read)
        emitter.controls(output)
        emitted=json.loads(whole(output/"emitter-source-controls/report.json")[0])
        need(emitted["status"]=="PASS_ACTUAL_TWO_BOUNDED_FULL_FILE_EMITTER_SOURCE_CONTROLS"
             and emitted["passed_controls"]==2 and emitted["actual_file_IO"] is True
             and emitted["actual_native"] is False and emitted["actual_Torch"] is False,
             "two actual unchanged bounded emitter file controls")
        report["complete_emitter_source_controls"]=emitted
        local=output/"comparison-field-source-controls"
        local.mkdir(mode=0o700)
        value=dict(schema="SOURCE_CONTROL_NOT_NUMERIC",status="SOURCE_CONTROL",
                   complete_comparisons=[dict(source_control="entire arbitrary row",nested=[1,True,None])],
                   complete_validation_errors=[dict(source_control="entire error",message="retained")],
                   complete_retention_errors=[],primary_present=True,unused_extra="preserved in original file")
        original_fact=save(local/"original.json",value)
        emitter.stopped_comparison(local/"original.json",local)
        projected=json.loads(whole(local/"comparison-original-fields.json")[0])
        need(projected["original_complete_file"]["identity"]==original_fact["identity"]
             and projected["original_fields"]["complete_comparisons"]==value["complete_comparisons"]
             and projected["original_fields"]["complete_validation_errors"]==value["complete_validation_errors"]
             and projected["original_fields"]["primary_present"] is True
             and projected["comparator_reexecuted"] is False
             and projected["numerical_qualification_granted"] is False,
             "complete comparison rows and errors retained without interpreting them")
        negative=local/"malformed"
        negative.mkdir(mode=0o700)
        with (negative/"original.json").open("xb") as stream:
            stream.write(b"{incomplete")
        caught=None
        try: emitter.stopped_comparison(negative/"original.json",negative)
        except ValueError as exc: caught=error(exc)
        need(caught is not None and not (negative/"comparison-original-fields.json").exists(),
             "malformed complete original JSON cannot become a diagnostic success")
        report["complete_comparison_field_source_controls"]=[
            dict(name="whole-original-comparison-rows-and-errors",status="PASS",actual_file_IO=True),
            dict(name="malformed-original-report-rejected",status="PASS",actual_file_IO=True,complete_error=caught)]
        report["constructor_and_binding_control_count"]=report["total_control_count"]
        report["emitter_file_control_count"]=2
        report["comparison_field_file_control_count"]=2
        report["total_control_count"]+=4
        need(report["total_control_count"]==27,"all source controls and real file interfaces")
        need("torch" not in sys.modules,"no actual Torch import in SOURCE")
        report["status"]=PASS
    except BaseException as exc:
        primary=exc
        report["status"]="FAIL_OWNED_LEAF_SOURCE"
        report["complete_primary"]=error(exc)
    finally:
        for relative,(raw,fact) in cached.items():
            try:
                again,after=whole(root/relative,fact["identity"])
                need(again==raw and after==fact,"whole stable source after controls")
            except BaseException as exc:
                report["complete_retention_errors"].append(error(exc))
                if primary is None: primary=exc
                report["status"]="FAIL_OWNED_LEAF_SOURCE_RETENTION"
        removed=[]
        for name in sorted(set(sys.modules)-original_modules,reverse=True):
            if name.startswith(("frontend_pressure16_semantic_native_","seed_alias_reference_")):
                del sys.modules[name]
                removed.append(name)
        report["complete_source_namespace_cleanup"]=dict(removed=removed,
            original_module_names_preserved=not bool(original_modules-set(sys.modules)),
            Torch_absent="torch" not in sys.modules)
        report["complete_physical_source_reads"]=[x[1] for x in cached.values()]
        report["primary_present"]=primary is not None
        save(output/"source-report.json",report)
    if primary is not None:
        raise primary
    print(PASS,flush=True)

def main():
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize and "torch" not in sys.modules,
         "actual isolated unoptimized no-site CPython3.12")
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for option in ("repository","input","output"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--input-sha256",required=True)
    source(parser.parse_args())

if __name__=="__main__":
    main()
