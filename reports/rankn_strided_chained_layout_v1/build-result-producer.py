import ast,hashlib,importlib.util,json,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/data/heptatorch-26f138-recovery/native_gap");D=B/"chain-layout2436-candidate02"
R=D/"source";G=R/"tools/current_runtime/rankn_strided_chained_layout_v1"
def identity(p):
 raw=Path(p).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
before={p.name:identity(p) for p in G.iterdir() if p.is_file()}
payload=json.loads((B/"chain-layout2436-final-files-v1.json").read_bytes())
for name,text in payload.items():
 path=G/name
 with path.open("x") as stream:stream.write(text)
 if path.suffix==".py":ast.parse(text)
spec=importlib.util.spec_from_file_location("complete2436_original_build_reader",G/"recheck.py")
reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
derived=reader.derive()
assert all(identity(G/name)==pin for name,pin in before.items())
manifest={p.name:identity(p) for p in G.iterdir() if p.is_file()}
dump(D/"frozen-source.json",dict(status="PASS_FROZEN2436_COMPLETE_SOURCE_PACKAGE",files=manifest,
 original_complete_reader_inverse=True,derived_reader=dict(bytes=len(derived),sha256=hashlib.sha256(derived).hexdigest())))
O=D/"build-supervision-v1";O.mkdir(exist_ok=False)
inputs=Path("/data/heptatorch-26f138-shared2350-v2/inputs")
argv=[sys.executable,"-I","-S","-B",str(G/"build.py"),
 "--parent",str(B/"chain2414-candidate04-metadata/paired-v1/native-first/runtime.hepta"),
 "--compiler",str(inputs/"stack-module-compiler"),"--linker-image16",str(inputs/"generator-session-linker-image16"),
 "--output",str(D/"paired-v1"),"--timeout","1800"]
dump(O/"plan.json",dict(argv=argv,source_package=identity(D/"frozen-source.json"),producer=identity(__file__)))
start=time.monotonic()
with (O/"stdout.bin").open("xb") as out,(O/"stderr.bin").open("xb") as err:
 p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=4000,check=False)
result=dict(argv=argv,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-start,
 stdout=identity(O/"stdout.bin"),stderr=identity(O/"stderr.bin"))
if (D/"paired-v1/report.json").exists():
 report=json.loads((D/"paired-v1/report.json").read_bytes())
 result.update(report=identity(D/"paired-v1/report.json"),status=report["status"],functions=report.get("functions"),
 source=report.get("source"),native_sha256=report.get("native_sha256"),paired_artifacts=report.get("paired_artifacts"))
dump(O/"process.json",result);print(json.dumps(result),flush=True)
assert p.returncode==0 and result["stderr"]["bytes"]==0,"actual paired build, original failure streams preserved"
source=report["source"]["sha256"];elf=report["native_sha256"]
argv=[sys.executable,"-I","-S","-B",str(G/"recheck.py"),"--build-report",str(D/"paired-v1/report.json"),
 "--source-sha256",source,"--native-sha256",elf,"--output",str(D/"complete-build-recheck-v1.json")]
start=time.monotonic()
p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1800,check=False)
(O/"reader.stdout.bin").write_bytes(p.stdout);(O/"reader.stderr.bin").write_bytes(p.stderr)
row=dict(argv=argv,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-start,
 stdout=identity(O/"reader.stdout.bin"),stderr=identity(O/"reader.stderr.bin"))
dump(O/"reader.process.json",row)
assert p.returncode==0 and not p.stderr,"entire new actual build reader"
proof=json.loads((D/"complete-build-recheck-v1.json").read_bytes())
assert all(identity(G/name)==pin for name,pin in manifest.items())
summary=dict(status="PASS_NATIVE2436_PAIRED_COLD_BUILD_AND_COMPLETE_RECHECK_ONLY",
 source=report["source"],native_sha256=elf,functions=2436,complete_recheck=identity(D/"complete-build-recheck-v1.json"),
 inputs=len(proof["inputs"]),reports=len(proof["reports"]),counts=proof["counts"],
 source_package=identity(D/"frozen-source.json"),numerical_qualification=False)
dump(D/"build-summary-v1.json",summary);print(json.dumps(summary),flush=True)
