import sys
if sys.flags.optimize:raise RuntimeError('Python assertions must remain enabled')
"""Cold-build the complete frozen HIA source using the bundled pinned toolchain."""
import argparse,hashlib,json,os,stat,subprocess,sys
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
 assert B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["functions"]==4348 and B["complete_core_bodies_matched"]==4348 and B["units_planned"]==64 and len(B["units"])==64 and len(B["processes"])==65 and not B["objects_reused"]and B["limits"]==Q["limits"]
 assert all(x["started"]and x["exit_code"]==0 and x["stdout_EOF"]and x["stderr_EOF"]and x["stderr_bytes"]==0 for x in B["processes"])
 assert pin((O/"heptatorch").read_bytes())==Q["native"]
 for name,e in Q["cold_products"].items():checked(O/name,e)
 print(json.dumps({"status":"PASS_EXACT_NATIVE_AND_ALL65_COLD_PRODUCTS","native":Q["native"],"processes":65,"functions":4348,"all_original_limits_preserved":True,"native_behavior_not_reexecuted":True},sort_keys=True))
if __name__=="__main__":main()
