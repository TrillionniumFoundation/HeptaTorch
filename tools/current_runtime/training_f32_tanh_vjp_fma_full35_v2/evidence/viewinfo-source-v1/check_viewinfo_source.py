#!/usr/bin/env python3
"""Execute complete captured constructor-domain proof and ViewInfo adapter controls.

This checks captured full HIA bodies and the consumer's source logic. The small
metadata fixture is deliberately nonphysical and grants no cold/native result.
The real consumer still executes the unchanged full physical constructor reader.
"""
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import resource
import sys
import time
import types

HERE=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def need(v,m):
    if not v:raise ValueError(m)
def read(n):return (HERE/n).read_bytes()
def load(n,role):
    p=HERE/n
    m=types.ModuleType(role);m.__file__=str(p);sys.modules[role]=m
    exec(compile(read(n),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
def inverse(raw,edits):
    for e in reversed(edits):
        a,b=e["after"].encode(),e["before"].encode()
        need(raw.count(a)==e["count"]==1,"one exact whole inverse")
        raw=raw.replace(a,b,1)
    return raw
def apply(raw,edits):
    for e in edits:
        a,b=e["before"].encode(),e["after"].encode()
        need(raw.count(a)==e["count"]==1,"one exact whole forward")
        raw=raw.replace(a,b,1)
    return raw
def functions(raw):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def main():
    started=time.monotonic()
    need(__debug__ and not sys.flags.optimize,"all assertions enabled")
    resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20))
    pins=json.loads(read("input-lock.json"))
    before={}
    for n,p in pins.items():
        raw=read(n);need(len(raw)==p["bytes"] and sha(raw)==p["sha256"],"complete input "+n)
        before[n]=raw
        if n.endswith(".py"):compile(raw,str(HERE/n),"exec",dont_inherit=True,optimize=0)
    def audit(event,args):
        if event in ("subprocess.Popen","os.system","os.posix_spawn","os.fork","socket.connect","socket.bind"):
            raise RuntimeError("source-only verification rejects child/network: "+event)
    sys.addaudithook(audit)
    inv=json.loads(read("viewinfo-inverse.json"))
    old_observer,new_observer=read("basis-observer-current.py"),read("observer-effective.py")
    old_preparer,new_preparer=read("basis-preparer-current.py"),read("prepare_execution_generator_wheel_fe_viewinfo_v1.py")
    for label,old,new in (("observer",old_observer,new_observer),("preparer",old_preparer,new_preparer)):
        proof=inv[label]
        need(sha(old)==proof["original"]["sha256"] and len(old)==proof["original"]["bytes"],"whole old "+label)
        need(sha(new)==proof["derived"]["sha256"] and len(new)==proof["derived"]["bytes"],"whole new "+label)
        need(apply(old,proof["edits"])==new and inverse(new,proof["edits"])==old,"both directions entire "+label)
    old_fn,new_fn=functions(old_observer),functions(new_observer)
    need(old_fn.keys()==new_fn.keys(),"all observer functions preserved")
    changed=sorted(n for n in old_fn if old_fn[n]!=new_fn[n])
    need(changed==["configure"],"only source configuration changed")
    data=json.loads(read("source-contract.json"));profile=json.loads(read("profile.json"))
    cap=json.loads(read("captured-constructor-closure.json"))
    actual={n:s.encode() for n,s in cap["actual"].items()}
    historical={n:s.encode() for n,s in cap["historical"].items()}
    domain=load("basis-constructor_domain.py","complete_captured_original35_constructor_domain")
    kwargs=dict(pins_path=HERE/"constructor-domain-pins.json",
                guard_path=HERE/"bounded_guard.py",partition_path=HERE/"fe_partition.py")
    selected,full=domain.semantic_domain(actual,historical,profile["function_pins"],
                                        data["constructor_names"],profile,data,**kwargs)
    need(full["selected_whole_bodies"]==27 and full["unchanged_whole_bodies"]==24,"all 27 original bodies")
    # Explicitly synthetic metadata only tests identity discrimination in the new
    # consumer block. No physical build or actual runtime qualification is claimed.
    directory=Path("/synthetic-viewinfo-interface-test-only")
    build=dict(source_sha256="synthetic-current-source-only",
               native_sha256="synthetic-current-native-only",
               functions=3395,units_planned=29)
    build_raw=(json.dumps(build,sort_keys=True)+"\n").encode()
    transition=dict(schema="heptatorch.successor.original35-constructor-source-proof.v1",
        actual_source_sha256=build["source_sha256"],actual_native_sha256=build["native_sha256"],
        actual_functions=3395,actual_units=29,actual_build_directory=str(directory),
        actual_build_sha256=sha(build_raw),selected_whole_bodies=27,
        actual_selected_function_pins=selected,
        historical_selected_function_pins=full["historical_body_sha256"],
        actual_constructor_domain=full,source_admission_only=True,
        native_execution_performed=False,numerical_qualification_transferred=False,
        original_observe_frozen_domain_unchanged=True)
    class Inputs:
        def bind(self,path):
            need(path==directory/"build.json","one exact synthetic metadata fixture path")
            return build_raw
    oldblock=inv["observer"]["edits"][0]["before"]
    newblock=inv["observer"]["edits"][0]["after"]
    def scope(t=None,b=None,c=None):
        return dict(require=need,sha=sha,json=json,
                    constructor_transition=transition if t is None else t,
                    build=build,directory=directory,inputs=Inputs(),
                    bodies=actual if b is None else b,config=profile if c is None else c,
                    VIEWINFO_ROOT_FUNCTIONS=tuple(data["viewinfo_root_names"]))
    def execute(block,env):
        dedented="\n".join(line[4:] if line.startswith("    ") else line for line in block.splitlines())+"\n"
        exec(compile(dedented,"<exact-observer-admission-block>","exec",dont_inherit=True,optimize=0),env)
        return env
    try:execute(oldblock,scope())
    except ValueError as e:old_failure=str(e)
    else:raise AssertionError("the unchanged old hash loop must reproduce its actual rejection")
    need(old_failure=="ViewInfo root contract changed: to_view_base_node","exact old ViewInfo refusal")
    admitted=execute(newblock,scope())
    need(admitted["viewinfo_pins"]=={n:profile["function_pins"][n] for n in data["viewinfo_root_names"]},
         "all published historical ViewInfo pins unchanged")
    need(admitted["actual_viewinfo_pins"]=={n:sha(actual[n]) for n in data["viewinfo_root_names"]},
         "all actual whole ViewInfo body pins retained separately")
    rejects=[]
    def refused(label,fn):
        try:fn()
        except (ValueError,KeyError,TypeError,AssertionError) as e:
            rejects.append(dict(label=label,error_type=type(e).__name__,error=str(e)))
        else:raise AssertionError("negative control was admitted: "+label)
    def transition_change(key,value):
        t=copy.deepcopy(transition);t[key]=value;return execute(newblock,scope(t=t))
    refused("wrong-current-source",lambda:transition_change("actual_source_sha256","wrong"))
    refused("wrong-current-image",lambda:transition_change("actual_native_sha256","wrong"))
    refused("wrong-physical-receipt-pin",lambda:transition_change("actual_build_sha256","wrong"))
    refused("wrong-directory",lambda:transition_change("actual_build_directory","/wrong"))
    refused("truncated-selected-body-count",lambda:transition_change("selected_whole_bodies",26))
    refused("native-qualification-transfer",lambda:transition_change("native_execution_performed",True))
    refused("numerical-qualification-transfer",lambda:transition_change("numerical_qualification_transferred",True))
    t=copy.deepcopy(transition);t["actual_constructor_domain"]["ViewInfo_body_inverses"]["to_view_base_node"]["whole_body_inverse_exact"]=False
    refused("incomplete-private-base-body-inverse",lambda:execute(newblock,scope(t=t)))
    t2=copy.deepcopy(transition);t2["actual_constructor_domain"]["graph_reset_domain"]["all_lengths_proved_by_induction"]=False
    refused("missing-all-length-reset-proof",lambda:execute(newblock,scope(t=t2)))
    b=dict(actual);b["to_view_base_node"]+=b"\n"
    refused("actual-body-corruption",lambda:execute(newblock,scope(b=b)))
    c=copy.deepcopy(profile);c["function_pins"]["to_view_base_node"]="wrong"
    refused("published-contract-corruption",lambda:execute(newblock,scope(c=c)))
    for name in ("graph_reset","to_view_base_node","to_view_base_release","u1542_rankn_adview_geometry_valid"):
        corrupted=dict(actual);corrupted[name]+=b"\n"
        refused("complete-domain-body-"+name,
                lambda changed=corrupted:domain.semantic_domain(changed,historical,profile["function_pins"],
                    data["constructor_names"],profile,data,**kwargs))
    need(len(rejects)==15,"all fifteen meaningful rejection controls")
    need(all(read(n)==raw for n,raw in before.items()),"all complete inputs remain unchanged")
    result=dict(schema="heptatorch.original35-viewinfo-source-adapter-preflight.v1",
        status="PASS_COMPLETE_CAPTURED27_DOMAIN_AND_SOURCE_ADAPTER_ONLY",
        elapsed_seconds=time.monotonic()-started,inputs=pins,
        actual_capture_source_sha256=cap["source_sha256"],
        complete_capture_raw_sha256=cap["capture_raw_sha256"],
        selected_captured_bodies=len(actual),selected_whole_bodies=27,
        original_hash_loop_failure=old_failure,complete_constructor_domain=full,
        observer_whole_inverse=inv["observer"],preparer_whole_inverse=inv["preparer"],
        unchanged_observer_functions=sorted(set(old_fn)-set(changed)),
        published_ViewInfo_body_pins=admitted["viewinfo_pins"],
        actual_ViewInfo_body_pins=admitted["actual_viewinfo_pins"],
        negative_controls=rejects,metadata_fixture_is_synthetic=True,
        physical_current_build_admission_performed=False,
        complete_original206_source_inverse_still_required=True,
        full_original33_consumer_execution_still_required=True,
        original_Owner_and_numerical_bodies_changed=False,
        native_execution_performed=False,torch_execution_performed=False,
        numerical_qualification_transferred=False,all_inputs_unchanged=True)
    raw=(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
    with (HERE/"source-preflight.json").open("xb") as out:out.write(raw)
    print(json.dumps(dict(status=result["status"],bytes=len(raw),sha256=sha(raw),
                          elapsed_seconds=result["elapsed_seconds"],negative_controls=len(rejects))),flush=True)
if __name__=="__main__":main()
