import hashlib,json,os,sys
from pathlib import Path
R=Path("/workspace/library-files/heptatorch-execution-cp175/source/recovered9d0b")
report=(R/"REPORT.json").read_bytes()
assert len(report)==208776 and hashlib.sha256(report).hexdigest()=="976e577e64bb77e08809a8b0f4c206b9cab02e6131ab56dffe092e40bc283d54"
rows=json.loads(report)["all113_final_members"];entry=next(x for x in rows if x["path"]=="source82/tools/current_runtime/source/runtime.hepta")
p=R/"package"/entry["path"];assert not p.is_symlink()
def entity(s):return{k:getattr(s,"st_"+k) for k in ("dev","ino","size","mtime_ns","ctime_ns","mode","uid","gid","nlink")}
assert entity(p.stat())==entry["new_local_physical"]
offset=int(sys.argv[1]);length=int(sys.argv[2])
with p.open("rb") as f:
 assert entity(os.fstat(f.fileno()))==entry["new_local_physical"]
 f.seek(offset);raw=f.read(length)
 assert len(raw)==length and entity(os.fstat(f.fileno()))==entry["new_local_physical"]
assert entity(p.stat())==entry["new_local_physical"]
sys.stdout.buffer.write(raw)
