#!/usr/bin/env python3
"""Self-contained fixed-site whole admission and Adagrad20 under the original90/120 reference budget."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import resource
import signal
import sys
import time
import traceback

CASES={"bytes":48903,"sha256":"2309633184a8c78e11fd3bd8465032b00d2eb945367934d681e51f12195a4e9e"}
SCENARIO={"bytes":6220,"sha256":"0ec679df8c6311df6006202e9379a55021218c380f58bcbbabdc8b1dfc0ed3d5"}
COMMON={"bytes":7030,"sha256":"c9d28acd47f3863e3aeeda9b32d784da008bad08c90d9ad83d0c47e8b4e193d6"}
ADAGRAD={"bytes":22983,"sha256":"e17d16d88f958e19b4c19af1eea77fe4569ea1ed452b6709788978aada7d297e"}
THREADS=("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS")

def load(raw,path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec"),module.__dict__)
    return module

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("site","manifest","frozen","common","scenarios","cases","output"):
        ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args()
    raw=a.common.read_bytes()
    if len(raw)!=COMMON["bytes"] or hashlib.sha256(raw).hexdigest()!=COMMON["sha256"]:
        raise ValueError("complete fixed reference common helper")
    C=load(raw,a.common,"_adagrad_reference_common")
    out=C.plain_path(a.output);C.need(not out.exists(),"fresh Adagrad Torch observation")
    out.mkdir(parents=True)
    start=time.monotonic();cpu=time.process_time()
    report={"schema":"heptatorch.adagrad-public-f32.fixed-Torch20-reference.v1","status":"FAIL",
            "limits":{"CPU_seconds":90,"wall_seconds":120,"outer_seconds":150,"address_space_bytes":2147483648,"nice":19},
            "cases":[],"Torch_executed":False,"native_executed":False,"source_VM_executed":False,
            "old_environment_identity_inherited":False,"system_dynamic_library_closure_claimed":False,
            "damaged_owner_cases":0,"malformed_wire_cases":0,"reference_attempt":1,"site_installed_by_this_run":False,
            "site_admission_kind":"self-contained-whole-fixed-site-within-original-reference90-120",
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
        S=load(scenario_raw,a.scenarios,"_fixed_adagrad_scenarios")
        cases=C.parse(cases_raw)
        C.need(cases["expected_cases"]==20 and cases["expected_stages"]==180
               and cases["stages"]==list(S.STAGES) and len(cases["cases"])==20,"fixed twenty/nine population")
        auditor_path=a.common.with_name("INSTALL_AND_AUDIT_FIXED10.v3.py")
        auditor_raw,auditor_id=C.read(auditor_path,{"bytes":20038,"sha256":"2d31461e7346eff82c912b2993ef3566019a2d98eaaf093adac0431e27d2c7f5"})
        A=load(auditor_raw,auditor_path,"_adagrad_complete_site_auditor")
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
        fixed_adagrad,adagrad_id=C.read(site/"torch/optim/adagrad.py",ADAGRAD)
        C.put(out/"fixed-source/adagrad.py",fixed_adagrad)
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
            def optimizer(groups,constructor):
                return torch.optim.Adagrad(groups,**constructor)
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
        stage_paths=[]
        def emit(case,index,row):
            path=out/f"case-{case:02d}"/f"stage-{index:02d}.json"
            stage_paths.append({"case":case,"stage":index,"path":path.relative_to(out).as_posix(),
                                "identity":C.put(path,C.canonical(row))})
        for expected,case in enumerate(cases["cases"]):
            C.need(case["case"]==expected,"canonical fixed case order")
            row=S.run_case(case,Backend(),emit)
            C.put(out/f"case-{case['case']:02d}"/"COMPLETE.json",C.canonical(row))
            report["cases"].append(row)
        C.need(len(report["cases"])==20 and sum(x["stages_observed"] for x in report["cases"])==180,"full new observed population")
        C.put(out/"COMPLETE_STAGE_CUSTODY.json",C.canonical(stage_paths))
        C.check_same_physical(site,manifest)
        for path,expected,identity in ((a.scenarios,SCENARIO,scenario_id),(a.cases,CASES,cases_id),
                                     (a.manifest,C.OLD_MANIFEST_PIN,old_identity),
                                     (a.frozen/"FIXED_INPUTS.json",C.LOCK_PIN,lock_identity),
                                     (auditor_path,C.pin(auditor_raw),auditor_id),
                                     (out/"site-admission/INSTALLED_SITE_MANIFEST.json",C.pin(manifest_raw),manifest_id),
                                     (site/"torch/optim/adagrad.py",ADAGRAD,adagrad_id)):
            _,again=C.read(path,expected);C.need(again==identity,"complete reference input final reread")
        C.need(a.common.read_bytes()==raw,"complete common helper final reread")
        usage=resource.getrusage(resource.RUSAGE_CHILDREN)
        total_cpu=time.process_time()-cpu+usage.ru_utime+usage.ru_stime
        wall=time.monotonic()-start
        C.need(total_cpu<=90 and wall<=120,"original reference whole CPU90/wall120")
        report.update(status="PASS_COMPLETE_FIXED_TORCH_ADAGRAD20_180_OBSERVATIONS",
                      completed_cases=20,observed_stages=180,stage_custody=C.pin(C.canonical(stage_paths)),
                      recovered_site_manifest=manifest_id,complete_readonly_record_relation=relation_id,
                      complete_site_final_physical_reread=True,all15400_frozen_bodies_equal=True,
                      fixed_cases=cases_id,scenario_source=scenario_id,actual_Adagrad_source=adagrad_id,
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
    return 0 if report["status"]=="PASS_COMPLETE_FIXED_TORCH_ADAGRAD20_180_OBSERVATIONS" else 1

if __name__=="__main__":
    raise SystemExit(main())
