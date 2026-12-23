"""Replay complete original R4/backward source obligations; grants no native credit."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
PIN="abab81697ebed639c800e6bde206c387c3ff61233bf18e2de079d69310294b66"
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def physical(p):
 s=p.stat();return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def snapshot(root,index):
 paths={str(p.relative_to(root))for p in root.rglob("*")if p.is_file()}
 need(paths==set(index["files"])|{"PACKAGE.json"},"complete component membership")
 out={}
 for name,row in index["files"].items():
  p=root/name;s=physical(p);b=p.read_bytes();need(physical(p)==s,"stable complete9 read")
  need(len(b)==row["bytes"]and sha(b)==row["sha256"]and s[2]&511==row["mode"],"whole source member "+name)
  out[name]=s
 return out
p=argparse.ArgumentParser(description=__doc__);p.add_argument("--component",required=True,type=Path);p.add_argument("--output",required=True,type=Path);a=p.parse_args()
a.component=a.component.resolve();a.output=a.output.resolve();need(not a.output.exists(),"fresh output required")
raw=(a.component/"PACKAGE.json").read_bytes();need(sha(raw)==PIN,"complete source package manifest")
index=json.loads(raw);before=snapshot(a.component,index)
q=dict(repository=str(a.component/"repository"),source=str(a.component/"actual-runtime.hepta"),output=str(a.output),module=(a.component/"whole_wrapper_domains.py").read_text())
controller=(a.component/"run_controller.py").read_text()
r=subprocess.run([sys.executable,"-I","-S","-B","-c",controller],input=json.dumps(q).encode(),capture_output=True,check=False)
a.output.mkdir(parents=True,exist_ok=True)
(a.output/"public-stdout").write_bytes(r.stdout);(a.output/"public-stderr").write_bytes(r.stderr)
need(snapshot(a.component,index)==before,"full component bytes/membership/9fields unchanged")
report=json.loads((a.output/"REPORT.json").read_bytes())
need(r.returncode==0 and report["status"]=="PASS_TEN_COMPLETE_RESOURCE_WRAPPER_DOMAINS"and len(report["controls"])==23 and all(x["rejected"]for x in report["controls"]),"actual full source proof and negative controls")
need(report["native_executed"]is False and report["original_resource7_qualified"]is False,"no source-to-native credit")
summary=dict(status="PASS_COMPLETE_TEN_ROOT_PUBLIC_SOURCE_REPLAY",case_count_changed=False,native_executed=False,original_resource7_qualified=False,original35_qualified=False,whole_pytorch_rewrite_complete=False,manifest_sha256=sha(raw),component_files=len(before),proof=report["proof"],controls=23)
(a.output/"SUMMARY.json").write_text(json.dumps(summary,sort_keys=True,indent=2)+"\n")
print(json.dumps(summary),flush=True)
