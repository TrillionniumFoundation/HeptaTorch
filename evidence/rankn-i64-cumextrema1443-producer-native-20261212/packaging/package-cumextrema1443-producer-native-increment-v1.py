#!/usr/bin/env python3
"""Publish frozen cumextrema157 producer/SOURCE/native evidence without rerunning any gate."""
from pathlib import Path
import hashlib,importlib.util,json,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
Q=T/"rankn_i64_cumextrema_qualification_v2";P=T/"rankn_i64_cumprod_qualification_v1"
S=B/"rankn-i64-cumextrema1443-qualification-source-v1";N=B/"rankn-i64-cumextrema1443-native-qualification-v1"
A=B/"rankn-i64-cumextrema1443-native-authority-v1";HAND=B/"cumextrema157-producer-complete-source-review-handoff-v2"
O=B/"publication-rankn-i64-cumextrema1443-producer-native-increment-v1"
PREFIX="tools/current_runtime/rankn_i64_cumextrema_qualification_v2"
E="evidence/rankn-i64-cumextrema1443-producer-native-20261212"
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
contract_raw=read(Q/"source-contract.json","c92fc7fb0dc712066ac88bc24c267aa0dd71afbb03725c83128f4c86d183253b");contract=json.loads(contract_raw)
handoff=json.loads(read(HAND/"handoff.json","5734aa16eb11ff0d7e23f1369effc8ccc28799c2df647350544e8b4ebc11b52c"))
need(handoff["production_files"]==161 and len(handoff["files"])==233,"complete reviewed233 input")
pins=dict(contract["local_inputs"]);pins["source-contract.json"]=dict(bytes=len(contract_raw),sha256=sha(contract_raw))
need(len(pins)==161 and {f.relative_to(Q).as_posix()for f in Q.rglob("*")if f.is_file()}==set(pins),"all161 frozen producer sources")
pack=p.Packet(O,PREFIX,E,"CPU I64 cumextrema157 own1443: complete161 producer, actual SOURCE and43264 paired native")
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
need(producer==set(pins),"all161 sources published")
source_report=json.loads(read(S/"report.json","1ca750a2e0c4b0f3127a21e5378b47794d02c4c9348a77153471c3750cab4e87"))
need(source_report["status"]=="PASS_COMPLETE_CUMEXTREMA157_SOURCE_REFERENCE_AND_OBSERVER_CONTROLS_ONLY"
 and source_report["source_files"]==161 and source_report["source_rejections"]==73
 and source_report["paired_source_rejections"]==40 and source_report["paired_source_positives"]==5
 and source_report["arena_rejections"]==45 and source_report["growth_rejections"]==39
 and source_report["growth_positives"]==3 and source_report["recorded_owner_observations"]==135
 and source_report["reference_cases"]==43264 and source_report["geometries"]==1691
 and source_report["successful_paired_batches"]==3093 and source_report["planned_protocol_rejections"]==139
 and source_report["planned_late_failure_transactions"]==8
 and source_report["contract_sha256"]==sha(contract_raw)and not source_report["native_executed"],"entire original actual SOURCE")
authority(S/"actual-authority-raw-v1.json","2dfbca2a4e3fccff4ec9cbde840eaa1560e00677f82d9a05049399e7c3020fcc","1a26a90731e-10ced-f245",3569,S/"report.json")
for process in source_report["processes"]:
 stdout=read(S/(process["name"]+".stdout"),process["stdout_sha256"]);stderr=read(S/(process["name"]+".stderr"),process["stderr_sha256"])
 need(process["exit_code"]==0 and process["timeout_seconds"]==7200 and not stderr and len(stdout)==process["stdout_bytes"]
  and json.loads(stdout.splitlines()[-1])==json.loads(read(S/process["name"]/"report.json")),"every complete SOURCE child and stream")
previous_raw=read(P/"source-contract.json","e13c364409c8be62dfc7445bf02bc4419af805f16eb7dd0f370ded15bc428f4d");previous=json.loads(previous_raw)
need(previous_raw==read(Q/"before-157/source-contract.json"),"complete147 predecessor contract")
d=json.loads(read(Q/"cumextrema-successor-derivation.json",pins["cumextrema-successor-derivation.json"]["sha256"]))
need(d["previous_complete_files"]==147 and d["previous_contract_sha256"]==sha(previous_raw)and len(d["files"])==11,"all11 whole producer changes")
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
 need(b==before and len(b)==pin["bytes"]and p.raw(Q/chosen)[1]==p.raw(P/name)[1]==d["previous_modes"][name],"all147 predecessor bytes and modes")
