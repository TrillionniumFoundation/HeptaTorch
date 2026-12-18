"""Recover only the frozen 13-component source proof after executor storage loss."""
import base64,gzip,hashlib,json,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PUBLISHER=Path("/dev/shm/heptatorch-root-publisher-r149-v1")
ACTUAL=Path("/dev/shm/heptatorch-root-int64-lowrank-r150-v1/out/aggregate.hepta")
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path,expected):
 raw=path.read_bytes()
 assert path.resolve()==path and path.stat().st_nlink==1
 assert pin(raw)==expected,(str(path),pin(raw),expected)
 return raw
def exact(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():
  assert path.resolve()==path and path.stat().st_nlink==1 and path.read_bytes()==raw
 else:
  with path.open("xb") as stream:stream.write(raw)
 assert path.read_bytes()==raw
def save(name,value):
 exact(HERE/name,(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
def git(*args):
 return subprocess.check_output(["git","-c","core.hooksPath=/dev/null","-C",str(HERE),*args])
assert sys.flags.isolated and not sys.flags.optimize and __debug__
assert HERE.resolve()==HERE
frozen=git("rev-parse","HEAD").decode().strip()
tracked=[p.decode() for p in git("ls-files","-z").split(b"\0") if p]
before={}
for name in tracked:
 path=HERE/name;raw=path.read_bytes()
 assert path.resolve()==path and path.stat().st_nlink==1
 assert git("show",frozen+":"+name)==raw
 before[name]=pin(raw)
save("local-freeze-readback.json",{"commit":frozen,"complete_files":before,"whole_Git_readback":True})
package=json.loads(read(HERE/"original-package.json",{"bytes":316796,"sha256":"7c06dfb7dafe33be2202ab3ff5b1bf022e1a98fdc780ae4da7b003a4dd98292d"}))
config=json.loads(package["files"]["config.json"])
for name,text in package["files"].items():
 assert read(HERE/"candidate"/name,package["pins"][name])==text.encode()
index_raw=read(HERE/"source-index.json",config["external"]["source-index.json"])
index=json.loads(index_raw);parts=[]
for row in index["parts"]:
 name="part-"+str(row["ordinal"]).zfill(2)+".base64"
 raw=read(HERE/"parts"/name,config["external"][name])
 decoded=base64.b64decode(raw.strip(),validate=True)
 assert row["ordinal"]==len(parts) and pin(decoded)=={"bytes":row["bytes"],"sha256":row["sha256"]}
 parts.append(decoded);exact(PUBLISHER/name,raw)
packed=b"".join(parts)
assert pin(packed)==index["gzip"]
full=gzip.decompress(packed)
assert pin(full)==index["raw"]
assert pin(full[10930800:13595017])==config["canonical_source"]
exact(PUBLISHER/"source-index.json",index_raw)
source64=read(HERE/"actual-a38.hepta.gz.base64",{"bytes":2390101,"sha256":"a01520725cf9dc7a3a3e40480535cdfefe6cbb6cb4a94fbfdac5a3f089128340"})
actual=gzip.decompress(base64.b64decode(source64.strip(),validate=True))
assert pin(actual)==config["actual_source"];exact(ACTUAL,actual)
assert not any((HERE/"candidate"/name).exists() for name in ("report.json","summary.json","report.json.gz"))
started=time.time()
terminal={"schema":"heptatorch.original35.dispatch13.recovery-terminal.r151.v1",
 "recovery_identity":"dispatch13-recovery-v1","frozen_local_commit":frozen,
 "source":pin(actual),"source_only":True,"native_executed":False,"Torch_executed":False,
 "original33_qualified":False,"original35_qualified":False}
try:
 with (HERE/"stdout").open("xb") as out,(HERE/"stderr").open("xb") as err:
  process=subprocess.run(["/usr/bin/python3","-I","-S","-B",str(HERE/"candidate"/"run.py")],
   cwd="/",env={"PATH":"/usr/bin:/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"},
   stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=1800,check=False)
 terminal["exit_code"]=process.returncode
 for name,expected in before.items():assert pin((HERE/name).read_bytes())==expected
 terminal["all_complete_inputs_unchanged"]=True
 summary=json.loads((HERE/"candidate"/"summary.json").read_bytes())
 raw=(HERE/"candidate"/"report.json").read_bytes();packed=(HERE/"candidate"/"report.json.gz").read_bytes()
 assert pin(raw)==summary["report"] and pin(packed)==summary["gzip"]
 assert gzip.decompress(packed)==raw
 terminal["summary"]=summary
 exact(HERE/"report.json.gz.base64",base64.b64encode(packed)+b"\n")
 terminal["complete_compressed_proof_transport"]=pin((HERE/"report.json.gz.base64").read_bytes())
 terminal["status"]="PASS_SOURCE_ONLY" if process.returncode==0 and summary["passed"]==13 and summary["failed"]==0 else "FAIL_RETAINED"
except BaseException:
 terminal["status"]="FAIL_RECOVERY_RETAINED";terminal["traceback"]=traceback.format_exc()
finally:
 terminal["elapsed_seconds"]=time.time()-started
 for name in ("stdout","stderr"):
  if (HERE/name).exists():terminal[name]=pin((HERE/name).read_bytes())
 save("terminal.json",terminal);print(json.dumps(terminal,sort_keys=True),flush=True)
raise SystemExit(0 if terminal["status"]=="PASS_SOURCE_ONLY" else 1)
