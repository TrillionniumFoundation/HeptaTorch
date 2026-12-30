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
