import ast,hashlib,importlib.util,inspect,json,stat,sys,traceback
from pathlib import Path
R=Path("/data/heptatorch-native-lowrank-half-leaf2780-normal16-v1")
BASIS=Path("/data/heptatorch-root-typed-matmul94-v1/source")
BUILD=Path("/data/heptatorch-native-lowrank-half-leaf2780-candidate-v3/paired/native-first")
PROCESS=Path("/data/heptatorch-native-lowrank-half-leaf2780-candidate-v3/source/process.py")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def physical(p):
 st=p.lstat();need(stat.S_ISREG(st.st_mode) and not p.is_symlink() and st.st_nlink==1,"complete ordinary singlelink input")
 b=p.read_bytes();after=p.lstat();need((st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)==(after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),"stable source through EOF");return b,stat.S_IMODE(st.st_mode)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"actual -I -S -B")
raw=sys.stdin.buffer.read();request=json.loads(raw);driver=request["driver"]
need(pin(driver.encode())==request["driver_pin"],"complete immutable driver");ast.parse(driver)
paths=sorted(BASIS.iterdir());need(len(paths)==11 and all(p.is_file() and not p.is_symlink() for p in paths),"whole original eleven-source population")
originals={}
for path in paths:
 b,mode=physical(path);originals[path.name]=dict(raw=b,mode=mode,pin=pin(b))
for name,expected in request["basis_pins"].items():
 need(all(originals[name]["pin"][k]==v for k,v in expected.items()),"whole original checked basis "+name)
process_raw,process_mode=physical(PROCESS);need(pin(process_raw)["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","whole original9586")
R.mkdir(parents=True,exist_ok=False);source=R/"source";source.mkdir();basis=R/"basis";basis.mkdir()
(source/"run.py").write_bytes(driver.encode());(source/"process.py").write_bytes(process_raw);(R/"request.json").write_bytes(raw)
for name,row in originals.items():
 (basis/name).write_bytes(row["raw"]);(basis/name).chmod(row["mode"]);need(pin((basis/name).read_bytes())==row["pin"],"every copied original byte and mode")
(R/"basis-copy-proof.json").write_text(json.dumps(dict(files={n:dict(path=str(BASIS/n),physical_copy=str(basis/n),mode=r["mode"],**r["pin"]) for n,r in originals.items()},whole_original_bytes_preserved=True),sort_keys=True,indent=2)+"\n")
sp=importlib.util.spec_from_file_location("normal16_original_supervisor",source/"process.py");process=importlib.util.module_from_spec(sp);sp.loader.exec_module(process)
directory=R/"native-process";directory.mkdir();command=[sys.executable,"-I","-S","-B",str(source/"run.py"),"--basis",str(basis),"--build",str(BUILD),"--output",str(R/"native16")]
inspect.signature(process.execute).bind(command,directory,1800,cwd=R)
receipt=None;error=None
try:
 receipt=process.execute(command,directory,1800,cwd=R)
 need(receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["stderr_bytes"] and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors"),"complete successful normal16 supervisor")
 report=json.loads((R/"native16/report.json").read_bytes());need(report["status"]=="PASS_ALL16_NORMAL_FACTORY_FLAGS_AND_RELEASE","all sixteen normal calls")
 print(json.dumps(dict(status=report["status"],cases=16,frames=report["frames"],owners=report["complete_owner_endpoints"],report=pin((R/"native16/report.json").read_bytes())),sort_keys=True),flush=True)
except BaseException as exc:error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc());raise
finally:
 for name,row in originals.items():need(pin((BASIS/name).read_bytes())==row["pin"],"complete actual original basis unchanged")
 (R/"outcome.json").write_text(json.dumps(dict(status="PASS" if receipt and receipt["exit_code"]==0 and not error else "FAIL",receipt=receipt,error=error),sort_keys=True,indent=2)+"\n")
