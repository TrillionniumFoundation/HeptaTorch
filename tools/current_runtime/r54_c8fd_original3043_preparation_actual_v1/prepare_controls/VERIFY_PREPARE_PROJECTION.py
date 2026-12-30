import ast,hashlib,json,pathlib,sys
root=pathlib.Path(sys.argv[1])
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
a=(root/"PREPARE_EXECUTION_ARGS.json").read_bytes();x=json.loads((root/"PREPARE_LAUNCH_WHOLE_INVERSE.json").read_bytes());p=json.loads((root/"PREPARE_EXECUTION_PLAN.json").read_bytes())
assert pin(a)=={k:x["execution_arguments"][k] for k in("bytes","sha256")} and a==x["execution_arguments"]["whole_utf8"].encode()
z=json.loads(a);before=x["original_command"]["whole_utf8"].encode();original=json.loads(before)
for k,v in x["projection"]["added_execution_fields"].items():assert z.pop(k)==v
for k,v in x["projection"]["removed_metadata"].items():assert k not in z;z[k]=v
assert enc(z)==before and pin(before)=={k:x["original_command"][k]for k in("bytes","sha256")}
original_a=json.loads(a)
for k in x["projection"]["copied_fields"]:assert original_a[k]==original[k]
control=x["control_identity"];b=control["whole_original_utf8"].encode();assert b==control["whole_executed_utf8"].encode()
assert pin(b)=={k:control[k]for k in("bytes","sha256")} and len(b)==30725
assert control["forward_edits"]==control["inverse_edits"]==[]
ast.parse(b);compile(b,control["path"],"exec")
assert original_a["timeout_seconds"]==600 and original_a["memory_max_bytes"]==4294967296 and original_a["nice"]==0
assert "cpu_quota_percent"not in original_a and "stdin"not in original_a
assert original_a["args"]==["-I","-S","-B",control["path"],"--control-inputs",original["control_inputs"]["path"],"--endpoint",x["endpoint"]["path"]]
assert original["selected_for_execution"]is False and original["endpoint_ready"]is True
assert p["launch"]==pin(a) and p["launch_inverse"]==pin((root/"PREPARE_LAUNCH_WHOLE_INVERSE.json").read_bytes())
assert p["preserved_population"]["cases_per_client"]==3043 and p["preserved_population"]["native_children_per_client"]==48
assert p["preserved_population"]["batch_size"]==128 and p["preserved_population"]["last_batch"]==99
report=dict(status="PASS_LOCAL_EXACT_COMMAND_PROJECTION_WHOLE_INVERSE_AND_ORIGINAL30725_COMPILE_ONLY",launch=pin(a),inverse=pin((root/"PREPARE_LAUNCH_WHOLE_INVERSE.json").read_bytes()),control=pin(b),same_original_control_bytes=True,complete_metadata_inverse=True,actual_H_process_started=False,PREPARE_executed=False,numerical_executed=False)
print(json.dumps(report,sort_keys=True,indent=2))
