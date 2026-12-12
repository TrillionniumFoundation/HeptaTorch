#!/usr/bin/env python3
"""Publish frozen cumprod156 producer/SOURCE/native evidence without rerunning any gate."""
from pathlib import Path
import hashlib,importlib.util,json,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
Q=T/"rankn_i64_cumprod_qualification_v1";P=T/"rankn_i64_cumsum_qualification_v1"
S=B/"rankn-i64-cumprod1437-qualification-source-v1";N=B/"rankn-i64-cumprod1437-native-qualification-v1"
A=B/"rankn-i64-cumprod1437-native-authority-v1";HAND=B/"cumprod156-producer-complete-source-review-handoff-v1"
O=B/"publication-rankn-i64-cumprod1437-producer-native-increment-v2"
PREFIX="tools/current_runtime/rankn_i64_cumprod_qualification_v1"
E="evidence/rankn-i64-cumprod1437-producer-native-20261212"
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
contract_raw=read(Q/"source-contract.json","e13c364409c8be62dfc7445bf02bc4419af805f16eb7dd0f370ded15bc428f4d");contract=json.loads(contract_raw)
handoff=json.loads(read(HAND/"handoff.json","421bc4bf44ed741a3daf572316ad6711ddeaa2cc06bc4313be739306a8c6831a"))
need(handoff["production_files"]==147 and len(handoff["files"])==201,"complete reviewed201 input")
pins=dict(contract["local_inputs"]);pins["source-contract.json"]=dict(bytes=len(contract_raw),sha256=sha(contract_raw))
need(len(pins)==147 and {f.relative_to(Q).as_posix()for f in Q.rglob("*")if f.is_file()}==set(pins),"all147 frozen producer sources")
pack=p.Packet(O,PREFIX,E,"CPU I64 cumprod156 own1437: complete147 producer, actual SOURCE and21422 native")
producer=set()
for row in handoff["files"]:
 physical=Path(row["physical_path"]);b=read(physical,row["sha256"]);_,mode=p.raw(physical)
 need(len(b)==row["bytes"]and b.decode()==row["text"]and mode==row["mode"],"entire reviewed handoff live bytes/mode")
 logical=row["logical_path"]
 if logical.startswith("production/"):
  name=logical[len("production/"):];need(name in pins and name not in producer,"unique producer source")
  need(all({"bytes":len(b),"sha256":sha(b),"mode":mode}[k]==v for k,v in pins[name].items()),"every exact contract input")
  need(mode&0o111==0,"production executable bits preserved by original packet library")
  publication=PREFIX+"/"+name;producer.add(name)
 else:publication=E+"/source-handoff/"+logical if len(b)<=65536 else None
 pack.add(physical,"reviewed-source/"+logical,dict(bytes=len(b),sha256=sha(b),mode=mode),publication)
need(producer==set(pins),"all147 sources published")
source_report=json.loads(read(S/"report.json","7205ad47b86745ec25361b596741a33acd94f1ebbce57c000de2f4a6f0624d49"))
need(source_report["status"]=="PASS_COMPLETE_CUMPROD156_SOURCE_REFERENCE_AND_OBSERVER_CONTROLS_ONLY"
 and source_report["source_files"]==147 and source_report["source_rejections"]==73
 and source_report["arena_rejections"]==45 and source_report["growth_rejections"]==39
 and source_report["growth_positives"]==3 and source_report["recorded_owner_observations"]==135
 and source_report["reference_cases"]==21422 and source_report["geometries"]==1666
 and source_report["contract_sha256"]==sha(contract_raw)and not source_report["native_executed"],"entire original actual SOURCE")
authority(S/"actual-authority-raw-v1.json","2b99178347302d71f3e56c9e7e8ca12ff84c73bfe8e930f20353e87263d831fe","1a26a306ecb-10ced-ec06",3450,S/"report.json")
for process in source_report["processes"]:
 stdout=read(S/(process["name"]+".stdout"),process["stdout_sha256"]);stderr=read(S/(process["name"]+".stderr"),process["stderr_sha256"])
 need(process["exit_code"]==0 and process["timeout_seconds"]==7200 and not stderr and len(stdout)==process["stdout_bytes"]
  and json.loads(stdout.splitlines()[-1])==json.loads(read(S/process["name"]/"report.json")),"every complete SOURCE child and stream")
