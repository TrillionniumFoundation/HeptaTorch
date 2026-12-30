def derive(read,packet):
 need(type(packet)is dict and set(packet)=={"request","patch_utf8","prepared_relation_utf8"},"complete logical-not source packet")
 q=packet["request"];need(q==FROZEN,"one immutable logical-not source request")
 patch_raw=packet["patch_utf8"].encode();prepared_raw=packet["prepared_relation_utf8"].encode()
 need(pin(patch_raw)==q["patch"]and pin(prepared_raw)==q["prepared_relation"],"both complete reviewed source proofs")
 patch=parse(patch_raw);prepared=parse(prepared_raw)
 expected_functions={"owned_rankn_adam_geometry","rankn_views_geometry_valid","ranknf64suffix_geometry","tb220_grad_layout","tosgd_momentum_layout","typed_autograd217_gradient_structure","u1524_rankn_leaf_geometry_valid","u1555_rankn_descriptor_valid"}
 complex_functions={"rankn_logical_not_common_tensor","rankn_logical_not_fill","rankn_logical_not_value"}
 copy_functions={"retained_enable","r45_leaf_view_route","scanad3845_basic","retainedlayout_leaf_valid","gradient_get_public","rankn_cast_ad_view_backward_r46_v1","normalization_cast_capture_r46_v1"}
 prefix="source82/tools/current_runtime/source/";runtime=prefix+"runtime.hepta";mp=prefix+"manifest.json";unit=prefix+"units/scan3920v1_00.hepta"
 changed_names=sorted((runtime,mp,unit))
 need(patch["schema"]=="r54.copy112-complex-compact8.eight-whole-functions.v1"and set(patch["functions"])==expected_functions
      and sorted(patch["files"])==changed_names,"exact eight reviewed functions and three source files")
 need(prepared["schema"]=="r54.copy112-complex-compact8.complete110.v1"and prepared["SOURCE_qualified"]is False
      and prepared["native_qualified"]is False and prepared["unchanged_members"]==107 and prepared["changed_members"]==3
      and prepared["unchanged_functions"]==4462 and set(prepared["changed_functions"])==expected_functions,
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
  need(pin(a)==e["before"]and pin(b)==e["after"]and apply_steps(a,e["edits"])==b,"complete function endpoints and inverse")
 need(all(len(e["edits"])==1 for e in patch["functions"].values()),"exact eight complete metadata-block edits")
 need(patch["preserved_complex_functions"]==prepared["preserved_complex_functions"]
      and set(patch["preserved_complex_functions"])==complex_functions
      and patch["complex_three_patch"]==prepared["complex_three_patch"]=={"bytes":198305,"sha256":"6957e178c7540628a4dde74f02f963a1ff5d70495de410b1d19f71561ae79970"},"all three whole complex function preservation witnesses")
 need(patch["preserved_copy_functions"]==prepared["preserved_copy_functions"]
      and set(patch["preserved_copy_functions"])==copy_functions
      and patch["copy_seven_patch"]==prepared["copy_seven_patch"]=={"bytes":503568,"sha256":"c6ed583a153facb0ad09a68b15c1f3266bebaf703b7e962d533f1dca4181e1cc"},"complete reviewed seven-copy preservation witnesses")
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
 need(parent["schema"]=="r54.copy112-complex-logical-not.complete110-materialization-proof.v1"
      and parent["status"]=="PASS_COMPLETE110_SOURCE_PREPARATION_ONLY"and parent["all_outputs_whole_readback"]is True
      and parent["source_members"]==110 and parent["changed_members"]==3 and parent["unchanged_members"]==107
      and parent["original64_gate_executed"]is True and parent["original_limits"]==q["limits"]
      and parent["whole_reads"]==230 and len(parent["whole_input_rows"])==115 and len(parent["runtime_input_readback"])==345,
      "entire actual three-file complex-plus-copy parent materialization")
 need(parent["source_index"]==q["source_index"]and parent["origin_index"]==q["origin_index"]
      and parent["member_path_map"]==q["member_map"]and parent["derivation"]==q["parent_source_relation"],"all four actual parent bindings")
 need(parent["models_executed"]is False and parent["source_compiler_linker_native_executed"]is False
      and all(parent[k]is None for k in("full_SOURCE_admission","full_PyTorch_qualification")),"no qualification inherited from parent materialization")
 need(composition["schema"]=="r54.copy112-complex-logical-not.complete110-source-relation.v1"
      and composition["status"]=="PASS_COMPLETE110_SOURCE_RELATION_ONLY"and composition["members"]==mapping["members"]
      and composition["all110_reverse_equal"]is True and composition["all107_unchanged"]is True
      and composition["all28_client_bytes_unchanged"]is True and composition["unchanged_function_count"]==4467
      and set(composition["actual_changed_functions"])==complex_functions
      and composition["preserved_copy_functions"]==patch["preserved_copy_functions"]
      and ident(composition["patch"])==patch["complex_three_patch"]
      and parent["output_rows"]["PATCH_WITH_WHOLE_INVERSES.json"]==composition["patch"]
      and composition["current_summary"]==prepared["baseline"]and composition["original_limits"]==q["limits"]
      and composition["native_executed"]is False and composition["full_SOURCE_admission"]is None,
      "complete actual complex-plus-copy source relation and original populations")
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
 need(pin(inputs[runtime])==patch["runtime"] and pin(old_raw)==patch["actual_source_index"],"exact current aggregate and actual e1bc source index")
 modified=dict(inputs);whole_steps=[]
 for n in (runtime,unit):
  e=patch["files"][n];need(pin(inputs[n])==e["before"]and len(e["edits"])==8,"eight complete function replacements in each physical source")
  need(patch["container_step_encoding"]=="function-reference-to-complete-function-endpoints"
       and [s["function"]for s in e["edits"]]==sorted(expected_functions),"all complete physical replacements in fixed order")
  expanded=[]
  for s in e["edits"]:
   need(set(s)=={"function","offset","whole_before","whole_after"},"exact full-function reference record")
   f=patch["functions"][s["function"]]
   expanded.append(dict(offset=s["offset"],whole_before=s["whole_before"],whole_after=s["whole_after"],before_utf8=f["before_utf8"],after_utf8=f["after_utf8"]))
  modified[n]=apply_steps(inputs[n],expanded);need(pin(modified[n])==e["after"],"complete changed source identity")
  whole_steps.extend(dict(path=n,offset=s["offset"],before=s["whole_before"],after=s["whole_after"])for s in e["edits"])
 me=patch["files"][mp];need(inputs[mp]==me["before_utf8"].encode()and pin(inputs[mp])==me["before"],"complete original manifest")
 modified[mp]=me["after_utf8"].encode();need(pin(modified[mp])==me["after"],"complete candidate manifest")
 need(all(planned[n]["after"]==pin(b)and planned[n]["changed"]is(inputs[n]!=b)for n,b in modified.items()),"all110 exact candidate identities and equalities")
 changed=sorted(n for n in inputs if inputs[n]!=modified[n]);need(changed==changed_names and len(changed)==3,"only runtime/unit00/manifest change")
 need(sum(len(b)for b in modified.values())==q["after_member_bytes"],"complete candidate byte population")
 # Execute the original complete64 source parser and all14 limits on both endpoints.
 import types
 builder=types.ModuleType("logical_not_original_complete64");builder_path="source82/tools/current_runtime/build.py";builder.__file__=input_rows[builder_path]["path"]
 need(pin(inputs[builder_path])==prepared["original_builder"]==q["builder"],"entire original18797 builder")
 exec(compile(inputs[builder_path],builder.__file__,"exec"),builder.__dict__)
 need(builder.LIMITS==q["limits"],"original implementation of14 limits")
 virtual=Path("/complete-logical-not-source")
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
  need(bn["name"]==an["name"]and bn["path"]==an["path"]and b["signatures"]==a["signatures"]
       and b["imports"]==a["imports"]and b["exports"]==a["exports"],"every original64 ABI/import/effect and ordered export remains identical")
  signatures.append(dict(name=bn["name"],signatures=len(a["signatures"]),exports=len(a["exports"]),imports=len(a["imports"]),all_signatures_equal=True,ordered_exports_equal=True,all_imports_equal=True))
 before_parsed=builder.parse_source(inputs[runtime]);after_parsed=builder.parse_source(modified[runtime])
 need(before_parsed["signatures"]==after_parsed["signatures"],"all4470 complete aggregate ABI/effects")
 actual_changed=sorted(n for n in before_parsed["definitions"]if before_parsed["definitions"][n]!=after_parsed["definitions"][n])
 need(actual_changed==sorted(expected_functions),"only eight reviewed function definitions change")
 for n,e in patch["functions"].items():need(before_parsed["definitions"][n]==e["before_utf8"].encode()and after_parsed["definitions"][n]==e["after_utf8"].encode(),"complete physical eight-function endpoints")
 for n,e in patch["preserved_copy_functions"].items():
  body=e["whole_utf8"].encode()
  need(pin(body)==e["pin"]and body==before_parsed["definitions"][n]==after_parsed["definitions"][n],"every complete copy-seven after body remains exact")
 for n,e in patch["preserved_complex_functions"].items():
  body=e["whole_utf8"].encode()
  need(pin(body)==e["pin"]and body==before_parsed["definitions"][n]==after_parsed["definitions"][n],"every complete three-complex after body remains exact")
 import re
 for n,e in patch["functions"].items():
  a,b=e["before_utf8"],e["after_utf8"];change=e["edits"][0];at=change["offset"]
  old_block,new_block=change["before_utf8"],change["after_utf8"]
  need(a[:at]==b[:at]and a[at+len(old_block):]==b[at+len(new_block):],"complete original function prefix and suffix unchanged")
  lines=old_block.splitlines();need(len(lines)==208 and lines[:2]==['block g149(s_g149:mutbuf,node_g149:u64,p_g149:u64,rank_g149:u64)','  v150:u64 = const() {"value":0}'],"complete original metadata block shape")
  offsets=[];terms={"v150":set()};acc="v150"
  for i in range(51):
   c,add,call,union=lines[2+4*i:6+4*i]
   cm=re.fullmatch(r'  (v[0-9]+):u64 = const\(\) \{"value":([0-9]+)\}',c)
   am=re.fullmatch(r'  (v[0-9]+):u64 = int.add.wrap\(p_g149,(v[0-9]+)\)',add)
   rm=re.fullmatch(r'  (v[0-9]+):u64 = call\(s_g149,(v[0-9]+)\) \{"function":"getw"\}',call)
   um=re.fullmatch(r'  (v[0-9]+):u64 = bit.or\((v[0-9]+),(v[0-9]+)\)',union)
   need(cm is not None and am is not None and rm is not None and um is not None and am[2]==cm[1]and rm[2]==am[1],"all51 original ordered effectful getw operations")
   terms[rm[1]]={i};need(um[2]in terms and um[3]in terms,"complete original OR operands")
   terms[um[1]]=terms[um[2]]|terms[um[3]];acc=um[1];offsets.append(int(cm[2]))
  need(lines[-2:]==['  v355:bool = compare.eq('+acc+',v150)','  branch v355 g31(s_g149,node_g149,p_g149,rank_g149) bad()'],"original exact zero test and successor")
  included=sorted(terms[acc]);need(offsets==e["ordered_read_offsets"]and included==e["included_ordinals"]and [o for i,o in enumerate(offsets)if i not in included]==e["excluded_offsets"],"each function entire order and OR exclusion set")
  need(len(offsets)==51 and offsets[0]==24 and offsets[-1]==664 and 576 not in offsets and 600 not in offsets,"original51 population and gaps")
  gaps=[offsets[i+1]-offsets[i]for i in range(50)]+[8]
  need(all(g>0 and g%8==0 and g//8<16 for g in gaps),"complete nibble step representation")
  packs=[sum((g//8)<<(4*j)for j,g in enumerate(gaps[k:k+16]))for k in range(0,51,16)]
  mask=sum(1<<i for i in included)
  need(packs==e["packed_step_constants"]and mask==e["allow_mask"],"all packed step and field contribution constants recomputed")
  for i,v in enumerate(packs):need('  om_steps'+str(i)+':u64 = const() {"value":'+str(v)+'}'in new_block,"exact step constant in current body")
  need('  om_allow_mask:u64 = const() {"value":'+str(mask)+'}'in new_block and new_block.count('{"function":"getw"}')==1,"exact current mask and one loop read")
 before_external=sum(sum(t.decode("ascii")in u["imports"]for body in u["definitions"].values()for t in builder.CALL.findall(body))for _,_,u in before_units)
 after_external=sum(sum(t.decode("ascii")in u["imports"]for body in u["definitions"].values()for t in builder.CALL.findall(body))for _,_,u in after_units)
 need(before_external==old["external_calls"]==prepared["before_external_calls"]==26562 and after_external==q["after_external_calls"]==prepared["after_external_calls"]==26562,"complete64 imported call occurrences from all bodies")
 del before_units,after_units,before_parsed,after_parsed
 files={};out=q["output"];now={g:{}for g,d,c in GROUPS};relations=[];asts=[]
 def emit(n,b):
  relative(n);need(n not in files and type(b)is bytes,"one immutable output member");files[n]=b;return dict(path=out+"/"+n,**pin(b))
 for n,b in sorted(modified.items()):
  g,member=groups[n];new=emit("candidate/"+n,b);now[g][member]=new;relations.append(dict(group=g,name=member,before=input_rows[n],after=new,byte_equal=inputs[n]==b))
  if n.endswith(".py"):ast.parse(b,filename=new["path"]);compile(b,new["path"],"exec");asts.append(new)
 patch_row=emit("PATCH_WITH_WHOLE_INVERSES.json",patch_raw);prepared_row=emit("ORIGINAL_PREPARED110_RELATION.json",prepared_raw)
 source_relation=dict(schema="r54.copy112-complex-compact8.complete110-source-relation.v1",status="PASS_COMPLETE110_SOURCE_RELATION_ONLY",members=relations,original_endpoint={k:q[k]for k in("source_index","origin_index","member_map")},parent_actual=q["parent_materialization"],parent_relation=q["parent_source_relation"],patch=patch_row,original_prepared_relation=prepared_row,original_limits=q["limits"],original_summary=before_summary,current_summary=after_summary,complete64_external_call_occurrences=dict(before=before_external,after=after_external),complete64_signature_relations=signatures,complete_whole_source_edits=whole_steps,all110_reverse_equal=True,all107_unchanged=True,all28_client_bytes_unchanged=True,unchanged_function_count=4462,actual_changed_functions=actual_changed,preserved_copy_functions=patch["preserved_copy_functions"],copy_seven_patch=patch["copy_seven_patch"],preserved_complex_functions=patch["preserved_complex_functions"],complex_three_patch=patch["complex_three_patch"],native_executed=False,full_SOURCE_admission=None)
 relation_row=emit("COMPLETE110_SOURCE_RELATION.json",encoded(source_relation))
 flat=dict(schema="heptatorch.integrated-compat.source110.r53.v1",status="PASS_INTEGRATED_SOURCE_ONLY",actual_source=True,unit_count=64,limits=q["limits"],files={n:pin(b)for n,b in sorted(modified.items())},source_relation=relation_row,actual_native=None,full_SOURCE_admission=None)
 flat_row=emit("COMPOSITION_INDEX.json",encoded(flat))
 current_counts=dict(q["after_counts"],unit_count=64,external_calls=after_external)
 new_origin=copy.deepcopy(origin);new_origin.update(now);new_origin.update(current_counts);new_origin.update(schema="r54.copy112-complex-compact8.complete110-origin.v1",original_index=q["source_index"],parent_index=q["source_index"],composition=relation_row)
 new_origin_raw=encoded(new_origin);new_origin_row=emit("ORIGIN_SOURCE_INDEX.json",new_origin_raw)
 new=copy.deepcopy(old);new.update(now);new.update(current_counts);new.update(schema="r54.copy112-complex-compact8.complete110-input.v1",original_index=new_origin_row,parent_index=q["source_index"],composition=relation_row)
 new_raw=encoded(new);new_row=emit("SOURCE_INDEX.json",new_raw)
 new_map=dict(schema="r54.copy112-complex-compact8.complete110-member-relation.v1",original_source_index=q["source_index"],original_origin_index=q["origin_index"],original_member_map=q["member_map"],source_index=new_row,origin_index=new_origin_row,candidate=out+"/candidate",members=relations,member_counts={g:c for g,d,c in GROUPS},whole_derivation=relation_row,unchanged_members=107,changed_members=3,normalization_preserves_all110_member_bytes=False,full_SOURCE_admission=None,actual_native=None)
 new_map_raw=encoded(new_map);new_map_row=emit("MEMBER_PATH_MAP.json",new_map_raw)
 inverses={}
 for n,a,b in(("SOURCE_INDEX",old_raw,new_raw),("ORIGIN_SOURCE_INDEX",origin_raw,new_origin_raw),("MEMBER_PATH_MAP",map_raw,new_map_raw)):
  record=metadata_inverse(a,b);record["schema"]="r54.copy112-complex-compact8.complete-metadata-inverse.v1";inverses[n]=emit(n+"_WHOLE_METADATA_INVERSE.json",encoded(record))
 continuation=dict(schema="r54.copy112-complex-compact8.complete-cold-continuation.unbound.v1",ready=False,source_index=new_row,origin_index=new_origin_row,member_map=new_map_row,composition_index=flat_row,candidate=out+"/candidate",runtime=now["source82"]["tools/current_runtime/source/runtime.hepta"],original_limits=q["limits"],original65=dict(cpu_seconds=600,wall_alarm=600,memory_max_bytes=4294967296,compiler_processes=64,linker_processes=1),actual_build=None,actual_native=None,original_machine=None,original731=None,additional244=None,original_copy112=None,public_api112=None,actual_comparison=None,full_SOURCE_admission=None,original32_actual=None,original3043_actual=None,prior_qualification_inherited=False,prior_object_equality_required=False)
 continuation_row=emit("COLD_CONTINUATION.unbound.json",encoded(continuation))
 for p in sorted(seen):take(seen[p])
 proof=dict(schema="r54.copy112-complex-compact8.complete110-materialization-proof.v1",status="PASS_COMPLETE110_SOURCE_PREPARATION_ONLY",request=q,source_index=new_row,origin_index=new_origin_row,member_path_map=new_map_row,composition_index=flat_row,derivation=relation_row,metadata_inverses=inverses,unbound_continuation=continuation_row,source_members=110,changed_members=3,unchanged_members=107,original64_gate_executed=True,original_limits=q["limits"],before_counts={k:before_summary[k]for k in("functions","blocks","instructions")},after_counts=q["after_counts"],complete64_external_calls=dict(before=before_external,after=after_external),whole_input_rows=[seen[p]for p in sorted(seen)],ordered_whole_reads=reads,whole_reads=len(reads),python_syntax_rows=asts,source_compiler_linker_native_executed=False,models_executed=False,full_SOURCE_admission=None,full_PyTorch_qualification=None)
 return files,proof
