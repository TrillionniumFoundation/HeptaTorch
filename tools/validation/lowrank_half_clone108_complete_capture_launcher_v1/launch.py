import ast,hashlib,importlib.util,inspect,json,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual -I -S -B")
q=json.load(sys.stdin);files=q["files"];manifest=json.loads(files["source-manifest.json"])
need(pin(files["source-manifest.json"].encode())==q["manifest"] and set(files)==set(manifest["files"])|{"source-manifest.json"},"whole source population")
for n,t in files.items():
 need("/" not in n and "\\" not in n and n not in (".",".."),"ordinary source basename")
 if n!="source-manifest.json":need(pin(t.encode())==manifest["files"][n],"whole source bytes")
 if n.endswith(".py"):ast.parse(t,filename=n);compile(t,n,"exec")
def inverse(proof,basis,derived):
 body=files[basis];need(pin(body.encode())==proof["basis"] and pin(files[derived].encode())==proof["derived"],"whole capture source identities")
 for e in proof["edits"]:
  need(body.count(e["before"])==e["count"],"forward source count");body=body.replace(e["before"],e["after"])
 need(body==files[derived],"whole forward capture")
 for e in reversed(proof["edits"]):
  need(body.count(e["after"])==e["count"],"inverse source count");body=body.replace(e["after"],e["before"])
 need(body==files[basis],"whole previous producer recovered")
inverse(json.loads(files["capture-inverse.json"]),"basis-combined2806-capture.py","capture.py")
for proof in json.loads(files["archive-reader-inverses.json"]):inverse(proof,"basis-combined2806-"+proof["file"],proof["file"])
need(set(q["authority"])==set(q["authority_pins"]),"whole authority population")
for n,t in q["authority"].items():
 need("/" not in n and "\\" not in n and n not in (".","..") and pin(t.encode())==q["authority_pins"][n],"complete original captured authority")
r=Path("/data/heptatorch-halfclone108-complete-capture-v1");r.mkdir(parents=True,exist_ok=False)
source=r/"source";source.mkdir();authority=r/"authority";authority.mkdir()
(r/"request.json").write_text(json.dumps(q,sort_keys=True,indent=2)+"\n")
for n,t in files.items():(source/n).write_bytes(t.encode());(source/n).chmod(0o644)
for n,t in q["authority"].items():(authority/n).write_bytes(t.encode());(authority/n).chmod(0o644)
spec=importlib.util.spec_from_file_location("halfclone108_capture_original9586",source/"process.py");process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
need(pin((source/"process.py").read_bytes())["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","complete original9586 supervisor")
command=[sys.executable,"-I","-S","-B",str(source/"capture.py"),"--source-manifest-sha256",q["manifest"]["sha256"],"--output",str(r/"capture")]
out=r/"capture-process";out.mkdir();inspect.signature(process.execute).bind(command,out,3600,cwd=r)
receipt=process.execute(command,out,3600,cwd=r)
result=dict(status="PASS_COMPLETE_HALFCLONE108_CAPTURE_CHILD" if receipt.get("exit_code")==0 else "FAIL_COMPLETE_HALFCLONE108_CAPTURE_CHILD",receipt=receipt)
for n in ("report.json","failure-report.json","prepared-map.json"):
 path=r/"capture"/n
 if path.is_file():result[n]=pin(path.read_bytes())
(r/"outcome.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n");print(json.dumps(result),flush=True)
need(receipt.get("exit_code")==0 and receipt.get("stdout_EOF") and receipt.get("stderr_EOF") and not receipt.get("stderr_bytes") and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors"),"complete archive child and original streams")
