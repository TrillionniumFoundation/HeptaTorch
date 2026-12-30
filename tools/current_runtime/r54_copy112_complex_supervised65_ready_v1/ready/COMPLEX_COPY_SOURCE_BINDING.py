"""Read and recompute the entire copy-entry and phase64 source preparation before original65.

The installed materializer is invoked only through its pure derive function.
No prior SOURCE, native, model or numerical qualification is inherited.
"""
import hashlib,json,types
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:
  need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def _inventory(D,root,names):return D.closed_tree(Path(root),names)
def verify_actual_preparation(S,proof,actual_rows):
 extra={"materialization_resource","runtime_input_readback","all_outputs_whole_readback","output_rows"}
 need(set(S)==set(proof)|extra and {k:S[k]for k in proof}==proof,"entire actual preparation proof equals fresh pure derivation")
 need(S["materialization_resource"]==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)and S["all_outputs_whole_readback"]is True and S["output_rows"]==actual_rows,"exact original preparation resources and all120 actual outputs")
 expected_reads=[r["input"]for r in proof["ordered_whole_reads"]]+proof["whole_input_rows"]
 records=S["runtime_input_readback"];need(type(records)is list and len(records)==len(expected_reads)==342,"all342 real preparation reads")
 versions={};keys={"st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"}
 for e,r in zip(expected_reads,records):
  need(set(r)=={"input","version","result"}and r["input"]==e and r["result"]==ident(e),"ordered actual full-input read record")
  v=r["version"];need(type(v)is dict and set(v)==keys and all(type(x)is int and x>=0 for x in v.values())and v["st_size"]==e["bytes"],"complete five-field actual file version")
  need(e["path"]not in versions or versions[e["path"]]==v,"same actual input version at every recorded read");versions[e["path"]]=v
 need(len(versions)==114,"all114 actual immutable inputs")
 return dict(input_files=114,ordered_reads=342,source_outputs=120)
def verify_inputs(read,q,inventory):
 need({k:q[k]for k in FROZEN}==FROZEN,"whole fixed smallint source endpoint")
 watched={};reads=[]
 def take(e):
  need(type(e)is dict and set(e)=={"path","bytes","sha256"},"exact input row")
  raw=read(e);need(type(raw)is bytes and pin(raw)==ident(e),"whole source preparation input")
  need(e["path"]not in watched or watched[e["path"]]==e,"one exact source identity")
  watched[e["path"]]=dict(e);reads.append(dict(input=e,result=pin(raw)));return raw
 materializer=take(q["materializer"]);packet_raw=take(q["materializer_packet"])
 D=types.ModuleType("complete_smallint_materializer_for_readonly_derivation");D.__file__=q["materializer"]["path"]
 exec(compile(materializer,D.__file__,"exec"),D.__dict__)
 need(D.pin(materializer)==ident(q["materializer"])and D.pin(packet_raw)==D.PACKET_PIN,"complete fixed derivation code and packet")
 files,proof=D.derive(take,D.parse(packet_raw))
 need(len(files)==120 and set(files)==set(D.EXPECTED_OUTPUTS)and all(pin(b)==D.EXPECTED_OUTPUTS[n]for n,b in files.items()),"entire120 recomputed source/metadata outputs")
 base=D.FROZEN["output"];need(base==str(Path(q["candidate"]).parent),"one fixed materialized output root")
 actual_rows={n:dict(path=base+"/"+n,**pin(b))for n,b in sorted(files.items())}
 for n,b in sorted(files.items()):need(take(actual_rows[n])==b,"whole recomputed output bytes: "+n)
 need(q["source_index"]==proof["source_index"]and q["origin_index"]==proof["origin_index"]and q["member_path_map"]==proof["member_path_map"],"all three exact current endpoints")
 need(q["composition_index"]==proof["composition_index"]and q["complete_source_custody"]==proof["derivation"],"whole flat composition and source relation")
 need(proof["source_members"]==110 and proof["changed_members"]==6 and proof["unchanged_members"]==104 and proof["whole_reads"]==228,"entire source population")
 report_raw=take(q["source_preparation_report"]);S=parse(report_raw)
 verify_actual_preparation(S,proof,actual_rows)
 request_row=dict(path=base+"/REQUEST.original.json",**pin(packet_raw));need(take(request_row)==packet_raw,"original actual complete packet bytes")
 handoff=parse(take(q["source_preparation_handoff"]))
 expected_handoff=dict(schema="r54.copy-entry-phase64.complete110-materialization-handoff.v1",status=proof["status"],report=q["source_preparation_report"],source_index=proof["source_index"],continuation=proof["unbound_continuation"],ready_for_SOURCE_execution=False,full_SOURCE_admission=None,full3043_qualification=None)
 need(handoff==expected_handoff,"complete original source-only handoff")
 inventory(D,base,set(files)|{"REPORT.json","REQUEST.original.json","HANDOFF.json"})
 I=parse(files["SOURCE_INDEX.json"]);O=parse(files["ORIGIN_SOURCE_INDEX.json"]);flat=parse(files["COMPOSITION_INDEX.json"])
 need(len(I)==len(O)==16 and {k:I[k]for k in q["expected_source_counts"]}==q["expected_source_counts"],"complete current sixteen-key index and actual source counts")
 need(I["limits"]==O["limits"]==q["limits"]and len(q["limits"])==14,"all14 unchanged original limits")
 need(all(I[k]is None and O[k]is None for k in("qualification","full_SOURCE_admission","actual_native")),"no inherited source/native qualification")
 need(flat["schema"]=="heptatorch.integrated-compat.source110.r53.v1"and flat["status"]=="PASS_INTEGRATED_SOURCE_ONLY"and flat["actual_source"]is True and flat["unit_count"]==64 and len(flat["files"])==110,"exact existing generic complete-build input schema")
 rows={};groups={};all_flat={}
 for g,d,count in D.GROUPS:
  need(len(I[g])==count and I[g]==O[g],"full source/client group")
  rows[g]=dict(I[g]);groups[g]={}
  for n,e in sorted(I[g].items()):
   name=d+"/"+n;need(e==actual_rows["candidate/"+name],"exact actual current member row")
   groups[g][n]=files["candidate/"+name];all_flat[name]=pin(groups[g][n])
 need(flat["files"]==all_flat and len(all_flat)==110,"all110 flat composition members")
 source=groups["source82"];runtime="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json"
 manifest=parse(source[mr]);relation=parse(files["COMPLETE110_SOURCE_RELATION.json"])
 need({k:relation["current_summary"][k]for k in("functions","blocks","instructions")}==proof["after_counts"]=={k:q["expected_source_counts"][k]for k in("functions","blocks","instructions")},"complete recomputed current source counts")
 need(relation["actual_changed_functions"]==["hardswish_inplace_phase64_r46_v1","rankn_to_copy_command"]and relation["all110_reverse_equal"]is True and relation["all104_unchanged"]is True and relation["shared_mixed_comparison_unchanged"]is True,"exact reviewed two-body change")
 need(manifest["runtime"]==dict(path="runtime.hepta",sha256=pin(source[runtime])["sha256"],**{k:q["expected_source_counts"][k]for k in("functions","blocks","instructions")}),"complete current runtime/manifest")
 for e in list(watched.values()):take(e)
 return dict(index=I,origin=O,rows=rows,groups=groups,manifest=manifest,source_relation=relation,preparation_proof=proof,actual_preparation=S,watched_inputs=watched,ordered_readback=reads)
