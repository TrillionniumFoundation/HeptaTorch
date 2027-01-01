#!/usr/bin/env python3
"""New fixed-Torch intermediate observation from previously captured legal case19 state; no cohort rerun."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import resource
import signal
import struct
import sys
import time
import traceback

CASES={"bytes":43608,"sha256":"56adc2be4e45539fcd837760ea39b9b2827f103e26ddebbdfd9dd5eddd1a4e7e"}
SCENARIO={"bytes":6216,"sha256":"68115ddf941c0da5d3d75cc48e898243afcf183223715a72e135f1423c41a124"}
COMMON={"bytes":7030,"sha256":"c9d28acd47f3863e3aeeda9b32d784da008bad08c90d9ad83d0c47e8b4e193d6"}
RMSPROP={"bytes":20682,"sha256":"43cc76cb0426d92a119abd17c6ceea7a6f9d9c865bef04f4913053c13e724b10"}
REFERENCE={"bytes":1829080,"sha256":"c388a0e1334c4b11c5e9820535297ca320f20c4e2ac0c6440057c0a925949bc9"}
COMPONENT={"bytes":20281,"sha256":"44f2ca94475fd8a49e0170c2bc4d1f063397f5e86b68d208a51d56863f5a3205"}
THREADS=("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS")

def load(raw,path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec"),module.__dict__)
    return module

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("site","manifest","frozen","common","scenarios","cases","reference","component","output"):
        ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args()
    raw=a.common.read_bytes()
    if len(raw)!=COMMON["bytes"] or hashlib.sha256(raw).hexdigest()!=COMMON["sha256"]:
        raise ValueError("complete fixed reference common helper")
    C=load(raw,a.common,"_rmsprop_reference_common")
    out=C.plain_path(a.output);C.need(not out.exists(),"fresh fixed-Torch intermediate observation")
    out.mkdir(parents=True)
    start=time.monotonic();cpu=time.process_time()
    report={"schema":"heptatorch.rmsprop-public-f32.fixed-Torch-case19-intermediates.v1","status":"FAIL",
            "limits":{"CPU_seconds":90,"wall_seconds":120,"outer_seconds":150,"address_space_bytes":2147483648,"nice":19},
            "cases":[],"Torch_executed":False,"native_executed":False,"source_VM_executed":False,
            "old_environment_identity_inherited":False,"system_dynamic_library_closure_claimed":False,
            "damaged_owner_cases":0,"malformed_wire_cases":0,"reference_attempt":1,"site_installed_by_this_run":False,
            "site_admission_kind":"new-self-contained-whole-fixed-site-case19-component-within-original-reference90-120",
            "failed_preparation_admissions_inherited":False}
    try:
        resource.setrlimit(resource.RLIMIT_CPU,(90,90))
        resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
        signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError("original120wall reference")))
        signal.alarm(120)
        C.need(os.getpriority(os.PRIO_PROCESS,0)>=19,"nice19")
        C.need(platform.system()=="Linux" and platform.machine()=="x86_64" and sys.version_info[:2]==(3,12),"new Linux CP312 identity")
        C.need(os.environ.get("ATEN_CPU_CAPABILITY")=="avx2" and all(os.environ.get(k)=="1" for k in THREADS),"fixed AVX2 and all five thread limits")
        scenario_raw,scenario_id=C.read(a.scenarios,SCENARIO)
        cases_raw,cases_id=C.read(a.cases,CASES)
        S=load(scenario_raw,a.scenarios,"_fixed_rmsprop_scenarios")
        cases=C.parse(cases_raw)
        C.need(cases["expected_cases"]==20 and cases["expected_stages"]==180
               and cases["stages"]==list(S.STAGES) and len(cases["cases"])==20,"fixed twenty/nine population")
        auditor_path=a.common.with_name("INSTALL_AND_AUDIT_FIXED10.v3.py")
        auditor_raw,auditor_id=C.read(auditor_path,{"bytes":20038,"sha256":"2d31461e7346eff82c912b2993ef3566019a2d98eaaf093adac0431e27d2c7f5"})
        A=load(auditor_raw,auditor_path,"_rmsprop_complete_site_auditor")
        lock,lock_identity=C.load_lock(a.frozen)
        old_raw,old_identity=C.read(a.manifest,C.OLD_MANIFEST_PIN)
        old=C.parse(old_raw);site=C.plain_path(a.site)
        C.need(site.name=="site-v2" and site.parent.name=="reference-download","original fixed site role")
        manifest,relations=A.inspect_site(C,site,old,lock,site.parent,out/"site-admission")
        C.need(not relations["changed_paths"] and len(manifest)==15400,"all original15400 full bodies")
        manifest_raw=C.canonical(manifest)
        manifest_id=C.put(out/"site-admission/INSTALLED_SITE_MANIFEST.json",manifest_raw)
        relation_id=C.put(out/"site-admission/COMPLETE_READONLY_RECORD_RELATION.json",C.canonical(relations))
        report["initial_site_admission"]={"complete_record_relation":relation_id,"manifest":manifest_id,
                                         "old_manifest":old_identity,"fixed10_lock":lock_identity,
                                         "all15400_frozen_bodies_equal":True,"full_final_physical_reread_pending":True}
        fixed_rmsprop,rmsprop_id=C.read(site/"torch/optim/rmsprop.py",RMSPROP)
        C.put(out/"fixed-source/rmsprop.py",fixed_rmsprop)
        sys.path.insert(0,str(site))
        import torch
        report["Torch_executed"]=True
        C.need(Path(torch.__file__).resolve().is_relative_to(site.resolve()),"actual Torch import from restored site")
        C.need(torch.__version__=="2.15.0+cpu"
               and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","actual fixed Torch build")
        torch.set_num_threads(1);torch.set_num_interop_threads(1)
        C.need(torch.get_num_threads()==torch.get_num_interop_threads()==1,"actual one-thread execution")
        C.need(torch.get_default_dtype() is torch.float32,"fixed default F32 step state")
        C.need(torch.backends.cpu.get_cpu_capability()=="AVX2","actual AVX2 selected")
        class Backend:
            @staticmethod
            def make(words,shape,strides,offset,requires,keep):
                literal=bytearray(S.packed(words))
                base=(torch.frombuffer(literal,dtype=torch.float32) if words
                      else torch.empty((0,),dtype=torch.float32))
                view=base.as_strided(shape,strides,offset)
                value=view.detach().requires_grad_(requires)
                keep.extend((literal,base,view,value))
                return value
            @staticmethod
            def optimizer(groups):
                return torch.optim.RMSprop(groups)
            @staticmethod
            def grad_enabled():
                return torch.is_grad_enabled()
            @staticmethod
            def close_optimizer(optimizer):
                return None
            @staticmethod
            def storage_identity(value):
                return value.untyped_storage()._cdata
            @staticmethod
            def tensor_snapshot(value):
                C.need(isinstance(value,torch.Tensor) and value.dtype is torch.float32,"F32 parameter/state tensor")
                logical=bytes(value.detach().contiguous().reshape(-1).view(torch.uint8).tolist())
                storage=bytes(value.untyped_storage())
                return {"dtype":0,"rank":value.dim(),"count":value.numel(),
                        "shape":list(value.shape),"strides":list(value.stride()),
                        "storage_offset":value.storage_offset(),"storage_nbytes":len(storage),
                        "logical_bits":S.bits(logical),"storage_words":S.bits(storage),
                        "requires_grad":bool(value.requires_grad),"is_leaf":bool(value.is_leaf),
                        "version":value._version}
        reference_raw,reference_id=C.read(a.reference,REFERENCE)
        component_raw,component_id=C.read(a.component,COMPONENT)
        reference=C.parse(reference_raw);component=C.parse(component_raw)
        C.need(reference["status"]=="PASS_COMPLETE_FIXED_TORCH_RMSPROP20_180_OBSERVATIONS"
               and component["status"]=="PASS_COMPLETE_NEW_ORIGINAL_HIA_COMPONENT_OBSERVATION","fixed captured successful roles")
        captured=reference["cases"][19]
        before_state=captured["stages"][5]["observed"];after_state=captured["stages"][6]["observed"]
        C.need(captured["case"]==19 and captured["name"]=="broadcast-gradient-rows17"
               and before_state["parameters"][0]["parameter"]["shape"]==[2,17],"exact original ordinary case19")
        keep=[];observed=[]
        def tensor(record):
            C.need(record["dtype"]==0,"all component inputs F32")
            value=Backend.make(record["storage_words"],record["shape"],record["strides"],record["storage_offset"],False,keep)
            snap=Backend.tensor_snapshot(value)
            for key in ("dtype","rank","count","shape","strides","storage_offset","storage_nbytes","logical_bits","storage_words"):
                C.need(snap[key]==record[key],"exact captured input tensor geometry and all bits "+key)
            return value
        p=tensor(before_state["parameters"][0]["parameter"])
        g=tensor(before_state["parameters"][0]["gradient"])
        states={row["key"]:tensor(row["tensor"]) for row in before_state["state"][0]}
        expected={row["key"]:row["tensor"] for row in after_state["state"][0]}
        group=before_state["param_groups"][0]
        def capture(name,value):
            snap=Backend.tensor_snapshot(value);observed.append({"operation":name,"tensor":snap})
            C.put(out/"intermediates"/(name+".json"),C.canonical(observed[-1]))
            return snap
        with torch.no_grad():
            grad=-g if group["maximize"] else g
            capture("01-maximize",grad)
            if group["weight_decay"]!=0:
                grad=grad.add(p,alpha=group["weight_decay"])
            grad_snap=capture("02-weight-decay",grad)
            square=states["square_avg"]
            square.mul_(group["alpha"]);capture("03-square-decay",square)
            square.addcmul_(grad,grad,value=1-group["alpha"]);square_snap=capture("04-square-update",square)
            average=states["grad_avg"]
            average.lerp_(grad,1-group["alpha"]);average_snap=capture("05-gradient-average",average)
            variance=square.addcmul(average,average,value=-1);capture("06-centered-variance",variance)
            denominator=variance.sqrt_();capture("07-square-root",denominator)
            denominator.add_(group["eps"]);denominator_snap=capture("08-denominator",denominator)
            momentum=states["momentum_buffer"]
            momentum.mul_(group["momentum"]);decayed_snap=capture("09-momentum-decay",momentum)
            quotient=grad.div(denominator);quotient_snap=capture("10-separate-quotient",quotient)
            separate=momentum.add(quotient);separate_snap=capture("11-separate-momentum-add",separate)
            momentum.addcdiv_(grad,denominator);momentum_snap=capture("12-original-addcdiv",momentum)
            p.add_(momentum,alpha=-group["lr"]);parameter_snap=capture("13-parameter-update",p)
        for name,snap in (("square_avg",square_snap),("grad_avg",average_snap),("momentum_buffer",momentum_snap)):
            for key in ("dtype","rank","count","shape","strides","storage_offset","storage_nbytes","logical_bits","storage_words"):
                C.need(snap[key]==expected[name][key],"new exact-intermediate sequence reproduces old complete captured "+name+"/"+key)
        for key in ("dtype","rank","count","shape","strides","storage_offset","storage_nbytes","logical_bits","storage_words"):
            C.need(parameter_snap[key]==after_state["parameters"][0]["parameter"][key],"captured parameter after same legal component")
        rows=[]
        for i,hia in enumerate(component["observations"]):
            C.need(hia["index"]==i,"all34 original HIA components")
            rows.append({"index":i,"gradient":grad_snap["logical_bits"][i],"square":square_snap["logical_bits"][i],
                         "average":average_snap["logical_bits"][i],"denominator":denominator_snap["logical_bits"][i],
                         "decayed_momentum":decayed_snap["logical_bits"][i],"separate_quotient":quotient_snap["logical_bits"][i],
                         "separate_momentum_add":separate_snap["logical_bits"][i],"addcdiv_momentum":momentum_snap["logical_bits"][i],
                         "HIA":hia,"first_difference_fields":[key for key,hkey in
                         (("gradient","gradient"),("square","variance"),("average","average"),("denominator","original_denominator"))
                         if {"gradient":grad_snap,"square":square_snap,"average":average_snap,"denominator":denominator_snap}[key]["logical_bits"][i]!=hia[hkey]]})
        C.put(out/"COMPLETE_INTERMEDIATES.json",C.canonical(observed))
        rows_id=C.put(out/"COMPLETE_ELEMENT_COMPARISON.json",C.canonical(rows))
        report["cases"]=[{"original_case":19,"source_stage":5,"target_stage":6,"ordinary_tensor_inputs_only":True,
                         "captured_after_all_bits_reproduced":True,"elements":rows,"intermediate_operations":len(observed)}]
        report["old_reference20_or_native20_rerun"]=False
        report["captured_reference"]=reference_id;report["original_HIA_component"]=component_id
        report["complete_element_comparison"]=rows_id
        for path,pin,identity in ((a.reference,REFERENCE,reference_id),(a.component,COMPONENT,component_id)):
            _,again=C.read(path,pin);C.need(again==identity,"captured component input full final reread")
        C.check_same_physical(site,manifest)
        for path,expected,identity in ((a.scenarios,SCENARIO,scenario_id),(a.cases,CASES,cases_id),
                                     (a.manifest,C.OLD_MANIFEST_PIN,old_identity),
                                     (a.frozen/"FIXED_INPUTS.json",C.LOCK_PIN,lock_identity),
                                     (auditor_path,C.pin(auditor_raw),auditor_id),
                                     (out/"site-admission/INSTALLED_SITE_MANIFEST.json",C.pin(manifest_raw),manifest_id),
                                     (site/"torch/optim/rmsprop.py",RMSPROP,rmsprop_id)):
            _,again=C.read(path,expected);C.need(again==identity,"complete reference input final reread")
        C.need(a.common.read_bytes()==raw,"complete common helper final reread")
        usage=resource.getrusage(resource.RUSAGE_CHILDREN)
        total_cpu=time.process_time()-cpu+usage.ru_utime+usage.ru_stime
        wall=time.monotonic()-start
        C.need(total_cpu<=90 and wall<=120,"original reference whole CPU90/wall120")
        report.update(status="PASS_COMPLETE_FIXED_TORCH_CASE19_INTERMEDIATE_OBSERVATION",
                      completed_components=1,observed_elements=34,observed_intermediates=13,
                      recovered_site_manifest=manifest_id,complete_readonly_record_relation=relation_id,
                      complete_site_final_physical_reread=True,all15400_frozen_bodies_equal=True,
                      fixed_cases=cases_id,scenario_source=scenario_id,actual_RMSprop_source=rmsprop_id,
                      actual_torch_version=torch.__version__,actual_torch_git=torch.version.git_version,
                      actual_cpu_capability=torch.backends.cpu.get_cpu_capability(),
                      actual_threads=[torch.get_num_threads(),torch.get_num_interop_threads()],
                      original_numerical_budget_preserved=True,
                      numerical_native_agreement_claimed=False,
                      observed_total_CPU_seconds=total_cpu,observed_wall_seconds=wall)
    except BaseException as ex:
        usage=resource.getrusage(resource.RUSAGE_CHILDREN)
        report.update(failure={"type":type(ex).__name__,"message":str(ex),"traceback":traceback.format_exc()},
                      observed_total_CPU_seconds=time.process_time()-cpu+usage.ru_utime+usage.ru_stime,
                      observed_wall_seconds=time.monotonic()-start)
    finally:
        C.put(out/"REPORT.json",C.canonical(report))
        print(json.dumps({"status":report["status"],"complete_cases":len(report["cases"]),
                          "report":C.pin(C.canonical(report))},sort_keys=True),flush=True)
    return 0 if report["status"]=="PASS_COMPLETE_FIXED_TORCH_CASE19_INTERMEDIATE_OBSERVATION" else 1

if __name__=="__main__":
    raise SystemExit(main())
