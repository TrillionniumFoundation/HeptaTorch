#!/usr/bin/env python3
"""Pure whole-source census bound to actual fresh65 products. No native/MACHINE execution."""
import hashlib,importlib.util,json,os,re,resource,signal,time
from pathlib import Path
R=Path(__file__).resolve().parent;P=R/"source-v1/package";N=R/"native38b5a8b2-adam-held-view-root-local-v1";BPATH=P/"tools/current_runtime/build.py"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15);start,cpu=time.monotonic(),time.process_time()
 bb=BPATH.read_bytes();assert len(bb)==18797 and pin(bb)["sha256"]=="e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"
 sp=importlib.util.spec_from_file_location("original_builder",BPATH);B=importlib.util.module_from_spec(sp);sp.loader.exec_module(B)
 raw=(N/"cold/build.json").read_bytes();assert pin(raw)["sha256"]=="289c2874033179cb0bcb877e6d9ad11660eb2aff3046b4f059faa301450f9d67";build=json.loads(raw)
 profile=json.loads((P/"PROFILE.json").read_bytes());mr=P/profile["source_manifest"];manifest=json.loads(mr.read_bytes());assert len(manifest["units"])==len(build["units"])==64
 rows=[];totals=dict(definitions=0,exports=0,imports=0,call_instructions=0,imported_call_instructions=0)
 for unit,record in zip(manifest["units"],build["units"]):
  assert unit["name"]==record["name"];src=(mr.parent/unit["path"]).read_bytes();compiled=(N/"cold"/(unit["name"]+".hepta")).read_bytes();assert src==compiled and pin(src)["sha256"]==unit["sha256"]==record["source_sha256"]
  q=B.parse_source(src,unit=True);calls=[x.decode()for x in re.findall(rb'"function":"([A-Za-z0-9_]+)"',src)];assert all(x in q["signatures"]for x in calls)
  row=dict(unit=unit["name"],source=pin(src),object_sha256=record["object_sha256"],definitions=len(q["definitions"]),exports=len(q["exports"]),imports=len(q["imports"]),call_instructions=len(calls),imported_call_instructions=sum(x in q["imports"]for x in calls),call_targets=sorted(set(calls)),imported_targets=sorted(set(calls)&set(q["imports"])))
  rows.append(row)
  for k in totals:totals[k]+=row[k]
 out=dict(status="PASS_COMPLETE64_SOURCE_CALL_POPULATION",native_executed=False,machine_code_decoded=False,source=profile["source_counts"],profile=pin((P/"PROFILE.json").read_bytes()),build=pin(raw),units=rows,totals=totals,stack=build["stack"],limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 assert out["CPU_seconds"]<=10 and out["wall_seconds"]<15;signal.alarm(0);b=(json.dumps(out,sort_keys=True,indent=2)+"\n").encode();path=R/"COMPLETE64_SOURCE_CALL_POPULATION.json"
 with path.open("xb")as f:assert f.write(b)==len(b)
 assert path.read_bytes()==b;print(json.dumps(dict(report=pin(b),totals=totals,stack=build["stack"],CPU_seconds=out["CPU_seconds"],wall_seconds=out["wall_seconds"])),flush=True)
if __name__=="__main__":main()
