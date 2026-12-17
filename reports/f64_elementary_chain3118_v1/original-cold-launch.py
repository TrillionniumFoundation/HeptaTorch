#!/usr/bin/env python3
import hashlib,importlib.util,inspect,json,sys
from pathlib import Path
R=Path("/dev/shm/heptatorch-f64elementary-chain3118-r105-v1")
PROJECT=R/"repository";HERE=PROJECT/"tools/current_runtime/f64_elementary_chain3118_v1"
PARENT=Path("/tmp/heptatorch-root-unified3112-r111-v1/paired/native-first/runtime.hepta")
TOOLS=Path("/tmp/heptatorch-root-r111-recovered3070-v1/cold/paired/native-first/toolchain")
ARCHIVE=Path("/tmp/heptatorch-native-full48-r105-v1/source-v3/archive.py")
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated supervised build")
 original=R/"original-process.py";need(sha(original)=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","whole original9586")
 spec=importlib.util.spec_from_file_location("original_process",original);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 argv=[sys.executable,"-I","-S","-B",str(HERE/"build.py"),"--project",str(PROJECT),"--parent",str(PARENT),"--compiler",str(TOOLS/"stack-module-compiler"),"--linker-image16",str(TOOLS/"stack-linker-session"),"--output",str(R/"paired"),"--timeout","900"]
 process=R/"cold-process";process.mkdir()
 kw=dict(cwd=PROJECT,mirror_stderr=False);inspect.signature(m.execute).bind(argv,process,2400,**kw)
 (R/"cold-request.json").write_text(json.dumps(dict(argv=argv,source_parent_sha256=sha(PARENT),original_process_sha256=sha(original)),indent=2)+"\n")
 receipt=m.execute(argv,process,2400,**kw);(R/"cold-receipt.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
 summary=dict(receipt=receipt,status="COLD_CHILD_FAILED")
 if (R/"paired/report.json").exists():
  report=json.loads((R/"paired/report.json").read_bytes())
  summary.update({k:report.get(k) for k in ("status","source","functions","native_sha256","paired_artifacts","complete_products_identical","complete_parent_inverse")})
 (R/"summary.json").write_text(json.dumps(summary,sort_keys=True,indent=2)+"\n")
 capture=[sys.executable,"-I","-S","-B",str(ARCHIVE),"--root",str(R),"--output","/dev/shm/HeptaTorch_F64_Elementary_Chain3118_Cold_r105_v1.zip","--include",str(PARENT),"--include",str(TOOLS/"stack-module-compiler"),"--include",str(TOOLS/"stack-linker-session"),"--include",str(ARCHIVE)]
 proc=R.with_name(R.name+"-archive-process");proc.mkdir()
 inspect.signature(m.execute).bind(capture,proc,300,**kw)
 cap=m.execute(capture,proc,300,**kw)
 (R.with_name(R.name+"-archive-receipt.json")).write_text(json.dumps(cap,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:v for k,v in summary.items() if k!="receipt"},sort_keys=True));print(json.dumps(dict(archive_exit_code=cap["exit_code"],archive_stdout_EOF=cap["stdout_EOF"],archive_stderr_EOF=cap["stderr_EOF"],archive_stderr_bytes=cap["stderr_bytes"])),flush=True)
 need(receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not receipt["forced_cleanup"] and not receipt["cleanup_errors"],"full authoritative original cold termination")
 need(cap["exit_code"]==0 and cap["stdout_EOF"] and cap["stderr_EOF"] and cap["stderr_bytes"]==0 and not cap["forced_cleanup"] and not cap["cleanup_errors"],"complete original cold archive")
if __name__=="__main__":main()
