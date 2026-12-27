"""Produce an isolated one-predicate F64 view-root source candidate and exact inverse."""
import hashlib,json,lzma,os,re,stat,struct,sys,traceback,types,zlib
from pathlib import Path
raw_stdin=sys.stdin.buffer.read()
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError("duplicate JSON key "+k)
  d[k]=v
 return d
q=json.loads(raw_stdin,object_pairs_hook=unique)
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
inputs={};written={}
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def purepin(b):return dict(bytes=len(b),sha256=sha(b))
def jb(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 path=Path(p["path"]);need(path.is_absolute()and not path.is_symlink(),"absolute regular input")
 with path.open("rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode),"regular input")
  b=f.read();t=os.fstat(f.fileno())
 need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns),"input changed during read")
 need(len(b)==p["bytes"]and sha(b)==p["sha256"],"whole input pin "+str(path))
 need(str(path)not in inputs or inputs[str(path)]==p,"conflicting input identity")
 inputs[str(path)]=dict(p)
 return b
def put(name,value):
 b=value if isinstance(value,bytes)else jb(value);p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"output readback "+str(p))
 result=dict(path=str(p),**purepin(b));written[name]=result
 return result
def obj(p):return json.loads(read(p),object_pairs_hook=unique)
def module(p,name):
 m=types.ModuleType(name);m.__file__=p["path"];exec(compile(read(p),p["path"],"exec"),m.__dict__);return m
def unpack_xz(p,decoded):
 packed=read(p);d=lzma.LZMADecompressor();raw=d.decompress(packed,max_length=decoded["bytes"]+1)
 need(d.eof and not d.unused_data,"exact single xz stream")
 need(purepin(raw)==decoded,"decoded Owner identity")
 return raw
def pinmap(raws):return {k:purepin(v)for k,v in sorted(raws.items())}
def fields_from_words(words):return {str(i*8):int(v)for i,v in enumerate(words)}
def field_predicate(node,d,p):
 f=lambda o:d[str(o)];g=lambda o:p[str(o)]
 common=(f(0)<=4 and f(40)==44 and f(32)==1 and f(48)==int(p["node"])and f(56)==0
  and f(72)==1 and f(80)==0 and f(640)==int(p["node"])and f(216)==g(216)
  and f(224)==g(224)and f(576)==g(576))
 old=f(64)==int(p["node"]);new=old or(f(576)==4 and f(64)==node)
 return dict(common_other_fields=common,old_root=old,new_root=new,
  old_fields=common and old,new_fields=common and new,
  node=node,parent=int(p["node"]),root=f(64),dtype=f(576),flags664=f(664))
