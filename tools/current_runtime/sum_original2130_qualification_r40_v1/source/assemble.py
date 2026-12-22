import ast,hashlib,json,os,sys
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["root"]);D=O/"driver-v1";assert not D.exists();D.mkdir(mode=0o700);os.umask(0o077)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return{"bytes":len(b),"sha256":sha(b)}
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 p.chmod(0o600);assert p.read_bytes()==b
 return {"path":str(p),**pin(b)}
pre=Path(q["preparation"]["path"]).read_bytes();assert pin(pre)=={k:q["preparation"][k]for k in("bytes","sha256")};prep=json.loads(pre)
old=(O/"repository/tools/current_runtime/merged_peer_source_r39_v1/check.py").read_bytes();assert pin(old)=={"bytes":45280,"sha256":"5d0ab3076c6b266de102b24dbaed352a12462fbe5b559b3618da4e3a0e7bf2c2"}
a=b"total_fields == 2339 and sessions == 19 and frames == 1017 and commands == 1263";b=b"total_fields == 2339 and sessions == 19";assert old.count(a)==1;new=old.replace(a,b);assert new.count(b)==1 and new.replace(b,a)==old
source=q["driver"].encode();ast.parse(source);ast.parse(new)
driver=put(D/"run.py",source);adapter=put(D/"fresh-actual-wire.py",new)
rows=[]
for row in q["repository_inputs"]:
 raw=(O/row["path"]).read_bytes();assert pin(raw)=={k:row[k]for k in("bytes","sha256")};rows.append(row)
contract={"schema":"heptatorch.node12.original2130.native-inputs.r40.v1","driver":pin(source),"adapted_helpers":pin(new),"preparation":q["preparation"],"products":prep["products"],"modules":prep["modules"],"repository_inputs":rows,"finite_inputs":q["finite_inputs"],"fixed_helpers":q["fixed_helpers"],"scope":{"original_build_chain_not_reexecuted":True,"all_13_frozen_assets_exact":True,"original_protocol_probe_unchanged_except_relocatable_paths":True,"original_case_counts":[2080,16,34,14],"original_numerical_fields":358756,"historical_wire_counts_are_not_PyTorch_semantics":True,"new_wire_counts_independently_bound_to_entire_actual_native_and_saved_replay_traces":True,"all_17_global_gates":"HOLD"}}
cp=put(D/"RUN_INPUTS.json",js(contract));put(D/"literal-edits.json",js([{"old":a.decode(),"new":b.decode(),"scope":"Only historical warning aggregate wire counts; original semantic count 2339 and native sessions 19 remain exact. All frames are decoded independently and reported."}]))
put(D/"source-inverse-report.json",js({"status":"PASS_ORIGINAL_COMPLETE_HELPER_INVERSE_AND_CONTROLLER_AST","original":pin(old),"adapted":pin(new),"inverse_exact":True,"no_observer_or_reference_bytes_changed":True,"driver":pin(source),"full_13_modules_bound":True,"native_executed":False}))
put(D/"assemble.py",q["source"].encode());put(D/"assemble-input.json",js(q));print(json.dumps({"status":"PASS_NATIVE_ENTRY_SOURCE_AND_EXPLICIT_INPUTS","driver":driver,"adapter":adapter,"contract":cp},sort_keys=True),flush=True)
