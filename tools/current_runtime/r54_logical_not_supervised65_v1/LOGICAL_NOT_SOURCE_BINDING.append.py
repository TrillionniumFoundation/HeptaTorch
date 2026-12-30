
# Keep both complete parent source verifiers as independent read-only gates.
_logical_not_parent_verify_inputs=verify_inputs
def verify_actual_logical_not_preparation(S,proof,actual_rows):
 extra={"materialization_resource","runtime_input_readback","all_outputs_whole_readback","output_rows"}
 need(set(S)==set(proof)|extra and {k:S[k]for k in proof}==proof,"entire logical_not actual preparation equals fresh complete derivation")
 need(S["materialization_resource"]==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)and S["all_outputs_whole_readback"]is True and S["output_rows"]==actual_rows,"original materialization resources and all121 exact outputs")
 expected=[r["input"]for r in proof["ordered_whole_reads"]]+proof["whole_input_rows"]
 records=S["runtime_input_readback"];need(type(records)is list and len(records)==len(expected)==345,"all345 actual logical_not preparation reads")
 versions={};keys={"st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"}
 for e,r in zip(expected,records):
  need(set(r)=={"input","version","result"}and r["input"]==e and r["result"]==ident(e),"ordered complete logical_not input read")
  v=r["version"];need(type(v)is dict and set(v)==keys and all(type(x)is int and x>=0 for x in v.values())and v["st_size"]==e["bytes"],"all five actual file identity fields")
  need(e["path"]not in versions or versions[e["path"]]==v,"same actual input version at every read");versions[e["path"]]=v
 need(len(versions)==115,"all115 actual immutable inputs")
 return dict(input_files=115,ordered_reads=345,source_outputs=121)
