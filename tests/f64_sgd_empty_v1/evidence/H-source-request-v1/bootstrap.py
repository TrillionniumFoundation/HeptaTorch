#!/usr/bin/env python3
"""Create-only fixed48 empty-gradient SGD reference sources and full source preflight."""
import hashlib,json,os,stat,subprocess,sys,time,traceback,urllib.request
from pathlib import Path
D=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")
G=Path("/tmp/HeptaTorch-f64-sgd-empty48-reference-source-v1")
REFERENCE=Path("/tmp/HeptaTorch-f64-sgd-empty48-reference-v1")
FIXED_REF="17426dc069999bc9fe01fd3610d4bf0151505431"
FILES={
  "tests/f64_sgd_empty_v1/cases.json": {
    "bytes": 23785,
    "sha256": "e7c627bd46671294a9b30ce80501bb0261b500e11097a10ac4ee6aff534be850"
  },
  "tests/f64_sgd_empty_v1/cases.py": {
    "bytes": 1915,
    "sha256": "7de28ea97ab038a6a4905c8a17f5119bdb424631c382ad3cace1cd02d1c3b2c1"
  },
  "tests/f64_sgd_empty_v1/reference.py": {
    "bytes": 5392,
    "sha256": "fa8926a4d174a9f88a26abc4f80d28067ce6672f628db93b05c1da77e42ec8fa"
  },
  "tests/f64_sgd_empty_v1/collect_reference.py": {
    "bytes": 750,
    "sha256": "b0872fbe5415e0b3ec94d7ce129c03115717090f3ef4cb4f849754d7fce13ed8"
  },
  "tests/f64_sgd_empty_v1/inputs-lock.json": {
    "bytes": 2861,
    "sha256": "05cfb8a2ac4e583d5c256a850257e3e3f993a73b76e099f16be33441e709e578"
  },
  "tests/f64_sgd_empty_v1/reference_stage.py": {
    "bytes": 8138,
    "sha256": "ce3e1cf8c3bf216ca187af4e0597019f185bd89f12846ef7a28e44584a4b031c"
  },
  "tests/f64_sgd_empty_v1/reference-stage-origin.json": {
    "bytes": 1140,
    "sha256": "c0c6e47cea347d02641c96d164d1cf53b5224f0a6d82bb9cf4b559270290a226"
  },
  "tests/f64_sgd_empty_v1/reference_preflight.py": {
    "bytes": 3509,
    "sha256": "5e0ffa53dd2de8a06c98c8fda8f933a169827463b3f95466a719bab3141fdcff"
  },
  "tests/f64_sgd_empty_v1/reference-preflight-origin.json": {
    "bytes": 1419,
    "sha256": "0a8ac27e5ac792b2786a96c1a0cf9f421d46793b1ebda4a9c3fc16f55a24ec16"
  },
  "tests/f64_sgd_empty_v1/check_reference_sources.py": {
    "bytes": 1988,
    "sha256": "5a4fa214c183c6d0c2c2973d08d8fd49bfdae38eee5b3ba369cc071c254013a8"
  },
  "tests/f64_sgd_empty_v1/README.md": {
    "bytes": 978,
    "sha256": "6cb99bec8687096458cdf5efa3abf060c2123f2d325397c6def6c8dff4cce1ee"
  },
  "tests/f64_sgd_empty_v1/source-preparation-manifest.json": {
    "bytes": 2100,
    "sha256": "2b5158a00033bddf81b83413034eba38b9b34e39705ff7417d5fb176f9158440"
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
  h=D/"tests/f64_sgd_empty_v1"
  stages.append(stage("whole-source-inverses",[sys.executable,"-I","-S","-B",str(h/"check_reference_sources.py"),"--output",str(G/"whole-inverses")],180))
  stages.append(stage("reference-source-preflight",[sys.executable,"-I","-S","-B",str(h/"reference_preflight.py"),"--output",str(G/"source-preflight")],300))
  # Actual Torch/P8 admission is a separate unique job after this complete source-only preflight.
  for relative,expected in FILES.items():need(identity(D/relative)==expected,"all declared sources unchanged after actual capture")
  result=dict(schema="heptatorch.f64-sgd-empty.reference-source.v1",status="PASS_COMPLETE_EMPTY_SGD48_REFERENCE_SOURCE_ONLY",stages=stages,all_sources_unchanged=True,native_executed=False,Torch_executed=False,numerical_native_qualification=False,cases=48,events=144,non_trainable_cases=40,existing_requires_grad_controls=8,elapsed_seconds=time.monotonic()-started)
 except BaseException:
  result=dict(schema="heptatorch.f64-sgd-empty.reference-source.v1",status="FAIL_REFERENCE_ATTEMPT_RETAINED",stages=stages,traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started)
  save(G/"report.json",result);raise
 save(G/"report.json",result);print(json.dumps(result),flush=True)
if __name__=="__main__":main()
