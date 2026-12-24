"""Cold-build the restored complete HIA source with its original pinned toolchain."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
a=argparse.ArgumentParser();a.add_argument("--root",required=True);a.add_argument("--output",required=True);q=a.parse_args()
R=Path(q.root).resolve(strict=True);O=Path(q.output).absolute();O.mkdir(parents=True,exist_ok=False)
inventory=json.loads((R/"RESTORATION.json").read_bytes())["files"];P=json.loads((R/"PACKAGE.json").read_bytes())
for rel,row in inventory.items():
 p=R/rel
 if p.is_symlink()or pin(p.read_bytes())!={k:row[k]for k in("bytes","sha256")}:raise ValueError("restored source changed: "+rel)
C=R/"source/rendered/basis";cold=O/"cold"
argv=[sys.executable,"-I","-B","-S",str(C/"tools/current_runtime/build.py"),"--manifest",str(C/"tools/current_runtime/source/manifest.json"),"--source-root",str(C/"tools/current_runtime/source"),"--compiler",str(R/"toolchain/stack-module-compiler"),"--linker",str(R/"toolchain/stack-linker-session"),"--output",str(cold)]
child=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600,env={"PATH":""})
(O/"cold.stdout").write_bytes(child.stdout);(O/"cold.stderr").write_bytes(child.stderr)
process={"argv":argv,"exit_code":child.returncode,"stdout":pin(child.stdout),"stderr":pin(child.stderr),"stdout_EOF":True,"stderr_EOF":True}
(O/"PROCESS.json").write_text(json.dumps(process,sort_keys=True,indent=2)+"\n")
if child.returncode or child.stderr:raise RuntimeError("original cold build failed; complete output retained")
B=json.loads((cold/"build.json").read_bytes())
if B["status"]!="PASS_NATIVE_BUILD_ONLY"or B["limits"]!=P["limits"]or B["functions"]!=4352 or B["units_planned"]!=64 or B["complete_core_bodies_matched"]!=4352 or len(B["processes"])!=65 or B["objects_reused"]:raise ValueError("complete original cold contract")
products={}
for name,row in P["expected_products"].items():
 b=(cold/name).read_bytes()
 if pin(b)!=row:raise ValueError("exact original product mismatch: "+name)
 products[name]=pin(b)
if len(products)!=65 or products["heptatorch"]!=P["native"]:raise ValueError("qualified native identity")
for rel,row in inventory.items():
 if pin((R/rel).read_bytes())!={k:row[k]for k in("bytes","sha256")}:raise ValueError("input changed during rebuild: "+rel)
result={"schema":"heptatorch.ordinary-f32-softplus-mish.rebuild.r46.v1","status":"PASS_EXACT_COLD65_REPRODUCTION","native":products["heptatorch"],"products":products,"functions":4352,"units":64,"processes":65,"source_files":82,"client_files":14,"all14limits_unchanged":True,"all65_products_same_bytes":True,"result_native_executed":False,"Torch_executed":False,"full_pytorch_rewrite_complete":False}
(O/"REPORT.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":result["status"],"native":result["native"],"processes":65},sort_keys=True))
