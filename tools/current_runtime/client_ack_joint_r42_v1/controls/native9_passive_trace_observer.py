import hashlib,json,os,runpy,stat,sys
from pathlib import Path
config=json.loads(Path(sys.argv[1]).read_text());target=str(Path(config["test_file"]).resolve());O=Path(config["output"]);O.mkdir(parents=True,exist_ok=False);rows=[]
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def observe(frame,event,arg):
 if event!="return"or frame.f_code.co_name!="tearDown"or str(Path(frame.f_code.co_filename).resolve())!=target:return
 case=frame.f_locals["self"];name=case.id();assert name not in{r["test"]for r in rows}
 root=Path(case.trace);dest=O/name;dest.mkdir();files={}
 for p in sorted(root.rglob("*")):
  assert not p.is_symlink()
  if not p.is_file():continue
  s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=p.read_bytes()
  assert (s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==tuple(getattr(p.lstat(),k)for k in("st_ino","st_size","st_mtime_ns","st_ctime_ns"))
  out=dest/p.relative_to(root);out.parent.mkdir(parents=True,exist_ok=True)
  with out.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  assert out.read_bytes()==b;files[str(p.relative_to(root))]=pin(b)
 transport=json.loads((dest/"transport.json").read_text())
 rows.append({"test":name,"source":str(root),"files":files,"transport":transport})
sys.argv=["unittest","discover","-s",config["test_directory"],"-p","test_native.py","-v"]
sys.setprofile(observe)
try:runpy.run_module("unittest",run_name="__main__",alter_sys=True)
finally:
 sys.setprofile(None)
 with (O/"TRACES.json").open("x")as f:json.dump({"schema":"heptatorch.original-native9.passive-traces.r42.v1","observer_changes_test_program":False,"observer_changes_transport":False,"records":rows},f,sort_keys=True,indent=2);f.write("\n")
