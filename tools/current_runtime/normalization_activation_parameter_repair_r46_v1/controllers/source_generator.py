import copy,hashlib,json,os,pathlib,stat,subprocess,sys,traceback,types
P=pathlib.Path;q=json.load(sys.stdin);O=P(q["output"]);assert not O.exists();O.mkdir(parents=True)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,e=None):
 p=P(path);assert p.is_absolute()and not any(t.is_symlink()for t in(p,*p.parents))
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1;ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":ph};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row;return b
def put(name,b):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return {"path":str(p),**pin(b)}
def payload(name,b):
 put("source-increment/"+name,b);return {"file":name,**pin(b)}
def tree(root,pins):
 root=P(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),str(root)
 return {n:read(root/n,e)for n,e in pins.items()}
def one(raw,a,b):
 assert a!=b and raw.count(a)==1
 out=raw.replace(a,b,1);assert out.count(b)==1 and out.replace(b,a,1)==raw;return out
def finish():
 for path,e in list(watch.items()):read(path,e)
put("GENERATE.py",q["program"].encode());put("REQUEST.json",enc({k:v for k,v in q.items()if k not in("program","reconstruction_program")}))
try:
 intake=json.loads(read(q["intake"]["path"],q["intake"]));assert intake["status"]=="PASS_FULL_DELTA_SHARED_ROW_REVIEW_ONLY"and intake["base"]==q["base"]
 assert {k:r["source"]for k,r in intake["donors"].items()}==q["donors"]
 sr=intake["shared_row_and_inline"];shared_raw=read(sr["path"],sr);shared=json.loads(shared_raw);entry_spec=shared["cast_entry"];entry_delta=json.loads(read(entry_spec["path"],entry_spec));shared_row=read(shared["combined_row"]["path"],shared["combined_row"]);put("SHARED_ROW_AND_INLINE.json",shared_raw);put("donor-proofs/shared/SHARED_ROW_AND_INLINE.json",shared_raw)
 B=json.loads(read(q["base"]["path"],q["base"]));base=tree(B["candidate"],B["after"]);base_client=tree(B["client14"],B["client_after"]);assert len(base)==78 and len(base_client)==14
 rn="tools/current_runtime/source/runtime.hepta";mn="tools/current_runtime/source/manifest.json";up="tools/current_runtime/source/"
 bp=P(B["candidate"])/"tools/current_runtime/build.py";assert pin(base["tools/current_runtime/build.py"])["sha256"]=="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
 bm=types.ModuleType("fixed_complete_source_builder");bm.__file__=str(bp);exec(compile(read(bp),str(bp),"exec"),bm.__dict__)
 old=bm.parse_source(base[rn])["definitions"];assert len(old)==4289
 m0=json.loads(base[mn]);_,rows0,_=bm.check_sources(m0,P(B["candidate"])/up,read)
 own0={n:e["name"]for e,b,p in rows0 if e["name"]not in bm.SUPPORT for n in p["definitions"]}
 donors={};changed={};added={};new_order=[];unit_delta={};sources=dict(base);runtime=base[rn];manifests={"base":payload("manifests/base.json",base[mn])};proofs={};entry_source={};client_current=None
 for label,spec in q["donors"].items():
  sb=read(spec["path"],spec);S=json.loads(sb);assert S["status"]=="PASS_SOURCE_ONLY"and S["parent"]==q["base"]and S["limits"]==B["limits"]and S["before"]==B["after"]
  T=tree(S["candidate"],S["after"]);C=tree(S["client14"],S["client_after"]);defs=bm.parse_source(T[rn])["definitions"];assert set(old)<=set(defs)
  root=P(spec["path"]).parent;reverse_source=S.get("source_reverse_directory",S.get("reverse_parent",str(root/"reverse-parent78")));reverse_client=S.get("client_reverse_directory",S.get("reverse_client",str(root/"reverse-client14")))
  assert tree(reverse_source,S["before"])==base and tree(reverse_client,S["client_before"])==base_client
  assert {n:{k:e[k]for k in("bytes","sha256")}for n,e in S["client_before"].items()}=={n:pin(b)for n,b in base_client.items()}and len(C)==14
  if label=="numeric":
   assert [n for n in base_client if C[n]!=base_client[n]]==["heptatorch/_tensor.py"]
   a=b'            elif (self.dtype is float32 and tag in (276, 277)\n                  and getattr(self, "_native_normalization_cast_backward", False)):\n';b=b'            elif self.dtype is float32 and tag in (276, 277):\n'
   assert one(base_client["heptatorch/_tensor.py"],a,b)==C["heptatorch/_tensor.py"];client_current=C
   donor_local=old["normalization_cast_local_r46_v1"].replace(b"fn normalization_cast_local_r46_v1(",b"fn layernorm_saved_local32_r46_v1(",1).replace(b'{"function":"normalization_cast_dense_header_r46_v1"}',b'{"function":"layernorm_saved_dense_header32_r46_v1"}',1)
   assert donor_local==defs["layernorm_saved_local32_r46_v1"]
  else:assert C==base_client
  M=json.loads(T[mn]);_,rows,_=bm.check_sources(M,P(S["candidate"])/up,read);owners={n:e["name"]for e,b,p in rows if e["name"]not in bm.SUPPORT for n in p["definitions"]}
  assert all(owners[n]==o for n,o in own0.items())
  names=[n for n in old if defs[n]!=old[n]];news=[n for n in defs if n not in old];assert set(names)==set(S["changed_functions"])and set(news)==set(S["new_functions"])
  for n in names:
   d=S["changed_functions"][n];assert read(d["before"]["path"],d["before"])==old[n]and read(d["after"]["path"],d["after"])==defs[n]
   assert bm.signature(bm.HEADER.match(old[n]))==bm.signature(bm.HEADER.match(defs[n]))
   if n in changed:
    assert n=="tensor_row_release"and changed[n]["donor"]=="numeric"and label=="cast"
    previous=changed[n];numeric_row=read(O/"source-increment"/previous["after"]["file"],previous["after"])
    assert one(old[n],entry_delta["before_header"].encode(),entry_delta["after_entry"].encode())==defs[n]
    assert one(numeric_row,entry_delta["before_header"].encode(),entry_delta["after_entry"].encode())==shared_row
    changed[n]={"donor":"shared","donors":["numeric","cast"],"owner":owners[n],"before":previous["before"],"after":payload("functions/after/"+n+".hepta",shared_row),"donor_versions":{"numeric":previous["after"],"cast":payload("functions/donor-cast/"+n+".hepta",defs[n])},"whole_function_inverse":True,"declared_block_deltas_commute":True}
    runtime=one(runtime,numeric_row,shared_row)
   else:
    target="functions/donor-numeric/"if label=="numeric"and n=="tensor_row_release"else"functions/after/"
    changed[n]={"donor":label,"owner":owners[n],"before":payload("functions/before/"+n+".hepta",old[n]),"after":payload(target+n+".hepta",defs[n]),"whole_function_inverse":True}
    runtime=one(runtime,old[n],defs[n])
  for n in news:
   assert n not in added
   added[n]={"donor":label,"owner":owners[n],"body":payload("functions/new/"+n+".hepta",defs[n])};new_order.append(n);runtime+=defs[n]
  units=[n for n in T if n.startswith(up+"units/")and T[n]!=base.get(n)]
  assert not[n for n in T if n not in(rn,mn)and not n.startswith(up+"units/")and T[n]!=base.get(n)]and set(base)<=set(T)
  for n in units:
   e=[e for e in M["units"]if up+e["path"]==n];assert len(e)==1;entry=copy.deepcopy(e[0])
   if n in unit_delta:
    assert n==up+"units/scan3920v1_04.hepta"and unit_delta[n]["donor"]=="numeric"and label=="cast"
    previous=unit_delta[n];merged=one(T[n],defs["tensor_row_release"],shared_row);assert bm.parse_source(merged,unit=True)["definitions"]["tensor_row_release"]==shared_row
    unit_delta[n]={"donor":"shared","donors":["numeric","cast"],"before":previous["before"],"after":payload("units/after/"+P(n).name,merged),"donor_versions":{"numeric":previous["after"],"cast":payload("units/donor-cast/"+P(n).name,T[n])}}
    sources[n]=merged;entry["sha256"]=pin(merged)["sha256"];entry.pop("expected_object_sha256",None)
   else:
    target="units/donor-numeric/"if label=="numeric"and n==up+"units/scan3920v1_04.hepta"else"units/after/"
    unit_delta[n]={"donor":label,"before":payload("units/before/"+P(n).name,base[n])if n in base else None,"after":payload(target+P(n).name,T[n])};sources[n]=T[n]
   entry_source[n]=entry
  manifests[label]=payload("manifests/"+label+".json",T[mn]);proofs[label]=put("donor-proofs/"+label+"/SOURCE_PROOF.json",sb)
  support=[]
  for name in (["GENERATE.py","HELPER_DERIVATIONS.json","CAST_ROW_ENTRY_DELTA.json","INLINE_SCALAR_DTYPE_PROOF.json","inline-dtype/tensor_dtype.hepta","inline-dtype/local_load.hepta","inline-dtype/original_load.hepta"]if label=="cast"else["CONTROLLER.py","REQUEST.json"]if label=="numeric"else[]):
   data=read(root/name);support.append(put("donor-proofs/"+label+"/"+name,data))
  donors[label]={"source":spec,"after":S["after"],"client_after":S["client_after"],"changed_functions":names,"new_functions":news,"changed_or_added_units":units,"support":support}
 previous=json.loads(read(q["previous_frozen_combined_source"]["path"],q["previous_frozen_combined_source"]));previous_source=tree(previous["candidate"],previous["after"]);previous_client=tree(previous["client14"],previous["client_after"]);assert previous["after"]=={n:pin(b)for n,b in previous_source.items()}
 peer=q["client_protocol"];review=json.loads(read(peer["report"]["path"],peer["report"]));before_method=read(peer["before"]["path"],peer["before"]);after_method=read(peer["after"]["path"],peer["after"])
 assert review["source"]==q["client_protocol_baseline"] and review["status"]=="PASS_READ_ONLY_NATIVE_FRAMES_AND_COMPLETE_BINDING_REVIEW" and review["total_existing_frames_read"]==3144
 assert len(review["cases"])==8 and all(v["render_equals_original_reference"]is True and v["native_tag_intrinsically_encodes_source_dtype"]is True for v in review["cases"].values())
 proposal=before_method
 for d in review["proposal"]["deltas"]:assert d["count"]==1;proposal=one(proposal,d["before"].encode(),d["after"].encode())
 assert proposal==after_method and len(review["proposal"]["deltas"])==2
 original_numeric_client=client_current["heptatorch/_tensor.py"];client_current=dict(client_current);client_current["heptatorch/_tensor.py"]=one(original_numeric_client,before_method,after_method)
 assert previous_client==client_current
 numeric_client_payload=payload("client/donor-numeric/_tensor.py",original_numeric_client)
 method_before=payload("client/method-before/saved_failure_message.py",before_method);method_after=payload("client/method-after/saved_failure_message.py",after_method)
 client_review=put("client-protocol/REVIEW.json",enc(review));client_method={"before":method_before,"after":method_after,"deltas":review["proposal"]["deltas"],"complete_inverse":True,"native_tags_unchanged":True,"no_route_marker":True}
 assert len(changed)==12 and len(added)==30 and len(unit_delta)==10 and client_current is not None
 sources[rn]=runtime;parsed=bm.parse_source(runtime);assert parsed["functions"]==4319
 M=copy.deepcopy(m0);M.pop("expected_native_sha256",None);M["name"]="normalization_activation_combined_precision_numeric_cast_r46_v2";M["runtime"]={"path":"runtime.hepta","sha256":pin(runtime)["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")}}
 for i,e in enumerate(M["units"]):
  path=up+e["path"]
  if path in entry_source:M["units"][i]=entry_source[path]
 for label in q["donors"]:
  for path in donors[label]["changed_or_added_units"]:
   if path not in base:M["units"].insert(len(M["units"])-1,entry_source[path])
 sources[mn]=enc(M);assert sources==previous_source
 leaf_report=json.loads(read(q["parameter_delta"]["report"]["path"],q["parameter_delta"]["report"]));assert leaf_report["status"]=="PASS_COMPLETE_SOURCE_DERIVATION_ONLY"and leaf_report["source"]==q["client_protocol_baseline"]
 leaf_delta=json.loads(read(q["parameter_delta"]["delta"]["path"],q["parameter_delta"]["delta"]));assert set(leaf_delta["changed_functions"])=={"normalization_activation_workspace32_r46_v1","normalization_activation_local32_r46_v1"}and set(leaf_delta["new_functions"])=={"normalization_activation_leaf_header32_r46_v1"}
 leaf_unit_path=up+"units/normalization_activation_interop_low_r46_v1.hepta";leaf_unit_before=sources[leaf_unit_path];leaf_unit=leaf_unit_before;previous_function_inverse=[]
 for name,row in leaf_delta["changed_functions"].items():
  before=read(row["before"]["path"],row["before"]);after_body=read(row["after"]["path"],row["after"]);derived=before
  for a,b in row["deltas"]:derived=one(derived,a.encode(),b.encode())
  assert derived==after_body and added[name]["donor"]=="cast"
  prior_payload=added[name]["body"];assert read(O/"source-increment"/prior_payload["file"],prior_payload)==before
  current_payload=payload("functions/followup-after/"+name+".hepta",after_body)
  added[name]["body"]=current_payload;added[name]["donor_versions"]={"cast":prior_payload};added[name]["complete_previous_function_inverse"]=True
  runtime=one(runtime,before,after_body);leaf_unit=one(leaf_unit,before,after_body)
  previous_function_inverse.append({"name":name,"before":prior_payload,"after":current_payload})
 leaf_name="normalization_activation_leaf_header32_r46_v1";leaf_row=leaf_delta["new_functions"][leaf_name];leaf_before=read(leaf_row["before"]["path"],leaf_row["before"]);leaf_after=read(leaf_row["after"]["path"],leaf_row["after"])
 assert leaf_before==bm.parse_source(runtime)["definitions"][leaf_row["donor_name"]]
 derived=leaf_before
 for a,b in leaf_row["deltas"]:derived=one(derived,a.encode(),b.encode())
 assert derived==leaf_after
 leaf_payload=payload("functions/new/"+leaf_name+".hepta",leaf_after);added[leaf_name]={"donor":"combined","owner":"normalization_activation_interop_low_r46_v1","body":leaf_payload,"complete_donor_derivation":leaf_row};new_order.append(leaf_name);runtime+=leaf_after;leaf_unit+=leaf_after
 first_exports=next(line for line in leaf_unit.splitlines(keepends=True)if line.startswith(b"exports("));assert first_exports.endswith(b")\n")
 leaf_unit=one(leaf_unit,first_exports,first_exports[:-2]+b","+leaf_name.encode()+b")\n")
 old_unit_payload=unit_delta[leaf_unit_path]["after"];assert read(O/"source-increment"/old_unit_payload["file"],old_unit_payload)==leaf_unit_before
 unit_delta[leaf_unit_path]["donor_versions"]={"cast":old_unit_payload};unit_delta[leaf_unit_path]["after"]=payload("units/followup-after/"+P(leaf_unit_path).name,leaf_unit)
 sources[leaf_unit_path]=leaf_unit;sources[rn]=runtime;parsed=bm.parse_source(runtime);assert parsed["functions"]==4320
 M["runtime"]={"path":"runtime.hepta","sha256":pin(runtime)["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")}}
 for e in M["units"]:
  if up+e["path"]==leaf_unit_path:e["sha256"]=pin(leaf_unit)["sha256"];e.pop("expected_object_sha256",None)
 previous_native_inverse={"function_inverses":previous_function_inverse,"remove_new":[leaf_payload],"unit_restore":{leaf_unit_path:old_unit_payload},"manifest_restore":payload("manifests/previous.json",previous_source[mn])}
 leaf_proof=put("parameter-leaf/DERIVATION.json",enc(leaf_delta));put("parameter-leaf/REPORT.json",enc(leaf_report))
 assert len(M["units"])==63 and len({e["name"]for e in M["units"]})==63
 sources[mn]=enc(M);manifests["combined"]=payload("manifests/combined.json",sources[mn])
 previous_undo=dict(sources);previous_undo[rn]=runtime
 for inverse in previous_function_inverse:previous_undo[rn]=one(previous_undo[rn],read(O/"source-increment"/inverse["after"]["file"],inverse["after"]),read(O/"source-increment"/inverse["before"]["file"],inverse["before"]))
 assert previous_undo[rn].count(leaf_after)==1;previous_undo[rn]=previous_undo[rn].replace(leaf_after,b"",1);previous_undo[leaf_unit_path]=leaf_unit_before;previous_undo[mn]=previous_source[mn];assert previous_undo==previous_source
 after={n:pin(b)for n,b in sources.items()};assert len(after)==81
 cd={"heptatorch/_tensor.py":{"before":payload("client/before/_tensor.py",base_client["heptatorch/_tensor.py"]),"after":payload("client/after/_tensor.py",client_current["heptatorch/_tensor.py"]),"scope":"Existing float32 Softmax/LogSoftmax Saved error tags 276/277 no longer require a cast-route marker; native strict Saved source checks retained.","complete_inverse":True}}
 inc={"schema":"heptatorch.normalization-activation.combined-increment.r46.v1","parent":q["base"],"runtime_path":rn,"manifest_path":mn,"base_after":B["after"],"after":after,"client_before":B["client_after"],"client_after":{n:pin(b)for n,b in client_current.items()},"changed_functions":changed,"new_functions":added,"new_order":new_order,"unit_deltas":unit_delta,"manifests":manifests,"client_delta":cd,"donors":donors,"functions":4320,"units":63,"source_files":81,"cold_processes_expected":64,"limits":B["limits"],"native_or_tests_run":False,"numeric_diagnostic_local_preserved_as_complete_ad4_derivative":True,"cast_generic_local_preserved_as_separate_function":True}
 cd["heptatorch/_tensor.py"]["donor_versions"]={"numeric":numeric_client_payload};cd["heptatorch/_tensor.py"]["scope"]+=" Intrinsic F32 leaf tag512 and F64 leaf tag6 may describe a source of the opposite supported output dtype; all remaining metadata/type guards remain exact."
 inc["previous_combined"]={"source":q["previous_frozen_combined_source"],"after":previous["after"],"client_after":previous["client_after"],"client_restore":{"heptatorch/_tensor.py":cd["heptatorch/_tensor.py"]["after"]},**previous_native_inverse};inc["client_method_delta"]=client_method
 ip=put("source-increment/INCREMENT.json",enc(inc));recon=put("source-increment/RECONSTRUCT.py",q["reconstruction_program"].encode())
 readme="""# Combined HIA source increment

This increment combines the single-function F32 Welford precision repair, numeric production v10, and cast production v10 against the exact ad4 78-file source and 14-file client.

Run with the original ad4 source and client directories:

    python3 -I -B -S RECONSTRUCT.py --base /absolute/ad4/candidate --client /absolute/ad4/client14 --output /absolute/fresh-output

The reconstruction creates all 81 source files, all 14 client files, the exact common 78-source/14-client inverse, and complete source/client inverses for each of the three donors. It verifies every input and output byte. Twelve original function bodies change, 31 functions and three units are added, and all original function owners and ABIs are retained. The numeric Saved diagnostic derivative remains distinct from the cast generic entry.

The explicit _tensor.py client delta includes the float32 normalization Saved condition and two source-typed leaf-tag conditions (512/6), with complete method and full-file inverses. Thirteen client files are unchanged; all fourteen have full inverses. A strict F32 leaf header also supports the existing Parameter detach contract and lazy gradient workspace; full binding and reference checks remain. Generic metadata guards and the frozen qualification plans, workers, comparison tolerances, Owner observations, and replay criteria are unchanged.

This artifact is source reconstruction evidence only. The complete combined candidate must independently complete the cold build and original frozen 160/32 qualifications. Standalone donor scores do not establish combined behavior. The separate F64 regression 72 remains open; no stopped geometry or VM route is included.
"""
 put("source-increment/README.md",readme.encode())
 argv=["/usr/bin/python3","-I","-B","-S",recon["path"],"--base",B["candidate"],"--client",B["client14"],"--output",str(O/"reconstructed")]
 process=subprocess.run(argv,capture_output=True,timeout=100,env={"PATH":""});pp=put("RECONSTRUCTION_PROCESS.json",enc({"argv":argv,"exit_code":process.returncode,"stdout":put("reconstruction.stdout",process.stdout),"stderr":put("reconstruction.stderr",process.stderr),"stdout_EOF":True,"stderr_EOF":True}));assert process.returncode==0 and not process.stderr,process.stderr.decode(errors="replace")
 rr=json.loads(process.stdout)["report"];R=json.loads(read(rr["path"],rr));C=P(R["candidate"]);assert tree(C,after)==sources and tree(R["client14"],inc["client_after"])==client_current
 for label,target in [("base",{"after":B["after"],"client_after":B["client_after"]}),*donors.items()]:
  rev=R["donor_inverses"][label];tree(rev["source"],target["after"]);tree(rev["client14"],target["client_after"])
 _,rows,summary=bm.check_sources(M,C/up,read);owners={n:e["name"]for e,b,p in rows if e["name"]not in bm.SUPPORT for n in p["definitions"]};assert all(owners[n]==o for n,o in own0.items())and bm.LIMITS==B["limits"]
 defs=bm.parse_source(sources[rn])["definitions"];assert set(defs)==set(old)|set(added)
 for n in old:
  assert bm.signature(bm.HEADER.match(old[n]))==bm.signature(bm.HEADER.match(defs[n]))
  if n not in changed:assert old[n]==defs[n]
 external=sum(sum(t.decode()in p["imports"]for t in bm.CALL.findall(body))for e,b,p in rows for body in p["definitions"].values())
 ownership={"old_owners_preserved":True,"old_ABIs_preserved":True,"old_function_count":len(old),"old_changed":len(changed),"old_unchanged":len(old)-len(changed),"added_function_owners":{n:owners[n]for n in added},"unit_signatures":{e["name"]:len(p["definitions"])+len(p["imports"])for e,b,p in rows}}
 op=put("OWNERSHIP.json",enc(ownership));finish()
 report={"schema":"heptatorch.normalization-activation.combined-source.r46.v1","status":"PASS_SOURCE_ONLY","parent":q["base"],"donors":q["donors"],"intake":q["intake"],"candidate":str(C),"client14":R["client14"],"before":B["after"],"after":after,"client_before":B["client_after"],"client_after":inc["client_after"],"functions":4320,"unit_count":63,"source_files":81,"cold_processes_expected":64,"external_calls_before":B["external_calls_after"],"external_calls_after":external,"limits":B["limits"],"changed_functions":{n:{**r,"before":{"path":str(O/"source-increment"/r["before"]["file"]),**{k:r["before"][k]for k in("bytes","sha256")}},"after":{"path":str(O/"source-increment"/r["after"]["file"]),**{k:r["after"][k]for k in("bytes","sha256")}}}for n,r in changed.items()},"new_functions":{n:{"donor":r["donor"],"owner":r["owner"],"body":{"path":str(O/"source-increment"/r["body"]["file"]),**{k:r["body"][k]for k in("bytes","sha256")}}}for n,r in added.items()},"runtime":{"path":str(C/rn),**pin(runtime)},"manifest":{"path":str(C/mn),**pin(sources[mn])},"source_increment":ip,"reconstruction_entry":recon,"reconstruction":rr,"reconstruction_process":pp,"donor_proofs":proofs,"donor_inverses":R["donor_inverses"],"reverse_parent":R["donor_inverses"]["base"]["source"],"reverse_client":R["donor_inverses"]["base"]["client14"],"ownership":op,"complete78_parent_inverse":True,"complete14_client_inverse":True,"complete13_client_unchanged":True,"complete14_client_unchanged":False,"client_changed":cd,"whole_runtime_inverse":True,"whole_manifest_inverse":True,"whole_function_inverse":True,"all4289_parent_functions_accounted":True,"all_existing_owners_unchanged":True,"all_existing_ABIs_preserved":True,"all14limits_unchanged":True,"numeric_diagnostic_local_preserved_as_complete_ad4_derivative":True,"shared_row_and_inline":sr,"summary":summary,"all_inputs":put("ALL_INPUTS.json",enc(watch)),"stopped_geometry_task_resumed":False,"behavior_qualified":False,"qualification_transferred":False,"hardswish_included":False,"full_pytorch_rewrite_complete":False}
 report["parameter_leaf_derivation"]=leaf_proof
 report["previous_frozen_combined_source"]=q["previous_frozen_combined_source"];report["complete_previous_combined_inverse"]=True;report["client_protocol_review"]=client_review;report["client_method_delta"]=client_method
 sp=put("SOURCE_PROOF.json",enc(report));print(json.dumps({"source":sp,"increment":ip,"entry":recon,"candidate":str(C),"client14":R["client14"],"functions":4320,"units":63,"processes":64,"source_files":81,"external_calls":external,"complete_donor_inverses":True},sort_keys=True),flush=True)
except BaseException as e:
 fp=put("FAILURE.json",enc({"error":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}));print(json.dumps({"failure":fp},sort_keys=True),flush=True);raise
