"""Recover the complete integral-query increment and independently check its recorded results."""
import argparse,hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def pin(p):
 assert not p.is_symlink()
 with p.open("rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;h=hashlib.sha256()
  for b in iter(lambda:f.read(65536),b""):h.update(b)
  t=os.fstat(f.fileno())
 a=[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
 assert a==[t.st_dev,t.st_ino,t.st_mode,t.st_nlink,t.st_size,t.st_mtime_ns,t.st_ctime_ns]
 return dict(bytes=s.st_size,sha256=h.hexdigest(),physical=a)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--package",type=Path,default=Path(__file__).resolve().parent);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 P=a.package.resolve();O=a.output.resolve();assert P!=O and P not in O.parents;O.mkdir(parents=True,exist_ok=False)
 inputs=sorted(x for x in P.rglob("*")if x.is_file())+[Path(sys.executable).resolve()];before={str(x):pin(x)for x in inputs};(O/"inputs-before.json").write_bytes(enc(before))
 stages=[("custody",[str(P/"recover.py"),"--package",str(P),"--output",str(O/"custody"),"--restore"]),("binary",[str(P/"verify_binary_records.py"),"--package",str(P),"--output",str(O/"binary")]),("products",[str(P/"verify_products.py"),"--root",str(O/"custody/restored"),"--binary-root",str(O/"binary/restored"),"--report",str(O/"products.json")])]
 records=[];start=time.monotonic()
 for name,args in stages:
  C=O/"control"/name;C.mkdir(parents=True);argv=[sys.executable,"-I","-S","-B",*args];(C/"request.json").write_bytes(enc(dict(argv=argv,timeout_seconds=180)))
  at=time.monotonic()
  with(C/"stdout.bin").open("xb")as out,(C/"stderr.bin").open("xb")as err:r=subprocess.run(argv,stdout=out,stderr=err,timeout=180)
  terminal=dict(name=name,exit_code=r.returncode,elapsed_seconds=time.monotonic()-at,stdout_eof=True,stderr_eof=True,stdout=pin(C/"stdout.bin"),stderr=pin(C/"stderr.bin"))
  (C/"terminal.json").write_bytes(enc(terminal));records.append(terminal)
  assert r.returncode==0 and terminal["stderr"]["bytes"]==0,(name,terminal)
 after={str(x):pin(x)for x in inputs};assert before==after;(O/"inputs-after.json").write_bytes(enc(after))
 products=json.loads((O/"products.json").read_bytes());assert products["status"]=="PASS"and products["native_sessions_replayed"]==511 and products["raw_frames_parsed"]==12851
 report=dict(status="PASS_COMPLETE_INTEGRAL_QUERY_PACKAGE",public_files=len(inputs)-1,original_files=4115,original_bytes=116701824,all_public_inputs_physically_unchanged=True,stages=records,native_sessions_replayed=511,raw_frames_parsed=12851,elapsed_seconds=time.monotonic()-start,source_sha256=products["source_sha256"],native_sha256=products["native_sha256"],native_executed=False,compiler_executed=False,torch_executed=False,default_promoted=False,source33_qualified=False,original35_qualified=False,full_rewrite_complete=False)
 (O/"report.json").write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
