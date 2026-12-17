import ast,hashlib,importlib.util,inspect,json,os,sys,traceback
from pathlib import Path
R=Path("/data/heptatorch-native-lowrank-half-clone2831-normal4-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"actual -I -S -B")
raw=sys.stdin.buffer.read();q=json.loads(raw);files=q["files"];need(pin(files["source-manifest.json"].encode())==q["manifest"],"whole source manifest");manifest=json.loads(files["source-manifest.json"]);need(set(files)==set(manifest["files"])|{"source-manifest.json"},"all source files")
for n,b in files.items():
 if n!="source-manifest.json":need(pin(b.encode())==manifest["files"][n],"whole source "+n)
 if n.endswith(".py"):ast.parse(b,filename=n)
R.mkdir(parents=True,exist_ok=False);S=R/"source";S.mkdir()
for n,b in files.items():
 need("/" not in n and n not in (".",".."),"source basename");(S/n).write_bytes(b.encode());(S/n).chmod(0o644)
(R/"request.json").write_bytes(raw)
spec=importlib.util.spec_from_file_location("halfclone4_original9586",S/"process.py");process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
need(pin((S/"process.py").read_bytes())["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","original supervisor")
profiles=json.loads(files["profiles.json"]);rows=[];error=None
try:
 for i,p in enumerate(profiles):
  out=R/p["name"];directory=R/(p["name"]+"-process");directory.mkdir()
  command=[sys.executable,"-I","-S","-B",str(S/"driver.py"),"--build",p["build"],"--source",p["source"],"--native",p["native"],"--functions",str(p["functions"]),"--output",str(out)]
  inspect.signature(process.execute).bind(command,directory,1200,cwd=R)
  receipt=process.execute(command,directory,1200,cwd=R)
  need(receipt["exit_code"] in (0,1) and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["stderr_bytes"] and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors"),"whole original normal native child")
  rb=(out/"report.json").read_bytes();result=json.loads(rb)
  need(result["cases"]==4 and result["source"]["sha256"]==p["source"] and result["native"]["sha256"]==p["native"],"exact actual source/image result")
  summary={k:result[k] for k in ("status","cases","failed","frames","owners")};rows.append(dict(profile=p,receipt=receipt,summary=summary,complete_report=pin(rb)));print(json.dumps(rows[-1],sort_keys=True),flush=True)
  if i==1:need(receipt["exit_code"]==0 and result["status"]=="PASS_NORMAL_HALF_CLONE4" and not result["failed"],"new real Half clone AD normal4 complete success")
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc());raise
finally:(R/"outcome.json").write_text(json.dumps(dict(status="PASS_NEW_NORMAL_HALF_CLONE4" if not error and len(rows)==2 else "FAIL_NEW_NORMAL_HALF_CLONE4",rows=rows,error=error),sort_keys=True,indent=2)+"\n")
