import ast,hashlib,json,os,pathlib,runpy,shutil,sys
p=json.load(sys.stdin);root=pathlib.Path(p["root"]);repo=root/"repository"
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
assert sys.version_info[:2]==(3,12)
mem=[x.split() for x in pathlib.Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")]
assert len(mem)==1 and mem[0][2]=="kB"
resources=dict(mem_available_bytes=int(mem[0][1])*1024,disk_free_bytes=shutil.disk_usage("/tmp").free)
assert resources["mem_available_bytes"]>=3<<30 and resources["disk_free_bytes"]>=2<<30,"original complete source startup reserves"
py=pathlib.Path(sys.executable).read_bytes()
assert len(py)==8020928 and hashlib.sha256(py).hexdigest()=="e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f"
os.umask(0o022);root.mkdir(parents=True,exist_ok=False);repo.mkdir()
for row in p["files"]:
 rel=pathlib.PurePosixPath(row["path"]);assert not rel.is_absolute() and ".." not in rel.parts
 raw=row["content"].encode();assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"]
 dst=repo/str(rel);dst.parent.mkdir(parents=True,exist_ok=True)
 with dst.open("xb") as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 dst.chmod(0o644);assert dst.read_bytes()==raw
 if dst.suffix==".py":compile(raw,str(dst),"exec",dont_inherit=True,optimize=0)
with (root/"startup-resource.json").open("x") as stream:stream.write(json.dumps(resources,sort_keys=True,indent=2)+"\n")
with (root/"complete-input-manifest.json").open("x") as stream:stream.write(json.dumps([{k:v for k,v in row.items() if k!="content"} for row in p["files"]],sort_keys=True,indent=2)+"\n")
script=repo/p["script"]
sys.argv=[str(script),"--parent",p["parent"],"--parent-proof",p["parent_proof"],"--output",str(root/"source")]
runpy.run_path(str(script),run_name="__main__")
