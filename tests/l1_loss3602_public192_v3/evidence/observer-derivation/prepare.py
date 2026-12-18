from pathlib import Path
import ast,base64,gzip,hashlib,json,shutil
R=Path("/tmp/HeptaTorch-root-recovery-v1");O=R/"frozen-l1-native-v2";N=R/"l1-native-v3";P=R/"l1-native-v3-preparation"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def js(d):return json.dumps(d,sort_keys=True,indent=2)+"\n"
def write(p,b):
 if isinstance(b,str):b=b.encode()
 p.write_bytes(b);need(p.read_bytes()==b,"full write")
m=json.loads((O/"native-source-manifest.json").read_bytes())
for n,want in m["files"].items():need(pin((O/n).read_bytes())==want,"whole frozen original "+n)
shutil.copytree(O,N);old=(O/"native.py").read_bytes();code=old.decode();steps=[]
def change(a,b):
 global code
 count=code.count(a);need(count>0,"real exact native change "+a)
 code=code.replace(a,b);steps.append(dict(before=a,after=b,count=count))
change("SOURCE={'bytes':11618827,'sha256':'97f3d3a22f0947e49c19eafb7de2c32f7e32fd2831d3635f12d404e27d0df575'}","SOURCE={'bytes':11625678,'sha256':'7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00'}")
change("NATIVE={'bytes':13127680,'sha256':'a597affddb81823d1443be6b36c3887876c1ddf275e6953f90cd3bcc53f74934'}","NATIVE={'bytes':13135872,'sha256':'a5689d0de599d205497080c032c0493129971f77a54b8996ef6b13e1350187c6'}")
change("whole_3599_runtime_built","whole_3602_runtime_built")
change("==3599","==3602")
change("dict(bytes=30903,sha256='2d27d296d5a98841fb1b3d9853614969630788ea63ff7e349075cbf5dc1f0819')","dict(bytes=31144,sha256='dce851df2aba98758ead79358a79fd696752a3ca5deb041686b891eb69420e31')")
change("dict(bytes=4689,sha256='ccecb1d11e410eb014c9ca029e271c04dfd8a684c440bc4a2f5438917c489e87')","dict(bytes=7072,sha256='38a96eb8cfa576f2d602a318e3b7ccaf9daa48a27e02bd9ad7572562ec5ced8e')")
proof=json.loads((R/"l1-v3-source-admission/source-admission.json").read_bytes())
old_list="['l1loss3595_command','l1loss3595_emit','l1loss3595_previous_command','l1loss3595_tensor']"
new_list="["+",".join(repr(n) for n in proof["added_functions"])+"]";change(old_list,new_list)
change("         proof['proof']['whole_previous_command_inverse']", "         len(proof['proof']['complete_local_math_helper_inverses'])==3 and\n         all(v['complete_original_inverse'] for v in proof['proof']['complete_local_math_helper_inverses'].values()) and\n         proof['proof']['whole_previous_command_inverse']")
restored=code
for row in reversed(steps):
 need(restored.count(row["after"])==row["count"],"native inverse count");restored=restored.replace(row["after"],row["before"])
need(restored.encode()==old,"complete prior public observer inverse")
write(N/"native.py",code);inverse=json.loads((O/"native-inverse.json").read_bytes());inverse["changes"].extend(steps);inverse["derived"]=pin(code.encode());write(N/"native-inverse.json",js(inverse))
m["source"]=dict(bytes=11625678,sha256="7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00")
m["native"]=dict(bytes=13135872,sha256="a5689d0de599d205497080c032c0493129971f77a54b8996ef6b13e1350187c6")
m["files"]={n:pin((N/n).read_bytes()) for n in m["files"]};write(N/"native-source-manifest.json",js(m));native_manifest=pin((N/"native-source-manifest.json").read_bytes())
compare=(P/"basis-compare.py").read_bytes();cc=compare.decode();csteps=[]
for a,b in [("11618827","11625678"),("97f3d3a22f0947e49c19eafb7de2c32f7e32fd2831d3635f12d404e27d0df575",m["source"]["sha256"]),("13127680","13135872"),("a597affddb81823d1443be6b36c3887876c1ddf275e6953f90cd3bcc53f74934",m["native"]["sha256"]),("3b7ec45193ff37b6d8b7df625d51fdaa5452ab4408e5a71c7e72e69a5b8be34a",native_manifest["sha256"])]:
 count=cc.count(a);need(count==1,"exact compare binding "+a);cc=cc.replace(a,b,1);csteps.append(dict(before=a,after=b,count=1))
write(P/"compare.py",cc);write(P/"compare-binding-inverse.json",js(dict(original=pin(compare),derived=pin(cc.encode()),changes=csteps,original_policy_unchanged=True)))
rows=[dict(path=p.name,content=p.read_text(),**pin(p.read_bytes())) for p in sorted(N.iterdir())];need(len(rows)==13,"entire native package")
payload=(json.dumps(dict(files=rows),sort_keys=True,separators=(",",":"))+"\n").encode();packed=gzip.compress(payload,mtime=0)
old_boot=(P/"basis-native-bootstrap.py").read_text();marker="from pathlib import Path\n";need(old_boot.count(marker)==1,"original controller boundary");old_controller=old_boot[old_boot.index(marker):];controller=old_controller;outer=[]
for a,b in [("/tmp/HeptaTorch-l1-loss3599-public192-native-H-v3","/tmp/HeptaTorch-l1-loss3602-public192-native-H-v4"),("/tmp/HeptaTorch-l1-loss3599-publication-native-H-v2/native-sampled-v1","/tmp/HeptaTorch-l1-loss3602-native-H-v3/native-sampled-v1")]:
 need(controller.count(a)==1,"controller binding");controller=controller.replace(a,b,1);outer.append(dict(before=a,after=b,count=1))
new_boot="import base64,gzip,hashlib,io,sys\n_raw=gzip.decompress(base64.b64decode("+repr(base64.b64encode(packed).decode())+",validate=True))\nassert len(_raw)=="+str(len(payload))+" and hashlib.sha256(_raw).hexdigest()=="+repr(pin(payload)["sha256"])+"\nsys.stdin=io.StringIO(_raw.decode('utf-8'))\n"+controller
write(P/"native-v4-bootstrap.py",new_boot);write(P/"controller-binding-inverse.json",js(dict(original=pin(old_controller.encode()),derived=pin(controller.encode()),steps=outer,original_controller=old_controller,complete_original_process_limits_preserved=True)))
for p in [*N.glob("*.py"),P/"compare.py",P/"native-v4-bootstrap.py"]:ast.parse(p.read_bytes())
result=dict(status="PREPARED_SAME192_NEW_EXACT_L1_IMAGE_BINDING",files=13,source=m["source"],native=m["native"],native_manifest=native_manifest,comparer=pin(cc.encode()),bootstrap=pin(new_boot.encode()),whole_observation_function_unchanged=True,all_cases_and_policies_unchanged=True)
write(P/"binding-report.json",js(result));print(json.dumps(result),flush=True)
