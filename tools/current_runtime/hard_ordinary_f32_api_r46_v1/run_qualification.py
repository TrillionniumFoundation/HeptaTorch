"""Run the unchanged frozen controls with explicit local paths."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
ap=argparse.ArgumentParser()
ap.add_argument("--root",required=True);ap.add_argument("--output",required=True)
ap.add_argument("--mode",choices=("build","hard252","leaky-threshold324","messages42","all"),default="all")
ap.add_argument("--native");ap.add_argument("--torch-python");ap.add_argument("--torch-source")
a=ap.parse_args();R=Path(a.root).resolve();O=Path(a.output).resolve();O.mkdir(parents=True,exist_ok=False)
P=json.loads((R/"PACKAGE.json").read_bytes());inventory=json.loads((R/"RESTORATION.json").read_bytes())["files"]
for rel,row in inventory.items():
 b=(R/rel).read_bytes()
 if pin(b)!={k:row[k]for k in("bytes","sha256")}:raise ValueError("restored input changed: "+rel)
def run(args,name,timeout):
 p=subprocess.run(args,cwd=R,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"})
 (O/(name+".stdout")).write_bytes(p.stdout);(O/(name+".stderr")).write_bytes(p.stderr)
 (O/(name+".process.json")).write_text(json.dumps({"argv":args,"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"stdout_EOF":True,"stderr_EOF":True},sort_keys=True,indent=2)+"\n")
 if p.returncode:raise RuntimeError(name+" failed; complete output is retained")
 return p
if a.native:native=Path(a.native).resolve()
else:
 C=R/"source"/"rendered"/"basis"
 args=[sys.executable,"-I","-B","-S",str(C/"tools/current_runtime/build.py"),"--manifest",str(C/"tools/current_runtime/source/manifest.json"),"--source-root",str(C/"tools/current_runtime/source"),"--compiler",str(R/"toolchain/stack-module-compiler"),"--linker",str(R/"toolchain/stack-linker-session"),"--output",str(O/"cold")]
 run(args,"cold65",600);native=O/"cold"/"heptatorch"
 build=json.loads((O/"cold"/"build.json").read_bytes())
 if build["status"]!="PASS_NATIVE_BUILD_ONLY"or build["limits"]!=P["limits"]or len(build["processes"])!=65 or build["objects_reused"]:raise ValueError("original complete cold contract")
if pin(native.read_bytes())!=P["native"]:raise ValueError("qualified native image differs")
outcomes={}
for name,mode in (("hard252","hard252"),("leaky_threshold324","leaky-threshold324")):
 if a.mode not in("all",mode):continue
 control=R/"controls"/name;actual=O/name
 args=[sys.executable,"-I","-B","-S",str(control/"worker.py"),"--backend","native","--plan",str(control/"PLAN.json"),"--output",str(actual),"--client",str(R/"source/client14"),"--native",str(native),"--expected",P["native"]["sha256"]]
 run(args,name+"-capture",1500)
 cmp=O/(name+".COMPARISON.json")
 args=[sys.executable,"-I","-B","-S",str(control/"compare.py"),"--plan",str(control/"PLAN.json"),"--reference",str(control/"REFERENCE.json"),"--actual",str(actual/"REPORT.json"),"--output",str(cmp)]
 run(args,name+"-compare",180);J=json.loads(cmp.read_bytes())
 if J["passed"]!=J["cases"]or J["owner"]!=J["cases"]or J["replay"]!=J["cases"]:raise ValueError("whole frozen cohort failed")
 outcomes[name]={k:J[k]for k in("cases","passed","owner","replay")}
if a.mode in("all","messages42"):
 if not a.torch_python or not a.torch_source:raise ValueError("messages42 requires --torch-python and --torch-source for the fixed original oracle")
 control=R/"controls/messages42";inputs=pin((control/"INPUTS.json").read_bytes())
 args=[sys.executable,"-I","-B","-S",str(control/"run.py"),"--native",str(native),"--client14",str(R/"source/client14"),"--torch-python",str(Path(a.torch_python).resolve()),"--torch-source",str(Path(a.torch_source).resolve()),"--output",str(O/"messages42"),"--inputs-sha256",inputs["sha256"]]
 run(args,"messages42",900);J=json.loads((O/"messages42/REPORT.json").read_bytes())
 if J["passed"]!=42 or J["fresh_native_wire_replays"]!=42:raise ValueError("original messages42 failed")
 outcomes["messages42"]={k:J[k]for k in("cases","passed","fresh_native_wire_replays")}
result={"status":"PASS_REQUESTED_FROZEN_QUALIFICATIONS","native":P["native"],"mode":a.mode,"outcomes":outcomes,"full_pytorch_rewrite_complete":False}
(O/"QUALIFICATION.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True))
