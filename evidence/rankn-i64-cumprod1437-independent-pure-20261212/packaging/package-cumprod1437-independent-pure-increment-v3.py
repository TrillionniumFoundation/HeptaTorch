#!/usr/bin/env python3
"""Publish frozen cumprod156 independent replay source and actual evidence without rerunning gates."""
from pathlib import Path
import ast,hashlib,importlib.util,json,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
Q=T/"rankn_i64_cumprod_pure_v1";P=T/"rankn_i64_cumsum_pure_v1";PRODUCER=T/"rankn_i64_cumprod_qualification_v1"
S=B/"rankn-i64-cumprod1437-pure-source-controls-v1";N=B/"rankn-i64-cumprod1437-native-qualification-v1"
R=B/"rankn-i64-cumprod1437-independent-pure-v1";A=B/"rankn-i64-cumprod1437-independent-pure-authority-v1"
HAND=B/"cumprod156-pure-complete-source-handoff-v1"
O=B/"publication-rankn-i64-cumprod1437-independent-pure-increment-v3"
PREFIX="tools/current_runtime/rankn_i64_cumprod_pure_v1"
E="evidence/rankn-i64-cumprod1437-independent-pure-20261212"
LIB=C/"selected-code-result-packet-library-v1.py"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
raw=LIB.read_bytes();need(sha(raw)=="3f8cdda3971dff71adabbcff7814a3afc7b799188ab2578955792e879c6b8ba6","whole unchanged packet library")
sp=importlib.util.spec_from_file_location("selected_packet",LIB);p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p;exec(compile(raw,str(LIB),"exec"),p.__dict__)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated observer mode")
def read(path,pin=None):
 b,mode=p.raw(path);need(pin is None or sha(b)==pin,"whole pinned input "+str(path));return b
def inverse(after,before,d):
 a=read(after);b=read(before);j=json.loads(read(d));value=a.decode()
 need(sha(a)==j.get("after_sha256",j.get("derived_sha256"))and sha(b)==j.get("before_sha256",j.get("original_sha256")),"whole derivation endpoints")
 for edit in reversed(j["edits"]):
  need(value.count(edit["after"])==edit["count"],"whole inverse occurrence");value=value.replace(edit["after"],edit["before"])
 need(value.encode()==b,"entire predecessor bytes")
 value=b.decode()
 for edit in j["edits"]:
  need(value.count(edit["before"])==edit["count"],"whole forward occurrence");value=value.replace(edit["before"],edit["after"])
 need(value.encode()==a,"entire successor bytes")
def authority(path,pin,job,stdout_bytes,report_path):
 a=json.loads(read(path,pin));t=json.loads(a["terminal_raw"]);l=json.loads(a["launch_raw"])
 need(a["job_id"]==t["job_id"]==l["job"]["id"]==job and t["state"]=="succeeded"and t["exit_code"]==0 and not t["cancelled"]and not t["timed_out"]
  and t["output_complete"]and t["output_durable"]and t["terminal_publication_confirmed"],"original actual successful authority")
 data={k:bytearray()for k in("stdout","stderr")};eof={k:False for k in data}
 for rawpage in a["output_pages_raw"]:
  page=json.loads(rawpage);need(page["job_id"]==job,"same complete output job")
  for k in data:
   s=page[k];b=s["text"].encode();need(b==bytes.fromhex(s["bytes_hex"])and s["offset"]==len(data[k])and s["next_offset"]==s["offset"]+len(b)
    and s["size"]==t["log_bytes"][k]["seen"]==t["log_bytes"][k]["stored"],"complete raw output pages")
   data[k].extend(b);eof[k]=s["eof"]
 for k,n in(("stdout",stdout_bytes),("stderr",0)):
  need(len(data[k])==n and eof[k]and t["log_synced"][k]and not t["log_truncated"][k]and t["log_errors"][k]is None,"complete durable EOF")
 need(json.loads(bytes(data["stdout"]).splitlines()[-1])==json.loads(read(report_path)),"whole emitted actual report")
 return a