previous_raw=read(P/"source-contract.json","1a059a84f6105a6a6861cc7a428ebb23286c92b274e783a592d574b8612dff25");previous=json.loads(previous_raw)
need(previous_raw==read(Q/"before-156/source-contract.json"),"complete133 predecessor contract")
d=json.loads(read(Q/"cumprod-successor-derivation.json",pins["cumprod-successor-derivation.json"]["sha256"]))
need(d["previous_complete_files"]==133 and d["previous_contract_sha256"]==sha(previous_raw)and len(d["files"])==11,"all11 whole producer changes")
for name,row in d["files"].items():
 after=read(Q/name,row["derived_sha256"]).decode();before=read(Q/row["origin"],row["original_sha256"]);value=after
 for edit in reversed(row["edits"]):
  need(value.count(edit["after"])==edit["count"],"whole producer inverse");value=value.replace(edit["after"],edit["before"])
 need(value.encode()==before,"whole predecessor body")
 value=before.decode()
 for edit in row["edits"]:
  need(value.count(edit["before"])==edit["count"],"whole producer forward");value=value.replace(edit["before"],edit["after"])
 need(value==after,"whole successor body")
for name,pin in previous["local_inputs"].items():
 chosen=d["files"][name]["origin"]if name in d["files"]else name
 b=read(Q/chosen,pin["sha256"]);before=read(P/name,pin["sha256"])
 need(b==before and len(b)==pin["bytes"]and p.raw(Q/chosen)[1]==p.raw(P/name)[1]==d["previous_modes"][name],"all133 predecessor bytes and modes")
for own,old,der in(
 ("prepare-runtime-cumprod156-qualification-v1.py","prepare-scope-cumsum155-qualification-v1.py","prepare-runtime-cumprod156-qualification-v1-derivation.json"),
 ("run-runtime-cumprod156-full-source-controls-v1.py","run-scope-cumsum155-full-source-controls-v1.py","run-runtime-cumprod156-full-source-controls-v1-derivation.json")):
 inverse(C/own,C/old,C/der)
native_report=json.loads(read(N/"report.json","f0369cc848bf11656a746afe0b1d9a1421c91a4e7c0ef9d52184713a91ad0571"))
native_authority=authority(A/"actual-authority-raw-v1.json","b6325609fe90839043bbcba0e5b24286fa74f40ac3473bb32d038f78951adc18","1a26a449585-10ced-edcc",11896,N/"report.json")
intent=json.loads(read(C/"runtime-cumprod1437-full21422-native-intent-v1.json","3ed5f37cac63a265beeb8099b38567d8eb9a2b69a0d4ed2489b0e7122dcb57bd"))
review=json.loads(read(C/"root-reviewed-cumprod1437-full21422-native-v1.json","35860ed3b6b52605b576c9fa5167c6b0233b157997d4b781704e07be107e4316"))
need(native_authority["request"]==intent["request"]==review["request"]and review["status"]=="APPROVED_UNIQUE_FIXED_NATIVE_REQUEST","whole exact approved actual request")
prior=json.loads(read(C/"scope-cumsum1431-full21422-native-intent-v1.json","d19097da55553538af280f9ec500ebc5c47d81226c3de5773ae7b7d3bb0fc2e7"))
restored=json.loads(json.dumps(intent["request"]))
for edit in reversed(intent["complete_request_inverse"]):
 field=edit["field"]
 if "index"in edit:
  index=edit["index"];need(restored[field][index]==edit["after"],"request argument inverse");restored[field][index]=edit["before"]
 else:need(restored[field]==edit["after"],"request field inverse");restored[field]=edit["before"]
need(restored==prior["request"]==intent["whole_previous_request"]and len(intent["complete_request_inverse"])==5,"whole original native request inverse")
need(native_report["status"]=="PASS_ALL21422_FIXED_I64_CUMPROD_AND_SEPARATE_PROTOCOL_OWNER_CONTROLS"
 and native_report["source_contract_sha256"]==sha(contract_raw)
 and native_report["source_sha256"]=="8a70a54369e2e41e2b74ca2ee1965032b0a2eeb89534f17e4114ec65792a20c9"
 and native_report["native_sha256"]=="7346e758ec26695ebe6f2f25a7b6da536398aa088bad4cef4a0b627067df9d49"
 and native_report["build_sha256"]=="d88397db1ade55138e51674bd36032b3af69b247e0dd5d3a1f60be16f94cd70d"
 and native_report["functions"]==1437 and native_report["counts"]["cases"]==21422
 and native_report["counts"]["success"]==14758 and native_report["counts"]["rejected"]==6664
 and native_report["counts"]["geometries"]==1666 and native_report["counts"]["successful_batches"]==1666
 and native_report["counts"]["by_error_type"]=={"IndexError":6664}
 and native_report["counts"]["protocol_refusals"]==140 and native_report["counts"]["late_failure_transactions"]==8
 and native_report["native_processes"]==1667 and native_report["frames"]==13489
 and native_report["owner_observations"]==51969 and native_report["owner_objects"]==8350 and native_report["record_files"]==18360
 and native_report["all_bound_inputs_unchanged"]and native_report["all_complete_request_response_and_owner_bytes_retained"]
 and not native_report["OOM_qualified"]and not native_report["full_upstream_contract_qualified"],"all original finite native counts and scope")