def verify(read,q):return verify_inputs(read,q,_inventory)

FROZEN=parse('{"candidate":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/candidate","complete_source_custody":{"bytes":161468,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/COMPLETE110_SOURCE_RELATION.json","sha256":"88bac59d055114048d6e0fc1653051fce46eae93e9dcf167a39b6777bf8a18db"},"composition_index":{"bytes":20719,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/COMPOSITION_INDEX.json","sha256":"7bf71a71aa30d82d1ecc296f27daf1c2e5c5ef47c6803e5d3e5a229c9b44ba24"},"expected_source_counts":{"blocks":44359,"external_calls":26477,"functions":4470,"instructions":211317,"unit_count":64},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"materializer":{"bytes":44452,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-supervised65-controls-v1/MATERIALIZE_SOURCE110.py","sha256":"53df16951b0f3da1d08946a213deba15a2b328ad562d582709bc0ce7dc75bae4"},"materializer_packet":{"bytes":154090,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-supervised65-controls-v1/MATERIALIZER_PACKET.json","sha256":"f425a6ea27a9a1322a5f08897a722389317ccb7f6acef993691dc1467f83a25b"},"member_path_map":{"bytes":90104,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/MEMBER_PATH_MAP.json","sha256":"ccefe1e528999b886d77512c363c3794b9c27d57ff11ab3fed40b4d2248ab5a0"},"origin_index":{"bytes":42011,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/ORIGIN_SOURCE_INDEX.json","sha256":"d0250c4c5a875dfb2d1a589fa8fac6127f8e8448d1cc64a30f3397cca20b23de"},"source_index":{"bytes":42021,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/SOURCE_INDEX.json","sha256":"7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f"},"source_preparation_handoff":{"bytes":1056,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/HANDOFF.json","sha256":"983137fee0f92ac774e073a62d6d214d5389185bc0821774d6f5e319f7de4984"},"source_preparation_report":{"bytes":439825,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/REPORT.json","sha256":"1c79f3489c58dc971e42189412782ccb08ae9319ca682a714f1d63df71dd8ea5"}}')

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

UNIFIED_FROZEN=parse('{"candidate":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/candidate","complete_source_custody":{"bytes":92982,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/COMPLETE110_DERIVATION.json","sha256":"0a1c2bdf3d62ab1346113d94472cddde2a15e26bda9a9ad5ad523e921fe32617"},"composition_index":{"bytes":20724,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-page-stack-supervised65-controls-v1/COMPOSITION_INDEX.json","sha256":"b386d954d997bfed48793d3d9aec6dc8c9d6a681d918b5a5bbf23baca28168ca"},"composition_inverse":{"bytes":45923,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-page-stack-supervised65-controls-v1/COMPOSITION_WHOLE_INVERSE.json","sha256":"c702b9a265a7c367dba34dde2e7caa28167c359163f184f6d0b69eedbb56b2a3"},"expected_source_counts":{"blocks":44359,"external_calls":26477,"functions":4470,"instructions":211317,"unit_count":64},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"materializer":{"bytes":43510,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-page-stack-supervised65-controls-v1/MATERIALIZE_UNIFIED_SOURCE110.py","sha256":"009ec7d0728c55768dbdc9e997fc6a38e633ca86b8a905cf0b8d17bddba4712f"},"materializer_packet":{"bytes":447554,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-page-stack-supervised65-controls-v1/UNIFIED_MATERIALIZER_PACKET.json","sha256":"5d099bfa75dfab18d04f12b40db0d7f530aac438534a80b02e009a3a5b1f85c7"},"member_path_map":{"bytes":91835,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/MEMBER_PATH_MAP.prepared.json","sha256":"c8de6abbb68cded277e9526ac3892ccdb3aa1c29dea83d7c2800b2ec113a3a85"},"origin_index":{"bytes":43257,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/ORIGIN_SOURCE_INDEX.prepared.json","sha256":"32a26a8d0dc993dc3d795349daaf4dd5cfe1c4cdefb0c212cbb388d37ceacd0f"},"source_index":{"bytes":43277,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/SOURCE_INDEX.prepared.json","sha256":"378a4edbf142be415dad55f242911b434b07e23f1909cffab1797f8a9e910761"},"source_preparation_handoff":{"bytes":1118,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/HANDOFF.json","sha256":"787dcb2d4d1828e5ba14bd135a88b2e5131ba479add7014fbba8ce292059d457"},"source_preparation_report":{"bytes":447994,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/REPORT.json","sha256":"33aeeea3ac03857b66c253c7552cf0115148ec160fb11efc9970dc48d263db17"}}')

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