contract_raw=read(Q/"source-contract.json","bb890d0a0508ef42971db7fe991770fd6ef200d6102a8ac4d2498b88eed53e91");contract=json.loads(contract_raw)
handoff=json.loads(read(HAND/"handoff.json","b7fc764345c10f1d66da75e20103d8e01515cb48d51c1970c0ef1259ca66ae7e"))
need(handoff["pure_source_files"]==20 and handoff["complete_original_parent_files"]==20 and len(handoff["files"])==57,"complete reviewed57 input")
pins=dict(contract["local_inputs"]);pins["source-contract.json"]=dict(bytes=len(contract_raw),sha256=sha(contract_raw))
need(len(pins)==20 and {f.relative_to(Q).as_posix()for f in Q.rglob("*")if f.is_file()}==set(pins),"all20 frozen replay sources")
pack=p.Packet(O,PREFIX,E,"CPU I64 cumprod156 own1437: complete20 independent replay source and actual21422 pure")
production=set()
for row in handoff["files"]:
 physical=Path(row["physical_path"]);b=read(physical,row["sha256"]);_,mode=p.raw(physical)
 need(len(b)==row["bytes"]and b.decode()==row["text"]and mode==row["mode"],"entire reviewed handoff live bytes/mode")
 logical=row["relative_path"]
 if row["role"]=="pure-source":
  need(logical.startswith("pure-source/"),"exact source prefix");name=logical[len("pure-source/"):]
  need(name in pins and name not in production,"unique replay source")
  need(all({"bytes":len(b),"sha256":sha(b),"mode":mode}[k]==v for k,v in pins[name].items()),"exact contract input")
  need(mode&0o111==0,"source executable bits retained");publication=PREFIX+"/"+name;production.add(name)
 else:publication=E+"/source-handoff/"+logical if len(b)<=65536 else None
 pack.add(physical,"reviewed-source/"+logical,dict(bytes=len(b),sha256=sha(b),mode=mode),publication)
need(production==set(pins),"all20 replay files published")
def text_inverse(before,after,edits,label):
 text=before
 for edit in edits:
  need(set(edit)=={"before","after","count"}and text.count(edit["before"])==edit["count"],"forward occurrence "+label)
  text=text.replace(edit["before"],edit["after"])
 need(text==after,"complete forward "+label)
 for edit in reversed(edits):
  need(text.count(edit["after"])==edit["count"],"reverse occurrence "+label)
  text=text.replace(edit["after"],edit["before"])
 need(text==before,"complete original "+label)
def frozen_map(root,pin,count):
 cb=read(root/"source-contract.json",pin);cc=json.loads(cb);rows=dict(cc["local_inputs"])
 rows["source-contract.json"]=dict(bytes=len(cb),sha256=sha(cb))
 actual={f.relative_to(root).as_posix()for f in root.rglob("*")if f.is_file()}
 need(len(rows)==count and actual==set(rows),"entire dependency census "+str(root))
 result={}
 for name,expected in sorted(rows.items()):
  p.safe(name);path=root/name;need(path.resolve()==path and path.lstat().st_nlink==1,"ordinary single-link source")
  b,mode=p.raw(path);record=dict(bytes=len(b),sha256=sha(b),mode=mode)
  need(set(expected)in({"bytes","sha256"},{"bytes","sha256","mode"})and all(record[k]==v for k,v in expected.items()),"whole dependency "+str(path))
  result[name]=record
 return cc,result
parent,parent_map=frozen_map(P,contract["parent_pure_contract_sha256"],20)
need(read(Q/"parent-source-contract.json")==read(P/"source-contract.json"),"retained entire predecessor contract")
d=json.loads(read(Q/"successor-code-derivation.json",pins["successor-code-derivation.json"]["sha256"]))
need(set(d["files"])=={"lineage.py","read_record.py","source_controls.py"}and d["qualification_transferred"]is False,"three whole inverse scope")
for name,row in d["files"].items():
 before=read(P/name);after=read(Q/name)
 need(row["before_text"].encode()==before and row["after_text"].encode()==after
  and row["before_bytes"]==len(before)and row["after_bytes"]==len(after)
  and row["before_sha256"]==sha(before)and row["after_sha256"]==sha(after)
  and row["mode"]==p.raw(P/name)[1]==p.raw(Q/name)[1],"whole inverse endpoints")
 text_inverse(before.decode(),after.decode(),row["semantic_edits"],name)
