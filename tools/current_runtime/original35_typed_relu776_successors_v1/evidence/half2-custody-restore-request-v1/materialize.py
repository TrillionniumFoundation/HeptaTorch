import ast,hashlib,json,os,runpy,sys
from pathlib import Path
R=Path("/var/tmp/HeptaTorch-typedrelu776-half2-custody-restored-H-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:3]==(3,12,16),"original isolated interpreter")
os.umask(0o022)
raw=sys.stdin.buffer.read(114724)
need(pin(raw)==dict(bytes=114723,sha256="205da8b11682d9731b444e28a54540022f232e6c6eebec4a9dd455d75e96c020"),"whole closed source transport")
files=json.loads(raw);lockraw=files["source-lock.json"].encode();lock=json.loads(lockraw)
need(pin(lockraw)==dict(bytes=1810,sha256="7905ff525e714c8692939978bb5a4befcc6daf31f3ddd21483ee08cda41be041")and set(files)=={r["path"]for r in lock["files"]}|{"source-lock.json"}and len(files)==11,"exact11 source package")
R.mkdir(parents=True,exist_ok=False);P=R/"package";P.mkdir()
pins={r["path"]:r for r in lock["files"]}
for name,source in files.items():
 p=Path(name);need(not p.is_absolute()and".."not in p.parts,"safe exact source member")
 b=source.encode()
 if name!="source-lock.json":
  q=pins[name];need(pin(b)=={k:q[k]for k in("bytes","sha256")}and q["mode"]==0o644,"complete source bytes/mode")
 if p.suffix==".py":ast.parse(b,filename=name)
 f=P/p;f.parent.mkdir(parents=True,exist_ok=True)
 with f.open("xb")as out:out.write(b)
 f.chmod(0o644);need(f.read_bytes()==b,"complete actual installed source")
sys.argv=[str(P/"restore.py")]
runpy.run_path(str(P/"restore.py"),run_name="__main__")
