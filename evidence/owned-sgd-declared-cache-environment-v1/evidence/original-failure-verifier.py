import ast,hashlib,json,pathlib
B=pathlib.Path("/workspace/scratch/96be4b2d4f31/native_ops")
O=B/"reference49469832408_actual_v1"
raw=(O/"complete-archive-read.json").read_bytes()
assert hashlib.sha256(raw).hexdigest()=="f071fe3fae8fe271f6b7ae4650b7dc7c4279d8ff82aa3989224b36924dcfd6ce"
r=json.loads(raw); files=r["selected_complete_bodies"]
prefix="runner-temp/successor2044-owned-sgd-reference-ci/reference/"
def original(name):
 x=files[prefix+name];v=x["text"].encode()
 assert len(v)==x["bytes"] and hashlib.sha256(v).hexdigest()==x["sha256"]
 return json.loads(v)
ctx=original("original24/reference-context.json")
provenance=original("original24/observations-provenance.json")
intent=original("original24-execution/reference-intent.json")
runner=original("original24-execution/runner.json")
outer=original("reference-results.json")
assert provenance["status"]=="PASS" and len(provenance["checks"])==11 and all(x is True for x in provenance["checks"].values())
assert ctx["support_import"]["calls"]==1 and ctx["support_import"]["returned"] is True
assert ctx["support_import"]["actual_original_argv"]==ctx["actual_original_argv"]==runner["argv"]==intent["argv"]
assert ctx["orig_argv_rewritten"] is False and ctx["changed_inputs"]==[]
assert ctx["error"]["type"]=="AssertionError" and ctx["error"]["message"]=="real original process argv and clean environment retained; no synthetic invocation"
assert ctx["status"]=="FAIL_REFERENCE_WRAPPER" and ctx["execute_calls"]==1 and ctx["target_exit"] is None
assert "actual_process" not in ctx and "whole_original_installed_before_after_complete" not in ctx
assert runner["exit_code"]==1 and runner["stdout_EOF"] is True and runner["stderr_EOF"] is True
assert runner["started"] is True and runner["forced_cleanup"] is False and runner["cleanup_errors"]==[]
assert runner["timeout_seconds"]==300 and intent["environment"]==dict(PATH="/bin:/usr/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8")
for name,count in (("stdout",1201),("stderr",929)):
 x=files[prefix+"original24-execution/runner."+name];v=x["text"].encode()
 assert len(v)==count==runner[name+"_bytes"] and hashlib.sha256(v).hexdigest()==runner[name+"_sha256"]==x["sha256"]
assert outer["status"]=="FAIL_INDEPENDENT_REFERENCE" and outer["native_executed"] is False and outer["native_values_compared"]==0
assert not any(p.endswith("/observations.json") or "/schedule5/" in p for p in files)
assert not any(x["path"].startswith(prefix) and x["path"].endswith("/observations.json") for x in r["members"])
repo=B/"owned_sgd_provenance_fix_v1/repository"
helper=(repo/"tests/pinned_reference_custody.py").read_bytes()
assert hashlib.sha256(helper).hexdigest()=="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
tree=ast.parse(helper);n=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="actual_process")
function=ast.get_source_segment(helper.decode(),n)
assert "argv=list(sys.orig_argv)" in function and "environment=dict(os.environ)" in function
wrapper=(repo/"tests/successor2044_owned_sgd_reference_v1/reference_runner.py").read_bytes()
assert hashlib.sha256(wrapper).hexdigest()=="1b49f0e1092cccf44fc20530c590fd140fdbc7ed58f2b62bedbec84da0413cdb"
assert wrapper.index(b"need(actual['argv']==old_orig_argv and actual['environment']==custody.BASE_ENVIRONMENT")<wrapper.index(b"return original_execute(*values,**keywords)")
result=dict(schema="heptatorch.owned-sgd.reference49469832408-failure-closure.v1",
 status="CLOSED_ORIGINAL_FAILURE_BEFORE_NUMERICAL_EXECUTE",
 artifact_id=16847122402,zip=r["zip"],members=len(r["members"]),regular_files=r["regular_files"],
 returned_provenance_captured=True,all_eleven_original_checks_passed=True,
 original_child_argv=runner["argv"],original_exit_code=1,stdout_bytes=1201,stderr_bytes=929,
 original_double_EOF=True,unchanged_original_argv=True,
 failing_predicate="post-import actual environment == original clean BASE_ENVIRONMENT",
 exact_changed_environment_keys="NOT_RECORDED_IN_ORIGINAL_FAILURE",
 actual_process_implementation=function,original_provenance=provenance,
 original_context_text=files[prefix+"original24/reference-context.json"]["text"],
 original_runner_text=files[prefix+"original24-execution/runner.json"]["text"],
 original_stderr=files[prefix+"original24-execution/runner.stderr"]["text"],
 original_stdout=files[prefix+"original24-execution/runner.stdout"]["text"],
 original24_measurement_entered=False,original_schedule5_entered=False,
 original_reference_failure_preserved=True,prior283_public_state_version_differences="OPEN_UNCHANGED",
 new_reference_or_native_executed=False)
out=O/"failure-closure.json"
with out.open("x") as f:json.dump(result,f,indent=2,sort_keys=True);f.write("\n")
print(json.dumps(dict(status=result["status"],bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest()),sort_keys=True))

