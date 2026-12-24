"""Restore, verify, and optionally cold-build the exact ELU/CELU/SELU source package."""
import argparse,hashlib,json,os,struct,subprocess,sys
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);ap.add_argument("--root");ap.add_argument("--build-native",action="store_true");a=ap.parse_args()
here=Path(__file__).resolve().parent;O=Path(a.output).absolute()
if any(p.is_symlink()for p in(O,*O.parents)):raise ValueError("direct fresh output")
O.mkdir(parents=True,exist_ok=False);processes=[]
def run(argv,label,timeout=900):
 p=subprocess.run(argv,capture_output=True,timeout=timeout,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"})
 (O/(label+".stdout")).write_bytes(p.stdout);(O/(label+".stderr")).write_bytes(p.stderr)
 row={"argv":argv,"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"stdout_EOF":True,"stderr_EOF":True};processes.append(row)
 if p.returncode:raise RuntimeError(label+" failed; full stdout and stderr retained")
 return p
R=Path(a.root).resolve()if a.root else O/"restored"
if not a.root:run([sys.executable,"-I","-B","-S",str(here/"restore_source.py"),"--output",str(R)],"restore")
run([sys.executable,"-I","-B","-S",str(here/"verify_source.py"),"--root",str(R),"--output",str(O/"verification")],"verify")
P=json.loads((R/"PACKAGE.json").read_bytes());C=R/P["trees"]["current"]["source82"]["root"];native=None;products={}
if a.build_native:
 cold=O/"cold"
 argv=[sys.executable,"-I","-B","-S",str(C/"tools/current_runtime/build.py"),"--manifest",str(C/"tools/current_runtime/source/manifest.json"),"--source-root",str(C/"tools/current_runtime/source"),"--compiler",str(R/"toolchain/stack-module-compiler"),"--linker",str(R/"toolchain/stack-linker-session"),"--output",str(cold)]
 run(argv,"cold65",1200);build=json.loads((cold/"build.json").read_bytes())
 if build["status"]!="PASS_NATIVE_BUILD_ONLY"or build["limits"]!=P["limits"]or build["objects_reused"]or len(build["processes"])!=65 or len(build["units"])!=64 or build["functions"]!=P["functions"]or build["complete_core_bodies_matched"]!=P["functions"]:raise ValueError("original whole cold gate")
 if any(not r["started"]or r["exit_code"]or not r["stdout_EOF"]or not r["stderr_EOF"]or r["stderr_bytes"]for r in build["processes"]):raise ValueError("complete cold process failure")
 for name,e in P["cold_products"].items():
  b=(cold/name).read_bytes()
  if pin(b)!=e:raise ValueError("exact cold product differs: "+name)
  products[name]=pin(b)
 objs=[];relocations=0
 for u in build["units"]:
  b=(cold/(u["name"]+".o")).read_bytes();objs.append(b);off=struct.unpack_from("<Q",b,40)[0];size,count=struct.unpack_from("<HH",b,58)
  for i in range(count):
   h=struct.unpack_from("<IIQQQQIIQQ",b,off+i*size)
   if h[1]==4:
    if h[9]!=24 or h[5]%24:raise ValueError("relocation section extent")
    relocations+=h[5]//24
 req=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objs)
 if req!=(cold/"link.request.bin").read_bytes()or relocations!=P["external_calls"]:raise ValueError("independent complete link request or relocation census")
 native=pin((cold/"heptatorch").read_bytes())
 if native!=P["native"]:raise ValueError("exact native image")
report={"schema":"heptatorch.elu-family.portable-rebuild.r46.v1","status":"PASS_FULL_SOURCE_INVERSES_AND_COLD65"if a.build_native else"PASS_FULL_SOURCE_INVERSES","build_native":a.build_native,"native":native,"cold_products":products,"functions":P["functions"],"units":P["units"],"external_calls":P["external_calls"],"limits":P["limits"],"processes":processes,"behavior_executed_here":False,"behavior_qualification_transferred":False,"full_pytorch_rewrite_complete":False}
(O/"REPORT.json").write_bytes(enc(report));print(json.dumps({"status":report["status"],"native":native,"cold_products":len(products),"report":pin(enc(report))},sort_keys=True))
