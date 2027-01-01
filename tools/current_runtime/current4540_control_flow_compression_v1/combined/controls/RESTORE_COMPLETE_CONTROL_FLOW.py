"""Independent exact502 whole113 reconstruction and all56 control-flow proofs.

No producer or constructor is imported. Three fixed independent checkers
verify every actual full-body stage. Independent disjoint whole-body spans
restore and reverse all113 files; both protected units remain byte-identical.
"""
import argparse,collections,hashlib,json,os,stat,types,zlib,time,resource
from pathlib import Path,PurePosixPath
FIXED={
 "REPORT.json": [
  182209,
  "e1f41990c0e7e03d51e134e6b21aedb25d3660546ae3a40ee5c8f54c4604a58c"
 ],
 "COMPLETE_PROFILE_INVERSE.json": [
  204665,
  "aa05eaca0836aeb912a03616485b8e068cd065549d44d2a0dd02887a758581ed"
 ],
 "COMPLETE_SOURCE_RELATION.json.zlib": [
  442384,
  "897eba25bb0e49ab1bd1bcd3297015aaaf70c2e73ad7c9ee16662949a5b29b5c"
 ],
 "build.py": [
  18797,
  "e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"
 ],
 "ORIGINAL_SOURCE_VM.py": [
  7092,
  "35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"
 ],
 "CHECK_FINITE_REGIONS.py": [
  9096,
  "56073319d349d23e12118ed353883319f937630a5c4983f87f55c4f73c87b274"
 ],
 "CHECK_IDENTICAL_BRANCH_EDGES.py": [
  4871,
  "34cefe997ac7e83013d0da4852aec1a57906f5bd604d89dea8a300469da9f635"
 ],
 "CHECK_FINITE_EMPTY_FORWARDERS.py": [
  7557,
  "c0c5aeaa0522649f9381e80fd9a8223fba7cfaff163364fedde941dbd1bd9653"
 ]
}
WATCHED={}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(ok,label):
 if not ok:raise ValueError(label)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
def relative(root,name):
 p=PurePosixPath(name);need(not p.is_absolute()and str(p)==name and ".."not in p.parts and "\\"not in name,"path")
 out=root
 for part in p.parts:out/=part;need(not out.is_symlink(),"symlink")
 return out
