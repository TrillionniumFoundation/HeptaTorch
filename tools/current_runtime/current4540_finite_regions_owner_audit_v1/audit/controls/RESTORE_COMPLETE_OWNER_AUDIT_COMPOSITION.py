"""Independent exact whole113 restore for the combined finite-region/audit source."""
import argparse,copy,hashlib,json,os,stat,time,resource,types,zlib
from pathlib import Path,PurePosixPath
FIXED={
 "REPORT.json":(189864,"ff33cb232fd70b9b63864632d56ec17825a6600e49f50f468a2a1122adb6dcbe"),
 "COMPLETE_PROFILE_INVERSE.json":(187071,"94efcfa668c46b639ae7ae421a623398071002a23efbdf7817a049edafd24be7"),
 "COMPLETE_SOURCE_RELATION.json.zlib":(388358,"4ca64e20c3ceb98f5695c1ae5caecd2ba4fd69c65a4780f5c15ca5a7e4be553d")}
BUILDER=(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c")
CHANGED="half_dtype_audit";ADDED="r57_rankn_half_bound_leaf_audit_v1";WATCHED={}
def need(x,s):
 if not x:raise ValueError(s)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def compact(j):return json.dumps(j,sort_keys=True,separators=(",",":"),allow_nan=False)
def nine(s):return [getattr(s,n)for n in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")]
def read(p,w=None):
 need(not any(q.is_symlink()for q in(p,*p.parents)),"no source symlink")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular source");b=f.read();z=os.fstat(f.fileno())
 need(nine(a)==nine(z)==nine(p.stat())and len(b)==a.st_size,"whole same input entity")
 if w is not None:need((len(b),hashlib.sha256(b).hexdigest())==tuple(w),"full pinned body")
 row={"pin":pin(b),"nine_fields":nine(a)}
 if str(p)in WATCHED:need(row==WATCHED[str(p)],"full stable reread")
 else:WATCHED[str(p)]=row
 return b
def path(root,s):
 p=PurePosixPath(s);need(not p.is_absolute()and str(p)==s and ".."not in p.parts and "\\"not in s,"relative path")
 q=root
 for v in p.parts:q/=v;need(not q.is_symlink(),"no intermediate symlink")
 return q
def replace_span(raw,before,after):
 p=raw.find(before);need(before and p>=0 and raw.find(before,p+1)<0,"one full framed body")
 need(before.startswith(b"fn ")and before.endswith(b"\nend\n")and before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"whole ABI/frame")
 return raw[:p]+after+raw[p+len(before):]
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--evidence",type=Path,required=True)
 ap.add_argument("--fixed-audit",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);x=ap.parse_args()
 out=x.output.resolve();out.mkdir(parents=True,exist_ok=False);start=time.monotonic();cpu=time.process_time()
 r={"schema":"heptatorch.current4540-audit-independent-complete113-restore.v1","status":"CHECKING",
    "producer_imported":False,"native_executed":False,"model_executed":False,"whole_Owner_qualification":False,
    "native_qualification":None,"full_SOURCE_admission":False,"Core_gate_grant_issued":False,"aggregate_cgroup_qualification":False}
 try:
  report=json.loads(read(x.evidence/"REPORT.json",FIXED["REPORT.json"]))
  inverse=json.loads(read(x.evidence/"COMPLETE_PROFILE_INVERSE.json",FIXED["COMPLETE_PROFILE_INVERSE.json"]))
  z=read(x.evidence/"COMPLETE_SOURCE_RELATION.json.zlib",FIXED["COMPLETE_SOURCE_RELATION.json.zlib"])
  dec=zlib.decompressobj();raw=dec.decompress(z,2222166)
  need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(raw)==
   {"bytes":2222165,"sha256":"ea3fd3b64d8ac0f8eda65780edd14ecb9d6e25489bbcaef1213c9c889457f9a7"},"strict complete proof EOF")
  proof=json.loads(raw)
  audit_raw=read(x.fixed_audit,(53909,"7f3a8597d0a69fa4f773104a0d6f58d3ee269a57d85fe716a4f9af3d6543cf69"));audit=json.loads(audit_raw)
  old_profile_raw=inverse["before_text"].encode();new_profile_raw=inverse["after_text"].encode()
  need(pin(old_profile_raw)==inverse["before"]==proof["parent_profile"]==report["parent_profile"]and
       pin(new_profile_raw)==inverse["after"]==report["candidate_profile"],"complete profile inverse")
  old_profile=json.loads(old_profile_raw);new_profile=json.loads(new_profile_raw);allowed={"name","files","source_counts","source_derivation"}
  need(set(inverse["allowed_changed_top_level_fields"])==allowed and compact({k:v for k,v in old_profile.items()if k not in allowed})==
       compact({k:v for k,v in new_profile.items()if k not in allowed}),"only allowed profile fields")
  need(new_profile["source_counts"]=={"functions":4540,"blocks":44565,"instructions":210290,"units_planned":64}and
       new_profile["source_origin_index"]is None and new_profile["runtime_qualified"]is False and
       new_profile["expected_native_sha256"]is None and new_profile["full_pytorch_rewrite_complete"]is False,"exact unqualified candidate")
  need(read(x.parent/"PROFILE.json")==old_profile_raw,"exact physical parent profile")
  rows={v["path"]:v for v in report["all113_files"]}
  need(len(rows)==len(report["all113_files"])==113 and set(rows)=={str(p.relative_to(x.parent))for p in x.parent.rglob("*")if p.is_file()},"all113 parent population")
  old={}
  for n,row in rows.items():old[n]=read(path(x.parent,n),(row["before"]["bytes"],row["before"]["sha256"]))
  bpath=x.parent/old_profile["builder"]["path"];br=read(bpath,BUILDER)
  B=types.ModuleType("original_builder");B.__file__=str(bpath);exec(compile(br,str(bpath),"exec"),B.__dict__)
  need(B.LIMITS==old_profile["original14_limits"]==new_profile["original14_limits"]==proof["all14_limits"],"all original caps")
  need(set(proof["changed_functions"])=={CHANGED}and set(proof["added_functions"])=={ADDED},"exact changed/added body census")
  before=proof["changed_functions"][CHANGED]["before_text"].encode();after=proof["changed_functions"][CHANGED]["after_text"].encode();helper=proof["added_functions"][ADDED].encode()
  need(before==audit["complete_runtime_edits"][0]["before"].encode()and after==audit["complete_runtime_edits"][0]["after"].encode()and
       helper==audit["complete_runtime_edits"][1]["after"].encode(),"exact independent full fixed audit patch")
  mrel=old_profile["source_manifest"];m=json.loads(old[mrel]);prefix=PurePosixPath(mrel).parent;rrel=str(prefix/PurePosixPath(m["runtime"]["path"]))
  runtime=old[rrel];defs=B.parse_source(runtime)["definitions"]
  need(len(defs)==4539 and defs[CHANGED]==before and ADDED not in defs,"whole old4539 bodies")
  runtime_after=replace_span(runtime,before,after)+helper
  need(replace_span(runtime_after[:-len(helper)],after,before)==runtime and pin(runtime_after)==proof["candidate_runtime"]==report["candidate_runtime"],"complete runtime inverse")
  ue=next(e for e in m["units"]if e["name"]=="scan3920v1_11");urel=str(prefix/PurePosixPath(ue["path"]));ub=old[urel]
  source_lines=ub.splitlines(keepends=True);need(source_lines[1].startswith(b"exports(")and source_lines[1].endswith(b")\n"),"unit exports frame")
  export_old=source_lines[1];export_new=export_old[:-2]+(","+ADDED+")\n").encode()
  external=b"fn rankn_half_binding_census_r54_v1(s:mutbuf,g:u64) -> (u64) effects(read,write,trap) external()\n"
  need(export_old==audit["before_exports"].encode()and export_new==audit["after_exports"].encode()and
       audit["new_imports"]==[external.decode()]and external not in ub,"exact new export/import")
  rebuilt=source_lines[0]+export_new+external+b"".join(source_lines[2:])
  unit_after=replace_span(rebuilt,before,after)+helper
  up=proof["unit11"];need(up["path"]==urel and ub==up["before_text"].encode()and unit_after==up["after_text"].encode()and
       pin(ub)==up["before"]and pin(unit_after)==up["after"],"complete independent whole unit11 reconstruction")
  inverse_unit=replace_span(unit_after[:-len(helper)],after,before)
  need(inverse_unit.startswith(source_lines[0]+export_new+external),"inverse exact unit prefix")
  inverse_unit=source_lines[0]+export_old+inverse_unit[len(source_lines[0]+export_new+external):]
  need(inverse_unit==ub,"whole unit11 inverse")
  nm=copy.deepcopy(m);nm["name"]=new_profile["name"];nm["runtime"].update(sha256=pin(runtime_after)["sha256"],functions=4540,blocks=44565,instructions=210290)
  for e in nm["units"]:
   if e["name"]=="scan3920v1_11":e["sha256"]=pin(unit_after)["sha256"]
  manifest_after=enc(nm)
  need(old[mrel]==proof["manifest"]["before_text"].encode()and manifest_after==proof["manifest"]["after_text"].encode(),"whole manifest inverse")
  bodies=dict(old);bodies[rrel]=runtime_after;bodies[urel]=unit_after;bodies[mrel]=manifest_after;bodies["PROFILE.json"]=new_profile_raw
  package=out/"package";package.mkdir()
  for n,b in bodies.items():
   need(pin(b)==rows[n]["after"],"whole113 exact output pin "+n)
   p=path(package,n);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  for n,q in new_profile["files"].items():need(pin(bodies[n])==q,"every new profile role")
  def bind(p,sha=None):
   b=p.read_bytes()
   if sha is not None:need(hashlib.sha256(b).hexdigest()==sha,"original64 source hash")
   return b
  checked,units,summary=B.check_sources(nm,(package/mrel).parent,bind)
  need(checked==runtime_after and summary==proof["candidate_original64_summary"]==report["original64_summary"],"complete original64 source gate")
  nd=B.parse_source(checked)["definitions"];need(set(nd)==set(defs)|{ADDED}and nd[ADDED]==helper,"complete4540 body union")
  witnessed=set()
  for row in proof["all4539_original_function_rows"]:
   n=row["name"];need(n not in witnessed and pin(defs[n])==row["before"]and pin(nd[n])==row["after"],"whole original body pin")
   need(defs[n].split(b"\n",1)[0]==nd[n].split(b"\n",1)[0]and nd[n]==(after if n==CHANGED else defs[n]),"every original ABI/body");witnessed.add(n)
  need(witnessed==set(defs),"complete4539 original body population")
  need(len(proof["all64_unit_rows"])==64,"whole unit inventory")
  for entry,unit,parsed in units:
   row=next(q for q in proof["all64_unit_rows"]if q["name"]==entry["name"])
   need(pin(old[row["path"]])==row["before"]and pin(unit)==row["after"],"whole unit row")
   if entry["name"]!="scan3920v1_11":need(unit==old[row["path"]],"all63 unchanged units including unit24")
  for n,b in bodies.items():need((package/n).read_bytes()==b,"complete written output reread")
  for p,row in list(WATCHED.items()):need(pin(read(Path(p)))==row["pin"],"all original input entities still exact")
  r.update(status="PASS_INDEPENDENT_COMPLETE4540_AUDIT113_SOURCE_RESTORE",candidate_package=str(package),
   all113_files=[{"path":n,**pin(b)}for n,b in sorted(bodies.items())],runtime=pin(runtime_after),profile=pin(new_profile_raw),
   complete_unit24_unchanged=True,all4539_original_ABI_headers_unchanged=True,original64_summary=summary,all_original_inputs=WATCHED)
 except BaseException as e:r.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  r.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)))
  (out/"REPORT.json").write_bytes(enc(r))
 print(json.dumps({"status":r["status"],"report":pin((out/"REPORT.json").read_bytes())}))
if __name__=="__main__":main()
