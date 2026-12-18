import hashlib,json,os,pathlib,runpy,sys
p=json.load(sys.stdin);b=p["source"].encode();assert len(b)==p["bytes"] and hashlib.sha256(b).hexdigest()==p["sha256"]
f=pathlib.Path(p["path"]);assert f.is_absolute() and f.parent==pathlib.Path("/tmp") and not f.is_symlink()
if f.exists():assert f.read_bytes()==b and (f.stat().st_mode&0o777)==0o644
else:
 with f.open("xb")as stream:stream.write(b);stream.flush();os.fsync(stream.fileno())
 f.chmod(0o644)
assert f.read_bytes()==b
runpy.run_path(str(f),run_name="__main__")