for own,old,der in(
 ("prepare-runtime-cumextrema157-qualification-v2.py","prepare-runtime-cumprod156-qualification-v1.py","prepare-runtime-cumextrema157-qualification-v2-derivation.json"),
 ("run-runtime-cumextrema157-full-source-controls-v1.py","run-runtime-cumprod156-full-source-controls-v1.py","run-runtime-cumextrema157-full-source-controls-v1-derivation.json")):
 inverse(C/own,C/old,C/der)
first_derivation=json.loads(read(C/"prepare-runtime-cumextrema157-qualification-v2-derivation.json"))["first_preparation_full_inverse"]
first=read(C/"prepare-runtime-cumextrema157-qualification-v1.py",first_derivation["original_sha256"])
current=read(C/"prepare-runtime-cumextrema157-qualification-v2.py",first_derivation["derived_sha256"])
restored=current.decode()
for edit in reversed(first_derivation["edits"]):
 need(restored.count(edit["after"])==edit["count"],"complete first-preparation inverse count")
 restored=restored.replace(edit["after"],edit["before"])
need(restored.encode()==first,"complete first-preparation history retained")
native_report=json.loads(read(N/"report.json","7a27b74134b375b0f735a136b0ab52c4b9d3e8aeedb645b582f8898d6f90ab70"))
native_authority=authority(A/"actual-authority-raw-v1.json","4b9db1701d2760758186860d185c5aa668c4d0ff2ccf540092b8a245cf7fd3a6","1a26abe60fb-10ced-f4b9",12535,N/"report.json")
intent=json.loads(read(C/"runtime-cumextrema1443-full43264-native-intent-v1.json","cdfc94ae077c9af0dc6c5e99aea1efd241334d397173436486d283842c89beb5"))
review=json.loads(read(C/"root-reviewed-cumextrema157-native-v1.json","acde09d25c0bf1af01af6b3c6ad23deda6daad804e14873b5bd356c68e67274c"))
need(native_authority["request"]==intent["request"]==review["exact_request"]
 and review["status"]=="REVIEWED_FOR_ONE_EXACT_NATIVE_LAUNCH","whole exact approved actual request")
prior=json.loads(read(C/"runtime-cumprod1437-full21422-native-intent-v1.json","3ed5f37cac63a265beeb8099b38567d8eb9a2b69a0d4ed2489b0e7122dcb57bd"))
restored=json.loads(json.dumps(intent["request"]))
for edit in reversed(intent["complete_request_inverse"]):
 field=edit["field"]
 if "index"in edit:
  index=edit["index"];need(restored[field][index]==edit["after"],"request argument inverse");restored[field][index]=edit["before"]
 else:need(restored[field]==edit["after"],"request field inverse");restored[field]=edit["before"]
need(restored==prior["request"]==intent["whole_previous_request"]and len(intent["complete_request_inverse"])==5,"whole original native request inverse")
need(native_report["status"]=="PASS_ALL43264_FIXED_I64_CUMEXTREMA_AND_SEPARATE_PROTOCOL_OWNER_CONTROLS"
 and native_report["source_contract_sha256"]==sha(contract_raw)
 and native_report["source_sha256"]=="fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0"
 and native_report["native_sha256"]=="bd9a336ee1beb5903b500a1fdd34f2800e2ffee95dc381b1f62398398258e830"
 and native_report["build_sha256"]=="d7d6385f224b960bc688590f0c4f29fb0cb3f7b5c4ee790bcf35a385f4a29476"
 and native_report["functions"]==1443 and native_report["counts"]["cases"]==43264
 and native_report["counts"]["success"]==29736 and native_report["counts"]["rejected"]==13528
 and native_report["counts"]["geometries"]==1691 and native_report["counts"]["successful_batches"]==3093
 and native_report["counts"]["by_error_type"]=={"IndexError":13528}
 and native_report["counts"]["protocol_refusals"]==139 and native_report["counts"]["late_failure_transactions"]==8
 and native_report["counts"]["values_releases"]==29736 and native_report["counts"]["indices_releases"]==29736
 and native_report["counts"]["output_releases"]==59472 and native_report["counts"]["paired_version_witnesses"]==59472
 and native_report["counts"]["survivor_snapshot_comparisons"]==29736
 and native_report["output_tensors_per_success"]==2 and native_report["complete_fields_per_output"]==17
 and native_report["paired_version_witnesses"]==59472
 and native_report["native_processes"]==1692 and native_report["frames"]==258051
 and native_report["owner_observations"]==679548 and native_report["owner_objects"]==127130 and native_report["record_files"]==137290
 and native_report["all_bound_inputs_unchanged"]and native_report["all_complete_request_response_and_owner_bytes_retained"]
 and native_report["version_witness_uses_empty_alias_fill_not_Torch_add_implementation"]
 and not native_report["two_output_allocation_failure_points_individually_qualified"]
 and not native_report["OOM_qualified"]and not native_report["full_upstream_contract_qualified"],"all original finite paired native counts and scope")
