#!/usr/bin/env python3
"""Exact dd860 Adagrad/lease plus exact4068 typed seed composition; no native execution."""
import argparse,copy,gc,hashlib,json,os,re,resource,signal,stat,time,types
from pathlib import Path
DD_RUNTIME={"bytes":16454860,"sha256":"dd860ee818459ce5bedd76b8717f5e209543d7f80580c6b32c47f15178c6a592"}
DD_PROFILE={"bytes":53702,"sha256":"a1b8adbd2d2bfcdc92f9b2baa9a609c99cd3e4b2d3540196b8dce5e3c2aad616"}
DD_ENTRY={"bytes":11421,"sha256":"1648a39ffd51c409523b1f8c4eacfdf0f5ef39ffec4132213686ea98e3ac39f3"}
SEED_RUNTIME={"bytes":16461501,"sha256":"4068b9b01742bc0b66ac4f953c6939e297da92361b0bac781c4e80d8f5704f20"}
SEED_PROFILE={"bytes":50139,"sha256":"450a63c499d726a136925bc8df5550693461fcc96dd525b9e5e2373ad9eecd80"}
SEED_ENTRY={"bytes":11421,"sha256":"9c1ba8627333d006bdda62079e1fd541b04747767ace7853ffdf0fd812d48d1a"}
COMMON_RUNTIME={"bytes":16440907,"sha256":"2817d43678dee729796250d7e655ed88564d9450bfcccbbe7c8b80473ce40c33"}
COMMON_PROFILE={"bytes":46556,"sha256":"0054265ddddb7e8ac5df0c09b9606f53afb2b3e90a30ad3f9ba9faced56877c8"}
SEED_RELATION={"bytes":1055319,"sha256":"4323bf12520004cc4eae50d7119945317f1fa1a4aa58600f778f8f9b7b5dd827"}
PATCH={"bytes":77395,"sha256":"3fc8048ecba60c3b22bcd0a01f2fbe0458e9f95fdfbf1d5cdcaf2dfd252c5f79"}
CLIENT_MANIFEST={"bytes":3088,"sha256":"5b90246d60497dd3cbefb0bb86b1d239d0a479d4c471fad2d036272325361191"}
COUNTS={"functions":4738,"blocks":45902,"instructions":218109,"units_planned":64}
ROOT="source82/tools/current_runtime/source/"
RUNTIME=ROOT+"runtime.hepta";MANIFEST=ROOT+"manifest.json"
UNIT=ROOT+"units/layernorm_interface_r46_v1.hepta"
DD_UNITS={ROOT+"units/"+n+".hepta"for n in("scan3920v1_09","scan3920v1_11","scan3920v1_26")}
DD_CHANGED={"adagrad_public_state_command_v1","adagrad_public_state_bind_v1","halfclone2806_global_dtype_audit"}
DD_ADDED={"native_half_graph_lease_counts_r70_v1","native_half_graph_lease_public_state_r70_v1"}
SEED_CHANGED={"seed64_f32_leaf_backward_v1","seed64_f32_view_backward_v1"}
SEED_ADDED={"seed16_f32_shape_equal_v1","seed16_f32_seed_valid_v1","seed16_f32_backward_checked_v1","seed16_f32_backward_body_v1","seed16_f32_copy_v1","seed16_f32_copy_into_v1","seed16_f32_readable_v1","seed16_f32_view_checked_v1","seed16_f32_view_contribution_v1"}
LIMITS={"CPU_seconds":10,"wall_seconds":15,"AS_bytes":268435456,"nice":19}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(b,p,n):
 m=types.ModuleType(n);m.__file__=str(p);exec(compile(b,str(p),"exec"),m.__dict__);return m
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole exclusive output");f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);need(p.read_bytes()==b,"whole output readback");return pin(b)
def bodies(b):
 ms=list(re.finditer(rb"(?m)^fn (\w+)\(",b));out={};view=memoryview(b)
 for i,m in enumerate(ms):
  n=m[1].decode();need(n not in out,"unique whole function")
  end=ms[i+1].start()if i+1<len(ms)else len(b);trim=end
  while trim>m.start()and b[trim-1]in b" \t\n\r\v\f":trim-=1
  out[n]=view[m.start():trim+1]if trim<len(b)and b[trim]==10 else b[m.start():end].strip()+b"\n"
 return out
