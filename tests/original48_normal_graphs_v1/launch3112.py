#!/usr/bin/env python3
"""Execute one frozen normal cohort through the original whole process supervisor."""
import argparse,hashlib,importlib.util,inspect,json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PROJECT=Path("/tmp/heptatorch-native-full48-r105-v1/original12")
BUILD=Path("/tmp/heptatorch-root-unified3112-r111-v1/paired/native-first")
SOURCE="2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17"
NATIVE="af97fe1122590a6eed6361746e4ee9f55592bfbaca7a8104e3c7c46465721f4a"
def need(v,m):
 if not v:raise ValueError(m)
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--suite",choices=["original12","full48"],required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated supervisor entry")
 root=Path("/dev/shm/heptatorch-native3112-"+a.suite+"-r105-v1");need(not root.exists(),"new actual physical cohort");root.mkdir()
 original=PROJECT/"tests/current_runtime_process.py";need(sha(original)=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","entire original9586")
 runner=load(original,"original9586");need(sha(BUILD/"runtime.hepta")==SOURCE and sha(BUILD/"heptatorch")==NATIVE,"whole actual3112 HIA and ELF")
 if a.suite=="original12":
  command=[sys.executable,"-I","-S","-B",str(HERE/"probe3112.py"),"--binary",str(BUILD/"heptatorch"),"--source",str(BUILD/"runtime.hepta"),"--build-report",str(BUILD/"build.json"),"--reference",str(PROJECT/"reference/observations.jsonl.gz"),"--reference-report",str(PROJECT/"reference/report.json"),"--output",str(root/"native"),"--expected-native-sha256",NATIVE]
 else:
  command=[sys.executable,"-I","-S","-B",str(HERE/"native.py"),"--project",str(PROJECT),"--build",str(BUILD),"--reference",str(PROJECT/"reference/observations.jsonl.gz"),"--reference-report",str(PROJECT/"reference/report.json"),"--output",str(root/"native"),"--source-sha256",SOURCE,"--native-sha256",NATIVE,"--functions","3112"]
 process=root/"process";process.mkdir()
 kw=dict(cwd=HERE,mirror_stderr=False);inspect.signature(runner.execute).bind(command,process,2400,**kw)
 (root/"request.json").write_text(json.dumps(dict(command=command,cwd=str(HERE),timeout_seconds=2400,source_sha256=SOURCE,native_sha256=NATIVE,original_supervisor_sha256=sha(original)),indent=2)+"\n")
 receipt=runner.execute(command,process,2400,**kw);(root/"supervisor-receipt.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
 child_ok=receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
 summary=dict(schema="heptatorch.unified3112.normal-original-suite.supervised.v1",suite=a.suite,child_ok=child_ok,receipt=receipt,original_numerical_qualification_transferred=False)
 if (root/"native/report.json").exists():
  raw=(root/"native/report.json").read_bytes();data=json.loads(raw);summary["report"]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());summary["cases"]=data["cases"];summary["observed_gaps"]=data.get("observed_gaps",data.get("total_observed_gaps"));summary["status"]=data["status"]
 (root/"summary.json").write_text(json.dumps(summary,sort_keys=True,indent=2)+"\n")
 capture=[sys.executable,"-I","-S","-B",str(HERE/"archive.py"),"--root",str(root),"--output","/dev/shm/HeptaTorch_3112_"+a.suite+"_r105_v1.zip","--include",str(HERE),"--include",str(PROJECT/"tests"),"--include",str(PROJECT/"tools"),"--include",str(PROJECT/"reference")]
 for q in (BUILD/"runtime.hepta",BUILD/"heptatorch",BUILD/"build.json",BUILD.parent/"report.json"):capture+=["--include",str(q)]
 archive_process=root.with_name(root.name+"-archive-process");archive_process.mkdir();inspect.signature(runner.execute).bind(capture,archive_process,300,**kw)
 cap=runner.execute(capture,archive_process,300,**kw)
 archive_receipt=root.with_name(root.name+"-archive-receipt.json");archive_receipt.write_text(json.dumps(cap,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:v for k,v in summary.items() if k!="receipt"},sort_keys=True));print(json.dumps(dict(archive_exit_code=cap["exit_code"],archive_stdout_EOF=cap["stdout_EOF"],archive_stderr_EOF=cap["stderr_EOF"],archive_stderr_bytes=cap["stderr_bytes"],archive_receipt=str(archive_receipt))),flush=True)
 need(child_ok,"original full native collector termination")
 need(cap["exit_code"]==0 and cap["stdout_EOF"] and cap["stderr_EOF"] and cap["stderr_bytes"]==0 and not cap["forced_cleanup"] and not cap["cleanup_errors"],"whole finished cohort archive/readback")
if __name__=="__main__":main()
