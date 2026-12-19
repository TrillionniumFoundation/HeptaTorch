from pathlib import Path
import ast,hashlib,json,zlib
ROOT=Path("/run/heptatorch-root-workbench/wave49-evidence")
REPO=ROOT/"checkout"
T=REPO/"tests"
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):return path.read_bytes()
def js(path):return json.loads(read(path))
def norm(d):
 if d.get("structuredContent") is not None:return d["structuredContent"]
 return json.loads(next(v["text"] for v in d["content"] if v["type"]=="text"))
def sdk(path):return norm(js(path))
def terminal(authority,streams,job,stdout,stderr):
 a=sdk(authority);s=sdk(streams)
 assert a["job_id"]==s["job_id"]==job and a["exit_code"]==0 and a["state"]=="succeeded"
 assert a["output_complete"] and a["output_durable"] and a["terminal_publication_confirmed"]
 assert not a["timed_out"] and not a["cancelled"]
 result={}
 for name,p in (("stdout",stdout),("stderr",stderr)):
  raw=read(p);v=s[name]
  assert bytes.fromhex(v["bytes_hex"])==raw==v["text"].encode()
  assert v["offset"]==0 and v["next_offset"]==v["size"]==len(raw) and v["eof"]
  assert a["log_bytes"][name]==dict(seen=len(raw),stored=len(raw))
  assert a["log_synced"][name] and not a["log_truncated"][name] and a["log_errors"][name] is None
  result[name]=pin(raw)
 return dict(job=job,exit_code=0,complete_durable_streams=result)
# The original source diagnosis: use Python integers to retain every nanosecond.
D=T/"class_index_common3692_reference_rebind_v1/evidence/complete-499-source-diagnostic-v1"
raw=read(D/"original-report.json");compressed=read(D/"original-report.json.gz")
decoder=zlib.decompressobj(31);decoded=decoder.decompress(compressed,2*1024*1024)+decoder.flush()
assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and decoded==raw
d=json.loads(raw);records=d["all_original_source_records"]
assert len(records)==499 and d["declared_inputs"]==499 and d["matching_inputs"]==498 and d["difference_count"]==1
missing=d["differences"][0]["path"];matched=0
for path,row in records.items():
 assert row["expected"]["path"]==path and row["expected"]["nlink"]==1
 if path==missing:
  assert "actual" not in row and not row["exact_original_identity_equal"]
  assert row["read_error"]["type"]=="FileNotFoundError" and row["expected"]["bytes"]==7728400
 else:
  assert row["actual"]==row["expected"] and row["exact_original_identity_equal"]
  assert len(row["actual"]["identity"])==6 and all(isinstance(v,int) for v in row["actual"]["identity"])
  matched+=1
assert matched==498 and not d["all499_source_inputs_match"] and not d["complete_current_custody_pass"]
for key in ("Torch_executed","native_executed","mathematical_comparison_executed","numerical_qualification_granted","old_physical_identity_recreated","original_manifest_modified","private_environment_modified","reference_recollected"):
 assert d[key] is False
dt=terminal(D/"authority-sdk.json",D/"complete-streams-sdk.json","1a28c25c2ed-774e-702e",D/"stdout.txt",D/"stderr.txt")
s=js(D/"stdout.txt");assert s["report"]==pin(raw) and s["gzip"]==pin(compressed) and s["differences"]==d["differences"]
# Complete physical originals from the earlier failed custody admission.
F=T/"class_index_common3692_reference_rebind_v1/evidence/complete-missing-restoration-source-report-v2"
fread=sdk(F/"complete-original-read-sdk.json");assert not fread["truncated"] and len(fread["files"])==11
remote="/tmp/HeptaTorch-ND192-reference-rebind-admission-H-v2"
fpaths=[]
for item in fread["files"]:
 assert item["path"].startswith(remote+"/") and item["eof"]
 relative=item["path"][len(remote)+1:];b=read(F/"original"/relative)
 assert b==item["text"].encode() and pin(b)==dict(bytes=item["size"],sha256=item["sha256"])
 fpaths.append(relative)
observed=F/"original/observed";ft=js(observed/"control/terminal.json")
assert ft["started"] and ft["exit_code"]==1 and ft["timeout_seconds"]==3600 and not ft["forced_cleanup"]
assert not ft["running_descendants_after_cleanup"] and not ft["cleanup_errors"]
for name in ("stdout","stderr"):
 b=read(observed/("control/runner."+name))
 assert ft[name+"_EOF"] and pin(b)==dict(bytes=ft[name+"_bytes"],sha256=ft[name+"_sha256"])
fa=js(observed/"admission/report.json");fs=js(observed/"admission/source-admission.json");fr=js(observed/"control/resource-report.json")
assert fa["status"]=="FAIL_RETAINED" and missing in fa["error"] and "FileNotFoundError" in fa["error"]
assert fs["status"]=="PASS_COMPLETE_REFERENCE_REBIND_SOURCE_ONLY" and fs["files"]==43 and fs["complete_fixed_producer_files"]==11
assert fs["source_only"] and len(fs["inputs"])==42 and not fs["physical_rebind_executed"]
assert fr["sample_count"]==14 and fr["actual_process_resource_violation"] is None and fr["final_resource_violation"] is None
for key in ("mathematical_comparison_executed","native_executed","Torch_executed","public_numerical_qualification_granted","old_current_custody_restored"):
 assert fa[key] is False
