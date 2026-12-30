
# Keep the complete original numeric source verifier above as an independent gate.
_numeric_verify_inputs=verify_inputs
def verify_actual_unified_preparation(S,proof,actual_rows):
 extra={"materialization_resource","runtime_input_readback","all_outputs_whole_readback","output_rows"}
 need(set(S)==set(proof)|extra and {k:S[k]for k in proof}==proof,"entire actual unified preparation equals fresh pure derivation")
 need(S["materialization_resource"]==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)and S["all_outputs_whole_readback"]is True and S["output_rows"]==actual_rows,"original unified preparation resources and all120 outputs")
 expected=[r["input"]for r in proof["ordered_whole_reads"]]+proof["whole_input_rows"]
 records=S["runtime_input_readback"];need(type(records)is list and len(records)==len(expected)==345,"all345 real unified preparation reads")
 versions={};keys={"st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"}
 for e,r in zip(expected,records):
  need(set(r)=={"input","version","result"}and r["input"]==e and r["result"]==ident(e),"ordered actual unified complete-input record")
  v=r["version"];need(type(v)is dict and set(v)==keys and all(type(x)is int and x>=0 for x in v.values())and v["st_size"]==e["bytes"],"all five real unified file identity fields")
  need(e["path"]not in versions or versions[e["path"]]==v,"unchanged real unified input version");versions[e["path"]]=v
 need(len(versions)==115,"all115 real unified preparation inputs")
 return dict(input_files=115,ordered_reads=345,source_outputs=120)
