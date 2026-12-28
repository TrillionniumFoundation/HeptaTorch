"""Exact getter32+FP8 structure only; no model, compiler, linker, Torch or native."""
import argparse,concurrent.futures,hashlib,json,os,resource,stat,sys,time,traceback,types,zlib
from pathlib import Path
COMPOSE={"bytes":26089,"sha256":"89dc4b6e16c0e7d2357304203265211cddd6ef161782985009e0e7fe26235182"}
PARENT={"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"complete bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary file")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat()
  need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==ident(expected),"complete byte identity "+str(p))
 return b
def relative(n):
 p=Path(n);need(n and str(p)==n and not p.is_absolute()and all(x not in(".","..","")for x in p.parts),"normalized relative name");return p
def put(p,value):
 b=value if type(value)is bytes else enc(value);p=Path(p)
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary independent output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete durable output readback");return dict(path=str(p),**pin(b))
def packed(p,value):
 raw=enc(value);data=zlib.compress(raw,6);z=zlib.decompressobj();back=z.decompress(data,len(raw)+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and back==raw,"complete compressed inverse")
 return dict(compressed=put(p,data),decoded=pin(raw))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated strict flags")
 a=argparse.ArgumentParser();a.add_argument("--package",type=Path,required=True);a.add_argument("--base-assembly",type=Path,required=True);a.add_argument("--base-index",type=Path,required=True);a.add_argument("--output",type=Path,required=True);q=a.parse_args()
 package=q.package.absolute();base=q.base_assembly.absolute();out=q.output.absolute()
 need(base.is_dir()and package.is_dir()and not out.exists()and base not in out.parents and out not in base.parents,"fresh isolated structural candidate")
 out.mkdir(parents=True);started=time.time_ns();clock=time.monotonic();cpu=time.process_time_ns();monotonic_start=time.monotonic_ns();phases=[]
 def mark(name):
  r=dict(name=name,elapsed_ns=time.monotonic_ns()-monotonic_start,cpu_ns=time.process_time_ns()-cpu);phases.append(r)
  print(json.dumps(dict(structure_phase=r),sort_keys=True),flush=True)
 R=dict(schema="r47.getw32-fp8.complete-structure.v1",status="STARTING",started_ns=started,resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),source_gate_qualification=None,model_qualification=None,cold_qualification=None,native_qualification=None,source_gate_executed=False,HIA_interpreter_executed=False,model_replayed=False,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,prior_qualification_transferred=False)
 phase="fixed inputs"
 try:
  self_pin=put(out/"STRUCTURE.py",read(Path(__file__).absolute()));put(out/"INPUTS.json",dict(package=str(package),base_assembly=str(base),base_index=str(q.base_index.absolute()),output=str(out),controller=self_pin))
  lkraw=read(package/"LOCK.json");lk=parse(lkraw);mr=read(package/"MANIFEST.json",lk["manifest"]);manifest=parse(mr);rows=manifest["files"]
  need(type(rows)is dict,"original component manifest maps relative names to complete pins")
  expected=set(rows)|{"LOCK.json","MANIFEST.json"}
  need(expected==set(lk["members"])and len(expected)==28,"closed original component")
  observed=set()
  for p in package.rglob("*"):
   need(not p.is_symlink()and(stat.S_ISREG(p.lstat().st_mode)or stat.S_ISDIR(p.lstat().st_mode)),"ordinary component members")
   if p.is_file():observed.add(p.relative_to(package).as_posix())
  need(observed==expected,"exact component physical membership")
  blobs={n:read(package/relative(n),r)for n,r in rows.items()};blobs["LOCK.json"]=lkraw;blobs["MANIFEST.json"]=mr
  need(pin(blobs["COMPOSE.py"])==COMPOSE,"frozen original composition entry")
  C=types.ModuleType("_getw32_fp8_structure_component");C.__file__=str(package/"COMPOSE.py");exec(compile(blobs["COMPOSE.py"],C.__file__,"exec"),C.__dict__)
  fixed={n[len("controls/"):]:b for n,b in blobs.items()if n.startswith("controls/")}
  ix=read(q.base_index.absolute(),PARENT);need(ix==fixed["GETW32_EF9B_INDEX.original.json"],"original whole parent index unchanged");I=parse(ix)
  groups={};locators={};seen={}
  for g,directory,count in GROUPS:
   need(len(I[g])==count,"complete parent membership");groups[g]={};locators[g]={}
   for n,r in I[g].items():
    p=base/directory/relative(n);b=read(p,r);groups[g][n]=b;seen[str(p)]=pin(b)
    locators[g][n]=dict(original_path=r["path"],physical_path=str(p),bytes=len(b),sha256=pin(b)["sha256"])
  put(out/"PARENT_SOURCE_INDEX.original.json",ix);put(out/"INPUT_LOCATOR_PROJECTION.json",dict(parent_index=PARENT,raw_parent_index_unchanged=True,complete110=locators,only_file_locations_selected=True))
  mark("all110_and28component_inputs_complete")
  phase="both complete110 composition orders"
  context=C.assemble(groups,fixed,base);mark("both110_orders_and_inverses")
  phase="physical candidate durable writes"
  todo=[(g,directory,n,b)for g,directory,_ in GROUPS for n,b in context["after"][g].items()]
  need(len(todo)==110 and len({str(out/"candidate"/d/relative(n))for _,d,n,_ in todo})==110,"one independent path per output")
  def one(row):
   g,d,n,b=row;p=out/"candidate"/d/relative(n);return g,n,put(p,b)
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(one,r)for r in todo]
   written=[future.result()for future in futures]
  after_rows={g:{}for g,_,_ in GROUPS};actual_groups={g:{}for g,_,_ in GROUPS}
  for g,n,row in written:after_rows[g][n]=row;actual_groups[g][n]=read(row["path"],row)
  need(actual_groups==context["after"],"complete durable physical110 bytes")
  context["after"]=actual_groups;mark("complete110_fsync_readback")
  phase="original64_14_SSA_CFG"
  shape=C.physical_gate(context,fixed,out/"candidate");mark("all64_original14_SSA_CFG")
  phase="exact P8 relation and negative boundaries"
  semantic,projection=C.model_view(context,fixed,actual_groups["source82"][C.RP]);negative=C.projection_negative_controls(context,fixed)
  need(len(negative["negative_controls"])==4 and all(r["rejected"]for r in negative["negative_controls"]),"four actual exact-input rejection controls")
  mark("exact32_projection_and_four_rejections")
  index=dict(schema="r47.getw32-fp8.physical-structural-index.v1",status="PASS_EXACT_COMBINATION_STRUCTURE_ONLY",**context["counts"],limits=dict(context["M"].LIMITS),source82=after_rows["source82"],client14=after_rows["client14"],canonical_client14=after_rows["canonical_client14"],parent_index=dict(path=str(q.base_index.absolute()),**pin(ix)),actual_structure=True,actual_source=None,actual_model=None,actual_cold=None,actual_native=None)
  inverse=C.full_inverse(context,index)
  proof_rows={
   "COMPLETE_110_COMPOSITION.json":put(out/"COMPLETE_110_COMPOSITION.json",context["composition"]),
   "PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib":packed(out/"PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib",dict(physical=shape,original_SSA=context["ssa"],full_declarations=context["declarations"],full_CFG=context["cfg"])),
   "COMPLETE_110_INVERSE.json.zlib":packed(out/"COMPLETE_110_INVERSE.json.zlib",inverse),
   "EXACT32_P8_MODEL_VIEW.json.zlib":packed(out/"EXACT32_P8_MODEL_VIEW.json.zlib",projection),
   "PROJECTION_NEGATIVE_CONTROLS.json":put(out/"PROJECTION_NEGATIVE_CONTROLS.json",negative)}
  phase="final complete input/output readback"
  for path,p in seen.items():read(path,p)
  need(read(q.base_index.absolute(),PARENT)==ix,"final original whole parent index")
  for n,b in blobs.items():need(read(package/relative(n))==b,"all28 original component files unchanged")
  for g,_,count in GROUPS:
   need(len(after_rows[g])==count,"all110 final membership")
   for n,r in after_rows[g].items():need(read(r["path"],r)==context["after"][g][n],"complete110 final readback")
  index_pin=put(out/"STRUCTURAL_INDEX.json",index);mark("complete_proofs_and_final110_readback")
  R.update(status="PASS_EXACT_110_COMPOSITION_STRUCTURE_ONLY",controller=self_pin,structural_index=index_pin,parent_index=PARENT,getter32_source_corner=pin(fixed["GETW32_ACTUAL_SOURCE_INDEX.original.json"]),component=COMPOSE,counts=context["counts"],changed_old_functions=39,new_functions=1,other4420_original_functions_unchanged=True,all_original_ABI_preserved=True,changed_source_files=37,changed_client_files=2,other26_client_files_unchanged=True,all110_both_orders_equal=True,all110_both_inverses_equal_parent=True,all64_original14_structural_checks=True,all_SSA2047_and_declarations_unique=True,all_CFGs_reachable=True,exact32_original_P8_table_unchanged=True,all4428_ordinary_model_functions_and_calls_unchanged=True,projection_negative_controls=4,all_inputs_unchanged=True,proofs=proof_rows)
 except BaseException as e:
  R.update(status="FAIL_EXACT_110_COMPOSITION_STRUCTURE_ONLY",phase=phase,error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  R.update(finished_ns=time.time_ns(),elapsed_seconds=time.monotonic()-clock,cpu_nanoseconds=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,phases=phases)
  rp=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(schema="r47.getw32-fp8.structure-handoff.v1",status=R["status"],report=rp,structural_index=R.get("structural_index"),proofs=R.get("proofs"),actual_source=None,actual_model=None,actual_cold=None,actual_native=None))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_EXACT_110_COMPOSITION_STRUCTURE_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
