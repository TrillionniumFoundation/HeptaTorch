#!/usr/bin/env python3
"""Create-only fixed new source, then original full P8 and fresh F64 binary96 capture."""
import hashlib,json,os,stat,subprocess,sys,time,traceback,urllib.request
from pathlib import Path
D=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")
G=Path("/tmp/HeptaTorch-f64-binary-ad-reference-source-preparation-v1")
REFERENCE=Path("/tmp/HeptaTorch-f64-binary-ad-reference-v1")
FIXED_REF="af90d349e8cb9150a7571ac4b0346db1d20dd4da"
FILES={
  "tests/f64_binary_ad_v1/cases.json": {
    "bytes": 86945,
    "sha256": "3429ff602aaab8279ace3adfa1906f80ddb5e5ba35a1cc632d18c2eea1a6a25d"
  },
  "tests/f64_binary_ad_v1/cases.py": {
    "bytes": 2383,
    "sha256": "a9f354118950fe62b3c4a46b5e302b602e0de1f7861ec43c3a669592ddc19a15"
  },
  "tests/f64_binary_ad_v1/reference.py": {
    "bytes": 9668,
    "sha256": "5b23a0ebb40d80ac8639bb73b55239b2684d5a18d474c0cbd51ba77c57af8f13"
  },
  "tests/f64_binary_ad_v1/collect_reference.py": {
    "bytes": 750,
    "sha256": "b0872fbe5415e0b3ec94d7ce129c03115717090f3ef4cb4f849754d7fce13ed8"
  },
  "tests/f64_binary_ad_v1/inputs-lock.json": {
    "bytes": 2660,
    "sha256": "291559d559347d31ba0034794a02c11934fa4d164ca787e351d669f0290aa540"
  },
  "tests/f64_binary_ad_v1/reference_stage.py": {
    "bytes": 8139,
    "sha256": "f3255e8758fcd7eaf7083d9747f76b32fab8258782bbb94731e4bd2caa14d120"
  },
  "tests/f64_binary_ad_v1/reference-stage-origin.json": {
    "bytes": 1422,
    "sha256": "404e4f942f6c0c25b5cfc260ddd464830bb97e7baebca2a274db1ce9f02f746c"
  },
  "tests/f64_binary_ad_v1/reference_preflight.py": {
    "bytes": 3515,
    "sha256": "3eeac9b49a449174977f307bb51dce622f788f8d43d09418a2e8b242fa309fa3"
  },
  "tests/f64_binary_ad_v1/reference-preflight-origin.json": {
    "bytes": 1893,
    "sha256": "c3922ed198527d228adb6e202229fe3bd3b7078a6afdaf87819ca827cd72e602"
  },
  "tests/f64_binary_ad_v1/check_reference_sources.py": {
    "bytes": 2490,
    "sha256": "a4a979e61ec44507b74fe613234b3e83fe411869c61bef7bd98bdabb8c448429"
  },
  "tests/f64_binary_ad_v1/README.md": {
    "bytes": 1737,
    "sha256": "7a909bb9705167736a61fedc731a85a3d36dc9f7b0fa06f5e9e2b8d1ef7a3022"
  },
  "tests/f64_binary_ad_v1/source-preparation-manifest.json": {
    "bytes": 2357,
    "sha256": "2110499b73066a6ce22dbb16baaa5b3759ecb4222b22f0c7298fe0461a71fcfb"
  }
}
def need(x,m):
 if not x:raise ValueError(m)
def identity(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary physical source")
 with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
 b=p.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable complete physical bytes")
 return dict(bytes=b.st_size,sha256=h)
def save(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
def stage(name,argv,timeout):
 o=G/"processes"/name;o.mkdir(parents=True,exist_ok=False);save(o/"argv.json",argv);started=time.monotonic()
 with (o/"stdout").open("xb") as out,(o/"stderr").open("xb") as err:
  r=subprocess.run(argv,cwd=D,stdout=out,stderr=err,timeout=timeout,check=False)
 row=dict(label=name,argv=argv,cwd=str(D),exit_code=r.returncode,elapsed_seconds=time.monotonic()-started,
 stdout=identity(o/"stdout"),stderr=identity(o/"stderr"),stdout_EOF=True,stderr_EOF=True,process_has_terminated=True)
 save(o/"process.json",row);print(json.dumps(dict(stage=name,exit_code=r.returncode,elapsed_seconds=row["elapsed_seconds"])),flush=True)
 need(r.returncode==0 and (o/"stderr").read_bytes()==b"","entire actual original process "+name)
 return row
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated exact source controller")
 G.mkdir(parents=False,exist_ok=False);started=time.monotonic();stages=[];restored=[]
 try:
  for relative,expected in FILES.items():
   path=D/relative
   if path.exists():need(identity(path)==expected,"existing complete fixed source");created=False
   else:
    url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+FIXED_REF+"/"+relative
    with urllib.request.urlopen(url,timeout=60) as response:
     need(response.status==200,"fixed immutable public source status");raw=response.read(expected["bytes"]+1)
    need(dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==expected,"whole fixed source bytes")
    path.parent.mkdir(parents=True,exist_ok=True);fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"wb") as f:f.write(raw)
    need(identity(path)==expected,"whole create-only source readback");created=True
   restored.append(dict(path=str(path),created=created,identity=expected))
  save(G/"source-restoration.json",dict(fixed_ref=FIXED_REF,files=restored))
  h=D/"tests/f64_binary_ad_v1"
  stages.append(stage("whole-source-inverses",[sys.executable,"-I","-S","-B",str(h/"check_reference_sources.py"),"--output",str(G/"whole-inverses")],180))
  stages.append(stage("reference-source-preflight",[sys.executable,"-I","-S","-B",str(h/"reference_preflight.py"),"--output",str(G/"source-preflight")],300))
  stages.append(stage("actual-original-P8-and-reference",[sys.executable,"-I","-S","-B",str(h/"reference_stage.py"),"--output",str(REFERENCE)],1500))
  for relative,expected in FILES.items():need(identity(D/relative)==expected,"all declared sources unchanged after actual capture")
  report=json.loads((REFERENCE/"report.json").read_bytes())
  need(report["status"]=="PASS_FRESH96_BINARY_REFERENCE_AND_COMPLETE_ORACLE_CUSTODY" and [report[k] for k in ("actual_cases","actual_events","actual_backwards","actual_errors")]==[96,294,270,12],"whole fixed actual reference population")
  result=dict(schema="heptatorch.f64-binary-ad.reference-attempt.v1",status="PASS_SOURCE_AND_COMPLETE_FRESH96_REFERENCE",stages=stages,
   reference_report=identity(REFERENCE/"report.json"),all_sources_unchanged=True,native_executed=False,
   numerical_native_qualification=False,scope_cases=dict(both_grad_same_shape=84,existing_single_grad_controls=8,future_broadcast_references=4),
   elapsed_seconds=time.monotonic()-started)
 except BaseException:
  result=dict(schema="heptatorch.f64-binary-ad.reference-attempt.v1",status="FAIL_REFERENCE_ATTEMPT_RETAINED",stages=stages,traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started)
  save(G/"report.json",result);raise
 save(G/"report.json",result);print(json.dumps(result),flush=True)
if __name__=="__main__":main()