def verify_inputs(read,q,inventory):
 need({k:q[k]for k in UNIFIED_FROZEN}==UNIFIED_FROZEN,"whole fixed unified110 source endpoint")
 parent_q=dict(q);parent_q.update(FROZEN)
 prior=_numeric_verify_inputs(read,parent_q,inventory)
 watched=dict(prior["watched_inputs"]);reads=list(prior["ordered_readback"])
 def take(e):
  need(type(e)is dict and set(e)=={"path","bytes","sha256"},"exact whole unified input row")
  raw=read(e);need(type(raw)is bytes and pin(raw)==ident(e),"whole unified source input")
  need(e["path"]not in watched or watched[e["path"]]==e,"one complete identity across both source endpoints")
  watched[e["path"]]=dict(e);reads.append(dict(input=e,result=pin(raw)));return raw
 code=take(q["materializer"]);packet_raw=take(q["materializer_packet"])
 D=types.ModuleType("complete_unified110_materializer_readonly_derivation");D.__file__=q["materializer"]["path"]
 exec(compile(code,D.__file__,"exec",dont_inherit=True,optimize=0),D.__dict__)
 need(D.pin(code)==ident(q["materializer"])and D.pin(packet_raw)==D.PACKET_PIN,"entire fixed unified derivation code and packet")
 files,proof=D.derive(take,D.parse(packet_raw))
 need(len(files)==120 and set(files)==set(D.EXPECTED_OUTPUTS)and all(pin(b)==D.EXPECTED_OUTPUTS[n]for n,b in files.items()),"entire120 independently recomputed unified outputs")
 base=D.FROZEN["output"];need(base==str(Path(q["candidate"]).parent),"one genuine unified source output directory")
 actual_rows={n:dict(path=base+"/"+n,**pin(b))for n,b in sorted(files.items())}
 for n,b in sorted(files.items()):need(take(actual_rows[n])==b,"complete unified source output: "+n)
 need(q["source_index"]==proof["source_index"]and q["origin_index"]==proof["origin_index"]and q["member_path_map"]==proof["member_path_map"]and q["complete_source_custody"]==proof["derivation"],"all four exact unified endpoints")
 need(proof["source_members"]==110 and proof["unchanged_members"]==109 and proof["whole_reads"]==230 and len(proof["whole_input_rows"])==115,"entire unified source population")
 S=parse(take(q["source_preparation_report"]));verify_actual_unified_preparation(S,proof,actual_rows)
 need(take(dict(path=base+"/REQUEST.original.json",**pin(packet_raw)))==packet_raw,"original complete actual unified request")
 expected_handoff=dict(schema="r54.unified-matching-copy-phase64.complete110-materialization-handoff.v1",status=proof["status"],report=q["source_preparation_report"],source_index=proof["source_index"],continuation=proof["unbound_continuation"],ready_for_SOURCE_execution=False,full_SOURCE_admission=None,full3043_qualification=None)
 need(parse(take(q["source_preparation_handoff"]))==expected_handoff,"whole actual unified source-only handoff")
 inventory(D,base,set(files)|{"REPORT.json","REQUEST.original.json","HANDOFF.json"})
 I=parse(files["SOURCE_INDEX.prepared.json"]);O=parse(files["ORIGIN_SOURCE_INDEX.prepared.json"])
 need(len(I)==len(O)==16 and {k:I[k]for k in q["expected_source_counts"]}==q["expected_source_counts"],"entire unified sixteen-key input indexes")
 need(I["limits"]==O["limits"]==prior["index"]["limits"]==q["limits"]and len(q["limits"])==14,"all14 original limits")
 need(all(I[k]is None and O[k]is None for k in("qualification","full_SOURCE_admission","actual_native")),"source-only indexes do not confer native qualification")
 rows={};groups={};all_flat={};relations=[]
 for g,d,count in D.GROUPS:
  need(len(I[g])==count and I[g]==O[g]and set(I[g])==set(prior["rows"][g]),"all exact unified source and client members")
  rows[g]=dict(I[g]);groups[g]={}
  for n,e in sorted(I[g].items()):
   name=d+"/"+n;need(e==actual_rows["candidate/"+name],"actual current member path and whole bytes")
   before=prior["groups"][g][n];after=files["candidate/"+name]
   groups[g][n]=after;all_flat[name]=pin(after)
   relations.append(dict(group=g,name=n,before=prior["rows"][g][n],after=e,byte_equal=before==after))
 changed=[(r["group"],r["name"])for r in relations if not r["byte_equal"]]
 need(changed==[("client14","heptatorch/_tensor.py")]and len(relations)==110,"only the explicit matching client differs from the numeric endpoint")
 need(groups["source82"]==prior["groups"]["source82"]and groups["canonical_client14"]==prior["groups"]["canonical_client14"],"all82 physical inputs and14 canonical clients byte-identical")
 need(pin(groups["client14"]["heptatorch/_tensor.py"])==dict(bytes=199374,sha256="05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd"),"genuine full merged matching/copy client")
 flat_raw=take(q["composition_index"]);flat=parse(flat_raw)
 prior_flat=parse(take(FROZEN["composition_index"]))
 expected_flat=dict(prior_flat);expected_flat["files"]=all_flat;expected_flat["source_relation"]=q["complete_source_custody"]
 need(D.encoded(expected_flat)==flat_raw and flat==expected_flat,"complete unchanged generic composition schema and exact110 new rows")
 need(flat["schema"]=="heptatorch.integrated-compat.source110.r53.v1"and flat["status"]=="PASS_INTEGRATED_SOURCE_ONLY"and flat["actual_source"]is True and flat["unit_count"]==64 and len(flat["files"])==110,"original complete-build input schema")
 ci=parse(take(q["composition_inverse"]));need(ci==D.metadata_inverse(D.encoded(prior_flat),flat_raw),"entire flat composition forward and reverse relation")
 relation=parse(files["COMPLETE110_DERIVATION.json"])
 need(relation["members"]==relations and relation["source82_byte_equal"]is True and relation["canonical_client14_byte_equal"]is True and relation["matching_other13_byte_equal"]is True,"all110 actual cross-endpoint byte relations")
 need(relation["parent_numeric_materialization"]==FROZEN["source_preparation_report"]and relation["parent_numeric_source_relation"]==FROZEN["complete_source_custody"],"genuine original numeric derivation is retained")
 need(relation["original_hia_counts"]==q["expected_source_counts"]and relation["original_limits"]==q["limits"]and relation["native_executed"]is False and relation["full_SOURCE_admission"]is None,"no population change or qualification inheritance")
 combined=dict(schema="r54.unified-page-stack.complete110-source-binding.v1",status="PASS_RECOMPUTED_BOTH_COMPLETE110_SOURCE_ENDPOINTS_ONLY",numeric_parent_source_relation=prior["source_relation"],unified_source_relation=relation,current_summary=prior["source_relation"]["current_summary"],complete110_relations=relations,all82_physical_inputs_byte_identical=True,all14_canonical_clients_byte_identical=True,other13_matching_clients_byte_identical=True,new_matching_client_bytes=199374,full_SOURCE_admission=None,native_executed=False,full3043_qualification=None)
 for e in list(watched.values()):take(e)
 return dict(index=I,origin=O,rows=rows,groups=groups,manifest=prior["manifest"],source_relation=combined,preparation_proof=proof,actual_preparation=S,numeric_parent_actual_preparation=prior["actual_preparation"],numeric_parent_preparation_proof=prior["preparation_proof"],watched_inputs=watched,ordered_readback=reads)
def verify(read,q):return verify_inputs(read,q,_inventory)
