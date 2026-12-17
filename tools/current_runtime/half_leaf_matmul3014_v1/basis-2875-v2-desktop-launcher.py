"""Exact Half/BFloat16 leaf-matmul candidate: real source admission and two fresh native cold builds."""
import ast,hashlib,importlib.util,inspect,json,os,re,sys,traceback
from pathlib import Path
R=Path("/data/heptatorch-native-lowrank-half-matmul2875-candidate-v2")
PROJECT=Path("/data/heptatorch-root26f138-r33-native2743/new2743/project")
C=Path("/data/heptatorch-native-lowrank-half-clone2833-candidate-v1/paired")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"actual -I -S -B")
raw=sys.stdin.buffer.read();q=json.loads(raw);need(set(q)=={"files","manifest"},"exact request")
files=q["files"];mraw=files["source-manifest.json"].encode();need(pin(mraw)==q["manifest"],"whole source manifest");m=json.loads(mraw)
need(set(files)==set(m["files"])|{"source-manifest.json"},"complete frozen source population")
need(sys.orig_argv[-1]==files["desktop-launcher.py"],"this complete actual launcher source")
for n,row in m["files"].items():
 need(n and not n.startswith("/") and ".." not in Path(n).parts and pin(files[n].encode())==row,"complete source "+n)
 if n.endswith(".py"):ast.parse(files[n],filename=n);compile(files[n],n,"exec")
proof=json.loads(files["composer-inverse.json"]);body=files["basis-f64-compose.py"]
need(pin(body.encode())==proof["basis"] and pin(files["compose.py"].encode())==proof["derived"],"whole actual basis and derived composer")
for edit in proof["edits"]:
 need(body.count(edit["before"])==edit["count"],"composer forward count");body=body.replace(edit["before"],edit["after"])
need(body==files["compose.py"],"complete composer forward")
for edit in reversed(proof["edits"]):
 need(body.count(edit["after"])==edit["count"],"composer reverse count");body=body.replace(edit["after"],edit["before"])
need(body==files["basis-f64-compose.py"],"complete original composer recovered")
need(pin(files["process.py"].encode())["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","exact original9586 supervisor")
R.mkdir(parents=True,exist_ok=False);S=R/"source";S.mkdir()
for n,t in sorted(files.items()):
 p=S/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.encode());p.chmod(0o644)
 with p.open("rb") as f:os.fsync(f.fileno())
 need(pin(p.read_bytes())==pin(t.encode()),"complete materialized source")
(R/"request.json").write_bytes(raw)
spec=importlib.util.spec_from_file_location("whole_original_halfmatmul2875_process",S/"process.py");process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
command=[sys.executable,"-I","-S","-B",str(S/"build.py"),"--project",str(PROJECT),"--parent",str(C/"composed/aggregate.hepta"),"--compiler",str(C/"native-first/toolchain/stack-module-compiler"),"--linker-image16",str(C/"native-first/toolchain/stack-linker-session"),"--output",str(R/"paired")]
out=R/"build-process";out.mkdir();inspect.signature(process.execute).bind(command,out,1800,cwd=R)
receipt=None;error=None;summary=None
try:
 receipt=process.execute(command,out,1800,cwd=R)
 need(receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["stderr_bytes"] and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors"),"complete actual new paired terminal")
 rb=(R/"paired/report.json").read_bytes();p=json.loads(rb)
 need(p["status"]=="PASS_LOWRANK_HALF_MATMUL2875_PAIRED_COLD_BUILD_ONLY" and p["functions"]==2875 and p["complete_products_identical"] and p["all_inputs_unchanged"] and p["complete_parent_inverse"] and p["paired_artifacts"]==7+3*p["builds"]["native-first"]["units"],"all exact complete source and independent cold predicates")
 ab=(R/"paired/composed/source-admission.json").read_bytes();ad=json.loads(ab)
 need(ad["parent"]==dict(bytes=9396091,sha256="ca86627659a2c36802e6a163635e74c3cf6ddcbaeeb4057262376588c161a820") and ad["source"]==p["source"] and ad["functions"]==2875 and ad["all_unchanged_original_bodies_checked"] and ad["readonly_admission_closures"],"new complete HIA inverse and readonly admission")
 source=pin((R/"paired/composed/aggregate.hepta").read_bytes());need({k:source[k] for k in ("bytes","sha256")}==p["source"],"whole actual composed HIA")
 previous=Path("/data/heptatorch-native-lowrank-half-matmul2875-candidate-v1/paired/composed/aggregate.hepta").read_bytes()
 need(pin(previous)["sha256"]=="8075db4272be71d6b19b00b35deeb9753b65a78b4a38f4645535a2abe2a91816" and len(previous)==9539564,"whole prior actual allocator HIA")
 successor=(R/"paired/composed/aggregate.hepta").read_bytes()
 functions=lambda raw:{m[1]:m[0] for m in re.finditer(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",raw,re.M)}
 pf,sf=functions(previous),functions(successor)
 need(len(pf)==len(sf)==2875 and set(pf)==set(sf),"complete previous and new HIA census")
 changed=[name.decode() for name in pf if pf[name]!=sf[name]]
 need(changed==["halfmmad2833_direct_side"],"only original vector-matrix primitive-selection HIA body changed")
 elf=p["native_sha256"]
 for label in ("native-first","native-second"):
  b=p["builds"][label];need(b["units"]==p["builds"]["native-first"]["units"] and len(b["artifacts"])==p["paired_artifacts"] and b["native_sha256"]==elf and pin((R/"paired"/label/"heptatorch").read_bytes())["sha256"]==elf,"whole independent new cold products")
  need(pin((R/"paired"/label/"runtime.hepta").read_bytes())==source,"complete same actual HIA source")
 summary=dict(status="PASS_NEW_LOWRANK_HALF_MATMUL2875_DOUBLE_COLD",source=source,native=elf,functions=2875,units_per_cold=p["builds"]["native-first"]["units"],products_per_cold=p["paired_artifacts"],report=pin(rb),source_admission=pin(ab),numerical_native_executed=False,prior_runtime_qualification_transferred=False)
 print(json.dumps(summary,sort_keys=True),flush=True)
except BaseException as exc:error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc());raise
finally:(R/"outcome.json").write_text(json.dumps(dict(status=summary["status"] if summary else "FAIL_NEW_LOWRANK_HALF_MATMUL2875_DOUBLE_COLD",receipt=receipt,error=error,summary=summary),sort_keys=True,indent=2)+"\n")
