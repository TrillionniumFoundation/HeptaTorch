#!/usr/bin/env python3
"""Actual local syntax, full inverse and binding boundary checks. No reference runs."""
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import signal
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
signal.alarm(30)
tests = []
def need(value, label):
    if not value:
        raise AssertionError(label)
def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()
def record(name, value):
    tests.append({"name": name, "pass": True, "detail": value})
def reject(name, call):
    try:
        call()
    except (ValueError, RuntimeError, OSError, UnicodeError) as e:
        record(name, {"exception": type(e).__name__, "message": str(e)})
    else:
        raise AssertionError(name + " accepted")
def load(name, filename):
    path=ROOT/filename
    spec=importlib.util.spec_from_loader(name, loader=None)
    obj=importlib.util.module_from_spec(spec)
    obj.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True),obj.__dict__)
    return obj
def bodies(raw):
    lines=raw.decode().splitlines(keepends=True)
    return {x.name:"".join(lines[x.lineno-1:x.end_lineno]).encode() for x in ast.parse(raw).body
            if isinstance(x,ast.FunctionDef)}
for path in sorted(ROOT.glob("*.py")):
    raw=path.read_bytes()
    ast.parse(raw)
    compile(raw,str(path),"exec",dont_inherit=True)
record("all_actual_Python_AST_compile", sorted(p.name for p in ROOT.glob("*.py")))
for relation, target in (
    ("COMPLETE_REFERENCE_DRIVER_INVERSE.json","RUN_ORIGINAL_REFERENCE_COLLECTION_CI.py"),
    ("COMPLETE_REFERENCE_FACTORY_V2_INVERSE.json","BIND_INDEPENDENT_ORIGINAL975_REFERENCES.py"),
    ("COMPLETE_REFERENCE_PIPELINE_INVERSE.json","RUN_ORIGINAL975_REFERENCE_PIPELINE.py")):
    inv=json.loads((ROOT/relation).read_bytes())
    before=inv["before"]["whole_utf8"].encode()
    current=before
    edits=inv.get("edits",inv.get("steps"))
    for step in edits:
        a=step.get("before_utf8",step.get("before")).encode()
        b=step.get("after_utf8",step.get("after")).encode()
        bp=step.get("whole_before",step.get("before_pin"))
        ap=step.get("whole_after",step.get("after_pin"))
        at=step["offset"]
        need(pin(current)=={k:bp[k] for k in ("bytes","sha256")} and current[at:at+len(a)]==a,"whole forward")
        current=current[:at]+b+current[at+len(a):]
        need(pin(current)=={k:ap[k] for k in ("bytes","sha256")},"whole intermediate")
    need(current==(ROOT/target).read_bytes(),"entire actual after")
    for step in reversed(edits):
        a=step.get("before_utf8",step.get("before")).encode()
        b=step.get("after_utf8",step.get("after")).encode()
        at=step["offset"]
        need(current[at:at+len(b)]==b,"whole reverse slice")
        current=current[:at]+a+current[at+len(b):]
    need(current==before,"whole restored original")
    record("whole_inverse_"+target,{"steps":len(edits),"before":pin(before),"after":pin((ROOT/target).read_bytes())})
old=bodies((ROOT/"RUN_INDEPENDENT_ENVIRONMENT_CI.before.py").read_bytes())
new=bodies((ROOT/"RUN_ORIGINAL_REFERENCE_COLLECTION_CI.py").read_bytes())
names=("need","identity","plain_path","version","read","parse","save","duration_seconds","child")
need(all(old[n]==new[n] for n in names),"nine original actual driver functions unchanged")
record("nine_original_driver_helpers",list(names))
old=bodies((ROOT/"RUN_REFERENCE_ENVIRONMENT_PIPELINE.before.py").read_bytes())
new=bodies((ROOT/"RUN_ORIGINAL975_REFERENCE_PIPELINE.py").read_bytes())
names=("need","identity","whole","save","read_result","invoke")
need(all(old[n]==new[n] for n in names),"six original pipeline functions unchanged")
record("six_original_pipeline_helpers",list(names))
F=load("_binding_test","BIND_INDEPENDENT_ORIGINAL975_REFERENCES.py")
D=load("_driver_test","RUN_ORIGINAL_REFERENCE_COLLECTION_CI.py")
E=load("_environment_test","BIND_INDEPENDENT_LINUX_ENVIRONMENT.py")
for value in (0,2**53-1,2**53,2**63-1,2**63,2**64-1):
    raw=('{"word":'+str(value)+'}').encode()
    need(D.parse(raw)["word"]==value and json.loads(raw)["word"]==value,"lossless Python full integer")
