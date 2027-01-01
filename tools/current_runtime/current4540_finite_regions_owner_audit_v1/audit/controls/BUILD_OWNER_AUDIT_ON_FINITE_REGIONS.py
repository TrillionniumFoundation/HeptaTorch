"""Compose the exact public53 Half/BF16 audit fix with the finite-region package.

This is a new source identity. The fixed audit body and helper are copied in
full; all other function bodies and the entire low-precision unit24 are kept.
The original 113-file and 64-unit gates execute before success.
"""
import argparse,copy,hashlib,json,os,resource,stat,time,types,zlib
from pathlib import Path,PurePosixPath
PARENT_PROFILE=(85070,"cba29f134b9186086f8888625d1812243b62b88cf466bc8f69d165873c639d2a")
PARENT_RUNTIME=(15866035,"06b6545afaa81516056ae1d91eba6a6e8a559000015ec1c80b2a26f7d35d4559")
REFERENCE_PROFILE=(55484,"e20767b71dae8cb6d1110626e20e767b739b2a5a7c7849e0faf1832f60bdaa3e")
REFERENCE_RUNTIME=(15740871,"065447fb10aa6aaf24e1cba636c93f443adf361bf3c17dd0d5bc2da054f60b82")
RELATION=(53909,"7f3a8597d0a69fa4f773104a0d6f58d3ee269a57d85fe716a4f9af3d6543cf69")
BUILDER=(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c")
OLD_COUNTS={"functions":4539,"blocks":44557,"instructions":210241,"units_planned":64}
NEW_COUNTS={"functions":4540,"blocks":44565,"instructions":210290,"units_planned":64}
CHANGED="half_dtype_audit"
ADDED="r57_rankn_half_bound_leaf_audit_v1"
PROFILE_NAME="current4540-finite-regions-and-public53-half-bound-audit-v1"
WATCHED={}
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def same(b,p):return (len(b),hashlib.sha256(b).hexdigest())==tuple(p)
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def compact(j):return (json.dumps(j,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def nine(s):return [getattr(s,n)for n in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")]
def read(p,w=None):
 p=Path(p);need(not any(q.is_symlink()for q in(p,*p.parents)),"no input symlink")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular input");b=f.read();z=os.fstat(f.fileno())
 need(nine(a)==nine(z)==nine(p.stat())and len(b)==a.st_size,"whole same input entity")
 if w is not None:need(same(b,w),"exact full input "+str(p))
 row={"pin":pin(b),"nine_fields":nine(a)}
 if str(p)in WATCHED:need(WATCHED[str(p)]==row,"same whole physical input reread")
 else:WATCHED[str(p)]=row
 return b
def rel(root,n):
 p=PurePosixPath(n);need(not p.is_absolute()and str(p)==n and ".."not in p.parts and "\\"not in n,"relative path")
 out=root
 for q in p.parts:out/=q;need(not out.is_symlink(),"no path symlink")
 return out
def one(raw,before,after):
 need(before and raw.count(before)==1,"one exact whole original span")
 return raw.replace(before,after,1)
def inventory(root,w):
 pr=read(root/"PROFILE.json",w);p=json.loads(pr)
 need(p["source_origin_index"]is None and p["expected_native_sha256"]is None and
      p["runtime_qualified"]is False and p["full_pytorch_rewrite_complete"]is False,"source-only profile")
 names=set(p["files"])|{"PROFILE.json",p["builder"]["path"],p["stack_inspector"]["path"]}
 need(len(names)==113 and {str(q.relative_to(root))for q in root.rglob("*")if q.is_file()}==names,"whole113 exact census")
 bodies={}
 for n in sorted(names):
  want=p["files"].get(n);bodies[n]=read(rel(root,n),(want["bytes"],want["sha256"])if want else None)
 for role in("builder","stack_inspector"):
  q=p[role];need(pin(bodies[q["path"]])=={"bytes":q["bytes"],"sha256":q["sha256"]},"whole fixed role")
 return pr,p,bodies
def bind(p,sha=None):
 b=read(p)
 if sha is not None:need(hashlib.sha256(b).hexdigest()==sha,"original builder complete hash")
 return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",type=Path,required=True);ap.add_argument("--reference",type=Path,required=True)
 ap.add_argument("--relation",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);x=ap.parse_args()
 out=x.output.resolve();out.mkdir(parents=True,exist_ok=False);start=time.monotonic();cpu=time.process_time()
 report={"schema":"heptatorch.current4540-finite-regions-owner-audit.source-only.v1","status":"CHECKING",
   "native_executed":False,"Torch_executed":False,"source_VM_executed":False,"Core_gate_grant_issued":False,
   "full_SOURCE_admission":False,"native_qualification":None,"whole_Owner_qualification":False,
   "aggregate_cgroup_qualification":False,"parent_native_qualification_inherited":False}
 try:
  generator=read(Path(__file__).resolve());pr,p,old=inventory(x.package,PARENT_PROFILE)
  rr,rp,reference=inventory(x.reference,REFERENCE_PROFILE)
  relation_raw=read(x.relation,RELATION);d=json.loads(relation_raw)
  need(d["changed_functions"]==[CHANGED]and d["added_functions"]==[ADDED]and
       d["native_executed"]is False and d["universal_Owner_qualification"]is False and
       d["full_SOURCE_admission"]is False,"fixed audit scope")
  need(d["existing_dtype_codes"]==[5,6]and d["changed_public_opcode"]==53 and
       d["old_public_wire_versions_preserved"]==[1,2,3,4]and d["new_public_wire_version"]is None,"fixed public interface")
  need(len(d["complete_runtime_edits"])==2,"two complete source edits")
  edit,addition=d["complete_runtime_edits"];need(edit["name"]==CHANGED and addition["before"]=="","whole function edit and append")
  before=edit["before"].encode();after=edit["after"].encode();helper=addition["after"].encode()
  need(before.startswith(("fn "+CHANGED+"(").encode())and after.startswith(("fn "+CHANGED+"(").encode())and
       before.split(b"\n",1)[0]==after.split(b"\n",1)[0]and helper.startswith(("fn "+ADDED+"(").encode()),
       "exact ABI and helper identity")
  need(before.endswith(b"\nend\n")and after.endswith(b"\nend\n")and helper.endswith(b"\nend\n"),"complete function frames")
  bp=x.package/p["builder"]["path"];br=read(bp,BUILDER);need(br==reference[rp["builder"]["path"]],"same complete original builder")
  B=types.ModuleType("fixed_builder");B.__file__=str(bp);exec(compile(br,str(bp),"exec"),B.__dict__)
  need(B.LIMITS==p["original14_limits"]==rp["original14_limits"]and len(B.LIMITS)==14,"all14 original caps")
  mrel=p["source_manifest"];mraw=old[mrel];m=json.loads(mraw);mp=x.package/mrel
  runtime,units,summary=B.check_sources(m,mp.parent,bind)
  rmp=x.reference/rp["source_manifest"];rm=json.loads(reference[rp["source_manifest"]])
  reference_runtime,reference_units,reference_summary=B.check_sources(rm,rmp.parent,bind)
  need(same(runtime,PARENT_RUNTIME)and same(reference_runtime,REFERENCE_RUNTIME),"both complete runtime pins")
  need({k:summary[k]for k in OLD_COUNTS}==OLD_COUNTS==p["source_counts"],"whole parent source population")
  need({k:reference_summary[k]for k in rp["source_counts"]}==rp["source_counts"],"whole fixed reference source population")
  source_prefix=PurePosixPath(mrel).parent;rrel=str(source_prefix/PurePosixPath(m["runtime"]["path"]))
  olddefs=B.parse_source(runtime)["definitions"];refdefs=B.parse_source(reference_runtime)["definitions"]
  need(len(olddefs)==4539 and CHANGED in olddefs and ADDED not in olddefs,"all original physical definitions")
  need(olddefs[CHANGED]==before and refdefs[CHANGED]==after and refdefs[ADDED]==helper,"exact fixed complete patch body join")
  current_unit=next((e,b,q)for e,b,q in units if e["name"]=="scan3920v1_11")
  reference_unit=next((e,b,q)for e,b,q in reference_units if e["name"]=="scan3920v1_11")
  ue,ub,up=current_unit;re,rb,uq=reference_unit
  need(up["definitions"][CHANGED]==before and uq["definitions"][CHANGED]==after and uq["definitions"][ADDED]==helper,
       "complete physical unit11 body join")
  exports_before=d["before_exports"].encode();exports_after=d["after_exports"].encode()
  need(len(d["new_imports"])==1 and exports_after==exports_before.replace(b")\n",(","+ADDED+")\n").encode()),
       "one exact new export and external import")
  external=d["new_imports"][0].encode()
  need(external==b"fn rankn_half_binding_census_r54_v1(s:mutbuf,g:u64) -> (u64) effects(read,write,trap) external()\n"and
       external not in ub and external in rb,"one fixed missing external declaration")
  new_runtime=one(runtime,before,after)+helper
  need(new_runtime.endswith(helper)and one(new_runtime[:-len(helper)],after,before)==runtime,"whole runtime append/replace inverse")
  new_unit=one(ub,exports_before,exports_after+external)
  new_unit=one(new_unit,before,after)+helper
  recovered=one(new_unit[:-len(helper)],after,before)
  recovered=one(recovered,exports_after+external,exports_before)
  need(recovered==ub,"entire unit11 byte inverse")
  unit_rel=str(source_prefix/PurePosixPath(ue["path"]))
  new_manifest=copy.deepcopy(m);new_manifest["name"]=PROFILE_NAME
  new_manifest["runtime"].update(sha256=pin(new_runtime)["sha256"],functions=4540,blocks=44565,instructions=210290)
  unit_at=next(i for i,e in enumerate(new_manifest["units"])if e["name"]=="scan3920v1_11")
  new_manifest["units"][unit_at]["sha256"]=pin(new_unit)["sha256"]
  manifest_after=enc(new_manifest);bodies=dict(old);bodies[rrel]=new_runtime;bodies[unit_rel]=new_unit;bodies[mrel]=manifest_after
  package=out/"package";package.mkdir()
  for n,b in bodies.items():
   dest=rel(package,n);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
  def written(pth,sha=None):
   raw=pth.read_bytes()
   if sha is not None:need(hashlib.sha256(raw).hexdigest()==sha,"new original64 pin")
   return raw
  checked,new_units,new_summary=B.check_sources(new_manifest,(package/mrel).parent,written)
  need(checked==new_runtime and {k:new_summary[k]for k in NEW_COUNTS}==NEW_COUNTS,"original64 complete candidate gate")
  newdefs=B.parse_source(new_runtime)["definitions"]
  need(set(newdefs)==set(olddefs)|{ADDED}and newdefs[ADDED]==helper,"whole new4540 function union")
  function_rows=[]
  for n,b in olddefs.items():
   q=newdefs[n];need(b.split(b"\n",1)[0]==q.split(b"\n",1)[0],"all4539 original full ABI headers")
   need(q==(after if n==CHANGED else b),"only exact fixed old function changed")
   function_rows.append({"name":n,"before":pin(b),"after":pin(q),"changed":b!=q})
  unit_rows=[]
  for (oe,ob,oq),(ne,nb,nq)in zip(units,new_units):
   need(oe["name"]==ne["name"],"complete original64 order")
   if oe["name"]=="scan3920v1_11":
    need(set(nq["definitions"])==set(oq["definitions"])|{ADDED}and set(nq["exports"])==set(oq["exports"])|{ADDED},
         "only one new unit11 defined/exported name")
    need(set(nq["imports"])==set(oq["imports"])|{"rankn_half_binding_census_r54_v1"},"only one new unit11 import")
   else:need(ob==nb,"all63 other units including unit24 exact")
   unit_rows.append({"name":oe["name"],"path":str(source_prefix/PurePosixPath(oe["path"])),"before":pin(ob),"after":pin(nb)})
  proof={"schema":"heptatorch.complete4540-exact-owner-audit-composition.inverse.v1","parent_profile":pin(pr),
   "parent_runtime":pin(runtime),"candidate_runtime":pin(new_runtime),"reference_profile":pin(rr),
   "reference_runtime":pin(reference_runtime),"fixed_audit_relation":pin(relation_raw),
   "changed_functions":{CHANGED:{"before_text":before.decode(),"after_text":after.decode()}},
   "added_functions":{ADDED:helper.decode()},"runtime_append_at":len(new_runtime)-len(helper),
   "unit11":{"path":unit_rel,"before_text":ub.decode(),"after_text":new_unit.decode(),"before":pin(ub),"after":pin(new_unit),
    "old_export_line":exports_before.decode(),"new_export_line":exports_after.decode(),"added_external_declaration":external.decode()},
   "all4539_original_function_rows":function_rows,"all64_unit_rows":unit_rows,
   "manifest":{"path":mrel,"before_text":mraw.decode(),"after_text":manifest_after.decode(),"before":pin(mraw),"after":pin(manifest_after)},
   "parent_original64_summary":summary,"reference_original64_summary":reference_summary,"candidate_original64_summary":new_summary,
   "all14_limits":B.LIMITS,"all63_other_units_including_complete_unit24_unchanged":True,
   "audit_behavior_change_intentional":True,"original_audit_negative_domain_not_fully_executed":True,
   "new_finite_region_candidate_native_qualification_inherited":False,"whole_Owner_qualification":False,
   "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"native_qualification":None}
  proof_raw=compact(proof);z=zlib.compress(proof_raw,9);(out/"COMPLETE_SOURCE_RELATION.json.zlib").write_bytes(z)
  proof_pin={"compressed":{"path":"COMPLETE_SOURCE_RELATION.json.zlib",**pin(z)},"decoded":pin(proof_raw)}
  np=copy.deepcopy(p);np.update(name=PROFILE_NAME,source_counts=NEW_COUNTS)
  np["files"]={n:pin(bodies[n])for n in p["files"]}
  np["source_derivation"]={"schema":"heptatorch.current4540-finite-regions-owner-audit.complete113.v1",
   "parent_profile":pin(pr),"parent_runtime":pin(runtime),"parent_source_derivation":p["source_derivation"],
   "generator":pin(generator),"complete_source_relation":proof_pin,"fixed_audit_relation":pin(relation_raw),
   "fixed_audit_reference_profile":pin(rr),"changed_functions":[CHANGED],"added_functions":[ADDED],"changed_unit":"scan3920v1_11",
   "all63_other_units_including_unit24_unchanged":True,"all_original4539_ABIs_preserved":True,"all_original14_limits_unchanged":True,
   "existing_public_opcode":53,"existing_dtypes":[5,6],"old_wire_versions":[1,2,3,4],
   "native_executed":False,"Torch_executed":False,"source_VM_executed":False,"whole_Owner_qualification":False,
   "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"native_qualification":None,"parent_native_qualification_inherited":False}
  npr=enc(np);bodies["PROFILE.json"]=npr;(package/"PROFILE.json").write_bytes(npr)
  allowed={"name","files","source_counts","source_derivation"}
  need(compact({k:v for k,v in p.items()if k not in allowed})==compact({k:v for k,v in np.items()if k not in allowed}),"all other profile fields unchanged")
  pi={"schema":"heptatorch.complete-profile-inverse.v1","allowed_changed_top_level_fields":sorted(allowed),
      "before_text":pr.decode(),"after_text":npr.decode(),"before":pin(pr),"after":pin(npr)}
  (out/"COMPLETE_PROFILE_INVERSE.json").write_bytes(enc(pi))
  inventory_rows=[]
  need({str(q.relative_to(package))for q in package.rglob("*")if q.is_file()}==set(old),"exact113 output paths")
  for n,b in bodies.items():
   need((package/n).read_bytes()==b,"complete written file readback")
   need(n in {rrel,unit_rel,mrel,"PROFILE.json"}or b==old[n],"only four source package members change")
   inventory_rows.append({"path":n,"before":pin(old[n]),"after":pin(b),"changed":old[n]!=b})
  for path,row in list(WATCHED.items()):need(pin(read(Path(path)))==row["pin"],"every original source input still same")
  report.update(status="PASS_COMPLETE4540_FINITE_REGIONS_PLUS_FIXED_PUBLIC53_AUDIT_SOURCE_ONLY",candidate_package=str(package),
   candidate_profile=pin(npr),parent_profile=pin(pr),candidate_runtime=pin(new_runtime),complete_source_relation=proof_pin,
   whole_profile_inverse=pin(enc(pi)),all113_files=inventory_rows,original64_summary=new_summary,original14_limits=B.LIMITS,
   complete_unit24_unchanged=True,all4539_existing_ABIs_unchanged=True,changed_old_functions=[CHANGED],added_functions=[ADDED],
   source_inputs=WATCHED)
 except BaseException as e:report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
    observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
    observed_nice=os.getpriority(os.PRIO_PROCESS,0))
  (out/"REPORT.json").write_bytes(enc(report))
 print(json.dumps({k:report[k]for k in("status","candidate_runtime","candidate_profile","elapsed_seconds","process_CPU_seconds")}))
if __name__=="__main__":main()
