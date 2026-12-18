import hashlib,importlib.util,json,sys
from pathlib import Path
configuration=Path("/dev/shm/heptatorch-ng6-sub3398-shared-r153-cold-inputs-v2/config.json");I=configuration.parent;D=Path("/workspace/scratch/26f138161a0c/heptatorch-ng6-r151/sub-r153-shared-v2/cold")
raw=configuration.read_bytes();assert hashlib.sha256(raw).hexdigest()=="583bd68ccf5f9a6ba4d435b30f3e4718755bbfce6dbf9ebcefc6c0d15636ca01";C=json.loads(raw)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for name,want in C["frozen_files"].items():assert pin((D/name).read_bytes())==want,name
for key in ("compiler","linker"):assert pin(Path(C[key]).read_bytes())==C["tool_pins"][key]
P=D/"process.py";s=importlib.util.spec_from_file_location("sub3398v2_unchanged_cold_process",P);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
run=I/"process";run.mkdir();argv=[sys.executable,"-I","-S","-B",str(D/"cold.py"),"--config",str(configuration),"--config-sha256","583bd68ccf5f9a6ba4d435b30f3e4718755bbfce6dbf9ebcefc6c0d15636ca01"]
with (run/"request.json").open("x") as f:json.dump(dict(argv=argv,cwd=str(I),timeout_seconds=900),f,sort_keys=True,indent=2);f.write("\n")
receipt=m.execute(argv,run,900,cwd=I,mirror_stderr=False)
assert json.loads((run/"runner.json").read_bytes())==receipt
for channel in ("stdout","stderr"):assert pin((run/("runner."+channel)).read_bytes())==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"])
assert receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in ("forced_cleanup","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups","timed_out","execution_error"))
report=json.loads((Path(C["output"])/"report.json").read_bytes());assert report["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD" and report["complete_products_identical"] and report["complete_products_and_reports_reread_after_both_builds"] and report["all_inputs_unchanged"]
print(json.dumps(dict(status="PASS_NEW_SHARED_SUBTRACTION_PAIRED_COLD",source=report["source"],native=report["native"],products=report["product_count"],functions=report["functions"],report=pin((Path(C["output"])/"report.json").read_bytes()))),flush=True)
