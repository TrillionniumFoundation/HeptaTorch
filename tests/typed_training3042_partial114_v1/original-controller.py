#!/usr/bin/env python3
"""Execute one complete original contract population on the exact integrated3042 image."""
import hashlib,importlib.util,json,sys
from pathlib import Path
ROOT=Path("/tmp/heptatorch-root-unified3042-v2")
SOURCE=ROOT/"partial-native-source"
BUILD=ROOT/"paired/native-first"
GROUPS={"partial44":("native.py","partial44.json",44),"errors20":("errors.py","errors20.json",20),"atomic44":("atomic.py","partial44.json",44),"controls6":("controls.py",None,6)}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 with Path(path).open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert len(sys.argv)==2 and sys.argv[1] in GROUPS
group=sys.argv[1];script,reference,count=GROUPS[group]
manifest_raw=(SOURCE/"manifest.json").read_bytes();manifest=json.loads(manifest_raw)
for row in manifest["files"]:assert pin(Path(row["path"]).read_bytes())=={k:row[k] for k in ("bytes","sha256")}
assert pin((BUILD/"runtime.hepta").read_bytes())==dict(bytes=9962252,sha256="fc3cd722ee1bcb84b2650be93b47a557be0c5f747b4c46609dd8b9a749254f29")
assert pin((BUILD/"heptatorch").read_bytes())==dict(bytes=11448320,sha256="1e4d93a5b5e8f1dcdc7921abf9a5a30fa67f9ccd42d7411ea65dc806c143aa23")
assert pin((BUILD/"build.json").read_bytes())==dict(bytes=90156,sha256="b4f890187c3ce8a7118f8f775409d888a230e8a54350d43250e8d8f1783c5cdc")
process_path=ROOT/"repository/tools/current_runtime/combined_matmul2806_v1/leaf/process.py"
assert pin(process_path.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
sp=importlib.util.spec_from_file_location("partial3042_original_process_"+group,process_path);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
output=ROOT/"partial-validation"/group;output.mkdir(parents=True,exist_ok=False)
argv=[sys.executable,"-I","-S","-B",str(SOURCE/"f64_partial_matmul_v1"/script),"--build",str(BUILD),"--support",str(SOURCE/"support"),"--output",str(output/"execution")]
if reference:argv+=["--reference",str(SOURCE/"reference"/reference)]
save(output/"request.json",dict(argv=argv,expected_cases=count,diagnostic_limit=None,case_or_reference_edits=False,source_manifest=pin(manifest_raw)))
logs=output/"process";logs.mkdir()
receipt=P.execute(argv,logs,3600,cwd=ROOT,mirror_stderr=True);save(output/"terminal.json",receipt)
assert receipt["started"] and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["forced_cleanup"] and not any(receipt.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
report_path=output/"execution/report.json";report_raw=report_path.read_bytes();report=json.loads(report_raw)
assert report["cases"]==count and report["source"]["sha256"]==manifest["source_sha256"] and report["native"]["sha256"]==manifest["native_sha256"]
for row in manifest["files"]:assert pin(Path(row["path"]).read_bytes())=={k:row[k] for k in ("bytes","sha256")}
assert (SOURCE/"manifest.json").read_bytes()==manifest_raw
summary=dict(group=group,status=report["status"],cases=report["cases"],frames=report["frames"],complete_owner_endpoints=report["complete_owner_endpoints"],report=pin(report_raw),process_exit_code=receipt["exit_code"],all_original_inputs_unchanged=True,case_and_comparison_logic_unchanged=True,actual_Torch_reexecuted=False,full_pytorch_rewrite_complete=False)
save(output/"summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
raise SystemExit(receipt["exit_code"])
