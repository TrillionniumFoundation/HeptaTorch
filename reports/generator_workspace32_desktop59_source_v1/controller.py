import hashlib,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
path=Path("/home/agent/heptatorch-generator131-r3-v6/desktop59-source-v1")/"basis-process.py";raw=path.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
m=types.ModuleType("original_controller");m.__file__=str(path)
exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
directory=HERE/"actual-source";directory.mkdir()
argv=[sys.executable,"-I","-S","-B",str(HERE/"source-check.py")]
(directory/"request.json").write_text(json.dumps(dict(argv=argv,cwd=str(HERE),timeout_seconds=120),sort_keys=True,indent=2)+"\n")
receipt=m.execute(argv,directory,120,cwd=HERE,mirror_stderr=False)
print(json.dumps(receipt,sort_keys=True),flush=True)
raise SystemExit(receipt["exit_code"])