for logical,path,pin in(
 ("native/report.json",N/"report.json","7a27b74134b375b0f735a136b0ab52c4b9d3e8aeedb645b582f8898d6f90ab70"),
 ("native/external-actual-authority-raw-v1.json",A/"actual-authority-raw-v1.json","4b9db1701d2760758186860d185c5aa668c4d0ff2ccf540092b8a245cf7fd3a6"),
 ("native/root-review.json",C/"root-reviewed-cumextrema157-native-v1.json","acde09d25c0bf1af01af6b3c6ad23deda6daad804e14873b5bd356c68e67274c"),
 ("native/actual-launch-receipt.json",C/"runtime-cumextrema1443-full43264-native-actual-launch-v1.json","2f258f5c40773c1dcf293c3277d1a93e880e57eaed6eb62fc5e87bcaf5305aab"),
 ("reviewed-handoff/report.json",HAND/"report.json","c34bb0e45d7721cdb00e46483a1e6500b2689b37764ae8c6fdcee25e274361f5"),
 ("reviewed-handoff/manifest.json",HAND/"manifest.json","ad1cfcdfceb861ade72c8b83799f7720f9a8a2248336acd42a798aa0183f33f5"),
 ("reviewed-handoff/actual-authority-raw-v1.json",HAND/"actual-authority-raw-v1.json","211a41c89f268aab600dff128e8eaa46a8f521942c7b84241ed620e4c50b2839"),
 ("peer-review/report.json",B/"scope-cumextrema157-independent-producer-review-v3/report.json","a0807f072c8e5170fefcc7d4234568ea7d5401a603bb4c57105d78b05276a697"),
 ("peer-review/actual-authority-raw-v1.json",B/"scope-cumextrema157-independent-producer-review-v3/actual-authority-raw-v1.json","7a31317aebe3792d83e55d718244d8972f596b200a004dcbd794897807bb761b"),
 ("peer-review/independent-semantic-review-v1.json",B/"scope-cumextrema157-independent-producer-review-v3/independent-semantic-review-v1.json","8318a9d87c9f712185dddfcc30650247a093082e8ba40b40c1eda84dbb138a02"),
 ("documentation/correction-v1.json",C/"cumextrema157-record-documentation-correction-v1.json","6a2ffa8ba6a71e768e3590093e81c0595f00cbc351b6bb9341bf7771b59ed967"),
 ("documentation/correction-v2.json",C/"cumextrema157-record-documentation-correction-v2.json","babcb831797eaf25bb3bfc2e39d8ae54b24447adf8538e9f542d89734b35a069"),
 ("documentation/first-correction-preserved.md",B/"HeptaTorch/docs/native-rankn-cumextrema157-record-scope.md","792daabbb4330b4428cb10617b5be1881ec1c23e1aaf33a7f653f39ee4ff67c4")):
 b=read(path,pin);pack.add(path,logical,dict(bytes=len(b),sha256=pin),E+"/"+logical)
path=B/"HeptaTorch/docs/native-rankn-cumextrema157-record-scope-v2.md"
b=read(path,"3cea9c519a495175ac1985cd643716629e12392623996d5d73fe60236999dcce")
pack.add(path,"documentation/current-correction-v2.md",dict(bytes=len(b),sha256=sha(b)),
 "docs/native-rankn-cumextrema157-record-scope-v2.md")
