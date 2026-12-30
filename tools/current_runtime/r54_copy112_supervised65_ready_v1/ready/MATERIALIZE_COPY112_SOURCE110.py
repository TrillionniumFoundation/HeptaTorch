"""Prepare unqualified complete110 inputs; retain old SOURCE/native evidence."""
import ast,copy,hashlib,json,os,resource,signal,stat,sys
from pathlib import Path,PurePosixPath
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:
  need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def ordinary(p):
 p=Path(p);need(p.is_absolute() and ".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path");return p
def fsync_dir(p):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def whole(r):
 b=r["whole_utf8"].encode();need(pin(b)==ident(r),"whole inverse side");return b
def inverse(x,expected):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"exact candidate")
 v=a;positions=[]
 for e in x["edits"]:
  f,t=e["before"].encode(),e["after"].encode()
  need(v.count(f)==1 and pin(v)==e["whole_before"],"unique whole forward")
  at=v.index(f);need(at==e["offset"],"exact offset");positions.append(at)
  v=v[:at]+t+v[at+len(f):];need(pin(v)==e["whole_after"],"whole forward output")
 need(v==b,"whole forward")
 for e,at in reversed(list(zip(x["edits"],positions))):
  f,t=e["before"].encode(),e["after"].encode();need(v[at:at+len(t)]==t,"reverse span")
  v=v[:at]+f+v[at+len(t):];need(pin(v)==e["whole_before"],"whole reverse")
 need(v==a,"entire inverse")
 return dict(before=pin(a),after=pin(b),edits=len(positions))
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def row(r):
 need(type(r)is dict and set(r)=={"path","bytes","sha256"}and type(r["bytes"])is int and r["bytes"]>=0
      and type(r["sha256"])is str and len(r["sha256"])==64 and all(c in "0123456789abcdef"for c in r["sha256"]),"exact whole row")
 p=PurePosixPath(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts,"normalized absolute input")
 return r
def relative(n):
 p=PurePosixPath(n);need(type(n)is str and not p.is_absolute()and str(p)==n and ".."not in p.parts and n not in(".",""),"normalized relative member")
 return n
def metadata_inverse(before,after):
 a,b=parse(before),parse(after);changes=[]
 def walk(x,y,p):
  if type(x)is dict and type(y)is dict and set(x)==set(y):
   for k in sorted(x):walk(x[k],y[k],p+[k])
  elif x!=y:changes.append(dict(path=p,before=x,after=y))
 walk(a,b,[])
 def apply(v,edits,forward):
  v=copy.deepcopy(v)
  for e in edits:
   p=e["path"];old,new=(e["before"],e["after"])if forward else(e["after"],e["before"])
   if not p:need(v==old,"entire metadata old value");v=copy.deepcopy(new);continue
   cursor=v
   for k in p[:-1]:cursor=cursor[k]
   need(cursor[p[-1]]==old,"complete metadata old value");cursor[p[-1]]=copy.deepcopy(new)
  return v
 need(encoded(a)==before and encoded(b)==after,"canonical complete metadata endpoints")
 need(encoded(apply(a,changes,True))==after and encoded(apply(b,list(reversed(changes)),False))==before,"whole metadata forward and inverse")
 return dict(schema="r54.matching-inspection.complete-metadata-inverse.v1",before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=changes,whole_forward_equal=True,whole_reverse_equal=True)
