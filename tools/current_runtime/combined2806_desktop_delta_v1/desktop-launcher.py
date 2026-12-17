"""New exact combined2806 desktop double cold; no numerical qualification inherited."""
import ast,hashlib,importlib.util,inspect,json,os,sys,traceback
from pathlib import Path
R=Path("/data/heptatorch-native-combined2806-retained160-candidate-v1")
PROJECT=Path("/data/heptatorch-root26f138-r33-native2743/new2743/project")
C=Path("/data/heptatorch-native2774-v12-retained160-candidate-v1/paired")
SOURCE="5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e"
ELF="94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac"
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
 need(p["status"]=="PASS_TYPED_MATMUL2806_PAIRED_COLD_BUILD_ONLY" and p["functions"]==2806 and p["source"]["sha256"]==SOURCE and p["source"]["bytes"]==9324076 and p["native_sha256"]==ELF and p["complete_products_identical"] and p["all_inputs_unchanged"] and p["complete_parent_inverse"] and p["paired_artifacts"]==169,"exact complete root2806 identity and cold predicates")
 for label in ("native-first","native-second"):
  b=p["builds"][label];need(b["units"]==54 and len(b["artifacts"])==169 and b["native_sha256"]==ELF and pin((R/"paired"/label/"heptatorch").read_bytes())["sha256"]==ELF,"whole independent new cold product identity")
 summary=dict(status="PASS_NEW_DESKTOP_EXACT2806_DOUBLE_COLD",source=SOURCE,native=ELF,functions=2806,units_per_cold=54,products_per_cold=169,report=pin(rb),numerical_native_executed=False,prior_runtime_qualification_transferred=False)
 print(json.dumps(summary,sort_keys=True),flush=True)
except BaseException as exc:error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc());raise
finally:(R/"outcome.json").write_text(json.dumps(dict(status=summary["status"] if summary else "FAIL_NEW_DESKTOP2806_DOUBLE_COLD",receipt=receipt,error=error,summary=summary),sort_keys=True,indent=2)+"\n")
