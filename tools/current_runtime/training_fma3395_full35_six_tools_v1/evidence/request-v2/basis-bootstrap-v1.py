import hashlib,json,os,pathlib,runpy,sys
p=json.load(sys.stdin);root=pathlib.Path(p["root"])
assert not root.exists() and root.resolve()==root
os.umask(0o022);root.mkdir()
for name,row in p["files"].items():
 assert pathlib.Path(name).name==name
 b=row["content"].encode();assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]
 q=root/name
 with q.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 q.chmod(0o644);assert q.read_bytes()==b
runpy.run_path(str(root/"driver.py"),run_name="__main__")