assert js(observed/"report.json")["process"]==ft
# Independent project environment and the unchanged eleven-source producer.
G=T/"class_index_common3692_reference_generation3_v1"
R=G/"evidence/actual-restoration-and-original11-request-v1"
E=G/"evidence/actual-original-eleven-v1"
original=E/"original/original-eleven-v1"
env=js(R/"actual-environment.json");envpin=pin(read(R/"actual-environment.json"))
assert envpin==dict(bytes=1837,sha256="b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241")
assert env["private_files"]==17467 and env["official_installed_members"]==12567
rt=terminal(R/"authority-sdk.json",R/"complete-streams-sdk.json","1a28c44ea41-774e-7193",R/"stdout.txt",R/"stderr.txt")
rs=js(R/"stdout.txt");assert {k:rs["environment"][k] for k in ("bytes","sha256")}==envpin
custodypin={k:rs["initial_custody"][k] for k in ("bytes","sha256")}
assert custodypin==dict(bytes=13179663,sha256="e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea")
request=js(R/"original-eleven-request.json");guard=read(R/"original-eleven-guard.py")
assert request["args"]==["-I","-S","-B","-c",guard.decode()]
assert request["timeout_seconds"]==js(R/"basis-original3600-reference-request.json")["timeout_seconds"]==3600
tree=ast.parse(guard);argv=next(ast.literal_eval(v.value) for v in tree.body if isinstance(v,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="ARGV" for t in v.targets))
intent=js(E/"original/original-eleven-request-intent.json")
assert intent["argv"]==argv and intent["original_worker_timeout_seconds"]==1200 and intent["original_outer_timeout_seconds"]==3600
assert intent["mathematical_cases"]==0 and not intent["old_ND192_reference_recollected"] and not intent["old_native_reexecuted"]
et=terminal(E/"original-eleven-authority2-sdk.json",E/"original-eleven-streams-sdk.json","1a28c4c7fe2-774e-71fd",E/"stdout.txt",E/"stderr.txt")
whole=js(original/"report.json");prov=js(original/"actual-provenance/report.json")
assert whole["status"]=="PASS_COMPLETE_CUSTODY_AND_ACTUAL_ORIGINAL_ELEVEN_PREDICATES"
assert prov["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
assert whole["actual_reference_report"]==pin(read(original/"actual-provenance/report.json"))
assert whole["environment"]==prov["environment"]==envpin and whole["environment_path"]==prov["environment_path"]==rs["environment"]["path"]
for name in ("before","after"):assert {k:whole[name][k] for k in ("bytes","sha256")}==custodypin
assert whole["entire_before_after_custody_equal"] and whole["all_inputs_unchanged"]
assert whole["private_files"]==17467 and whole["official_members"]==12567 and whole["mathematical_cases"]==prov["mathematical_cases"]==0
assert not whole["old_native_or_reference_PASS_transferred"] and not whole["HeptaTorch_native_executed"] and not prov["HeptaTorch_native_executed"]
assert len(prov["oracle_provenance"]["checks"])==11 and all(v is True for v in prov["oracle_provenance"]["checks"].values())
assert prov["oracle_provenance"]["status"]=="PASS" and prov["audit"]==dict(process_attempts=0)
assert prov["torch_threads"]==1 and prov["actual_cpu_capability"]=="AVX2"
assert prov["all_complete_source_inputs_unchanged"] and not prov["previous_actual_reference_observations_transferred"]
process=js(original/"process/runner.json");assert process==whole["process"] and process["exit_code"]==0 and process["started"] and process["timeout_seconds"]==1200
assert process["argv"]==prov["actual_process"]["argv"]==whole["request_intent"]["argv"] and process["pid"]==prov["actual_process"]["pid"]
assert not process["forced_cleanup"] and not process["cleanup_errors"] and not process["running_descendants_after_cleanup"]
for name in ("stdout","stderr"):
 b=read(original/("process/runner."+name));assert process[name+"_EOF"] and pin(b)==dict(bytes=process[name+"_bytes"],sha256=process[name+"_sha256"])
fixed=G/"basis/original-fixed215";manifest=js(fixed/"source-manifest.json")
assert len(manifest["files"])==10 and len(list(fixed.iterdir()))==11
fixedpins={name:pin(read(fixed/name)) for name in [*manifest["files"],"source-manifest.json"]}
for name,wanted in manifest["files"].items():assert fixedpins[name]=={k:wanted[k] for k in ("bytes","sha256")}
for name,wanted in fixedpins.items():
 key="/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2/"+name
 assert {k:whole["full_source_inputs"][key][k] for k in ("bytes","sha256")}==wanted
 assert prov["inputs"][key]==whole["full_source_inputs"][key]==intent["source_inputs"][key]
result=dict(schema="heptatorch.root-nd192-generation3-actual-source-chain.v1",status="PASS_COMPLETE_ORIGINAL_DIAGNOSIS_AND_NEW_ELEVEN_REPORTS",
 historical_missing_source=dict(path=missing,original=records[missing]["expected"],matched_source_identities=498,declared=499,report=pin(raw),compressed=pin(compressed),terminal=dt,old_custody_restored=False),
 historical_admission_failure=dict(original_files=len(fpaths),source_only_files=43,exit_code=1,stdout=pin(read(observed/"control/runner.stdout")),stderr=pin(read(observed/"control/runner.stderr")),resource_samples=14),
 generation3=dict(restoration_terminal=rt,eleven_terminal=et,environment=envpin,original_source_files=11,oracle_predicates=11,worker_timeout_seconds=1200,outer_timeout_seconds=3600,mathematical_cases=0,private_files=17467,official_members=12567,before_after_initial_custody_recorded_pin=custodypin,whole_custody_bytes_independently_read_here=False,new_original_11_report=pin(read(original/"report.json")),new_provenance_report=pin(read(original/"actual-provenance/report.json"))),
 ND192_numerical_qualification=False,original14_qualification=False,full_pytorch_acceptance="HOLD",Torch_or_native_reexecuted_here=False)
output=ROOT/"nd-generation3-root-review.json";output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True))
