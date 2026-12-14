#!/usr/bin/env python3
"""Local compile/AST and complete-byte review only; never import or run the cold controller."""
from pathlib import Path
import ast,base64,hashlib,json,sys
P=Path(sys.argv[1])
raw=P.read_bytes()
r=json.loads(raw)
f=r["complete_files"]
def sha(x):return hashlib.sha256(x).hexdigest()
def git(x):return hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest()
for name,row in f.items():
 data=row["text"].encode()
 assert len(data)==row["bytes"] and sha(data)==row["sha256"] and git(data)==row["git_blob_sha1"],name
before=f["original15a68_controller"]["text"];after=f["controller"]["text"]
d=json.loads(f["complete-controller-derivation.json"]["text"])
assert d["before_text"]==before and d["after_text"]==after and len(d["edits"])==15
x=before
for row in d["edits"]:
 assert x.count(row["before"])==1,row["label"]
 x=x.replace(row["before"],row["after"],1)
assert x==after
for row in reversed(d["edits"]):
 assert x.count(row["after"])==1,row["label"]
 x=x.replace(row["after"],row["before"],1)
assert x==before
def functions(text):
 lines=text.splitlines(keepends=True);tree=ast.parse(text)
 compile(tree,"<unexecuted-cold-review>","exec",dont_inherit=True,optimize=0)
 return {n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in tree.body if isinstance(n,ast.FunctionDef)}