record("lossless_unsigned64_boundary_parsing",6)
for raw in (b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":Infinity}'):
    reject("strict_JSON_reject_"+str(len(tests)),lambda raw=raw:D.parse(raw))
with tempfile.TemporaryDirectory(prefix="numeric-reference-boundaries-") as tmp:
    root=Path(tmp)
    source=root/"actual-input"
    content=b"actual complete input\n"
    source.write_bytes(content)
    row={"path":str(source),**pin(content)}
    need(F.whole(row)==content,"actual physical full read")
    record("actual_full_file_read_and_SHA",row)
    for key,val in (("bytes",True),("bytes",len(content)+1),("sha256","0"*64)):
        bad=dict(row);bad[key]=val
        reject("whole_input_wrong_"+key+"_"+str(len(tests)),lambda bad=bad:F.whole(bad))
    link=root/"alias"
    link.symlink_to(source)
    reject("physical_symlink_rejected",lambda:F.whole(dict(row,path=str(link))))
    link.unlink()
    link=root/"hardlink"
    os.link(source,link)
    reject("multiple_hardlinks_rejected",lambda:F.whole(row))
    link.unlink()
    os.utime(source,ns=(1,2))
    reject("same_bytes_new_physical_version_rejected",lambda:F.whole(row))
    destination=root/"binding"
    destination.mkdir()
    template=(ROOT/"REFERENCE_REQUESTS.unbound.json").read_bytes()
    candidate={"REFERENCE_REQUESTS.unbound.json":template}
    rows={}
    for role,folder in (("original731","rankn_logical_not_v2"),("additional244","r54_logical_not_smallint_v1")):
        name="repository/tests/"+folder+"/supervise_reference.py"
        raw=(ROOT/(role+"_supervise_reference.py")).read_bytes()
        candidate[name]=raw
        rows[name]={"path":str(destination/"reference-inputs"/name),**pin(raw)}
    fixture_report={"python":{"path":str(root/"fixture-env/bin/python3.12"),"bytes":7,"sha256":"1"*64},
                    "wheel":{"path":str(root/"fixture-torch.whl"),"bytes":8,"sha256":"2"*64},
                    "pip_report":{"path":str(root/"fixture-pip.json"),"bytes":9,"sha256":"3"*64}}
    products,ready=F.request_products({"report":fixture_report,"factory":E},candidate,rows,destination)
    change=json.loads(products["REQUEST_BINDING_WHOLE_INVERSE.json"])
    relation=change["whole_relation"]
    need(len(change["role_field_changes"])==16 and
         E.inverse(relation["before"]["whole_utf8"].encode(),relation["after"]["whole_utf8"].encode(),relation["edits"])==relation,
         "complete actual code sixteen-field binding roundtrip")
    record("real_request_code_fixture_only_full16_inverse",{"source":pin(template),"changes":16,
                                                            "fixture_has_no_actual_environment":True})
    prefixed={"reference-inputs/"+name:row for name,row in rows.items()}
    for role,count in (("original731",731),("additional244",244)):
        raw=products[role.upper()+"_EXECUTION_ARGS.json"]
        launch,actual_count=D.validate_reference_arguments(role,ready,prefixed,raw,destination)
        need(actual_count==count,"complete role count")
        record("original_role_exact_execution_declaration_"+role,{"cases":count,"fixture_only":True})
        alterations=[(("cases",),count-1),(("calls",),count-1),(("stdin",),"not-empty"),
            (("cwd",),str(root)),(("command",),"/wrong/python"),(("role",),"other"),
            (("original_inner_timeout_seconds",),601),(("original_supervisor_timeout_seconds",),611),
            (("original_output_cap_bytes",),12582913),(("original_free_floor_bytes",),402653183),
            (("original_MemAvailable_floor_bytes",),2147483647),
            (("systemd","runtime_max_seconds"),611),(("systemd","memory_max_bytes"),4294967297),
            (("systemd","nice"),0),(("systemd","CPUQuota"),"100%"),
            (("historical_H_execution_inherited",),True),(("native_qualification",),"PASS"),
            (("actual_reference_qualification",),"PASS"),(("entry","sha256"),"f"*64),
            (("environment","python","path"),"/wrong/interpreter"),
            (("environment","wheel","sha256"),"f"*64),
            (("environment","pip_install","bytes"),10)]
        for path,value in alterations:
            bad=copy.deepcopy(launch);target=bad
            for key in path[:-1]:target=target[key]
            target[path[-1]]=value
            reject(role+"_changed_"+".".join(path),lambda bad=bad,role=role:D.validate_reference_arguments(role,ready,prefixed,enc(bad),destination))
        malformed=copy.deepcopy(ready)
        index=0 if role=="original731" else 1
        malformed["roles"][index]["ready"]=False
        reject(role+"_unbound_genuine_endpoint_rejected",lambda malformed=malformed,role=role,raw=raw:D.validate_reference_arguments(role,malformed,prefixed,raw,destination))
    # Fixture tests below exercise metadata predicates only. They cannot grant
    # process, installation, environment, reference or native qualification.
    head="a"*40
    pipeline={"status":"PASS_INDEPENDENT_PREFIX_AND_FIXED11_ENVIRONMENT_ONLY","source_populations":{"original":731,"additional":244,"total":975},
              "H_original_qualification_inherited":False,"reference_qualification":None,"native_qualification":None,
              "all_complete_inputs_unchanged":True,"head":head}
    prefix={"head":head,"status":"PASS_INDEPENDENT_OFFICIAL_CPYTHON_PREFIX_ONLY","actual_processes":4,
            "H_qualification_inherited":False,"all_original_source_members_unchanged":True,
            "all_committed_controls_and_actual_tools_unchanged":True}
    prepared={"status":"PASS_PURE_INDEPENDENT_LINUX_ENVIRONMENT_BINDING_ONLY","output_files":8,
              "metadata_negatives":15,"all_whole_forward_inverse_relations":True}
    stage={"head":head,"status":"PASS_INDEPENDENT_REFERENCE_ENVIRONMENT_ONLY","H_original_job_completed":False,"runtime_qualified":False,
           "process":{"exit_code":0,"stdout_EOF":True,"stderr_EOF":True,"all_child_processes_terminated":True,"child_cgroups":[],
                      "stdin_consumed_complete":True,"stdin_complete_bytes_unchanged":True},
           "limits":{"aggregate_memory_max_bytes":4294967296,"runtime_max_seconds":610,"nice":19,"service_CPU_quota":None}}
    env={"schema":"r54.logical-not.independent-linux-reference-environment.actual.v1",
         "status":"PASS_COMPLETE_FIXED_REFERENCE_ENVIRONMENT_PREPARATION_ONLY","original_wheels":11,"installed_distributions":12,
         "complete_immutable_Torch_members":12567,"complete_immutable_Torch_bytes":751277549,"complete_installed_RECORDs_verified":11,
         "original_stdlib_modules":37,"H_environment_qualification_inherited":False,"independent_linux_prefix_observation_verified":True,
         "independent_source_bank_verified":True,"Torch_imported":False,"Torch_operations_executed":0,"Hepta_native_executed":False,
         "actual_reference_qualification":None,"native_qualification":None}
    negatives=F.metadata_controls(pipeline,prefix,prepared,stage,env)
    need(len(negatives)==24 and all(x["rejected"] for x in negatives),"complete metadata refusal fixture")
    record("all24_metadata_negatives_fixture_only",negatives)
    active=[True]
    D.pure_readback_guard(active)
    try:
        reject("actual_readonly_guard_blocks_create",lambda:(root/"forbidden").open("xb"))
        reject("actual_readonly_guard_blocks_directory",lambda:(root/"forbidden").mkdir())
        reject("audit_event_process_rejected_without_start",lambda:sys.audit("subprocess.Popen","/usr/bin/true",[],None,None))
        reject("audit_event_Torch_import_rejected",lambda:sys.audit("import","torch",None,None,None,None))
        reject("audit_event_network_rejected_without_connect",lambda:sys.audit("socket.connect",None,None))
    finally:
        active[0]=False
    need(not(root/"forbidden").exists(),"no guarded mutation occurred")
signal.alarm(0)
result={"schema":"heptatorch.original975.reference-route.actual-local-boundaries.v1",
        "status":"PASS_LOCAL_SOURCE_AND_BOUNDARIES_ONLY","tests":tests,"passed":len(tests),
        "controllers":{name:pin((ROOT/name).read_bytes()) for name in
            ("BIND_INDEPENDENT_ORIGINAL975_REFERENCES.py","RUN_ORIGINAL_REFERENCE_COLLECTION_CI.py","RUN_ORIGINAL975_REFERENCE_PIPELINE.py")},
        "actual_Python":sys.version,"actual_executable":sys.executable,
        "explicit_fixture_environment_not_a_real_environment":True,"actual_reference_collections":0,
        "Torch_executed":False,"native_executed":False,"environment_qualification":None,
        "reference_qualification":None,"native_qualification":None,
        "limits":{"CPU_seconds":15,"alarm_seconds":30,"AS_bytes":268435456}}
raw=enc(result)
with(ROOT/"LOCAL_REFERENCE_ROUTE_CHECKS.json").open("xb")as stream:stream.write(raw)
print(json.dumps({"status":result["status"],"passed":len(tests),"report":pin(raw)},sort_keys=True))
