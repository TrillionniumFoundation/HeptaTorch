"""Compose two independent exact half saved-metadata repairs on source0d7b.
Original64/14 gates, two-order full110 inverses, and frozen source models.
Portable index/path projections are explicit; failed5c2 is rebuilt to exact original bytes.
No compiler, native image, reference, comparator or client modification.
"""
import argparse,ast,copy,hashlib,json,lzma,os,pathlib,re,stat,sys,time,traceback,types,zlib
P=pathlib.Path
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
OP="tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta"
QP="tools/current_runtime/source/units/scan3920v1_27.hepta"
BP="tools/current_runtime/build.py"
SOURCE_PREFIX="tools/current_runtime/source"
PARENT={"bytes":38636,"sha256":"0d7b2fdbc62fa13893b07bce6532a82c2c89261f545cc40e9693d0a176d98eb6"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
SPEC={"bytes":54602,"sha256":"3669dd477ba64a372eec015374884fccbf236ce492cb7433e062d1d34e321ef9"}
QUERY_SPEC={"bytes":235923,"sha256":"020d937dfc28845cc9693bbb01a145c6502b686c26103500b0c0ebab3cfbbc87"}
QUERY_TRANSFORM={"bytes":1952,"sha256":"0429a298b7567dcde512289067f1dd8a05c1ccbc96e87849bd0b4d1422bfdf3c"}
QUERY_EVIDENCE={"bytes":87374,"sha256":"f3abca66f8b04bd84a422d3912d420ed5ea07b58bda99fb9940d6c60e8f5ebb3"}
QUERY_VERIFY={"bytes":10864,"sha256":"33e242451647601348bbea1fa1e96105a2edafcca1679030465c0720868ba363"}
QUERY_MODEL={"bytes":14230,"sha256":"67d85e8a35f4e632bf2b9c01282f92a0290a74a18c8e6db9be463eaeb495735b"}
QUERY_CENSUS={"bytes":14761,"sha256":"3d5037a4ae0a6f78bdb078914cdb89d861d6d782b538213b71cb265f3faeb467"}
LIFECYCLE={"bytes":34634,"sha256":"ae0fe96ee9d0b2c70fa8cfc1c2c54f300161dc28cdbcabef8a15c341eb0154e0"}
GC_ROUTE={"bytes":2150,"sha256":"7ebe20fbce710b3cccc712f2b17359328319bc28a5a3b2376cb3ad7fdb0f3c59"}
MODEL={"bytes":14139,"sha256":"b429a4fef99a08a90c9bf2713ae74baf278f0c4852ab80471bbd4b1dd9c9088c"}
CENSUS={"bytes":15121,"sha256":"84a0428855a55a255c3a81e95b4e1a340db25c821332c9de4bc6b0f88d83c353"}
OWNER_XZ={"bytes":2568,"sha256":"ca24be93cf6cef51727e0767e73fd081431ef6cfb15274b62e68e61c236d4201"}
OWNER_RAW={"bytes":436880,"sha256":"d6672d0e0bd0f86db30459105e9223d59b86b8f29d722600985c7a59dec50d0e"}
SSA_SPEC={"bytes":245063,"sha256":"4eb4de4432ff7d1332fd38d62efdb8088209e689188ed8c8c7519dc2d75e6e6f"}
SSA_TRANSFORM={"bytes":991,"sha256":"d90b25c991598d4dd2a7771981ed79ffa2cd1020cd9acfa8ca20ca66f5621421"}
SSA_VERIFY={"bytes":8604,"sha256":"0ebd04346e116d5e003b4ca398813cf06f2c78c91dc8a5c4b0534eae2a8933aa"}
SSA_CHECKER={"bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"}
SSA_PROFILE={"bytes":12361,"sha256":"c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"}
SSA_GUARD={"bytes":3996,"sha256":"20480b5205a4bbce56182b97c389f8fe8dec176e60716b6f47e0229c9cb9337f"}
FAILED_INDEX={"bytes":38749,"sha256":"5c2bd197588ef0cd488e43ce656d9ad948355da3f8ba02380eeb9f514912829c"}
EXPECTED_OUTPUT={"bytes":38749,"sha256":"0fd887340b4783b9b41c4f40eaf902f7184900f8ff682b592e8878e085253770"}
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
 p=resolve_read_path(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymbolic path")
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
READ_RELOCATION={}
def resolve_read_path(path):
 p=P(path)
 need(p.is_absolute() and str(p)==str(path),"explicit absolute read path")
 return P(READ_RELOCATION.get(str(p),str(p)))
def reconstruct_failed_inputs(before,failed_index,view_spec,query_spec,ssa_spec,here,out,base):
 need(not READ_RELOCATION,"one explicit failed-history reconstruction")
 restored={g:dict(v)for g,v in before.items()}
 for spec,old_key,new_key in((view_spec,"before_utf8","after_utf8"),):
  old=spec[old_key].encode();new=spec[new_key].encode()
  for path in(RP,spec["owner"]):
   need(restored["source82"][path].count(old)==1,"reconstruct original view once")
   restored["source82"][path]=restored["source82"][path].replace(old,new,1)
 old=query_spec["whole_before"]["text"].encode();new=query_spec["whole_after"]["text"].encode()
 for path in(RP,query_spec["owner"]):
  need(restored["source82"][path].count(old)==1,"reconstruct original query once")
  restored["source82"][path]=restored["source82"][path].replace(old,new,1)
 b=types.ModuleType("_frozen_builder_for_portable_failed_history");b.__file__=str(base/"source82"/BP)
 exec(compile(before["source82"][BP],b.__file__,"exec"),b.__dict__)
 parsed=b.parse_source(restored["source82"][RP])
 manifest=parse(before["source82"][MP]);manifest["name"]="current96_half_saved_query_and_view_release_r47_v1"
 manifest["runtime"].update(sha256=pin(restored["source82"][RP])["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")})
 manifest.pop("expected_native_sha256",None)
 for e in manifest["units"]:
  path=SOURCE_PREFIX+"/"+e["path"]
  if path in(OP,QP):e["sha256"]=pin(restored["source82"][path])["sha256"];e.pop("expected_object_sha256",None)
 restored["source82"][MP]=enc(manifest)
 mappings={};root=out/"reconstructed-failed5c2-inputs"
 for group,directory,count in GROUPS:
  need(set(restored[group])==set(failed_index[group])and len(restored[group])==count,"complete recorded failed membership")
  for name,raw in restored[group].items():
   entry=failed_index[group][name];need(pin(raw)==ident(entry),"whole rebuilt failed-source identity "+group+"/"+name)
   actual=write(root/directory/relative(name),raw)
   need(entry["path"]not in mappings,"unique old failed path")
   mappings[entry["path"]]=dict(recorded=copy.deepcopy(entry),reconstructed=actual,group=group,name=name)
 build=ssa_spec["failed_cold"]["build"];path=here/"FAILED_COLD_BUILD.original.json";raw=read(path)
 need(pin(raw)==ident(build),"whole copied failed-cold record")
 need(build["path"]not in mappings,"separate recorded build path")
 mappings[build["path"]]=dict(recorded=copy.deepcopy(build),reconstructed=dict(path=str(path),**pin(raw)),group="historical_cold_metadata",name="build.json")
 need(len(mappings)==111,"all110 failed inputs plus one copied failed-cold record")
 READ_RELOCATION.update({old:row["reconstructed"]["path"]for old,row in mappings.items()})
 return mappings

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--output",type=P,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated Python without optimization")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 need(base.is_dir()and not any(p.is_symlink()for p in(base,*base.parents)),"real parent assembly")
 need(not out.exists()and out!=base and out not in base.parents and base not in out.parents,"fresh isolated output")
 out.mkdir(parents=True)
 R=dict(schema="r47.half-saved-query-and-view-release.source-report.v1",status="STARTING",compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None,old_native_qualification_transferred=False,started_time_ns=time.time_ns())
 inputs={}
 def bind(p,e=None):
  p=resolve_read_path(p);b=read(p)
  if e is not None:need(pin(b)==ident(e),"whole input identity "+str(p))
  need(str(p)not in inputs or inputs[str(p)]==b,"input stable across reads");inputs[str(p)]=b;return b
 def zwrite(name,obj):
  b=enc(obj);packed=zlib.compress(b,9)
  need(zlib.decompress(packed)==b,"whole compressed inverse")
  return dict(codec="zlib",file=write(out/name,packed),decoded=pin(b))
 try:
  bind(P(__file__).absolute())
  parent_raw=bind(ip);I=parse(parent_raw)
  fixed_parent=parse(bind(here/"EXPECTED_PARENT_INDEX.json",PARENT));fixed_output=parse(bind(here/"EXPECTED_SOURCE_INDEX.json",EXPECTED_OUTPUT))
  parent_projection=portable_index(I,fixed_parent,"CI16 typed-half census parent")
  need(I["schema"]=="r47.typed-half-leaf-accumulategrad-census-source.v1" and I["unit_count"]==64 and len(I["limits"])==14,"exact 0d7b content parent and64/14")
  S=parse(bind(here/"VIEW_SPEC.json",SPEC));Vraw=bind(here/"SOURCE_MODEL.py",MODEL);crow=bind(here/"ACTUAL_CASE400_CENSUS.json",CENSUS)
  owner_raw=lzma.decompress(bind(here/"ACTUAL_CASE400_OWNER.xz",OWNER_XZ));need(pin(owner_raw)==OWNER_RAW,"complete original raw Owner")
  query_raw=bind(here/"QUERY_SPEC.json",QUERY_SPEC);QTraw=bind(here/"QUERY_TRANSFORM.py",QUERY_TRANSFORM)
  query_evidence=bind(here/"QUERY_EVIDENCE.json",QUERY_EVIDENCE)
  QVraw=bind(here/"QUERY_VERIFY.py",QUERY_VERIFY);QMraw=bind(here/"QUERY_MODEL.py",QUERY_MODEL)
  query_census=bind(here/"ACTUAL_CASE397_CENSUS.json",QUERY_CENSUS)
  ssa_spec_raw=bind(here/"SSA_SPEC.json",SSA_SPEC);SS=parse(ssa_spec_raw)
  need(ident(SS["parent_index"])==FAILED_INDEX,"SSA repair keeps exact failed-source lineage")
  ssa_transform_raw=bind(here/"SSA_TRANSFORM.py",SSA_TRANSFORM);ssa_verify_raw=bind(here/"SSA_VERIFY.py",SSA_VERIFY)
  ssa_checker_raw=bind(here/"SSA_CHECK.original.py",SSA_CHECKER);ssa_profile_raw=bind(here/"SSA_PROFILE.json",SSA_PROFILE)
  ssa_guard_raw=bind(here/"NATIVE_SSA_CAPACITY_GUARD.py",SSA_GUARD)
  failed_index_raw=bind(here/"FAILED5C2_SOURCE_INDEX.json",FAILED_INDEX);FI=parse(failed_index_raw)
  need(FI["parent_index"]==fixed_output["parent_index"] and ident(FI["parent_index"])==PARENT and FI["limits"]==I["limits"],"recorded failed cold source keeps original valid 0d7 parent locator")
  SS_T=types.ModuleType("_exact_query_ssa_transform");SS_T.__file__=str(here/"SSA_TRANSFORM.py");exec(compile(ssa_transform_raw,SS_T.__file__,"exec"),SS_T.__dict__)
  SS_V=types.ModuleType("_independent_query_ssa_verifier");SS_V.__file__=str(here/"SSA_VERIFY.py");exec(compile(ssa_verify_raw,SS_V.__file__,"exec"),SS_V.__dict__)
  SG=types.ModuleType("_original_native_ssa_capacity_supplement");SG.__file__=str(here/"NATIVE_SSA_CAPACITY_GUARD.py");exec(compile(ssa_guard_raw,SG.__file__,"exec"),SG.__dict__)
  lifecycle=parse(bind(here/"RELEASE_LIFECYCLE.json",LIFECYCLE));gc_route=parse(bind(here/"GC_ROUTE.json",GC_ROUTE))
  QT=types.ModuleType("_exact_half_saved_query_transform");QT.__file__=str(here/"QUERY_TRANSFORM.py");sys.modules[QT.__name__]=QT
  exec(compile(QTraw,QT.__file__,"exec"),QT.__dict__);QS=QT.load_spec(query_raw)
  need(ident(QS["base_source_index"])==PARENT and ident(S["parent_index"])==PARENT,"shared exact 0d7b input")
  before={}
  for group,directory,count in GROUPS:
   need(len(I[group])==count,"complete input count")
   root=base/directory;actual={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}
   need(actual==set(I[group]),"exact parent membership "+group)
   before[group]={n:bind(root/relative(n),e)for n,e in I[group].items()}
  virtual_failed_inputs=reconstruct_failed_inputs(before,FI,S,QS,SS,here,out,base)
  frozen_read_map=dict(READ_RELOCATION)
  failed={}
  for group,directory,count in GROUPS:
   need(len(FI[group])==count and set(FI[group])==set(I[group]),"complete recorded failed-source population")
   failed[group]={n:bind(e["path"],e)for n,e in FI[group].items()}
  failed_build=parse(bind(P(SS["failed_cold"]["build"]["path"]),SS["failed_cold"]["build"]))
  need(failed_build["status"]=="FAIL" and failed_build["error"]=="native tool refused: scan3920v1_27" and failed_build["compiler_sha256"]==SG.COMPILER,"preserve actual failed cold")
  need(failed_build["processes"][-1]==SS["failed_cold"]["process"] and pin(failed["source82"][QP])==SS["failed_cold"]["source"],"exact original refused unit and process")
  need(pin(before["source82"][BP])==BUILDER and failed["source82"][BP]==before["source82"][BP],"original builder whole bytes")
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
  failed_runtime,failed_units,failed_summary=M.check_sources(parse(failed["source82"][MP]),out/"reconstructed-failed5c2-inputs"/"source82"/SOURCE_PREFIX,parent_read)
  need(failed_runtime==failed["source82"][RP] and len(failed_units)==64 and failed_summary["module_dependencies"]==parent_summary["module_dependencies"],"recorded failed source full64 and unchanged DAG")
  parent_ssa=SG.verify(M,original_runtime,original_units,ssa_checker_raw,ssa_profile_raw)
  failed_ssa=SG.verify(M,failed_runtime,failed_units,ssa_checker_raw,ssa_profile_raw)
  need(parent_ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY" and parent_ssa["aggregate_functions"]==4453,"valid original parent all-function native SSA")
  need(failed_ssa["status"]=="FAIL_ORIGINAL_NATIVE_SSA_CAPACITY" and len(failed_ssa["violations"])==2 and all(r["function"]==SS["function"] and r["highest_slot"]==2055 for r in failed_ssa["violations"]),"exact aggregate and owner failed SSA diagnosis")
  old=S["before_utf8"].encode();new=S["after_utf8"].encode();name=S["function"]
  need(pin(old)==ident(S["before"]) and pin(new)==ident(S["after"]),"whole function endpoints")
  original_parsed=M.parse_source(original_runtime)
  need(original_parsed["definitions"][name]==old,"exact current function before")
  QE=parse(query_evidence)
  need(ident(QE["runtime"])==pin(original_runtime) and ident(lifecycle["runtime"])==pin(original_runtime),"same complete original runtime for query and lifecycle")
  for n,e in QE["functions"].items():
   b=e["text"].encode();need(pin(b)==ident(e) and original_parsed["definitions"][n]==b,"whole query dependency body "+n)
  for n,e in lifecycle["functions"].items():
   b=e["whole_utf8"].encode();need(pin(b)==ident(e) and original_parsed["definitions"][n]==b,"whole lifecycle dependency body "+n)
  for e in(S["validator"],S["release_existing"]):
   b=e["whole_utf8"].encode();need(pin(b)==ident(e) and original_parsed["definitions"][e["name"]]==b,"full original saved-hold validator and release")
  need(gc_route["raw"]==OWNER_RAW and gc_route["native_executed"]is False,"original readonly GC evidence boundary")
  body=old.decode()
  for e in S["edits"]:need(body.count(e["before"])==1,"unique exact forward");body=body.replace(e["before"],e["after"],1)
  need(body.encode()==new,"whole function forward")
  for e in reversed(S["edits"]):need(body.count(e["after"])==1,"unique exact inverse");body=body.replace(e["after"],e["before"],1)
  need(body.encode()==old,"whole function reverse")
  qname=QS["function"];qold=QS["whole_before"]["text"].encode();qintermediate=QS["whole_after"]["text"].encode()
  need(SS["function"]==qname and SS["owner"]==QP and SS["whole_before"]["text"].encode()==qintermediate,"exact failed query intermediate")
  qnew=SS_T.forward(qintermediate,SS);need(SS_T.inverse(qnew,SS)==qintermediate,"whole SSA projection reverse")
  ssa_equivalence=SS_V.verify(qintermediate,qnew,SS,ssa_checker_raw,ssa_profile_raw)
  need(ssa_equivalence["status"]=="PASS_EXACT_SOURCE_EQUIVALENCE_ONLY" and ssa_equivalence["ordered_calls"]==195 and ssa_equivalence["after_declarations"]["highest_slot"]==2047,"original complete SSA expression proof")
  need(qname!=name and S["owner"]==OP and QS["owner"]==QP,"two distinct functions and exact owners")
  need(original_parsed["definitions"][qname]==qold,"query complete current preimage")
  need(QT.transform_function(qold,QS)==qintermediate and QT.transform_function(qintermediate,QS,True)==qold,"original query whole function two-way replay")
  transforms=[dict(name=name,old=old,new=new,owner=OP),dict(name=qname,old=qold,new=qnew,owner=QP)]
  def apply_order(source,order,reverse=False):
   result=dict(source)
   for i in order:
    t=transforms[i];x=t["new"]if reverse else t["old"];y=t["old"]if reverse else t["new"]
    for path in(RP,t["owner"]):
     need(result[path].count(x)==1,"whole unique container preimage "+t["name"]+" "+path)
     prior=result[path];result[path]=prior.replace(x,y,1)
     need(result[path].replace(y,x,1)==prior,"whole exact container inverse")
   return result
  first=apply_order(before["source82"],[0,1]);second=apply_order(before["source82"],[1,0])
  need(first==second,"both full82 application orders identical")
  need(apply_order(first,[1,0],True)==before["source82"] and apply_order(second,[0,1],True)==before["source82"],"both full82 inverse orders")
  after={g:dict(v)for g,v in before.items()};after["source82"]=first
  new_parsed=M.parse_source(after["source82"][RP])
  need(original_parsed["signatures"]==new_parsed["signatures"],"all runtime ABIs unchanged")
  need(set(original_parsed["definitions"])==set(new_parsed["definitions"]),"no function add/remove")
  replacements={name:new,qname:qnew}
  for n,body in original_parsed["definitions"].items():need(new_parsed["definitions"][n]==replacements.get(n,body),"all4451 other complete runtime bodies")
  m=copy.deepcopy(manifest);m["name"]="current96_half_saved_query_and_view_release_r47_v1"
  m["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:new_parsed[k]for k in("functions","blocks","instructions")})
  m.pop("expected_native_sha256",None);changed_entries=[]
  for e in m["units"]:
   rel=SOURCE_PREFIX+"/"+e["path"]
   if rel in(OP,QP):e["sha256"]=pin(after["source82"][rel])["sha256"];e.pop("expected_object_sha256",None);changed_entries.append(e["name"])
  need(set(changed_entries)=={"alpha_f64_partition_r39_v1","scan3920v1_27"} and len(changed_entries)==2,"two actual owner manifest updates")
  after["source82"][MP]=enc(m)
  for group,_,_ in GROUPS:
   for n,b in failed[group].items():
    reverse=after[group][n]
    if group=="source82" and n in(RP,QP):
     need(reverse.count(qnew)==1,"exact final query once in recorded-failure inverse")
     reverse=reverse.replace(qnew,qintermediate,1)
    elif group=="source82" and n==MP:
     fm=copy.deepcopy(m);fp=M.parse_source(failed_runtime)
     fm["runtime"].update(sha256=pin(failed_runtime)["sha256"],**{k:fp[k]for k in("functions","blocks","instructions")})
     for e in fm["units"]:
      if SOURCE_PREFIX+"/"+e["path"]==QP:e["sha256"]=pin(failed["source82"][QP])["sha256"]
     reverse=enc(fm)
    need(reverse==b,"complete recorded 5c2 to V2 byte inverse "+group+"/"+n)
  candidate=out/"candidate";endpoints={}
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
  final_ssa=SG.verify(M,final_runtime,final_units,ssa_checker_raw,ssa_profile_raw)
  need(final_ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY" and final_ssa["aggregate_functions"]==4453,"all final4453/64 native SSA bound")
  need(final_ssa["unit_function_instances"]==parent_ssa["unit_function_instances"]==failed_ssa["unit_function_instances"],"complete unchanged actual unit definition population")
  ssa_all=zwrite("ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib",dict(parent=parent_ssa,failed5c2=failed_ssa,candidate=final_ssa))
  ssa_equivalence_pin=write(out/"QUERY_SSA_EQUIVALENCE_PROOF.json",ssa_equivalence)
  external=0;original_external=0;unit_proof=[]
  for (be,bb,bu),(ae,ab,au) in zip(original_units,final_units):
   need(be["name"]==ae["name"]and be["path"]==ae["path"],"whole64 order")
   need(bu["signatures"]==au["signatures"]and bu["imports"]==au["imports"]and bu["exports"]==au["exports"],"complete owner ABI/import/export unchanged")
   if be["name"]not in("alpha_f64_partition_r39_v1","scan3920v1_27"):need(bb==ab,"other62 units unchanged")
   original_external+=sum(1 for target in M.CALL.findall(bb) if target.decode()in bu["imports"])
   external+=sum(1 for target in M.CALL.findall(ab) if target.decode()in au["imports"])
   unit_proof.append(dict(name=ae["name"],before=pin(bb),after=pin(ab),functions=au["functions"],signatures=len(au["signatures"]),blocks=au["blocks"],instructions=au["instructions"],imports_exports_ABIs_identical=True))
  need(original_external==I["external_calls"],"parent external call count from complete64 units")
  need(new_parsed["functions"]==I["functions"]and new_parsed["blocks"]==I["blocks"]+4 and new_parsed["instructions"]==I["instructions"]+46,"exact two-function source delta")
  V=types.ModuleType("_read_only_census_source_model");V.__file__=str(here/"SOURCE_MODEL.py");sys.modules[V.__name__]=V
  exec(compile(Vraw,V.__file__,"exec"),V.__dict__)
  proof=V.verify(original_runtime.decode(),S,crow,owner_raw)
  need(proof["status"]=="PASS_ACTUAL_CASE400_RAW_SOURCE_MODEL"and proof["all_raw_tables_and_descriptors_exact"]is True and proof["original_structure_result"]==0 and proof["candidate_structure_result"]==1,"actual case400 raw model terminal")
  need(proof["control_count"]==177 and proof["negative_controls"]==165 and proof["native_executed"]is False,"all original release controls and source-only boundary")
  pp=write(out/"INDEPENDENT_SOURCE_MODEL_PROOF.json",proof)
  QV=types.ModuleType("_exact_query_source_verifier");QV.__file__=str(here/"QUERY_VERIFY.py");sys.modules[QV.__name__]=QV
  exec(compile(QVraw,QV.__file__,"exec"),QV.__dict__)
  qstructure=QV.verify(query_raw,query_evidence)
  need(qstructure["status"]=="PASS_EXACT_QUERY_SOURCE_STRUCTURE_ONLY"and qstructure["native_executed"]is False,"whole query structural proof")
  qsp=write(out/"QUERY_SOURCE_STRUCTURE_PROOF.json",qstructure)
  QM=types.ModuleType("_bounded_query_source_model");QM.__file__=str(here/"QUERY_MODEL.py");sys.modules[QM.__name__]=QM
  exec(compile(QMraw,QM.__file__,"exec"),QM.__dict__)
  qproof=QM.verify(QV,query_raw,query_evidence,query_census)
  need(qproof["status"]=="PASS_BOUNDED_QUERY_AND_UNCHANGED_HOLD_READER_SOURCE_MODEL_ONLY"and qproof["constructed_control_count"]==201 and qproof["old_f32_f64_complete_result_and_primitive_trace_equal"]==132,"all fixed query controls")
  need(qproof["named_positive"]==60 and qproof["named_negative"]==56 and qproof["original397_before_status"]==7 and qproof["original397_after_modeled_payload"]==[1,1,0,6,2]and qproof["native_executed"]is False,"original397 fields and full hold-reader controls")
  qmp=write(out/"QUERY_SOURCE_MODEL_PROOF.json",qproof)
  lp=write(out/"UNCHANGED_RELEASE_LIFECYCLE_BINDING.json",dict(complete_runtime=pin(original_runtime),complete_contracts=dict(path=str(here/"RELEASE_LIFECYCLE.json"),**LIFECYCLE),original_readonly_route=dict(path=str(here/"GC_ROUTE.json"),**GC_ROUTE),all_contract_bodies_equal_original_runtime=True,all_lifecycle_bodies_unchanged_in_candidate=True,recorded_route=gc_route,native_executed=False,actual_final_hold_drop_qualified=False))
  index=dict(schema="r47.half-saved-query-and-view-release-source.v1",status="PASS_HALF_SAVED_QUERY_AND_VIEW_RELEASE_SOURCE_ONLY",
   functions=new_parsed["functions"],blocks=new_parsed["blocks"],instructions=new_parsed["instructions"],external_calls=external,unit_count=64,limits=M.LIMITS,
   parent_index=dict(path=str(ip),**pin(parent_raw)),actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  inverse=dict(schema="r47.half-saved-query-and-view-release.complete-source82-client28-inverse.v1",before_index=I,after_index=index,whole_forward_inverse=True,groups={})
  for group,_,_ in GROUPS:
   inverse["groups"][group]={}
   for n,b in before[group].items():
    a=after[group][n];reverse=a
    if group=="source82"and n in(RP,OP,QP):
     for t in reversed(transforms):
      if n in(RP,t["owner"]):need(reverse.count(t["new"])==1,"whole inverse target once");reverse=reverse.replace(t["new"],t["old"],1)
    elif group=="source82"and n==MP:reverse=before["source82"][MP]
    need(reverse==b,"whole110 inverse")
    inverse["groups"][group][n]=dict(before=pin(b),after=pin(a),before_utf8=b.decode(),after_utf8=a.decode())
  iv=zwrite("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse)
  failed_inverse=dict(schema="r47.failed5c2-to-ssa-corrected-source.complete110-inverse.v1",before_index=FI,after_index=index,whole_forward_inverse=True,failed_cold=SS["failed_cold"],old_cold_qualification_transferred=False,groups={})
  for group,_,_ in GROUPS:
   failed_inverse["groups"][group]={n:dict(before=pin(b),after=pin(after[group][n]),before_utf8=b.decode(),after_utf8=after[group][n].decode())for n,b in failed[group].items()}
  failed_iv=zwrite("FAILED5C2_TO_V2_COMPLETE110_INVERSE.json.zlib",failed_inverse)
  qfinal_spec=write(out/"COMPLETE_QUERY_FINAL_FUNCTION_SPEC.json",dict(schema="r47.half-saved-query.original-and-ssa-composition.v1",function=qname,owner=QP,parent_index=dict(path=str(ip),**pin(parent_raw)),
   whole_before=dict(text=qold.decode(),**pin(qold)),whole_intermediate=dict(text=qintermediate.decode(),**pin(qintermediate)),whole_after=dict(text=qnew.decode(),**pin(qnew)),
   original_query_spec=dict(path=str(here/"QUERY_SPEC.json"),**QUERY_SPEC),ssa_spec=dict(path=str(here/"SSA_SPEC.json"),**SSA_SPEC),
   original_edits=QS["exact_edits"],ssa_edits=SS["exact_edits"],whole_forward_inverse=True))
  changed=[n for n in before["source82"]if before["source82"][n]!=after["source82"][n]]
  need(set(changed)=={RP,MP,OP,QP},"exact four source changes")
  for group,directory,_ in GROUPS:
   for n,e in endpoints[group].items():need(read(e["path"])==after[group][n],"final full candidate readback")
  for p,b in inputs.items():need(read(p)==b,"all frozen inputs unchanged")
  need(READ_RELOCATION==frozen_read_map,"failed-history resolver unchanged")
  for historical,row in virtual_failed_inputs.items():
   need(READ_RELOCATION[historical]==row["reconstructed"]["path"] and pin(read(row["reconstructed"]["path"]))==ident(row["recorded"]),"entire exact virtual-to-physical input binding")
  virtual_pin=write(out/"VIRTUAL_FAILED_INPUTS.json",dict(schema="r47.portable-failed5c2-input-reconstruction.v1",mapping=virtual_failed_inputs,
   failed_source_index=dict(path=str(here/"FAILED5C2_SOURCE_INDEX.json"),**FAILED_INDEX),original_indexes_rewritten=False,
   exact110_content_identities_rebuilt=True,original_cold_record_copied_byte_exact=True,compiler_executed=False,native_executed=False))
  output_projection=portable_index(index,fixed_output,"recorded combined V2 source result")
  relocation=write(out/"PORTABLE_INDEX_BINDING.json",dict(schema="r47.half-saved-query-release.portable-binding.v2",
   actual_parent_index=dict(path=str(ip),**pin(parent_raw)),frozen_parent_index=dict(path=str(here/"EXPECTED_PARENT_INDEX.json"),**PARENT),
   actual_parent_assembly=str(base),parent_projection=parent_projection,output_projection=output_projection,
   all110_parent_bytes_read=True,all110_result_bytes_read=True,original_indexes_rewritten=False,
   virtual_failed_inputs=virtual_pin,all_inputs_are_real_physical_paths=True))
  ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  write(out/"COMPLETE_VIEW_FUNCTION_SPEC.json",S)
  write(out/"COMPLETE_QUERY_FUNCTION_SPEC.json",QS)
  up=write(out/"ORIGINAL64_ABI_AND_DAG_PROOF.json",dict(units=unit_proof,limits=M.LIMITS,before=parent_summary,after=summary))
  R.update(status=index["status"],index=ix,source_index=ix,assembly=str(candidate),inverse=iv,full_source_inverse=iv,proof=pp,unit_proof=up,
   query_structure_proof=qsp,query_model_proof=qmp,release_lifecycle_binding=lp,
   query_model_scope="Frozen original query model executes on the exact 5c2 intermediate; complete SSA expression/edge/call equivalence proves the final query projection.",
   native_ssa_proof=ssa_all,query_ssa_equivalence=ssa_equivalence_pin,query_final_spec=qfinal_spec,failed5c2_inverse=failed_iv,
   original_native_ssa_limit=2047,all4453_and64_native_ssa_passed=True,failed5c2_and_failed_cold_preserved=True,
   native_ssa_counts=dict(parent_max=parent_ssa["maximum_highest_slot"],failed5c2_max=failed_ssa["maximum_highest_slot"],candidate_max=final_ssa["maximum_highest_slot"],aggregate_functions=final_ssa["aggregate_functions"],unit_function_instances=final_ssa["unit_function_instances"]),
   changed_files=sorted(changed),changed_functions=[name,qname],two_application_orders_identical=True,other4451_functions_unchanged=True,counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},
   counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},limits=M.LIMITS,
   all64_original14_passed=True,complete82_forward_inverse=True,complete28_unchanged=True,all_inputs={p:pin(b)for p,b in inputs.items()},
   parent_index=dict(path=str(ip),**pin(parent_raw)),spec=dict(view=dict(path=str(here/"VIEW_SPEC.json"),**SPEC),query=dict(path=str(here/"QUERY_SPEC.json"),**QUERY_SPEC),ssa=dict(path=str(here/"SSA_SPEC.json"),**SSA_SPEC),query_final=qfinal_spec),all_inputs_unchanged=True,
   portable_index_binding=relocation,virtual_failed_inputs=virtual_pin,all_inputs_are_real_physical_paths=True,
   original_models_and_all_source_guards_unchanged=True,original_failed_indexes_rewritten=False)
 except BaseException as error:
  R.update(status="FAIL_HALF_SAVED_QUERY_AND_VIEW_RELEASE_SOURCE_ONLY",error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  hp=write(out/"HANDOFF.json",dict(schema="r47.half-saved-query-and-view-release.source-handoff.v1",status=R["status"],report=rp,source_index=R.get("source_index"),assembly=R.get("assembly"),full_source_inverse=R.get("full_source_inverse"),spec=R.get("spec"),proof=R.get("proof"),query_structure_proof=R.get("query_structure_proof"),query_model_proof=R.get("query_model_proof"),release_lifecycle_binding=R.get("release_lifecycle_binding"),unit_proof=R.get("unit_proof"),native_ssa_proof=R.get("native_ssa_proof"),query_ssa_equivalence=R.get("query_ssa_equivalence"),query_final_spec=R.get("query_final_spec"),failed5c2_inverse=R.get("failed5c2_inverse"),native_ssa_counts=R.get("native_ssa_counts"),portable_index_binding=R.get("portable_index_binding"),virtual_failed_inputs=R.get("virtual_failed_inputs"),actual_cold=None,actual_native=None,full_SOURCE_admission=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_HALF_SAVED_QUERY_AND_VIEW_RELEASE_SOURCE_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
