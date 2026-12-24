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
 for e in q["prior_source_failures"]:read(e["failure"]["path"],e["failure"])
 put("PRIOR_SOURCE_FAILURES.json",enc(q["prior_source_failures"]))
 for e in q["affine_readonly_reviews"].values():read(e["path"],e)
 pre={label:json.loads(read(e["path"],e))for label,e in q["donors"].items()}
 assert list(pre)==["numeric","cast"] and all(s["parent"]==q["base"]for s in pre.values())
 entry_spec=q["cast_entry"];entry_delta=json.loads(read(entry_spec["path"],entry_spec))
 base_rows=[read(pre[k]["changed_functions"]["tensor_row_release"]["before"]["path"],pre[k]["changed_functions"]["tensor_row_release"]["before"])for k in pre]
 assert base_rows[0]==base_rows[1]
 nr=pre["numeric"]["changed_functions"]["tensor_row_release"];cr=pre["cast"]["changed_functions"]["tensor_row_release"]
 numeric_row=read(nr["after"]["path"],nr["after"]);cast_row=read(cr["after"]["path"],cr["after"])
 assert one(base_rows[0],entry_delta["before_header"].encode(),entry_delta["after_entry"].encode())==cast_row
 shared_row=one(numeric_row,entry_delta["before_header"].encode(),entry_delta["after_entry"].encode());other=cast_row
 for d in nr["deltas"]:
  assert d["count"]==1;other=one(other,d["before"].encode(),d["after"].encode())
 assert other==shared_row and pin(shared_row)==dict(bytes=7544,sha256="45f71d9676e3de249477800d1b22f306991961537616248c1431fedb3856c132")
 shared={"cast_entry":entry_spec,"combined_row":put("SHARED_ROW.hepta",shared_row),"numeric_row":nr,"cast_row":cr,"complete_block_deltas_commute":True,"no_existing_owner_move":True}
 shared_raw=enc(shared);sr=put("SHARED_ROW_AND_INLINE.json",shared_raw);put("donor-proofs/shared/SHARED_ROW_AND_INLINE.json",shared_raw)
 intake_pin=put("INTAKE.json",enc({"status":"PASS_FULL_DELTA_SHARED_ROW_REVIEW_ONLY","base":q["base"],"donors":q["donors"],"shared_row":sr,"layout_review":q["layout_review"],"qualification_transferred":False}))
 read(q["layout_review"]["path"],q["layout_review"])
 for label,desc in q["production_handoffs"].items():read(desc["path"],desc)
 B=json.loads(read(q["base"]["path"],q["base"]));base=tree(B["candidate"],B["after"]);base_client=tree(B["client14"],B["client_after"]);assert len(base)==80 and len(base_client)==14
 rn="tools/current_runtime/source/runtime.hepta";mn="tools/current_runtime/source/manifest.json";up="tools/current_runtime/source/"
 bp=P(B["candidate"])/"tools/current_runtime/build.py";assert pin(base["tools/current_runtime/build.py"])["sha256"]=="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
 bm=types.ModuleType("fixed_complete_source_builder");bm.__file__=str(bp);exec(compile(read(bp),str(bp),"exec"),bm.__dict__)
 old=bm.parse_source(base[rn])["definitions"];assert len(old)==4297
 m0=json.loads(base[mn]);_,rows0,_=bm.check_sources(m0,P(B["candidate"])/up,read)
 own0={n:e["name"]for e,b,p in rows0 if e["name"]not in bm.SUPPORT for n in p["definitions"]}
 donors={};changed={};added={};new_order=[];unit_delta={};sources=dict(base);runtime=base[rn];manifests={"base":payload("manifests/base.json",base[mn])};proofs={};entry_source={};client_current=None
 for label,spec in q["donors"].items():
  sb=read(spec["path"],spec);S=json.loads(sb);assert S["status"]=="PASS_SOURCE_ONLY"and S["parent"]==q["base"]and S["limits"]==B["limits"]and S["before"]==B["after"]
  T=tree(S["candidate"],S["after"]);C=tree(S["client14"],S["client_after"]);defs=bm.parse_source(T[rn])["definitions"];assert set(old)<=set(defs)
  root=P(spec["path"]).parent;reverse_source=S.get("source_reverse_directory",S.get("reverse_parent",str(root/"reverse-parent80")));reverse_client=S.get("client_reverse_directory",S.get("reverse_client",str(root/"reverse-client14")))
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
   if label=="numeric":
    full_old=old[n]
    for nd in d["deltas"]:
     assert full_old.count(nd["before"].encode())==nd["count"];full_old=full_old.replace(nd["before"].encode(),nd["after"].encode(),nd["count"])
    assert full_old==defs[n],("numeric full modified function derivation",n)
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
   nd=S["new_functions"][n];ndfile=nd.get("body",nd.get("file"));assert ndfile and read(ndfile["path"],ndfile)==defs[n]
   if label=="numeric":
    reconstructed=read(nd["donor_file"]["path"],nd["donor_file"])
    for rd in nd["replacements"]:
     assert reconstructed.count(rd["before"].encode())==rd["count"];reconstructed=reconstructed.replace(rd["before"].encode(),rd["after"].encode(),rd["count"])
    assert reconstructed==defs[n],("numeric whole helper derivation",n)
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
  for name in (["GENERATE.py","HELPER_DERIVATIONS.json","CAST_ROW_ENTRY_DELTA.json","INLINE_SCALAR_DTYPE_PROOF.json","inline-dtype/tensor_dtype.hepta","inline-dtype/local_load.hepta","inline-dtype/original_load.hepta"]if label=="cast"else[]):
   data=read(root/name);support.append(put("donor-proofs/"+label+"/"+name,data))
  donors[label]={"source":spec,"after":S["after"],"client_after":S["client_after"],"changed_functions":names,"new_functions":news,"changed_or_added_units":units,"support":support}
 assert len(changed)==13 and len(added)==30 and client_current is not None
 # Only the three new numeric history functions are regrouped. No original
 # owner, function body, ABI, call instruction or CFG is rewritten here.
 history_unit="layernorm_inplace_history_r46_v1";target_unit=q["history_target"]
 assert target_unit=="hardsigmoid_inplace_r46_v1"
 hp=up+"units/"+history_unit+".hepta";tp=up+"units/"+target_unit+".hepta"
 assert hp not in base and tp in base and hp in unit_delta and tp in unit_delta
 history_raw=sources[hp];target_raw=sources[tp];hparse=bm.parse_source(history_raw,unit=True);tparse=bm.parse_source(target_raw,unit=True)
 assert set(hparse["definitions"])=={"layernorm_inplace_capture32_r46_v1","layernorm_inplace_history_capture32_r46_v1","layernorm_inplace_snapshot32_r46_v1"}
 assert len(tparse["definitions"])==11 and not(set(hparse["definitions"])&set(tparse["definitions"]))
 local={**tparse["definitions"],**hparse["definitions"]}
 whole=bm.parse_source(runtime)["definitions"];support={n:b for e,raw,parsed in rows0 if e["name"]in bm.SUPPORT for n,b in parsed["definitions"].items()};allb={**support,**whole}
 for n,b in local.items():assert whole[n]==b
 needed={x.decode()for b in local.values()for x in bm.CALL.findall(b)}-set(local)
 imports=sorted(needed)
 assert len(imports)==44 and len(local)==14 and not(set(imports)&set(local)) and len(imports)+len(local)<=B["limits"]["functions"]
 prefix=target_raw.split(b"\n",1)[0]+b"\nexports("+",".join(sorted(local)).encode()+b")\n"
 for n in imports:
  h=bm.HEADER.match(allb[n]);prefix+=b"fn "+h[1]+b"("+h[2]+b") -> ("+h[3]+b") effects("+h[4]+b") external()\n"
 combined_unit=prefix+b"".join(local.values());cparse=bm.parse_source(combined_unit,unit=True)
 assert cparse["definitions"]==local and set(cparse["imports"])==set(imports)
 assert pin(combined_unit)==q["expected_target_unit"],("readonly-rendered-unit mismatch",pin(combined_unit),q["expected_target_unit"])
 hdelta=unit_delta[hp];tdelta=unit_delta[tp];assert tdelta["donor"]=="numeric"and tdelta["before"]is not None
 unit_delta[hp]={"donor":"relayout","donors":["numeric"],"before":None,"after":None,"donor_versions":{"numeric":hdelta["after"],"cast":None},"entire_unit_restored_for_numeric_inverse":True}
 unit_delta[tp]={"donor":"shared","donors":["numeric"],"before":tdelta["before"],"after":payload("units/combined/"+P(tp).name,combined_unit),"donor_versions":{"numeric":tdelta["after"],"cast":tdelta["before"]},"whole_function_bodies_preserved":True}
 sources.pop(hp);sources[tp]=combined_unit;entry_source.pop(hp);entry_source[tp]["sha256"]=pin(combined_unit)["sha256"];entry_source[tp].pop("expected_object_sha256",None)
 owner_moves=[]
 for n in hparse["definitions"]:
  assert added[n]["owner"]==history_unit and added[n]["donor"]=="numeric"
  added[n]["donor_owner"]=history_unit;added[n]["owner"]=target_unit;owner_moves.append({"function":n,"from":history_unit,"to":target_unit,"whole_body":pin(local[n]),"existed_in_fourway_base":False})
 layout_pin=put("NEW_HELPER_UNIT_LAYOUT.json",enc({"history_unit_removed_only_from_combined":hp,"target":tp,"moved_new_functions":owner_moves,"original_target":pin(target_raw),"original_history":pin(history_raw),"combined_target":pin(combined_unit),"target_definitions":len(local),"target_imports":len(imports),"target_signatures":len(local)+len(imports),"signature_remaining":B["limits"]["functions"]-len(local)-len(imports),"source_bytes_remaining":B["limits"]["source_bytes"]-len(combined_unit),"import_names":imports,"full_function_bytes_and_CFG_and_call_instructions_preserved":True,"all4297_original_owners_unchanged":True,"whole_donor_unit_versions_preserved":True,"native_objects_and_relocations_require_actual_cold_build":True,"independent_readonly_review":q["layout_review"]}))
 # Apply the separately bound ordinary F32 affine repair, preserving the
 # complete previous combined source and both independent donor versions.
 prev_spec=q["previous_combined"];Prev=json.loads(read(prev_spec["path"],prev_spec));previous=tree(Prev["candidate"],Prev["after"]);previous_client=tree(Prev["client14"],Prev["client_after"])
 assert runtime==previous[rn] and client_current==previous_client
 assert {n:b for n,b in sources.items()if n not in(rn,mn)}=={n:b for n,b in previous.items()if n not in(rn,mn)}
 A=json.loads(read(q["affine"]["path"],q["affine"]));assert A["source"]==prev_spec and A["status"]=="PASS_FUNCTION_SOURCE_ONLY"and A["changed_count"]==2
 assert set(A["functions"])=={"layernorm_forward_row32_r46_v1","layernorm_forward_r46_v1"}
 put("affine-donor/DELTA.json",read(q["affine"]["path"],q["affine"]))
 previous_functions={};previous_units={}
 for n,d in A["functions"].items():
  before=read(d["before"]["path"],d["before"]);after=read(d["after"]["path"],d["after"]);assert before==old[n]and n not in changed and d["owner"]==own0[n]=="layernorm_math_r46_v1"
  exact=before
  for part in d["deltas"]:assert part["count"]==1;exact=one(exact,part["before"].encode(),part["after"].encode())
  assert exact==after and bm.signature(bm.HEADER.match(before))==bm.signature(bm.HEADER.match(after))
  changed[n]={"donor":"affine","owner":own0[n],"before":payload("functions/before/"+n+".hepta",before),"after":payload("functions/after/"+n+".hepta",after),"whole_function_inverse":True,"complete_proposal":q["affine"]}
  previous_functions[n]={"before":changed[n]["before"],"after":changed[n]["after"]}
  runtime=one(runtime,before,after)
 assert len(changed)==15 and len(added)==30
 for n,e in A["unchanged_helpers"].items():assert read(e["path"],e)==bm.parse_source(runtime)["definitions"][n]
 mp=up+"units/layernorm_math_r46_v1.hepta";assert sources[mp]==previous[mp]
 before_math=sources[mp];math_parsed=bm.parse_source(before_math,unit=True);after_defs=bm.parse_source(runtime)["definitions"];local={n:after_defs[n]for n in math_parsed["definitions"]}
 assert len(local)==19 and all(local[n]==b for n,b in math_parsed["definitions"].items()if n not in A["functions"])
 needed={x.decode()for b in local.values()for x in bm.CALL.findall(b)}-set(local);allb={**support,**after_defs}
 assert needed==set(math_parsed["imports"])|{"fmaf","tensor_dtype"}
 prefix=before_math.split(b"\n",1)[0]+b"\nexports("+",".join(sorted(local)).encode()+b")\n"
 for n in sorted(needed):
  h=bm.HEADER.match(allb[n]);prefix+=b"fn "+h[1]+b"("+h[2]+b") -> ("+h[3]+b") effects("+h[4]+b") external()\n"
 after_math=prefix+b"".join(local.values());ap=bm.parse_source(after_math,unit=True);assert ap["definitions"]==local and set(ap["imports"])==needed and len(local)+len(needed)==65
 md=unit_delta[mp];assert md["donor"]=="numeric"and md["before"]is not None
 previous_units[mp]=md["after"]
 unit_delta[mp]={"donor":"shared","donors":["numeric","affine"],"before":md["before"],"after":payload("units/affine/"+P(mp).name,after_math),"donor_versions":{"numeric":md["after"],"cast":md["before"]},"complete_affine_whole_unit_inverse":True}
 sources[mp]=after_math;entry_source[mp]["sha256"]=pin(after_math)["sha256"];entry_source[mp].pop("expected_object_sha256",None)
 affine_unit=put("AFFINE_UNIT_DELTA.json",enc({"proposal":q["affine"],"unit":mp,"before":pin(before_math),"after":pin(after_math),"definitions":len(local),"imports":len(needed),"signatures":len(local)+len(needed),"new_imports":["fmaf","tensor_dtype"],"full_original_helper_bodies_unchanged":True,"old_function_owners_and_ABIs_preserved":True,"previous_unit":previous_units[mp]}))
 # Replay only the independently qualified strict Parameter leaf deltas.
 # The complete kind65 functions remain the donors for local/workspace edits.
 PD=json.loads(read(q["parameter_derivation"]["path"],q["parameter_derivation"]));PS=json.loads(read(q["parameter_source"]["path"],q["parameter_source"]))
 assert set(PD["changed_functions"])=={"normalization_activation_local32_r46_v1","normalization_activation_workspace32_r46_v1"}and len(PD["new_functions"])==1
 assert PD["generic_guards_unchanged"]and PD["no_descriptor_writes"]
 for name,e in q["parameter_qualification"].items():
  Q=json.loads(read(e["path"],e))
  if name=="cold":assert Q["status"]=="PASS_NATIVE_BUILD_ONLY"
  else:assert Q["cases"]==Q["passed"]==Q["owner_and_fresh_replay"]==(160 if name=="joint160"else 32)
 pd_runtime=read(PS["runtime"]["path"],PS["runtime"]);pd_defs=bm.parse_source(pd_runtime)["definitions"]
 current=bm.parse_source(runtime)["definitions"];parameter_proofs={};parameter_added=[];KD=json.loads(read(q["kind65_delta"]["path"],q["kind65_delta"]))
 for n,d in PD["changed_functions"].items():
  donor_before=read(d["before"]["path"],d["before"]);donor_after=read(d["after"]["path"],d["after"]);check=donor_before
  for a,b in d["deltas"]:check=one(check,a.encode(),b.encode())
  assert check==donor_after and pd_defs[n]==donor_after
  assert n in added and added[n]["donor"]=="cast"and added[n]["owner"]==d["owner"]
  before=current[n];after=before;actual_deltas=copy.deepcopy(d["deltas"])
  kd=KD["changed"][n];assert read(kd["before"]["path"],kd["before"])==donor_before and read(kd["after"]["path"],kd["after"])==before
  if n=="normalization_activation_workspace32_r46_v1":
   assert actual_deltas[0][0]=="  branch v21 empty() existing(s,node,v1,v4)\n"and actual_deltas[0][1]=="  branch v21 empty() leaf_empty_candidate(s,node,v1,v4,v13)\n"
   actual_deltas[0]=[text.replace("branch v21 ","branch v24 ",1)for text in actual_deltas[0]]
   assert pin(before)==dict(bytes=1209,sha256="4b8b597ce227962e64159c6ef824483d436c55d25fdcaaa16235ca786999db54")
  for a,b in actual_deltas:after=one(after,a.encode(),b.encode())
  assert bm.signature(bm.HEADER.match(before))==bm.signature(bm.HEADER.match(after))
  undo=after
  for a,b in reversed(actual_deltas):undo=one(undo,b.encode(),a.encode())
  assert undo==before
  old_payload=added[n]["body"];assert read(O/"source-increment"/old_payload["file"],old_payload)==before
  after_payload=payload("functions/parameter-after/"+n+".hepta",after)
  added[n]["body"]=after_payload;added[n]["donor_versions"]={"cast":old_payload};added[n]["parameter_derivation"]=q["parameter_derivation"]
  previous_functions[n]={"before":old_payload,"after":after_payload};runtime=one(runtime,before,after)
  parameter_proofs[n]={"fourway_before":old_payload,"fourway_after":after_payload,"kind64_donor_before":payload("parameter-donor/before/"+n+".hepta",donor_before),"kind64_donor_after":payload("parameter-donor/after/"+n+".hepta",donor_after),"exact_kind64_deltas":d["deltas"],"exact_fourway_deltas":actual_deltas,"fourway_selector_binding":q["kind65_delta"],"complete_fourway_and_kind64_function_inverses":True,"all_other_kind64_kind65_selectors_preserved":True}
 for n,d in PD["new_functions"].items():
  before=read(d["before"]["path"],d["before"]);after=read(d["after"]["path"],d["after"]);assert n not in current and before==current[d["donor_name"]]
  exact=before
  for a,b in d["deltas"]:exact=one(exact,a.encode(),b.encode())
  assert exact==after and pd_defs[n]==after
  bp=payload("functions/new/"+n+".hepta",after);added[n]={"donor":"parameter","owner":d["owner"],"body":bp};new_order.append(n);runtime+=after;parameter_added.append(bp)
  parameter_proofs[n]={"complete_original_donor":payload("parameter-donor/before/"+d["donor_name"]+".hepta",before),"after":bp,"exact_deltas":d["deltas"],"complete_donor_inverse":True,"production_body_equals_qualified_kind64_body":True}
 assert len(changed)==15 and len(added)==31
 lowp=up+"units/normalization_activation_interop_low_r46_v1.hepta";assert sources[lowp]==previous[lowp]
 low_before=sources[lowp];lp=bm.parse_source(low_before,unit=True);newdefs=bm.parse_source(runtime)["definitions"];loc={n:newdefs[n]for n in lp["definitions"]}
 for n in PD["new_functions"]:loc[n]=newdefs[n]
 needed={x.decode()for b in loc.values()for x in bm.CALL.findall(b)}-set(loc);allb={**support,**newdefs}
 prefix=low_before.split(b"\n",1)[0]+b"\nexports("+",".join(sorted(loc)).encode()+b")\n"
 for n in sorted(needed):
  h=bm.HEADER.match(allb[n]);prefix+=b"fn "+h[1]+b"("+h[2]+b") -> ("+h[3]+b") effects("+h[4]+b") external()\n"
 low_after=prefix+b"".join(loc.values());parsed_low=bm.parse_source(low_after,unit=True)
 assert parsed_low["definitions"]==loc and set(parsed_low["imports"])==needed and len(loc)+len(needed)<=B["limits"]["functions"]
 ld=unit_delta[lowp];assert ld["donor"]=="cast"and ld["before"]is None;previous_units[lowp]=ld["after"]
 unit_delta[lowp]={"donor":"shared","donors":["cast","parameter"],"before":None,"after":payload("units/parameter/"+P(lowp).name,low_after),"donor_versions":{"cast":ld["after"],"numeric":None},"complete_original_cast_unit_inverse":True}
 sources[lowp]=low_after;entry_source[lowp]["sha256"]=pin(low_after)["sha256"];entry_source[lowp].pop("expected_object_sha256",None)
 parameter_report=put("PARAMETER_DERIVATION.json",enc({"source":q["parameter_source"],"original_derivation":q["parameter_derivation"],"functions":parameter_proofs,"unit":lowp,"unit_before":pin(low_before),"unit_after":pin(low_after),"definitions":len(loc),"imports":len(needed),"signatures":len(loc)+len(needed),"whole_generic_guards_unchanged":True,"all_previous_kind64_kind65_selectors_preserved":True,"behavior_qualification_not_transferred":True}))
 sources[rn]=runtime;parsed=bm.parse_source(runtime);assert parsed["functions"]==4328
 M=copy.deepcopy(m0);M.pop("expected_native_sha256",None);M["name"]="hardswish_combined_precision_numeric_cast_affine_parameter_r46_v3";M["runtime"]={"path":"runtime.hepta","sha256":pin(runtime)["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")}}
 for i,e in enumerate(M["units"]):
  path=up+e["path"]
  if path in entry_source:M["units"][i]=entry_source[path]
 for label in q["donors"]:
  for path in donors[label]["changed_or_added_units"]:
   if path not in base and path in entry_source:M["units"].insert(len(M["units"])-1,entry_source[path])
 assert len(M["units"])==64 and len({e["name"]for e in M["units"]})==64
 sources[mn]=enc(M);manifests["combined"]=payload("manifests/combined.json",sources[mn])
 after={n:pin(b)for n,b in sources.items()};assert len(after)==82
 # Only the two source-kind conditions are added to the existing complete
 # Hardswish client method; all 321/577 branches remain byte-identical.
 CS=json.loads(read(q["client_source"]["path"],q["client_source"]));assert CS["native_source"]==prev_spec and CS["native_source_unchanged"]and CS["whole14_client_inverse"]
 new_client=tree(CS["client14"],CS["client_after"]);assert tree(CS["reverse_client"],CS["client_before"])==client_current
 D=json.loads(read(CS["method_delta"]["path"],CS["method_delta"]));cb=read(D["before"]["path"],D["before"]);ca=read(D["after"]["path"],D["after"]);cm=cb
 for x in D["exact_changes"]:cm=one(cm,x["before"].encode(),x["after"].encode())
 assert cm==ca and len(D["exact_changes"])==2 and D["complete_hardswish321_577_guards_preserved"]
 assert one(client_current["heptatorch/_tensor.py"],cb,ca)==new_client["heptatorch/_tensor.py"]
 assert all(new_client[n]==client_current[n]for n in client_current if n!="heptatorch/_tensor.py")
 cq=json.loads(read(q["client_qualification"]["path"],q["client_qualification"]));assert cq["cases"]==32 and cq["passed"]==24 and cq["owner_and_fresh_replay"]==32
 original_numeric_client=client_current;client_current=new_client
 cp_before=payload("client/before/_tensor.py",base_client["heptatorch/_tensor.py"]);cp_numeric=payload("client/donor-numeric/_tensor.py",original_numeric_client["heptatorch/_tensor.py"]);cp_after=payload("client/after/_tensor.py",client_current["heptatorch/_tensor.py"])
 cd={"heptatorch/_tensor.py":{"before":cp_before,"after":cp_after,"donor_versions":{"numeric":cp_numeric,"cast":cp_before},"scope":"Retain numeric F32 Softmax/LogSoftmax tags 276/277 repair, then admit true source leaf tags 512 and 6 across cast output dtypes using exactly two conditions. Hardswish 321/577, all other tags and native checks are preserved.","complete_inverse":True,"source_kind_method_delta":CS["method_delta"],"source_kind_qualification":q["client_qualification"]}}
 previous_composition={"source":prev_spec,"after":Prev["after"],"client_after":Prev["client_after"],"functions":previous_functions,"added_after_previous":parameter_added,"manifest":payload("manifests/previous-combined.json",previous[mn]),"unit_versions":previous_units,"client_versions":{"heptatorch/_tensor.py":cp_numeric}}
 previous_undo=dict(sources);previous_undo[mn]=previous[mn]
 for n,d in previous_functions.items():previous_undo[rn]=one(previous_undo[rn],read(O/"source-increment"/d["after"]["file"],d["after"]),read(O/"source-increment"/d["before"]["file"],d["before"]))
 for e in parameter_added:
  eb=read(O/"source-increment"/e["file"],e);assert previous_undo[rn].count(eb)==1;previous_undo[rn]=previous_undo[rn].replace(eb,b"",1)
 for path,e in previous_units.items():previous_undo[path]=read(O/"source-increment"/e["file"],e)
 assert previous_undo==previous and original_numeric_client==previous_client

 inc={"schema":"heptatorch.hardswish.combined-increment.r46.v1","parent":q["base"],"runtime_path":rn,"manifest_path":mn,"base_after":B["after"],"after":after,"client_before":B["client_after"],"client_after":{n:pin(b)for n,b in client_current.items()},"changed_functions":changed,"new_functions":added,"new_order":new_order,"unit_deltas":unit_delta,"manifests":manifests,"client_delta":cd,"previous_composition":previous_composition,"affine_unit_delta":affine_unit,"parameter_derivation":parameter_report,"donors":donors,"functions":4328,"units":64,"source_files":82,"cold_processes_expected":65,"limits":B["limits"],"native_or_tests_run":False,"numeric_diagnostic_local_preserved_as_complete_base_derivative":True,"cast_generic_local_preserved_as_separate_function":True,"new_helper_unit_layout":layout_pin,"new_helper_owner_moves":owner_moves}
 ip=put("source-increment/INCREMENT.json",enc(inc));recon=put("source-increment/RECONSTRUCT.py",q["reconstruction_program"].encode())
 readme="""# Hardswish combined HIA source increment

This increment composes the independently qualified Hardswish cast component with the Hardswish LayerNorm history, Saved diagnostics, and Welford precision successor against the exact fourway 80-file source and 14-file client.

    python3 -I -B -S RECONSTRUCT.py --base /absolute/fourway/candidate --client /absolute/fourway/client14 --output /absolute/fresh-output

The reconstruction writes all 82 combined source files and 14 client files. It restores the complete common 80-source/14-client base and both complete independent donor source/client trees, including the numeric history unit that is regrouped only in the combined tree. Fifteen original functions change, 31 functions are added, and all 4,297 original owners and ABIs remain fixed.

Only the three entirely new numeric history helpers are placed in hardsigmoid_inplace_r46_v1; no original function changes owner. Their full function bodies, CFGs, ABIs and call instructions are copied unchanged. The combined image keeps the original 64-object and all other 13 compile limits. The numeric Saved local validator remains a complete separate base derivative. The shared row release function contains both independently reversible entry deltas, with both original donor versions retained.

The client combines the numeric Saved tags 276/277 correction and exactly two source leaf tag 512/6 conditions, retaining all Hardswish tag distinctions. Complete base, numeric and cast client inverses are reconstructed. Thirteen other client files stay byte-identical. The ordinary F32 LayerNorm repair preserves the complete original two operations when the bias handle is absent, including the tracked core, and uses the complete existing fmaf helper when a real bias is present for final affine rounding and computes the tracked main value from the original x/weight/bias, preserving all real core/main graph nodes and the original F64 affine copy path. The strict Parameter leaf repair replays only the two precise workspace/local deltas over the actual Hardswish-capable functions and derives the complete new leaf header from the unchanged original dense header. All other kind64/kind65 selectors stay unchanged. The complete previous combined 82-source/14-client tree is also reconstructed.

This artifact proves source composition and reconstruction only. The combined native image must independently complete its 65 cold processes and original frozen Hardswish 160/32 populations. Standalone donor scores are never added to claim combined behavior. The separate high-rank F64 72-case audit remains open; the stopped geometry and VM research is not resumed.
"""
 put("source-increment/README.md",readme.encode())
 argv=["/usr/bin/python3","-I","-B","-S",recon["path"],"--base",B["candidate"],"--client",B["client14"],"--output",str(O/"reconstructed")]
 process=subprocess.run(argv,capture_output=True,timeout=100,env={"PATH":""});pp=put("RECONSTRUCTION_PROCESS.json",enc({"argv":argv,"exit_code":process.returncode,"stdout":put("reconstruction.stdout",process.stdout),"stderr":put("reconstruction.stderr",process.stderr),"stdout_EOF":True,"stderr_EOF":True}));assert process.returncode==0 and not process.stderr,process.stderr.decode(errors="replace")
 rr=json.loads(process.stdout)["report"];R=json.loads(read(rr["path"],rr));C=P(R["candidate"]);assert tree(C,after)==sources and tree(R["client14"],inc["client_after"])==client_current
 assert R["previous_composition_inverse"]and tree(R["previous_composition_inverse"]["source"],Prev["after"])==previous and tree(R["previous_composition_inverse"]["client14"],Prev["client_after"])==previous_client
 for label,target in [("base",{"after":B["after"],"client_after":B["client_after"]}),*donors.items()]:
  rev=R["donor_inverses"][label];tree(rev["source"],target["after"]);tree(rev["client14"],target["client_after"])
 _,rows,summary=bm.check_sources(M,C/up,read);owners={n:e["name"]for e,b,p in rows if e["name"]not in bm.SUPPORT for n in p["definitions"]};assert all(owners[n]==o for n,o in own0.items())and bm.LIMITS==B["limits"]
 defs=bm.parse_source(sources[rn])["definitions"];assert set(defs)==set(old)|set(added)
 # Recompute the actual full declared import DAG after rendering, including
 # support modules. This is an ordinary source/link dependency check.
 allowners={n:e["name"]for e,b,parsed in rows for n in parsed["definitions"]}
 dependencies={}
 for e,raw,parsed in rows:
  assert all(n in allowners for n in parsed["imports"]),("unresolved import owner",e["name"])
  dependencies[e["name"]]=sorted({allowners[n]for n in parsed["imports"]if allowners[n]!=e["name"]})
 order=[];active=[];visited=set()
 def visit(u):
  if u in visited:return
  assert u not in active,("unit dependency cycle",active+[u])
  active.append(u)
  for dep in dependencies[u]:visit(dep)
  active.pop();visited.add(u);order.append(u)
 for u in dependencies:visit(u)
 assert len(order)==64 and len(visited)==64
 graph_pin=put("ACTUAL_UNIT_IMPORT_DAG.json",enc({"units":64,"definitions":len(defs),"dependencies":dependencies,"dependency_first_order":order,"acyclic":True,"whole_function_relayout_preserved":True,"old_owners_moved":0,"new_helper_moves":owner_moves,"layout_source_review":q["layout_review"]}))
 for n in old:
  assert bm.signature(bm.HEADER.match(old[n]))==bm.signature(bm.HEADER.match(defs[n]))
  if n not in changed:assert old[n]==defs[n]
 external=sum(sum(t.decode()in p["imports"]for t in bm.CALL.findall(body))for e,b,p in rows for body in p["definitions"].values())
 ownership={"old_owners_preserved":True,"old_ABIs_preserved":True,"old_function_count":len(old),"old_changed":len(changed),"old_unchanged":len(old)-len(changed),"added_function_owners":{n:owners[n]for n in added},"unit_signatures":{e["name"]:len(p["definitions"])+len(p["imports"])for e,b,p in rows}}
 op=put("OWNERSHIP.json",enc(ownership));finish()
 report={"schema":"heptatorch.hardswish.combined-source.r46.v1","status":"PASS_SOURCE_ONLY","parent":q["base"],"donors":q["donors"],"intake":intake_pin,"candidate":str(C),"client14":R["client14"],"before":B["after"],"after":after,"client_before":B["client_after"],"client_after":inc["client_after"],"functions":4328,"unit_count":64,"source_files":82,"cold_processes_expected":65,"external_calls_before":B["external_calls_after"],"external_calls_after":external,"limits":B["limits"],"changed_functions":{n:{**r,"before":{"path":str(O/"source-increment"/r["before"]["file"]),**{k:r["before"][k]for k in("bytes","sha256")}},"after":{"path":str(O/"source-increment"/r["after"]["file"]),**{k:r["after"][k]for k in("bytes","sha256")}}}for n,r in changed.items()},"new_functions":{n:{"donor":r["donor"],"owner":r["owner"],"body":{"path":str(O/"source-increment"/r["body"]["file"]),**{k:r["body"][k]for k in("bytes","sha256")}}}for n,r in added.items()},"runtime":{"path":str(C/rn),**pin(runtime)},"manifest":{"path":str(C/mn),**pin(sources[mn])},"source_increment":ip,"reconstruction_entry":recon,"reconstruction":rr,"reconstruction_process":pp,"donor_proofs":proofs,"donor_inverses":R["donor_inverses"],"previous_composition":prev_spec,"previous_composition_inverse":R["previous_composition_inverse"],"affine_delta":q["affine"],"affine_unit_delta":affine_unit,"parameter_derivation":parameter_report,"parameter_source":q["parameter_source"],"source_kind_client":q["client_source"],"source_kind_client_qualification":q["client_qualification"],"reverse_parent":R["donor_inverses"]["base"]["source"],"reverse_client":R["donor_inverses"]["base"]["client14"],"ownership":op,"complete80_parent_inverse":True,"complete14_client_inverse":True,"complete13_client_unchanged":True,"complete14_client_unchanged":False,"client_changed":cd,"whole_runtime_inverse":True,"whole_manifest_inverse":True,"whole_function_inverse":True,"all4297_parent_functions_accounted":True,"all_existing_owners_unchanged":True,"all_existing_ABIs_preserved":True,"all14limits_unchanged":True,"numeric_diagnostic_local_preserved_as_complete_base_derivative":True,"shared_row_and_inline":sr,"new_helper_unit_layout":layout_pin,"new_helper_owner_moves":owner_moves,"actual_unit_import_dag":graph_pin,"summary":summary,"all_inputs":put("ALL_INPUTS.json",enc(watch)),"stopped_geometry_task_resumed":False,"behavior_qualified":False,"qualification_transferred":False,"hardswish_included":True,"full_pytorch_rewrite_complete":False}
 sp=put("SOURCE_PROOF.json",enc(report));print(json.dumps({"source":sp,"increment":ip,"entry":recon,"candidate":str(C),"client14":R["client14"],"functions":4328,"units":64,"processes":65,"source_files":82,"external_calls":external,"complete_donor_inverses":True},sort_keys=True),flush=True)
except BaseException as e:
 fp=put("FAILURE.json",enc({"error":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}));print(json.dumps({"failure":fp},sort_keys=True),flush=True);raise
