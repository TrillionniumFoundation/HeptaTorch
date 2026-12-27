"""Produce an isolated direct complex-leaf copy-version source increment."""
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
try:
 put("REQUEST.raw.json",raw_stdin);read(q["controller"])
 I=obj(q["parent_index"]);need(I["status"]==q["parent_status"],"fixed parent status")
 need(len(I["source82"])==82 and len(I["canonical_client14"])==len(I["client14"])==14,"full82 and two14")
 before={k:read(v)for k,v in I["source82"].items()}
 clients={side:{k:read(v)for k,v in I[key].items()}for side,key in(("canonical","canonical_client14"),("matching","client14"))}
 M=module(I["source82"]["tools/current_runtime/build.py"],"fixed_original_builder")
 need(M.sha(read(I["source82"]["tools/current_runtime/build.py"]))==q["builder_sha256"],"original builder")
 need(I["limits"]==M.LIMITS==q["limits"],"all14 original limits")
 T=module(q["transform"],"exact_complex_leaf_transform");V=module(q["verifier"],"independent_complex_leaf_verifier")
 runtime_key="tools/current_runtime/source/runtime.hepta";manifest_key="tools/current_runtime/source/manifest.json"
 owner_name="complex_ad_high_r46_v1";owner_key="tools/current_runtime/source/units/"+owner_name+".hepta"
 manifest=json.loads(before[manifest_key],object_pairs_hook=unique);old_root=Path(I["source82"][runtime_key]["path"]).parent
 def bind_for(values,root):
  def bind(path,expected):
   rel="tools/current_runtime/source/"+path.relative_to(root).as_posix();b=values[rel];need(sha(b)==expected,"builder bind "+rel);return b
  return bind
 _,oldunits,oldsummary=M.check_sources(manifest,old_root,bind_for(before,old_root))
 oldparsed=M.parse_source(before[runtime_key]);counts={k:oldparsed[k]for k in("functions","blocks","instructions")}
 need(counts==q["parent_counts"]and len(oldunits)==I["unit_count"]==64,"fixed parent whole counts/64")
 def external(units):
  return sum(sum(t.decode()not in parsed["definitions"]for t in M.CALL.findall(body))for entry,raw,parsed in units for body in parsed["definitions"].values())
 need(external(oldunits)==I["external_calls"]==q["external_calls"],"whole parent external calls")
 name=T.NAME;oldfn=oldparsed["definitions"][name];newfn=T.apply(oldfn)
 need(T.inverse(newfn)==oldfn and T.apply(T.inverse(newfn))==newfn,"whole function forward/inverse")
 proof=V.verify(oldfn,newfn,oldparsed["signatures"])
 negative={}
 for label,bad in {
  "wrong_leaf_discriminator":newfn.replace(b"compare.eq(civ_kind,civ_zero)",b"compare.ne(civ_kind,civ_zero)",1),
  "wrong_existing_gradient_gate":newfn.replace(b"compare.eq(civ_grad,civ_empty)",b"compare.ne(civ_grad,civ_empty)",1),
  "bump_original_target_instead_of_private_copy":newfn.replace(b"call(civ2_s,civ2_in)",b"call(civ2_s,civ2_node)",1),
  "accept_failed_bump":newfn.replace(b"compare.eq(civ_bumped,civ_one)",b"compare.ne(civ_bumped,civ_one)",1)
 }.items():
  try:V.verify(oldfn,bad,oldparsed["signatures"])
  except(AssertionError,ValueError,KeyError)as e:negative[label]=dict(rejected=True,error_type=type(e).__name__,error=str(e),candidate=purepin(bad))
  else:raise AssertionError("negative verifier accepted "+label)
 need(len(negative)==4,"all four exact negative controls")
 contract_facts={}
 for fn,p in q["contracts"].items():
  b=read(p);need(oldparsed["definitions"][fn]==b,"complete native dependency preimage "+fn);contract_facts[fn]=p
 slot=read(q["contracts"]["so_slot_new"])
 need(b'  v45:u64 = const() {"value":64}\n  v46:u64 = const() {"value":0}\n  v47:u64 = call(v34,v37,v45,v46) {"function":"so_fill_range"}\n'in slot,"fresh Version slot clears all64 bytes")
 creator=read(q["contracts"]["scalar_previous_typed_descriptor"])
 need(b'{"function":"so_slot_new"}'in creator and b'{"value":224}'in creator,"fixed creator assigns fresh Version token")
 allocate=read(q["contracts"]["complex_ad_allocate_r46_v1"])
 need(b'{"function":"typed_descriptor"}'in allocate and b'{"value":200}'in allocate,"new private gradient uses original descriptor allocator")
 acc=read(q["contracts"]["complex_ad_accumulate_r46_v1"])
 need(b'{"function":"gradient_binding"}'in acc and b'{"function":"bump_version"}'in acc,"unchanged existing-gradient accumulation contract")
 header_facts={}
 for key,e in q["official_headers"].items():
  b=read(e["file"]);need(e["fixed_commit"]==q["fixed_torch_commit"],"fixed reference source commit")
  blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest();need(blob==e["git_blob"],"official source complete Git blob")
  header_facts[key]=e
 need(b"clone_obey_contract(new_grad, variable)"in read(q["official_headers"]["accumulate_grad.h"]["file"]),"fixed original clone branch")
 need(b".copy_(new_grad)"in read(q["official_headers"]["grad_layout_contract.h"]["file"]),"fixed dense clone copy operation")
 intake=obj(q["intake_index"]);deep=obj(q["deeper_contract_index"])
 need(deep["source_index"]==q["parent_index"],"current contract source identity")
 ids=q["case_ids"];need(ids==[2268,2270,2271,2273,2274,2276,2277,2279,2286,2288,2289,2291,2292,2294,2295,2297],"frozen16 ids")
 current_R=obj(q["current_native_report"]);need(current_R["counts"]["cases"]==3043 and current_R["counts"]["matched"]==139,"actual67f complete population qualification")
 current_obs=obj(current_R["observations"]);need(len(current_obs)==3043,"all current observations read")
 current_by_id={r["case_id"]:r for r in current_obs};need(len(current_by_id)==3043,"unique current ids")
 original_cases={};owner_facts=[];snapshot_count=0
 for cid in ids:
  case=obj(intake["cases"][str(cid)]);c=case["case"]
  need(c["id"]==cid and c["source"]==c["target"]and c["source"]in("complex64","complex128")and c["group"]=="identity_no_copy"and c["requires_grad"]and not c["copy"],"original16 identity/copy/source")
  need(1<=c["rank"]<=4 and c["layout"]in("dense","empty"),"exact original low-rank dense/empty domain")
  need(current_by_id[cid]==case["actual"],"current67f exact whole original observation")
  ds=case["strict_differences"];need(len(ds)==6 and all(d["path"].endswith("/root_grad/value/version")and type(d["actual"])is int and d["expected"]==d["actual"]+1 for d in ds),"six exact first-copy version offsets only")
  original_cases[str(cid)]=dict(case=intake["cases"][str(cid)],differences=ds)
  owner=obj(intake["owners"][str(cid)]);need(owner["case_id"]==cid and len(owner["records"])==10,"all ten original Owner snapshots per case")
  for rec in owner["records"]:
   census=obj(rec["census"]);raw=unpack_xz(rec["packed"],rec["decoded"])
   need(census["frame"]==rec["frame"]and set(census["all_live_descriptors84"])==set(rec["all_live_descriptors84_decimal"]),"complete census membership/frame")
   for node,words in rec["all_live_descriptors84_decimal"].items():
    values=[int(v)for v in words];need(len(values)==84 and values==census["all_live_descriptors84"][node],"all84 exact original descriptor words")
    descriptor=struct.pack("<84Q",*values);need(raw.find(descriptor)>=0,"complete descriptor occurs in original raw Owner")
   owner_facts.append(dict(case_id=cid,label=rec["label"],frame=rec["frame"],census=rec["census"],packed=rec["packed"],decoded=rec["decoded"],all84_words_verified=True))
   snapshot_count+=1
 need(snapshot_count==160,"all160 original Owners")
 after=dict(before);need(before[runtime_key].count(oldfn)==before[owner_key].count(oldfn)==1,"unique complete target function in runtime/owner")
 after[runtime_key]=before[runtime_key].replace(oldfn,newfn,1);after[owner_key]=before[owner_key].replace(oldfn,newfn,1)
 new_manifest=json.loads(before[manifest_key],object_pairs_hook=unique)
 need("expected_native_sha256"not in new_manifest and all("expected_object_sha256"not in e for e in new_manifest["units"]),"no compiled qualification in source manifest")
 new_manifest["runtime"]["sha256"]=sha(after[runtime_key]);new_manifest["runtime"]["instructions"]+=12;new_manifest["runtime"]["blocks"]+=2
 selected=[e for e in new_manifest["units"]if e["name"]==owner_name];need(len(selected)==1,"single owner");selected[0]["sha256"]=sha(after[owner_key]);after[manifest_key]=jb(new_manifest)
 new_root=O/"assembly"/"source82"/"tools/current_runtime/source"
 _,newunits,newsummary=M.check_sources(new_manifest,new_root,bind_for(after,new_root));parsed=M.parse_source(after[runtime_key])
 need(parsed["functions"]==counts["functions"]and parsed["blocks"]==counts["blocks"]+2 and parsed["instructions"]==counts["instructions"]+12,"exact twelve instructions/two blocks/no function delta")
 need(set(parsed["definitions"])==set(oldparsed["definitions"])and parsed["signatures"]==oldparsed["signatures"],"complete runtime ABI unchanged")
 changed_functions=[n for n in oldparsed["definitions"]if oldparsed["definitions"][n]!=parsed["definitions"][n]];need(changed_functions==[name],"one complete function changed")
 oldcalls=M.CALL.findall(oldfn);newcalls=M.CALL.findall(newfn)
 need(len(newcalls)==len(oldcalls)+4,"four bounded original native calls")
 unit_facts=[]
 for(oent,oraw,op),(nent,nraw,np)in zip(oldunits,newunits):
  need(oent["name"]==nent["name"],"unit order")
  need(op["signatures"]==np["signatures"]and op["imports"]==np["imports"]and op["exports"]==np["exports"],"complete per-unit ABI/import/export preserved")
  if oent["name"]==owner_name:
   need(nraw.replace(newfn,oldfn,1)==oraw and np["instructions"]==op["instructions"]+12 and np["blocks"]==op["blocks"]+2,"whole owner inverse and exact delta")
   need(set(np["imports"])==set(op["imports"]),"no new import")
  else:need(oraw==nraw and op["calls"]==np["calls"],"all63 other units/calls unchanged")
  unit_facts.append(dict(name=nent["name"],before=purepin(oraw),after=purepin(nraw),functions=np["functions"],signatures=len(np["signatures"]),blocks=np["blocks"],instructions=np["instructions"],unchanged=oraw==nraw))
 need(external(newunits)==I["external_calls"]+4 and oldsummary["module_dependencies"]==newsummary["module_dependencies"],"four external calls; exact original64 DAG")
 changed=[k for k in before if before[k]!=after[k]];need(set(changed)=={runtime_key,owner_key,manifest_key},"exact three source files")
 inverse={"schema":"r47.complex-direct-leaf-version.complete82-client28-inverse.v1","parent_index":q["parent_index"],"before82":pinmap(before),"after82":pinmap(after),"canonical14":pinmap(clients["canonical"]),"matching14":pinmap(clients["matching"]),"changed":{k:{"before":before[k].decode(),"after":after[k].decode(),"before_pin":purepin(before[k]),"after_pin":purepin(after[k])}for k in changed},"unchanged_source_files":[k for k in sorted(before)if k not in changed],"clients_unchanged":True}
 forward=dict(before);backward=dict(after)
 for k,e in inverse["changed"].items():
  ob=e["before"].encode();ab=e["after"].encode();need(forward[k]==ob and backward[k]==ab and purepin(ob)==e["before_pin"]and purepin(ab)==e["after_pin"],"full inverse inputs")
  forward[k]=ab;backward[k]=ob
 need(forward==after and backward==before,"all82 full forward/inverse")
 invraw=jb(inverse);packed=zlib.compress(invraw,9);d=zlib.decompressobj();restored=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and restored==invraw,"single-zlib inverse exact roundtrip")
 invpin=put("COMPLETE_SOURCE82_CLIENT28_FORWARD_INVERSE.json.zlib",packed)
 functionpins={"before":put("functions/before/"+name+".hepta",oldfn),"after":put("functions/after/"+name+".hepta",newfn)}
 sourcepins={k:put("assembly/source82/"+k,v)for k,v in sorted(after.items())}
 clientpins={side:{k:put("assembly/"+("canonical-client14"if side=="canonical"else"client14")+"/"+k,v)for k,v in sorted(rows.items())}for side,rows in clients.items()}
 new_index=dict(I);new_index.update(schema="r47.complex-direct-leaf-version.source-index.v1",status="PASS_STATIC_SOURCE_CANDIDATE_NATIVE_NOT_RUN",parent_index=q["parent_index"],source82=sourcepins,canonical_client14=clientpins["canonical"],client14=clientpins["matching"],blocks=parsed["blocks"],instructions=parsed["instructions"],external_calls=external(newunits),actual_cold=None,actual_native=None,actual_source=None)
 ip=put("STATIC_SOURCE_INDEX.json",new_index)
 proof.update(negative_controls=negative,complete_native_contracts=contract_facts,official_fixed_reference_headers=header_facts,original16_cases=original_cases,original160_owners=owner_facts,current_parent_report=q["current_native_report"],current_parent16_observations_whole_equal=True,whole_source_clients_inverse={"file":invpin,"decoded":purepin(invraw)})
 pp=put("INDEPENDENT_STATIC_PROOF.json",proof)
 for p in list(inputs.values()):read(p)
 report={"schema":"r47.complex-direct-leaf-version.static-report.v1","status":"PASS_STATIC_SOURCE_ONLY","parent_index":q["parent_index"],"index":ip,"controller":q["controller"],"transform":q["transform"],"verifier":q["verifier"],"functions":functionpins,"changed_functions":changed_functions,"changed_source_files":changed,"counts_before":counts,"counts_after":{k:parsed[k]for k in("functions","blocks","instructions")},"external_calls_before":I["external_calls"],"external_calls_after":external(newunits),"unit_count":64,"limits":M.LIMITS,"all_original_limits_enforced":True,"complete64_builder_before":oldsummary,"complete64_builder_after":newsummary,"units":unit_facts,"proof":pp,"whole_inverse":{"file":invpin,"decoded":purepin(invraw)},"complete82_forward_inverse":True,"whole28_clients_unchanged":True,"all_input_files_reread":list(inputs.values()),"compiler_executed":False,"native_executed":False,"torch_executed":False,"source_admission":None,"behavior_result":None,"scope":proof["semantic_scope"],"preserved_preparation_failures":q["preserved_preparation_failures"]}
 rp=put("REPORT.json",report)
 hp=put("HANDOFF.json",{"schema":"r47.complex-direct-leaf-version.static-handoff.v1","status":report["status"],"report":rp,"index":ip,"proof":pp,"whole_inverse":report["whole_inverse"],"functions":functionpins,"controller":q["controller"],"transform":q["transform"],"verifier":q["verifier"],"request":written["REQUEST.raw.json"],"parent_index":q["parent_index"],"counts":report["counts_after"]|{"external_calls":external(newunits),"units":64},"compiler_executed":False,"native_executed":False,"actual_authority":None})
 print(json.dumps({"status":report["status"],"handoff":hp,"report":rp,"index":ip,"counts":report["counts_after"],"native_executed":False}),flush=True)
except Exception as e:
 put("FAILURE.json",{"status":"FAIL_STATIC_SOURCE_ONLY","error_type":type(e).__name__,"error":str(e),"inputs":list(inputs.values()),"written":written,"compiler_executed":False,"native_executed":False})
 traceback.print_exc();raise SystemExit(1)