need({name:len(row["semantic_edits"])for name,row in d["files"].items()}=={"lineage.py":36,"read_record.py":21,"source_controls.py":12},"all original edits")
rd=json.loads(read(Q/"full-file-derivation.json",pins["full-file-derivation.json"]["sha256"]))
need(rd["parent_files"]==parent_map and rd["parent_contract_sha256"]==contract["parent_pure_contract_sha256"]
 and rd["qualification_transferred"]is False and set(rd["changed"])=={"read_record.py"},"whole20-file origin map")
text_inverse(read(P/"read_record.py").decode(),read(Q/"read_record.py").decode(),rd["changed"]["read_record.py"]["edits"],"independent reader")
for name in("evidence.py","replay.py","boundary.py","transport.py"):
 need(read(Q/name)==read(P/name)and rd["reused"][name]==parent_map[name],"four original whole decoder modules")
dependencies=[dict(root=str(P),files=parent_map,selected_originals_complete=True)];previous=parent
for count in(16,80):
 root=Path(previous["parent_source_root"]);pin=previous["parent_pure_contract_sha256"];previous,mapping=frozen_map(root,pin,count)
 for name,expected in mapping.items():
  pack.external_file(root/name,expected,reason="immutable published complete predecessor source; bytes/mode verified, not duplicated")
 dependencies.append(dict(root=str(root),source_contract_sha256=pin,files=mapping,selected_originals_complete=False))
pcensus=json.loads(read(Q/"producer-full-census.json",pins["producer-full-census.json"]["sha256"]))
producer,actual_producer=frozen_map(PRODUCER,contract["producer_contract_sha256"],147)
need(actual_producer==pcensus and read(Q/"producer-source-contract.json")==read(PRODUCER/"source-contract.json"),"entire147 producer bytes/mode")
dependencies.append(dict(root=str(PRODUCER),source_contract_sha256=contract["producer_contract_sha256"],files=actual_producer,selected_originals_complete=False))
pack.text("COMPLETE-IMMUTABLE-DEPENDENCIES.json",p.js(dict(schema="heptatorch.cumprod156.pure-complete-dependencies.v1",dependencies=dependencies,
 all20_16_80_and147_bytes_modes_checked=True,prior_results_not_transferred=True)))
pd=json.loads(read(C/"prepare-runtime-cumprod156-pure-v1-derivation.json","0e99592233cf50402d60ec699e0cb284dedb70e3b6cc3699d4e29049f3177f3b"))
inverse(C/"prepare-runtime-cumprod156-pure-v1.py",Path(pd["origin"]),C/"prepare-runtime-cumprod156-pure-v1-derivation.json")
pack.add(Path(pd["origin"]),"source-preparer/whole-predecessor.py",dict(bytes=pd["original_bytes"],sha256=pd["original_sha256"]),E+"/source-preparer/whole-predecessor.py")

source_report=json.loads(read(S/"report.json","91127b1291b1c5fb00778c8f894f4675e720b58c90c59cbca9b09dd683931221"))
need(source_report["status"]=="PASS_NEW156_FULL_LINEAGE_REQUEST_AND_EXECUTION_BOUNDARY_SOURCE_ONLY"
 and source_report["complete_parent_files"]==20 and source_report["complete_producer_files"]==147
 and source_report["new_negative_controls"]==len(source_report["negative_controls"])==219
 and source_report["historical_parent_negative_controls"]==302 and source_report["historical_controls_reexecuted"]==0
 and source_report["case_count"]==21422 and source_report["geometry_count"]==1666
 and source_report["pure_contract_sha256"]==sha(contract_raw)
 and not any(source_report[k]for k in("native_executed","Torch_executed","HIA_interpreter_used","subprocess_executed","numerical_records_replayed")),"all actual independent SOURCE scope")
authority(S/"actual-authority-raw-v1.json","68600d56e9be776775ba7d5a55ea1d0f545a6301a6206463c1ff3d1ee7720c88","1a26a4bd60f-10ced-ee90",35317,S/"report.json")
pure_report=json.loads(read(R/"report.json","99c2661e69ff6ffd940ae79d475c1b7dacc28e01a5237a4f3c9dd72633b1da64"))
pure_authority=authority(A/"actual-authority-raw-v1.json","7ddfde6d93239d33d133e905ef4e3d833912cdf3afada72af620162496f955bc","1a26a5683cb-10ced-ef71",12345,R/"report.json")
intent=json.loads(read(C/"runtime-cumprod1437-full21422-pure-intent-v1.json","2e5cc892ee1508dea0ae3f79fdf04345fc56de3b415d0ef6d3d4f2fb8b02dc25"))
review=json.loads(read(C/"root-reviewed-cumprod1437-full21422-independent-pure-v1.json","48a0365f79753cac6e560269b850223c4c4ecf87d834e7506306c98df406624d"))
need(pure_authority["request"]==intent["request"]==review["request"]
 and review["status"]=="APPROVED_UNIQUE_INDEPENDENT_RECORD_REPLAY_REQUEST","whole exact approved replay request")