def derive(read,packet):
 import re
 need(type(packet)is dict and set(packet)=={"request","patch_utf8","prepared_relation_utf8"},"complete copy112-autograd source packet")
 q=packet["request"];need(q==FROZEN,"one immutable copy112-autograd source request")
 patch_raw=packet["patch_utf8"].encode();prepared_raw=packet["prepared_relation_utf8"].encode()
 need(pin(patch_raw)==q["patch"]and pin(prepared_raw)==q["prepared_relation"],"both complete reviewed source proofs")
 patch=parse(patch_raw);prepared=parse(prepared_raw)
 expected_functions={"retained_enable","r45_leaf_view_route","scanad3845_basic","retainedlayout_leaf_valid","gradient_get_public","rankn_cast_ad_view_backward_r46_v1","normalization_cast_capture_r46_v1"}
 prefix="source82/tools/current_runtime/source/";runtime=prefix+"runtime.hepta";mp=prefix+"manifest.json"
 changed_names=sorted(q["changed_members"])
 need(patch["schema"]=="r54.copy112-seven.complete-whole-functions.v1"and set(patch["functions"])==expected_functions
      and sorted(patch["files"])==changed_names and len(changed_names)==6,"exact seven original functions and six source files")
 need(prepared["schema"]=="r54.copy112-seven.complete110.v1"and prepared["SOURCE_qualified"]is False
      and prepared["native_qualified"]is False and prepared["unchanged_members"]==104 and prepared["changed_members"]==6
      and prepared["unchanged_functions"]==4463 and set(prepared["changed_functions"])==expected_functions,
      "prepared source proof carries no execution qualification")
 def apply_steps(raw,steps):
  initial=raw
  for e in steps:
   a,b=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"]
   need(type(at)is int and at>=0 and a!=b and raw.count(a)==1 and raw.index(a)==at and pin(raw)==e["whole_before"],"complete source forward span")
   raw=raw[:at]+b+raw[at+len(a):];need(pin(raw)==e["whole_after"],"complete source forward identity")
  after=raw
  for e in reversed(steps):
   a,b=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"]
   need(pin(raw)==e["whole_after"]and raw[at:at+len(b)]==b,"complete source reverse span")
   raw=raw[:at]+a+raw[at+len(b):];need(pin(raw)==e["whole_before"],"complete source reverse identity")
  need(raw==initial,"entire source inverse returns original bytes");return after
 for n,e in patch["functions"].items():
  a,b=e["before_utf8"].encode(),e["after_utf8"].encode()
  need(pin(a)==e["before"]and pin(b)==e["after"]and a!=b
       and a.split(b"\n",1)[0]==b.split(b"\n",1)[0]
       and a.startswith(("fn "+n+"(").encode())and a.endswith(b"end\n")and b.endswith(b"end\n"),"complete seven function endpoints and ABI")
 seen={};reads=[]
 def take(e):
  row(e);b=read(e);need(type(b)is bytes and pin(b)==ident(e),"whole immutable source input")
  need(e["path"]not in seen or seen[e["path"]]==e,"one complete input identity per path")
  seen[e["path"]]=dict(e);reads.append(dict(input=e,result=pin(b)));return b
 old_raw=take(q["source_index"]);origin_raw=take(q["origin_index"]);map_raw=take(q["member_map"])
 parent_raw=take(q["parent_materialization"]);composition_raw=take(q["parent_source_relation"])
 old,origin,mapping,parent,composition=map(parse,(old_raw,origin_raw,map_raw,parent_raw,composition_raw))
 need(set(old)==set(origin)==set(q["index_keys"]),"complete original sixteen-key endpoints")
 need(old["original_index"]==q["origin_index"]and mapping["source_index"]==q["source_index"]and mapping["origin_index"]==q["origin_index"]
      and old["composition"]==origin["composition"]==mapping["whole_derivation"]==q["parent_source_relation"],"complete actual unified input chain")
 need(old["limits"]==origin["limits"]==prepared["original14limits"]==q["limits"]and len(q["limits"])==14
      and {k:old[k]for k in q["counts"]}=={k:origin[k]for k in q["counts"]}==q["counts"],"entire original HIA count tuple and14 unchanged limits")
 need(all(old[k]is None and origin[k]is None for k in("qualification","full_SOURCE_admission","actual_native")),"input indexes are not execution reports")
 need(parent["schema"]=="r54.logical-not.complete110-materialization-proof.v1"
      and parent["status"]=="PASS_COMPLETE110_SOURCE_PREPARATION_ONLY"and parent["all_outputs_whole_readback"]is True
      and parent["source_members"]==110 and parent["changed_members"]==3 and parent["unchanged_members"]==107
      and parent["original64_gate_executed"]is True and parent["original_limits"]==q["limits"]
      and parent["whole_reads"]==230 and len(parent["whole_input_rows"])==115 and len(parent["runtime_input_readback"])==345,
      "entire actual logical_not parent materialization")
 need(parent["source_index"]==q["source_index"]and parent["origin_index"]==q["origin_index"]
      and parent["member_path_map"]==q["member_map"]and parent["derivation"]==q["parent_source_relation"],"all four actual parent bindings")
 need(parent["models_executed"]is False and parent["source_compiler_linker_native_executed"]is False
      and all(parent[k]is None for k in("full_SOURCE_admission","full_PyTorch_qualification")),"no qualification inherited from parent materialization")
 need(composition["schema"]=="r54.logical-not.complete110-source-relation.v1"
      and composition["status"]=="PASS_COMPLETE110_SOURCE_RELATION_ONLY"and composition["members"]==mapping["members"]
      and composition["all110_reverse_equal"]is True and composition["all107_unchanged"]is True
      and composition["all28_client_bytes_unchanged"]is True and composition["unchanged_function_count"]==4468
      and set(composition["actual_changed_functions"])=={"rankn_logical_not_common_tensor","rankn_logical_not_value"}
      and composition["current_summary"]==prepared["baseline"]and composition["original_limits"]==q["limits"]
      and composition["native_executed"]is False and composition["full_SOURCE_admission"]is None,
      "complete actual logical_not source relation and original populations")
 inputs={};groups={};input_rows={}
 for g,d,count in GROUPS:
  need(type(old[g])is dict and len(old[g])==count and old[g]==origin[g],"complete equal source/client index group")
  for n,e in sorted(old[g].items()):
   relative(n);name=d+"/"+n;need(e["path"]==mapping["candidate"]+"/"+name
       and parent["output_rows"]["candidate/"+name]==e,"exact actual parent source member")
   inputs[name]=take(e);groups[name]=(g,n);input_rows[name]=e
 need(mapping["member_counts"]=={g:c for g,d,c in GROUPS}and len(mapping["members"])==110
      and sorted((r["group"],r["name"])for r in mapping["members"])==sorted(groups.values()),"complete nonduplicated member map")
 for r in mapping["members"]:need(r["after"]==old[r["group"]][r["name"]],"entire original member mapping")
 planned={r["member"]:r for r in prepared["members"]}
 need(len(prepared["members"])==len(planned)==len(inputs)==110 and set(planned)==set(inputs),"all110 exact prepared members")
 need(all(planned[n]["before"]==pin(b)for n,b in inputs.items())and sum(len(b)for b in inputs.values())==q["before_member_bytes"],"all110 actual original bytes")
 need(pin(inputs[runtime])==patch["runtime"],"exact current aggregate baseline")
 modified=dict(inputs);whole_steps=[]
 for n in sorted(set(changed_names)-{mp}):
  e=patch["files"][n];need(pin(inputs[n])==e["before"]and len(e["edits"])==q["source_file_edit_counts"][n],"exact complete source edit population")
  modified[n]=apply_steps(inputs[n],e["edits"]);need(pin(modified[n])==e["after"],"complete changed source identity")
  whole_steps.extend(dict(path=n,offset=s["offset"],before=s["whole_before"],after=s["whole_after"])for s in e["edits"])
 me=patch["files"][mp];need(inputs[mp]==me["before_utf8"].encode()and pin(inputs[mp])==me["before"],"complete original manifest")
 modified[mp]=me["after_utf8"].encode();need(pin(modified[mp])==me["after"],"complete candidate manifest")
 need(all(planned[n]["after"]==pin(b)and planned[n]["changed"]is(inputs[n]!=b)for n,b in modified.items()),"all110 exact candidate identities and equalities")
 changed=sorted(n for n in inputs if inputs[n]!=modified[n]);need(changed==changed_names and len(changed)==6,"only runtime/four fixed owners/manifest change")
 need(sum(len(b)for b in modified.values())==q["after_member_bytes"],"complete candidate byte population")
 # Execute the original complete64 source parser and all14 limits on both endpoints.
 import types
 builder=types.ModuleType("copy112_original_complete64");builder_path="source82/tools/current_runtime/build.py";builder.__file__=input_rows[builder_path]["path"]
 need(pin(inputs[builder_path])==prepared["original_builder"]==q["builder"],"entire original18797 builder")
 exec(compile(inputs[builder_path],builder.__file__,"exec"),builder.__dict__)
 need(builder.LIMITS==q["limits"],"original implementation of14 limits")
 virtual=Path("/complete-copy112-source")
 def check(manifest,files):
  def bind(path,expected):
   name=prefix+str(path.relative_to(virtual));raw=files[name];need(pin(raw)["sha256"]==expected,"whole original complete64 bound source");return raw
  return builder.check_sources(manifest,virtual,bind)
 before_manifest,after_manifest=parse(inputs[mp]),parse(modified[mp])
 _,before_units,before_summary=check(before_manifest,inputs);_,after_units,after_summary=check(after_manifest,modified)
 need(before_summary==prepared["baseline"]and after_summary==prepared["candidate"],"complete independently recomputed original/current summaries")
 need(len(before_units)==len(after_units)==64 and before_summary["module_dependencies"]==after_summary["module_dependencies"],"all64 original dependency DAG edges")
 need(before_summary["functions"]==after_summary["functions"]==4470 and before_summary["global_exports"]==after_summary["global_exports"]
      and {k:after_summary[k]for k in("functions","blocks","instructions")}==q["after_counts"],"complete current population and unchanged provider census")
 signatures=[]
 for (bn,br,b),(an,ar,a)in zip(before_units,after_units):
  need(bn["name"]==an["name"]and bn["path"]==an["path"]and b["exports"]==a["exports"],"every original64 ordered provider unchanged")
  need(all(a["signatures"].get(n)==v for n,v in b["signatures"].items())
       and all(a["imports"].get(n)==v for n,v in b["imports"].items()),"every original64 ABI/import/effect remains identical")
  rel=prefix+"units/"+bn["name"]+".hepta"
  old_declarations=re.findall(rb"^fn [^\n]+ external\(\)\n",br,re.M)
  new_declarations=re.findall(rb"^fn [^\n]+ external\(\)\n",ar,re.M)
  extra=[x.encode()for x in prepared["added_declarations"].get(rel,[])]
  need(new_declarations==old_declarations+extra,"only fixed existing-callee declarations appended after all original declarations")
  signatures.append(dict(name=bn["name"],original_signatures=len(b["signatures"]),current_signatures=len(a["signatures"]),original_imports=len(b["imports"]),current_imports=len(a["imports"]),original_exports_equal=True,all_original_abi_equal=True,added_declarations=[x.decode()for x in extra]))
 need(signatures==prepared["complete64_signature_relations"],"complete independent all64 signature relation")
 before_parsed=builder.parse_source(inputs[runtime]);after_parsed=builder.parse_source(modified[runtime])
 need(before_parsed["signatures"]==after_parsed["signatures"],"all4470 complete aggregate ABI/effects")
 actual_changed=sorted(n for n in before_parsed["definitions"]if before_parsed["definitions"][n]!=after_parsed["definitions"][n])
 need(actual_changed==sorted(expected_functions),"only seven original function definitions change")
 for n,e in patch["functions"].items():need(before_parsed["definitions"][n]==e["before_utf8"].encode()and after_parsed["definitions"][n]==e["after_utf8"].encode(),"complete physical seven-function endpoints")
 for name in ("rankn_logical_not_common_tensor","rankn_logical_not_value"):
  need(before_parsed["definitions"][name]==after_parsed["definitions"][name],"entire current logical_not implementation retained")
 need(set(patch["preserved_logical_not_functions"])=={"rankn_logical_not_common_tensor","rankn_logical_not_value"},"both complete logical_not functions preserved")
 before_external=sum(sum(t.decode("ascii")in u["imports"]for body in u["definitions"].values()for t in builder.CALL.findall(body))for _,_,u in before_units)
 after_external=sum(sum(t.decode("ascii")in u["imports"]for body in u["definitions"].values()for t in builder.CALL.findall(body))for _,_,u in after_units)
 need(before_external==old["external_calls"]==q["counts"]["external_calls"]==prepared["before_external_calls"] and after_external==q["after_external_calls"]==prepared["after_external_calls"],"complete64 imported call occurrences from all bodies")
 del before_units,after_units,before_parsed,after_parsed
 files={};out=q["output"];now={g:{}for g,d,c in GROUPS};relations=[];asts=[]
 def emit(n,b):
  relative(n);need(n not in files and type(b)is bytes,"one immutable output member");files[n]=b;return dict(path=out+"/"+n,**pin(b))
 for n,b in sorted(modified.items()):
  g,member=groups[n];new=emit("candidate/"+n,b);now[g][member]=new;relations.append(dict(group=g,name=member,before=input_rows[n],after=new,byte_equal=inputs[n]==b))
  if n.endswith(".py"):ast.parse(b,filename=new["path"]);compile(b,new["path"],"exec");asts.append(new)
 patch_row=emit("PATCH_WITH_WHOLE_INVERSES.json",patch_raw);prepared_row=emit("ORIGINAL_PREPARED110_RELATION.json",prepared_raw)
 source_relation=dict(schema="r54.copy112-autograd.complete110-source-relation.v1",status="PASS_COMPLETE110_SOURCE_RELATION_ONLY",members=relations,original_endpoint={k:q[k]for k in("source_index","origin_index","member_map")},parent_actual=q["parent_materialization"],parent_relation=q["parent_source_relation"],patch=patch_row,original_prepared_relation=prepared_row,original_limits=q["limits"],original_summary=before_summary,current_summary=after_summary,complete64_external_call_occurrences=dict(before=before_external,after=after_external),complete64_signature_relations=signatures,complete_whole_source_edits=whole_steps,all110_reverse_equal=True,all104_unchanged=True,all28_client_bytes_unchanged=True,unchanged_function_count=4463,actual_changed_functions=actual_changed,preserved_logical_not_functions=patch["preserved_logical_not_functions"],native_executed=False,full_SOURCE_admission=None)
 relation_row=emit("COMPLETE110_SOURCE_RELATION.json",encoded(source_relation))
 flat=dict(schema="heptatorch.integrated-compat.source110.r53.v1",status="PASS_INTEGRATED_SOURCE_ONLY",actual_source=True,unit_count=64,limits=q["limits"],files={n:pin(b)for n,b in sorted(modified.items())},source_relation=relation_row,actual_native=None,full_SOURCE_admission=None)
 flat_row=emit("COMPOSITION_INDEX.json",encoded(flat))
 current_counts=dict(q["after_counts"],unit_count=64,external_calls=after_external)
 new_origin=copy.deepcopy(origin);new_origin.update(now);new_origin.update(current_counts);new_origin.update(schema="r54.copy112-autograd.complete110-origin.v1",original_index=q["source_index"],parent_index=q["source_index"],composition=relation_row)
 new_origin_raw=encoded(new_origin);new_origin_row=emit("ORIGIN_SOURCE_INDEX.json",new_origin_raw)
 new=copy.deepcopy(old);new.update(now);new.update(current_counts);new.update(schema="r54.copy112-autograd.complete110-input.v1",original_index=new_origin_row,parent_index=q["source_index"],composition=relation_row)
 new_raw=encoded(new);new_row=emit("SOURCE_INDEX.json",new_raw)
 new_map=dict(schema="r54.copy112-autograd.complete110-member-relation.v1",original_source_index=q["source_index"],original_origin_index=q["origin_index"],original_member_map=q["member_map"],source_index=new_row,origin_index=new_origin_row,candidate=out+"/candidate",members=relations,member_counts={g:c for g,d,c in GROUPS},whole_derivation=relation_row,unchanged_members=104,changed_members=6,normalization_preserves_all110_member_bytes=False,full_SOURCE_admission=None,actual_native=None)
 new_map_raw=encoded(new_map);new_map_row=emit("MEMBER_PATH_MAP.json",new_map_raw)
 inverses={}
 for n,a,b in(("SOURCE_INDEX",old_raw,new_raw),("ORIGIN_SOURCE_INDEX",origin_raw,new_origin_raw),("MEMBER_PATH_MAP",map_raw,new_map_raw)):
  record=metadata_inverse(a,b);record["schema"]="r54.copy112-autograd.complete-metadata-inverse.v1";inverses[n]=emit(n+"_WHOLE_METADATA_INVERSE.json",encoded(record))
 continuation=dict(schema="r54.copy112-autograd.complete-cold-continuation.unbound.v1",ready=False,source_index=new_row,origin_index=new_origin_row,member_map=new_map_row,composition_index=flat_row,candidate=out+"/candidate",runtime=now["source82"]["tools/current_runtime/source/runtime.hepta"],original_limits=q["limits"],original65=dict(cpu_seconds=600,wall_alarm=600,memory_max_bytes=4294967296,compiler_processes=64,linker_processes=1),actual_build=None,actual_native=None,original_machine=None,original731=None,additional244=None,original_copy112=None,actual_comparison=None,full_SOURCE_admission=None,original32_actual=None,original3043_actual=None,prior_qualification_inherited=False,prior_object_equality_required=False)
 continuation_row=emit("COLD_CONTINUATION.unbound.json",encoded(continuation))
 for p in sorted(seen):take(seen[p])
 proof=dict(schema="r54.copy112-autograd.complete110-materialization-proof.v1",status="PASS_COMPLETE110_SOURCE_PREPARATION_ONLY",request=q,source_index=new_row,origin_index=new_origin_row,member_path_map=new_map_row,composition_index=flat_row,derivation=relation_row,metadata_inverses=inverses,unbound_continuation=continuation_row,source_members=110,changed_members=6,unchanged_members=104,original64_gate_executed=True,original_limits=q["limits"],before_counts={k:before_summary[k]for k in("functions","blocks","instructions")},after_counts=q["after_counts"],complete64_external_calls=dict(before=before_external,after=after_external),whole_input_rows=[seen[p]for p in sorted(seen)],ordered_whole_reads=reads,whole_reads=len(reads),python_syntax_rows=asts,source_compiler_linker_native_executed=False,models_executed=False,full_SOURCE_admission=None,full_PyTorch_qualification=None)
 return files,proof

