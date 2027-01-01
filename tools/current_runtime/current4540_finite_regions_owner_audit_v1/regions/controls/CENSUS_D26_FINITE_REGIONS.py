"""Exact d26 finite-region census, with whole113 and original64 binding."""
import argparse,collections,hashlib,json,os,resource,stat,time,types,zlib
from pathlib import Path,PurePosixPath
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
S=ROOT/"source"
PARENT=S/"fixed-nonunit24-chain-on-d964-v1/actual-v2/package"
PROFILE=(75226,"28be885edc8ce2309fc9e0209d50d8988d7093ee6f89565f7178f84928b05b40")
RUNTIME=(15900511,"d26d78697b0f63b475ddf483d164bf7b98a23ea521cf3e0c55c3b3768bbcc2a9")
PINS={
 "vm":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "producer":(3252,"97f9b7d9787153e3f35d379f7e289b2f5c3e3146776ec0366e57a4c0deb4c268"),
 "checker":(9096,"56073319d349d23e12118ed353883319f937630a5c4983f87f55c4f73c87b274"),
 "builder":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "text":(9679,"52118cf0c8e83c051b37d61b8fa72b87f0ffd8aa1256f05d2fb93b60a6112156")}
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def nine(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();cpu=time.process_time();watched={}
 r={"schema":"heptatorch.exactd26.finite-region-fusion-independent-census.v1","status":"CHECKING",
 "native_executed":False,"Torch_executed":False,"SOURCE_executed":False,"candidate_package_admitted":False,
 "unit24_completely_excluded":True,"original_producer_and_checker_unchanged":True,"aggregate_cgroup_qualification":False}
 def read(p,w=None):
  p=Path(p);assert not any(q.is_symlink()for q in(p,*p.parents))
  with p.open("rb")as f:
   st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode);b=f.read();end=os.fstat(f.fileno())
  assert nine(st)==nine(end)==nine(p.stat())and len(b)==st.st_size
  if w is not None:assert(len(b),hashlib.sha256(b).hexdigest())==tuple(w)
  row={"pin":pin(b),"nine_fields":nine(st)}
  if str(p)in watched:assert watched[str(p)]==row
  else:watched[str(p)]=row
  return b
 def load(name,p):
  b=read(p,PINS[name]);m=types.ModuleType("fixed_"+name);m.__file__=str(p);exec(compile(b,str(p),"exec"),m.__dict__);return m
 try:
  profile_raw=read(PARENT/"PROFILE.json",PROFILE);profile=json.loads(profile_raw)
  names=set(profile["files"])|{"PROFILE.json",profile["builder"]["path"],profile["stack_inspector"]["path"]}
  assert len(names)==113 and {str(p.relative_to(PARENT))for p in PARENT.rglob("*")if p.is_file()}==names
  for name,w in profile["files"].items():
   p=PurePosixPath(name);assert not p.is_absolute()and str(p)==name and ".."not in p.parts
   read(PARENT/name,(w["bytes"],w["sha256"]))
  for role in("builder","stack_inspector"):
   w=profile[role];read(PARENT/w["path"],(w["bytes"],w["sha256"]))
  B=load("builder",PARENT/profile["builder"]["path"]);assert B.LIMITS==profile["original14_limits"]and len(B.LIMITS)==14
  mp=PARENT/profile["source_manifest"];manifest=json.loads(read(mp))
  def bind(p,sha=None):
   b=read(p)
   if sha is not None:assert hashlib.sha256(b).hexdigest()==sha
   return b
  raw,units,summary=B.check_sources(manifest,mp.parent,bind);assert(len(raw),hashlib.sha256(raw).hexdigest())==RUNTIME
  assert {k:summary[k]for k in("functions","blocks","instructions","units_planned")}==profile["source_counts"]=={"functions":4539,"blocks":44704,"instructions":210241,"units_planned":64}
  parsed=B.parse_source(raw);definitions=parsed["definitions"];assert len(definitions)==4539
  owners={};excluded=set()
  for e,b,p in units:
   if e["name"]in B.SUPPORT:continue
   for n in p["definitions"]:
    assert n not in owners;owners[n]=e["name"]
    if e["name"]=="scan3920v1_24":excluded.add(n)
  assert set(owners)==set(definitions)and excluded
  V=load("vm",ROOT/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py")
  T=load("text",S/"af72-total-constants-v1/controls/TOTAL_CONSTANTS_OPTIMIZER.py")
  O=load("producer",S/"single-predecessor-regions-v1/controls/SINGLE_PREDECESSOR_REGIONS.py")
  C=load("checker",S/"single-predecessor-regions-v1/controls/CHECK_FINITE_REGIONS.py")
  changed={};rows=[];counts=collections.Counter();opcounts=collections.Counter();opportunities=collections.Counter()
  for name,before in definitions.items():
   if name in excluded:after=before;cert=None
   else:after,cert=O.propose(before,V,T)
   if after!=before:
    proof=C.verify(before,after,cert,[pin(before),pin(after)],V)
    assert proof["removed_blocks"]
    changed[name]={"unit":owners[name],"before_text":before.decode(),"after_text":after.decode(),
                   "certificate":cert,"independent_proof":proof}
    counts["functions"]+=1;counts["blocks_fused"]+=len(proof["removed_blocks"]);counts["boundary_parameters_removed"]+=proof["removed_boundary_parameters"]
    f=V.parse(before.decode())
    for label in proof["removed_blocks"]:
     for inst in f["blocks"][label]["code"]:
      if inst[0]=="op":opcounts[inst[2]]+=1
    counts["static_operations_removed"]+=before.count(b" = ")-after.count(b" = ")
   if name not in excluded:
    parsed_after=V.parse(after.decode())
    for label,block in parsed_after["blocks"].items():
     last=block["code"][-1]
     if label!=parsed_after["entry"]and len(block["code"])==1 and last[0]=="jump":opportunities["empty_forwarding_blocks"]+=1;opportunities["empty_forwarding_parameters"]+=len(block["params"])
     if last[0]=="branch":
      if last[2]==last[4]and last[3]==last[5]:opportunities["identical_branch_edges"]+=1
      definitions_here={}
      for inst in block["code"][:-1]:
       if inst[0]=="op":
        for name_out,type_out in inst[1]:definitions_here[name_out]=(inst,type_out)
      if last[1]in definitions_here:
       inst,type_out=definitions_here[last[1]]
       if type_out=="bool"and inst[2]=="const"and not inst[3]and type(inst[4].get("value"))is bool:opportunities["literal_Boolean_branch_conditions"]+=1
   rows.append({"name":name,"unit":owners[name],"before":pin(before),"after":pin(after),
                "changed":before!=after,"unit24_excluded":name in excluded})
  assert not set(changed)&excluded
  proof={"schema":"heptatorch.exactd26.whole-finite-region-census.v1","parent_profile":pin(profile_raw),"parent_runtime":pin(raw),
   "all4539_bodies":rows,"changed_bodies":changed,"fixed_controls":PINS,"original64_source_gate":summary,
   "complete_unit24_excluded_functions":sorted(excluded),"all14_limits":B.LIMITS,"candidate_package_admitted":False}
  full=enc(proof);packed=zlib.compress(full,9);(a.output/"COMPLETE_CENSUS.json.zlib").write_bytes(packed)
  for p,row in list(watched.items()):assert pin(read(Path(p)))==row["pin"]
  r.update(status="PASS_COMPLETE4539_FINITE_REGION_CENSUS",counts=dict(counts),inlined_original_operation_counts=dict(opcounts),
   diagnostic_next_opportunity_counts=dict(opportunities),changed_units=sorted({owners[n]for n in changed}),changed_functions=sorted(changed),excluded_unit24_count=len(excluded),
   complete_relation={"compressed":pin(packed),"decoded":pin(full)},all4539_rows=len(rows),all113_parent_paths=sorted(names),
   complete_physical_inputs=watched,original64_source_gate=summary,original14_limits=B.LIMITS)
 except BaseException as e:r.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  r.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)))
  (a.output/"REPORT.json").write_bytes(enc(r))
 print(json.dumps({k:r[k]for k in("status","counts","inlined_original_operation_counts","changed_units","elapsed_seconds","process_CPU_seconds")}))
if __name__=="__main__":main()
