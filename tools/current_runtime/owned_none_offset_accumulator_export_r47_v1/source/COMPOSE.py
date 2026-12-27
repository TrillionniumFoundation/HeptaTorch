"""Exact None/opcode117 composition and independent same-block u64 proof."""
import ast,base64,hashlib,json,re,sys,types,zlib
RR="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json";P="tools/current_runtime/source/"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def mod(read,n,e):
 m=types.ModuleType(n);m.__file__=e["path"];sys.modules[n]=m;exec(compile(read(e),e["path"],"exec"),m.__dict__);return m
def unzip(read,e):
 d=zlib.decompressobj();b=d.decompress(read(e["file"]));b+=d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)==e["decoded"];return json.loads(b)
def compose(read,q):
 NH=json.loads(read(q["none_handoff"]));EH=json.loads(read(q["export_handoff"]))
 NI=json.loads(read(NH["source_index"]));EI=json.loads(read(EH["source_index"]));BI=json.loads(read(q["common_index"]))
 assert NI["parent_index"]==EI["parent_index"]==q["common_index"]
 indices=dict(base=BI,none=NI,export117=EI)
 data={k:{g:{n:read(e)for n,e in I[g].items()}for g in("source82","client14","canonical_client14")}for k,I in indices.items()}
 base,N,E=(data[k]["source82"]for k in("base","none","export117"))
 M=mod(read,"none117_frozen_builder",NI["source82"]["tools/current_runtime/build.py"])
 assert base["tools/current_runtime/build.py"]==N["tools/current_runtime/build.py"]==E["tools/current_runtime/build.py"]
 assert M.LIMITS==BI["limits"]==NI["limits"]==EI["limits"]and len(M.LIMITS)==14
 parsed={k:M.parse_source(v["source82"][RR])for k,v in data.items()}
 for k,I in indices.items():
  assert len(data[k]["source82"])==82 and len(data[k]["client14"])==len(data[k]["canonical_client14"])==14
  assert all(parsed[k][n]==I[n]for n in("functions","blocks","instructions"))and I["unit_count"]==64
 assert parsed["base"]["signatures"]==parsed["none"]["signatures"]==parsed["export117"]["signatures"]
 bd,nd,ed=(parsed[k]["definitions"]for k in("base","none","export117"));assert set(bd)==set(nd)==set(ed)and len(bd)==4444
 owners={}
 for row in json.loads(base[MR])["units"]:
  o=P+row["path"]
  for n in M.parse_source(base[o],unit=True)["definitions"]:owners.setdefault(n,[]).append(o)
 nc={n for n in bd if bd[n]!=nd[n]};ec={n for n in bd if bd[n]!=ed[n]}
 assert nc==set(NH["changed_functions"])and ec=={"sd_accumulator_command","sd_accumulator_variable"}and not nc&ec
 assert all(len(owners[n])==1 for n in nc|ec)
 NR={n:dict(owner=owners[n][0],before=bd[n],after=nd[n])for n in sorted(nc)}
 ER={n:dict(owner=owners[n][0],before=bd[n],after=ed[n])for n in sorted(ec)}
 F=json.loads(read(EH["whole_functions"]));mi=json.loads(read(EH["manifest_inverse"]));assert set(F)==ec
 for n,r in ER.items():
  x=F[n];assert r["owner"]==x["owner"]and r["before"]==base64.b64decode(x["whole_before_base64"],validate=True)and r["after"]==base64.b64decode(x["whole_after_base64"],validate=True)
  assert pin(r["before"])==x["before"]and pin(r["after"])==x["after"]
 assert mi["before_utf8"].encode()==base[MR]and mi["after_utf8"].encode()==E[MR]
 imports={o:[v.encode()for v in ds]for o,ds in mi["added_imports"].items()};assert set(imports)=={P+"units/scan3920v1_27.hepta"}and sum(map(len,imports.values()))==4
 def manifest(src,name):
  out=dict(src);m=json.loads(src[MR]);r=M.parse_source(src[RR]);m["name"]=name;m["runtime"].update(sha256=pin(src[RR])["sha256"],**{k:r[k]for k in("functions","blocks","instructions")})
  for row in m["units"]:row["sha256"]=pin(src[P+row["path"]])["sha256"]
  out[MR]=M.json_bytes(m);return out
 def overlay(src,rows,im,name,reverse=False):
  out=dict(src)
  if reverse:
   for o,ds in im.items():
    for d in ds:assert out[o].count(d)==1;out[o]=out[o].replace(d,b"",1)
  for n,r in rows.items():
   b,a=(r["after"],r["before"])if reverse else(r["before"],r["after"])
   for o in(RR,r["owner"]):assert out[o].count(b)==1,(n,o);out[o]=out[o].replace(b,a,1)
  if not reverse:
   for o,ds in im.items():
    for d in ds:assert d not in out[o]
    at=out[o].index(b"\nfn ")+1;out[o]=out[o][:at]+b"".join(ds)+out[o][at:]
  return manifest(out,name)
 names={k:json.loads(d["source82"][MR])["name"]for k,d in data.items()}
 assert overlay(base,NR,{},names["none"])==N and overlay(N,NR,{},names["base"],True)==base
 assert overlay(base,ER,imports,names["export117"])==E and overlay(E,ER,imports,names["base"],True)==base
 name=names["base"]+"_none_offset_complete_accumulator_export_r47_v1"
 inter=overlay(N,ER,imports,name);assert inter==overlay(E,NR,{},name)
 assert overlay(inter,ER,imports,names["none"],True)==N and overlay(inter,NR,{},names["export117"],True)==E
 clients={g:dict(data["none"][g])for g in("client14","canonical_client14")}
 assert all(data["export117"][g]==data["base"][g]for g in clients)
 for g in clients:
  assert set(clients[g])==set(data["base"][g])
  for n,b in clients[g].items():ast.parse(b,n)
 CV=mod(read,"none117_original_independent_literal_verifier",q["constant_verifier"]);CT=mod(read,"none117_original_literal_transform",q["constant_transform"])
 prior=unzip(read,NH["complete_composition_proof"]);assert prior["removed_constants"]==465 and set(prior["full_functions"])==nc
 for n,r in prior["full_functions"].items():assert r["whole_root_before_utf8"].encode()==bd[n]and r["whole_final_utf8"].encode()==nd[n]
 assert len(prior["selected_const_whole_functions"])==127
 for n,r in prior["selected_const_whole_functions"].items():
  b,a=r["before"].encode(),r["after"].encode();assert a==nd[n]
  assert CV.verify_function(b,a,M.parse_source(N[r["owner"]],unit=True)["signatures"])==prior["constant_proofs"][n]
 generator=read(q["constant_generator"]);t=ast.parse(generator);lines=generator.decode().splitlines(keepends=True);env=dict(re=re);gcode={}
 for n in("block_parts","dedup"):
  ns=[v for v in t.body if isinstance(v,ast.FunctionDef)and v.name==n];assert len(ns)==1;v=ns[0];s="".join(lines[v.lineno-1:v.end_lineno]);gcode[n]=dict(whole_utf8=s,pin=pin(s.encode()));exec(compile(s,q["constant_generator"]["path"],"exec"),env)
 idi=M.parse_source(inter[RR])["definitions"];assert set(idi)==set(bd)
 for n in set(bd)-nc-ec:assert idi[n]==bd[n]
 excluded=set(q["excluded_functions"]);assert ec<=excluded
 assert {"native_f32_owned_graph_query_r46_v1","capacity_graph_classification_shared_r46_v1","native_f32_graph_lease_r46_v1","native_f32_graph_external_owner_r46_v1","native_f32_graph_arity_r46_v1","rankn_clone_ad_leaf_census"}<=excluded
 census={};candidates={};proofs={};rejected=[]
 for row in json.loads(inter[MR])["units"]:
  o=P+row["path"]
  if row["name"]in M.SUPPORT:continue
  p=M.parse_source(inter[o],unit=True);rows=[]
  for n,b in p["definitions"].items():
   if n in excluded or re.search(q["excluded_name_regex"],n)or len(owners.get(n,[]))!=1 or idi.get(n)!=b:continue
   a=env["dedup"](b)
   if a==b:continue
   try:pr=CV.verify_function(b,a,p["signatures"])
   except AssertionError as e:
    rejected.append(dict(owner=o,name=n,before=pin(b),after=pin(a),reason=str(e)));continue
   assert pr["removed_constants"]>0
   candidates[n]=dict(owner=o,before=b.decode(),after=a.decode(),before_pin=pin(b),after_pin=pin(a));proofs[n]=pr
   rows.append(dict(name=n,removed=pr["removed_constants"],before=pin(b),after=pin(a)))
  census[o]=dict(functions=len(rows),removed=sum(v["removed"]for v in rows),records=rows)
 ranked=sorted((o for o,v in census.items()if v["removed"]),key=lambda o:(-census[o]["removed"],o));chosen=[];removed=0
 for o in ranked:
  chosen.append(o);removed+=census[o]["removed"]
  if removed>=q["minimum_additional_constants"]:break
 assert removed>=q["minimum_additional_constants"]==768
 selected={n:r for n,r in candidates.items()if r["owner"]in chosen};proofs={n:proofs[n]for n in selected}
 assert set(selected).isdisjoint(excluded)and not any(re.search(q["excluded_name_regex"],n)for n in selected)
 final=dict(inter);final[RR]=CT.replace_functions(inter[RR],dict(functions=selected))
 for o in chosen:final[o]=CT.replace_functions(inter[o],dict(functions={n:r for n,r in selected.items()if r["owner"]==o}))
 final=manifest(final,name+"_same_block_u64_reuse")
 inverse=dict(final);inverse[RR]=CT.replace_functions(final[RR],dict(functions=selected),True)
 for o in chosen:inverse[o]=CT.replace_functions(final[o],dict(functions={n:r for n,r in selected.items()if r["owner"]==o}),True)
 assert manifest(inverse,name)==inter
 fd=M.parse_source(final[RR]);assert fd["signatures"]==parsed["base"]["signatures"]and fd["functions"]==4444
 assert fd["blocks"]==NI["blocks"]+EI["blocks"]-BI["blocks"]and fd["instructions"]==NI["instructions"]+EI["instructions"]-BI["instructions"]-removed
 assert {n for n in idi if idi[n]!=fd["definitions"][n]}==set(selected)
 for n in excluded:assert fd["definitions"].get(n)==idi.get(n)
 for o in chosen:
  b=M.parse_source(inter[o],unit=True);a=M.parse_source(final[o],unit=True)
  assert b["signatures"]==a["signatures"]and b["imports"]==a["imports"]and b["exports"]==a["exports"]
 for n,r in selected.items():assert CV.verify_function(r["before"].encode(),r["after"].encode(),M.parse_source(inter[r["owner"]],unit=True)["signatures"])==proofs[n]
 whole={n:dict(owner=owners[n][0],common_utf8=bd[n].decode(),none_utf8=nd[n].decode(),export117_utf8=ed[n].decode(),intermediate_utf8=idi[n].decode(),final_utf8=fd["definitions"][n].decode(),common=pin(bd[n]),none=pin(nd[n]),export117=pin(ed[n]),intermediate=pin(idi[n]),final=pin(fd["definitions"][n]))for n in sorted(nc|ec|set(selected))}
 inverses={n:dict(common=pin(base[n]),none=pin(N[n]),export117=pin(E[n]),intermediate=pin(inter[n]),final=pin(final[n]))for n in base}
 cinv={g:{n:dict(common=pin(data["base"][g][n]),none=pin(clients[g][n]),export117=pin(data["export117"][g][n]),final=pin(clients[g][n]),whole_common_utf8=data["base"][g][n].decode(),whole_final_utf8=clients[g][n].decode())for n in clients[g]}for g in clients}
 fact=dict(status="PASS_NONE117_BOTH_SOURCE82_ORDERS_AND_LITERAL_PROOFS_ONLY",common_index=q["common_index"],none_index=NH["source_index"],export_index=EH["source_index"],original_none_handoff=q["none_handoff"],original_export_handoff=q["export_handoff"],
  both_source82_orders_equal=True,complete_both_source_inverses=True,both_two14_orders_equal=True,all_clients_final_equal_none=True,
  export_function_inverses=EH["whole_functions"],export_manifest_inverse=EH["manifest_inverse"],export_complete_bodies_preserved=True,additional_imports={o:[d.decode()for d in ds]for o,ds in imports.items()},
  original_none_constant_proofs_reexecuted=127,original_none_constants_removed=465,original_none_complete_proof=NH["complete_composition_proof"],
  original_generator=gcode,constant_transform=q["constant_transform"],constant_verifier=q["constant_verifier"],constant_census=census,ineligible_constant_candidates=rejected,
  additional_constant_policy=dict(minimum_removed=768,selection="Minimum number of whole owners in descending independently verified removable-count order; stable pathname tie break.",excluded_functions=sorted(excluded),excluded_name_regex=q["excluded_name_regex"]),
  selected_constant_owners=chosen,selected_constant_functions=selected,additional_constants_removed=removed,additional_constant_proofs=proofs,
  full_functions=whole,complete82_inverse=inverses,complete_two14_inverse=cinv,
  whole_manifests={k:data[k]["source82"][MR].decode()for k in data}|dict(intermediate=inter[MR].decode(),final=final[MR].decode()),
  expected_module_dependencies=EH["module_dependencies"],original14limits=M.LIMITS,compiler_executed=False,native_executed=False)
 return dict(builder=M,source=final,clients=clients,none_source=N,export_source=E,common_source=base,intermediate=inter,fact=fact,index_none=NI,index_export=EI,index_common=BI)
