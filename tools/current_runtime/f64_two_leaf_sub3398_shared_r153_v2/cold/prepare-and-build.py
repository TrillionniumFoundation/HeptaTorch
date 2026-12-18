import hashlib,importlib.util,json,sys
from pathlib import Path
R=Path("/workspace/scratch/26f138161a0c/heptatorch-ng6-r151/sub-r153-shared-v2");D=R/"cold";B=Path("/workspace/scratch/26f138161a0c/heptatorch-ng6-r151/sub-r152/cold-package")
INDEX=json.loads("{\"cold.py\":{\"bytes\":9119,\"sha256\":\"720fac4fa22033d1d78e7aec8ef27306b56704bca93ca4c5119476a4a8fdc11b\"},\"config.json\":{\"bytes\":6286,\"sha256\":\"60bc607bc62cdf5172f6f540e37447b6dfb4a97c5316a73f8c38981b736ff8a0\"},\"original-sub3398-v1-cold.py\":{\"bytes\":9119,\"sha256\":\"50e9ffb74795c8cb3aebac12f4055206a7ff834cc32f638840762474238f5fb4\"},\"whole-cold-reader-inverse.json\":{\"bytes\":601,\"sha256\":\"fc8e83eab9e7b25c7c5b553db5a569265f36f9e0eff4a0f1178b33fdad6f23f2\"}}")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for n,want in INDEX.items():assert pin((D/n).read_bytes())==want,n
C=json.loads((D/"config.json").read_bytes())
for n,want in C["frozen_files"].items():
 p=D/n
 if n!="cold.py":
  b=(B/n).read_bytes();assert pin(b)==want,n;p.parent.mkdir(parents=True,exist_ok=True)
  if p.exists():assert p.read_bytes()==b
  else:p.write_bytes(b)
 assert pin(p.read_bytes())==want,n
for key in ("compiler","linker"):assert pin(Path(C[key]).read_bytes())==C["tool_pins"][key]
old=(D/"original-sub3398-v1-cold.py").read_bytes();new=(D/"cold.py").read_bytes();inverse=json.loads((D/"whole-cold-reader-inverse.json").read_bytes());assert pin(old)==inverse["original"] and pin(new)==inverse["effective"]
restored=new.decode()
for e in reversed(inverse["edits"]):assert restored.count(e["after"])==e["count"];restored=restored.replace(e["after"],e["before"])
assert restored.encode()==old
P=D/"process.py";assert pin(P.read_bytes())=={"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
s=importlib.util.spec_from_file_location("sub3398v2_original_paired_process",P);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
directory=R/"cold-process";directory.mkdir(parents=True,exist_ok=False)
argv=[sys.executable,"-I","-S","-B",str(D/"cold.py"),"--config",str(D/"config.json"),"--config-sha256",INDEX["config.json"]["sha256"]]
with (directory/"request.json").open("x") as f:json.dump(dict(argv=argv,cwd=str(R),timeout_seconds=900),f,sort_keys=True,indent=2);f.write("\n")
receipt=m.execute(argv,directory,900,cwd=R,mirror_stderr=False)
assert json.loads((directory/"runner.json").read_bytes())==receipt
for channel in ("stdout","stderr"):assert pin((directory/("runner."+channel)).read_bytes())==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"])
assert receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in ("forced_cleanup","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups","timed_out","execution_error"))
report=json.loads((R/"paired/report.json").read_bytes());assert report["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD" and report["complete_products_identical"] and report["complete_products_and_reports_reread_after_both_builds"] and report["all_inputs_unchanged"]
print(json.dumps(dict(status="PASS_NEW_SHARED_SUBTRACTION_PAIRED_COLD",source=report["source"],native=report["native"],products=report["product_count"],functions=report["functions"],report=pin((R/"paired/report.json").read_bytes()))),flush=True)
