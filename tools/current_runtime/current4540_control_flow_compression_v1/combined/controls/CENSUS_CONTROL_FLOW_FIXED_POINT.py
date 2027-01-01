"""Exact502 finite fixed point of three independently checked control reductions."""
import argparse,collections,hashlib,json,os,resource,stat,time,types,zlib
from pathlib import Path,PurePosixPath
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
S=ROOT/"source"
PARENT=S/"finite-regions-owner-audit-v1/actual-v1/package"
PROFILE=(89872,"0601daf27e3c3fc8b126e4f7e11c022d2605eff3a2d711605b8965d55e2f7d03")
RUNTIME=(15869326,"502e99cd1a3ae0675d701e2a5adf21e74aba6fd5ce69b6e5201c1307ed91da5b")
PINS={
 "vm":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "producer":(879,"67b4636bb5ead57af22b69c91225c19a81ba79e12a073c420ebf44e7795fcf2d"),
 "checker":(4871,"34cefe997ac7e83013d0da4852aec1a57906f5bd604d89dea8a300469da9f635"),
 "regions":(3252,"97f9b7d9787153e3f35d379f7e289b2f5c3e3146776ec0366e57a4c0deb4c268"),
 "region_checker":(9096,"56073319d349d23e12118ed353883319f937630a5c4983f87f55c4f73c87b274"),
 "forwarders":(1560,"d57d1bd2236c5111e5f7bd99b6e3bd6a5fd000c00891537e5d8a79dbd9eb1aba"),
 "forwarder_checker":(7557,"c0c5aeaa0522649f9381e80fd9a8223fba7cfaff163364fedde941dbd1bd9653"),
 "builder":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "text":(9679,"52118cf0c8e83c051b37d61b8fa72b87f0ffd8aa1256f05d2fb93b60a6112156")}
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def nine(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();cpu=time.process_time();watched={}
 r={"schema":"heptatorch.exact502.control-flow-fixed-point-independent-census.v1","status":"CHECKING",
 "native_executed":False,"Torch_executed":False,"SOURCE_executed":False,"candidate_package_admitted":False,
 "unit11_completely_excluded":True,"unit24_completely_excluded":True,"original_producer_and_checker_unchanged":True,"aggregate_cgroup_qualification":False}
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
  assert {k:summary[k]for k in("functions","blocks","instructions","units_planned")}==profile["source_counts"]=={"functions":4540,"blocks":44565,"instructions":210290,"units_planned":64}
  parsed=B.parse_source(raw);definitions=parsed["definitions"];assert len(definitions)==4540
  owners={};excluded=set()
  for e,b,p in units:
   if e["name"]in B.SUPPORT:continue
   for n in p["definitions"]:
    assert n not in owners;owners[n]=e["name"]
    if e["name"]in("scan3920v1_11","scan3920v1_24"):excluded.add(n)
  assert set(owners)==set(definitions)and excluded
  V=load("vm",ROOT/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py")
  T=load("text",S/"af72-total-constants-v1/controls/TOTAL_CONSTANTS_OPTIMIZER.py")
  O=load("producer",S/"identical-branch-edges-v1/controls/COLLAPSE_IDENTICAL_BRANCH_EDGES.py")
  C=load("checker",S/"identical-branch-edges-v1/controls/CHECK_IDENTICAL_BRANCH_EDGES.py")
  R=load("regions",S/"single-predecessor-regions-v1/controls/SINGLE_PREDECESSOR_REGIONS.py")
  RC=load("region_checker",S/"single-predecessor-regions-v1/controls/CHECK_FINITE_REGIONS.py")
  F=load("forwarders",S/"finite-empty-forwarders-v1/controls/ELIMINATE_FINITE_EMPTY_FORWARDERS.py")
  FC=load("forwarder_checker",S/"finite-empty-forwarders-v1/controls/CHECK_FINITE_EMPTY_FORWARDERS.py")
  changed={};rows=[];counts=collections.Counter();opportunities=collections.Counter()
  def measure(raw_body):
   f=V.parse(raw_body.decode())
   return len(f["blocks"])+sum(b["code"][-1][0]=="branch"for b in f["blocks"].values())
  reducers=(("identical_branch",O,C),("finite_region",R,RC),("empty_forwarder",F,FC))
  for name,before in definitions.items():
   current=before;stages=[];initial_measure=None
   if name not in excluded:
    initial_measure=measure(before)
    for iteration in range(initial_measure+1):
     previous=current
     for kind,producer,checker in reducers:
      after,certificate=producer.propose(current,V,T)
      if after==current:continue
      proof=checker.verify(current,after,certificate,[pin(current),pin(after)],V)
      old_measure,new_measure=measure(current),measure(after)
      assert new_measure<old_measure and current.count(b" = ")==after.count(b" = ")
      stages.append({"kind":kind,"iteration":iteration,"before_text":current.decode(),"after_text":after.decode(),
       "certificate":certificate,"independent_proof":proof,"before_measure":old_measure,"after_measure":new_measure})
      if kind=="identical_branch":counts["identical_branches_collapsed"]+=len(proof["rewritten_blocks"])
      elif kind=="finite_region":
       counts["blocks_fused"]+=len(proof["removed_blocks"]);counts["region_boundary_parameters_removed"]+=proof["removed_boundary_parameters"]
      else:counts["empty_forwarders_removed"]+=len(proof["removed_blocks"])
      current=after
     if previous==current:break
    else:raise AssertionError("finite strictly decreasing control measure exceeded")
    if stages:
     changed[name]={"unit":owners[name],"before_text":before.decode(),"after_text":current.decode(),
      "stages":stages,"initial_measure":initial_measure,"final_measure":measure(current)}
     counts["functions"]+=1;counts["proved_stages"]+=len(stages)
     counts["ordinary_operations_removed"]+=before.count(b" = ")-current.count(b" = ")
    parsed_after=V.parse(current.decode())
    for label,block in parsed_after["blocks"].items():
     last=block["code"][-1]
     if label!=parsed_after["entry"]and len(block["code"])==1 and last[0]=="jump":
      opportunities["remaining_empty_forwarding_blocks"]+=1
     if last[0]=="branch"and last[2]==last[4]and last[3]==last[5]:opportunities["identical_branch_edges_remaining"]+=1
   rows.append({"name":name,"unit":owners[name],"before":pin(before),"after":pin(current),
    "changed":before!=current,"protected_unit_excluded":name in excluded})
  assert changed and not set(changed)&excluded and counts["ordinary_operations_removed"]==0
  excluded_by_unit={n:sorted(k for k in excluded if owners[k]==n)for n in("scan3920v1_11","scan3920v1_24")}
  assert len(excluded_by_unit["scan3920v1_24"])==111 and excluded_by_unit["scan3920v1_11"]
  proof={"schema":"heptatorch.exact502.whole-control-flow-fixed-point-census.v1","parent_profile":pin(profile_raw),"parent_runtime":pin(raw),
   "all4540_bodies":rows,"changed_bodies":changed,"fixed_controls":PINS,"original64_source_gate":summary,
   "complete_excluded_units":excluded_by_unit,"all14_limits":B.LIMITS,"candidate_package_admitted":False}
  full=enc(proof);packed=zlib.compress(full,9);(a.output/"COMPLETE_CENSUS.json.zlib").write_bytes(packed)
  for p,row in list(watched.items()):assert pin(read(Path(p)))==row["pin"]
  r.update(status="PASS_COMPLETE4540_CONTROL_FLOW_FIXED_POINT_CENSUS",counts=dict(counts),
   diagnostic_next_opportunity_counts=dict(opportunities),changed_units=sorted({owners[n]for n in changed}),changed_functions=sorted(changed),
   excluded_functions_by_unit={n:len(v)for n,v in excluded_by_unit.items()},
   complete_relation={"compressed":pin(packed),"decoded":pin(full)},all4540_rows=len(rows),all113_parent_paths=sorted(names),
   complete_physical_inputs=watched,original64_source_gate=summary,original14_limits=B.LIMITS)
 except BaseException as e:r.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  r.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)))
  (a.output/"REPORT.json").write_bytes(enc(r))
 print(json.dumps({k:r[k]for k in("status","counts","changed_units","elapsed_seconds","process_CPU_seconds")}))
if __name__=="__main__":main()