for logical,path,pin in(
 ("native/report.json",N/"report.json","f0369cc848bf11656a746afe0b1d9a1421c91a4e7c0ef9d52184713a91ad0571"),
 ("native/external-actual-authority-raw-v1.json",A/"actual-authority-raw-v1.json","b6325609fe90839043bbcba0e5b24286fa74f40ac3473bb32d038f78951adc18"),
 ("native/root-review.json",C/"root-reviewed-cumprod1437-full21422-native-v1.json","35860ed3b6b52605b576c9fa5167c6b0233b157997d4b781704e07be107e4316"),
 ("native/actual-launch-receipt.json",C/"launch-runtime-cumprod1437-full21422-native-v1-actual-receipt.json","e4376bb930da63c1f8b38dee538046664a6666b94731b993571c881d43c30442"),
 ("reviewed-handoff/report.json",HAND/"report.json","705bba05fef9a7f285f4e1182cc5194243fe022fbc035de9246c8c46a4b05d7b"),
 ("reviewed-handoff/manifest.json",HAND/"manifest.json","4cef85c04e591a73da3f6f50abbd5de70c9e3ad92b05c9b361207e00e77f991d")):
 b=read(path,pin);pack.add(path,logical,dict(bytes=len(b),sha256=pin),E+"/"+logical)
catalog_raw=read(N/"records.json",native_report["records_sha256"]);catalog=json.loads(catalog_raw)
need(set(catalog)=={"schema","files"}and len(catalog["files"])==18360,"entire18360 native record catalog")
pack.add(N/"records.json","native-selected-only/records.json",dict(bytes=len(catalog_raw),sha256=sha(catalog_raw)))
selected=[]
for name in("source-proof.json","reference-binding.json","inputs-before.json","inputs-after.json","native-processes.json","owner-manifest.json","timing.json"):
 row=catalog["files"][name];p.safe(name)
 pack.add(N/name,"native-selected-only/"+name,dict(bytes=row["bytes"],sha256=row["sha256"],mode=row["mode"]))
 selected.append(dict(name=name,**row))
need(read(N/"inputs-before.json")==read(N/"inputs-after.json"),"whole original input before after equality")
need(sha(read(N/"source-proof.json"))==native_report["source_proof_sha256"]
 and sha(read(N/"reference-binding.json"))==native_report["reference_binding_sha256"],"full native provenance proof identity")
actual=catalog["files"]["actual.jsonl"];need(actual["sha256"]==native_report["actual_sha256"],"all ordered actual result identity")
pack.external_file(N/"actual.jsonl",dict(bytes=actual["bytes"],sha256=actual["sha256"]),reason="complete21422 numerical result rows; external physical bytes bound by selected full records.json")
external_scope=dict(native_record_directory=str(N),all_record_files=18360,full_record_catalog_sha256=sha(catalog_raw),
 full_record_catalog_selected=True,selected_native_metadata=selected,complete_frames_and_owners_not_archived_in_this_increment=True,
 every_other_record_full_identity_preserved_in_catalog=True,native_actual_authority_outside_record=True)
pack.text("NATIVE-RAW-BOUNDARY.json",p.js(external_scope))
for path,n,h,reason in(
 (B/"rankn-i64-cumprod-draft-v1/source-v1/aggregate.hepta",4668751,native_report["source_sha256"],"whole own1437 HIA source; already published complete sources and composer"),
 (B/"rankn-i64-cumprod-draft-v1/native-build-v1/heptatorch",6041600,native_report["native_sha256"],"own independently built actual image; binary not duplicated in code/results increment"),
 (B/"rankn-i64-cumprod-fixed-reference-v1/observations.jsonl",124717557,"6d0732291b4cd7baebbeafe78196bbcefc1d4c039251f396a9f039b4a4617087","full independent21422 reference observations; immutable external raw")):
 pack.external_file(path,dict(bytes=n,sha256=h),reason=reason)
