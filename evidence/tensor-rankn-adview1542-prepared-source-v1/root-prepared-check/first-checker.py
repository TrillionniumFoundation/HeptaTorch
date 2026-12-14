#!/usr/bin/env python3
from pathlib import Path
import ast,hashlib,json
D=Path(__file__).resolve().parent;x=json.loads((D/"prepared-input.json").read_text());r=x["review"];s=x["stage"];i=json.loads(x["intent_text"]);p=json.loads(x["payload_text"])
def need(v,m):
 if not v:raise AssertionError(m)
def pin(t):
 b=t.encode();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def verify(t,q):
 for k,v in pin(t).items():need(q[k]==v,"whole body "+k)
def bodies(t):
 tr=ast.parse(t);ls=t.splitlines(keepends=True);return {n.name:"".join(ls[n.lineno-1:n.end_lineno])for n in tr.body if isinstance(n,ast.FunctionDef)},tr
authority=json.loads(x["source_authority_text"]);old=authority["request"]["args"][4];cur=r["whole_controller"]["text"];d=r["complete_controller_derivation"]
verify(cur,r["whole_controller"]);need(d["before_text"]==old and d["after_text"]==cur and len(d["edits"])==9,"whole actual parent controller")
verify(old,d["before"]);verify(cur,d["after"]);walk=old
for e in d["edits"]:need(walk.count(e["before"])==1,"unique forward");walk=walk.replace(e["before"],e["after"],1)
need(walk==cur,"whole forward")
for e in reversed(d["edits"]):need(walk.count(e["after"])==1,"unique inverse");walk=walk.replace(e["after"],e["before"],1)
need(walk==old,"whole inverse");ob,ot=bodies(old);nb,nt=bodies(cur)
need(set(ob)==set(nb)and len(ob)==10 and[n for n in ob if ob[n]!=nb[n]]==["main"],"all9 actual original helper bodies")
need(p["inline_files"]==s["inline_files"],"all72 exact local validated whole sources")
need(r["source_file_manifest"]==s["source_files"]and r["source_files"]==169 and r["source_copy_count"]==97 and r["source_inline_count"]==72,"entire169 source manifest")
verify(x["payload_text"],r["complete_materialization_payload"]);verify(x["intent_text"],r["exact_unsubmitted_intent"])
need(r["exact_unsubmitted_intent"]["text"]==x["intent_text"],"whole intent literal")
req=i["request"];cfg_raw=req["stdin"];cfg=json.loads(cfg_raw);canon=lambda v:json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False)
need(req["args"]==["-I","-S","-B","-c",cur,pin(cfg_raw)["sha256"]],"entire exact current request")
need(pin(canon(req))["sha256"]==i["canonical_request_sha256"]and pin(canon(req))["bytes"]==i["canonical_request_bytes"],"canonical exact request")
restored=dict(req)
for k in ["args","stdin","idempotency_key"]:restored[k]=authority["request"][k]
need(restored==authority["request"]==i["original_request_complete_inverse"],"all other original process fields unchanged")
need(req["timeout_seconds"]==600 and req["cpu_quota_percent"]==100 and req["memory_max_bytes"]==4294967296 and req["env"]=={}and i["session_timeout_seconds"]==120,"original exact resources")
need(req["idempotency_key"]=="nativeops-adview1542-parent1584f-complete-source-v1"and cfg["copy_files"]==s["copy_files"],"new unique key and all97 exact physical copies")
verify(cfg_raw,r["exact_configuration"]);verify(x["payload_text"],cfg["materialization"]);need(cfg["materialization"]["mode"]==384 and len(x["payload_text"].encode())<=4194304 and len(cfg_raw.encode())<=1048576,"complete original bounded inputs")
assign={n.targets[0].id:n.value for n in nt.body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)}
need(json.loads(ast.literal_eval(assign["EXPECTED_COPIES"].args[0]))==s["copy_files"],"entire literal original97")
need(ast.literal_eval(assign["O"].args[0])==cfg["output"]==r["planned_output"]and ast.literal_eval(assign["Q"].args[0])==cfg["package_directory"]==r["planned_namespace"],"separate exact namespaces")
need(ast.literal_eval(assign["SOURCE_CONTRACT"])==cfg["source_contract_sha256"]==s["inline_files"]["source-contract.json"]["sha256"],"SOURCE contract")
need(ast.literal_eval(assign["BUILD_CONTRACT"])==cfg["source_build_contract_sha256"]==r["source_build_contract"]["sha256"],"build contract")
aux=p["auxiliary_files"];need(len(aux)==9,"all9 auxiliary files")
for n,f in aux.items():verify(f["text"],f);need(f["mode"]==420,"aux mode")
for n in [n for n in aux if n.startswith("portable/")]:need(aux[n]==s["original_parent_auxiliary"][n],"whole unchanged original support")
need(aux["source-controller.py"]["text"]==cur and aux["source-controller-origin.py"]["text"]==old and json.loads(aux["source-controller-derivation.json"]["text"])==d,"entire controller auxiliary binding")
need(aux["source-build-contract.json"]["text"]==r["source_build_contract"]["text"],"whole own contract")
bc=json.loads(r["source_build_contract"]["text"]);lr=x["local_reports"]["files"];local=lambda n:json.loads(lr[n]["text"])
need(bc["expected_manifest"]==local("partition/manifest.json")and bc["limits"]==local("partition/partition.json")["limits"]and bc["own_fresh_object_count"]==30 and bc["own_tool_processes"]==31,"frozen whole actual partition and future counts")
need(bc["candidate"]==local("report.json")["source"]and bc["expected_source_variants"]==28 and bc["expected_identity_refusals"]==56 and bc["expected_identity_positive_checks"]==2 and bc["expected_typed_SSA_bodies"]==28,"all original own source denominators")
inst=r["local_exact_installer_review"];verify(inst["source"]["text"],inst["source"]);verify(inst["physical_report"]["text"],inst["physical_report"])
need(inst["original_SDK"]["exit_code"]==0 and inst["original_SDK"]["chunk_id"]=="411dd7"and inst["original_SDK"]["output"]==inst["physical_report"]["text"],"complete original installer static result")
need(json.loads(inst["physical_report"]["text"])["canonical_request_sha256"]==i["canonical_request_sha256"],"original installer bound same request")
need(i["planned_positive_materialization"]==dict(expected_absent=True,mode=384,single_regular_link=True,full_SHA_size_Git_required=True,independent_complete_file_info_and_same_version_full_read_required=True,chunk_size=262144,part_count=9),"exact future materialization boundary")
result=dict(schema="heptatorch.root-prepared1542-SOURCE-exact-review.v1",status="PASS_COMPLETE_SOURCE_CONTROLLER_PAYLOAD_EXACT_INTENT_PREPARATION_ONLY",source_members=169,copies=97,inline=72,auxiliary=9,controller=pin(cur),complete_original_helpers_unchanged=9,whole_controller_forward_inverse_edits=9,whole_original_request_inverse=True,canonical_request_sha256=i["canonical_request_sha256"],original_resources=dict(timeout_seconds=600,cpu_quota_percent=100,memory_max_bytes=4294967296,session_timeout_seconds=120,env={}),original_installer_static_exit=0,original_installer_static_chunk="411dd7",planned_payload=pin(x["payload_text"]),payload_materialized=False,H_dispatched=False,future_cold_not_authorized=True)
out=json.dumps(result,sort_keys=True,indent=2)+"\n";(D/"prepared-root-result.json").write_text(out);print(out,end="")