LOGICAL_NOT_FROZEN=parse('{"candidate":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/candidate","complete_source_custody":{"bytes":161284,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/COMPLETE110_SOURCE_RELATION.json","sha256":"f5b8a08ae6550866602f1b058ceb7c8447be5a12809a4b405ba5d2ee53938304"},"composition_index":{"bytes":20712,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/COMPOSITION_INDEX.json","sha256":"24a361eacadd00926c83c66427aed82b36230912d184d9f573ca34e662f409fa"},"composition_inverse":{"bytes":46761,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/COMPOSITION_WHOLE_INVERSE.json","sha256":"ed407183e03224b79c3f0e5b56879b374007cf76a98d88c425198fa3b3a2cbcf"},"expected_source_counts":{"blocks":44363,"external_calls":26479,"functions":4470,"instructions":211338,"unit_count":64},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"materializer":{"bytes":48140,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/MATERIALIZE_LOGICAL_NOT_SOURCE110.py","sha256":"0c1564f086d7ae6e52bd27eb606884459e4a03715d735944f093421c7b793b23"},"materializer_packet":{"bytes":228366,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/LOGICAL_NOT_MATERIALIZER_PACKET.json","sha256":"6a960b3f160023e6a09a2e14e1714afecb0be798426b9a845abad800eac7b173"},"member_path_map":{"bytes":91018,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/MEMBER_PATH_MAP.json","sha256":"ed3a890b180ccb69c707498372d9982a890e239b27bc41d489c80072ee444842"},"origin_index":{"bytes":41275,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/ORIGIN_SOURCE_INDEX.json","sha256":"cc960070affbc42875d65d3751eb0b2ddfd9183e4fcf36d765b412aa05a8d044"},"source_index":{"bytes":41254,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/SOURCE_INDEX.json","sha256":"f7ecf1f932293354c7e696b9d2376f19e3755b8dac9ef84bd9dd467f8c79540e"},"source_preparation_handoff":{"bytes":1028,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/HANDOFF.json","sha256":"b8d4a7e7d504626a233de1770c2c0b33cc9b8ce9e51e5767c459ddb478201884"},"source_preparation_report":{"bytes":452678,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/REPORT.json","sha256":"473f087203b867da2227223e559cabf98de6ec1b323331546c16a91691872425"}}')

# Preserve and execute the full logical_not, unified and numeric parent gates.
_copy112_parent_verify_inputs=verify_inputs

def verify_actual_copy112_preparation(S,proof,actual_rows):
 # This original whole-report/read-sequence check has the same 115/345/121 population.
 return verify_actual_logical_not_preparation(S,proof,actual_rows)

def copy112_tool_json(raw):
 v=parse(raw)
 if 'content'in v:
  need(not v.get('isError',False),'successful original copy112 MCP evidence')
  texts=[x['text']for x in v['content']if x['type']=='text'];need(len(texts)==1,'one original structured copy112 MCP result');return parse(texts[0])
 return v

def copy112_stream_bytes(r):
 b=bytes.fromhex(r['bytes_hex']);need(r['offset']==0 and r['eof']is True and r['next_offset']==r['size']==len(b)and r['text'].encode()==b,'whole copy112 stream and EOF');return b

