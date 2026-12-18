import hashlib,importlib.util,json,sys
from pathlib import Path
R=Path("/workspace/scratch/26f138161a0c/heptatorch-ng6-r151/sub-r153-shared-v2/source");PARENT=Path("/workspace/scratch/26f138161a0c/heptatorch-ng6-r151/sub-r152")
INDEX=json.loads("{\"compose.py\":{\"bytes\":14382,\"sha256\":\"0fb7d113418964e453e15ec48a3e8aa335d8f9d84236d2c9f301001b07209deb\"},\"config.json\":{\"bytes\":2243,\"sha256\":\"7750083e30ccc272de86f3bb6d39aa0b67bf3419899b5517246ac2e8754c4e3b\"},\"original-r152-compose.py\":{\"bytes\":14326,\"sha256\":\"3b3201f0faa8fbf2cb9cbd49c69fa1286923610ccb7a1db63c69c37231241e53\"},\"shared-outplace-producer-inverse.json\":{\"bytes\":1394,\"sha256\":\"e60ce32d6f82b57f5507a5495fe3b72322da8d725a6878ca09e12ad720cdf9b6\"}}")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for name,want in INDEX.items():assert pin((R/name).read_bytes())==want,name
C=json.loads((R/"config.json").read_bytes())
for name,want in C["files"].items():
 b=(PARENT/name).read_bytes();assert pin(b)==want,name;p=R/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
process=PARENT/"cold-package/process.py";raw=process.read_bytes();assert pin(raw)=={"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
s=importlib.util.spec_from_file_location("sub3398v2_original_process",process);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
out=R.parent/"out";run=R.parent/"source-process";run.mkdir(parents=True,exist_ok=False)
argv=[sys.executable,"-I","-S","-B",str(R/"compose.py"),"--config",str(R/"config.json"),"--config-sha256",INDEX["config.json"]["sha256"],"--output",str(out)]
with (run/"request.json").open("x") as f:json.dump(dict(argv=argv,cwd=str(R.parent),timeout_seconds=180),f,sort_keys=True,indent=2);f.write("\n")
receipt=m.execute(argv,run,180,cwd=R.parent,mirror_stderr=False)
assert receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in ("forced_cleanup","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups","timed_out","execution_error"))
assert json.loads((run/"runner.json").read_bytes())==receipt
for channel in ("stdout","stderr"):assert pin((run/("runner."+channel)).read_bytes())==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"])
s=importlib.util.spec_from_file_location("sub3398v2_source_inverse",R/"compose.py");producer=importlib.util.module_from_spec(s);s.loader.exec_module(producer)
old=(PARENT/"reconstructed3398.hepta").read_bytes();assert pin(old)=={"bytes":11133259,"sha256":"4dd9f91236c10f7fc6418cc479f9ac0bf5a1aa02a02e9efad74e853892d8f8dc"}
new=(out/"aggregate.hepta").read_bytes();a=producer.functions(old);b=producer.functions(new);assert list(a)==list(b) and len(a)==3398
changed=[n for n in a if a[n]!=b[n]];assert changed==["f64binaryad_backward"]
before="  sub_shared_sum:u64 = call(sub_shared_s,sub_shared_negative,sub_shared_gradient) {\"function\":\"f64binaryad_sum_computed\"}\n";after="  sub_shared_one:u64 = const() {\"value\":1}\n  sub_shared_sum:u64 = call(sub_shared_s,sub_shared_one,sub_shared_negative,sub_shared_gradient) {\"function\":\"f64binaryad_add_tensor\"}\n"
assert a[changed[0]].decode().count(before)==b[changed[0]].decode().count(after)==1 and b[changed[0]].replace(after.encode(),before.encode())==a[changed[0]]
restored=producer.HEADER+b"".join(a[n] if n in changed else b[n] for n in b);assert restored==old
proof=dict(schema="heptatorch.sub3398.shared-outplace-immediate-whole-inverse.r153.v1",original=pin(old),effective=pin(new),changed_functions=changed,unchanged_complete_functions=3397,whole_immediate_parent_inverse=True,original_function=a[changed[0]].decode(),effective_function=b[changed[0]].decode(),before=before,after=after,original_full_a38_inverse_repeated=True,source_admission=pin((out/"source-admission.json").read_bytes()),source_process=receipt,native_executed=False,Torch_executed=False)
with (R.parent/"immediate3398-inverse.json").open("x") as f:json.dump(proof,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps(dict(status="PASS_COMPLETE_SOURCE_GATES_AND_BOTH_PARENT_INVERSES",source=pin(new),source_admission=proof["source_admission"],original_functions_unchanged=3397)),flush=True)
