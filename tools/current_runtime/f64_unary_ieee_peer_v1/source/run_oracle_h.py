"""One fresh finite reference process; preserve all inputs, output streams and original files."""
import base64,gzip,hashlib,json,os,signal,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PYTHON=Path("/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/bin/python3.12")
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def save(p,v):
 with Path(p).open("xb") as f:f.write(enc(v));f.flush();os.fsync(f.fileno())
def physical(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def pin(path):
 path=Path(path);h=hashlib.sha256();size=0
 with path.open("rb") as f:
  before=physical(os.fstat(f.fileno()))
  while b:=f.read(65536):h.update(b);size+=len(b)
  after=physical(os.fstat(f.fileno()))
 assert before==after and size==before[4]
 return dict(path=str(path),resolved_path=str(path.resolve()),bytes=size,sha256=h.hexdigest(),physical=before,
             mode=stat.S_IMODE(before[2]))
def main():
 before={str(p):pin(p) for p in [PYTHON,ROOT/"matrix.json",ROOT/"oracle.py",Path(__file__).resolve(),ROOT/"source-capture.json"]}
 assert (before[str(PYTHON)]["bytes"],before[str(PYTHON)]["sha256"])==(32185208,"56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574")
 assert before[str(ROOT/"matrix.json")]["sha256"]=="e8d7bb9f5a9b14757f2d740e519433d1e732b710b01ea366d0c1c1e0d9055086"
 save(ROOT/"inputs-before.json",before)
 control=ROOT/"torch-control-v1";control.mkdir()
 command=[str(PYTHON),"-I","-B",str(ROOT/"oracle.py"),"--matrix",str(ROOT/"matrix.json"),"--output",str(ROOT/"torch-v1")]
 save(control/"request.json",dict(argv=command,timeout_seconds=300,finite_oracle_lock="separate from strict original35"))
 start=time.monotonic();timed_out=False
 with (control/"stdout.bin").open("xb") as stdout,(control/"stderr.bin").open("xb") as stderr:
  child=subprocess.Popen(command,stdout=stdout,stderr=stderr,start_new_session=True)
  try:code=child.wait(timeout=300)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(child.pid,signal.SIGTERM)
   try:code=child.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
 terminal=dict(argv=command,pid=child.pid,exit_code=code,timed_out=timed_out,elapsed_seconds=time.monotonic()-start,
  stdout_eof=True,stderr_eof=True,stdout=pin(control/"stdout.bin"),stderr=pin(control/"stderr.bin"))
 save(control/"terminal.json",terminal)
 after={p:pin(p) for p in before};assert before==after;save(ROOT/"inputs-after.json",after)
 report=dict(schema="heptatorch.relu-sqrt.peer-eight.oracle-controller.v1",status="FAIL_ORACLE",
  process=terminal,all_inputs_physical_unchanged=True,native_executed=False,source33_qualified=False,
  complete_installed_distribution_qualification=False,default_promoted=False)
 oracle=ROOT/"torch-v1/report.json"
 if oracle.exists():
  result=json.loads(oracle.read_bytes())
  report.update(oracle_report=pin(oracle),oracle_status=result["status"],passed=result["passed"],total=result["total"])
  assert result["total"]==8
  if code==0 and not timed_out and result["status"]=="PASS":report["status"]="PASS_FINITE_TORCH_OBSERVATIONS"
 save(ROOT/"report.json",report)
 # Archive all original finite observation files. External interpreter/installation are pinned only, not bundled.
 files=[p for p in sorted(ROOT.rglob("*")) if p.is_file()]
 rows=[dict(relative=p.relative_to(ROOT).as_posix(),**pin(p)) for p in files]
 export=ROOT/"export-v1";export.mkdir()
 archive=export/"originals.tar.gz"
 with archive.open("xb") as output:
  with gzip.GzipFile(fileobj=output,mode="wb",mtime=0,filename="",compresslevel=6) as gz:
   with tarfile.open(fileobj=gz,mode="w|",format=tarfile.PAX_FORMAT) as tar:
    for row in rows:
     p=Path(row["path"]);info=tarfile.TarInfo(row["relative"]);info.size=row["bytes"];info.mode=row["mode"];info.mtime=0
     with p.open("rb") as f:tar.addfile(info,f)
  output.flush();os.fsync(output.fileno())
 found=set()
 with tarfile.open(archive,"r|gz") as tar:
  lookup={r["relative"]:r for r in rows}
  for m in tar:
   b=tar.extractfile(m).read();r=lookup[m.name]
   assert m.isfile() and m.mode==r["mode"] and len(b)==r["bytes"] and hashlib.sha256(b).hexdigest()==r["sha256"]
   assert b==Path(r["path"]).read_bytes() and pin(r["path"])=={k:v for k,v in r.items() if k!="relative"}
   found.add(m.name)
 assert found==set(lookup)
 save(export/"members.json",dict(files=rows,count=len(rows),logical_bytes=sum(r["bytes"] for r in rows),
  complete_whole_bytes_modes_and_original_physical_unchanged=True))
 parts=[]
 with archive.open("rb") as f:
  offset=0
  while b:=f.read(48000):
   name="part-"+str(len(parts)).zfill(5)+".b64";encoded=base64.b64encode(b)+b"\n";(export/name).write_bytes(encoded)
   parts.append(dict(file=name,offset=offset,bytes=len(encoded),sha256=hashlib.sha256(encoded).hexdigest(),
    decoded_bytes=len(b),decoded_sha256=hashlib.sha256(b).hexdigest()))
   offset+=len(b)
 manifest=dict(status=report["status"],archive=pin(archive),members=pin(export/"members.json"),
  parts=parts,member_count=len(rows),logical_bytes=sum(r["bytes"] for r in rows),report=pin(ROOT/"report.json"))
 save(export/"manifest.json",manifest)
 print(json.dumps(dict(status=report["status"],passed=report.get("passed"),total=report.get("total"),
  manifest=pin(export/"manifest.json"),report=pin(ROOT/"report.json")),sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_FINITE_TORCH_OBSERVATIONS" else 1
if __name__=="__main__":raise SystemExit(main())
