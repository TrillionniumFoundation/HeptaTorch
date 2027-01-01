#!/usr/bin/env python3
"""Seal completed F64 Adam source/application evidence without executing a model."""
import base64,hashlib,json,os,resource,signal,stat,time,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/owner/adam-f64-state-v1")
OUT=ROOT/"core-delivery-v2"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular unique source");b=p.read_bytes();t=p.lstat();fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns");need(all(getattr(s,k)==getattr(t,k)for k in fields) and len(b)==s.st_size,"stable whole read "+str(p));return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:need(f.write(b)==len(b),"whole create")
 need(read(p)==b,"output whole readback")
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 start,cpu=time.monotonic(),time.process_time();OUT.mkdir(parents=True,exist_ok=False)
 raw=read(ROOT/"source-v1/COMPLETE_SOURCE_RELATION.json.zlib");z=zlib.decompressobj();body=z.decompress(raw)+z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail,"complete zlib EOF")
 need(pin(raw)["sha256"]=="2723700a620429238eee9cab154cfa07b3430460ccc8b74fa272993db9ae169a","original compressed proof")
 need(pin(body)["sha256"]=="82bf0a3aa43d83a18fdcde9d903766ab3b944f2db2b335fe8e3512332f8c9fb6","whole decoded proof")
 relation=json.loads(body)
 need(relation["whole_runtime_inverse"] and relation["whole64_inverse"],"complete source inverse")
 need(relation["all4537_other_bodies_unchanged"] and relation["all63_other_units_unchanged"],"unchanged population")
 need(relation["new_blocks"]==2 and relation["new_operations"]==22 and relation["new_functions"]==0,"exact source delta")
 carrier=dict(schema="heptatorch.adam-f64.complete-source-relation-carrier.v1",encoding="base64 of complete original zlib bytes",original_relative_path="source-v1/COMPLETE_SOURCE_RELATION.json.zlib",encoded=pin(raw),decoded=pin(body),zlib_EOF=True,unused_data_bytes=0,unconsumed_tail_bytes=0,data=base64.b64encode(raw).decode())
 p=OUT/"COMPLETE_SOURCE_RELATION.zlib.base64.json";put(p,enc(carrier));c=json.loads(read(p));back=base64.b64decode(c["data"],validate=True);need(back==raw,"whole carrier inverse")
 selected=set()
 for pat in ("*.py","*.json","README.md"):
  selected.update(p for p in ROOT.glob(pat) if p.is_file())
 for name in ("context-v3/CONTEXT.json","context-v3/REPORT.json","source-v1/REPORT.json","source-v1/COMPLETE_PROFILE_INVERSE.json","source-v1/package/PROFILE.json","source-v1/package/source82/tools/current_runtime/source/manifest.json","client-source-v1/REPORT.json","client-source-v1/COMPLETE_CLIENT_SOURCE_RELATION.json","client-source-v1/CLIENT14_MANIFEST.json","image-binding-v1/REPORT.json","image-binding-v1/NATIVE_IMAGE_BINDING.json","nativefce3c16f-f64-inline-local-v1/REPORT.json","nativefce3c16f-f64-inline-local-v1/PRE_BUILD_INPUT_BINDING.json","nativefce3c16f-f64-inline-local-v1/builder.stdout","nativefce3c16f-f64-inline-local-v1/builder.stderr","nativefce3c16f-f64-inline-local-v1/cold/build.json","portable-apply-v1/REPORT.json"):
  selected.add(ROOT/name)
 for name in ("source-v1/before","source-v1/after","client-source-v1/client","source-process-v1","actual-reference24-v1/result/fixed-source"):
  selected.update(p for p in(ROOT/name).rglob("*") if p.is_file())
 for name in ("actual-old-public12-v1","actual-reference24-v1","actual-native24-v1"):
  for member in ("REQUEST.json","TERMINAL.json","stdout.original.log","stderr.original.log","result/REPORT.json"):selected.add(ROOT/name/member)
 selected.add(OUT/"COMPLETE_SOURCE_RELATION.zlib.base64.json")
 rows=[]
 for p in sorted(selected):
  b=read(p);rows.append(dict(path=str(p.relative_to(ROOT)),**pin(b)))
 need(len({r["path"] for r in rows})==len(rows),"unique evidence paths")
 native=json.loads(read(ROOT/"actual-native24-v1/result/REPORT.json"));term=json.loads(read(ROOT/"actual-native24-v1/TERMINAL.json"));old=json.loads(read(ROOT/"actual-old-public12-v1/result/REPORT.json"));ref=json.loads(read(ROOT/"actual-reference24-v1/result/REPORT.json"))
 need(native["completed_cases"]==native["passed_cases"]==24 and native["completed_stages"]==216,"complete native cohort")
 need(native["frames"]==17189 and native["public53_successes"]==216 and native["actual_Adam_steps"]==72,"full public population")
 need(term["exit_code"]==0 and term["stdout_EOF"] is True and term["stderr_EOF"] is True and term["all_owned_process_identities_gone"] is True,"true normal terminal")
 need(term["actual_child_CPU_seconds"]<=90 and term["complete_final_readback_elapsed_seconds"]<150,"actual original limits")
 need(old["F64_Adam_compatibility"] is False and old["completed_cases"]==12,"old lawful refusal preserved")
 need(ref["completed_cases"]==ref["passed_cases"]==24 and ref["completed_stages"]==216,"complete fixed Torch cohort")
 report=dict(schema="heptatorch.adam-f64.core-input-index.v1",status="PASS_COMPLETE_CORE_EVIDENCE_INDEX",files=rows,payload_count=len(rows),payload_bytes=sum(r["bytes"] for r in rows),complete_source_relation_carrier=pin(read(OUT/"COMPLETE_SOURCE_RELATION.zlib.base64.json")),source_proof_decoded=pin(body),actual_source_summary=dict(functions=4540,blocks=44506,instructions=210354,units=64),actual_native24_summary=dict(cases=24,stages=216,frames=17189,public53=216,Adam_steps=72,CPU_seconds=term["actual_child_CPU_seconds"],wall_seconds=term["elapsed_seconds"]),original14_caps_preserved=True,new_execution=False,new_qualification=False,full_raw_application_custody_pending=True,full_binary_native65_custody_pending=True,independent_MACHINE64_not_in_this_core=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 need(report["CPU_seconds"]<20 and report["wall_seconds"]<30,"evidence-only bounds")
 put(OUT/"CORE_INPUT_INDEX.json",enc(report));print(json.dumps({k:report[k] for k in("status","payload_count","payload_bytes","CPU_seconds","wall_seconds")}),flush=True)
if __name__=="__main__":main()