catalog_raw=read(N/"records.json",native_report["records_sha256"]);catalog=json.loads(catalog_raw)
need(set(catalog)=={"schema","files"}and len(catalog["files"])==137290,"entire137290 native record catalog")
catalog_pin=dict(bytes=len(catalog_raw),sha256=sha(catalog_raw))
pack.external_file(N/"records.json",catalog_pin,reason="full137290 immutable native record catalog; complete bytes external to this bounded code/result increment")
selected=[];external_metadata=[]
for name in("source-proof.json","reference-binding.json","inputs-before.json","inputs-after.json","native-processes.json","owner-manifest.json","timing.json"):
 row=catalog["files"][name];p.safe(name);expected=dict(bytes=row["bytes"],sha256=row["sha256"],mode=row["mode"])
 if row["bytes"]<=65536:
  pack.add(N/name,"native-selected-only/"+name,expected)
  selected.append(dict(name=name,**row))
 else:
  pack.external_file(N/name,expected,reason="complete native provenance/census metadata exceeds65536-byte selected small-metadata scope")
  external_metadata.append(dict(name=name,**row))
need(read(N/"inputs-before.json")==read(N/"inputs-after.json"),"whole original input before after equality")
need(sha(read(N/"source-proof.json"))==native_report["source_proof_sha256"]
 and sha(read(N/"reference-binding.json"))==native_report["reference_binding_sha256"],"full native provenance proof identity")
actual=catalog["files"]["actual.jsonl"];need(actual["sha256"]==native_report["actual_sha256"],"all ordered actual result identity")
pack.external_file(N/"actual.jsonl",dict(bytes=actual["bytes"],sha256=actual["sha256"]),reason="complete43264 paired numerical result rows; external physical bytes bound by full records.json")
external_scope=dict(native_record_directory=str(N),all_record_files=137290,full_record_catalog=catalog_pin,
 full_record_catalog_selected=False,selected_native_metadata=selected,external_native_metadata=external_metadata,
 complete_frames_and_owners_not_archived_in_this_increment=True,every_other_record_full_identity_preserved_in_external_catalog=True,
 native_actual_authority_outside_record=True)
pack.text("NATIVE-RAW-BOUNDARY.json",p.js(external_scope))
for path,n,h,reason in(
 (B/"rankn-i64-cumextrema-draft-v1/source-v2/aggregate.hepta",4693287,native_report["source_sha256"],"whole own1443 HIA source; separate published complete mathematical sources and composer"),
 (B/"rankn-i64-cumextrema-draft-v1/native-build-v2/heptatorch",6066176,native_report["native_sha256"],"own independently built actual image; binary not duplicated in code/results increment"),
 (B/"rankn-i64-cumextrema-fixed-reference-v1/observations.jsonl",348216564,"f977fa76d901fcee0ae171d1fd71fd0e2b7a90d24953501b947baa46b09ab883","full independent43264 paired reference observations; immutable external raw")):
 pack.external_file(path,dict(bytes=n,sha256=h),reason=reason)
pack.add(LIB,"packaging/selected-code-result-packet-library-v1.py",dict(bytes=len(raw),sha256=sha(raw)),E+"/packaging/selected-code-result-packet-library-v1.py")
pack.add(Path(__file__),"packaging/package-cumextrema1443-producer-native-increment-v1.py",publication=E+"/packaging/package-cumextrema1443-producer-native-increment-v1.py")
pack.add(C/"package-cumextrema1443-producer-native-increment-v1-derivation.json","packaging/derivation.json",publication=E+"/packaging/derivation.json")
pack.add(C/"package-cumprod1437-producer-native-increment-v2.py","packaging/original-package-cumprod1437-producer-native-increment-v2.py",
 dict(bytes=19621,sha256="95fe45c8a42611da2edbb8f5bb60a327a63df4865fd9250dcfc9aadef9b38d92"),E+"/packaging/original-package-cumprod1437-producer-native-increment-v2.py")
pack.add(C/"package-cumprod1437-producer-native-increment-v2-derivation.json","packaging/original-v2-derivation.json",
 publication=E+"/packaging/original-v2-derivation.json")