def headers(b):return re.findall(rb"(?m)^fn [^\n]+",b)
def one(b,old,new):
 need(b.count(old)==1,"one whole original replacement");position=b.find(old);after=b.replace(old,new,1)
 need(after.count(new)==1,"one complete reverse replacement")
 av,bv=memoryview(after),memoryview(b)
 need(len(after)-len(new)+len(old)==len(b)and av[:position]==bv[:position]
  and av[position:position+len(new)]==new and bv[position:position+len(old)]==old
  and av[position+len(new):]==bv[position+len(old):],"complete reverse replacement");return after
def reverse_seed(raw,patch):
 tail="".join(x["body"]for x in patch["new_functions"]).encode()
 need(raw.endswith(tail),"exact nine-helper append suffix");result=raw[:-len(tail)]
 for c in reversed(patch["changed"]):result=one(result,c["after"].encode(),c["before"].encode())
 return result
def forward_seed(raw,patch):
 result=raw
 for c in patch["changed"]:result=one(result,c["before"].encode(),c["after"].encode())
 return result+"".join(x["body"]for x in patch["new_functions"]).encode()
def reverse_dd(raw,changes,added):
 result=raw
 for c in reversed(changes):result=one(result,c["after_body"].encode(),c["before_body"].encode())
 for name,body in added.items():
  b=body.encode();need(result.count(b)==1,"one exact dd helper");result=result.replace(b,b"",1)
 return result
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("dd-package","dd-entry","seed-package","seed-entry","seed-relation","patch","client","client-manifest","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();need(a.output.is_absolute()and not a.output.exists(),"fresh independent source output")
 a.output.mkdir(parents=True);started=time.monotonic();cpu=time.process_time()
 report={"schema":"heptatorch.dd860-plus4068.complete113-source.v1","status":"FAIL","limits":LIMITS,"native_executed":False,"Torch_executed":False,"source_VM_executed":False,"runtime_qualified":False}
 try:
  resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
  signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("original15wall")));signal.alarm(15);need(os.nice(0)==19,"original nice19")
  de=a.dd_entry.read_bytes();se=a.seed_entry.read_bytes();need(pin(de)==DD_ENTRY and pin(se)==SEED_ENTRY,"both complete original ENTRY identities")
  D=module(de,a.dd_entry,"_compose_dd_entry");S=module(se,a.seed_entry,"_compose_seed_entry")
  need(D.EXPECTED_PROFILE==DD_PROFILE and S.EXPECTED_PROFILE==SEED_PROFILE,"both original exact profiles")
  dp=D.load(a.dd_package);sp=S.load(a.seed_package)
  need(len(dp["data"])==len(sp["data"])==113 and set(dp["data"])==set(sp["data"]),"both whole113 populations")
  need(pin(dp["data"][RUNTIME])==DD_RUNTIME and pin(sp["data"][RUNTIME])==SEED_RUNTIME,"both complete fixed runtimes")
  report["dd_original_source_check"]=D.check(dp);report["seed_original_source_check"]=S.check(sp)
  relation_raw,relation_version=D.read(a.seed_relation,SEED_RELATION);oldrel=D.parse(relation_raw)
  patch_raw,patch_version=D.read(a.patch,PATCH);patch=D.parse(patch_raw)
  need(enc(oldrel["assembly_relation"]["patch"])==enc(patch),"exact final alpha-unique seed patch")
  need(pin(oldrel["profile_before"].encode())==COMMON_PROFILE and oldrel["assembly_relation"]["runtime_before"]==COMMON_RUNTIME,"exact common2817 proof")
  need(oldrel["profile_after"].encode()==sp["data"]["PROFILE.json"]and oldrel["entry_after"].encode()==se,"seed proof matches complete physical parent")
  need(patch["parent_runtime"]==COMMON_RUNTIME and {x["name"]for x in patch["changed"]}==SEED_CHANGED and {x["name"]for x in patch["new_functions"]}==SEED_ADDED,"fixed two selectors and nine helpers")
  need(patch["relocated_original_functions"]==[],"no seed relocation")
  ur=oldrel["assembly_relation"]["unit_relation"];need(set(ur)=={"layernorm_interface_r46_v1"},"only exact seed unit");ur=ur["layernorm_interface_r46_v1"]
  need(dp["data"][UNIT]==ur["before"].encode()and sp["data"][UNIT]==ur["after"].encode(),"whole seed unit before/after exact")
  diff_units={n for n in dp["data"]if n.startswith(ROOT+"units/")and dp["data"][n]!=sp["data"][n]}
  need(diff_units==DD_UNITS|{UNIT},"exact disjoint complete physical units")
  for key in("original14_limits","toolchain","original_supervised_gate","builder","stack_inspector","source_roots","source_manifest","source_origin_index"):
   need(enc(dp["profile"][key])==enc(sp["profile"][key]),"exact shared contract "+key)
  common=reverse_seed(sp["data"][RUNTIME],patch);need(pin(common)==COMMON_RUNTIME,"full exact common runtime restored")
  cf=bodies(common);df=bodies(dp["data"][RUNTIME]);sf=bodies(sp["data"][RUNTIME])
  need(len(cf)==4727 and len(df)==4729 and len(sf)==4736,"complete fixed function populations")
  need(set(df)-set(cf)==DD_ADDED and set(cf)<=set(df),"exact dd helpers and no deletion")
  need({n for n in cf if df[n]!=cf[n]}==DD_CHANGED,"exact dd three-body difference from2817")
  need(set(sf)-set(cf)==SEED_ADDED and {n for n in cf if sf[n]!=cf[n]}==SEED_CHANGED,"exact seed change scope")
  need(not DD_CHANGED&SEED_CHANGED and not DD_ADDED&SEED_ADDED,"disjoint named edits")
  changes=[{"name":n,"before_body":bytes(cf[n]).decode(),"after_body":bytes(df[n]).decode(),"before":pin(cf[n]),"after":pin(df[n])}for n in sorted(DD_CHANGED)]
  added={n:bytes(df[n]).decode()for n in df if n in DD_ADDED}
  need(reverse_dd(dp["data"][RUNTIME],changes,added)==common,"full dd runtime inverse to exact2817")
  need(headers(dp["data"][RUNTIME])==headers(common)+[bytes(df[n]).splitlines()[0]for n in df if n in DD_ADDED],"all common ABI/order then two dd headers")
  for c in patch["changed"]:need(df[c["name"]]==c["before"].encode(),"whole seed selector unchanged in dd")
  for c in patch["complete_body_derivations"]:need(df[c["parent"]]==c["before"].encode(),"all seven seed clone providers unchanged in dd")
  nr=forward_seed(dp["data"][RUNTIME],patch);nf=bodies(nr)
  need(pin(nr)["bytes"]==16475454,"derived aggregate byte length")
  need(reverse_seed(nr,patch)==dp["data"][RUNTIME],"entire final to dd runtime inverse")
  need(reverse_dd(nr,changes,added)==sp["data"][RUNTIME],"entire final to seed runtime inverse")
  need(set(nf)==set(df)|SEED_ADDED and {n for n in df if nf[n]!=df[n]}==SEED_CHANGED,"only exact seed two bodies on dd")
  need(all(nf[n]==df[n]for n in DD_CHANGED|DD_ADDED),"all Adagrad and lease complete bodies preserved")
  need(all(nf[n]==sf[n]for n in SEED_CHANGED|SEED_ADDED),"all seed complete bodies preserved")
  need(headers(nr)==headers(dp["data"][RUNTIME])+[x["body"].splitlines()[0].encode()for x in patch["new_functions"]],"all dd ABI headers/order preserved")
  counts={"functions":len(nf),"blocks":len(re.findall(rb"(?m)^block ",nr)),"instructions":nr.count(b" = "),"units_planned":64}
  need(counts==COUNTS,"complete exact new source population")
  functions_proof=[{"name":n,"common":pin(cf[n]),"dd":pin(df[n]),"seed":pin(sf[n]),"candidate":pin(nf[n])}for n in sorted(cf)]
  del cf,df,sf,nf,common;gc.collect()
  unit_bodies={};unit_relations=[]
  for n in sorted(diff_units):
   aft=sp["data"][n]if n==UNIT else dp["data"][n]
   row={"path":n,"dd_before":pin(dp["data"][n]),"seed_before":pin(sp["data"][n]),"after":pin(aft)}
   for raw in(dp["data"][n],sp["data"][n],aft):unit_bodies[pin(raw)["sha256"]]=raw.decode()
   unit_relations.append(row)
  aggregate_relation={"schema":"heptatorch.dd860-plus4068.complete-runtime-and-unit-commutation.v1",
   "common_runtime":COMMON_RUNTIME,"dd_runtime":DD_RUNTIME,"seed_runtime":SEED_RUNTIME,"candidate_runtime":pin(nr),
   "seed_patch":patch,"dd_complete_changes_from_common":changes,"dd_added_helpers":added,
   "all_common_function_pins":functions_proof,"complete_unit_bodies_by_sha256":unit_bodies,"units":unit_relations,
   "final_to_dd_complete_runtime_equal":True,"final_to_seed_complete_runtime_equal":True,
   "dd_to_common_complete_runtime_equal":True,"seed_to_common_complete_runtime_equal":True,
   "source_counts":counts,"new_body_semantics_introduced_by_composition":False,
   "all_dd_Adagrad_step_and_lease_bodies_preserved":True,"all4068_seed_bodies_preserved":True}
  ar=enc(aggregate_relation);ap=put(a.output/"COMPLETE_RUNTIME_UNIT_RELATION.json",ar);del ar
  replaced={RUNTIME:nr,UNIT:sp["data"][UNIT]}
  manifest=D.parse(dp["data"][MANIFEST]);name="current4738-adagrad-step-graph-lease-lowp-seed-v1"
  manifest["name"]=name;manifest["runtime"]["sha256"]=pin(nr)["sha256"]
  for k in("functions","blocks","instructions"):manifest["runtime"][k]=counts[k]
  seen=[]
  for row in manifest["units"]:
   path=ROOT+row["path"]
   if path==UNIT:row["sha256"]=pin(replaced[UNIT])["sha256"];seen.append(row["name"])
  need(seen==["layernorm_interface_r46_v1"],"only physical seed unit manifest update")
  replaced[MANIFEST]=enc(manifest)
  profile=copy.deepcopy(dp["profile"]);profile["name"]=name;profile["source_counts"]=counts
  profile["expected_native_sha256"]=None;profile["runtime_qualified"]=False;profile["full_pytorch_rewrite_complete"]=False
  profile["source_derivation"]={"schema":"heptatorch.dd860-plus4068.source-derivation.v1",
   "parent_profile":DD_PROFILE,"parent_runtime":DD_RUNTIME,"parent_source_derivation":dp["profile"]["source_derivation"],
   "seed_profile":SEED_PROFILE,"seed_runtime":SEED_RUNTIME,"exact_seed_patch":PATCH,
   "seed_complete_original_relation":SEED_RELATION,"complete_runtime_unit_relation":ap,"generator":pin(Path(__file__).read_bytes()),
   "changed_original_functions":sorted(SEED_CHANGED),"added_private_functions":[x["name"]for x in patch["new_functions"]],
   "changed_units":["layernorm_interface_r46_v1"],"all_original_ABI_preserved":True,
   "all_other4727_dd_functions_unchanged":True,"all63_other_dd_units_unchanged":True,
   "all_Adagrad_step_and_graph_lease_bodies_unchanged":True,"all_original14_limits_unchanged":True,
   "native_or_application_qualification_inherited":False}
  for path,raw in replaced.items():profile["files"][path]=pin(raw)
  replaced["PROFILE.json"]=enc(profile);np=pin(replaced["PROFILE.json"])
  for path,raw in sorted(dp["data"].items()):put(a.output/"package"/path,replaced.get(path,raw),stat.S_IMODE((a.dd_package/path).stat().st_mode))
  oldline=("EXPECTED_PROFILE = "+json.dumps(DD_PROFILE,separators=(",",":"))+"\n").encode()
  newline=("EXPECTED_PROFILE = "+json.dumps(np,separators=(",",":"))+"\n").encode()
  ne=one(de,oldline,newline);put(a.output/"ENTRY.py",ne,stat.S_IMODE(a.dd_entry.stat().st_mode))
  seedline=("EXPECTED_PROFILE = "+json.dumps(SEED_PROFILE,separators=(",",":"))+"\n").encode()
  need(one(ne,newline,seedline)==se,"complete seed ENTRY inverse also exact")
  cmraw,cmver=D.read(a.client_manifest,CLIENT_MANIFEST);cm=D.parse(cmraw)
  need(len(cm)==16 and {p.relative_to(a.client).as_posix()for p in a.client.rglob("*")if p.is_file()}==set(cm),"complete dd client16")
  client_rows=[]
  for path,want in sorted(cm.items()):
   raw,ver=D.read(a.client/path,want);put(a.output/"client"/"heptatorch"/path,raw,stat.S_IMODE((a.client/path).stat().st_mode))
   client_rows.append({"path":path,"pin":want,"physical_before":ver})
  put(a.output/"CLIENT16_MANIFEST.json",cmraw)
  replacement_paths=set(replaced);del nr,replaced;gc.collect()
  N=module(ne,a.output/"ENTRY.py","_compose_candidate_entry");candidate=N.load(a.output/"package")
  report["candidate_original_source_check"]=N.check(candidate)
  need(len(candidate["data"])==113 and {n for n in candidate["data"]if candidate["data"][n]!=dp["data"][n]}==replacement_paths,"whole113 exact four changes from dd")
  need({n for n in candidate["data"]if candidate["data"][n]!=sp["data"][n]}==DD_UNITS|{RUNTIME,MANIFEST,"PROFILE.json"},"whole113 exact six changes from seed")
  invdd=reverse_seed(candidate["data"][RUNTIME],patch);invseed=reverse_dd(candidate["data"][RUNTIME],changes,added)
  need(invdd==dp["data"][RUNTIME]and invseed==sp["data"][RUNTIME],"final physical aggregate full dual inverse")
  rows=[]
  for n,raw in candidate["data"].items():
   dd_back=invdd if n==RUNTIME else(dp["data"][n]if n in replacement_paths else raw)
   seed_back=invseed if n==RUNTIME else(sp["data"][n]if n in DD_UNITS|{MANIFEST,"PROFILE.json"}else raw)
   need(dd_back==dp["data"][n]and seed_back==sp["data"][n],"every complete113 parent byte inverse "+n)
   rows.append({"path":n,"dd":pin(dp["data"][n]),"seed":pin(sp["data"][n]),"candidate":pin(raw),"dd_changed":raw!=dp["data"][n],"seed_changed":raw!=sp["data"][n]})
  del invdd,invseed;gc.collect()
  census=[];totals={"dd":0,"seed":0,"candidate":0}
  for path in sorted(n for n in candidate["data"]if n.startswith(ROOT+"units/")and n.endswith(".hepta")):
   row={"path":path}
   for role,data in(("dd",dp["data"]),("seed",sp["data"]),("candidate",candidate["data"])):
    raw=data[path];imports={re.match(rb"fn (\w+)\(",h)[1]for h in headers(raw)if b"external()"in h}
    calls=sum(n in imports for n in re.findall(rb'"function":"([^"]+)"',raw));row[role]=calls;totals[role]+=calls
   if path!=UNIT:need(row["dd"]==row["candidate"],"unchanged63 dd call census")
   if path not in DD_UNITS:need(row["seed"]==row["candidate"],"unchanged61 seed call census")
   census.append(row)
  need(len(census)==64 and totals=={"dd":28009,"seed":28040,"candidate":28073},"actual whole64 imported-call census")
  metadata=[]
  for path in(MANIFEST,"PROFILE.json"):metadata.append({"path":path,"dd_before":dp["data"][path].decode(),"seed_before":sp["data"][path].decode(),"after":candidate["data"][path].decode()})
  relation={"schema":"heptatorch.dd860-plus4068.complete113-dual-parent-inverse.v1",
   "runtime_unit_relation":aggregate_relation,"all113":rows,"metadata":metadata,
   "entry":{"dd_before":de.decode(),"seed_before":se.decode(),"after":ne.decode(),"dd_profile_line_before":oldline.decode(),"seed_profile_line_before":seedline.decode(),"new_profile_line":newline.decode()},
   "client16_manifest":cm,"client16_complete_pins_unchanged":True,"all113_dd_parent_inverse_equal":True,"all113_seed_parent_inverse_equal":True,
   "all64_imported_calls":census,"imported_call_totals":totals,"original14_limits":profile["original14_limits"],"toolchain":profile["toolchain"],
   "native_executed":False,"Torch_executed":False,"source_VM_executed":False}
  rr=enc(relation);rp=put(a.output/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",rr)
  D.recheck(dp);S.recheck(sp);N.recheck(candidate)
  for p,want,b,v in((a.seed_relation,SEED_RELATION,relation_raw,relation_version),(a.patch,PATCH,patch_raw,patch_version),(a.client_manifest,CLIENT_MANIFEST,cmraw,cmver)):
   aft,av=D.read(p,want);need(aft==b and av==v,"whole physical auxiliary final read")
  for row in client_rows:
   aft,av=D.read(a.client/row["path"],row["pin"]);need(av==tuple(row["physical_before"])and(a.output/"client"/"heptatorch"/row["path"]).read_bytes()==aft,"whole unchanged client final read")
  need(a.dd_entry.read_bytes()==de and a.seed_entry.read_bytes()==se,"both original ENTRY final bytes")
  used=time.process_time()-cpu;wall=time.monotonic()-started;need(used<=10 and wall<=15,"original complete-source preparation bounds")
  report.update(status="PASS_COMPLETE113_DUAL_PARENT_INVERSE_AND_ORIGINAL64_SOURCE_ONLY",
   runtime=pin(candidate["data"][RUNTIME]),profile=np,ENTRY=pin(ne),source_counts=counts,imported_calls=totals["candidate"],
   original14_limits=profile["original14_limits"],toolchain=profile["toolchain"],all113=rows,all64_imported_calls=census,client16_manifest=CLIENT_MANIFEST,
   complete_relation=rp,complete_runtime_unit_relation=ap,
   all_dd_original_functions_unchanged_except=sorted(SEED_CHANGED),all_seed_original_functions_unchanged_except=sorted(DD_CHANGED),
   source_checks=3,all113_final_physical_reads=True,CPU_seconds=used,wall_seconds=wall,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  signal.alarm(0)
 except BaseException as e:
  report.update(error_type=type(e).__name__,error=str(e),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started);raise
 finally:
  raw=enc(report);put(a.output/"REPORT.json",raw)
  print(json.dumps({"status":report["status"],"report":pin(raw),"runtime":report.get("runtime"),"profile":report.get("profile"),"counts":report.get("source_counts"),"imported_calls":report.get("imported_calls"),"output":str(a.output)},sort_keys=True),flush=True)
if __name__=="__main__":main()