q=intent["whole_request_inverse"];prior=json.loads(read(q["original_intent"]["path"],q["original_intent"]["sha256"]))
restored=json.loads(json.dumps(intent["request"]))
for edit in reversed(q["edits"]):
 obj=restored
 for part in edit["path"][:-1]:obj=obj[part]
 key=edit["path"][-1];need(obj[key]==edit["after"],"exact request inverse field");obj[key]=edit["before"]
need(restored==prior["request"]==q["original_request"]and len(q["edits"])==9,"whole original replay request restored")
native_report=json.loads(read(N/"report.json",contract["native_report_sha256"]))
need(pure_report["status"]=="PASS_COMPLETE21422_REPLAY_AND_ALL_PHYSICAL_EVIDENCE"
 and pure_report["pure_contract_sha256"]==sha(contract_raw)
 and pure_report["producer_contract_sha256"]==contract["producer_contract_sha256"]
 and pure_report["source_sha256"]==contract["candidate"]["source_sha256"]
 and pure_report["native_sha256"]==contract["candidate"]["native_sha256"]
 and pure_report["build_sha256"]==contract["candidate"]["build_sha256"]
 and pure_report["functions"]==1437 and pure_report["counts"]==native_report["counts"],"whole independent result and native counts")
for key,value in dict(native_processes=1667,frames=13489,owner_observations=51969,owner_objects=8350,record_files=18360,
 readonly_bytes=1398048,rollback_bytes=4756159296).items():
 need(pure_report[key]==native_report[key]==value,"complete reconstructed field "+key)
for key in("all_complete_requests_responses_owners_consumed","all_source_and_record_bytes_modes_unchanged",
 "complete_parent20_and16_and_original80_source_inverse_verified","entire_actual_request_equals_reviewed_intent",
 "fixed_reference_order_and_whole_report_reconstructed"):
 need(pure_report[key]is True,"complete original replay predicate "+key)
for key in("native_executed_here","Torch_executed_here","HIA_interpreter_used","subprocess_executed_here","OOM_qualified","full_upstream_contract_qualified"):
 need(pure_report[key]is False,"finite no-execution boundary "+key)
need(pure_report["historical_parent_controls"]==302 and pure_report["new_parent_controls_executed"]==0
 and pure_report["actual_native_job_id"]==contract["native_job_id"]
 and pure_report["actual_native_report_sha256"]==contract["native_report_sha256"]
 and pure_report["actual_authority_sha256"]==contract["native_actual_authority_sha256"],"explicit own native and historical boundaries")
pure_output_names={"source-proof.json","reference-binding.json","native-authority-verification.json","exact-reviewed-native-request.json",
 "bound-H-authority-location.json","complete-evidence-files.json","fresh-input-census.json","timing.json","report.json"}
need({f.relative_to(R).as_posix()for f in R.rglob("*")if f.is_file()}==pure_output_names,"exact nine output files written by unchanged reader")
def declared_outputs(path):
 source=read(path);found=[]
 for item in ast.walk(ast.parse(source.decode())):
  if isinstance(item,ast.Call)and isinstance(item.func,ast.Name)and item.func.id=="dump"and item.args:
   target=item.args[0]
   if isinstance(target,ast.BinOp)and isinstance(target.op,ast.Div)and isinstance(target.left,ast.Attribute)and isinstance(target.left.value,ast.Name)and target.left.value.id=="a"and target.left.attr=="output":
    need(isinstance(target.right,ast.Constant)and isinstance(target.right.value,str),"literal declared output")
    found.append(target.right.value)
 need(len(found)==len(set(found))and set(found)==pure_output_names|{"failure.json"},"all complete reader output statements")
 return dict(source_path=str(path),bytes=len(source),sha256=sha(source),declared_outputs=sorted(found))