old=functions(before);new=functions(after)
assert set(old)==set(new) and len(new)==10
assert [k for k in old if old[k]!=new[k]]==["source_configuration","main"]
kept=["need","sha","js","read","write","mod","bound_source","verify_source_authority"]
assert all(old[k]==new[k]for k in kept)
cfg=json.loads(f["configuration"]["text"])
i=json.loads(f["exact_intent"]["text"])
source_intent=json.loads(f["source_exact_intent"]["text"])
authority=json.loads(f["source_authority_projection"]["text"])
assert i["request"]==r["exact_request"]
request_sha=sha(json.dumps(i["request"],sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode())
assert request_sha==i["request_canonical_sha256"]==r["request_canonical_sha256"]
old_intent=json.loads(f["original15a68_exact_intent"]["text"])
old_authority=json.loads(f["original15a68_original_authority"]["text"])
assert old_intent["request"]==old_authority["request"]
inverse=dict(i["request"]);inverse["args"]=list(inverse["args"])
inverse["args"][3]=old_intent["request"]["args"][3];inverse["idempotency_key"]=old_intent["request"]["idempotency_key"]
assert inverse==old_intent["request"]
assert authority["request"]==source_intent["request"]
assert sha(json.dumps(source_intent["request"],sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode())=="e0ff8000044d04aed6508761cffda1e8d2a323aef16eb0a104690927cbeb32a9"
status=json.loads(authority["terminal_raw"]);launch=json.loads(authority["launch_raw"])
assert status["state"]=="succeeded" and status["exit_code"]==0 and not status["timed_out"] and not status["cancelled"] and status["output_complete"] and status["output_durable"]
assert authority["job_id"]==status["job_id"]==launch["job"]["id"]=="1a2727efeb8-10ced-15e7c"
assert len(authority["output_pages_raw"])==1
page=json.loads(authority["output_pages_raw"][0])
for kind in("stdout","stderr"):
 stream=page[kind];data=stream["text"].encode()
 assert stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(data)==status["log_bytes"][kind]["stored"]==status["log_bytes"][kind]["seen"]
 assert stream["eof"] and data==bytes.fromhex(stream["bytes_hex"]) and not status["log_truncated"][kind] and status["log_synced"][kind] and status["log_errors"][kind] is None
assert page["stderr"]["text"]==""
def value(name):return json.loads(f["actual15e7c/"+name]["text"])
report=value("report.json");contract=value("source-contract.json");build=value("source-build-contract.json")
assert json.loads(page["stdout"]["text"])==report
assert len(page["stdout"]["text"].encode())==13278
partition=value("partition/partition.json");manifest=value("partition/manifest.json");proof=value("source-proof.json")
controls=value("source-controls.json");typed=value("typed-ssa28.json")
assert manifest==build["expected_manifest"] and build["limits"]==partition["limits"]==report["fixed_limits"]
assert (report["functions"],report["source_files"],report["source_local_inputs"],report["source_variants"],report["source_identity_refusals"],report["captured_identity_positive_checks"],report["typed_SSA_bodies"],report["partition_units"])==(1542,169,168,28,56,2,28,30)
assert len(contract["local_inputs"])==168 and len(contract["local_modes"])==168
assert cfg["limits"]==dict(expected_objects=30,expected_processes=31,cpu_quota_percent=100,memory_max_bytes=17179869184,timeout_seconds=3600,each_native_tool_timeout_seconds=120,minimum_free_bytes=17179869184,session_timeout_seconds=120)
assert cfg["actual_SOURCE"]["units"]==build["own_fresh_object_count"]==30 and build["own_tool_processes"]==31
assert set(partition["summary"]["module_dependencies"])=={"owners","rng03"}|{"rankn_adview1542_%02d"%n for n in range(28)}
assert len(manifest["units"])==30 and {x["name"]for x in manifest["units"]}==set(partition["summary"]["module_dependencies"])
actual=cfg["actual_SOURCE"]
assert len(actual["files"])==18 and set(actual["files"])==set(report["outputs"])|{"contract","report","source_intent","authority"}
for role,row in report["outputs"].items():assert row==actual["files"][role],role
for role,name in (("contract","actual15e7c/source-contract.json"),("report","actual15e7c/report.json"),("source_intent","source_exact_intent"),("authority","source_authority_projection")):
 row=actual["files"][role];p=f[name]
 assert row["bytes"]==p["bytes"] and row["sha256"]==p["sha256"]
assert proof["parent_actual_SOURCE"]==report["parent_actual_SOURCE"]
assert proof["parent_proof"]["AD_view_cases_unimplemented"]==[36,37,38,39]
assert contract["AD_view_source_cases"]==[36,37,38,39] and contract["native_numerical_view_cases_executed"]==[]
assert len(controls["controls"])==28 and sum(len(x["refusals"])for x in controls["controls"])==56
assert len(typed["checked_bodies"])==28
bindings={"configuration":cfg,"actual":actual,"report":report,"contract":contract,"build_contract":build,"partition_record":partition,"partition":partition["summary"],"manifest":manifest,"own_proof":proof,"parent_proof":proof["parent_proof"],"source_controls":controls,"typed":typed,"auth":authority,"source_intent":source_intent,"request":source_intent["request"]}
reads=set()
for node in ast.walk(ast.parse(after)):
 if isinstance(node,ast.Subscript)and isinstance(node.value,ast.Name)and node.value.id in bindings and isinstance(node.slice,ast.Constant)and isinstance(node.slice.value,str):
  assert node.slice.value in bindings[node.value.id],(node.value.id,node.slice.value)
  reads.add((node.value.id,node.slice.value))
for item in r["materialization"]["files"]:
 req=item["chunk_request"];commit=item["commit_request"];data=base64.b64decode(req["data_base64"],validate=True)
 assert len(data)==item["bytes"]==req["size"]==commit["size"] and sha(data)==item["sha256"]==req["sha256"]==commit["sha256"] and git(data)==item["git_blob_sha1"]
 assert req["offset"]==0 and req["expected_version"]==commit["expected_version"]=="absent"
 assert item["expected_mode"]==384 and item["expected_link_count"]==1 and item["complete_same_version_readback_required"]
assert len(r["materialization"]["files"])==4
assert P.read_bytes()==raw
result=dict(status="PASS_LOCAL_STATIC_COMPLETE_COLD_INVERSE_AND_ACTUAL_SOURCE_BINDING",before_bytes=len(before.encode()),after_bytes=len(after.encode()),whole_edits=15,unchanged_helpers=kept,changed_functions=["source_configuration","main"],literal_field_reads=len(reads),current_SOURCE_job=authority["job_id"],source_roles=18,source_members=169,expected_fresh_objects=30,expected_tool_processes=31,controller_executed=False,compiler_executed=False,Tensor_executed=False,Torch_executed=False,H_executed=False,complete_input_final_reread=True)
print(json.dumps(result,sort_keys=True))