inverse(Path(__file__),C/"package-cumprod1437-producer-native-increment-v2.py",
 C/"package-cumextrema1443-producer-native-increment-v1-derivation.json")
readme="""# Cumextrema157 own1443: complete producer and actual paired native evidence

This increment publishes all161 immutable validator sources, their complete147-source predecessor byte/mode mapping and eleven whole-file inverses, the complete SOURCE preparation and controller inverses, all actual SOURCE reports and streams, the exact approved native request and complete external original-H authority. The earlier233-file review handoff remains pre-native history. It is not the current qualification status.

SOURCE f245 passed73 original source refusals,40 paired-source refusals and5 paired positives,45 descriptor-arena refusals,39 descriptor-growth refusals and3 growth positives. The original135 complete Owner observations were preserved. The candidate is the exact own1443 source fc9e and its independently compiled bd9a image,28 objects and29 cold tool processes. Parallel1445 or other candidates do not inherit these numerical results.

Actual native f4b9 passed all43264 pre-frozen rank0..64 CPU I64 required-axis cummax/cummin cases over1691 geometries:29736 successful output pairs and13528 IndexError/status2 rejections. Values and indices each matched all17 snapshot fields, with distinct Tensor, Storage and Version identities and the recorded Version-independence witnesses. Alternating release orders checked29736 complete surviving output snapshots. There were3093 successful batches,1692 child processes,258051 frames and679548 complete Owner observations, retained as127130 CAS objects. The protocol domain passed139 total refusals, INCLUDING8 late-failure transactions. All137290 native record members remain sealed; H authority is outside the record directory. Session120, outer7200,CPU100 and8GiB were unchanged.

The Version witness uses a public empty alias and zero-element no-gradient fill to increment the shared Version without changing stored data. It is not an implementation claim for Torch add_. The specific first-output and second-output allocation-failure sites have not independently been qualified. No OOM or full upstream API coverage is claimed.

All233 reviewed source/handoff originals and their original POSIX modes are retained in the selected recoverable archive. All161 production files remain direct repository text. Non-production handoff evidence larger than65536 bytes remains complete in that archive. New small actual native reports, peer review and both external documentation corrections are included. The frozen record-schema.md contains a stale156 paragraph; the independent v2 correction preserves the original and corrects all157 counts. Its superseded external v1 wording is retained explicitly. No frozen validator assertion is changed.

The137290-entry native catalog is54,500,830 bytes and the complete Owner manifest is57,451,860 bytes. They remain EXTERNAL physical files at exact whole-file hashes in NATIVE-RAW-BOUNDARY.json and the selected catalog. Native metadata at most65536 bytes is selected; larger complete provenance/census metadata, all per-frame transports, all complete Owner objects, all ordered actual JSONL rows, the348216564-byte fixed reference, candidate aggregate and actual ELF remain external. The packager hashes each named external metadata/result file completely and compares the whole input before/after documents. This bounded increment is not a full offline archive of numerical raw evidence. The original128MiB selected-original and16MiB inline-tree bounds remain unchanged.

The selected archive is actually restored and every selected file's full bytes and mode are compared with its source. No native, Torch, compiler, SOURCE or numerical pure replay gate is rerun by this packager. Independent pure157 is a separate validation step and is not claimed here. Git tree/commit/ref changes remain with the root agent.
"""
result=dict(status="COMPLETE161_PRODUCER_SOURCE_AND_ACTUAL43264_PAIRED_NATIVE_PASS",producer_files=161,previous_complete_files=147,
 source_job="1a26a90731e-10ced-f245",native_job="1a26abe60fb-10ced-f4b9",source_contract_sha256=sha(contract_raw),
 source_sha256=native_report["source_sha256"],functions=1443,build_sha256=native_report["build_sha256"],native_sha256=native_report["native_sha256"],
 counts=native_report["counts"],native_processes=1692,frames=258051,owner_observations=679548,owner_objects=127130,record_files=137290,
 whole_previous_source_inverses=True,whole_approved_native_request_verified=True,pure157_qualification_claimed=False,
 all_numeric_raw_archived_here=False,full_native_record_catalog_external=True,protocol_total_includes_late_failures=True,
 two_output_allocation_failure_points_individually_qualified=False,OOM_qualified=False,full_upstream_contract_qualified=False,
 no_gate_reexecuted=True)
pack.finish(readme,result)
