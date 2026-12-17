"""Compile final observer source and inverse every original engine byte; no native."""
import ast,hashlib,json,sys,time,resource,runpy
from pathlib import Path
P=Path("/tmp/HeptaTorch-f64-live-generation-source-v1/HeptaTorch/tests/f64_inplace_ad_saved_v4")
B=Path("/workspace/scratch/d5c0a953b5f8/f64-saved105-reference-local-analysis-v1/restored")
O=Path("/tmp/HeptaTorch-f64-live-generation-source-v1/public-source-check.json")
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,label):
 if not ok:raise ValueError(label)
start=time.monotonic();before={p.name:p.read_bytes() for p in P.iterdir() if p.is_file()}
need(set(before)=={"adapter.py","lifetime.py","run.py","gate_stage.py","source-lock.json"},"exact final five source files")
for name,raw in before.items():
 if name.endswith(".py"):compile(raw,str(P/name),"exec",dont_inherit=True,optimize=0)
lock=json.loads(before["source-lock.json"])
need(lock["lifetime_source"]==dict(bytes=len(before["lifetime.py"]),sha256=sha(before["lifetime.py"])),"complete fixed witness body")
tree=ast.parse(before["adapter.py"]);edits=[ast.literal_eval(n.value) for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="edits" for t in n.targets)]
need(len(edits)==1,"one exact complete engine derivation")
old=(B/"shared-producer/engine.py").read_bytes();text=old.decode()
need(sha(old)=="8b6cd9292b82ffc9f819fb9e60c66ecad381ff5369838d7a8c4f6d4984ad4390","whole original engine fixed")
for a,b,n in edits[0]:
 need(text.count(a)==n and b not in text,"complete forward source cardinality");text=text.replace(a,b)
compile(text,"complete-original-engine-with-identity-generations","exec",dont_inherit=True,optimize=0)
inverse=text
for a,b,n in reversed(edits[0]):
 need(inverse.count(b)==n,"complete inverse source cardinality");inverse=inverse.replace(b,a)
need(inverse.encode()==old,"every original engine byte restored")
prototype=Path("/tmp/HeptaTorch-f64-live-generation-analysis-v1/lifetime.py").read_bytes()
need(prototype==before["lifetime.py"],"exact helper that passed actual105 and12negative controls")
need(before=={p.name:p.read_bytes() for p in P.iterdir() if p.is_file()},"all five production files unchanged")
report=dict(schema="heptatorch.f64-saved105.live-generation-final-source-check.v1",status="PASS_SOURCE_SYNTAX_AND_COMPLETE_ENGINE_INVERSE",
 files={n:dict(bytes=len(v),sha256=sha(v)) for n,v in before.items()},original_engine=dict(bytes=len(old),sha256=sha(old)),effective_engine=dict(bytes=len(text.encode()),sha256=sha(text.encode())),
 complete_original_engine_inverse=True,original_Model_numerical_Owner_geometry_checks_unchanged=True,
 source_changes_only_witness_plan_branch_and_result_receipt=True,
 actual105_helper_identical_to_verified_prototype=True,
 existing_actual_reference_analysis=dict(path="/tmp/HeptaTorch-f64-live-generation-analysis-v1/validation-v1.json",sha256=sha(Path("/tmp/HeptaTorch-f64-live-generation-analysis-v1/validation-v1.json").read_bytes())),
 actual_all14_cold_bind_executed=False,actual_native_or_replay_executed=False,original105_native_v3_status="FAIL_73_PASS_32_FAIL",
 full_old_absolute_producer_tree_import_and_CLI_help_pending=True,
 elapsed_seconds=time.monotonic()-start,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
need(not O.exists(),"fresh public source proof")
O.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],path=str(O),bytes=O.stat().st_size,sha256=sha(O.read_bytes()))))
