"""Exact3d4 read-only coalescing census, with whole113 and original64 binding."""
import argparse,collections,hashlib,json,os,resource,stat,time,types,zlib
from pathlib import Path,PurePosixPath
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
S=ROOT/"source"
PARENT=S/"fixed-parameters-on9177-v1/actual-v1/package"
PROFILE=(80528,"c2606c4f67759ec04170cb6372c5d909596faafa85475d022ad310a5423eead8")
RUNTIME=(15855961,"3d4d6ce9d366198fa26066754047cccfc58b7a9a6c96da02a69b20beef4eeadc")
PINS={
 "vm":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "producer":(2345,"c8fa18763d8a3d95d14a5f6ca72a24e36fa118d9e0608a773a2d5b9692cc157d"),
 "checker":(7368,"063cd198ad5b8e4f091068a9e7820d5c45a8d1c36b7ee03de271c57651cee227"),
 "builder":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "text":(9679,"52118cf0c8e83c051b37d61b8fa72b87f0ffd8aa1256f05d2fb93b60a6112156")}
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def nine(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();cpu=time.process_time();watched={}
 r={"schema":"heptatorch.exact3d4d.block-coalescing-independent-census.v1","status":"CHECKING",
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
  assert {k:summary[k]for k in("functions","blocks","instructions","units_planned")}==profile["source_counts"]=={"functions":4526,"blocks":44616,"instructions":209865,"units_planned":64}
  parsed=B.parse_source(raw);definitions=parsed["definitions"];assert len(definitions)==4526
  owners={};excluded=set()
  for e,b,p in units:
   if e["name"]in B.SUPPORT:continue
   for n in p["definitions"]:
    assert n not in owners;owners[n]=e["name"]
    if e["name"]=="scan3920v1_24":excluded.add(n)
  assert set(owners)==set(definitions)and excluded
  V=load("vm",ROOT/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py")
  T=load("text",S/"af72-total-constants-v1/controls/TOTAL_CONSTANTS_OPTIMIZER.py")
  O=load("producer",S/"exact-block-coalescing-v1/controls/EXACT_BLOCK_COALESCING.py")
  C=load("checker",S/"exact-block-coalescing-v1/controls/CHECK_BLOCK_BISIMULATION.py")
  changed={};rows=[];counts=collections.Counter();opcounts=collections.Counter()
  for name,before in definitions.items():
   if name in excluded:after=before;cert=None
   else:after,cert=O.propose(before,V,T)
   if after!=before:
    proof=C.verify(before,after,cert,[pin(before),pin(after)],V)
    assert proof["removed_blocks"]
    changed[name]={"unit":owners[name],"before_text":before.decode(),"after_text":after.decode(),
                   "certificate":cert,"independent_proof":proof}
    counts["functions"]+=1;counts["blocks_merged"]+=len(proof["removed_blocks"])
    f=V.parse(before.decode())
    for label in proof["removed_blocks"]:
     for inst in f["blocks"][label]["code"]:
      if inst[0]=="op":opcounts[inst[2]]+=1
    counts["static_operations_coalesced"]+=before.count(b" = ")-after.count(b" = ")
   rows.append({"name":name,"unit":owners[name],"before":pin(before),"after":pin(after),
                "changed":before!=after,"unit24_excluded":name in excluded})
  assert not set(changed)&excluded
  proof={"schema":"heptatorch.exact3d4d.whole-bisimulation-census.v1","parent_profile":pin(profile_raw),"parent_runtime":pin(raw),
   "all4526_bodies":rows,"changed_bodies":changed,"fixed_controls":PINS,"original64_source_gate":summary,
   "complete_unit24_excluded_functions":sorted(excluded),"all14_limits":B.LIMITS,"candidate_package_admitted":False}
  full=enc(proof);packed=zlib.compress(full,9);(a.output/"COMPLETE_CENSUS.json.zlib").write_bytes(packed)
  for p,row in list(watched.items()):assert pin(read(Path(p)))==row["pin"]
  r.update(status="PASS_COMPLETE4526_BLOCK_BISIMULATION_CENSUS",counts=dict(counts),static_operation_counts=dict(opcounts),
   changed_units=sorted({owners[n]for n in changed}),changed_functions=sorted(changed),excluded_unit24_count=len(excluded),
   complete_relation={"compressed":pin(packed),"decoded":pin(full)},all4526_rows=len(rows),all113_parent_paths=sorted(names),
   complete_physical_inputs=watched,original64_source_gate=summary,original14_limits=B.LIMITS)
 except BaseException as e:r.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  r.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)))
  (a.output/"REPORT.json").write_bytes(enc(r))
 print(json.dumps({k:r[k]for k in("status","counts","static_operation_counts","changed_units","elapsed_seconds","process_CPU_seconds")}))
if __name__=="__main__":main()