def nine(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(path,expected=None,watch=True):
 need(not any(p.is_symlink()for p in(path,*path.parents)),"symlink input")
 with path.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular input");b=f.read();z=os.fstat(f.fileno())
 need(nine(a)==nine(z)==nine(path.stat())and len(b)==a.st_size,"whole same entity")
 if expected is not None:need((len(b),hashlib.sha256(b).hexdigest())==tuple(expected),"pin "+str(path))
 if watch:
  row={"pin":pin(b),"nine_fields":nine(a)}
  if str(path)in WATCHED:need(row==WATCHED[str(path)],"all source rereads same physical entity")
  else:WATCHED[str(path)]=row
 return b
def module(path,name):
 raw=read(path,FIXED[name]);m=types.ModuleType("fixed_"+name);m.__file__=str(path)
 exec(compile(raw,str(path),"exec"),m.__dict__);return m
def splice(raw,pairs):
 ranges=[]
 for name,(a,b) in pairs.items():
  pos=raw.find(a);need(pos>=0 and raw.find(a,pos+1)<0,"unique complete body "+name)
  need((pos==0 or raw[pos-1:pos]==b"\n") and a.startswith(("fn "+name+"(").encode()) and
       a.split(b"\n",1)[0]==b.split(b"\n",1)[0] and a.endswith(b"\nend\n") and b.endswith(b"\nend\n"),"frame")
  ranges.append((pos,pos+len(a),a,b))
 out=[];cursor=0
 for begin,end,a,b in sorted(ranges):
  need(begin>=cursor and raw[begin:end]==a,"disjoint exact spans")
  out.extend((raw[cursor:begin],b));cursor=end
 out.append(raw[cursor:]);return b"".join(out)
def main():
 p=argparse.ArgumentParser();p.add_argument("--parent",type=Path,required=True);p.add_argument("--evidence",type=Path,required=True)
 p.add_argument("--checker",type=Path,required=True);p.add_argument("--branch-checker",type=Path,required=True)
 p.add_argument("--forwarder-checker",type=Path,required=True);p.add_argument("--vm",type=Path,required=True)
 p.add_argument("--output",type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();cpu=time.process_time();r={"schema":"heptatorch.control-flow-complete113-independent-restore.v1",
  "status":"CHECKING","native_executed":False,"producer_imported":False,"optimizer_imported":False,
  "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"native_qualification":None,"aggregate_cgroup_qualification":False}
 try:
  report=json.loads(read(a.evidence/"REPORT.json",FIXED["REPORT.json"]))
  inverse=json.loads(read(a.evidence/"COMPLETE_PROFILE_INVERSE.json",FIXED["COMPLETE_PROFILE_INVERSE.json"]))
  packed=read(a.evidence/"COMPLETE_SOURCE_RELATION.json.zlib",FIXED["COMPLETE_SOURCE_RELATION.json.zlib"])
  d=zlib.decompressobj();raw=d.decompress(packed,3897984)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and len(raw)==3897983 and
       hashlib.sha256(raw).hexdigest()=="b11d092625e136f3749e65ad107d8c7c754182030c3452ac88cfbb8dc4bcf5cd","whole strict zlib EOF")
  proof=json.loads(raw);old_profile_raw=inverse["before_text"].encode();new_profile_raw=inverse["after_text"].encode()
  need(pin(old_profile_raw)==report["parent_profile"]==inverse["before"]and
       pin(new_profile_raw)==report["candidate_profile"]==inverse["after"],"whole profile inverse")
  old_profile=json.loads(old_profile_raw);new_profile=json.loads(new_profile_raw)
  allowed={"name","source_counts","files","source_derivation"}
  need(set(inverse["allowed_changed_top_level_fields"])==allowed and
       canon({k:v for k,v in old_profile.items()if k not in allowed})==
       canon({k:v for k,v in new_profile.items()if k not in allowed}),"profile only allowed fields")
  need(new_profile["runtime_qualified"]is False and new_profile["full_pytorch_rewrite_complete"]is False and
       new_profile["source_origin_index"]is None and new_profile["expected_native_sha256"]is None,"no transferred qualification")
  need(read(a.parent/"PROFILE.json")==old_profile_raw,"exact502 parent profile")
  rows={x["path"]:x for x in report["all113_files"]}
  need(len(rows)==len(report["all113_files"])==113 and
       set(rows)=={str(x.relative_to(a.parent))for x in a.parent.rglob("*")if x.is_file()},"whole113 parent census")
  bodies={}
  for n,x in rows.items():bodies[n]=read(relative(a.parent,n),(x["before"]["bytes"],x["before"]["sha256"]))
  B=module(relative(a.parent,old_profile["builder"]["path"]),"build.py")
  V=module(a.vm,"ORIGINAL_SOURCE_VM.py");C=module(a.checker,"CHECK_FINITE_REGIONS.py")
  BC=module(a.branch_checker,"CHECK_IDENTICAL_BRANCH_EDGES.py");FC=module(a.forwarder_checker,"CHECK_FINITE_EMPTY_FORWARDERS.py")
  checkers={"finite_region":C,"identical_branch":BC,"empty_forwarder":FC}
  need(B.LIMITS==new_profile["original14_limits"]==proof["original14_limits"]and len(B.LIMITS)==14,"all original14 caps")
  need(report["status"]=="PASS_COMPLETE4540_CONTROL_FLOW_COMPRESSION_SOURCE_ONLY"and
       all(report[k]is False for k in("full_SOURCE_admission","Core_gate_grant_issued","native_toolchain_executed","native_runtime_executed","Torch_executed","aggregate_cgroup_qualification"))and
       report["native_qualification"]is None,"original report scope")
  pairs={};counts=collections.Counter()
  def measure(b):
   f=V.parse(b.decode());return len(f["blocks"])+sum(q["code"][-1][0]=="branch"for q in f["blocks"].values())
  for n,x in proof["changed_functions"].items():
   before=x["before_text"].encode();current=before
   need(measure(before)==x["initial_measure"]and 0<len(x["stages"])<=measure(before),"finite stage bound")
   for step in x["stages"]:
    need(step["kind"]in checkers and step["before_text"].encode()==current,"actual complete ordered stage")
    after=step["after_text"].encode();observed=checkers[step["kind"]].verify(current,after,step["certificate"],[pin(current),pin(after)],V)
    need(canon(observed)==canon(step["independent_proof"]),"whole independent stage relation "+n)
    need(measure(after)==step["after_measure"]<measure(current)==step["before_measure"]and
         current.count(b" = ")==after.count(b" = "),"strict finite control decrease and all ordinary operations")
    if step["kind"]=="identical_branch":counts["identical_branches_collapsed"]+=len(observed["rewritten_blocks"])
    elif step["kind"]=="finite_region":
     counts["blocks_fused"]+=len(observed["removed_blocks"]);counts["region_boundary_parameters_removed"]+=observed["removed_boundary_parameters"]
    else:counts["empty_forwarders_removed"]+=len(observed["removed_blocks"])
    counts["proved_stages"]+=1;current=after
   need(current==x["after_text"].encode()and measure(current)==x["final_measure"],"whole final stage")
   pairs[n]=(before,current);counts["functions"]+=1;counts["ordinary_operations_removed"]+=before.count(b" = ")-current.count(b" = ")
  expected_counts={"blocks_fused":33,"empty_forwarders_removed":36,"functions":44,"identical_branches_collapsed":33,"ordinary_operations_removed":0,"proved_stages":56,"region_boundary_parameters_removed":44}
  need(dict(counts)==expected_counts==proof["counts"]==report["counts"],"exact independent semantic population")
  manifest_rel=old_profile["source_manifest"];old_manifest_raw=bodies[manifest_rel];old_manifest=json.loads(old_manifest_raw)
  source_prefix=str(PurePosixPath(manifest_rel).parent);runtime_rel=source_prefix+"/"+old_manifest["runtime"]["path"]
  old_runtime=bodies[runtime_rel];bodies[runtime_rel]=splice(old_runtime,pairs)
  need(splice(bodies[runtime_rel],{n:(b,a)for n,(a,b)in pairs.items()})==old_runtime,"complete runtime inverse")
  need(pin(old_runtime)==proof["parent_runtime"]and pin(bodies[runtime_rel])==proof["candidate_runtime"],"whole runtime pins")
  manifest_proof=proof["manifest"];need(old_manifest_raw==manifest_proof["before_text"].encode()and
    pin(old_manifest_raw)==manifest_proof["before"],"complete manifest before")
  new_manifest_raw=manifest_proof["after_text"].encode();need(pin(new_manifest_raw)==manifest_proof["after"],"whole manifest after")
  new_manifest=json.loads(new_manifest_raw)
  expected=json.loads(old_manifest_raw);expected["name"]=new_profile["name"]
  expected["runtime"].update(sha256=pin(bodies[runtime_rel])["sha256"],blocks=44496,instructions=210290)
  need(len(proof["all64_unit_rows"])==64,"complete64 unit rows")
  for i,row in enumerate(proof["all64_unit_rows"]):
   n=row["path"];before=bodies[n];local={k:pairs[k]for k in row["changed_functions"]}
   after=splice(before,local)
   need(splice(after,{k:(b,a)for k,(a,b)in local.items()})==before,"whole unit inverse")
   need(pin(before)==row["before"]and pin(after)==row["after"],"unit complete pins");bodies[n]=after
   if row["name"]in("scan3920v1_11","scan3920v1_24"):need(before==after and not local,"whole protected unit unchanged")
   need(expected["units"][i]["name"]==row["name"],"original64 order")
   expected["units"][i]["sha256"]=pin(after)["sha256"]
  need(enc(expected)==new_manifest_raw,"whole manifest exact reconstruction")
  bodies[manifest_rel]=new_manifest_raw;bodies["PROFILE.json"]=new_profile_raw
  package=out/"package";package.mkdir()
  for n,b in bodies.items():
   need(pin(b)==rows[n]["after"],"whole113 output pin "+n)
   target=relative(package,n);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
  for n,w in new_profile["files"].items():need(pin(bodies[n])==w,"complete profile output role")
  def bind(path,sha=None):
   b=read(path,watch=False)
   if sha is not None:need(hashlib.sha256(b).hexdigest()==sha,"original builder exact source pin")
   return b
  old_checked,old_units,old_summary=B.check_sources(old_manifest,relative(a.parent,manifest_rel).parent,bind)
  need(old_checked==old_runtime and old_summary==report["old_original_builder_summary"],"complete original parent64 gate")
  runtime,units,summary=B.check_sources(new_manifest,relative(package,manifest_rel).parent,bind)
  for (oe,ob,op),(ne,nb,np)in zip(old_units,units):
   need(oe["name"]==ne["name"]and all(op[k]==np[k]for k in("signatures","imports","exports","calls")),"whole64 ABI/import/export/callee equality")
  need(summary==report["new_original_builder_summary"]and
       {k:summary[k]for k in new_profile["source_counts"]}==new_profile["source_counts"],"complete original64 gate")
  definitions={};owners={}
  for entry,b,q in units:
   if entry["name"]not in B.SUPPORT:
    for n,body in q["definitions"].items():
     need(n not in definitions,"unique function");definitions[n]=body;owners[n]=entry["name"]
  old_definitions=B.parse_source(old_runtime)["definitions"]
  need(len(definitions)==len(old_definitions)==len(proof["all4540_function_body_rows"])==4540,"complete4540")
  witnessed=set();excluded={"scan3920v1_11":[],"scan3920v1_24":[]}
  for row in proof["all4540_function_body_rows"]:
   n=row["name"];need(n not in witnessed and pin(definitions[n])==row["after"]and
       pin(old_definitions[n])==row["before"]and owners[n]==row["unit"],"complete typed body row")
   need(old_definitions[n].split(b"\n",1)[0]==definitions[n].split(b"\n",1)[0],"every public ABI/effect header")
   if n not in pairs:need(old_definitions[n]==definitions[n],"all unmodified whole function bodies")
   if owners[n]in excluded:excluded[owners[n]].append(n);need(definitions[n]==old_definitions[n],"whole protected unit function")
   witnessed.add(n)
  need(witnessed==set(definitions)and {k:sorted(v)for k,v in excluded.items()}==proof["complete_excluded_units"]and
       {k:len(v)for k,v in excluded.items()}=={"scan3920v1_11":129,"scan3920v1_24":111},"complete function union")
  for n,b in bodies.items():need(read(relative(package,n),watch=False)==b,"whole written113 readback")
  for p,row in list(WATCHED.items()):need(pin(read(Path(p)))==row["pin"],"whole original inputs still identical")
  r.update(status="PASS_COMPLETE113_RESTORE_AND_INDEPENDENT_CONTROL_FLOW",candidate_package=str(package),
   all113_files=[{"path":n,**pin(b)}for n,b in sorted(bodies.items())],runtime=pin(runtime),
   original64_summary=summary,counts=dict(counts),
   full_zlib_EOF=True,complete_unit11_and_unit24_unchanged=True,complete4540_physical_body_population=True,
   all_original_input_physical_bindings=WATCHED)
 except BaseException as e:r.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  r.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)))
  (out/"REPORT.json").write_bytes(enc(r))
 print(json.dumps({"status":r["status"],"report":pin((out/"REPORT.json").read_bytes())}))
if __name__=="__main__":main()
