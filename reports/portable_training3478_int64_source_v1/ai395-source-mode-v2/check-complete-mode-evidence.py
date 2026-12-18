import ast,hashlib,json
from pathlib import Path
P=Path("/tmp/heptatorch-e891-ai395-transport-c10d-v1")
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def bodies(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b"".join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def inverse(before,after,edits):
 value=before
 for e in edits:
  old,new=e["old"].encode(),e["new"].encode();at=e["offset"]
  assert value[at:at+len(old)]==old
  value=value[:at]+new+value[at+len(old):]
 assert value==after
 for e in reversed(edits):
  old,new=e["old"].encode(),e["new"].encode();at=e["offset"]
  assert value[at:at+len(new)]==new
  value=value[:at]+old+value[at+len(new):]
 assert value==before
 return {"original":pin(before),"derived":pin(after),"edits":len(edits),"complete_forward_and_inverse":True}
raw=(P/"mode-controls-report.json").read_bytes()
assert pin(raw)=={"bytes":43717,"sha256":"4415941dc1d7654ce5b89845aa06eff59df38bffb7f08ec52f7666c1565c53cf"}
r=json.loads(raw);assert r["positive_count"]==len(r["positive_controls"])==10 and r["rejection_count"]==len(r["rejection_controls"])==18
assert all(x["passed"] is True for x in r["positive_controls"])
assert all(x["rejected"] is True and x["expected_gate"] in x["message"] for x in r["rejection_controls"])
roles=["old_failure_mechanism","parent-source-replay","parent-compose","successor-compose","partition"]
assert [c["role"] for c in r["child_records"]]==roles and r["actual_ordinary_python_children"]==5
assert len({c["terminal"]["pid"] for c in r["child_records"]})==5
for child in r["child_records"]:
 t=child["terminal"];assert type(t["exit_code"]) is int and t["exit_code"]==0
 assert all(t[k] is True for k in ("started","stdout_EOF","stderr_EOF","cleanup_completed"))
 assert all(t[k] is False for k in ("timed_out","kill_requested","kill_succeeded"))
 assert t["stderr"]["bytes"]==0 and child["qualification"]=="ORDINARY_PYTHON_WRITER_ONLY"
old=r["positive_controls"][4]["evidence"]["observed"]
assert old["observed_child_umask"]==0o077 and len(old["files"])==6 and all(v["mode"]==0o600 for v in old["files"].values())
for row,role,parent_mask in zip(r["positive_controls"][5:9],roles[1:],(0o077,0o027,0,0o022)):
 e=row["evidence"];assert row["name"]=="all outputs and complete receipt "+role
 assert e["parent_umask"]==parent_mask and e["observed"]["observed_child_umask"]==0o022
 assert len(e["observed"]["files"])==6 and all(type(v["mode"]) is int and v["mode"]==0o644 for v in e["observed"]["files"].values())
 q=e["readback"]["request"]
 assert type(q["file_creation_umask"]) is int and q["file_creation_umask"]==0o022
 assert q["timeout_seconds"]==1200 and q["cleanup_timeout_seconds"]==15 and q["address_space_limit_bytes"]==4*(1<<30) and q["cpu_affinity_count"]==1
for name in ("compiler_executed","native_application_executed","Torch_executed","complete_e891_source_chain_executed","runtime_qualified","actual_AI_failure_tree_touched"):
 assert r[name] is False
for name in ("all_original_inputs_unchanged","existing_source_file_mode_gate_unchanged","original_child_limits_unchanged"):assert r[name] is True
proof=json.loads((P/"mode-inverse.json").read_bytes());old_common=(P/"old-common.py").read_bytes();new_common=(P/"new-common.py").read_bytes();old_source=(P/"old-source.py").read_bytes();new_source=(P/"new-source.py").read_bytes()
a=inverse(old_common,new_common,proof["edits"]);b=inverse(old_source,new_source,proof["source_consumer_inverse"]["edits"])
of,nf=bodies(old_common),bodies(new_common)
assert set(of)==set(nf) and sorted(k for k in of if of[k]!=nf[k])==["read_stage","stage"]
assert bodies(old_source)==bodies(new_source)
assert a["original"]==proof["original"] and a["derived"]==proof["derived"]
assert b["original"]==proof["source_consumer_inverse"]["original"] and b["derived"]==proof["source_consumer_inverse"]["derived"]
out={"schema":"heptatorch.e891.root-mode-controls-complete-readback.v1","status":"PASS_COMPLETE_FINITE_MODE_EVIDENCE_AND_SOURCE_INVERSES_ONLY","source_commit":"ef777db59f0e079c24ce51a56e15e58436a4d5ee","complete_actual_report":pin(raw),"positive_controls":10,"rejection_controls":18,"actual_ordinary_python_children":5,"original600_file_modes":6,"fixed644_file_modes":24,"all_original_process_limits_retained":True,"common_inverse":a,"source_inverse":b,"all_source_functions_unchanged":True,"all_other_common_helpers_unchanged":True,"complete_source_chain_claimed":False,"native_qualification_claimed":False}
encoded=(json.dumps(out,indent=2,sort_keys=True)+"\n").encode()
(P/"root-mode-readback.json").write_bytes(encoded)
print(encoded.decode(),end="")