try:
 put("REQUEST.raw.json",raw_stdin);read(q["controller"])
 I=obj(q["parent_index"]);need(I["status"]==q["parent_status"],"fixed parent status")
 need(len(I["source82"])==82 and len(I["canonical_client14"])==len(I["client14"])==14,"full 82 plus two14 membership")
 before={k:read(v)for k,v in I["source82"].items()}
 clients={side:{k:read(v)for k,v in I[key].items()}for side,key in(("canonical","canonical_client14"),("matching","client14"))}
 M=module(I["source82"]["tools/current_runtime/build.py"],"fixed_original_builder")
 need(M.sha(read(I["source82"]["tools/current_runtime/build.py"]))==q["builder_sha256"],"original builder")
 need(I["limits"]==M.LIMITS==q["limits"],"all fourteen original limits")
 T=module(q["transform"],"fixed_one_function_transform");V=module(q["verifier"],"independent_predicate_verifier")
 runtime_key="tools/current_runtime/source/runtime.hepta";manifest_key="tools/current_runtime/source/manifest.json"
 owner_key="tools/current_runtime/source/units/normalization_cast_low_r46_v1.hepta"
 manifest=json.loads(before[manifest_key],object_pairs_hook=unique)
 old_root=Path(I["source82"][runtime_key]["path"]).parent
 def bind_for(values,root):
  def bind(path,expected):
   rel="tools/current_runtime/source/"+path.relative_to(root).as_posix()
   b=values[rel];need(sha(b)==expected,"builder bind "+rel);return b
  return bind
 _,oldunits,oldsummary=M.check_sources(manifest,old_root,bind_for(before,old_root))
 oldparsed=M.parse_source(before[runtime_key])
 counts={k:oldparsed[k]for k in("functions","blocks","instructions")}
 need(counts==q["parent_counts"],"complete parent runtime counts")
 need(len(oldunits)==I["unit_count"]==64,"original sixty-four units")
 def external(units):
  return sum(sum(t.decode()not in parsed["definitions"]for t in M.CALL.findall(body))
   for entry,raw,parsed in units for body in parsed["definitions"].values())
 need(external(oldunits)==I["external_calls"]==q["external_calls"],"complete original external-call count")
 name=T.NAME;oldfn=oldparsed["definitions"][name];newfn=T.apply(oldfn)
 need(T.inverse(newfn)==oldfn and T.apply(T.inverse(newfn))==newfn,"whole function forward and inverse")
 proof=V.verify(oldfn,newfn,oldparsed["signatures"])
 negative={}
 for label,bad in {
  "wrong_dtype_discriminator":newfn.replace(b"compare.eq(fdtype,ffour)",b"compare.eq(fdtype,fz)",1),
  "remove_legacy_parent_domain":newfn.replace(b"bool.or(froot_parent,froot_f64_self)",b"bool.and(froot_parent,froot_f64_self)",1),
  "accept_unrelated_root":newfn.replace(b"compare.eq(froot,fn)",b"compare.ne(froot,fn)",1)
 }.items():
  try:V.verify(oldfn,bad,oldparsed["signatures"])
  except(AssertionError,ValueError,KeyError)as e:negative[label]=dict(rejected=True,error_type=type(e).__name__,error=str(e),candidate=purepin(bad))
  else:raise AssertionError("negative verifier control accepted: "+label)
 need(len(negative)==3,"all negative controls executed")
 contract_facts={}
 for fn,p in q["contracts"].items():
  b=read(p);need(oldparsed["definitions"][fn]==b,"current whole dependency preimage "+fn)
  contract_facts[fn]=p
 ctor=read(q["contracts"]["f64stridedview_construct_v1"])
 need(b'  pv5:u64 = const() {"value":64}\n  pv6:u64 = int.add.wrap(pv4,pv5)\n  pv7:u64 = call(fs,pv6,fo) {"function":"putw"}\n'in ctor,"actual F64 constructor writes self root")
 identity=read(q["contracts"]["f64ad_view_root_identity_r43_v1"])
 need(b"  self_root:bool = compare.eq(root,node)\n  branch self_root yes() view_root("in identity,"existing F64 self-root validation")
 need(b"  matches_root:bool = compare.eq(view_root,view_declared_root)\n"in identity,"existing retained-parent root validation preserved")
 raw_owners=obj(q["raw_owner_proof"]);need(len(raw_owners)==4,"four original F64 before/after owners")
 owner_facts=[]
 for a in raw_owners:
  census=obj(a["census"]);raw=unpack_xz(a["packed"],a["decoded"])
  need(a["all_census84_exact_in_raw"]and census["frame"]==a["frame"],"original census/frame identity")
  need(set(a["descriptors"])==set(census["all_live_descriptors84"]),"all original live descriptor membership")
  for node,record in a["descriptors"].items():
   words=[int(v)for v in record["words_u64_decimal"]];need(len(words)==84,"whole descriptor width")
   need(words==census["all_live_descriptors84"][node],"whole census words from exact JSON integers")
   desc=struct.pack("<84Q",*words)
   need(len(desc)==record["descriptor_bytes"]and sha(desc)==record["descriptor_sha256"],"whole descriptor pin")
   need(record["raw_positions"]==[raw.find(desc)]and raw.find(desc)>=0 and raw.find(desc,raw.find(desc)+1)<0,"unique raw descriptor occurrence")
   need(fields_from_words(words)=={k:int(v)for k,v in record["fields"].items()},"field index projection")
  node={199:108,217:460}[a["case_id"]];d={k:int(v)for k,v in a["descriptors"][str(node)]["fields"].items()}
  parent=d["48"];pd={k:int(v)for k,v in a["descriptors"][str(parent)]["fields"].items()};pd["node"]=parent
  result=field_predicate(node,d,pd)
  need(result["common_other_fields"]and not result["old_root"]and result["new_root"]and result["flags664"]==1,"actual F64 failure isolated to original root predicate")
  owner_facts.append(dict(case_id=a["case_id"],label=a["label"],frame=a["frame"],census=a["census"],packed=a["packed"],decoded=a["decoded"],predicate=result,all84_words_verified=True))
 f32rows=obj(q["f32_owner_proof"]);need(len(f32rows)==2,"two original F32 controls")
 f32facts=[]
 for a in f32rows:
  census=obj(a["census"]);raw=unpack_xz(a["packed"],dict(bytes=a["decoded_bytes"],sha256=a["decoded_sha256"]))
  for node,record in a["views"].items():
   words=[int(v)for v in record["words_u64_decimal"]];need(len(words)==84 and words==census["all_live_descriptors84"][node],"original F32 all84 words")
   desc=struct.pack("<84Q",*words);pos=record["raw_position"]
   need(raw[pos:pos+672]==desc and sha(desc)==record["descriptor_sha256"],"F32 complete raw descriptor")
   d=fields_from_words(words);parent=d["48"];pd=fields_from_words(census["all_live_descriptors84"][str(parent)]);pd["node"]=parent
   result=field_predicate(int(node),d,pd)
   need(result["dtype"]==0 and result["old_fields"]and result["new_fields"],"existing F32 admission unchanged")
   f32facts.append(dict(case_id=a["case"]["id"],node=int(node),census=a["census"],packed=a["packed"],predicate=result,all84_words_verified=True))
 original_cases={str(cid):obj(p)for cid,p in q["original_cases"].items()}
 need(set(original_cases)=={"199","217"},"two fixed failure cases")
 for cid,c in original_cases.items():
  need(c["case"]["id"]==int(cid)and c["case"]["source"]=="float64","original case identity")
 original_report=obj(q["original_native_report"])
 need(isinstance(original_report,dict),"full historical native report read")
 after=dict(before);need(before[runtime_key].count(oldfn)==before[owner_key].count(oldfn)==1,"unique runtime and owning-unit function")
 after[runtime_key]=before[runtime_key].replace(oldfn,newfn,1);after[owner_key]=before[owner_key].replace(oldfn,newfn,1)
 new_manifest=json.loads(before[manifest_key],object_pairs_hook=unique)
 need("expected_native_sha256"not in new_manifest and all("expected_object_sha256"not in e for e in new_manifest["units"]),"no historical compiled qualification in candidate manifest")
 new_manifest["runtime"]["sha256"]=sha(after[runtime_key]);new_manifest["runtime"]["instructions"]+=4
 selected=[e for e in new_manifest["units"]if e["name"]=="normalization_cast_low_r46_v1"];need(len(selected)==1,"unique owner")
 selected[0]["sha256"]=sha(after[owner_key]);after[manifest_key]=jb(new_manifest)
 new_root=O/"assembly"/"source82"/"tools/current_runtime/source"
 _,newunits,newsummary=M.check_sources(new_manifest,new_root,bind_for(after,new_root))
 parsed=M.parse_source(after[runtime_key])
 need(parsed["functions"]==counts["functions"]and parsed["blocks"]==counts["blocks"]and parsed["instructions"]==counts["instructions"]+4,"only four pure instructions")
 need(set(oldparsed["definitions"])==set(parsed["definitions"]),"all definitions retained")
 changed_functions=[n for n in oldparsed["definitions"]if oldparsed["definitions"][n]!=parsed["definitions"][n]]
 need(changed_functions==[name],"one complete function changed")
 need(oldparsed["signatures"]==parsed["signatures"]and oldparsed["calls"]==parsed["calls"],"whole runtime ABI/call graph unchanged")
 unit_facts=[]
 for(oent,oraw,op),(nent,nraw,np)in zip(oldunits,newunits):
  need(oent["name"]==nent["name"],"unit order preserved")
  need(op["signatures"]==np["signatures"]and op["imports"]==np["imports"]and op["exports"]==np["exports"]and op["calls"]==np["calls"],"complete owner ABI/import/export/call graph preserved")
  if oent["name"]=="normalization_cast_low_r46_v1":
   need(nraw.replace(newfn,oldfn,1)==oraw,"whole owner inverse")
   need(np["instructions"]==op["instructions"]+4,"owner delta")
  else:need(oraw==nraw,"all other sixty-three units unchanged")
  unit_facts.append(dict(name=nent["name"],before=purepin(oraw),after=purepin(nraw),functions=np["functions"],signatures=len(np["signatures"]),blocks=np["blocks"],instructions=np["instructions"],unchanged=oraw==nraw))
 need(external(newunits)==I["external_calls"]and oldsummary["module_dependencies"]==newsummary["module_dependencies"],"same external call count and complete64 DAG")
 changed=[k for k in before if before[k]!=after[k]]
 need(set(changed)=={runtime_key,owner_key,manifest_key},"exact three source files changed")
 inverse={"schema":"r47.f64-strided-self-root.complete82-client28-inverse.v1","parent_index":q["parent_index"],"before82":pinmap(before),"after82":pinmap(after),"canonical14":pinmap(clients["canonical"]),"matching14":pinmap(clients["matching"]),"changed":{k:{"before":before[k].decode(),"after":after[k].decode(),"before_pin":purepin(before[k]),"after_pin":purepin(after[k])}for k in changed},"unchanged_source_files":[k for k in sorted(before)if k not in changed],"clients_unchanged":True}
 forward=dict(before);backward=dict(after)
 for k,e in inverse["changed"].items():
  ob=e["before"].encode();ab=e["after"].encode()
  need(forward[k]==ob and backward[k]==ab and purepin(ob)==e["before_pin"]and purepin(ab)==e["after_pin"],"whole inverse exact inputs")
  forward[k]=ab;backward[k]=ob
 need(forward==after and backward==before,"full82 forward and reverse")
 invraw=jb(inverse);packed=zlib.compress(invraw,9)
 dec=zlib.decompressobj();restored=dec.decompress(packed)+dec.flush();need(dec.eof and not dec.unused_data and restored==invraw,"whole compressed inverse round trip")
 invpin=put("COMPLETE_SOURCE82_CLIENT28_FORWARD_INVERSE.json.zlib",packed)
 functionpins={"before":put("functions/before/"+name+".hepta",oldfn),"after":put("functions/after/"+name+".hepta",newfn)}
 sourcepins={k:put("assembly/source82/"+k,v)for k,v in sorted(after.items())}
 clientpins={side:{k:put("assembly/"+("canonical-client14"if side=="canonical"else"client14")+"/"+k,v)for k,v in sorted(rows.items())}for side,rows in clients.items()}
 new_index=dict(I);new_index.update(schema="r47.f64-strided-self-root.source-index.v1",status="PASS_STATIC_SOURCE_CANDIDATE_NATIVE_NOT_RUN",parent_index=q["parent_index"],source82=sourcepins,canonical_client14=clientpins["canonical"],client14=clientpins["matching"],instructions=parsed["instructions"],actual_cold=None,actual_native=None,actual_source=None)
 ip=put("STATIC_SOURCE_INDEX.json",new_index)
 proof.update(negative_controls=negative,actual_f64_field_predicates=owner_facts,actual_f32_controls=f32facts,complete_constructor_and_identity_contracts=contract_facts,original_failure_cases=q["original_cases"],original_native_report=q["original_native_report"])
 pp=put("INDEPENDENT_STATIC_PROOF.json",proof)
 for p in list(inputs.values()):read(p)
 report={"schema":"r47.f64-strided-self-root.static-report.v1","status":"PASS_STATIC_SOURCE_ONLY","parent_index":q["parent_index"],"index":ip,"controller":q["controller"],"transform":q["transform"],"verifier":q["verifier"],"functions":functionpins,"changed_functions":changed_functions,"changed_source_files":changed,"counts_before":counts,"counts_after":{k:parsed[k]for k in("functions","blocks","instructions")},"external_calls_before":I["external_calls"],"external_calls_after":external(newunits),"unit_count":64,"limits":M.LIMITS,"all_original_limits_enforced":True,"complete64_builder_before":oldsummary,"complete64_builder_after":newsummary,"units":unit_facts,"proof":pp,"whole_inverse":{"file":invpin,"decoded":purepin(invraw)},"complete82_forward_inverse":True,"whole28_clients_unchanged":True,"all_input_files_reread":list(inputs.values()),"compiler_executed":False,"native_executed":False,"torch_executed":False,"source_admission":None,"behavior_result":None,"scope":"One root-identity predicate admits the existing F64 self-root constructor form; all prior parent-root cases and all other field/range/reference/metadata/geometry gates are retained. Actual backward behavior remains unexecuted."}
 rp=put("REPORT.json",report)
 handoff={"schema":"r47.f64-strided-self-root.static-handoff.v1","status":report["status"],"report":rp,"index":ip,"proof":pp,"whole_inverse":report["whole_inverse"],"functions":functionpins,"controller":q["controller"],"transform":q["transform"],"verifier":q["verifier"],"request":written["REQUEST.raw.json"],"parent_index":q["parent_index"],"counts":report["counts_after"]|{"external_calls":external(newunits),"units":64},"compiler_executed":False,"native_executed":False,"actual_authority":None}
 hp=put("HANDOFF.json",handoff)
 print(json.dumps({"status":report["status"],"handoff":hp,"report":rp,"index":ip,"counts":handoff["counts"],"native_executed":False}),flush=True)
except Exception as e:
 failure={"status":"FAIL_STATIC_SOURCE_ONLY","error_type":type(e).__name__,"error":str(e),"inputs":list(inputs.values()),"written":written,"compiler_executed":False,"native_executed":False}
 put("FAILURE.json",failure)
 traceback.print_exc();raise SystemExit(1)