class Reader:
 def __init__(self):self.rows={};self.records=[]
 def read(self,e):
  row(e);p=ordinary(e["path"]);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
  try:
   a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link original input")
   with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
   z=os.fstat(fd);c=p.lstat();keys=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
   need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in keys)and pin(b)==ident(e),"stable whole original input")
  finally:os.close(fd)
  need(e["path"]not in self.rows or self.rows[e["path"]]==e,"stable input identity")
  self.rows[e["path"]]=e;self.records.append(dict(input=e,version={k:getattr(a,k)for k in keys},result=pin(b)));return b
 def finish(self):
  for e in [self.rows[p]for p in sorted(self.rows)]:self.read(e)
def write(staging,name,b):
 p=staging/relative(name);ordinary(p);p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 need(p.read_bytes()==b and p.lstat().st_nlink==1,"entire newly written member")
 fsync_dir(p.parent)
def publish(staging,target):
 import ctypes
 libc=ctypes.CDLL(None,use_errno=True);rename=libc.renameat2
 rename.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint];rename.restype=ctypes.c_int
 need(rename(-100,os.fsencode(staging),-100,os.fsencode(target),1)==0,"atomic directory RENAME_NOREPLACE; staging retained on failure")
 fsync_dir(target.parent)
def closed_tree(root,expected):
 ordinary(root);need(root.is_dir(),"real complete source directory");found=[]
 for p in root.rglob("*"):
  need(not p.is_symlink(),"no symlinked source inventory")
  if p.is_file():need(p.lstat().st_nlink==1,"single-link source inventory");found.append(p.relative_to(root).as_posix())
  else:need(p.is_dir(),"only files and directories in source inventory")
 need(sorted(found)==sorted(expected),"closed entire110 source membership")
 return sorted(found)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized materialization")
 raw=sys.stdin.buffer.read(1048577);need(pin(raw)==PACKET_PIN,"entire frozen packet below original one MiB bound")
 packet=parse(raw);R=Reader();files,proof=derive(R.read,packet)
 original_root=Path(FROZEN["source_index"]["path"]).parent/"candidate"
 original_members=[str(Path(r["path"]).relative_to(original_root))for r in proof["whole_input_rows"]if str(r["path"]).startswith(str(original_root)+"/")]
 need(len(original_members)==110,"all115 inputs contain exact110 original members")
 original_inventory=closed_tree(original_root,original_members)
 parent=ordinary(FROZEN["parent"]);target=ordinary(FROZEN["output"]);staging=ordinary(FROZEN["staging"])
 need(parent.is_dir()and target.parent==staging.parent==parent and not os.path.lexists(target)and not os.path.lexists(staging),"two fresh fixed names under original parent")
 need(set(files)==set(EXPECTED_OUTPUTS)and all(pin(b)==EXPECTED_OUTPUTS[n]for n,b in files.items()),"complete frozen output population and exact bytes before creation")
 staging.mkdir(mode=0o700);fsync_dir(parent)
 try:
  for n,b in sorted(files.items()):write(staging,n,b)
  R.finish()
  need(closed_tree(original_root,original_members)==original_inventory,"unchanged complete original source directory")
  need({p.relative_to(staging).as_posix()for p in staging.rglob("*")if p.is_file()}==set(files),"complete exact staging membership")
  for n,b in sorted(files.items()):need((staging/n).read_bytes()==b,"whole prepublication candidate readback")
  report=dict(proof,materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456),runtime_input_readback=R.records,all_outputs_whole_readback=True,output_rows={n:dict(path=str(target/n),**pin(b))for n,b in sorted(files.items())})
  rr=encoded(report);write(staging,"REPORT.json",rr);write(staging,"REQUEST.original.json",raw)
  handoff=encoded(dict(schema="r54.copy112-autograd.complete110-materialization-handoff.v1",status=proof["status"],report=dict(path=str(target/"REPORT.json"),**pin(rr)),source_index=proof["source_index"],continuation=proof["unbound_continuation"],ready_for_SOURCE_execution=False,full_SOURCE_admission=None,full3043_qualification=None))
  write(staging,"HANDOFF.json",handoff)
  closed_tree(staging,set(files)|{"REPORT.json","REQUEST.original.json","HANDOFF.json"})
  for directory in sorted((p for p in staging.rglob("*")if p.is_dir()),key=lambda p:len(p.parts),reverse=True):fsync_dir(directory)
  fsync_dir(staging);publish(staging,target);signal.alarm(0)
  print(json.dumps(dict(status=proof["status"],report=dict(path=str(target/"REPORT.json"),**pin(rr)),handoff=dict(path=str(target/"HANDOFF.json"),**pin(handoff)),source_members=110,changed_members=6,full_SOURCE_admission=None),sort_keys=True),flush=True)
 except BaseException as error:
  signal.alarm(0)
  if staging.is_dir()and not os.path.lexists(staging/"FAILURE.json"):
   try:write(staging,"FAILURE.json",encoded(dict(status="FAIL_NOT_PUBLISHED",error_type=type(error).__name__,error=str(error),original_inputs_untouched=True,staging_retained=True)));fsync_dir(staging)
   except BaseException:pass
  raise