old_output=Path(prior["request"]["args"][-1])
need({f.relative_to(old_output).as_posix()for f in old_output.rglob("*")if f.is_file()}==pure_output_names,"published155 original actual nine-file output census")
old_packet=B/"publication-cumsum1431-pure-code-actual-increment-v1"
old_ep="evidence/rankn-i64-cumsum1431-pure-20261212"
old_manifest_raw=read(old_packet/"manifest.json","c94e52f3d3f601f91cfe40d623f366b19521b914aadc2e3a19879e52514f76a2")
old_tree_raw=read(old_packet/"tree-entries.json","c69585a21d31a47de3802591efc71463507d3e8689907dc6f612dbd328ca0d40")
old_manifest=json.loads(old_manifest_raw);old_tree=json.loads(old_tree_raw)
old_rows={row["path"]:row for row in old_manifest["files"]};old_leaves={row["path"]:row for row in old_tree}
need(len(old_rows)==len(old_manifest["files"])==len(old_leaves)==len(old_tree)==42
 and set(old_rows)==set(old_leaves),"whole42 published155 payload tree census")
for name,row in old_rows.items():
 leaf=old_leaves[name];need(set(leaf)=={"path","type","mode","content"}and leaf["type"]=="blob"
  and leaf["mode"]==row["mode"]==("100755"if row["posix_mode"]&0o111 else"100644"),"whole published155 Git leaf mode")
 b=leaf["content"].encode()
 need(len(b)==row["bytes"]and sha(b)==row["sha256"]and p.git(b)==row["git_blob_sha1"],"whole published155 tree payload bytes")
boundary_name=old_ep+"/external-evidence-and-parent-boundary.json"
boundary_raw=old_leaves[boundary_name]["content"].encode()
need(len(boundary_raw)==6514 and sha(boundary_raw)=="3708a356a91f56060fd98de47436441ba2eeae9470810baa670c4dd9b9f9252b","whole published155 external boundary")
old_boundary=json.loads(boundary_raw);external_pure=old_boundary["complete_raw_catalog"]["pure"]
published_pure={name[len(old_ep+"/pure/"):]:row for name,row in old_rows.items()if name.startswith(old_ep+"/pure/")}
need(set(published_pure)=={"report.json","native-authority-verification.json","exact-reviewed-native-request.json","bound-H-authority-location.json","timing.json"}
 and set(external_pure)=={"source-proof.json","reference-binding.json","complete-evidence-files.json","fresh-input-census.json"}
 and set(published_pure).isdisjoint(external_pure)and set(published_pure)|set(external_pure)==pure_output_names,
 "five published outputs plus four explicitly external proofs equal the exact nine-file schema")
old_outputs=[]
for name in sorted(pure_output_names):
 b,mode=p.raw(old_output/name);row=published_pure.get(name,external_pure.get(name))
 need(len(b)==row["bytes"]and sha(b)==row["sha256"]
  and mode==row.get("posix_mode",row.get("mode"))
  and str(old_output/name)==row.get("original_path",row.get("path")),"published155 complete actual output byte and mode")
 old_outputs.append(pack.external_file(old_output/name,dict(bytes=len(b),sha256=sha(b)),
  reason="published155 five inline results and four explicitly indexed external proofs; no qualification transfer"))
pack.add(old_packet/"manifest.json","published155/manifest.json",dict(bytes=len(old_manifest_raw),sha256=sha(old_manifest_raw)),E+"/published155/manifest.json")
pack.add(old_packet/"tree-entries.json","published155/complete-tree-entries.json",dict(bytes=len(old_tree_raw),sha256=sha(old_tree_raw)))
old_packager=C/"package-cumsum1431-pure-code-actual-increment-v1.py"
pack.add(old_packager,"published155/complete-original-packager.py",dict(bytes=16658,sha256="ab41a0f175d500657296d0b1abfc4e1083c6f04b8bfc3c58dc7473463abc3416"),E+"/published155/complete-original-packager.py")
pack.text("published155/external-evidence-and-parent-boundary.json",boundary_raw)
pack.text("EXACT-NINE-OUTPUT-CROSSCHECK.json",p.js(dict(schema="heptatorch.cumprod156.pure-output-census-crosscheck.v2",
 own_reader=declared_outputs(Q/"read_record.py"),published155_reader=declared_outputs(P/"read_record.py"),
 published155_commit="09a7166809ee74b5e68c6d3f50310267797b6677",published155_manifest_sha256=sha(old_manifest_raw),
 published155_tree_sha256=sha(old_tree_raw),published155_complete_tree_payloads=42,
 published155_inline_result_names=sorted(published_pure),published155_external_result_names=sorted(external_pure),
 old_actual_files=old_outputs,exact_success_output_names=sorted(pure_output_names),qualification_transferred=False)))
