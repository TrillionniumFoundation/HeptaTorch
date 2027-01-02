#!/usr/bin/env python3
"""Read-only custody of three completed4068 seed cohorts; all original application bytes."""
import hashlib,json,os,resource,signal,stat,time,zipfile
from pathlib import Path
S=Path("/home/qq/HeptaTorch-work/precision-lowp-explicit-seed-r70-v1")
O=S/"native4068-three-cohort-custody-v1"
COHORTS=[
 ("lowp",S/"native-lowp12-4068-v1","4c6b7ccee2f7d76fb64a640d12c1d0011eb47aa1ec642f8b1610ad7e8133b8a2","1a2d6becf00-2493-22b8"),
 ("f64-leaf",S/"native-f64-leaf12-4068-v1","858a24faf18c7f78773fc9478293350f37d80f7ca3806cdf545b7f82316107de","1a2d6bf8357-2493-22c1"),
 ("f64-view",S/"native-f64-view12-4068-v1","fce3c53486daa77a445dd75a3106ee44ecef20c8d1cfa0584fda475dde639733","1a2d6bfa1ff-2493-22c4")]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def version(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular original")
 return [getattr(s,n)for n in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")]
def read(p):
 v=version(p);b=p.read_bytes();need(version(p)==v,"whole stable original read");return b,v
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole exclusive write");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback")
def tokens(b):
 return json.loads(b,parse_int=lambda x:("integer",x),parse_float=lambda x:("real",x),
  parse_constant=lambda x:(_ for _ in()).throw(ValueError("nonfinite JSON constant")))
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
 need(os.nice(0)==19,"nice19");start=time.monotonic();cpu=time.process_time();O.mkdir(exist_ok=False)
 entries=[];populations={};core=[];comparisons=[]
 for role,Q,want,job in COHORTS:
  qb,_=read(Q/"REQUEST.json");q=json.loads(qb);need(pin(qb)["sha256"]==want,"exact fixed request")
  rb,_=read(Q/"result/REPORT.json");r=json.loads(rb);tb,_=read(Q/"process/TERMINAL.json");t=json.loads(tb)
  need(r["status"]==q["expected_worker_status"]and r["completed_cases"]==r["passed_cases"]==12 and r["completed_stages"]==48,"actual complete report")
  need(t["status"]=="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL"and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["cleanup_complete"],"actual original terminal")
  population=sorted(p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file());populations[role]=population
  entries.extend((role+"/"+n,Q/n)for n in population)
  for key in("image_binding","machine","client_manifest"):
   p=Path(q[key]["path"]);b,_=read(p);need(pin(b)==q[key]["content"],"exact frozen external control "+key)
   entries.append((role+"/input-closure/"+key+".json",p))
  cm=json.loads(Path(q["client_manifest"]["path"]).read_bytes());client=Path(q["client"])/"heptatorch"
  need(len(cm)==16 and {p.relative_to(client).as_posix()for p in client.rglob("*.py")}==set(cm),"whole original client16")
  for n,want in sorted(cm.items()):
   b,_=read(client/n);need(pin(b)==want,"whole original client");entries.append((role+"/input-closure/client/"+n,client/n))
  ref,_=read(Path(q["reference"]["path"]));plan,_=read(Path(q["plan"]["path"]))
  need(pin(ref)==q["reference"]["content"]and pin(plan)==q["plan"]["content"],"whole fixed reference and plan")
  ar,er,pr=tokens(rb),tokens(ref),tokens(plan);need(len(ar["cases"])==len(er["cases"])==len(pr["cases"])==12,"exact complete case population")
  for i,(actual,expected,spec)in enumerate(zip(ar["cases"],er["cases"],pr["cases"])):
   need(actual["spec"]==expected["spec"]==spec,"complete exact numeric-token case spec")
   need(len(actual["stages"])==len(expected["stages"])==4,"four complete phases")
   for j,(a,e)in enumerate(zip(actual["stages"],expected["stages"])):
    need(a==e,"complete numeric-token observation mismatch "+role+"/"+str(i)+"/"+str(j))
    comparisons.append(dict(role=role,case=i,stage=j,all_keys_values_and_number_tokens_equal=True))
  for c in r["cases"]:
   trace=Q/"result"/("case-%02d"%c["case"])
   for name,want in c["complete_saved_files"].items():
    b,_=read(trace/name);need(pin(b)==want,"all original per-case stream pins")
  core.append(dict(role=role,job=job,request=pin(qb),report=pin(rb),terminal=pin(tb),reference=pin(ref),plan=pin(plan),
   cases=12,stages=48,status=r["status"],CPU_seconds=t["actual_child_CPU_seconds"],wall_seconds=t["elapsed_seconds"],
   actual_public53=r.get("actual_public53"),actual_backward=r.get("actual_backward"),differences=r.get("differences")))
 need(len(entries)==len({n for n,_ in entries}),"unique archive members")
 rows=[];total=0
 with zipfile.ZipFile(O/"ORIGINALS.zip","x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,p in entries:
   b,v=read(p);total+=len(b);need(total<=67108864,"original64MiB decoded capture cap")
   z.writestr(name,b);rows.append(dict(path=name,original_path=str(p),physical=v,**pin(b)))
 with zipfile.ZipFile(O/"ORIGINALS.zip")as z:
  need(z.namelist()==[x["path"]for x in rows],"whole archive population and order")
  for x in rows:need(pin(z.read(x["path"]))=={k:x[k]for k in("bytes","sha256","git_blob_sha")},"full member CRC and exact inverse")
 for role,Q,_,_ in COHORTS:
  need(populations[role]==sorted(p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()),"full original population unchanged")
 for x in rows:
  b,v=read(Path(x["original_path"]));need(v==x["physical"]and pin(b)=={k:x[k]for k in("bytes","sha256","git_blob_sha")},"whole original final content and physical recheck")
 zb=(O/"ORIGINALS.zip").read_bytes();idx=dict(schema="heptatorch.lowp4068.three-original-cohort-custody.v1",files=rows,total_bytes=total,zip=pin(zb),cohorts=core,
  source_native_capsule_duplicated=False,all_application_and_exact_client_control_inputs_included=True,
  source_object_image_inputs_remain_bound_by_original_complete316_input_binding=True,all_members_full_inverse=True,all_original_physical_versions_unchanged=True)
 ib=enc(idx);put(O/"INDEX.json",ib)
 comparison=dict(schema="heptatorch.lowp4068.independent-full-observations-number-token-compare.v1",status="PASS",cohorts=core,complete_cases=36,complete_stages=144,comparisons=comparisons,
  specification_and_every_stage_full_object_equal=True,number_lexemes_preserved=True,original_criteria_not_changed=True,native_reexecuted=False,Torch_reexecuted=False)
 cb=enc(comparison);put(O/"INDEPENDENT_144_COMPARISON.json",cb)
 used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=10 and wall<=15,"original capture10CPU15wall256MiB")
 report=dict(schema="heptatorch.lowp4068.three-cohort-readonly-custody.v1",status="PASS_COMPLETE_ORIGINAL_CUSTODY_AND_144_EXACT_OBSERVATIONS",output=str(O),members=len(rows),total_bytes=total,
  index=pin(ib),archive=pin(zb),comparison=pin(cb),cohorts=core,CPU_seconds=used,wall_seconds=wall,
  limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19,decoded_bytes=67108864),native_reexecuted=False,Torch_reexecuted=False)
 put(O/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True);signal.alarm(0)
if __name__=="__main__":main()
