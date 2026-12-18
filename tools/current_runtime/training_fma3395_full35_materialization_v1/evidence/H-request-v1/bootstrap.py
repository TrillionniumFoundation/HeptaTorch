import hashlib,json,os,pathlib,subprocess,sys,urllib.request
p=json.load(sys.stdin);root=pathlib.Path(p["source_root"]);out=pathlib.Path(p["output"])
assert root.is_absolute() and root.resolve()==root and not root.exists()
assert out.is_absolute() and out.resolve()==out and not out.exists()
os.umask(0o022);root.mkdir()
package=root/"repository"/p["package"];package.mkdir(parents=True)
for name,pin in sorted(p["files"].items()):
 q=pathlib.PurePosixPath(name);assert str(q)==name and not q.is_absolute() and ".." not in q.parts
 url="https://raw.githubusercontent.com/"+p["repository"]+"/"+p["commit"]+"/"+p["package"]+"/"+name
 with urllib.request.urlopen(url,timeout=120) as response:
  assert response.status==200
  raw=response.read(pin["bytes"]+1)
 assert len(raw)==pin["bytes"] and hashlib.sha256(raw).hexdigest()==pin["sha256"]
 assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==pin["git_blob"]
 dest=package/name;dest.parent.mkdir(parents=True,exist_ok=True)
 with dest.open("xb") as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 dest.chmod(0o644);assert dest.read_bytes()==raw
(root/"fixed-bootstrap.json").write_text(json.dumps(p,sort_keys=True,indent=2)+"\n")
command=[p["python"],"-I","-S","-B",str(package/"adapter.py"),"--source-check","--output",str(root/"source-preflight")]
result=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300)
(root/"source-preflight.stdout").write_bytes(result.stdout);(root/"source-preflight.stderr").write_bytes(result.stderr)
(root/"source-preflight.process.json").write_text(json.dumps(dict(argv=command,returncode=result.returncode,stdout_bytes=len(result.stdout),stdout_sha256=hashlib.sha256(result.stdout).hexdigest(),stderr_bytes=len(result.stderr),stderr_sha256=hashlib.sha256(result.stderr).hexdigest()),sort_keys=True,indent=2)+"\n")
assert result.returncode==0 and result.stderr==b"", "complete original source preflight"
sys.stdout.buffer.write(result.stdout);sys.stdout.flush()
os.execv(p["python"],[p["python"],"-I","-S","-B",str(package/"run.py"),"--output",str(out)])
