"""New source-only execution after RAM reset; no old raw qualification reused."""
import base64,gzip,hashlib,json,os,shutil,subprocess,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb") as f:f.write(b)
def need(v,m):
 if not v:raise ValueError(m)
def identity(p):
 s=p.stat();return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
specs={
"source.py":"8aa0c636cbb407ed485aa74ff13d114250f580be",
"source_relations.py":"07eec215e1657663b5b88754fa7a79b185de3bf6",
"fixture_routes.py":"3545456c7bb6d6facfdcad0896f2c8afe61c8139",
"fixture_controls.py":"dc61dcbb5fbc126dabe2c4017014c4384542a7e1",
"dispatch_domain.py":"2462af836fcd781a575c4a15a3ad2af517c15987",
"basis-call-checker.py":"19821c523e9ccdc9598cf0bbddfd6b862fbb7c43",
"basis-dense-parser.py":"5ba3bcf4e35a9aa2a2613dec4ebaa0f0ff0a0f0ff"}
# The dense parser identity below is the exact published original; no generated substitute.
specs["basis-dense-parser.py"]="5ba3bcf4e35a9aa2a2613dec4ebaa0f0ff0a59d0"
specs.update({"basis-source-checker.py":"e9df6ff3ea4a94f1cdb9f5e5b68d72e64a8d2e56","basis-ssa-slot-checker.py":"fdd8acf28fee1fcdbda103a949219073e50695b4"})
for n,h in specs.items():need(git((ROOT/"producer"/n).read_bytes())==h,"exact producer "+n)
pairs=[
("tests/numeric_predicates/native.py","numeric-native.py","04a8c9568b25edab6805ce768092dbd7bcd88f69"),
("tests/combined2806_matmul94_v1/probe.py","matmul-probe.py","ebe7c6106d941c659b681c3a0febccb5ed8a3f2f"),
("tests/common2699_f64_factory_successor_v1/cases.py","factory-cases.py","ba0e74e2a26f2ca250d9bb919cc52037d13919bf"),
("tests/common2699_f64_factory_successor_v1/engine.py","factory-engine.py","ddc138c78d13adb08e8694470c8c596c0448a281")]
flat=ROOT/"fixture-basis-flat";flat.mkdir()
for rel,n,h in pairs:
 p=ROOT/"fixture-basis"/rel;b=p.read_bytes();need(git(b)==h,"whole original fixture")
 with (flat/n).open("xb") as f:f.write(b)
 (flat/n).chmod(0o644)
need(pin((ROOT/"parent.hepta").read_bytes())==dict(bytes=11523263,sha256="e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"),"whole e891 parent")
inputs=sorted([ROOT/"parent.hepta",Path(__file__).resolve()]+list((ROOT/"producer").glob("*.py"))+list((ROOT/"fixture-basis").rglob("*.py"))+list(flat.glob("*.py")))
before={str(p):dict(pin(p.read_bytes()),identity=identity(p)) for p in inputs}
save(ROOT/"execution-v3"/"inputs-before.json",before)
P=ROOT/"producer";py=[sys.executable,"-I","-S","-B"]
stages=[
("source",py+[str(P/"source.py"),"--parent",str(ROOT/"parent.hepta"),"--output",str(ROOT/"source-v3")]),
("fixtures",py+[str(P/"fixture_routes.py"),"--basis",str(flat),"--output",str(ROOT/"fixtures-v3")]),
("relations",py+[str(P/"source_relations.py"),"--producer",str(P/"source.py"),"--parent",str(ROOT/"parent.hepta"),"--candidate",str(ROOT/"source-v3/aggregate.hepta"),"--output",str(ROOT/"relations-v3")]),
("fixture-controls",py+[str(P/"fixture_controls.py"),"--producer",str(P/"fixture_routes.py"),"--basis",str(flat),"--derived",str(ROOT/"fixtures-v3"),"--output",str(ROOT/"fixture-controls-v3")]),
("dispatch-domain",py+[str(P/"dispatch_domain.py"),"--producer",str(P/"source.py"),"--relations",str(P/"source_relations.py"),"--parent",str(ROOT/"parent.hepta"),"--output",str(ROOT/"dispatch-domain-v3")])]
receipts=[];failure=None
try:
 for name,argv in stages:
  rd=ROOT/"execution-v3"/name;rd.mkdir()
  save(rd/"request.json",dict(argv=argv,timeout_seconds=120,source_only=True))
  start=time.monotonic();p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=ROOT)
  raw=Path("/proc/"+str(p.pid)+"/stat").read_text();ticks=int(raw[raw.rindex(")")+2:].split()[19])
  timed=False
  try:out,err=p.communicate(timeout=120)
  except subprocess.TimeoutExpired:
   timed=True;p.kill();out,err=p.communicate()
  (rd/"stdout").write_bytes(out);(rd/"stderr").write_bytes(err)
  receipt=dict(name=name,pid=p.pid,start_ticks=ticks,exit_code=p.returncode,timed_out=timed,
    elapsed_seconds=time.monotonic()-start,stdout=pin(out),stderr=pin(err),stdout_eof=True,stderr_eof=True,
    argv=argv,native_or_Torch_executed=False)
  save(rd/"receipt.json",receipt);receipts.append(receipt)
  print(out.decode(),end="",flush=True)
  if err:print(err.decode(),end="",file=sys.stderr,flush=True)
  need(not timed and p.returncode==0 and not err,"source stage "+name)
except BaseException as exc:
 failure=dict(type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
after={str(p):dict(pin(p.read_bytes()),identity=identity(p)) for p in inputs}
save(ROOT/"execution-v3"/"inputs-after.json",after)
need(before==after,"whole inputs and physical identities unchanged")
save(ROOT/"execution-v3"/"report.json",dict(status="PASS_ALL_FIVE_SOURCE_ONLY_STAGES" if failure is None else "FAIL_SOURCE_ONLY",
  receipts=receipts,failure=failure,source_only=True,native_or_Torch_executed=False,
  prior_v2_raw_reports_lost_after_RAM_reset=True,prior_v2_qualification_reused=False))
if failure is not None:raise RuntimeError(failure["error"])