need(json.loads(read(R/"source-proof.json"))==json.loads(read(N/"source-proof.json"))
 and json.loads(read(R/"reference-binding.json"))==json.loads(read(N/"reference-binding.json")),"whole fresh proof/reference equal original native")
need(json.loads(read(R/"bound-H-authority-location.json"))==pure_report["external_H_authority_binding"],"exact saved external authority boundary")
fresh=json.loads(read(R/"fresh-input-census.json"));before=json.loads(read(N/"inputs-before.json"))
need(set(fresh)==set(before)and all({k:fresh[name][k]for k in("bytes","sha256","mode")}=={k:before[name][k]for k in("bytes","sha256","mode")}for name in before),"all fresh source/input physical bytes and modes")
for name in sorted(pure_output_names-{"report.json"}):
 b=read(R/name);pack.add(R/name,"actual-pure/"+name,dict(bytes=len(b),sha256=sha(b)),E+"/actual-pure/"+name if len(b)<=65536 else None)
for logical,path,pin in(
 ("actual-pure/report.json",R/"report.json","99c2661e69ff6ffd940ae79d475c1b7dacc28e01a5237a4f3c9dd72633b1da64"),
 ("actual-pure/external-actual-authority-raw-v1.json",A/"actual-authority-raw-v1.json","7ddfde6d93239d33d133e905ef4e3d833912cdf3afada72af620162496f955bc"),
 ("actual-pure/root-review.json",C/"root-reviewed-cumprod1437-full21422-independent-pure-v1.json","48a0365f79753cac6e560269b850223c4c4ecf87d834e7506306c98df406624d"),
 ("actual-pure/actual-launch-receipt.json",C/"launch-runtime-cumprod1437-full21422-pure-v1-actual-receipt.json","b1cd0185f5e1986119df3bfb42fa5b7117e6d80d4e02f6294e31a30c547ae846"),
 ("reviewed-handoff/report.json",HAND/"report.json","da6af010b94d3e7c095158b2ca3ebfe52c9556cddd63ba0e0e0d0ef458c69611"),
 ("reviewed-handoff/manifest.json",HAND/"manifest.json","d62474e7a25acb801461b349bfb9a6994dcd2fb3676aee8a3aa8ac10ac17ca7e"),
 ("reviewed-handoff/actual-authority-raw-v1.json",HAND/"actual-authority-raw-v1.json","3be24bbe84b9cbdd64fa8214c1e0765ec17c732fbec5ac6452aa0eb29f75d033")):
 b=read(path,pin);pack.add(path,logical,dict(bytes=len(b),sha256=pin),E+"/"+logical)
for label,row in contract["historical_source_controls"].items():
 if isinstance(row,dict)and set(row)=={"path","bytes","sha256"}:
  b=read(row["path"],row["sha256"]);pack.add(row["path"],"historical302/"+label+".json",dict(bytes=row["bytes"],sha256=row["sha256"]),E+"/historical302/"+label+".json"if len(b)<=65536 else None)
catalog_raw=read(N/"records.json",native_report["records_sha256"]);catalog=json.loads(catalog_raw)
need(set(catalog)=={"schema","files"}and len(catalog["files"])==18360,"entire18360 native catalog")
evidence_files=json.loads(read(R/"complete-evidence-files.json"))
read_native={Path(name).relative_to(N).as_posix()for name in evidence_files if N in Path(name).parents}
need(read_native==set(catalog["files"])|{"records.json","report.json"},"all original record reads in complete physical evidence ledger")
# Reuse the two complete frozen decoder functions, including their exact
# physical_metadata schema, rather than inventing a flat-field mapping.
decoder_text=read(Q/"evidence.py",pins["evidence.py"]["sha256"]).decode()
decoder_ast=ast.parse(decoder_text);selected={node.name:ast.get_source_segment(decoder_text,node)
 for node in decoder_ast.body if isinstance(node,ast.FunctionDef)and node.name in("validate_file_record","compare_file_record")}