def verify_copy112_execution(read,q,report,code,packet):
 e=q['source_preparation_execution'];need(set(e)=={'job_id','launch','start','status','streams'},'complete source execution binding')
 launch=parse(read(e['launch']));start=copy112_tool_json(read(e['start']));status=copy112_tool_json(read(e['status']));streams=copy112_tool_json(read(e['streams']))
 need(launch==dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B','-c',code.decode()],cwd='/home/qq/HeptaTorch-work',env={'PYTHONHASHSEED':'0'},stdin=packet.decode(),timeout_seconds=35,memory_max_bytes=268435456,nice=19,idempotency_key='r54-copy112-autograd-source110-materialization-v1'),'entire original source preparation invocation and resources')
 job=start['job'];job_id=job['id']
 need(job_id==e['job_id']and start['reused']is False and start['audit_recorded']is True and start['launch']['ok']is True
      and job['launch_state']=='launched'and job['launch_error']is None and job['host']=='ai395'and job['execution_mode']=='operator'
      and job['executable']==launch['executable']and job['args']==launch['args']and job['cwd']==launch['cwd']
      and job['env_keys']==['PYTHONHASHSEED']and job['idempotency_key']==launch['idempotency_key'],'whole genuine new source launch')
 need(status['job_id']==streams['job_id']==job_id and status['state']=='succeeded'and type(status['exit_code'])is int and status['exit_code']==0
      and status['timed_out']is False and status['cancelled']is False and status['automatic_retry']is False
      and status['output_complete']is True and status['output_durable']is True and status['terminal_publication_confirmed']is True,
      'authoritative successful source terminal without timeout or retry')
 stdout=copy112_stream_bytes(streams['stdout']);stderr=copy112_stream_bytes(streams['stderr'])
 expected=dict(status=report['status'],report=q['source_preparation_report'],handoff=q['source_preparation_handoff'],source_members=110,changed_members=6,full_SOURCE_admission=None)
 need(not stderr and stdout==(json.dumps(expected,sort_keys=True)+'\n').encode(),'complete source stdout binds current report and handoff')
 for name,raw in(('stdout',stdout),('stderr',stderr)):
  need(status['log_bytes'][name]==dict(seen=len(raw),stored=len(raw))and status['log_synced'][name]is True
       and status['log_truncated'][name]is False and status['log_errors'][name]is None,'whole durable source streams')
 return dict(job_id=job_id,launch=e['launch'],start=e['start'],status=e['status'],streams=e['streams'],stdout_bytes=len(stdout),stderr_bytes=0)

def verify_inputs(read,q,inventory):
 need(type(COPY112_FROZEN)is dict and q.get("ready")is True
      and {k:q.get(k)for k in COPY112_FROZEN}==COPY112_FROZEN,
      "genuine complete copy112 preparation must be bound before any read")
 parent_q=dict(q);parent_q.update(LOGICAL_NOT_FROZEN)
 prior=_copy112_parent_verify_inputs(read,parent_q,inventory)
 watched=dict(prior["watched_inputs"]);reads=list(prior["ordered_readback"])
 def take(e):
  need(type(e)is dict and set(e)=={"path","bytes","sha256"},"exact whole copy112 input row")
  raw=read(e);need(type(raw)is bytes and pin(raw)==ident(e),"whole copy112 source input")
  need(e["path"]not in watched or watched[e["path"]]==e,"one identity across all four source endpoints")
  watched[e["path"]]=dict(e);reads.append(dict(input=e,result=pin(raw)));return raw
 code=take(q["materializer"]);packet_raw=take(q["materializer_packet"])
 D=types.ModuleType("complete_copy112_materializer_readonly_derivation");D.__file__=q["materializer"]["path"]
 exec(compile(code,D.__file__,"exec",dont_inherit=True,optimize=0),D.__dict__)
 need(D.pin(code)==ident(q["materializer"])and D.pin(packet_raw)==D.PACKET_PIN,"entire fixed copy112 producer and packet")
 files,proof=D.derive(take,D.parse(packet_raw))
 need(len(files)==121 and set(files)==set(D.EXPECTED_OUTPUTS)
      and all(pin(b)==D.EXPECTED_OUTPUTS[n]for n,b in files.items()),"all121 recomputed current outputs")
 base=D.FROZEN["output"];need(base==str(Path(q["candidate"]).parent),"one current copy112 source directory")
 actual_rows={n:dict(path=base+"/"+n,**pin(b))for n,b in sorted(files.items())}
 for n,b in sorted(files.items()):need(take(actual_rows[n])==b,"whole current copy112 output: "+n)
 need(q["source_index"]==proof["source_index"]and q["origin_index"]==proof["origin_index"]
      and q["member_path_map"]==proof["member_path_map"]and q["complete_source_custody"]==proof["derivation"]
      and q["composition_index"]==proof["composition_index"],"all five exact copy112 endpoints")
 need(proof["source_members"]==110 and proof["changed_members"]==6 and proof["unchanged_members"]==104
      and proof["whole_reads"]==230 and len(proof["whole_input_rows"])==115,"complete seven-function source population")
 S=parse(take(q["source_preparation_report"]));verify_actual_copy112_preparation(S,proof,actual_rows)
 need(take(dict(path=base+"/REQUEST.original.json",**pin(packet_raw)))==packet_raw,"whole actual copy112 preparation request")
 expected_handoff=dict(schema="r54.copy112-autograd.complete110-materialization-handoff.v1",status=proof["status"],
      report=q["source_preparation_report"],source_index=proof["source_index"],continuation=proof["unbound_continuation"],
      ready_for_SOURCE_execution=False,full_SOURCE_admission=None,full3043_qualification=None)
 need(parse(take(q["source_preparation_handoff"]))==expected_handoff,"whole genuine copy112 source-only handoff")
 execution=verify_copy112_execution(take,q,S,code,packet_raw)
 inventory(D,base,set(files)|{"REPORT.json","REQUEST.original.json","HANDOFF.json"})
 I=parse(files["SOURCE_INDEX.json"]);O=parse(files["ORIGIN_SOURCE_INDEX.json"])
 need(len(I)==len(O)==16 and {k:I[k]for k in q["expected_source_counts"]}==q["expected_source_counts"]
      ==dict(functions=4470,blocks=44423,instructions=211711,external_calls=26562,unit_count=64),
      "whole sixteen-key current index and actual combined source counts")
 need(I["limits"]==O["limits"]==prior["index"]["limits"]==q["limits"]and len(q["limits"])==14,"all14 original limits preserved")
 need(all(I[k]is None and O[k]is None for k in("qualification","full_SOURCE_admission","actual_native")),"no source-index execution qualification")
 rows={};groups={};flat_files={};relations={}
 for g,d,count in D.GROUPS:
  need(len(I[g])==count and I[g]==O[g]and set(I[g])==set(prior["rows"][g]),"all original source and client names")
  rows[g]=dict(I[g]);groups[g]={}
  for n,e in sorted(I[g].items()):
   name=d+"/"+n;need(e==actual_rows["candidate/"+name],"entire actual copy112 member")
   before=prior["groups"][g][n];after=files["candidate/"+name];groups[g][n]=after;flat_files[name]=pin(after)
   relations[(g,n)]=dict(group=g,name=n,before=prior["rows"][g][n],after=e,byte_equal=before==after)
 expected_members=sorted(("source82",n.removeprefix("source82/"))for n in D.FROZEN["changed_members"])
 need(sorted(k for k,r in relations.items()if not r["byte_equal"])==expected_members
      and len(expected_members)==6 and len(relations)==110,"only runtime/four fixed units/manifest change")
 need(groups["client14"]==prior["groups"]["client14"]and groups["canonical_client14"]==prior["groups"]["canonical_client14"],"all28 complete client bytes unchanged")
 flat_raw=take(q["composition_index"]);flat=parse(flat_raw)
 prior_flat_raw=take(LOGICAL_NOT_FROZEN["composition_index"]);prior_flat=parse(prior_flat_raw)
 expected_flat=dict(prior_flat);expected_flat["files"]=flat_files;expected_flat["source_relation"]=q["complete_source_custody"]
 need(D.encoded(expected_flat)==flat_raw and flat==expected_flat,"whole generic composition and all110 exact identities")
 need(flat["schema"]=="heptatorch.integrated-compat.source110.r53.v1"and flat["status"]=="PASS_INTEGRATED_SOURCE_ONLY"
      and flat["actual_source"]is True and flat["unit_count"]==64 and len(flat["files"])==110,"original full-build input schema")
 need(parse(take(q["composition_inverse"]))==D.metadata_inverse(prior_flat_raw,flat_raw),"entire logical_not/current composition inverse")
 relation=parse(files["COMPLETE110_SOURCE_RELATION.json"])
 need(len(relation["members"])==110 and {(r["group"],r["name"]):r for r in relation["members"]}==relations,"all110 actual endpoint relations")
 need(relation["parent_actual"]==LOGICAL_NOT_FROZEN["source_preparation_report"]
      and relation["parent_relation"]==LOGICAL_NOT_FROZEN["complete_source_custody"],"entire actual logical_not parent retained")
 need(relation["all110_reverse_equal"]is True and relation["all104_unchanged"]is True
      and relation["all28_client_bytes_unchanged"]is True and relation["unchanged_function_count"]==4463,
      "all complete original function/source inverse populations")
 expected_functions=sorted(("retained_enable","r45_leaf_view_route","scanad3845_basic","retainedlayout_leaf_valid",
      "gradient_get_public","rankn_cast_ad_view_backward_r46_v1","normalization_cast_capture_r46_v1"))
 need(relation["actual_changed_functions"]==expected_functions
      and relation["complete64_external_call_occurrences"]==dict(before=26479,after=26562),"all seven changed original functions and all current calls")
 need(set(relation["preserved_logical_not_functions"])=={"rankn_logical_not_common_tensor","rankn_logical_not_value"},"both actual logical_not function bodies retained")
 need({k:relation["current_summary"][k]for k in("functions","blocks","instructions")}==proof["after_counts"]
      and relation["original_summary"]==prior["source_relation"]["current_summary"]and relation["original_limits"]==q["limits"],
      "complete original/current64 source parser results")
 need(relation["native_executed"]is False and relation["full_SOURCE_admission"]is None,"no transferred execution qualification")
 runtime="tools/current_runtime/source/runtime.hepta";manifest=parse(groups["source82"]["tools/current_runtime/source/manifest.json"])
 need(manifest["runtime"]==dict(path="runtime.hepta",sha256=pin(groups["source82"][runtime])["sha256"],
      **{k:q["expected_source_counts"][k]for k in("functions","blocks","instructions")}),"whole current runtime/manifest binding")
 combined=dict(schema="r54.copy112-autograd.complete110-source-binding.v1",status="PASS_RECOMPUTED_FOUR_COMPLETE110_SOURCE_ENDPOINTS_ONLY",
      parent_source_relation=prior["source_relation"],copy112_source_relation=relation,current_summary=relation["current_summary"],
      complete110_relations=[relations[(r["group"],r["name"])]for r in relation["members"]],all104_unchanged=True,
      all28_client_bytes_identical=True,changed_source_files=6,changed_functions=7,both_logical_not_bodies_retained=True,
      prior_object_equality_required=False,prior_native_qualification_inherited=False,full_SOURCE_admission=None,
      native_executed=False,full3043_qualification=None,genuine_materialization_execution=execution)
 for e in list(watched.values()):take(e)
 return dict(index=I,origin=O,rows=rows,groups=groups,manifest=manifest,source_relation=combined,
      preparation_proof=proof,actual_preparation=S,logical_not_parent_actual_preparation=prior["actual_preparation"],
      unified_parent_actual_preparation=prior["unified_parent_actual_preparation"],
      numeric_parent_actual_preparation=prior["numeric_parent_actual_preparation"],watched_inputs=watched,ordered_readback=reads)

def verify(read,q):return verify_inputs(read,q,_inventory)

COPY112_FROZEN=parse('{"actual_source_job":"1a2c86e1985-49c7-26af9","candidate":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-source110-v1/candidate","complete_source_custody":{"bytes":169443,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-source110-v1/COMPLETE110_SOURCE_RELATION.json","sha256":"db2cc7fa1db372491b7b79ada733851823ee063d4a9c132066a5fcb277fbfeda"},"composition_index":{"bytes":20717,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-source110-v1/COMPOSITION_INDEX.json","sha256":"5810fb0569099a1f4c6aa9c0445ded306243ef478048d3ea98661ad27adda534"},"composition_inverse":{"bytes":48350,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-supervised65-controls-v1/COMPOSITION_WHOLE_INVERSE.json","sha256":"ab7019bfc9232269f49d1501fc1e9f8ffdf67b95241aa17a073fbd8f723520d4"},"expected_source_counts":{"blocks":44423,"external_calls":26562,"functions":4470,"instructions":211711,"unit_count":64},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"materializer":{"bytes":50089,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-supervised65-controls-v1/MATERIALIZE_COPY112_SOURCE110.py","sha256":"6f31ca230945ec2ed093f60d6a8be6b474ed2fdab47e3fa355f0a49794e04730"},"materializer_packet":{"bytes":667603,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-supervised65-controls-v1/COPY112_MATERIALIZER_PACKET.json","sha256":"5d66aee985bdb93474214c3100ab57b010bc240c3a626490852cbdbaa46a84b8"},"member_path_map":{"bytes":89535,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-source110-v1/MEMBER_PATH_MAP.json","sha256":"75e9d3738aaaf04973b4565328fe79bcca84140e7c82b5a2653d9cf9c93ad058"},"origin_index":{"bytes":41781,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-source110-v1/ORIGIN_SOURCE_INDEX.json","sha256":"d74f968ab8f60503c0fe1713af059233684bf610e9c899f0f142d954ca548be1"},"source_index":{"bytes":41792,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-source110-v1/SOURCE_INDEX.json","sha256":"6bac3c1eaab911c690550805a45702822568c954795c2b73c5764d978505c3ad"},"source_preparation_execution":{"job_id":"1a2c86e1985-49c7-26af9","launch":{"bytes":799627,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-supervised65-controls-v1/SOURCE_MATERIALIZATION_LAUNCH.json","sha256":"804b7ffcdf231988f1de903a0c2e73edd6370968738cc330f6fe3ab28d958517"},"start":{"bytes":53576,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-supervised65-controls-v1/H_SOURCE_START.raw.json","sha256":"9a62e9cd7c2e9559d7300fb4d186a83907fb200ac1324d933540c9b7d00e9700"},"status":{"bytes":730,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-supervised65-controls-v1/H_SOURCE_STATUS.raw.json","sha256":"6447a2e9bd0851928dd61e1cc1570e52783dec188cb1e8ed57ae35b80e5f2627"},"streams":{"bytes":2190,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-supervised65-controls-v1/H_SOURCE_STREAMS.raw.json","sha256":"3ae88822406240396377498127c9958c71f89dd8cbf90d94dc8865c720b4f0c7"}},"source_preparation_handoff":{"bytes":1048,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-source110-v1/HANDOFF.json","sha256":"9755de39ad915783ad02bf38382ee630ed234e80a449b47bfa45578ac1a52708"},"source_preparation_report":{"bytes":441929,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-source110-v1/REPORT.json","sha256":"e9ed3e351a30405762278cb100cded8cb53a177531074b01c4c6f728434d2200"}}')

# Preserve and execute the complete copy112, logical_not, unified and numeric parent gates.
_complex_copy_parent_verify_inputs=verify_inputs

def verify_actual_complex_copy_preparation(S,proof,actual_rows):
 # This original whole-report/read-sequence check has the same 115/345/121 population.
 return verify_actual_copy112_preparation(S,proof,actual_rows)

def complex_copy_tool_json(raw):
 v=parse(raw)
 if 'content'in v:
  need(not v.get('isError',False),'successful original copy112 MCP evidence')
  texts=[x['text']for x in v['content']if x['type']=='text'];need(len(texts)==1,'one original structured copy112 MCP result');return parse(texts[0])
 return v

def complex_copy_stream_bytes(r):
 b=bytes.fromhex(r['bytes_hex']);need(r['offset']==0 and r['eof']is True and r['next_offset']==r['size']==len(b)and r['text'].encode()==b,'whole copy112 stream and EOF');return b

def verify_complex_copy_execution(read,q,report,code,packet):
 e=q['source_preparation_execution'];need(set(e)=={'job_id','launch','start','status','streams'},'complete source execution binding')
 launch=parse(read(e['launch']));start=complex_copy_tool_json(read(e['start']));status=complex_copy_tool_json(read(e['status']));streams=complex_copy_tool_json(read(e['streams']))
 need(launch==dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B','-c',code.decode()],cwd='/home/qq/HeptaTorch-work',env={'PYTHONHASHSEED':'0'},stdin=packet.decode(),timeout_seconds=35,memory_max_bytes=268435456,nice=19,idempotency_key='r54-copy112-complex-logical-not-source110-materialization-v1'),'entire original source preparation invocation and resources')
 job=start['job'];job_id=job['id']
 need(job_id==e['job_id']and start['reused']is False and start['audit_recorded']is True and start['launch']['ok']is True
      and job['launch_state']=='launched'and job['launch_error']is None and job['host']=='ai395'and job['execution_mode']=='operator'
      and job['executable']==launch['executable']and job['args']==launch['args']and job['cwd']==launch['cwd']
      and job['env_keys']==['PYTHONHASHSEED']and job['idempotency_key']==launch['idempotency_key'],'whole genuine new source launch')
 need(status['job_id']==streams['job_id']==job_id and status['state']=='succeeded'and type(status['exit_code'])is int and status['exit_code']==0
      and status['timed_out']is False and status['cancelled']is False and status['automatic_retry']is False
      and status['output_complete']is True and status['output_durable']is True and status['terminal_publication_confirmed']is True,
      'authoritative successful source terminal without timeout or retry')
 stdout=complex_copy_stream_bytes(streams['stdout']);stderr=complex_copy_stream_bytes(streams['stderr'])
 expected=dict(status=report['status'],report=q['source_preparation_report'],handoff=q['source_preparation_handoff'],source_members=110,changed_members=3,full_SOURCE_admission=None)
 need(not stderr and stdout==(json.dumps(expected,sort_keys=True)+'\n').encode(),'complete source stdout binds current report and handoff')
 for name,raw in(('stdout',stdout),('stderr',stderr)):
  need(status['log_bytes'][name]==dict(seen=len(raw),stored=len(raw))and status['log_synced'][name]is True
       and status['log_truncated'][name]is False and status['log_errors'][name]is None,'whole durable source streams')
 return dict(job_id=job_id,launch=e['launch'],start=e['start'],status=e['status'],streams=e['streams'],stdout_bytes=len(stdout),stderr_bytes=0)

def verify_inputs(read,q,inventory):
 need(type(COMPLEX_COPY_FROZEN)is dict and q.get("ready")is True
      and {k:q.get(k)for k in COMPLEX_COPY_FROZEN}==COMPLEX_COPY_FROZEN,
      "genuine complete complex-copy preparation must be bound before any read")
 parent_q=dict(q);parent_q.update(COPY112_FROZEN)
 prior=_complex_copy_parent_verify_inputs(read,parent_q,inventory)
 watched=dict(prior["watched_inputs"]);reads=list(prior["ordered_readback"])
 def take(e):
  need(type(e)is dict and set(e)=={"path","bytes","sha256"},"exact whole copy112 input row")
  raw=read(e);need(type(raw)is bytes and pin(raw)==ident(e),"whole copy112 source input")
  need(e["path"]not in watched or watched[e["path"]]==e,"one identity across all five source endpoints")
  watched[e["path"]]=dict(e);reads.append(dict(input=e,result=pin(raw)));return raw
 code=take(q["materializer"]);packet_raw=take(q["materializer_packet"])
 D=types.ModuleType("complete_complex_copy_materializer_readonly_derivation");D.__file__=q["materializer"]["path"]
 exec(compile(code,D.__file__,"exec",dont_inherit=True,optimize=0),D.__dict__)
 need(D.pin(code)==ident(q["materializer"])and D.pin(packet_raw)==D.PACKET_PIN,"entire fixed copy112 producer and packet")
 files,proof=D.derive(take,D.parse(packet_raw))
 need(len(files)==121 and set(files)==set(D.EXPECTED_OUTPUTS)
      and all(pin(b)==D.EXPECTED_OUTPUTS[n]for n,b in files.items()),"all121 recomputed current outputs")
 base=D.FROZEN["output"];need(base==str(Path(q["candidate"]).parent),"one current copy112 source directory")
 actual_rows={n:dict(path=base+"/"+n,**pin(b))for n,b in sorted(files.items())}
 for n,b in sorted(files.items()):need(take(actual_rows[n])==b,"whole current copy112 output: "+n)
 need(q["source_index"]==proof["source_index"]and q["origin_index"]==proof["origin_index"]
      and q["member_path_map"]==proof["member_path_map"]and q["complete_source_custody"]==proof["derivation"]
      and q["composition_index"]==proof["composition_index"],"all five exact copy112 endpoints")
 need(proof["source_members"]==110 and proof["changed_members"]==3 and proof["unchanged_members"]==107
      and proof["whole_reads"]==230 and len(proof["whole_input_rows"])==115,"complete three-function complex source population")
 S=parse(take(q["source_preparation_report"]));verify_actual_complex_copy_preparation(S,proof,actual_rows)
 need(take(dict(path=base+"/REQUEST.original.json",**pin(packet_raw)))==packet_raw,"whole actual copy112 preparation request")
 expected_handoff=dict(schema="r54.copy112-complex-logical-not.complete110-materialization-handoff.v1",status=proof["status"],
      report=q["source_preparation_report"],source_index=proof["source_index"],continuation=proof["unbound_continuation"],
      ready_for_SOURCE_execution=False,full_SOURCE_admission=None,full3043_qualification=None)
 need(parse(take(q["source_preparation_handoff"]))==expected_handoff,"whole genuine copy112 source-only handoff")
 execution=verify_complex_copy_execution(take,q,S,code,packet_raw)
 inventory(D,base,set(files)|{"REPORT.json","REQUEST.original.json","HANDOFF.json"})
 I=parse(files["SOURCE_INDEX.json"]);O=parse(files["ORIGIN_SOURCE_INDEX.json"])
 need(len(I)==len(O)==16 and {k:I[k]for k in q["expected_source_counts"]}==q["expected_source_counts"]
      ==dict(functions=4470,blocks=44425,instructions=211740,external_calls=26562,unit_count=64),
      "whole sixteen-key current index and actual combined source counts")
 need(I["limits"]==O["limits"]==prior["index"]["limits"]==q["limits"]and len(q["limits"])==14,"all14 original limits preserved")
 need(all(I[k]is None and O[k]is None for k in("qualification","full_SOURCE_admission","actual_native")),"no source-index execution qualification")
 rows={};groups={};flat_files={};relations={}
 for g,d,count in D.GROUPS:
  need(len(I[g])==count and I[g]==O[g]and set(I[g])==set(prior["rows"][g]),"all original source and client names")
  rows[g]=dict(I[g]);groups[g]={}
  for n,e in sorted(I[g].items()):
   name=d+"/"+n;need(e==actual_rows["candidate/"+name],"entire actual copy112 member")
   before=prior["groups"][g][n];after=files["candidate/"+name];groups[g][n]=after;flat_files[name]=pin(after)
   relations[(g,n)]=dict(group=g,name=n,before=prior["rows"][g][n],after=e,byte_equal=before==after)
 expected_members=sorted(("source82","tools/current_runtime/source/"+n)for n in("runtime.hepta","units/scan3920v1_08.hepta","manifest.json"))
 need(sorted(k for k,r in relations.items()if not r["byte_equal"])==expected_members
      and len(expected_members)==3 and len(relations)==110,"only runtime/unit08/manifest change")
 need(groups["client14"]==prior["groups"]["client14"]and groups["canonical_client14"]==prior["groups"]["canonical_client14"],"all28 complete client bytes unchanged")
 flat_raw=take(q["composition_index"]);flat=parse(flat_raw)
 prior_flat_raw=take(COPY112_FROZEN["composition_index"]);prior_flat=parse(prior_flat_raw)
 expected_flat=dict(prior_flat);expected_flat["files"]=flat_files;expected_flat["source_relation"]=q["complete_source_custody"]
 need(D.encoded(expected_flat)==flat_raw and flat==expected_flat,"whole generic composition and all110 exact identities")
 need(flat["schema"]=="heptatorch.integrated-compat.source110.r53.v1"and flat["status"]=="PASS_INTEGRATED_SOURCE_ONLY"
      and flat["actual_source"]is True and flat["unit_count"]==64 and len(flat["files"])==110,"original full-build input schema")
 need(parse(take(q["composition_inverse"]))==D.metadata_inverse(prior_flat_raw,flat_raw),"entire copy112/current composition inverse")
 relation=parse(files["COMPLETE110_SOURCE_RELATION.json"])
 need(len(relation["members"])==110 and {(r["group"],r["name"]):r for r in relation["members"]}==relations,"all110 actual endpoint relations")
 need(relation["parent_actual"]==COPY112_FROZEN["source_preparation_report"]
      and relation["parent_relation"]==COPY112_FROZEN["complete_source_custody"],"entire actual copy112 parent retained")
 need(relation["all110_reverse_equal"]is True and relation["all107_unchanged"]is True
      and relation["all28_client_bytes_unchanged"]is True and relation["unchanged_function_count"]==4467,
      "all complete original function/source inverse populations")
 expected_functions=sorted(("rankn_logical_not_common_tensor","rankn_logical_not_fill","rankn_logical_not_value"))
 need(relation["actual_changed_functions"]==expected_functions
      and relation["complete64_external_call_occurrences"]==dict(before=26562,after=26562),"all three current complex functions and all current calls")
 copy_functions={"retained_enable","r45_leaf_view_route","scanad3845_basic","retainedlayout_leaf_valid","gradient_get_public","rankn_cast_ad_view_backward_r46_v1","normalization_cast_capture_r46_v1"}
 patch=parse(files["PATCH_WITH_WHOLE_INVERSES.json"])
 need(set(relation["preserved_copy_functions"])==copy_functions and relation["preserved_copy_functions"]==patch["preserved_copy_functions"],"all seven complete actual copy bodies retained")
 for name,witness in relation["preserved_copy_functions"].items():
  need(pin(witness["whole_utf8"].encode())==witness["pin"],"whole unchanged copy witness identity")
 need({k:relation["current_summary"][k]for k in("functions","blocks","instructions")}==proof["after_counts"]
      and relation["original_summary"]==prior["source_relation"]["current_summary"]and relation["original_limits"]==q["limits"],
      "complete original/current64 source parser results")
 need(relation["native_executed"]is False and relation["full_SOURCE_admission"]is None,"no transferred execution qualification")
 runtime="tools/current_runtime/source/runtime.hepta";manifest=parse(groups["source82"]["tools/current_runtime/source/manifest.json"])
 need(manifest["runtime"]==dict(path="runtime.hepta",sha256=pin(groups["source82"][runtime])["sha256"],
      **{k:q["expected_source_counts"][k]for k in("functions","blocks","instructions")}),"whole current runtime/manifest binding")
 combined=dict(schema="r54.copy112-complex-logical-not.complete110-source-binding.v1",status="PASS_RECOMPUTED_FIVE_COMPLETE110_SOURCE_ENDPOINTS_ONLY",
      parent_source_relation=prior["source_relation"],complex_logical_not_source_relation=relation,current_summary=relation["current_summary"],
      complete110_relations=[relations[(r["group"],r["name"])]for r in relation["members"]],all107_unchanged=True,
      all28_client_bytes_identical=True,changed_source_files=3,changed_functions=3,all_seven_copy_bodies_retained=True,
      prior_object_equality_required=False,prior_native_qualification_inherited=False,full_SOURCE_admission=None,
      native_executed=False,full3043_qualification=None,genuine_materialization_execution=execution)
 for e in list(watched.values()):take(e)
 return dict(index=I,origin=O,rows=rows,groups=groups,manifest=manifest,source_relation=combined,
      preparation_proof=proof,actual_preparation=S,copy112_parent_actual_preparation=prior["actual_preparation"],
      logical_not_parent_actual_preparation=prior["logical_not_parent_actual_preparation"],
      unified_parent_actual_preparation=prior["unified_parent_actual_preparation"],
      numeric_parent_actual_preparation=prior["numeric_parent_actual_preparation"],watched_inputs=watched,ordered_readback=reads)

def verify(read,q):return verify_inputs(read,q,_inventory)

COMPLEX_COPY_FROZEN=parse('{"actual_source_job":"1a2c8960259-49c7-2721d","candidate":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-source110-v1/candidate","complete_source_custody":{"bytes":252949,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-source110-v1/COMPLETE110_SOURCE_RELATION.json","sha256":"21bb541a9c6af59349798baa10c13775db93847eebb33b4dbb3a687bd9288e94"},"composition_index":{"bytes":20728,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-source110-v1/COMPOSITION_INDEX.json","sha256":"73463b7d65485e91e332535404117e6532e43f3e37bfd546512385a25615547a"},"composition_inverse":{"bytes":46779,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-supervised65-controls-v1/COMPOSITION_WHOLE_INVERSE.json","sha256":"a066b179b2da765f19ab14c285d357aadef6f97373232d6292fea187962f6b4c"},"expected_source_counts":{"blocks":44425,"external_calls":26562,"functions":4470,"instructions":211740,"unit_count":64},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"materializer":{"bytes":49882,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-supervised65-controls-v1/MATERIALIZE_COMPLEX_COPY_SOURCE110.py","sha256":"0db80edf2557a7c3c45901948e970815293b824d1fa6d1eb58d5337af456f5b4"},"materializer_packet":{"bytes":454824,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-supervised65-controls-v1/COMPLEX_COPY_MATERIALIZER_PACKET.json","sha256":"b47aa82a3123cfa6fd8f6f6982865657328915112ecc3b222a85490bca342f54"},"member_path_map":{"bytes":91362,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-source110-v1/MEMBER_PATH_MAP.json","sha256":"111e2df00894d4d52a074ef58afbb2df858f16313d9bc317b9535b8d19504a2a"},"origin_index":{"bytes":43023,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-source110-v1/ORIGIN_SOURCE_INDEX.json","sha256":"d76776843b173b0c2fd524a09edffee9a88d7e5a870ed4723ce8d2d4bcb8b018"},"source_index":{"bytes":43040,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-source110-v1/SOURCE_INDEX.json","sha256":"e1bc1fa97cebdde604129cff5dbf4cade487412b3d4f1df23cb25ca8a391a050"},"source_preparation_execution":{"job_id":"1a2c8960259-49c7-2721d","launch":{"bytes":564657,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-supervised65-controls-v1/SOURCE_MATERIALIZATION_LAUNCH.json","sha256":"f65e5ca9d499b74a59ea98d7c1bd40deda3f669ca23732bfc61082a66b5612cd"},"start":{"bytes":53393,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-supervised65-controls-v1/H_SOURCE_START.raw.json","sha256":"f94dcb8853d1f9ae7fe4506603b238bc4ec083e1ec6474a990d9ce59e6b94888"},"status":{"bytes":730,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-supervised65-controls-v1/H_SOURCE_STATUS.raw.json","sha256":"f47861b37c6ddf26e94f2ea4582b012c64adb0e0590a592e53de3f476f629167"},"streams":{"bytes":2256,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-supervised65-controls-v1/H_SOURCE_STREAMS.raw.json","sha256":"784f7da8e2aed2b4c10040ef53b39b8d77cacd6a0761339bbd4c68bdf56beda5"}},"source_preparation_handoff":{"bytes":1092,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-source110-v1/HANDOFF.json","sha256":"83cffd287d3a96fd1e487a421c65b1adc57cc94588d23cb5d9427eda41f6e577"},"source_preparation_report":{"bytes":446411,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-logical-not-source110-v1/REPORT.json","sha256":"fc4dcbdbc98993d9f828473bd3267e8b5af2b8dfc5a6764ed656486c3497fb44"}}')
