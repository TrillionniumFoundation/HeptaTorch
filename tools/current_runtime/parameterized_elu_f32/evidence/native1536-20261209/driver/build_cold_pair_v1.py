import hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-cbbf7222-20261208");R=B/"development";C=R/"tools/current_runtime/parameterized_elu_f32";O=B/"elu-native-cold-pair-v1"
files=json.load(sys.stdin);C.mkdir(exist_ok=True);O.mkdir(exist_ok=False);(O/"frozen-component-inputs").mkdir()
sha=lambda b:hashlib.sha256(b).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
manifest={}
for name,text in files.items():
 assert Path(name).name==name
 raw=text.encode();p=C/name
 if name.endswith(".py"):compile(raw,str(p),"exec")
 if p.exists():assert p.read_bytes()==raw
 else:
  with p.open("xb") as f:f.write(raw)
 (O/"frozen-component-inputs"/name).write_bytes(raw)
 manifest[name]={"bytes":len(raw),"sha256":sha(raw)}
dump(O/"component-inputs.json",manifest)
stages=[]
def run(argv,label,budget):
 start=time.monotonic();print(json.dumps({"stage":label,"state":"starting"}),flush=True)
 with (O/(label+".stdout")).open("xb") as out,(O/(label+".stderr")).open("xb") as err:
  p=subprocess.run(argv,cwd=R,env={"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"},stdout=out,stderr=err,timeout=budget)
 stdout=(O/(label+".stdout")).read_bytes();stderr=(O/(label+".stderr")).read_bytes()
 row={"name":label,"argv":argv,"exit_code":p.returncode,"seconds":time.monotonic()-start,"stdout_bytes":len(stdout),"stdout_sha256":sha(stdout),"stderr_bytes":len(stderr),"stderr_sha256":sha(stderr),"stdout_EOF":True,"stderr_EOF":True}
 stages.append(row);dump(O/"processes.json",stages);assert p.returncode==0 and not stderr,row
try:
 py=str(B/"python312/python/bin/python3.12")
 run([py,"-I","-S","-B",str(C/"project.py"),"--parent-source",str(B/"fixed858/candidate/aggregate.hepta"),"--output",str(O/"candidate")],"projection",180)
 proof=json.loads((O/"candidate/projection.json").read_bytes())
 assert proof["source_sha256"]=="05fb69d8a2ef9e863b9af659fe2acc55a0bdd7746091d4b491543e24f97cfe4d" and proof["functions"]==994 and proof["complete_source_inverse_chain_verified"]
 toolchain=B/"empty-saved-view-lifetime-build-v1/native-1/toolchain"
 builds=[]
 for number in (1,2):
  out=O/("native-"+str(number))
  run([py,"-I","-S","-B",str(R/"tools/current_runtime/build.py"),"--manifest",str(O/"candidate/source/manifest.json"),"--source-root",str(O/"candidate/source"),"--compiler",str(toolchain/"stack-module-compiler"),"--linker",str(toolchain/"stack-linker-session"),"--output",str(out)],"cold-build-"+str(number),600)
  built=json.loads((out/"build.json").read_bytes())
  assert built["status"]=="PASS_NATIVE_BUILD_ONLY" and built["source_sha256"]==proof["source_sha256"] and built["functions"]==994 and built["units_planned"]==21 and built["objects_reused"] is False
  assert len(built["units"])==21 and len(built["processes"])==22
  assert sha((out/"heptatorch").read_bytes())==built["native_sha256"]=="1f67b44c5e1626c0496efa27ae1bfde7d43d8d3f069082ad2bce5b7be07b2611"
  assert sha((out/"runtime.hepta").read_bytes())==built["source_sha256"] and (out/"runtime.hepta").read_bytes()==(O/"candidate/aggregate.hepta").read_bytes()
  for unit in built["units"]:
   name=unit["name"];source=(out/(name+".hepta")).read_bytes();obj=(out/(name+".o")).read_bytes()
   assert sha(source)==unit["source_sha256"] and sha(obj)==unit["object_sha256"] and len(obj)==unit["object_bytes"]
  for process in built["processes"]:
   assert process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and process["stderr_bytes"]==0
  builds.append({"directory":str(out),"build_sha256":sha((out/"build.json").read_bytes()),"native_sha256":built["native_sha256"],"source_sha256":built["source_sha256"],"functions":994,"objects":built["units"],"complete_native_source_and_objects_readback":True,"objects_reused":False})
 assert (O/"native-1/heptatorch").read_bytes()==(O/"native-2/heptatorch").read_bytes()
 assert builds[0]["objects"]==builds[1]["objects"]
 dump(O/"physical-cold-build-readback.json",{"status":"PASS_TWO_FRESH_COLD_BUILDS_AND_ALL21_OBJECTS","builds":builds,"native_bytes_equal":True,"all21_object_bytes_equal":True,"numerical_qualification_transferred":False})
 assert all((C/n).read_bytes()==t.encode() for n,t in files.items())
 result={"schema":"heptatorch.parameterized-elu-cold-pair.v1","status":"PASS_TWO_FRESH_COLD_BUILDS","source_sha256":built["source_sha256"],"native_sha256":built["native_sha256"],"build_sha256":sha((O/"native-1/build.json").read_bytes()),"functions":994,"objects":len(built["units"]),"cold_builds":builds,"full_source_inverse":True,"source_inputs":manifest,"processes":stages,"native_executed":False,"Torch_executed":False,"numerical_qualification_claimed":False}
 dump(O/"report.json",result);print(json.dumps({k:v for k,v in result.items() if k not in ("source_inputs","processes")},sort_keys=True))
except BaseException:
 dump(O/"failure.json",{"status":"FAIL","traceback":traceback.format_exc(),"stages":stages,"native_numeric_qualified":False});raise