need(set(selected)=={"validate_file_record","compare_file_record"},"two complete existing decoder validators")
decoder={"need":need,"stat":stat}
for name in("validate_file_record","compare_file_record"):
 exec(compile(selected[name],str(Q/"evidence.py")+"#"+name,"exec"),decoder)
for name,row in catalog["files"].items():
 decoder["compare_file_record"](evidence_files[str(N/name)],row)
pack.text("CATALOG-LEDGER-SCHEMA-READBACK.json",p.js(dict(schema="heptatorch.cumprod156.pure-catalog-ledger-readback.v1",
 frozen_decoder_sha256=sha(decoder_text.encode()),functions=selected,records=len(catalog["files"]),
 physical_metadata_seven_fields_validated=True,entire_ledger_bytes_SHA_mode_compared=True,
 native_record_unchanged=True,no_numeric_replay=True)))
need({f.relative_to(N).as_posix()for f in N.rglob("*")if f.is_file()}==set(catalog["files"])|{"records.json","report.json"},"native record exact sealed census")
pack.add(N/"records.json","native-external-record-catalog/records.json",dict(bytes=len(catalog_raw),sha256=sha(catalog_raw)))
pack.text("NATIVE-RAW-BOUNDARY.json",p.js(dict(native_record_directory=str(N),all_record_files=18360,
 full_record_catalog_sha256=sha(catalog_raw),full_record_catalog_selected=True,
 complete_frames_and_owners_not_archived_in_this_increment=True,every_record_full_identity_preserved_in_catalog=True,
 native_and_pure_authority_outside_record=True,original_native_job=contract["native_job_id"],
 actual_independent_pure_job="1a26a5683cb-10ced-ef71",no_native_Torch_HIA_or_replay_execution_by_packager=True)))
for path,n,h,reason in(
 (B/"rankn-i64-cumprod-draft-v1/source-v1/aggregate.hepta",4668751,pure_report["source_sha256"],"complete own1437 HIA from ca94c5a; unchanged"),
 (B/"rankn-i64-cumprod-draft-v1/native-build-v1/heptatorch",6041600,pure_report["native_sha256"],"actual independent image; binary not copied here"),
 (B/"rankn-i64-cumprod-fixed-reference-v1/observations.jsonl",124717557,contract["reference_observations_sha256"],"full21422 fixed observations remain separately indexed immutable input")):
 pack.external_file(path,dict(bytes=n,sha256=h),reason=reason)

pack.add(LIB,"packaging/selected-code-result-packet-library-v1.py",dict(bytes=len(raw),sha256=sha(raw)),E+"/packaging/selected-code-result-packet-library-v1.py")
pack.add(Path(__file__),"packaging/package-cumprod1437-independent-pure-increment-v3.py",publication=E+"/packaging/package-cumprod1437-independent-pure-increment-v3.py")
pack.add(C/"package-cumprod1437-independent-pure-increment-v3-derivation.json","packaging/derivation.json",publication=E+"/packaging/derivation.json")
origin=C/"package-cumprod1437-producer-native-increment-v2.py"
pack.add(origin,"packaging/complete-original-packager.py",dict(bytes=19621,sha256="95fe45c8a42611da2edbb8f5bb60a327a63df4865fd9250dcfc9aadef9b38d92"),E+"/packaging/complete-original-packager.py")
inverse(C/"package-cumprod1437-independent-pure-increment-v1.py",origin,C/"package-cumprod1437-independent-pure-increment-v1-derivation.json")
for name in("package-cumprod1437-independent-pure-increment-v1.py","package-cumprod1437-independent-pure-increment-v1-derivation.json","cumprod1437-independent-pure-package-v1-failed-actual-authority.json"):
 pack.add(C/name,"packaging/v1-history/"+name,publication=E+"/packaging/v1-history/"+name)