def verify_inputs(read,q,inventory):
 need({k:q[k]for k in LOGICAL_NOT_FROZEN}==LOGICAL_NOT_FROZEN,"whole fixed logical_not110 source endpoint")
 parent_q=dict(q);parent_q.update(UNIFIED_FROZEN)
 prior=_logical_not_parent_verify_inputs(read,parent_q,inventory)
 watched=dict(prior["watched_inputs"]);reads=list(prior["ordered_readback"])
 def take(e):
  need(type(e)is dict and set(e)=={"path","bytes","sha256"},"exact whole logical_not input row")
  raw=read(e);need(type(raw)is bytes and pin(raw)==ident(e),"whole logical_not source input")
  need(e["path"]not in watched or watched[e["path"]]==e,"one exact identity across all three source endpoints")
  watched[e["path"]]=dict(e);reads.append(dict(input=e,result=pin(raw)));return raw
 code=take(q["materializer"]);packet_raw=take(q["materializer_packet"])
 D=types.ModuleType("complete_logical_not110_materializer_readonly_derivation");D.__file__=q["materializer"]["path"]
 exec(compile(code,D.__file__,"exec",dont_inherit=True,optimize=0),D.__dict__)
 need(D.pin(code)==ident(q["materializer"])and D.pin(packet_raw)==D.PACKET_PIN,"complete pinned logical_not materializer and packet")
 files,proof=D.derive(take,D.parse(packet_raw))
 need(len(files)==121 and set(files)==set(D.EXPECTED_OUTPUTS)and all(pin(b)==D.EXPECTED_OUTPUTS[n]for n,b in files.items()),"all121 independently recomputed current outputs")
 base=D.FROZEN["output"];need(base==str(Path(q["candidate"]).parent),"one current source output directory")
 actual_rows={n:dict(path=base+"/"+n,**pin(b))for n,b in sorted(files.items())}
 for n,b in sorted(files.items()):need(take(actual_rows[n])==b,"whole logical_not output: "+n)
 need(q["source_index"]==proof["source_index"]and q["origin_index"]==proof["origin_index"]and q["member_path_map"]==proof["member_path_map"]and q["complete_source_custody"]==proof["derivation"]and q["composition_index"]==proof["composition_index"],"all five exact current source endpoints")
 need(proof["source_members"]==110 and proof["changed_members"]==3 and proof["unchanged_members"]==107 and proof["whole_reads"]==230 and len(proof["whole_input_rows"])==115,"entire new source population and complete two-pass derivation")
 S=parse(take(q["source_preparation_report"]));verify_actual_logical_not_preparation(S,proof,actual_rows)
 need(take(dict(path=base+"/REQUEST.original.json",**pin(packet_raw)))==packet_raw,"entire actual preparation request")
 expected_handoff=dict(schema="r54.logical-not.complete110-materialization-handoff.v1",status=proof["status"],report=q["source_preparation_report"],source_index=proof["source_index"],continuation=proof["unbound_continuation"],ready_for_SOURCE_execution=False,full_SOURCE_admission=None,full3043_qualification=None)
 need(parse(take(q["source_preparation_handoff"]))==expected_handoff,"entire actual logical_not source-only handoff")
 inventory(D,base,set(files)|{"REPORT.json","REQUEST.original.json","HANDOFF.json"})
 I=parse(files["SOURCE_INDEX.json"]);O=parse(files["ORIGIN_SOURCE_INDEX.json"])
 need(len(I)==len(O)==16 and {k:I[k]for k in q["expected_source_counts"]}==q["expected_source_counts"]==dict(functions=4470,blocks=44363,instructions=211338,external_calls=26479,unit_count=64),"complete sixteen-key current index and exact new source counts")
 need(I["limits"]==O["limits"]==prior["index"]["limits"]==q["limits"]and len(q["limits"])==14,"all14 original limits preserved")
 need(all(I[k]is None and O[k]is None for k in("qualification","full_SOURCE_admission","actual_native")),"current source-only indexes do not confer native qualification")
 rows={};groups={};all_flat={};relations={}
 for g,d,count in D.GROUPS:
  need(len(I[g])==count and I[g]==O[g]and set(I[g])==set(prior["rows"][g]),"all exact source and client member names")
  rows[g]=dict(I[g]);groups[g]={}
  for n,e in sorted(I[g].items()):
   name=d+"/"+n;need(e==actual_rows["candidate/"+name],"current physical member path and entire content")
   before=prior["groups"][g][n];after=files["candidate/"+name]
   groups[g][n]=after;all_flat[name]=pin(after)
   relations[(g,n)]=dict(group=g,name=n,before=prior["rows"][g][n],after=e,byte_equal=before==after)
 changed=sorted(k for k,r in relations.items()if not r["byte_equal"])
 need(changed==[("source82","tools/current_runtime/source/manifest.json"),("source82","tools/current_runtime/source/runtime.hepta"),("source82","tools/current_runtime/source/units/scan3920v1_08.hepta")]and len(relations)==110,"only the three reviewed logical_not source files differ")
 need(groups["client14"]==prior["groups"]["client14"]and groups["canonical_client14"]==prior["groups"]["canonical_client14"],"all28 client files byte-identical")
 flat_raw=take(q["composition_index"]);flat=parse(flat_raw);prior_flat_raw=take(UNIFIED_FROZEN["composition_index"]);prior_flat=parse(prior_flat_raw)
 expected_flat=dict(prior_flat);expected_flat["files"]=all_flat;expected_flat["source_relation"]=q["complete_source_custody"]
 need(D.encoded(expected_flat)==flat_raw and flat==expected_flat,"entire generic composition schema and all110 new byte identities")
 need(flat["schema"]=="heptatorch.integrated-compat.source110.r53.v1"and flat["status"]=="PASS_INTEGRATED_SOURCE_ONLY"and flat["actual_source"]is True and flat["unit_count"]==64 and len(flat["files"])==110,"original complete-build input schema retained")
 need(parse(take(q["composition_inverse"]))==D.metadata_inverse(prior_flat_raw,flat_raw),"entire prior/current composition forward and inverse relation")
 relation=parse(files["COMPLETE110_SOURCE_RELATION.json"])
 need(len(relation["members"])==110 and {(r["group"],r["name"]):r for r in relation["members"]}==relations,"all110 complete actual cross-endpoint relations")
 need(relation["parent_actual"]==UNIFIED_FROZEN["source_preparation_report"]and relation["parent_relation"]==UNIFIED_FROZEN["complete_source_custody"],"genuine unified parent retained independently")
 need(relation["all110_reverse_equal"]is True and relation["all107_unchanged"]is True and relation["all28_client_bytes_unchanged"]is True and relation["unchanged_function_count"]==4468,"whole-function and whole-source inverse populations")
 need(relation["actual_changed_functions"]==["rankn_logical_not_common_tensor","rankn_logical_not_value"]and relation["complete64_external_call_occurrences"]==dict(before=26477,after=26479),"only two reviewed HIA functions and both actual imported calls")
 need({k:relation["current_summary"][k]for k in("functions","blocks","instructions")}==proof["after_counts"]and relation["original_summary"]==prior["source_relation"]["current_summary"]and relation["original_limits"]==q["limits"],"whole original/current64 parse results and unchanged limits")
 need(relation["native_executed"]is False and relation["full_SOURCE_admission"]is None,"no inherited qualification")
 runtime="tools/current_runtime/source/runtime.hepta";manifest=parse(groups["source82"]["tools/current_runtime/source/manifest.json"])
 need(manifest["runtime"]==dict(path="runtime.hepta",sha256=pin(groups["source82"][runtime])["sha256"],**{k:q["expected_source_counts"][k]for k in("functions","blocks","instructions")}),"whole current runtime/manifest binding")
 ordered_relations=[relations[(r["group"],r["name"])]for r in relation["members"]]
 combined=dict(schema="r54.logical-not.complete110-source-binding.v1",status="PASS_RECOMPUTED_THREE_COMPLETE110_SOURCE_ENDPOINTS_ONLY",parent_source_relation=prior["source_relation"],logical_not_source_relation=relation,current_summary=relation["current_summary"],complete110_relations=ordered_relations,all107_unchanged=True,all28_client_bytes_identical=True,changed_source_files=3,changed_functions=2,prior_object_equality_required=False,prior_native_qualification_inherited=False,full_SOURCE_admission=None,native_executed=False,full3043_qualification=None)
 for e in list(watched.values()):take(e)
 return dict(index=I,origin=O,rows=rows,groups=groups,manifest=manifest,source_relation=combined,preparation_proof=proof,actual_preparation=S,unified_parent_actual_preparation=prior["actual_preparation"],numeric_parent_actual_preparation=prior["numeric_parent_actual_preparation"],watched_inputs=watched,ordered_readback=reads)
def verify(read,q):return verify_inputs(read,q,_inventory)
