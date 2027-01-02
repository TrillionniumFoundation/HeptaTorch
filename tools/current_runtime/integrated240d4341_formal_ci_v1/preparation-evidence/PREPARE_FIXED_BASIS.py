import ast,hashlib,json
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
HERE=B/"source/integrated240d4341-formal-ci-v1"
PREVIOUS=B/"source/d5-e5b9115d-formal-ci-v1"
T=Path("/tmp/heptatorch-integrated240d4341-formal-ci-v1")
F=T/"checkout/tools/current_runtime/integrated240d4341_formal_ci_v1/frozen"
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 if type(b)is not bytes:b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole new fixed control")
 need(p.read_bytes()==b,"whole control inverse");return pin(b)
sources={
 "ORIGINAL_NATIVE65.py":B/"root-integrated-runtime-v7/native-controls-v1/RUN_NATIVE65.v1.py",
 "ORIGINAL_LOCAL_MACHINE64.py":Path("/tmp/heptatorch-root-integrated-runtime-v7/machine-v1/controls/RUN_MACHINE64_LOCAL.py"),
 "ORIGINAL_MACHINE64_CONTROLLER.py":Path("/tmp/heptatorch-root-integrated-runtime-v7/machine-v1/controls/ORIGINAL_MACHINE64_CONTROLLER.py"),
 "ORIGINAL_SUPERVISED65.py":Path("/tmp/heptatorch-root-integrated-runtime-v7/machine-v1/controls/ORIGINAL_SUPERVISED65.py"),
 "CHECK_COMPLETE_ORIGINAL_HEADER.py":Path("/tmp/heptatorch-root-integrated-runtime-v7/machine-v1/controls/CHECK_COMPLETE_ORIGINAL_HEADER.py"),
 "RESTORE_CURRENT_SOURCE.py":PREVIOUS/"RESTORE_CURRENT_SOURCE.py",
 "RESTORE_FIXED_TOOL_INPUTS.py":PREVIOUS/"RESTORE_FIXED_TOOL_INPUTS.py"}
expect={
 "ORIGINAL_NATIVE65.py":(12203,"e0f8d060dd831b7c2e7f87939d43b26ceb9babd40cf93a976c239113f984caf2"),
 "ORIGINAL_LOCAL_MACHINE64.py":(15844,"ce60ae5559ebb367bbffa82a28132d48f5bc41b8db69c30b22802e9605710ec9"),
 "ORIGINAL_MACHINE64_CONTROLLER.py":(43046,"f5f07ff1ad2fe276c2e7b5f389307da29ebed8f7f2582a1df4624109d12830fd"),
 "ORIGINAL_SUPERVISED65.py":(21943,"127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8"),
 "CHECK_COMPLETE_ORIGINAL_HEADER.py":(24974,"039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c"),
 "RESTORE_CURRENT_SOURCE.py":(6033,"f12b88134af8deb1bac7aed4f805e8a5b127b3468d8c28ab881f1c2a7462f323"),
 "RESTORE_FIXED_TOOL_INPUTS.py":(6106,"4afcae74152b0b134f0f3776590db88e54de32789dde07b365ad905cf9c81f73")}
rows=[]
for name,p in sources.items():
 b=p.read_bytes();n,h=expect[name];need(len(b)==n and hashlib.sha256(b).hexdigest()==h,"entire original control "+name);compile(b,str(p),"exec",dont_inherit=True,optimize=0)
 rows.append({"name":name,"original_path":str(p),"content":put(F/name,b)})
for name in("RESTORE_CURRENT_SOURCE.py","RESTORE_FIXED_TOOL_INPUTS.py","CAPTURE_FIXED_TOOL_INPUTS.py"):
 put(HERE/name,(PREVIOUS/name).read_bytes())
put(HERE/"RUN_BOUNDED.py",(B/"source/disp8-ci53235896912-original-v1/RUN_BOUNDED.py").read_bytes())
old=(PREVIOUS/"CAPTURE_D5_SOURCE.py").read_bytes();need(pin(old)["git_blob_sha"]=="3e51dead741cba7532422ad39ee05ca593dd5048","entire D5 capture")
new=old.decode();edits=[]
for name,value in [
 ("SOURCE",{"bytes":16237479,"sha256":"240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7"}),
 ("PROFILE",{"bytes":86249,"sha256":"c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314"}),
 ("ENTRY",{"bytes":11421,"sha256":"5bafa21593eff55e4cf4b765853748ed2c8e706604e8065296c469a2825be68f"})]:
 node=next(n for n in ast.parse(new).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets));before=ast.get_source_segment(new,node);after=name+"="+json.dumps(value,separators=(",",":"));need(new.count(before)==1,"unique fixed role");new=new.replace(before,after);edits.append({"before":before,"after":after,"count":1})
before='{"functions":4668,"blocks":45290,"instructions":215006,"units_planned":64}';after='{"functions":4671,"blocks":45335,"instructions":215204,"units_planned":64}';need(new.count(before)==1,"unique full source census");new=new.replace(before,after);edits.append({"before":before,"after":after,"count":1})
inverse=new
for e in reversed(edits):need(inverse.count(e["after"])==1,"unique inverse");inverse=inverse.replace(e["after"],e["before"])
need(inverse.encode()==old,"entire original capture inverse");compile(new,str(HERE/"CAPTURE_CURRENT_SOURCE.py"),"exec",dont_inherit=True,optimize=0)
np=put(HERE/"CAPTURE_CURRENT_SOURCE.py",new.encode())
relation={"schema":"heptatorch.integrated240d4341.formal-fixed-input-controls.v1","original_capture":{"text":old.decode(),"content":pin(old)},"new_capture":{"text":new,"content":np},"edits":edits,"entire_inverse_equal":True,"original_budgets_unchanged":True,"frozen_original_controls":rows,"new_candidate_identity":{"source":{"bytes":16237479,"sha256":"240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7"},"profile":{"bytes":86249,"sha256":"c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314"},"image":{"bytes":16384000,"sha256":"dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4"},"source_counts":{"functions":4671,"blocks":45335,"instructions":215204,"units_planned":64},"imported_calls":27476},"new_source_or_native_or_machine_execution":False}
rp=put(HERE/"COMPLETE_FIXED_INPUT_CONTROL_RELATION.json",relation)
print(json.dumps({"status":"PASS_EXACT_FROZEN_NATIVE_MACHINE_AND_INPUT_CAPTURE_CONTROLS_ONLY","frozen":len(rows),"relation":rp,"capture":np},sort_keys=True))
