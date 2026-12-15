import ast,hashlib,json,os,stat,sys
from pathlib import Path
p=json.load(sys.stdin);root=Path("/home/qian-qi/heptatorch-1b03-public192-evidence-v1");out=root/"control-v2"
assert not out.exists();out.mkdir()
def ident(path):
 a=path.lstat();assert stat.S_ISREG(a.st_mode)
 raw=path.read_bytes();z=path.lstat()
 assert(a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_mode,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"mode":stat.S_IMODE(a.st_mode)}
for name,text in p["files"].items():
 (out/name).write_bytes(text.encode())
 if name.endswith(".py"):ast.parse(text,filename=str(out/name))
for name in ("verify_archive.py","qualification-launch.sdk.json","qualification-authority.sdk.json","qualification-complete-streams.sdk.json"):
 raw=(root/"control-v1"/name).read_bytes();(out/name).write_bytes(raw)
 assert(root/"control-v1"/name).read_bytes()==raw
original=(root/"control-v1/archive_public192_v1.py").read_text();inverse=p["files"]["archive_public192_v2.py"]
for e in reversed(json.loads(p["files"]["archive-driver-source-inverse.json"])["edits"]):
 assert inverse.count(e["after"])==e["count"];inverse=inverse.replace(e["after"],e["before"])
assert inverse==original and hashlib.sha256(original.encode()).hexdigest()=="14115e43089bcd007d0d07b6e706566fed347f1dd311109f7932b29c7e90d5c7"
authority=json.loads(p["files"]["previous-archive-authority.sdk.json"])
assert authority["state"]=="cancelled"and authority["exit_code"]==-15 and authority["cancelled"]is True and authority["output_complete"]is True
prior=[root/"control-v1",root/"archive-process-v1"]
for name in ("archive-v1","archive-report-v1.json","archive-readback-v1.json","complete-original-public192-source-build-reference-and-raw-v1.tar.xz"):
 q=root/name
 if q.exists():prior.append(q)
prior.extend(sorted(root.glob(".archive-v1-*")))
files={}
for q in prior:
 for f in sorted(q.rglob("*"))if q.is_dir()else[q]:
  if f.is_file():
   assert not f.is_symlink();files[str(f.relative_to(root))]=ident(f)
old={"roots":[str(q.relative_to(root))for q in prior],"files":files,"cancelled_job_id":authority["job_id"],"cancelled_exit_code":-15,"numeric_qualification_transferred":False}
(out/"previous-archive-inputs.json").write_text(json.dumps(old,sort_keys=True,indent=2)+"\n")
report={"status":"PREPARED_EQUIVALENT_INDEXED_ARCHIVE_V2_NOT_RUN","files":{q.name:ident(q)for q in sorted(out.iterdir())},"whole_original_driver_inverse_exact":True,"whole_original_packer_inverse_exact":True,"retained_old_archive_roots":old["roots"],"retained_old_files":len(files),"retained_old_bytes":sum(x["bytes"]for x in files.values()),"old_tar_present":any(q.name.startswith(".archive-v1-")or q.name=="archive-v1"for q in prior),"root_free_bytes":os.statvfs(root).f_bavail*os.statvfs(root).f_frsize}
(root/"archive-optimization-v2/source-stage.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