inverse(C/"package-cumprod1437-independent-pure-increment-v2.py",C/"package-cumprod1437-independent-pure-increment-v1.py",C/"package-cumprod1437-independent-pure-increment-v2-derivation.json")
for name in("package-cumprod1437-independent-pure-increment-v2.py","package-cumprod1437-independent-pure-increment-v2-derivation.json","cumprod1437-independent-pure-package-v2-failed-actual-authority.json"):
 pack.add(C/name,"packaging/v2-history/"+name,publication=E+"/packaging/v2-history/"+name)
inverse(Path(__file__),C/"package-cumprod1437-independent-pure-increment-v2.py",C/"package-cumprod1437-independent-pure-increment-v3-derivation.json")
readme="""# Cumprod156 own1437: independent complete record replay

This increment publishes all20 immutable independent replay sources and their exact20-file cumsum predecessor. Three whole modules retain complete before/after bodies and36,21,12 literal forward/reverse edits. The original evidence, replay, boundary and transport decoders remain byte-identical. The full16-file prod and80-file argextrema predecessor directories remain immutable published external dependencies; every complete source byte and physical mode is checked and indexed. All147 producer sources are likewise fully identified and checked.

Own SOURCE ee90 actually passed219 new source/request/format/execution-boundary refusals. The302 earlier controls remain explicit historical evidence with their full original report and authority; they are not newly executed controls. The earlier57-file review handoff remains pre-execution history.

Actual independent pure ef71 exited0 with12345 stdout bytes,0 stderr and durable complete EOF. All21422 fixed cases were replayed in original order:14758 successes and6664 IndexError/status2 rejections over1666 geometries. The1667 recorded processes,13489 complete frames,51969 complete Owner observations and8350 CAS objects were consumed and the full original native report reconstructed. All17 snapshot fields,140 protocol refusals including8 late failures, all18360 record identities and physical modes were unchanged. Both native and replay H authorities are outside the sealed native record. The complete actual request equals the root-approved immutable intent; its whole nine-field identity-only inverse to the original155 request is included.

The selected archive preserves the reviewed source and lineage originals, preparation and SOURCE evidence, all nine actual replay output files, original-H authority, approval and launch receipt, and complete18360 native-file catalog. V1 packaging incorrectly expected only report.json and was rejected before archive creation; its complete failed authority and whole packager inverse are retained. V2 explicitly binds the eight other files written by the unchanged reader, including full fresh proof, reference, input and complete physical evidence ledgers. No unknown output file is ignored. V2 then rejected the packager's flat metadata lookup because the immutable catalog uses the original nested physical_metadata schema. V3 executes the two complete frozen decoder validation functions on that schema; all original bytes, modes, seven metadata fields, records, counters and comparisons are retained. Both earlier failed packaging authorities and complete module inverses remain included. Selected restoration is actually executed and each selected byte and POSIX mode compared with its original. Large native frame/Owner bytes and fixed reference observations remain external with complete identities. This is not a complete offline native-data archive.

Independent replay executed no native product, Torch, HIA interpreter or subprocess. The packaging subprocess only restores selected immutable files; no qualification gate is rerun. No OOM or full upstream API qualification is claimed. Wire156 is the supported rank0..64 no-gradient CPU I64 required-axis cumprod extension; existing wire136 remains unchanged. Parallel isolated sources are not represented as a combined runtime. Git tree/commit/ref writes remain root-owned.
"""
result=dict(status="COMPLETE20_REPLAY_SOURCE_AND_ACTUAL21422_INDEPENDENT_PURE_PASS",pure_source_files=20,
 complete_parent_source_files=20,intermediate_parent_files=16,original_parent_files=80,producer_source_files=147,
 source_job="1a26a4bd60f-10ced-ee90",pure_job="1a26a5683cb-10ced-ef71",native_job=contract["native_job_id"],
 pure_contract_sha256=sha(contract_raw),new_source_refusals=219,historical_source_refusals=302,historical_controls_reexecuted=0,
 counts=pure_report["counts"],native_processes=1667,frames=13489,owner_observations=51969,owner_objects=8350,record_files=18360,
 full_source_and_request_inverses_verified=True,complete_actual_report_reconstructed=True,
 source_sha256=pure_report["source_sha256"],native_sha256=pure_report["native_sha256"],
 no_gate_reexecuted=True,all_numeric_raw_archived_here=False,OOM_qualified=False,full_upstream_contract_qualified=False)
pack.finish(readme,result)
