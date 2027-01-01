"""Exact numerical-layout function patch on the independently restored compact17 parent.

This is a new complete source composition under the original source-component
60 CPU / 90 wall / 2 GiB gate. No precision process qualification is inherited.
"""
import argparse,copy,hashlib,json,os,re,resource,stat,time,types,zlib
from pathlib import Path,PurePosixPath
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
PARENT_PROFILE=(101681,"5a7b0ceb7e55214d8125e6043911a56c359394fb639446446ed343a2dca5dadf")
PARENT_RUNTIME=(15862576,"17e5f647226c2d3c43242fd3320babc5da8f518d415ef9b5dfecc283f24cfd03")
RELATION=(42853,"6487258ce43242c0bb3706fae0a270509a409080403376d5aa72792fd874f740")
BEFORE=(6927,"778dd8b67bc47723dbf352184a82420f3ca8e5d2a2eca86d39d1951a7a9d9a8e")
AFTER=(7440,"624baccd450bb953730f5a4eb319ff48025b49cf6ad60ffec2ebbb79ffc61770")
FUNCTION="r57_sgd_lowp_loop_v5"
BASIS={
 "builder":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "vm":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "ssa":(14212,"04975914cdf7c81a70add5de3073a7ea48ecd352a8fcc4bc1a16c7490f746c93")}
