"""Materialize and locally commit complete existing archive-readback inputs."""
import base64,hashlib,json,shutil,subprocess
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-audit-source33-3398-h-v2")
OUT=ROOT/"readback-inputs"
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def run(args):
 result=subprocess.run(args,cwd=OUT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
 if result.returncode:raise RuntimeError((args,result.returncode,result.stdout.decode(),result.stderr.decode()))
 return result.stdout
def main():
 OUT.mkdir(mode=0o700)
 for name in ("archive-groups","archive-read-records"):
  shutil.copytree(ROOT/name,OUT/name)
 for source,target in (("actual/archive-index.json","archive-index.json"),("actual/H-complete-terminal-readback.json","H-complete-terminal-readback.json"),("actual/archive-complete-terminal.json","archive-complete-terminal.json"),("actual/execution-report.json","original-execution-report.json"),("archive-complete-results-v2.py","archive-controller.py"),("archive-spec-v2.json","archive-spec.json"),("archive-H-request-v2.json","archive-H-request.json"),("verify_archive.py","verify_archive.py")):
  shutil.copyfile(ROOT/source,OUT/target)
 assert len(list((OUT/"archive-groups").glob("*.json")))==29
 assert len(list((OUT/"archive-read-records").glob("*.json")))==33
 (OUT/"parts").mkdir()
 for g in range(29):
  meta=json.loads((OUT/"archive-groups"/("group-%03d.json"%g)).read_bytes());texts=[]
  for name in meta.get("h_read_records",[meta.get("h_read_record")]):
   raw=json.loads((OUT/name).read_bytes());assert raw.get("isError") is not True
   texts.extend(f["text"] for f in json.loads(raw["content"][0]["text"])["files"])
  data="".join(texts).encode()
  assert pin(data)==meta["base64"]
  assert hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==meta["git_blob_sha"]
  (OUT/meta["path"]).write_bytes(data)
 files={p.relative_to(OUT).as_posix():pin(p.read_bytes()) for p in sorted(OUT.rglob("*")) if p.is_file()}
 assert len(files)==99
 freeze=enc(dict(schema="heptatorch.original33-8773-archive-readback-inputs.r153.v2",files=files,original_source_job="1a2897304c5-774e-585e",archive_job="1a28985b8ee-774e-5918",original_source_exit_code=1,archive_exit_code=0,original_proofs_reexecuted=False,native_executed=False,Torch_executed=False))
 (OUT/"input-freeze.json").write_bytes(freeze)
 command=["python3","-I","-S","-B",str(OUT/"verify_archive.py"),"--inputs",str(OUT),"--freeze-sha256",pin(freeze)["sha256"],"--output",str(ROOT/"full-readback-v1")]
 request=enc(dict(schema="heptatorch.original33-8773-frozen-offline-readback-request.r153.v2",command=command,cwd=str(OUT),input_freeze=pin(freeze),input_files=len(files),original_proofs_reexecuted=False,native_executed=False,Torch_executed=False))
 (OUT/"readback-request.json").write_bytes(request)
 run(["git","init","-q","-b","main"]);run(["git","add","--all"])
 run(["git","-c","user.name=HeptaTorch source evidence","-c","user.email=source-evidence@localhost","commit","--quiet","--message","Freeze complete original33 archive transport and independent verifier before readback"])
 commit=run(["git","rev-parse","HEAD"]).decode().strip()
 tracked=run(["git","ls-tree","-r","--name-only","HEAD"]).decode().splitlines();assert len(tracked)==101
 allfiles={}
 for name in tracked:
  raw=(OUT/name).read_bytes();assert run(["git","show","HEAD:"+name])==raw
  allfiles[name]=pin(raw)
 assert run(["git","status","--porcelain"])==b""
 bundle=ROOT/"readback-inputs.bundle";run(["git","bundle","create",str(bundle),"main"]);verification=run(["git","bundle","verify",str(bundle)]).decode()
 report=dict(status="PASS_COMPLETE_LOCAL_GIT_INPUT_FREEZE_AND_WHOLE_BLOB_READBACK",commit=commit,files=allfiles,file_count=len(allfiles),input_freeze=pin(freeze),request=pin(request),bundle=pin(bundle.read_bytes()),bundle_verification=verification,readback_executed=False,original_proofs_reexecuted=False,native_executed=False,Torch_executed=False)
 (ROOT/"readback-local-freeze.json").write_bytes(enc(report))
 print(json.dumps({k:report[k] for k in ("status","commit","file_count","input_freeze","request","bundle")},sort_keys=True),flush=True)
if __name__=="__main__":main()