FROZEN=json.loads('{"after_counts":{"blocks":44423,"functions":4470,"instructions":211711},"after_external_calls":26562,"after_member_bytes":33055599,"before_member_bytes":32997704,"builder":{"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"},"changed_members":["source82/tools/current_runtime/source/manifest.json","source82/tools/current_runtime/source/runtime.hepta","source82/tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta","source82/tools/current_runtime/source/units/alpha_view_partition_r40_v1.hepta","source82/tools/current_runtime/source/units/normalization_cast_high_r46_v1.hepta","source82/tools/current_runtime/source/units/scan3920v1_28.hepta"],"counts":{"blocks":44363,"external_calls":26479,"functions":4470,"instructions":211338,"unit_count":64},"index_keys":["actual_native","blocks","canonical_client14","client14","composition","external_calls","full_SOURCE_admission","functions","instructions","limits","original_index","parent_index","qualification","schema","source82","unit_count"],"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"member_map":{"bytes":91018,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/MEMBER_PATH_MAP.json","sha256":"ed3a890b180ccb69c707498372d9982a890e239b27bc41d489c80072ee444842"},"origin_index":{"bytes":41275,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/ORIGIN_SOURCE_INDEX.json","sha256":"cc960070affbc42875d65d3751eb0b2ddfd9183e4fcf36d765b412aa05a8d044"},"output":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-source110-v1","parent":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1","parent_materialization":{"bytes":452678,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/REPORT.json","sha256":"473f087203b867da2227223e559cabf98de6ec1b323331546c16a91691872425"},"parent_source_relation":{"bytes":161284,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/COMPLETE110_SOURCE_RELATION.json","sha256":"f5b8a08ae6550866602f1b058ceb7c8447be5a12809a4b405ba5d2ee53938304"},"patch":{"bytes":503568,"sha256":"c6ed583a153facb0ad09a68b15c1f3266bebaf703b7e962d533f1dca4181e1cc"},"prepared_relation":{"bytes":118132,"sha256":"0911dea4732395783602cbf524183acb49acc1284ebd21cf0d8efc7f0e364f26"},"schema":"r54.copy112-autograd.complete110-materialization-request.v1","source_file_edit_counts":{"source82/tools/current_runtime/source/runtime.hepta":7,"source82/tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta":2,"source82/tools/current_runtime/source/units/alpha_view_partition_r40_v1.hepta":1,"source82/tools/current_runtime/source/units/normalization_cast_high_r46_v1.hepta":3,"source82/tools/current_runtime/source/units/scan3920v1_28.hepta":2},"source_index":{"bytes":41254,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/SOURCE_INDEX.json","sha256":"f7ecf1f932293354c7e696b9d2376f19e3755b8dac9ef84bd9dd467f8c79540e"},"staging":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-source110-v1.staging"}')
PACKET_PIN={'bytes': 667603, 'sha256': '5d66aee985bdb93474214c3100ab57b010bc240c3a626490852cbdbaa46a84b8'}
EXPECTED_OUTPUTS=json.loads('{"COLD_CONTINUATION.unbound.json":{"bytes":2555,"sha256":"89bf2e2adeefc8d27fe7b06eb2aefc2771e3908d82affd8779000834ac7bc67a"},"COMPLETE110_SOURCE_RELATION.json":{"bytes":169443,"sha256":"db2cc7fa1db372491b7b79ada733851823ee063d4a9c132066a5fcb277fbfeda"},"COMPOSITION_INDEX.json":{"bytes":20717,"sha256":"5810fb0569099a1f4c6aa9c0445ded306243ef478048d3ea98661ad27adda534"},"MEMBER_PATH_MAP.json":{"bytes":89535,"sha256":"75e9d3738aaaf04973b4565328fe79bcca84140e7c82b5a2653d9cf9c93ad058"},"MEMBER_PATH_MAP_WHOLE_METADATA_INVERSE.json":{"bytes":386890,"sha256":"212bc86016477c213c64f492efcc90651dd2689cf01541d9b82002df06c0e306"},"ORIGINAL_PREPARED110_RELATION.json":{"bytes":118132,"sha256":"0911dea4732395783602cbf524183acb49acc1284ebd21cf0d8efc7f0e364f26"},"ORIGIN_SOURCE_INDEX.json":{"bytes":41781,"sha256":"d74f968ab8f60503c0fe1713af059233684bf610e9c899f0f142d954ca548be1"},"ORIGIN_SOURCE_INDEX_WHOLE_METADATA_INVERSE.json":{"bytes":150645,"sha256":"1e6e778bcc2566986b29bc9cc2429ddfc0a648ffb310e19363118b3c22d39a8f"},"PATCH_WITH_WHOLE_INVERSES.json":{"bytes":503568,"sha256":"c6ed583a153facb0ad09a68b15c1f3266bebaf703b7e962d533f1dca4181e1cc"},"SOURCE_INDEX.json":{"bytes":41792,"sha256":"6bac3c1eaab911c690550805a45702822568c954795c2b73c5764d978505c3ad"},"SOURCE_INDEX_WHOLE_METADATA_INVERSE.json":{"bytes":150625,"sha256":"c3de972123d11faf402679e32fe017b135f0c03ebeabf7ca920470e118a5144a"},"candidate/canonical-client14/heptatorch/__init__.py":{"bytes":2952,"sha256":"e824b971ff78f0b01c7e29bacb84bb0ec38a6095ed8860c735c7d62483920c1f"},"candidate/canonical-client14/heptatorch/_functional.py":{"bytes":23437,"sha256":"331ccf506a09d19de689efecf0ea6e2556d8b6eb99e205050aadf2ec6f5094d0"},"candidate/canonical-client14/heptatorch/_functional_binary.py":{"bytes":4969,"sha256":"9ebe2511bca9edc22bfbed70279145ca39aa1074e8210a78736d3a33d3678833"},"candidate/canonical-client14/heptatorch/_functional_complex.py":{"bytes":268,"sha256":"141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"},"candidate/canonical-client14/heptatorch/_functional_ops.py":{"bytes":2387,"sha256":"a7f2b80d6fb6c6ac255b4e3d84eb2de563cc0f0a2885ce369840ae387a60610e"},"candidate/canonical-client14/heptatorch/_functional_partition.py":{"bytes":6616,"sha256":"52b75ba0fb26db5b5ec713302f127e5e2fa83d4fa9f76b236385f3e9b4c3df53"},"candidate/canonical-client14/heptatorch/_functional_selection.py":{"bytes":733,"sha256":"726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"},"candidate/canonical-client14/heptatorch/_grad_mode.py":{"bytes":3980,"sha256":"a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"},"candidate/canonical-client14/heptatorch/_hooks.py":{"bytes":1834,"sha256":"65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"},"candidate/canonical-client14/heptatorch/_native.py":{"bytes":18554,"sha256":"9e66ae789fc3ced02db2df440791722b34cd6b8b1019d48de8e9f10cb866a1fe"},"candidate/canonical-client14/heptatorch/_rankn.py":{"bytes":6595,"sha256":"e816ec5bc547e2cf0fc4e145c6d2c27f8e8c353fa06848945394f956e5ef7630"},"candidate/canonical-client14/heptatorch/_tensor.py":{"bytes":144288,"sha256":"c7644a29ee40a6c1fff9fbc4bfb51629f898cfb1b5534ac6c4989169f14b8a9a"},"candidate/canonical-client14/heptatorch/nn.py":{"bytes":63936,"sha256":"d1b4f455ab4353ddbcaf395eb0c61ab7ccd37759b520544e52f9ecbe8f4d8c47"},"candidate/canonical-client14/heptatorch/optim.py":{"bytes":40904,"sha256":"9a2dcc67e973fbf9e4da252f8ba987931b68f0c7a98f350aaa796b9b379f18ca"},"candidate/client14/heptatorch/__init__.py":{"bytes":3133,"sha256":"c6ce783c5682a95c8242123d61b943da3fd5523e564659b5808995088ba1dbb6"},"candidate/client14/heptatorch/_functional.py":{"bytes":57526,"sha256":"b83dd0fcb255823fda965a8c9a579928b2b9cb0dfb30e42371944c89fcc8024e"},"candidate/client14/heptatorch/_functional_binary.py":{"bytes":7180,"sha256":"4305fa3d933ccbde247557fc9891ecf5effdda21144f94c3b33068d86b8053ed"},"candidate/client14/heptatorch/_functional_complex.py":{"bytes":268,"sha256":"141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"},"candidate/client14/heptatorch/_functional_ops.py":{"bytes":2411,"sha256":"4da20906dc5e7319d63844799efb47ac5c00e677bb90b24c4637e61f484787c1"},"candidate/client14/heptatorch/_functional_partition.py":{"bytes":9086,"sha256":"82dd31e3dc809bdf850c2fa2c068d69524dea30de64918298892dea4faf1f688"},"candidate/client14/heptatorch/_functional_selection.py":{"bytes":733,"sha256":"726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"},"candidate/client14/heptatorch/_grad_mode.py":{"bytes":3980,"sha256":"a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"},"candidate/client14/heptatorch/_hooks.py":{"bytes":1834,"sha256":"65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"},"candidate/client14/heptatorch/_native.py":{"bytes":18709,"sha256":"4dec04918159b07a2cb0c4e75932ce176c7db3e023d751be793c7a5d9afbd026"},"candidate/client14/heptatorch/_rankn.py":{"bytes":6812,"sha256":"8c343dfda138ce854f0c27d1a6605e54db4eaffaa24076aecee0d716363d1919"},"candidate/client14/heptatorch/_tensor.py":{"bytes":199374,"sha256":"05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd"},"candidate/client14/heptatorch/nn.py":{"bytes":90407,"sha256":"6a285a974788b705847b8ef38465a5194a38e4195b3d07617ee69f9f337a4777"},"candidate/client14/heptatorch/optim.py":{"bytes":40904,"sha256":"9a2dcc67e973fbf9e4da252f8ba987931b68f0c7a98f350aaa796b9b379f18ca"},"candidate/source82/CLIENT_INPUTS.json":{"bytes":1649,"sha256":"e9bf5ed0b194d750fa9114e96cc3cf22e51e22aa77c1d59d788f4cf17b19c777"},"candidate/source82/client/heptatorch/__init__.py":{"bytes":2299,"sha256":"2ebe02d082e2f1d76424b258a44df6da2c0344d7af2f3e5e5b8f0aa200c51dd8"},"candidate/source82/client/heptatorch/_functional.py":{"bytes":23714,"sha256":"45d07233f7707ecef4d3a27b78ad33ef84126ea5026c0f4bd59c4ad462211708"},"candidate/source82/client/heptatorch/_functional_binary.py":{"bytes":7133,"sha256":"794827aa111fa932f48210f18fb82828744ff52bfbee166db720e64ce52136ff"},"candidate/source82/client/heptatorch/_functional_complex.py":{"bytes":268,"sha256":"141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"},"candidate/source82/client/heptatorch/_functional_ops.py":{"bytes":2265,"sha256":"fef6bbed2d2817d3fe29ce49a82a3bc33b4c364055e0dd6787e2bb3eb88728ea"},"candidate/source82/client/heptatorch/_functional_selection.py":{"bytes":733,"sha256":"726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"},"candidate/source82/client/heptatorch/_grad_mode.py":{"bytes":3980,"sha256":"a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"},"candidate/source82/client/heptatorch/_hooks.py":{"bytes":1834,"sha256":"65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"},"candidate/source82/client/heptatorch/_native.py":{"bytes":18703,"sha256":"ce15c2ea99a847073e6b3d9cc8e65c1daee95043403c83298591c3149ea00b2b"},"candidate/source82/client/heptatorch/_rankn.py":{"bytes":6554,"sha256":"4de2c21e65e7da1b2250c93378e7f784a6f8419cf447d48e17e8e6f2865ff158"},"candidate/source82/client/heptatorch/_tensor.py":{"bytes":89189,"sha256":"96f66d1da824872739d1c97bfc14fc50d773f13db5814aac34792841c664414a"},"candidate/source82/client/heptatorch/nn.py":{"bytes":63936,"sha256":"d1b4f455ab4353ddbcaf395eb0c61ab7ccd37759b520544e52f9ecbe8f4d8c47"},"candidate/source82/client/heptatorch/optim.py":{"bytes":12637,"sha256":"d8106781f0ebe5d71d7d271242d57ab7f9c9575be12468060e9461d02e03803f"},"candidate/source82/tools/current_runtime/build.py":{"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"},"candidate/source82/tools/current_runtime/source/manifest.json":{"bytes":12266,"sha256":"64d485fec95c9d61f36be38d24073dd0cc94bdf767d63aa7d7a01f0627b7a799"},"candidate/source82/tools/current_runtime/source/runtime.hepta":{"bytes":15741307,"sha256":"6116aff2d2919d4f368c875bf7bc49674180b0f3f283dd2e9e3ac744c2032b60"},"candidate/source82/tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta":{"bytes":465126,"sha256":"8769c7961f9f9ba78199159447c7d28a770b477490a1f2c6afda80b41e0a10b9"},"candidate/source82/tools/current_runtime/source/units/alpha_view_partition_r40_v1.hepta":{"bytes":160539,"sha256":"b2f994790c66874ae426294114b81b747310cdd7e58a56c8c605e2d63e311c01"},"candidate/source82/tools/current_runtime/source/units/alpha_view_partition_r40_v1_extra_1.hepta":{"bytes":39732,"sha256":"6b8db0fa227e05c5632ab77d89391157ee1c70b06aca847a45425138cb3fe70e"},"candidate/source82/tools/current_runtime/source/units/complex_ad_high_r46_v1.hepta":{"bytes":27960,"sha256":"1add854d24100f1d933670050d8c5512d50173b1c1b36cc707fc49e7762caacc"},"candidate/source82/tools/current_runtime/source/units/complex_ad_low_r46_v1.hepta":{"bytes":34177,"sha256":"31eeeb123523929bbd852d8a3ce739d3452c5b3b2473d0d94df6826bbfffa70e"},"candidate/source82/tools/current_runtime/source/units/complex_sum_r46_v1.hepta":{"bytes":14713,"sha256":"9f3d3c22fabaf201124aab92ee60f9033de422c005a5da52670dec642379370a"},"candidate/source82/tools/current_runtime/source/units/f32_f64_fill_joint_partition_r40_v1.hepta":{"bytes":124211,"sha256":"b5603812bdc412ed37266bda59bd419f44e9f078d17f150cc3242793f81b930b"},"candidate/source82/tools/current_runtime/source/units/f32_f64_fill_joint_partition_r40_v1_extra_1.hepta":{"bytes":587509,"sha256":"fa09b65d5ac9c437adef6d230e98b8141b518a558effa6342dc50cf058b80afa"},"candidate/source82/tools/current_runtime/source/units/f64_bcast_union_r38_v1.hepta":{"bytes":601145,"sha256":"f72030e3a4353245b393241e9998b23c7fda2c359d56082cd7d06fed12dba8e3"},"candidate/source82/tools/current_runtime/source/units/f64_normalization_kernel_r46_v1.hepta":{"bytes":54835,"sha256":"663b81a1ec932036ad3c4bb320299cbe7503361ebe5f2ea33c6e899365ea35b0"},"candidate/source82/tools/current_runtime/source/units/f64_normalization_low_r46_v1.hepta":{"bytes":205764,"sha256":"87c1ba63af0be471e29d0202338ccfee1d88393c8f87be44c91598c58398cc16"},"candidate/source82/tools/current_runtime/source/units/f64_normalization_math_r46_v1.hepta":{"bytes":12216,"sha256":"846d0343be2686375fe3747e554043cf0b43f4e6532c737dcd35683ed723542e"},"candidate/source82/tools/current_runtime/source/units/f64_view_dag_low_v1.hepta":{"bytes":47555,"sha256":"4aa275233a32d4a07c9974b394e1a81a88ae8aed26ce300881fdc90e58e2e7a1"},"candidate/source82/tools/current_runtime/source/units/hardsigmoid_inplace_f64_low_r46_v1.hepta":{"bytes":26152,"sha256":"886845fbcca1df66fa5757f078167cc00139c01904bf9c12e8fee2937a61baed"},"candidate/source82/tools/current_runtime/source/units/hardsigmoid_inplace_history_low_r46_v1.hepta":{"bytes":5969,"sha256":"06369a053b324288ba0f1ac63180f8a782f775dc4f5191799c84deff9f07da24"},"candidate/source82/tools/current_runtime/source/units/hardsigmoid_inplace_r46_v1.hepta":{"bytes":87141,"sha256":"f47acc51befd194ee810eb56628147d9fcac7c536225560463bdcb2e447c6607"},"candidate/source82/tools/current_runtime/source/units/hardswish_inplace_math_r46_v1.hepta":{"bytes":4652,"sha256":"34ac132d494dfc884f651d72e6b903fe56a9d85879a1118c383f1f359f094fbd"},"candidate/source82/tools/current_runtime/source/units/hardswish_inplace_r46_v1.hepta":{"bytes":17865,"sha256":"c944f812ee9a0bdeff201dd5f35e7142f5092aa8fede3031285480eb52810bef"},"candidate/source82/tools/current_runtime/source/units/integration3941_partition_r40_v1.hepta":{"bytes":273926,"sha256":"b259cacd8a8ec295bea8db1f749b60741b66bd370324416644128a86b011de88"},"candidate/source82/tools/current_runtime/source/units/layernorm_contract_low_r46_v1.hepta":{"bytes":51513,"sha256":"698361263668277a76947d6447ba5494b2697c0553fcbd1a13dfc816e53cd254"},"candidate/source82/tools/current_runtime/source/units/layernorm_incoming_low_r46_v1.hepta":{"bytes":2795,"sha256":"52d0d67fceb665d3902584cf6a081e8053044adda7e5b877058a53c33f54fd6d"},"candidate/source82/tools/current_runtime/source/units/layernorm_interface_r46_v1.hepta":{"bytes":199599,"sha256":"0e1e9309c13f28a52372d17dbdafbf38b50f36c2ed091ea7d87b03303419e45d"},"candidate/source82/tools/current_runtime/source/units/layernorm_math_r46_v1.hepta":{"bytes":69788,"sha256":"9b380991ec003cd5f7e644c204e8ea209b3b518dd318b1462ddffbd71a58173d"},"candidate/source82/tools/current_runtime/source/units/normalization_activation_bridge_r46_v1.hepta":{"bytes":1202,"sha256":"e1f150acf86b63277d7dac24811650015f83c0827e3f5286a18c80b5bd8b0ec5"},"candidate/source82/tools/current_runtime/source/units/normalization_activation_interop_high_r46_v1.hepta":{"bytes":30270,"sha256":"160745b2ab87e45be0fd9b0cdf6bfcc8ab0979b1250f28f241f82b86d085183b"},"candidate/source82/tools/current_runtime/source/units/normalization_activation_interop_low_r46_v1.hepta":{"bytes":126978,"sha256":"26dd9215b5bbe6cbf9f259bf740b3e0e572102190c80059dcec87c09279e8d4e"},"candidate/source82/tools/current_runtime/source/units/normalization_cast_forward_r46_v1.hepta":{"bytes":48854,"sha256":"ac7701785de89496c33277f4009030fd114e26ae4be13a14d1c01f116b49c4bd"},"candidate/source82/tools/current_runtime/source/units/normalization_cast_high_r46_v1.hepta":{"bytes":122010,"sha256":"56d11fad4811d085d2f42144a2c2dfd215d757c83d764cbb5ae60319f19a008e"},"candidate/source82/tools/current_runtime/source/units/normalization_cast_low_r46_v1.hepta":{"bytes":64964,"sha256":"41b3eff95120cc1d84305ce4f686faf7f90d20a92b88961659254ffbe9c8216a"},"candidate/source82/tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta":{"bytes":141926,"sha256":"149cb42796ad248f1598f4e23a9a482cc67f008444d1f1b2def4d306c557b4b9"},"candidate/source82/tools/current_runtime/source/units/owners.hepta":{"bytes":20509,"sha256":"7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806"},"candidate/source82/tools/current_runtime/source/units/rankn_mul_pair_r41_v1.hepta":{"bytes":136037,"sha256":"92c47c29350de3b5d2203b446da21bdcca2c97df0fe328155f319c0a5931c4b9"},"candidate/source82/tools/current_runtime/source/units/resize_inplace_storage_v1.hepta":{"bytes":61146,"sha256":"79a3f81cb13f5bb17c0a76ce8ca7a86518ccff7024a542123837bbbce66600aa"},"candidate/source82/tools/current_runtime/source/units/rng03.hepta":{"bytes":23515,"sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_00.hepta":{"bytes":406806,"sha256":"e94ce03faddce1f71d4cbca379b7cf223f105f99256b7a482639d469f9633a5b"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_01.hepta":{"bytes":522610,"sha256":"ddc17f4b9b310add92fb826d1ff25c92af98bfe06a24c129056fd9e6b140fe76"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_02.hepta":{"bytes":492803,"sha256":"753326e259cb20d111c0a86e8f1d9550640a112cc3d56e275906aae120b79575"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_03.hepta":{"bytes":487715,"sha256":"a0da51554a1bd41f143f9aa33f5bdff719b9fe4974ae91096140a3dbbadcafeb"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_04.hepta":{"bytes":525098,"sha256":"1452825773c64a92c878f4de6506daa77feefa95d91747b3c41cf078a61bd8ce"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_05.hepta":{"bytes":531881,"sha256":"588d3fe4ed21a40e741afe268c2405ac552204119ad34454a99ca01883d386c5"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_06.hepta":{"bytes":281076,"sha256":"c8acb634a381b4138cd80551d3d2042b912639535bfb64f0e3c0c00c7e3c3323"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_07.hepta":{"bytes":292521,"sha256":"9f3dceb2806e27ba674c09ca9994ff5f4d854ebba944009dfe7b2574a5b5e201"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_08.hepta":{"bytes":487334,"sha256":"fd1e1f0e0b64f1ae2da02a63dd077a6f3600e4b841aba3cd67cceb50d1debcd8"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_09.hepta":{"bytes":399333,"sha256":"58f7491f1b7bf5fa299b58feb0ce631f34bbb5bc24d0ccf063d9cc94b0fd13f5"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_10.hepta":{"bytes":66751,"sha256":"8394d4310cdd1045191bef9495ded4032a9e12c268f38021677ce96770d18e2a"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_11.hepta":{"bytes":449075,"sha256":"e21de96bfe514d2b138bd57ad10ec8e010950d473df36f871e8e3b007b8bbedc"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_12.hepta":{"bytes":527641,"sha256":"0e17b8bf33b399dfd6f6f6b747aaaba87c8c971d9cc570756fd84821bb116536"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_13.hepta":{"bytes":283620,"sha256":"0eac73baa127553e0788407bf1eb0bf8f471a7aa269679e58dcd3126fa88d8a2"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_14.hepta":{"bytes":303285,"sha256":"37ccca7890a720083350055f8c36e76ba5abf9de0e974e79befa7bdaba907049"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_15.hepta":{"bytes":473393,"sha256":"d9206e7e423abc00353ff0f6dde53fb656f12f437337f38f40d7e9173e761a4a"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_16.hepta":{"bytes":330945,"sha256":"09c06d186deb296ca3a4b441ad5d936ffc36035eafeac5f65bad0041c88c3867"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_17.hepta":{"bytes":366126,"sha256":"cdb69a03f74e40ffd45fc1af241cd955f58b6278bd804d78826f4da090238551"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_18.hepta":{"bytes":565493,"sha256":"01697084d9212bcaf8b07d1281d01f69e04813009c45c9eb6d91c92b4247b265"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_19.hepta":{"bytes":396912,"sha256":"df10ff26de0bf955776f5d0e83a2753a2bff82a625167b3581bda5e7c07d86fe"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_20.hepta":{"bytes":482001,"sha256":"01e754a0f5763ecf2273152d29c90339a9ffb5a5fc09471723208646675dff90"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_21.hepta":{"bytes":421999,"sha256":"9ef669b147302f61b54a3744b290acc7844c5a1996bdf9d913eaed985aeb6134"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_22.hepta":{"bytes":265953,"sha256":"511e4b899c4a19d95c29d90f1106e3db54b9da1c20e5713934a39a57f2549f29"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_23.hepta":{"bytes":262248,"sha256":"f51095e81fd44aad5569759dd4c40227c13b401a4f44af72f4fea11959c1ac96"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_24.hepta":{"bytes":116137,"sha256":"9cbe361ccd0d97f9f6d62135c6cb34546b06640db811b48b42d26e508f70f3c2"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_25.hepta":{"bytes":472261,"sha256":"0fb03f0c43c266fa5272f10c92c88cb892309c33356ae2f3456125d22a842977"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_26.hepta":{"bytes":448140,"sha256":"e3fc27bbb787373822503e5cadad19918e72f2045344859ccef197769a5f573c"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_27.hepta":{"bytes":702919,"sha256":"064773d97a2415f0600df6c39980b082f0fa59bae531db2c1a415dd0a7ce1781"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_28.hepta":{"bytes":522554,"sha256":"8cfe1234554f0380f93b4176c252d6766f7092e494d292ba009f5aa8ee5d98ed"},"candidate/source82/tools/current_runtime/source/units/silu_inplace_f32_forward_v1.hepta":{"bytes":502640,"sha256":"25bfa85ce09eb43bc09e4e06d6ee9985790e38c9b5d409460b86fbdcd255e65b"},"candidate/source82/tools/stack_budget/inspect_stack.py":{"bytes":4962,"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"}}')
if __name__=="__main__":main()
