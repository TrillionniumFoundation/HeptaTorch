from pathlib import Path
import ast,hashlib,json
R=Path("/tmp/HeptaTorch-root-recovery-v1");O=R/"frozen-l1-v2";N=R/"l1_loss3602_v3"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def write(p,b):
 if isinstance(b,str):b=b.encode()
 p.write_bytes(b);need(p.read_bytes()==b,"full write")
def js(d):return json.dumps(d,sort_keys=True,indent=2)+"\n"
proof=json.loads((R/"l1-v3-source-admission/source-admission.json").read_bytes())
need(proof["source"]==dict(bytes=11625678,sha256="7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00") and proof["functions"]==3602,"actual complete source proof")
records=json.loads((O/"build-controller-derivations.json").read_bytes())
for row in records["records"]:
 if row["target"]=="build.py":row["target"]="basis-l1-v2-build.py"
 if row["target"]=="resource_build.py":row["target"]="basis-l1-v2-resource.py"
for filename,basisname in (("build.py","basis-l1-v2-build.py"),("resource_build.py","basis-l1-v2-resource.py")):
 old=(O/filename).read_bytes();write(N/basisname,old);code=old.decode();steps=[]
 def change(a,b):
  global code
  count=code.count(a);need(count>0,"real builder change "+a);code=code.replace(a,b);steps.append(dict(before=a,after=b,count=count))
 change("3599","3602")
 if filename=="build.py":
  change("11618827","11625678")
  change("97f3d3a22f0947e49c19eafb7de2c32f7e32fd2831d3635f12d404e27d0df575","7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00")
  change("len(proof['added_functions'])==4","len(proof['added_functions'])==7")
 restored=code
 for row in reversed(steps):
  need(restored.count(row["after"])==row["count"],"complete inverse count");restored=restored.replace(row["after"],row["before"])
 need(restored.encode()==old,"whole original builder")
 write(N/filename,code);records["records"].append(dict(basis=basisname,target=filename,original=pin(old),derived=pin(code.encode()),changes=steps))
write(N/"build-controller-derivations.json",js(records))
old=(O/"verify_build.py").read_bytes();write(N/"basis-l1-v2-verify_build.py",old)
before='len(record["records"])==3';after='len(record["records"])==5';need(old.decode().count(before)==1,"original verifier population");code=old.decode().replace(before,after,1);write(N/"verify_build.py",code)
write(N/"verify-build-v3-inverse.json",js(dict(schema="heptatorch.L1-builder-verifier-whole-inverse.v3",basis=pin(old),candidate=pin(code.encode()),basis_path="basis-l1-v2-verify_build.py",changes=[dict(before=before,after=after,count=1)],whole_original_inverse=code.replace(after,before,1).encode()==old)))
manifest=json.loads((O/"native-source-manifest.json").read_bytes())
names=set(manifest["files"])|set(json.loads((N/"source-lock.json").read_bytes())["files"])|{"basis-l1-v2-build.py","basis-l1-v2-resource.py","basis-l1-v2-verify_build.py","verify-build-v3-inverse.json"}
manifest.update(schema="heptatorch.l1-loss3602.production-build-inputs.v3",source=proof["source"],functions=3602,files={n:pin((N/n).read_bytes()) for n in sorted(names)})
write(N/"native-source-manifest.json",js(manifest))
for p in N.rglob("*.py"):ast.parse(p.read_bytes())
print(json.dumps(dict(status="PREPARED_COMPLETE_LOCAL_MATH_BUILD_CONTROLLERS",source=proof["source"],functions=3602,files=len(names)+1,builder_inverse_records=len(records["records"]),original_resource_budgets_unchanged=True,numerical_qualification=False)),flush=True)
