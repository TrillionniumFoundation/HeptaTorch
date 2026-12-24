import argparse,json,os,struct,subprocess,time
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bundle_common import enc,namespace,payload,pin,read,put
from verify_source import verify
def rebuild(root,ns,kind,output):
 root=Path(root).resolve();ns=Path(ns).resolve();output=Path(output).resolve();assert kind in("parent","forward","clone")and not output.exists()
 assert root not in output.parents and ns not in output.parents
 source_proof=verify(root,ns);E=json.loads(read(root/"EVIDENCE.json"));e=E[kind];C=root/kind/"basis";tools=root/"toolchain"
 args=[sys.executable,"-I","-B","-S",str(C/"tools/current_runtime/build.py"),"--manifest",str(C/"tools/current_runtime/source/manifest.json"),"--source-root",str(C/"tools/current_runtime/source"),"--compiler",str(tools/"stack-module-compiler"),"--linker",str(tools/"stack-linker-session"),"--output",str(output)]
 start=time.monotonic();p=subprocess.run(args,capture_output=True,env={"PATH":""},timeout=600)
 put(output/"portable-build.stdout",p.stdout,0o600);put(output/"portable-build.stderr",p.stderr,0o600)
 b=json.loads(read(output/"build.json"));assert p.returncode==0 and not p.stderr and b["status"]=="PASS_NATIVE_BUILD_ONLY"
 assert b["limits"]==E["limits"]and b["functions"]==e["functions"]and b["complete_core_bodies_matched"]==e["functions"]and not b["objects_reused"]
 assert len(b["units"])==64 and len(b["processes"])==65
 mf=json.loads(read(C/"tools/current_runtime/source/manifest.json"));units={u["name"]:u for u in mf["units"]};records={v["name"]:v for v in b["processes"]};objects=[];relocations=0;products={}
 for u in b["units"]:
  n=u["name"];data=read(output/(n+".o"),e["products"][n+".o"]);src=read(C/"tools/current_runtime/source"/units[n]["path"])
  assert read(output/(n+".hepta"))==src and read(output/(n+".stderr"))==b"";r=records[n]
  assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0
  assert r["input_bytes"]==len(src)and r["input_sha256"]==pin(src)["sha256"]and r["stdout_bytes"]==len(data)and r["stdout_sha256"]==pin(data)["sha256"]
  assert {"bytes":u["object_bytes"],"sha256":u["object_sha256"]}==pin(data)
  shoff=struct.unpack_from("<Q",data,40)[0];stride,count=struct.unpack_from("<HH",data,58)
  for i in range(count):
   h=struct.unpack_from("<IIQQQQIIQQ",data,shoff+i*stride)
   if h[1]==4:assert h[9]==24 and h[5]%24==0;relocations+=h[5]//24
  objects.append(data);products[n+".o"]=pin(data)
 request=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objects)
 assert read(output/"link.request.bin")==request
 native=read(output/"heptatorch",e["native"]);assert pin(native)==e["products"]["heptatorch"]=={"bytes":b["native_bytes"],"sha256":b["native_sha256"]}
 r=records["link"];assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0 and read(output/"link.stderr")==b""
 assert r["input_bytes"]==len(request)and r["input_sha256"]==pin(request)["sha256"]and r["stdout_bytes"]==len(native)and r["stdout_sha256"]==pin(native)["sha256"]
 assert relocations==e["external_calls"]
 products["heptatorch"]=pin(native);assert products==e["products"]
 for n in("runtime.hepta","manifest.json"):assert read(output/n)==read(C/"tools/current_runtime/source"/n)
 for n,pinned in E["toolchain"].items():assert read(tools/n,pinned)==read(output/"toolchain"/n,pinned)
 payload(root,ns);namespace(ns)
 result={"status":"PASS_EXACT_COLD65_REBUILD_ONLY","component":kind,"source_proof":source_proof,"functions":e["functions"],"units":64,"products":products,"external_calls":relocations,"native":pin(native),"image_headroom":E["limits"]["image_bytes"]-len(native),"all65_products_equal_original":True,"complete_link_request":pin(request),"seconds":time.monotonic()-start,"native_or_Torch_executed":False,"behavior_qualified":False,"full_pytorch_rewrite_complete":False}
 put(output/"PORTABLE_REBUILD_REPORT.json",enc(result),0o600);return result
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--root",required=True);p.add_argument("--kind",choices=("parent","forward","clone"),required=True);p.add_argument("--output",required=True);a=p.parse_args();r=rebuild(a.root,Path(__file__).resolve().parent,a.kind,a.output);print(json.dumps({k:v for k,v in r.items()if k not in("products","source_proof")},sort_keys=True))
