#!/usr/bin/env python3
import base64,gzip,hashlib,importlib.util,json,re,shutil
from pathlib import Path
R=Path("/run/heptatorch-optimizer-successor-recovery-v2/adam-f64-parameter")
OUT=R/"focused-package-v1"
SNAP=Path("/run/heptatorch-root-workbench/adam-scalar64/actual7313-snapshot.json")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def mod(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
D=mod(R/"derive.py","prepare_f64_deriver");V=mod(R/"check_source.py","prepare_f64_verifier")
raw=SNAP.read_bytes();snap=json.loads(raw);assert pin(raw)==V.SNAPSHOT
h,c,derivations,originals=D.generate(R/"actual-functions",snap["whole_function_index"])
generated,report=D.produce(R/"actual-functions",raw)
current={**c,**h}
needed=set(re.findall(r'\{"function":"([^"]+)"\}',"".join(current.values())))-set(current)
deps={n:(R/"actual-functions"/(n+".hepta")).read_text() for n in sorted(needed)}
for n,b in deps.items():assert pin(b.encode())==snap["whole_function_index"][n]
abi=V.direct_abi(current,deps)
imports=[re.sub(r"entry\(\w+\)$","external()",deps[n].split("\n",1)[0])+"\n" for n in sorted(needed)]
unit=("hia-asm.v1 hepta.hia.program.v8 adam_parameter_f64_focused_unit\nexports("+",".join(current)+")\n"+"".join(imports)+"".join(current.values())).encode()
compressed=gzip.compress(raw,compresslevel=9,mtime=0)
actual_physical=Path("/run/heptatorch-optimizer-successor-recovery-v2/cold7313/restored-v2/original/build/complete-source-admission.json").read_bytes()
physical=json.loads(actual_physical)
checker_names=("basis-source-checker.py","basis-ssa-slot-checker.py","basis-dense-builder.py")
checker_evidence={}
for n in checker_names:
 body=(R/"checker-basis"/n).read_bytes()
 matches={p:v for p,v in physical["physical_inputs"].items() if p.endswith("/"+n) and v==dict(pin(body),mode=420)}
 assert matches
 checker_evidence[n]=dict(source=pin(body),actual_cold_entries=matches)
components=dict(schema="heptatorch.adam-true-f64-parameter.focused-components.v1",parent=D.PARENT,parent_snapshot=V.SNAPSHOT,parent_snapshot_gzip=pin(compressed),
 parent_native=dict(bytes=13471744,sha256="aaef031057e1660626c829c3396ee02d53455e0e196f8c207b3f52e02bd896b2"),
 parent_cold_evidence_ref="ebc859a660057eb46886c55b7a5e2e5bebe7a2d6",
 parent_cold_physical_admission=pin(actual_physical),unchanged_original_checkers=checker_evidence,
 changed_functions=sorted(c),new_functions=sorted(h),original_functions=sorted(originals),direct_dependency_functions=sorted(deps),
 generated_files=sorted(generated),complete_original_default16_reference_unchanged=True,
 initial_parameter_dtype=4,initial_config_carrier_dtype=0,initial_config_scope="F32 hyperparameter/config carrier widened; initial dyadic exact coefficients only",
 arbitrary_binary64_hyperparameter_transport_qualified=False,whole_runtime_qualification=False)
files={"derive.py":(R/"derive.py").read_bytes(),"check_source.py":(R/"check_source.py").read_bytes(),
 "parent-snapshot.json.gz.b64":base64.b64encode(compressed)+b"\n","component-lock.json":enc(components),"focused-unit.hepta":unit}
for n,b in originals.items():files["original/"+n+".hepta"]=b.encode()
for n,b in deps.items():files["dependencies/"+n+".hepta"]=b.encode()
for n in checker_names:files["checkers/"+n]=(R/"checker-basis"/n).read_bytes()
for n,b in generated.items():files["generated/"+n]=b.encode()
math={}
for n,p in (("adam.py","torch/optim/adam.py"),("LerpKernel.cpp","aten/src/ATen/native/cpu/LerpKernel.cpp"),("PointwiseOpsKernel.cpp","aten/src/ATen/native/cpu/PointwiseOpsKernel.cpp"),("Lerp.h","aten/src/ATen/native/Lerp.h")):
 b=(R/"fixed-torch"/n).read_bytes();files["fixed-torch/"+n]=b;math[n]=dict(repository="pytorch/pytorch",ref="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",path=p,**pin(b))
files["fixed-torch/origin.json"]=enc(math)
files["README.md"]=b"""# True F64 parameter and moment candidate

This package is a focused source candidate over the complete actual 7313 runtime
11900931 / 3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc.
It adds eight private HIA functions and changes eight complete integration bodies.
The complete original bodies and every exact inverse are retained.

Adam/AdamW/AMSGrad parameter admission accepts the existing real dtype4 route.
Moment creation and gradient zeroing select the current F64 implementations.
The original F32 element arithmetic survives unchanged behind a whole dispatcher
alias. Step creation still follows the actual default scalar dtype at lazy
initialization; moment dtype follows its parameter independently.

The new element functions use current production binary64 arithmetic and
RMSprop F64 addressing and layout helpers. The initial adapter reads the
unchanged F32 option/config words and widens them; it does not implement or
qualify arbitrary Python binary64 hyperparameter transport or nonexact bias
powers. The first planned numerical matrix uses exactly representable dyadic
hyperparameters, finite dense dtype4 parameters, and the original default-step
transitions. The original16 F32 matrix must also pass unchanged on any new image.

check_source.py restores the complete original root snapshot, checks all 3700
index entries and 76 selected bodies, reproduces every focused output, applies
the unchanged native source/SSA/envelope checkers to the complete focused
module, checks direct callee signatures against actual whole function bodies,
and replays corruption controls. It does not reconstruct the full aggregate,
rerun the seventeen ancestor gates, compile HIA, execute Torch, or grant
numerical qualification. Those are explicit subsequent stages.

Run with Python -I -S -B check_source.py --output /new/report.json.
The output must be outside this closed source package. All source modes are0644.
"""
files["source-lock.json"]=enc(dict(schema="heptatorch.adam-true-f64-parameter.focused-source-lock.v1",files={n:pin(b) for n,b in sorted(files.items())}))
OUT.mkdir(parents=True,exist_ok=False)
for n,b in files.items():
 p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644)
assert SNAP.read_bytes()==raw
print(json.dumps(dict(package=str(OUT),files=len(files),total_bytes=sum(map(len,files.values())),source_lock=pin(files["source-lock.json"]),focused_unit=pin(unit),direct_abi=abi)))
