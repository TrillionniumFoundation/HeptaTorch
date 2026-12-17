#!/usr/bin/env python3
"""Byte-exact source recovery; does not execute native code or transfer qualification."""
import hashlib, importlib.util, json, os, pathlib, resource, stat, sys, time, traceback
O=pathlib.Path(__file__).resolve().parent
R=O/"repository"
P=pathlib.Path("/workspace/scratch/d5c0a953b5f8/typed-inplace-integration-v1/donor2788.hepta")
PIN=dict(bytes=9143371,sha256="c532fc9227d24e823c919991cfc90987540f92f28e16f6f47e42caad3d20024c")
RESOURCE=dict(address_space_cap_bytes=512*1024**2,cpu_seconds=240,wall_seconds=300,
 output_cap_bytes=128*1024**2,filesystem_free_floor_bytes=512*1024**2,memory_available_floor_bytes=512*1024**2)
resource.setrlimit(resource.RLIMIT_AS,(RESOURCE["address_space_cap_bytes"],)*2)
resource.setrlimit(resource.RLIMIT_CPU,(RESOURCE["cpu_seconds"],)*2)
START=time.monotonic()
def need(v,m):
 if not v:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def stable(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"regular input "+str(path))
 raw=path.read_bytes();b=path.lstat()
 fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
 need(all(getattr(a,k)==getattr(b,k) for k in fields),"complete physical input stable "+str(path))
 return raw,{k:getattr(b,k) for k in fields}
def save(path,value):
 path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,sort_keys=True,indent=2)+chr(10));path.chmod(0o644)
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def resources():
 mem={}
 for line in pathlib.Path("/proc/meminfo").read_text().splitlines():
  key,value,*rest=line.split()
  if key=="MemAvailable:":mem["memory_available_bytes"]=int(value)*1024
 v=os.statvfs(O);mem["filesystem_free_bytes"]=v.f_bavail*v.f_frsize
 mem["output_allocated_bytes"]=sum(p.lstat().st_blocks*512 for p in O.rglob("*") if p.is_file())
 return mem
def guard():
 q=resources()
 need(q["filesystem_free_bytes"]>=RESOURCE["filesystem_free_floor_bytes"],"source recovery disk floor")
 need(q["memory_available_bytes"]>=RESOURCE["memory_available_floor_bytes"],"source recovery memory floor")
 need(q["output_allocated_bytes"]<=RESOURCE["output_cap_bytes"],"bounded source recovery output")
 need(time.monotonic()-START<RESOURCE["wall_seconds"],"bounded source recovery duration")
 return q
def check_inputs():
 q=json.loads((O/"fixed-inputs.json").read_bytes());result={}
 for row in q["files"]:
  raw,physical=stable(R/row["path"]);need(identity(raw)=={k:row[k] for k in ("bytes","sha256")},"full fixed Git source "+row["path"])
  result[row["path"]]=dict(identity=identity(raw),physical=physical,git_blob_sha=row["git_blob_sha"])
 return result
def output(stage,raw,proof):
 d=O/stage;d.mkdir(exist_ok=False);(d/"aggregate.hepta").write_bytes(raw);(d/"aggregate.hepta").chmod(0o644)
 save(d/"source-admission.json",proof)
 print(json.dumps(dict(stage=stage,source=identity(raw))),flush=True)
 return dict(aggregate=str(d/"aggregate.hepta"),source=identity(raw),proof=str(d/"source-admission.json"),proof_identity=identity((d/"source-admission.json").read_bytes()))
plan=dict(schema="heptatorch.donor2812.byte-recovery.v1",scope="exact full source recovery and source predicates only",
 resource_profile=RESOURCE,parent=str(P),expected_parent=PIN,
 fixed_source_ref="35c7298f15507b15ea5d8cd1de30c9e94a587b0f",native_executed=False,Torch_executed=False,
 full_historical_eight_ancestor_admission_executed=False,
 original_lookup_assemble_validate_structural_executed=True,
 original2805_complete_compose_bytes=True,original2812_complete_compose_bytes=True)
