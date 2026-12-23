#!/usr/bin/env python3
import argparse,hashlib,io,json,os,stat,sys
from pathlib import Path
ap=argparse.ArgumentParser(description="Run one frozen semantic comparison using independent native and Torch processes.")
ap.add_argument("--suite",choices=("matrix156","gradfn64","original52"),required=True)
ap.add_argument("--build",type=Path,required=True);ap.add_argument("--torch-python",type=Path,required=True)
ap.add_argument("--native-python",type=Path,default=Path(sys.executable));ap.add_argument("--output",type=Path,required=True);ap.add_argument("--test-inputs-sha256",required=True)
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def physical(s):return tuple(str(getattr(s,k))for k in FIELDS)
a=ap.parse_args();S=Path(__file__).absolute().parent;P=S.parent;watch={}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p,want=None):
 p=p.absolute();assert not any(x.is_symlink()for x in(p,*p.parents))
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1;b=f.read();assert physical(st)==physical(os.fstat(f.fileno()))
 assert physical(st)==physical(p.stat())
 if want is not None:assert pin(b)==want if isinstance(want,dict)else pin(b)["sha256"]==want
 watch[str(p)]=pin(b);return b
index=json.loads(read(S/"TEST_INPUTS.json",a.test_inputs_sha256))
for name,want in index["files"].items():
 assert not Path(name).is_absolute()and ".."not in Path(name).parts;read(P/name,want)
E=json.loads(read(P/"EXPECTED.json"));B=a.build.absolute();binary=B/"native/heptatorch";client=B/"source/client"
read(binary,E["native"])
assert sorted(p.name for p in(client/"heptatorch").iterdir())==sorted(E["client14"])
for name,want in E["client14"].items():read(client/"heptatorch"/name,want)
worker=read(S/(a.suite+"-worker.py")).decode();plan=json.loads(read(S/(a.suite+"-plan.json")));controller=read(S/"comparison-controller.py").decode()
observer=S/"owner_client.py";read(observer);torch_python=a.torch_python.resolve(strict=True);native_python=a.native_python.resolve(strict=True);read(torch_python);read(native_python)
q={"root":str(a.output.absolute()),"client":str(client),"binary":str(binary),"observer":str(observer),
 "native_python":str(native_python),"torch_python":str(torch_python),"pins":watch,
 "input_directories":[str(B/"source/candidate"),str(client)],"controller":controller,"worker":worker,"plan":plan}
sys.stdin=io.StringIO(json.dumps(q));exec(compile(controller,str(S/"comparison-controller.py"),"exec"),{"__name__":"__main__","__file__":str(S/"comparison-controller.py")})
report=json.loads((a.output/"REPORT.json").read_text())
raise SystemExit(0 if report["failed"]==0 and report["all_inputs_bytes_and_nine_fields_unchanged"]else 1)