PROFILE_NAME="current4540-materialized-layout-on17e5-v1"
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def same(raw,expected):return (len(raw),hashlib.sha256(raw).hexdigest())==tuple(expected)
def encoded(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def compact(obj):return (json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def nine(s):return {k:getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def relative(root,name):
    p=PurePosixPath(name);need(not p.is_absolute() and str(p)==name and ".." not in p.parts and "\\" not in name,"relative path")
    r=root
    for part in p.parts:r/=part;need(not r.is_symlink(),"no symlink in input path")
    return r

def rewrite_complete_source(raw,pairs,builder):
    """Parse the entire envelope and splice every complete changed body once."""
    first=re.match(rb"hia-asm.v1 hepta.hia.program.v8 "+builder.NAME+rb"\n",raw)
    need(first is not None,"whole source envelope");cursor=first.end();prefix_end=cursor
    if raw[cursor:cursor+8]==b"exports(":
        end=raw.find(b")\n",cursor);need(end>=0,"whole exports");cursor=end+2;prefix_end=cursor
    pieces=[raw[:prefix_end]];seen=set();rows=[]
    while cursor<len(raw):
        match=builder.HEADER.match(raw,cursor);need(match is not None,"whole declaration cursor")
        name=match[1].decode()
        if match[5]==b"external()":end=match.end()
        else:
            ending=raw.find(b"\nend\n",match.end());need(ending>=0,"complete function ending");end=ending+5
        body=raw[cursor:end]
        if name in pairs:
            before,after=pairs[name];need(name not in seen and body==before,"exact unique complete body")
            need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"complete function ABI/effects retained")
            pieces.append(after);seen.add(name)
            rows.append({"function":name,"before":pin(before),"after":pin(after),"before_offset":cursor})
        else:pieces.append(body)
        cursor=end
    need(seen==set(pairs),"every requested body appears exactly once")
    return b"".join(pieces),rows



def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",type=Path,required=True);ap.add_argument("--relation",type=Path,required=True)
 ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 parent=a.package.resolve(strict=True);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();cpu=time.process_time();watched={}
 r={"schema":"heptatorch.complete4540.materialized-layout-on17-source-component.v1","status":"CHECKING",
  "native_toolchain_executed":False,"native_runtime_executed":False,"Torch_executed":False,"source_VM_executed":False,
  "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"native_qualification":None,"aggregate_cgroup_qualification":False,
  "precision_constructor_resource_qualification_inherited":False,"parent_native_qualification_inherited":False}
 def read(p,w=None):
  p=Path(p);need(not any(q.is_symlink()for q in(p,*p.parents)),"non-symlink input")
  with p.open("rb")as f:
   st=nine(os.fstat(f.fileno()));need(stat.S_ISREG(st["st_mode"]),"regular input");b=f.read();end=nine(os.fstat(f.fileno()))
  need(st==end==nine(p.stat())and len(b)==st["st_size"],"complete same physical input")
  if w is not None:need(same(b,w),"fixed whole input "+str(p))
  row={"pin":pin(b),"nine_fields":st}
  if str(p)in watched:need(row==watched[str(p)],"same full input entity on reread")
  else:watched[str(p)]=row
  return b
 def load(name,p):
  b=read(p,BASIS[name]);m=types.ModuleType("fixed_"+name);m.__file__=str(p);exec(compile(b,str(p),"exec"),m.__dict__);return m
 try:
  generator=read(Path(__file__).resolve());pr=read(parent/"PROFILE.json",PARENT_PROFILE);profile=json.loads(pr)
  need(profile["source_origin_index"]is None and profile["expected_native_sha256"]is None and
   profile["runtime_qualified"]is False and profile["full_pytorch_rewrite_complete"]is False,"source-only parent")
  counts={"functions":4540,"blocks":44496,"instructions":210290,"units_planned":64}
  need(profile["source_counts"]==counts,"exact parent counts")
  names=set(profile["files"])|{"PROFILE.json",profile["builder"]["path"],profile["stack_inspector"]["path"]}
  need(len(names)==113 and {str(p.relative_to(parent))for p in parent.rglob("*")if p.is_file()}==names,"complete113 parent")
  original={}
  for n in sorted(names):
   w=(profile["files"][n]["bytes"],profile["files"][n]["sha256"])if n in profile["files"]else None
   original[n]=read(relative(parent,n),w)
  for role in("builder","stack_inspector"):
   v=profile[role];need(same(original[v["path"]],(v["bytes"],v["sha256"])),"original tool pin")
  B=load("builder",parent/profile["builder"]["path"])
  V=load("vm",ROOT/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py")
  S=load("ssa",ROOT/"precision/metadata-address-cache-v1/PREPARE_METADATA_CACHE.v2.py")
  need(B.LIMITS==profile["original14_limits"]and len(B.LIMITS)==14,"all original14 limits")
  rel_raw=read(a.relation,RELATION);rel=json.loads(rel_raw)
  before=rel["before_source"].encode();after=rel["after_source"].encode()
  need(same(before,BEFORE)and same(after,AFTER)and rel["function_name"]==FUNCTION,"whole fixed old/new function")
  need(rel["parent_runtime"]=={"bytes":15869326,"sha256":"502e99cd1a3ae0675d701e2a5adf21e74aba6fd5ce69b6e5201c1307ed91da5b"}and
   rel["parent_profile"]=={"bytes":89872,"sha256":"0601daf27e3c3fc8b126e4f7e11c022d2605eff3a2d711605b8965d55e2f7d03"},"distinct reference502 identity")
  need(rel["added_pure_operations"]==6 and rel["added_functions"]==0 and rel["added_blocks"]==0 and
   all(rel[k]is False for k in("changed_public_signature","arithmetic_helper_bodies_changed","original_negative_geometry_changed","new_allocations","new_stores","new_version_updates")),
   "exact published patch scope")
  h=rel["one_hunk"];offset=h["offset"];b=h["before"].encode();v=h["after"].encode()
  need(before[offset:offset+len(b)]==b and before[:offset]+v+before[offset+len(b):]==after and
   after[offset:offset+len(v)]==v and after[:offset]+b+after[offset+len(v):]==before,"complete hunk forward/reverse")
  need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0]and after.count(b" = ")-before.count(b" = ")==6,"same whole ABI/effects and six operations")
  pf=S.check_ssa(V,before.decode());nf=S.check_ssa(V,after.decode())
  need(pf["params"]==nf["params"]and pf["returns"]==nf["returns"]and pf["entry"]==nf["entry"]and
   list(pf["blocks"])==list(nf["blocks"]),"complete typed ABI and block order")
  changed_blocks=[]
  for label,old in pf["blocks"].items():
   new=nf["blocks"][label];need(old["params"]==new["params"],"whole block parameters")
   if old["code"]!=new["code"]:changed_blocks.append(label)
  need(changed_blocks==["initialize"],"only actual initialize body differs")
  oldops=pf["blocks"]["initialize"]["code"];newops=nf["blocks"]["initialize"]["code"]
  index=next(i for i,x in enumerate(oldops)if x[0]=="op"and x[2]=="call"and x[4].get("function")=="r57_sgd_lowp_inner_v5")
  need(newops[:index]==oldops[:index]and newops[index+7:]==oldops[index+1:],"all other initialize operations/terminal exact")
  need([x[2]for x in newops[index:index+6]]==["const","bit.and","compare.eq","compare.eq","bool.and","select"],"only six exact pure operation kinds")
  expected_call=copy.deepcopy(oldops[index]);expected_call[3][2]="initialize_layout_left"
  need(newops[index+6]==expected_call,"only geometry-left argument of existing inner call changes")
  for f in(pf,nf):
   seen=set();todo=[f["entry"]]
   while todo:
    label=todo.pop()
    if label in seen:continue
    seen.add(label);term=f["blocks"][label]["code"][-1]
    if term[0]=="jump":todo.append(term[1])
    elif term[0]=="branch":todo.extend((term[2],term[4]))
   need(seen==set(f["blocks"]),"all patched-function blocks actually reachable")
  mr=profile["source_manifest"];manifest=json.loads(original[mr]);mp=relative(parent,mr)
  def bind(p,sha=None):
   b=read(p)
   if sha is not None:need(pin(b)["sha256"]==sha,"complete parent source pin")
   return b
  runtime,old_units,old_summary=B.check_sources(manifest,mp.parent,bind)
  need(same(runtime,PARENT_RUNTIME)and {k:old_summary[k]for k in counts}==counts,"original full64 parent gate")
  old_defs=B.parse_source(runtime)["definitions"];need(len(old_defs)==4540 and old_defs[FUNCTION]==before,"exact function in whole compact parent")
  owners={}
  for e,b,p in old_units:
   if e["name"]not in B.SUPPORT:
    for n in p["definitions"]:need(n not in owners,"unique owner");owners[n]=e["name"]
  need(set(owners)==set(old_defs)and owners[FUNCTION]=="scan3920v1_24","actual original unit24 ownership")
  unit24=next((e,b,p)for e,b,p in old_units if e["name"]=="scan3920v1_24")
  need(pin(unit24[1])=={k:rel["parent_unit24"][k]for k in("bytes","sha256")}and len(unit24[2]["definitions"])==111,"whole current unit24 equals original502 reference")
  callsites=[]
  signatures={n:V.parse(body.decode())for n,body in old_defs.items()if n in {i[4]["function"]for block in nf["blocks"].values()for i in block["code"]if i[0]=="op"and i[2]=="call"}}
  for label,block in nf["blocks"].items():
   scope=dict(block["params"])
   for i,op in enumerate(block["code"]):
    if op[0]!="op":continue
    if op[2]=="call":
     callee=op[4]["function"];sig=signatures[callee]
     need([scope[n]for n in op[3]]==[t for n,t in sig["params"]]and[t for n,t in op[1]]==sig["returns"],"all actual patched direct-call ABI")
     callsites.append({"block":label,"ordinal":i,"callee":callee,"complete_provider":pin(old_defs[callee])})
    for n,t in op[1]:scope[n]=t
  pairs={FUNCTION:(before,after)}
  nr,positions=rewrite_complete_source(runtime,pairs,B)
  inverse,_=rewrite_complete_source(nr,{FUNCTION:(after,before)},B);need(inverse==runtime,"whole runtime inverse")
  new_counts={**counts,"instructions":counts["instructions"]+6}
  need(nr.count(b"\nblock ")==runtime.count(b"\nblock ")and nr.count(b" = ")-runtime.count(b" = ")==6,"whole runtime exact population change")
  nm=copy.deepcopy(manifest);nm["name"]=PROFILE_NAME
  nm["runtime"].update(sha256=pin(nr)["sha256"],blocks=new_counts["blocks"],instructions=new_counts["instructions"])
  package=out/"package";package.mkdir();prefix=PurePosixPath(mr).parent
  for n,b in original.items():
   p=relative(package,n);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  rr=str(prefix/PurePosixPath(manifest["runtime"]["path"]));relative(package,rr).write_bytes(nr)
  unit_rows=[]
  for i,(e,b,p)in enumerate(old_units):
   local=pairs if e["name"]=="scan3920v1_24"else {}
   after_unit,up=rewrite_complete_source(b,local,B)
   reversed_unit,_=rewrite_complete_source(after_unit,{n:(v,u)for n,(u,v)in local.items()},B)
   need(reversed_unit==b,"whole unit inverse")
   need(e["name"]=="scan3920v1_24"or after_unit==b,"all other63 complete units unchanged")
   path=str(prefix/PurePosixPath(e["path"]));relative(package,path).write_bytes(after_unit)
   need("expected_object_sha256"not in nm["units"][i],"no inherited object identity")
   nm["units"][i]["sha256"]=pin(after_unit)["sha256"]
   unit_rows.append({"name":e["name"],"path":path,"before":pin(b),"after":pin(after_unit),"changed_functions":list(local),
    "positions":up,"complete_inverse_exact":True})
  nmr=encoded(nm);relative(package,mr).write_bytes(nmr)
  def new_bind(p,sha=None):
   b=p.read_bytes()
   if sha is not None:need(pin(b)["sha256"]==sha,"whole candidate pin")
   return b
  checked,new_units,new_summary=B.check_sources(nm,relative(package,mr).parent,new_bind)
  need(checked==nr and {k:new_summary[k]for k in new_counts}==new_counts,"original full64 new gate")
  for (oe,ob,op),(ne,nb,np)in zip(old_units,new_units):
   need(oe["name"]==ne["name"]and all(op[k]==np[k]for k in("signatures","imports","exports","calls")),"all64 original ABI/import/export/callee sets")
  new_defs=B.parse_source(nr)["definitions"];need(set(new_defs)==set(old_defs)and len(new_defs)==4540,"whole function population")
  body_rows=[]
  for n,b in old_defs.items():
   v=new_defs[n];need(v==(after if n==FUNCTION else b),"all4539 other bodies exact")
   need(b.split(b"\n",1)[0]==v.split(b"\n",1)[0],"every ABI/effect header unchanged")
   body_rows.append({"name":n,"unit":owners[n],"before":pin(b),"after":pin(v),"changed":n==FUNCTION,"complete_header_unchanged":True})
  proof={"schema":"heptatorch.complete4540.materialized-layout-on17e5.inverse.v1","parent_profile":pin(pr),"parent_runtime":pin(runtime),
   "candidate_runtime":pin(nr),"generator":pin(generator),"fixed_precision_relation":pin(rel_raw),"complete_precision_relation":rel,
   "changed_functions":{FUNCTION:{"before_text":before.decode(),"after_text":after.decode(),"one_hunk":h,"owning_unit":"scan3920v1_24"}},
   "actual_original_SSA_checks":{"before_complete_function":pin(before),"after_complete_function":pin(after),"changed_blocks":changed_blocks,
    "new_operation_kinds":["const","bit.and","compare.eq","compare.eq","bool.and","select"],"all_patched_blocks_reachable":True,
    "all_other_operations_and_blocks_exact":True,"complete_patched_direct_calls":callsites},
   "all4540_function_body_rows":body_rows,"all64_unit_rows":unit_rows,"runtime_positions":positions,
   "manifest":{"before_text":original[mr].decode(),"after_text":nmr.decode(),"before":pin(original[mr]),"after":pin(nmr)},
   "all_complete_runtime_and_unit_byte_inverses":True,"all_ABI_imports_exports_callee_sets_unchanged":True,
   "all_other63_units_unchanged":True,"all4539_other_function_bodies_unchanged":True,"complete_unit11_unchanged":True,
   "old_original_builder_summary":old_summary,"new_original_builder_summary":new_summary,"original14_limits":B.LIMITS,
   "scope":"Exact composition of a deliberate numerical geometry-source correction. The six pure selector operations feed only the existing inner geometry call; original neg_inner and all arithmetic helper/store/version bodies remain. Numeric/application correctness requires this new identity's own tests and is not inferred from structural source checking.",
   "precision_constructor_resource_qualification_inherited":False,"native_qualification":None,"full_SOURCE_admission":False}
  raw=compact(proof);packed=zlib.compress(raw,9);(out/"COMPLETE_SOURCE_RELATION.json.zlib").write_bytes(packed)
  pp={"compressed":{"path":"COMPLETE_SOURCE_RELATION.json.zlib",**pin(packed)},"decoded":pin(raw)}
  np=copy.deepcopy(profile);np.update(name=PROFILE_NAME,source_counts=new_counts)
  np["files"]={n:pin(relative(package,n).read_bytes())for n in profile["files"]}
  np["source_derivation"]={"schema":"heptatorch.materialized-layout-on17e5.complete113-source.v1","parent_profile":pin(pr),"parent_runtime":pin(runtime),
   "parent_source_derivation":profile["source_derivation"],"generator":pin(generator),"complete_source_relation":pp,
   "fixed_precision_relation":pin(rel_raw),"fixed_precision_before_function":pin(before),"fixed_precision_after_function":pin(after),
   "changed_functions":[FUNCTION],"changed_units":["scan3920v1_24"],"added_functions":0,"added_blocks":0,"added_pure_operations":6,
   "all_other63_units_unchanged":True,"all4539_other_function_bodies_unchanged":True,"complete_unit11_unchanged":True,
   "all4540_ABIs_and_full64_declarations_unchanged":True,"all_original14_limits_unchanged":True,
   "precision_constructor_resource_qualification_inherited":False,"parent_native_qualification_inherited":False,
   "native_qualification":None,"full_SOURCE_admission":False,"Core_gate_grant_issued":False}
  npr=encoded(np);(package/"PROFILE.json").write_bytes(npr)
  allowed={"name","source_counts","files","source_derivation"}
  need(compact({k:v for k,v in profile.items()if k not in allowed})==compact({k:v for k,v in np.items()if k not in allowed}),
   "all other PROFILE fields type-sensitively exact")
  pi={"schema":"heptatorch.complete-profile-field-inverse.v1","allowed_changed_top_level_fields":sorted(allowed),
   "before_text":pr.decode(),"after_text":npr.decode(),"before":pin(pr),"after":pin(npr),"all_other_top_level_values_exactly_equal":True}
  pir=encoded(pi);(out/"COMPLETE_PROFILE_INVERSE.json").write_bytes(pir)
  changed_files={x["path"]for x in unit_rows if x["before"]!=x["after"]}|{rr,mr,"PROFILE.json"}
  need(len(changed_files)==4,"only unit24 runtime manifest profile files")
  inventory=[]
  for n in sorted(names):
   b=original[n];v=relative(package,n).read_bytes();need(n in changed_files or b==v,"all unlisted files unchanged")
   inventory.append({"path":n,"before":pin(b),"after":pin(v),"changed":b!=v})
  need({str(p.relative_to(package))for p in package.rglob("*")if p.is_file()}==names,"complete113 output")
  for n,w in np["files"].items():need(pin(relative(package,n).read_bytes())==w,"every new PROFILE file pin")
  for p,w in list(watched.items()):need(pin(read(Path(p)))==w["pin"],"all original physical input rechecks")
  r.update(status="PASS_COMPLETE4540_MATERIALIZED_LAYOUT_ON17E5_SOURCE_ONLY",candidate_package=str(package),parent_profile=pin(pr),
   candidate_profile=pin(npr),candidate_runtime=pin(nr),complete_source_relation=pp,whole_profile_inverse=pin(pir),
   all113_files=inventory,changed_functions=[FUNCTION],changed_units=["scan3920v1_24"],added_functions=0,added_blocks=0,added_pure_operations=6,
   complete_unit11_unchanged=True,all_other63_units_unchanged=True,all4539_other_function_bodies_unchanged=True,
   actual_original_SSA_and_reachability_pass=True,original14_limits=B.LIMITS,old_original_builder_summary=old_summary,
   new_original_builder_summary=new_summary,all_original_source_inputs_unchanged=True,inputs=watched)
 except BaseException as e:r.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  r.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
   observed_nice=os.getpriority(os.PRIO_PROCESS,0))
  (out/"REPORT.json").write_bytes(encoded(r))
 print(json.dumps({k:r[k]for k in("status","candidate_package","candidate_runtime","candidate_profile","elapsed_seconds","process_CPU_seconds")}))
if __name__=="__main__":main()