save(O/"plan.json",plan)
progress=[]
try:
 before_resources=guard();before=check_inputs();parent,physical=stable(P);need(identity(parent)==PIN,"entire actual2788 source")
 save(O/"before.json",dict(resources=before_resources,sources=before,parent=dict(path=str(P),identity=PIN,physical=physical)))
 lookup=module(R/"tools/current_runtime/rankn_inplace_logical_float_lookup_v3/compose.py","donor_recovery_exact_lookup")
 common=module(R/lookup.COMMON,"donor_recovery_exact_common")
 lock=json.loads((R/"tools/current_runtime/rankn_inplace_logical_float_lookup_v3/source-lock.json").read_bytes())
 p2789,derivation=lookup.assemble(parent)
 need(identity(p2789)==lock["source"]==dict(bytes=9145425,sha256="b12572ac9b6c9ba8c9e36247c3343ef99c9a2a11bbd4a00f31c20d8139d7fec9"),"entire recovered2789")
 verified=lookup.validate(parent,p2789,lock,common)
 structural=lookup.structural(parent,p2789)
 progress.append(output("source2789",p2789,dict(status="PASS_BYTE_EXACT_LOOKUP_RECOVERY_WITH_COMPLETE_VALIDATION",parent=PIN,source=identity(p2789),
  derivation=derivation,complete_validation=verified,complete_structural_check=structural,
  original_eight_ancestor_admission_executed=False,native_executed=False,runtime_qualified=False)))
 guard()
 m2805=module(R/"tools/current_runtime/rankn_f64_inplace_ad_support_v1/compose.py","donor_recovery_exact2805")
 p2805,proof2805=m2805.compose_bytes(p2789,R)
 need(identity(p2805)==dict(bytes=9197173,sha256="a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd"),"entire recovered2805")
 need(m2805.inverse(p2805,json.loads((R/"tools/current_runtime/rankn_f64_inplace_ad_support_v1/source-lock.json").read_bytes()))==p2789,"entire2805 inverse")
 progress.append(output("source2805",p2805,proof2805));guard()
 m2812=module(R/"tools/current_runtime/rankn_f64_saved_fix_v1/compose.py","donor_recovery_exact2812")
 p2812,proof2812=m2812.compose_bytes(p2805,R)
 expected=dict(bytes=9219023,sha256="768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b")
 need(identity(p2812)==expected,"entire recovered2812")
 need(m2812.inverse(p2812,json.loads((R/"tools/current_runtime/rankn_f64_saved_fix_v1/source-lock.json").read_bytes()))==p2805,"entire2812 inverse")
 progress.append(output("source2812",p2812,proof2812))
 after=check_inputs();parent_after,physical_after=stable(P)
 need(before==after and parent_after==parent and physical_after==physical,"all31 complete fixed inputs and parent bytes/physical identities unchanged")
 after_resources=guard()
 report=dict(**plan,status="PASS_COMPLETE_BYTE_EXACT_2788_2789_2805_2812_SOURCE_RECOVERY",
  stages=progress,before=before,after=after,all_inputs_unchanged=True,parent_before_after=dict(identity=PIN,physical=physical),
  elapsed_seconds=time.monotonic()-START,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
  before_resources=before_resources,after_resources=after_resources,runtime_qualified=False,default_profile_changed=False)
 save(O/"report.json",report);print(json.dumps(dict(status=report["status"],source=expected,elapsed_seconds=report["elapsed_seconds"],peak_rss_kib=report["peak_rss_kib"])),flush=True)
except BaseException as exc:
 save(O/"failure.json",dict(**plan,status="FAIL_SOURCE_RECOVERY_RETAINED",error=repr(exc),traceback=traceback.format_exc(),
  elapsed_seconds=time.monotonic()-START,completed_stages=progress,resources=resources()))
 raise
