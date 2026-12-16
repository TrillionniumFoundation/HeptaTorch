import hashlib,json,subprocess,sys,time
from pathlib import Path
B=Path("/data/heptatorch-26f138-recovery/native_gap")
C=Path("/data/heptatorch-26f138-recovery/native_gap/retained2478-candidate01");D=Path("/data/heptatorch-26f138-retained2478-original4984-v1")
probe=json.loads((D/"probe48-v1/report.json").read_bytes())
assert probe["status"]=="PASS2436_FIRST_AND_DEEPEST48_ACTUAL_PROBE" and len(probe["results"])==48
O=D/"native1692-supervision-v1";O.mkdir(exist_ok=False)
def identity(p):
 raw=Path(p).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
argv=[sys.executable,"-I","-S","-B",str(D/"source/tests/rankn_strided_chained_layout_v1/native.py"),
 "--runtime",str(C/"paired-v1/native-first/heptatorch"),"--build-report",str(C/"paired-v1/report.json"),
 "--reference",str(B/"chain-layout1692-referencefix-v2/actual-reference-v2/reference"),
 "--output",str(D/"native1692-v1")]
dump(O/"plan.json",dict(argv=argv,producer=identity(__file__),probe=identity(D/"probe48-v1/report.json"),
 frozen_original_cases=1692,population_or_predicates_changed=False))
start=time.monotonic()
with (O/"stdout.bin").open("xb") as out,(O/"stderr.bin").open("xb") as err:
 process=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=7200,check=False)
result=dict(argv=argv,exit_code=process.returncode,stdout_EOF=True,stderr_EOF=True,
 elapsed_seconds=time.monotonic()-start,stdout=identity(O/"stdout.bin"),stderr=identity(O/"stderr.bin"))
path=D/"native1692-v1/report.json"
if path.exists():
 report=json.loads(path.read_bytes())
 result.update(report=identity(path),status=report["status"],counts=report["counts"],
  frames=report["frames"],owner_observations=report["owner_observations"],rollback_frames=report["rollback_frames"])
dump(O/"process.json",result);print(json.dumps(result),flush=True)
assert process.returncode==0 and result["stderr"]["bytes"]==0,"full raw original failure streams preserved"
