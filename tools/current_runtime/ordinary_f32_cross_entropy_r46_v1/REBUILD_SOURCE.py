import sys
if sys.flags.optimize:raise RuntimeError('Python assertions must remain enabled')
"""Cold-build the complete frozen HIA source using the bundled pinned toolchain."""
import argparse,hashlib,json,os,stat,struct,subprocess,sys
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def checked(p,e):
 p=Path(p);assert not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--output",required=True);a=ap.parse_args();R=Path(a.package).resolve();O=Path(a.output).resolve();assert not O.exists()
 Q=json.loads((R/"PACKAGE.json").read_bytes());I=json.loads((R/"SOURCE_INDEX.json").read_bytes())
 for group in(I["candidate"]["source"],I["candidate"]["client"]):
  for e in group.values():checked(R/e["path"],e)
 for n,e in Q["toolchain"].items():checked(R/e["path"],e)
 argv=[sys.executable,"-I","-B","-S",str(R/"candidate/tools/current_runtime/build.py"),"--manifest",str(R/"candidate/tools/current_runtime/source/manifest.json"),"--source-root",str(R/"candidate/tools/current_runtime/source"),"--compiler",str(R/Q["toolchain"]["compiler"]["path"]),"--linker",str(R/Q["toolchain"]["linker"]["path"]),"--output",str(O)]
 p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""},timeout=600)
 if p.returncode!=0 or p.stderr:raise RuntimeError(p.stderr.decode(errors="replace"))
 B=json.loads((O/"build.json").read_bytes())
 assert B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["functions"]==4368 and B["complete_core_bodies_matched"]==4368 and B["units_planned"]==64 and len(B["units"])==64 and len(B["processes"])==65 and not B["objects_reused"]and B["limits"]==Q["limits"]
 assert all(x["started"]and x["exit_code"]==0 and x["stdout_EOF"]and x["stderr_EOF"]and x["stderr_bytes"]==0 for x in B["processes"])
 assert pin((O/"heptatorch").read_bytes())==Q["native"]
 assert len(Q["cold_products"])==65
 for name,e in Q["cold_products"].items():checked(O/name,e)
 objects=[];relocations=0;processes={p["name"]:p for p in B["processes"]};manifest=json.loads((R/"candidate/tools/current_runtime/source/manifest.json").read_bytes());entries={p["name"]:p for p in manifest["units"]}
 for unit in B["units"]:
  obj=(O/(unit["name"]+".o")).read_bytes();assert pin(obj)=={"bytes":unit["object_bytes"],"sha256":unit["object_sha256"]}
  name=unit["name"];source=(R/"candidate/tools/current_runtime/source"/entries[name]["path"]).read_bytes();assert (O/(name+".hepta")).read_bytes()==source
  p=processes[name];assert p["input_bytes"]==len(source)and p["input_sha256"]==pin(source)["sha256"]and p["stdout_bytes"]==len(obj)and p["stdout_sha256"]==pin(obj)["sha256"]and (O/(name+".stderr")).read_bytes()==b""
  assert obj[:6]==b"\x7fELF\x02\x01";off=struct.unpack_from("<Q",obj,40)[0];size,count=struct.unpack_from("<HH",obj,58)
  assert size==64 and off+size*count<=len(obj)
  for i in range(count):
   h=struct.unpack_from("<IIQQQQIIQQ",obj,off+i*size)
   if h[1]==4:assert h[9]==24 and h[5]%24==0;relocations+=h[5]//24
  objects.append(obj)
 assert len(objects)==64 and relocations==Q["external_calls"]==24157
 request=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(obj))+obj for obj in objects)
 assert (O/"link.request.bin").read_bytes()==request and (O/"link.stderr").read_bytes()==b""
 p=processes["link"];assert p["input_bytes"]==len(request)and p["input_sha256"]==pin(request)["sha256"]and p["stdout_bytes"]==Q["native"]["bytes"]and p["stdout_sha256"]==Q["native"]["sha256"]
 for group in(I["candidate"]["source"],I["candidate"]["client"]):
  for e in group.values():checked(R/e["path"],e)
 print(json.dumps({"status":"PASS_EXACT_NATIVE_AND_ALL65_COLD_PRODUCTS","native":Q["native"],"processes":65,"functions":4368,"external_calls":relocations,"full_link_request_reconstructed":True,"all_original_limits_preserved":True,"native_behavior_not_reexecuted":True},sort_keys=True))
if __name__=="__main__":main()
