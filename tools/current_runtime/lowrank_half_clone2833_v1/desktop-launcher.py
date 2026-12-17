"""New exact combined2806 desktop double cold; no numerical qualification inherited."""
import ast,hashlib,importlib.util,inspect,json,os,sys,traceback
from pathlib import Path
R=Path("/data/heptatorch-native-lowrank-half-clone2833-candidate-v1")
PROJECT=Path("/data/heptatorch-root26f138-r33-native2743/new2743/project")
C=Path("/data/heptatorch-native-lowrank-half-clone2832-candidate-v1/paired")
SOURCE="ca86627659a2c36802e6a163635e74c3cf6ddcbaeeb4057262376588c161a820"
ELF=None
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"actual -I -S -B")
raw=sys.stdin.buffer.read();q=json.loads(raw);need(set(q)=={"files","manifest"},"exact request")
files=q["files"];mraw=files["source-manifest.json"].encode();need(pin(mraw)==q["manifest"],"whole source manifest");m=json.loads(mraw)
need(set(files)==set(m["files"])|{"source-manifest.json"},"complete frozen source population")
for n,row in m["files"].items():
 need(n and not n.startswith("/") and ".." not in Path(n).parts and pin(files[n].encode())==row,"complete source "+n)
 if n.endswith(".py"):ast.parse(files[n],filename=n)
need(pin(files["process.py"].encode())["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","exact original9586 supervisor")
R.mkdir(parents=True,exist_ok=False);S=R/"source";S.mkdir()
for n,t in sorted(files.items()):
 p=S/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.encode());p.chmod(0o644)
 with p.open("rb") as f:os.fsync(f.fileno())
 need(pin(p.read_bytes())==pin(t.encode()),"complete materialized source")
(R/"request.json").write_bytes(raw)
spec=importlib.util.spec_from_file_location("whole_original_combined2806_process",S/"process.py");process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
command=[sys.executable,"-I","-S","-B",str(S/"build.py"),"--project",str(PROJECT),"--parent",str(C/"composed/aggregate.hepta"),"--compiler",str(C/"native-first/toolchain/stack-module-compiler"),"--linker-image16",str(C/"native-first/toolchain/stack-linker-session"),"--output",str(R/"paired")]
out=R/"build-process";out.mkdir();inspect.signature(process.execute).bind(command,out,1800,cwd=R)
receipt=None;error=None;summary=None
try:
 receipt=process.execute(command,out,1800,cwd=R)
 need(receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["stderr_bytes"] and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors"),"complete actual new paired terminal")
 rb=(R/"paired/report.json").read_bytes();p=json.loads(rb)
 need(p["status"]=="PASS_LOWRANK_HALF_CLONE2833_PAIRED_COLD_BUILD_ONLY" and p["functions"]==2833 and p["source"]["sha256"]==SOURCE and p["source"]["bytes"]==9396091 and p["complete_products_identical"] and p["all_inputs_unchanged"] and p["complete_parent_inverse"] and p["paired_artifacts"]==7+3*p["builds"]["native-first"]["units"],"exact complete parent2832 successor identity and cold predicates")
 ELF=p["native_sha256"]
 for label in ("native-first","native-second"):
  b=p["builds"][label];need(b["units"]==p["builds"]["native-first"]["units"] and len(b["artifacts"])==p["paired_artifacts"] and b["native_sha256"]==ELF and pin((R/"paired"/label/"heptatorch").read_bytes())["sha256"]==ELF,"whole independent new cold product identity")
 summary=dict(status="PASS_NEW_LOWRANK_HALF_CLONE2833_DOUBLE_COLD",source=SOURCE,native=ELF,functions=2833,units_per_cold=p["builds"]["native-first"]["units"],products_per_cold=p["paired_artifacts"],report=pin(rb),numerical_native_executed=False,prior_runtime_qualification_transferred=False)
 print(json.dumps(summary,sort_keys=True),flush=True)
except BaseException as exc:error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc());raise
finally:(R/"outcome.json").write_text(json.dumps(dict(status=summary["status"] if summary else "FAIL_NEW_LOWRANK_HALF_CLONE2833_DOUBLE_COLD",receipt=receipt,error=error,summary=summary),sort_keys=True,indent=2)+"\n")
