"""Materialize the fixed typed-half AccumulateGrad census increment.
Verify the complete capacity source51eb content with explicit locator relocation.
Original whole-source gates and a read-only HIA model; no compiler/native/Torch.
"""
import argparse,ast,copy,hashlib,json,os,pathlib,re,stat,sys,time,traceback,types,zlib
P=pathlib.Path
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
OP="tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta"
BP="tools/current_runtime/build.py"
SOURCE_PREFIX="tools/current_runtime/source"
PARENT={"bytes":37694,"sha256":"51ebf3923133a99beb026ce74218b25284c259bdfb54b13ce907c39019ea3a8d"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
SPEC={"bytes":64281,"sha256":"0e026945511eff66a20b8a5096672d4155de9e25db3e36d22b4f04258e20ec24"}
MODEL={"bytes":12811,"sha256":"086b98c4c44f25c046da8d3b23a1b67b907786660195a845ee5b2fa814424e18"}
CENSUS={"bytes":14761,"sha256":"3d5037a4ae0a6f78bdb078914cdb89d861d6d782b538213b71cb265f3faeb467"}
EXPECTED={"bytes":38636,"sha256":"0d7b2fdbc62fa13893b07bce6532a82c2c89261f545cc40e9693d0a176d98eb6"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def relative(s):
 p=P(s);need(s and str(p)==s and not p.is_absolute() and ".."not in p.parts,"normalized relative path");return p
def read(path):
 p=P(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymbolic path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");b=f.read();c=os.fstat(f.fileno())
 d=p.lstat();need(all(getattr(a,k)==getattr(c,k)==getattr(d,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole read");return b
def write(path,b):
 if not isinstance(b,bytes):b=enc(b)
 need(not any(x.is_symlink()for x in(path,*path.parents)),"nonsymbolic output")
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(path)==b,"whole output readback");return dict(path=str(path),**pin(b))
def portable_index(index,frozen,label):
 need(type(index)is dict and set(index)==set(frozen),"complete index keys "+label)
 projected=copy.deepcopy(index);relocations={}
 for group,_,count in GROUPS:
  need(type(index[group])is dict and len(index[group])==count and set(index[group])==set(frozen[group]),"all indexed members "+label+" "+group)
  relocations[group]={}
  for name,entry in index[group].items():
   relative(name);fixed=frozen[group][name]
   need(set(entry)==set(fixed)=={"path","bytes","sha256"} and ident(entry)==ident(fixed),"fixed full member identity "+label+" "+group+"/"+name)
   need(type(entry["path"])is str and P(entry["path"]).is_absolute() and str(P(entry["path"]))==entry["path"],"explicit absolute indexed member "+label)
   relocations[group][name]=dict(recorded_path=fixed["path"],supplied_path=entry["path"],**ident(entry))
   projected[group][name]["path"]=fixed["path"]
 for key in ("parent_index","frozen_parent_index"):
  if key not in frozen:continue
  value=index[key];fixed=frozen[key]
  need(type(value)is dict and set(value)==set(fixed)=={"path","bytes","sha256"},"complete parent locator "+label)
  need(type(value["path"])is str and P(value["path"]).is_absolute() and str(P(value["path"]))==value["path"] and type(value["bytes"])is int and value["bytes"]>0 and type(value["sha256"])is str and re.fullmatch("[0-9a-f]{64}",value["sha256"])is not None,"typed explicit parent locator "+label)
  if key=="frozen_parent_index":need(ident(value)==ident(fixed),"frozen parent content remains exact "+label)
  relocations[key]=dict(recorded=copy.deepcopy(fixed),supplied=copy.deepcopy(value))
  projected[key]=copy.deepcopy(fixed)
 need(projected==frozen,"all non-locator index fields exact "+label)
 return dict(schema="r47.typed-half-leaf-census.portable-index-projection.v1",label=label,
  recorded_index=frozen,supplied_index=index,projected_index=projected,relocations=relocations,
  all110_content_identities_exact=True,all_other_fields_exact=True,
  parent_locator_scope="Only explicit index locators are projected; executable source and client identity is fixed by all110 complete bytes/SHA and both whole-source inverses. No historical execution is inherited.")
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--output",type=P,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated Python without optimization")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 need(base.is_dir()and not any(p.is_symlink()for p in(base,*base.parents)),"real parent assembly")
 need(not out.exists()and out!=base and out not in base.parents and base not in out.parents,"fresh isolated output")
 out.mkdir(parents=True)
 R=dict(schema="r47.half-leaf-accumulategrad-census.source-report.v1",status="STARTING",compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None,old_native_qualification_transferred=False,started_time_ns=time.time_ns())
 inputs={}
 def bind(p,e=None):
  p=P(p);b=read(p)
  if e is not None:need(pin(b)==ident(e),"whole input identity "+str(p))
  need(str(p)not in inputs or inputs[str(p)]==b,"input stable across reads");inputs[str(p)]=b;return b
 def zwrite(name,obj):
  b=enc(obj);packed=zlib.compress(b,9)
  need(zlib.decompress(packed)==b,"whole compressed inverse")
  return dict(codec="zlib",file=write(out/name,packed),decoded=pin(b))
 try:
  bind(P(__file__).absolute())
  parent_raw=bind(ip);I=parse(parent_raw)
  fixed_parent=parse(bind(here/"EXPECTED_PARENT_INDEX.json",PARENT))
  fixed_output=parse(bind(here/"EXPECTED_SOURCE_INDEX.json",EXPECTED))
  parent_projection=portable_index(I,fixed_parent,"capacity parent")
  need(I["schema"]=="r47.leaf.capacity.static-source-index.v1" and I["unit_count"]==64 and len(I["limits"])==14,"exact 51eb parent and64/14")
  S=parse(bind(here/"SPEC.json",SPEC));Vraw=bind(here/"SOURCE_MODEL.py",MODEL);crow=bind(here/"ACTUAL_CASE397_CENSUS.json",CENSUS)
  before={}
  for group,directory,count in GROUPS:
   need(len(I[group])==count,"complete input count")
   root=base/directory;actual={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}
   need(actual==set(I[group]),"exact parent membership "+group)
   before[group]={n:bind(root/relative(n),e)for n,e in I[group].items()}
  need(pin(before["source82"][BP])==BUILDER,"original builder whole bytes")
  M=types.ModuleType("_pinned_complete_runtime_source_builder");M.__file__=str(base/"source82"/BP);sys.modules[M.__name__]=M
  exec(compile(before["source82"][BP],M.__file__,"exec"),M.__dict__)
  need(M.LIMITS==I["limits"],"all14 original limits")
  manifest=parse(before["source82"][MP])
  def parent_read(path,sha=None):
   b=bind(path)
   if sha is not None:need(pin(b)["sha256"]==sha,"original builder input digest")
   return b
  original_runtime,original_units,parent_summary=M.check_sources(manifest,base/"source82"/SOURCE_PREFIX,parent_read)
  need(len(original_units)==64 and original_runtime==before["source82"][RP],"whole original64 gate")
  old=S["before"]["whole_utf8"].encode();new=S["after"]["whole_utf8"].encode();name=S["function"]
  need(pin(old)==ident(S["before"]) and pin(new)==ident(S["after"]),"whole function endpoints")
  original_parsed=M.parse_source(original_runtime)
  need(original_parsed["definitions"][name]==old,"exact current function before")
  body=old.decode()
  for e in S["edits"]:need(body.count(e["before"])==1,"unique exact forward");body=body.replace(e["before"],e["after"],1)
  need(body.encode()==new,"whole function forward")
  for e in reversed(S["edits"]):need(body.count(e["after"])==1,"unique exact inverse");body=body.replace(e["after"],e["before"],1)
  need(body.encode()==old,"whole function reverse")
  after={g:dict(v)for g,v in before.items()}
  for path in(RP,OP):
   need(before["source82"][path].count(old)==1,"whole function unique "+path)
   after["source82"][path]=before["source82"][path].replace(old,new,1)
   need(after["source82"][path].replace(new,old,1)==before["source82"][path],"whole source reverse")
  new_parsed=M.parse_source(after["source82"][RP])
  need(original_parsed["signatures"]==new_parsed["signatures"],"all runtime ABIs unchanged")
  need(set(original_parsed["definitions"])==set(new_parsed["definitions"]),"no function add/remove")
  for n,b in original_parsed["definitions"].items():need(new_parsed["definitions"][n]==(new if n==name else b),"all complete runtime bodies")
  m=copy.deepcopy(manifest);m["name"]="current96_half_leaf_accumulategrad_census_r47_v1"
  m["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:new_parsed[k]for k in("functions","blocks","instructions")})
  m.pop("expected_native_sha256",None);changed_entries=[]
  for e in m["units"]:
   rel=SOURCE_PREFIX+"/"+e["path"]
   if rel==OP:e["sha256"]=pin(after["source82"][OP])["sha256"];e.pop("expected_object_sha256",None);changed_entries.append(e["name"])
  need(changed_entries==["alpha_f64_partition_r39_v1"],"one actual owner manifest update")
  after["source82"][MP]=enc(m);candidate=out/"candidate";endpoints={}
  for group,directory,count in GROUPS:
   endpoints[group]={}
   for n,b in after[group].items():
    if group!="source82":ast.parse(b,n);need(b==before[group][n],"all28 clients unchanged")
    endpoints[group][n]=write(candidate/directory/relative(n),b)
  def current_read(path,sha=None):
   b=read(path)
   if sha is not None:need(pin(b)["sha256"]==sha,"candidate builder digest")
   return b
  final_runtime,final_units,summary=M.check_sources(m,candidate/"source82"/SOURCE_PREFIX,current_read)
  need(len(final_units)==64 and summary["module_dependencies"]==parent_summary["module_dependencies"],"original64 DAG retained")
  external=0;unit_proof=[]
  for (be,bb,bu),(ae,ab,au) in zip(original_units,final_units):
   need(be["name"]==ae["name"]and be["path"]==ae["path"],"whole64 order")
   need(bu["signatures"]==au["signatures"]and bu["imports"]==au["imports"]and bu["exports"]==au["exports"],"complete owner ABI/import/export unchanged")
   if be["name"]!="alpha_f64_partition_r39_v1":need(bb==ab,"other63 units unchanged")
   external+=sum(1 for target in M.CALL.findall(ab) if target.decode()in au["imports"])
   unit_proof.append(dict(name=ae["name"],before=pin(bb),after=pin(ab),functions=au["functions"],signatures=len(au["signatures"]),blocks=au["blocks"],instructions=au["instructions"],imports_exports_ABIs_identical=True))
  need(new_parsed["functions"]==I["functions"]and new_parsed["blocks"]==I["blocks"]+22 and new_parsed["instructions"]==I["instructions"]+244,"exact single-function source delta")
  V=types.ModuleType("_read_only_census_source_model");V.__file__=str(here/"SOURCE_MODEL.py");sys.modules[V.__name__]=V
  exec(compile(Vraw,V.__file__,"exec"),V.__dict__)
  proof=V.verify(original_runtime.decode(),S,crow)
  pp=write(out/"INDEPENDENT_SOURCE_MODEL_PROOF.json",proof)
  index=dict(schema="r47.typed-half-leaf-accumulategrad-census-source.v1",status="PASS_TYPED_HALF_LEAF_ACCUMULATEGRAD_CENSUS_SOURCE_ONLY",
   functions=new_parsed["functions"],blocks=new_parsed["blocks"],instructions=new_parsed["instructions"],external_calls=external,unit_count=64,limits=M.LIMITS,
   parent_index=dict(path=str(ip),**pin(parent_raw)),actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  output_projection=portable_index(index,fixed_output,"recorded single-function result")
  relocation=write(out/"PORTABLE_INDEX_BINDING.json",dict(schema="r47.typed-half-leaf-census.portable-binding.v1",
   actual_parent_index=dict(path=str(ip),**pin(parent_raw)),frozen_parent_index=dict(path=str(here/"EXPECTED_PARENT_INDEX.json"),**PARENT),
   frozen_result_index=dict(path=str(here/"EXPECTED_SOURCE_INDEX.json"),**EXPECTED),
   actual_parent_assembly=str(base),parent_projection=parent_projection,output_projection=output_projection,
   all110_parent_bytes_read=True,all110_result_bytes_read=True,original_indexes_rewritten=False))
  inverse=dict(schema="r47.half-leaf-census.complete-source82-client28-inverse.v1",before_index=I,after_index=index,whole_forward_inverse=True,groups={})
  for group,_,_ in GROUPS:
   inverse["groups"][group]={}
   for n,b in before[group].items():
    a=after[group][n];reverse=a
    if group=="source82"and n in(RP,OP):reverse=a.replace(new,old,1)
    elif group=="source82"and n==MP:reverse=before["source82"][MP]
    need(reverse==b,"whole110 inverse")
    inverse["groups"][group][n]=dict(before=pin(b),after=pin(a),before_utf8=b.decode(),after_utf8=a.decode())
  iv=zwrite("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse)
  changed=[n for n in before["source82"]if before["source82"][n]!=after["source82"][n]]
  need(set(changed)=={RP,MP,OP},"exact three source changes")
  for group,directory,_ in GROUPS:
   for n,e in endpoints[group].items():need(read(e["path"])==after[group][n],"final full candidate readback")
  for p,b in inputs.items():need(read(p)==b,"all frozen inputs unchanged")
  ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  write(out/"COMPLETE_FUNCTION_SPEC.json",S)
  up=write(out/"ORIGINAL64_ABI_AND_DAG_PROOF.json",dict(units=unit_proof,limits=M.LIMITS,before=parent_summary,after=summary))
  R.update(status=index["status"],index=ix,source_index=ix,assembly=str(candidate),inverse=iv,full_source_inverse=iv,proof=pp,unit_proof=up,
   changed_files=sorted(changed),changed_functions=[name],counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},
   counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},limits=M.LIMITS,
   all64_original14_passed=True,complete82_forward_inverse=True,complete28_unchanged=True,all_inputs={p:pin(b)for p,b in inputs.items()},
   parent_index=dict(path=str(ip),**pin(parent_raw)),spec=dict(path=str(here/"SPEC.json"),**SPEC),all_inputs_unchanged=True,
   portable_index_binding=relocation,original_source_model_unchanged=True,original_single_function_spec_unchanged=True)
 except BaseException as error:
  R.update(status="FAIL_TYPED_HALF_LEAF_ACCUMULATEGRAD_CENSUS_SOURCE_ONLY",error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  hp=write(out/"HANDOFF.json",dict(schema="r47.typed-half-leaf-accumulategrad-census.source-handoff.v1",status=R["status"],report=rp,source_index=R.get("source_index"),assembly=R.get("assembly"),full_source_inverse=R.get("full_source_inverse"),spec=R.get("spec"),proof=R.get("proof"),unit_proof=R.get("unit_proof"),portable_index_binding=R.get("portable_index_binding"),actual_cold=None,actual_native=None,full_SOURCE_admission=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_TYPED_HALF_LEAF_ACCUMULATEGRAD_CENSUS_SOURCE_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
