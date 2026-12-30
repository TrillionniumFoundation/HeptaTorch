def derive(read,packet):
 need(type(packet)is dict and set(packet)=={"request","patch_utf8"},"complete smallint materialization packet")
 q=packet["request"];need(q==FROZEN,"one immutable complete smallint input request")
 patch_raw=packet["patch_utf8"].encode();need(pin(patch_raw)==q["patch"],"complete reviewed two-function source inverse")
 patch=parse(patch_raw)
 need(patch["schema"]=="heptatorch.r54.copy-entry-phase64.source-patch.v1"and set(patch["functions"])=={"rankn_to_copy_command","hardswish_inplace_phase64_r46_v1"}and len(patch["whole_file_edits"])==6,"two functions and four aggregate/unit edits")
 need(patch["qualification"]==dict(source_only=True,native=None,original65=None,reference=None,full_contract=False),"no inherited execution qualification")
 seen={};reads=[]
 def take(e):
  row(e);b=read(e);need(type(b)is bytes and pin(b)==ident(e),"whole immutable source input")
  need(e["path"]not in seen or seen[e["path"]]==e,"one full input identity")
  seen[e["path"]]=dict(e);reads.append(dict(input=e,result=pin(b)));return b
 old_raw=take(q["source_index"]);origin_raw=take(q["origin_index"]);map_raw=take(q["member_map"]);composition_raw=take(q["composition_index"])
 old,origin,mapping=parse(old_raw),parse(origin_raw),parse(map_raw)
 need(set(old)==set(origin)==set(q["index_keys"]),"complete original sixteen-key endpoints")
 need(old["original_index"]==q["origin_index"]and mapping["source_index"]==q["source_index"]and mapping["origin_index"]==q["origin_index"],"complete prior input chain")
 need(old["limits"]==origin["limits"]==q["limits"]and len(q["limits"])==14 and {k:old[k]for k in q["counts"]}==q["counts"],"original HIA counts and14 limits")
 need(all(old[k]is None and origin[k]is None for k in("qualification","full_SOURCE_admission","actual_native")),"indexes are not execution reports")
 inputs={};groups={};input_rows={}
 for g,d,count in GROUPS:
  need(type(old[g])is dict and len(old[g])==count and old[g]==origin[g],"complete equal original source/client group")
  for n,e in sorted(old[g].items()):
   relative(n);name=d+"/"+n;need(e["path"]==mapping["candidate"]+"/"+name,"exact original physical member")
   inputs[name]=take(e);groups[name]=(g,n);input_rows[name]=e
 need({n:pin(b)for n,b in inputs.items()}==patch["all110_before"]and len(inputs)==110,"entire original110 bytes")
 need(mapping["member_counts"]=={g:c for g,d,c in GROUPS}and len(mapping["members"])==110 and sorted((r["group"],r["name"])for r in mapping["members"])==sorted(groups.values()),"whole member-map census")
 for r in mapping["members"]:
  need(r["after"]==old[r["group"]][r["name"]],"exact original member mapping")
 composition=parse(composition_raw)
 need(composition["schema"]=="heptatorch.integrated-compat.source110.r53.v1"and composition["status"]=="PASS_INTEGRATED_SOURCE_ONLY"and composition["actual_source"]is True and composition["unit_count"]==64 and composition["limits"]==q["limits"]and composition["files"]=={n:pin(b)for n,b in inputs.items()}and composition["source_relation"]==old["composition"],"entire actual composition and complete110 input relationship")
 modified=dict(inputs);whole_steps=[]
 for e in patch["whole_file_edits"]:
  n=e["path"];a,b=e["before_utf8"].encode(),e["after_utf8"].encode();raw=modified[n]
  need(pin(raw)==e["whole_before"]and raw.count(a)==1 and raw.index(a)==e["offset"],"complete whole source forward site")
  at=e["offset"];after=raw[:at]+b+raw[at+len(a):]
  need(pin(after)==e["whole_after"]and after[:at]+a+after[at+len(b):]==raw,"whole source edit and inverse")
  modified[n]=after;whole_steps.append(dict(path=n,offset=at,before=e["whole_before"],after=e["whole_after"]))
 prefix="source82/tools/current_runtime/source/";runtime=prefix+"runtime.hepta";mp=prefix+"manifest.json"
 need(inputs[mp]==patch["manifest_before_utf8"].encode(),"complete old manifest");modified[mp]=patch["manifest_after_utf8"].encode()
 need({n:pin(b)for n,b in modified.items()}==patch["all110_after"],"all110 exact current source bytes")
 changed=sorted(n for n in inputs if inputs[n]!=modified[n]);need(changed==sorted(patch["changed_files"])and len(changed)==6,"only runtime/manifest/two units/two clients change")
 for n in changed:need(patch["changed_files"][n]==dict(before=pin(inputs[n]),after=pin(modified[n])),"whole changed endpoints")
 restored=dict(modified);restored[mp]=inputs[mp]
 for e in reversed(patch["whole_file_edits"]):
  n=e["path"];a,b=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"];raw=restored[n]
  need(pin(raw)==e["whole_after"]and raw[at:at+len(b)]==b,"complete reverse source site")
  restored[n]=raw[:at]+a+raw[at+len(b):];need(pin(restored[n])==e["whole_before"],"complete reverse file identity")
 need(restored==inputs,"entire110 inverse equals all original bytes")
 import types
 builder=types.ModuleType("smallint_complete_original_builder");builder_path="source82/tools/current_runtime/build.py";builder.__file__=input_rows[builder_path]["path"]
 need(pin(inputs[builder_path])==q["builder"],"entire original18797 builder");exec(compile(inputs[builder_path],builder.__file__,"exec"),builder.__dict__)
 need(builder.LIMITS==q["limits"],"original limit implementation")
 virtual=Path("/complete-smallint-original-source")
 def check(manifest,files):
  def bind(path,expected):
   name=prefix+str(path.relative_to(virtual));raw=files[name];need(pin(raw)["sha256"]==expected,"original bound source read");return raw
  return builder.check_sources(manifest,virtual,bind)
 before_manifest,after_manifest=parse(inputs[mp]),parse(modified[mp])
 _,before_units,before_summary=check(before_manifest,inputs);_,after_units,after_summary=check(after_manifest,modified)
 need(len(before_units)==len(after_units)==64 and before_summary["module_dependencies"]==after_summary["module_dependencies"],"all64 original unit DAG edges")
 need(before_summary["functions"]==after_summary["functions"]==4470 and before_summary["global_exports"]==after_summary["global_exports"]and {k:after_summary[k]for k in("functions","blocks","instructions")}==q["after_counts"],"entire current population")
 signatures=[]
 for (bn,br,b),(an,ar,a)in zip(before_units,after_units):
  need(bn["name"]==an["name"]and bn["path"]==an["path"]and b["exports"]==a["exports"],"same original64 unit identity and ordered exports")
  added=set(a["signatures"])-set(b["signatures"]);removed=set(b["signatures"])-set(a["signatures"])
  need(not removed and all(a["signatures"][n]==v for n,v in b["signatures"].items()),"every original ABI preserved")
  need(added==({"native_parameterized_leaky_phase"}if bn["name"]=="hardswish_inplace_math_r46_v1"else set()),"one exact phase64 provider import only")
  signatures.append(dict(name=bn["name"],before_signatures=len(b["signatures"]),after_signatures=len(a["signatures"]),exports=len(a["exports"]),all_original_signatures_equal=True,ordered_exports_equal=True,added_imports=sorted(added)))
 before_parsed=builder.parse_source(inputs[runtime]);after_parsed=builder.parse_source(modified[runtime])
 need(before_parsed["signatures"]==after_parsed["signatures"],"complete aggregate signatures")
 actual_changed=sorted(n for n in before_parsed["definitions"]if before_parsed["definitions"][n]!=after_parsed["definitions"][n]);need(actual_changed==sorted(patch["functions"]),"exactly two reviewed definitions")
 for n,r in patch["functions"].items():need(before_parsed["definitions"][n]==r["before_utf8"].encode()and after_parsed["definitions"][n]==r["after_utf8"].encode(),"complete current function bodies")
 need(before_parsed["definitions"]["rankn_mixed_compare_admit"]==after_parsed["definitions"]["rankn_mixed_compare_admit"],"shared mixed comparison helper unchanged")
 for n in ("rankn_to_copy_tensor","cast_public_to_copy_r48_v1","rankn_minmax_command","rankn_index_select_admit","native_parameterized_leaky_phase"):
  need(before_parsed["definitions"][n]==after_parsed["definitions"][n],"unchanged complete shared algorithm "+n)
 need(before_parsed["definitions"]["hardswish_inplace_phase64_r46_v1"].replace(b"fn hardswish_inplace_phase64_r46_v1(",b"fn native_parameterized_leaky_phase(",1)==before_parsed["definitions"]["native_parameterized_leaky_phase"],"entire original phase64 body equals same-signature provider")
 before_external_calls=sum(sum(t.decode("ascii")in u["imports"]for body in u["definitions"].values()for t in builder.CALL.findall(body))for _,_,u in before_units)
 after_external_calls=sum(sum(t.decode("ascii")in u["imports"]for body in u["definitions"].values()for t in builder.CALL.findall(body))for _,_,u in after_units)
 need(before_external_calls==old["external_calls"]==26480 and after_external_calls==q["after_external_calls"]==26477,"complete64 imported call occurrences counted from every original/current body")
 del before_units,after_units,before_parsed,after_parsed,restored
 files={};out=q["output"];now={g:{}for g,d,c in GROUPS};relations=[];asts=[]
 def emit(n,b):
  relative(n);need(n not in files and type(b)is bytes,"one immutable output member");files[n]=b;return dict(path=out+"/"+n,**pin(b))
 for n,b in sorted(modified.items()):
  g,member=groups[n];new=emit("candidate/"+n,b);now[g][member]=new;relations.append(dict(group=g,name=member,before=input_rows[n],after=new,byte_equal=inputs[n]==b))
  if n.endswith(".py"):ast.parse(b,filename=new["path"]);compile(b,new["path"],"exec");asts.append(new)
 patch_row=emit("PATCH_WITH_WHOLE_INVERSES.json",patch_raw)
 source_relation=dict(schema="r54.copy-entry-phase64.complete110-source-relation.v1",status="PASS_COMPLETE110_SOURCE_RELATION_ONLY",members=relations,original_endpoint={k:q[k]for k in("source_index","origin_index","member_map")},patch=patch_row,original_limits=q["limits"],original_summary=before_summary,current_summary=after_summary,complete64_external_call_occurrences=dict(before=before_external_calls,after=after_external_calls),complete64_signature_relations=signatures,complete_whole_source_edits=whole_steps,all110_reverse_equal=True,all104_unchanged=True,shared_mixed_comparison_unchanged=True,actual_changed_functions=actual_changed,native_executed=False,full_SOURCE_admission=None)
 relation_row=emit("COMPLETE110_SOURCE_RELATION.json",encoded(source_relation))
 flat=dict(schema="heptatorch.integrated-compat.source110.r53.v1",status="PASS_INTEGRATED_SOURCE_ONLY",actual_source=True,unit_count=64,limits=q["limits"],files={n:pin(b)for n,b in sorted(modified.items())},source_relation=relation_row,actual_native=None,full_SOURCE_admission=None)
 flat_row=emit("COMPOSITION_INDEX.json",encoded(flat))
 current_counts=dict(q["after_counts"],unit_count=64,external_calls=after_external_calls)
 new_origin=copy.deepcopy(origin);new_origin.update(now);new_origin.update(current_counts);new_origin.update(schema="r54.copy-entry-phase64.complete110-origin.v1",original_index=q["source_index"],parent_index=q["source_index"],composition=relation_row)
 new_origin_raw=encoded(new_origin);new_origin_row=emit("ORIGIN_SOURCE_INDEX.json",new_origin_raw)
 new=copy.deepcopy(old);new.update(now);new.update(current_counts);new.update(schema="r54.copy-entry-phase64.complete110-input.v1",original_index=new_origin_row,parent_index=q["source_index"],composition=relation_row)
 new_raw=encoded(new);new_row=emit("SOURCE_INDEX.json",new_raw)
 new_map=dict(schema="r54.copy-entry-phase64.complete110-member-relation.v1",original_source_index=q["source_index"],original_origin_index=q["origin_index"],original_member_map=q["member_map"],source_index=new_row,origin_index=new_origin_row,candidate=out+"/candidate",members=relations,member_counts={g:c for g,d,c in GROUPS},whole_derivation=relation_row,unchanged_members=104,changed_members=6,normalization_preserves_all110_member_bytes=False,full_SOURCE_admission=None,actual_native=None)
 new_map_raw=encoded(new_map);new_map_row=emit("MEMBER_PATH_MAP.json",new_map_raw)
 inverses={}
 for n,a,b in(("SOURCE_INDEX",old_raw,new_raw),("ORIGIN_SOURCE_INDEX",origin_raw,new_origin_raw),("MEMBER_PATH_MAP",map_raw,new_map_raw)):
  inverse_record=metadata_inverse(a,b);inverse_record["schema"]="r54.copy-entry-phase64.complete-metadata-inverse.v1";inverses[n]=emit(n+"_WHOLE_METADATA_INVERSE.json",encoded(inverse_record))
 continuation=dict(schema="r54.copy-entry-phase64.complete-cold-continuation.unbound.v1",ready=False,source_index=new_row,origin_index=new_origin_row,member_map=new_map_row,composition_index=flat_row,candidate=out+"/candidate",runtime=now["source82"]["tools/current_runtime/source/runtime.hepta"],original_limits=q["limits"],original65=dict(cpu_seconds=600,wall_alarm=600,memory_max_bytes=4294967296,compiler_processes=64,linker_processes=1),actual_build=None,actual_native=None,original_machine=None,original_reference=None,added_reference=None,actual_comparison=None,full_SOURCE_admission=None,prior_qualification_inherited=False)
 continuation_row=emit("COLD_CONTINUATION.unbound.json",encoded(continuation))
 for p in sorted(seen):take(seen[p])
 proof=dict(schema="r54.copy-entry-phase64.complete110-materialization-proof.v1",status="PASS_COMPLETE110_SOURCE_PREPARATION_ONLY",request=q,source_index=new_row,origin_index=new_origin_row,member_path_map=new_map_row,composition_index=flat_row,derivation=relation_row,metadata_inverses=inverses,unbound_continuation=continuation_row,source_members=110,changed_members=6,unchanged_members=104,original64_gate_executed=True,original_limits=q["limits"],before_counts={k:before_summary[k]for k in("functions","blocks","instructions")},after_counts=q["after_counts"],whole_input_rows=[seen[p]for p in sorted(seen)],ordered_whole_reads=reads,whole_reads=len(reads),python_syntax_rows=asts,source_compiler_linker_native_executed=False,models_executed=False,full_SOURCE_admission=None,full_PyTorch_qualification=None)
 return files,proof