pack.add(LIB,"packaging/selected-code-result-packet-library-v1.py",dict(bytes=len(raw),sha256=sha(raw)),E+"/packaging/selected-code-result-packet-library-v1.py")
pack.add(Path(__file__),"packaging/package-cumprod1437-producer-native-increment-v2.py",publication=E+"/packaging/package-cumprod1437-producer-native-increment-v2.py")
pack.add(C/"package-cumprod1437-producer-native-increment-v2-derivation.json","packaging/derivation.json",publication=E+"/packaging/derivation.json")
pack.add(C/"package-cumprod1437-code-source-cold-reference-v1.py","packaging/original-package-cumprod1437-code-source-cold-reference-v1.py",dict(bytes=24821,sha256="81ca1c07c31b50b2ab7a9c0742ac7b9af79b1e8eda8770b7bdedde1e57effeaf"),E+"/packaging/original-package-cumprod1437-code-source-cold-reference-v1.py")
for name in("package-cumprod1437-producer-native-increment-v1.py","package-cumprod1437-producer-native-increment-v1-derivation.json","cumprod1437-producer-native-package-v1-failed-actual-authority.json"):
 pack.add(C/name,"packaging/v1-history/"+name,publication=E+"/packaging/v1-history/"+name)
inverse(Path(__file__),C/"package-cumprod1437-producer-native-increment-v1.py",C/"package-cumprod1437-producer-native-increment-v2-derivation.json")
inverse(C/"package-cumprod1437-producer-native-increment-v1.py",C/"package-cumprod1437-code-source-cold-reference-v1.py",C/"package-cumprod1437-producer-native-increment-v1-derivation.json")
readme="""# Cumprod156 own1437: complete producer and actual native evidence

This increment publishes all147 immutable validator sources, their complete133-source predecessor byte/mode mapping and eleven whole-file inverses, the original SOURCE preparation and controller inverses, all actual SOURCE reports and streams, and the exact approved native request with complete external original-H authority. The earlier201-file review handoff is preserved as pre-native history; it is not the current qualification status.

The independent SOURCE ec06 passed73 source refusals,45 descriptor-arena refusals,39 descriptor-growth refusals and3 growth positives, including the original135 complete Owner observations. The candidate remains own1437 source8a70 and its separately compiled7346 image. The mathematical implementation,31 reference sources and own SOURCE/cold evidence are already published in ca94c5a380e7a9c4062fa3b6afc8945121892190. Parallel isolated candidates, including1433, are not treated as one integrated runtime.

Actual native edcc passed all21422 pre-frozen rank0..64 CPU I64 required-axis cumprod cases over1666 geometries:14758 successes and6664 IndexError/status2 rejections. It compared all17 fixed snapshot fields;1667 child processes produced13489 frames and51969 complete Owner observations, retained as8350 CAS objects. The independent protocol domain passed140 refusals including8 late-failure transactions. All18360 record members remain sealed and the H authority is outside the record directory. The original Session120,outer7200,CPU100 and8GiB limits were unchanged.

The complete selected archive contains all201 reviewed source/handoff originals with original POSIX modes, plus all new small native results, the full18360-file native catalog and exact source/reference/input/process/Owner metadata. All147 production sources remain direct repository text. Non-production source-handoff evidence larger than65536 bytes is retained completely in the selected archive instead of duplicated as inline repository text; every member retains its complete catalog entry. V1 passed physical restoration but exceeded the unchanged16MiB inline-tree bound; its original actual failure and complete packaging source/inverse are preserved. Its restoration is actually executed and all selected bytes/modes are compared with the originals. Large per-frame transports, full Owner objects and ordered actual numerical JSONL remain external and are identified by the complete selected native catalog; the124717557-byte fixed reference, whole candidate and actual ELF are separately indexed. This increment is not a full offline archive of those physical raw files.

No native, Torch, compiler, SOURCE or numerical replay gate is rerun by this packager. No inherited native qualification, OOM coverage, complete upstream API coverage or pure156 result is claimed. Existing wire136 rank<=4 cumprod remains unchanged; wire156 extends the explicitly supported rank0..64 required-axis no-gradient I64 domain. Git tree/commit/ref mutation remains with the root agent.
"""
result=dict(status="COMPLETE147_PRODUCER_SOURCE_AND_ACTUAL21422_NATIVE_PASS",producer_files=147,previous_complete_files=133,
 source_job="1a26a306ecb-10ced-ec06",native_job="1a26a449585-10ced-edcc",source_contract_sha256=sha(contract_raw),
 source_sha256=native_report["source_sha256"],functions=1437,build_sha256=native_report["build_sha256"],native_sha256=native_report["native_sha256"],
 counts=native_report["counts"],native_processes=1667,frames=13489,owner_observations=51969,owner_objects=8350,record_files=18360,
 whole_previous_source_inverses=True,whole_approved_native_request_verified=True,pure156_qualification_claimed=False,
 all_numeric_raw_archived_here=False,OOM_qualified=False,full_upstream_contract_qualified=False,no_gate_reexecuted=True)
pack.finish(readme,result)
