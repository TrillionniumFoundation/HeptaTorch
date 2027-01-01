"""Independent exact17e5 whole113 restore of the fixed single-function patch.

No constructor or precision preparer is imported. Original typed SSA, the
complete exact one-hunk relation, paired all64 gates and every other body
are checked independently. This is not a numerical equivalence claim.
"""
import argparse,collections,hashlib,json,os,stat,types,zlib,time,resource
from pathlib import Path,PurePosixPath
FIXED={
 "REPORT.json": [
  170877,
  "df83893df6225003347ee3851f7ad1d4cc68d25bfd314b9993d69b000d693d80"
 ],
 "COMPLETE_PROFILE_INVERSE.json": [
  222888,
  "5f52acd1e0ee5d6a3e811ee6064f3f4ed11dbe1a4e596722a6cfe9b2a335beee"
 ],
 "COMPLETE_SOURCE_RELATION.json.zlib": [
  282683,
  "9f9589a4dcf23d6ab591cc19ad8c0b1290dab109c148ee2aff73b0f70bb5eed9"
 ],
 "build.py": [
  18797,
  "e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"
 ],
 "ORIGINAL_SOURCE_VM.py": [
  7092,
  "35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"
 ],
 "SSA_CHECKER.py": [
  14212,
  "04975914cdf7c81a70add5de3073a7ea48ecd352a8fcc4bc1a16c7490f746c93"
 ],
 "FIXED_PRECISION_FUNCTION_RELATION.json": [
  42853,
  "6487258ce43242c0bb3706fae0a270509a409080403376d5aa72792fd874f740"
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
 p.add_argument("--ssa-checker",type=Path,required=True);p.add_argument("--relation",type=Path,required=True);p.add_argument("--vm",type=Path,required=True)
 p.add_argument("--output",type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();cpu=time.process_time();r={"schema":"heptatorch.materialized-layout-complete113-independent-restore.v1",
  "status":"CHECKING","native_executed":False,"producer_imported":False,"optimizer_imported":False,
  "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"native_qualification":None,"aggregate_cgroup_qualification":False}
 try:
  report=json.loads(read(a.evidence/"REPORT.json",FIXED["REPORT.json"]))
  inverse=json.loads(read(a.evidence/"COMPLETE_PROFILE_INVERSE.json",FIXED["COMPLETE_PROFILE_INVERSE.json"]))
  packed=read(a.evidence/"COMPLETE_SOURCE_RELATION.json.zlib",FIXED["COMPLETE_SOURCE_RELATION.json.zlib"])
  d=zlib.decompressobj();raw=d.decompress(packed,1570212)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and len(raw)==1570211 and
       hashlib.sha256(raw).hexdigest()=="f8b15c05f66a43941e4e24a609e9091f7d709566043ee0459351575e7cde037d","whole strict zlib EOF")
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
  need(read(a.parent/"PROFILE.json")==old_profile_raw,"exact17e5 parent profile")
  rows={x["path"]:x for x in report["all113_files"]}
  need(len(rows)==len(report["all113_files"])==113 and
       set(rows)=={str(x.relative_to(a.parent))for x in a.parent.rglob("*")if x.is_file()},"whole113 parent census")
  bodies={}
  for n,x in rows.items():bodies[n]=read(relative(a.parent,n),(x["before"]["bytes"],x["before"]["sha256"]))
  B=module(relative(a.parent,old_profile["builder"]["path"]),"build.py")
  V=module(a.vm,"ORIGINAL_SOURCE_VM.py");S=module(a.ssa_checker,"SSA_CHECKER.py")
  need(B.LIMITS==new_profile["original14_limits"]==proof["original14_limits"]and len(B.LIMITS)==14,"all original14 caps")
  need(report["status"]=="PASS_COMPLETE4540_MATERIALIZED_LAYOUT_ON17E5_SOURCE_ONLY"and
       all(report[k]is False for k in("full_SOURCE_admission","Core_gate_grant_issued","native_toolchain_executed","native_runtime_executed","Torch_executed","aggregate_cgroup_qualification"))and
       report["native_qualification"]is None,"original report scope")
  relraw=read(a.relation,FIXED["FIXED_PRECISION_FUNCTION_RELATION.json"]);rel=json.loads(relraw)
  need(pin(relraw)==proof["fixed_precision_relation"]and canon(rel)==canon(proof["complete_precision_relation"]),"whole original precision relation")
  n="r57_sgd_lowp_loop_v5";need(set(proof["changed_functions"])=={n},"one existing function")
  change=proof["changed_functions"][n];b=change["before_text"].encode();v=change["after_text"].encode()
  need(b==rel["before_source"].encode()and v==rel["after_source"].encode()and
   pin(b)=={"bytes":6927,"sha256":"778dd8b67bc47723dbf352184a82420f3ca8e5d2a2eca86d39d1951a7a9d9a8e"}and
   pin(v)=={"bytes":7440,"sha256":"624baccd450bb953730f5a4eb319ff48025b49cf6ad60ffec2ebbb79ffc61770"},"whole exact fixed function bodies")
  h=rel["one_hunk"];off=h["offset"];left=h["before"].encode();right=h["after"].encode()
  need(b[off:off+len(left)]==left and b[:off]+right+b[off+len(left):]==v and
   v[off:off+len(right)]==right and v[:off]+left+v[off+len(right):]==b,"entire exact one-hunk inverse")
  oldf=S.check_ssa(V,b.decode());newf=S.check_ssa(V,v.decode())
  need(b.split(b"\n",1)[0]==v.split(b"\n",1)[0]and list(oldf["blocks"])==list(newf["blocks"]),"same whole header and block order")
  need([k for k in oldf["blocks"]if oldf["blocks"][k]!=newf["blocks"][k]]==["initialize"],"only initialize block differs")
  for f in(oldf,newf):
   todo=[f["entry"]];seen=set()
   while todo:
    label=todo.pop()
    if label in seen:continue
    seen.add(label);t=f["blocks"][label]["code"][-1]
    if t[0]=="jump":todo.append(t[1])
    elif t[0]=="branch":todo.extend((t[2],t[4]))
   need(seen==set(f["blocks"]),"all original/new typed blocks reachable")
  need(v.count(b" = ")-b.count(b" = ")==6 and v.count(b"\nblock ")==b.count(b"\nblock "),"six operations no blocks")
  pairs={n:(b,v)}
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
  expected["runtime"].update(sha256=pin(bodies[runtime_rel])["sha256"],blocks=44496,instructions=210296)
  need(len(proof["all64_unit_rows"])==64,"complete64 unit rows")
  for i,row in enumerate(proof["all64_unit_rows"]):
   n=row["path"];before=bodies[n];local={k:pairs[k]for k in row["changed_functions"]}
   after=splice(before,local)
   need(splice(after,{k:(b,a)for k,(a,b)in local.items()})==before,"whole unit inverse")
   need(pin(before)==row["before"]and pin(after)==row["after"],"unit complete pins");bodies[n]=after
   if row["name"]!="scan3920v1_24":need(before==after and not local,"all other63 units unchanged")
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
  witnessed=set();excluded={"scan3920v1_11":[]}
  for row in proof["all4540_function_body_rows"]:
   n=row["name"];need(n not in witnessed and pin(definitions[n])==row["after"]and
       pin(old_definitions[n])==row["before"]and owners[n]==row["unit"],"complete typed body row")
   need(old_definitions[n].split(b"\n",1)[0]==definitions[n].split(b"\n",1)[0],"every public ABI/effect header")
   if n not in pairs:need(old_definitions[n]==definitions[n],"all unmodified whole function bodies")
   if owners[n]in excluded:excluded[owners[n]].append(n);need(definitions[n]==old_definitions[n],"whole protected unit function")
   witnessed.add(n)
  need(witnessed==set(definitions)and len(excluded["scan3920v1_11"])==129 and len(pairs)==1,"complete4540 union and protected unit11")
  for n,b in bodies.items():need(read(relative(package,n),watch=False)==b,"whole written113 readback")
  for p,row in list(WATCHED.items()):need(pin(read(Path(p)))==row["pin"],"whole original inputs still identical")
  r.update(status="PASS_COMPLETE113_RESTORE_AND_FIXED_MATERIALIZED_LAYOUT_PATCH",candidate_package=str(package),
   all113_files=[{"path":n,**pin(b)}for n,b in sorted(bodies.items())],runtime=pin(runtime),
   original64_summary=summary,changed_functions=["r57_sgd_lowp_loop_v5"],added_pure_operations=6,added_blocks=0,
   full_zlib_EOF=True,complete_unit11_unchanged=True,all_other63_units_unchanged=True,complete4540_physical_body_population=True,
   all_original_input_physical_bindings=WATCHED)
 except BaseException as e:r.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  r.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)))
  (out/"REPORT.json").write_bytes(enc(r))
 print(json.dumps({"status":r["status"],"report":pin((out/"REPORT.json").read_bytes())}))
if __name__=="__main__":main()
