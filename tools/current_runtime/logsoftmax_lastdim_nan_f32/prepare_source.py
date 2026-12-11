#!/usr/bin/env python3
"""Create a reversible LogSoftmax NaN delta on the exact dual-parent forward union."""
import hashlib,importlib.util,json,shutil
from pathlib import Path
if not __debug__:raise RuntimeError("prepare refuses optimized Python")
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime";D=T/"logsoftmax_lastdim_nan_f32";A=T/"softmax_lastdim_nan_f32"
PARENT="0e7e0c5fab7174169e2dc6708f226c3a8c2a7df0c7e9237487c5551f3c3afe3d"
CHANGED=("softmax_group","softmax_forward_group","native_softmax_last_profile");ADDED=("native_logsoftmax_output_nan",)
def sha(x):return hashlib.sha256(x).hexdigest()
def put(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(x)
def dump(p,x):put(p,(json.dumps(x,sort_keys=True,indent=2)+"\n").encode())
original=(A/"project.py").read_text();project=original
edits=[
('Preserve pinned AVX2 Softmax NaN words without changing global arithmetic.','Preserve pinned AVX2 LogSoftmax NaN words on the exact forward union.'),
('PARENT="4a4b3690548c4d838e5a06f5c18bc4754c21516858ce217931dcd6200fcaf0bf"','PARENT="'+PARENT+'"'),
('PARENT_FUNCTIONS=1235','PARENT_FUNCTIONS=1242'),('FUNCTIONS=1241','FUNCTIONS=1243'),
("CHANGED=('softmax_group', 'softmax_forward_group', 'native_softmax_sum_lane', 'native_softmax_sum_avx2')","CHANGED="+repr(CHANGED)),
("ADDED=('native_softmax_binary_f32', 'native_softmax_last_profile', 'native_softmax_max_nan', 'native_softmax_exp_nan', 'native_softmax_exp_input', 'native_softmax_normalize_nan')","ADDED="+repr(ADDED)),
('heptatorch.softmax-last-axis-avx2-nan.source.v1','heptatorch.logsoftmax-last-axis-avx2-nan.source.v1'),
('complete frozen 1235 parent','complete frozen 1242 parent'),('only four original bodies changed','only three original bodies changed'),
('entire six-helper suffix','entire one-helper suffix'),('original_functions_unchanged=1231','original_functions_unchanged=1239')]
for before,after in edits:
 assert project.count(before)==1,before
 project=project.replace(before,after,1)
inverse=project
for before,after in reversed(edits):
 assert inverse.count(after)==1
 inverse=inverse.replace(after,before,1)
assert inverse==original
put(D/"project.py",project.encode());put(D/"project_origin.py",original.encode())
dump(D/"project-derivation.json",dict(original_sha256=sha(original.encode()),executed_sha256=sha(project.encode()),whole_file_inverse_exact=True,edits=[dict(before=b,after=a) for b,a in edits]))
s=importlib.util.spec_from_file_location("lognan_project",D/"project.py");m=importlib.util.module_from_spec(s);exec(compile(project,str(D/"project.py"),"exec"),m.__dict__)
parent=(B/"native-source-review-forward-union-source-v1/aggregate.hepta").read_bytes();assert sha(parent)==PARENT
old=m.bodies(parent);result=parent
old_sub=b'  v230:u64 = call(v229,v218) {"function":"subf"}\n  v231:u64 = call(v230,v221) {"function":"subf"}\n'
new_sub=b'  v231:u64 = call(v210,v213,v215,v229,v218,v221) {"function":"native_logsoftmax_output_nan"}\n'
details=[]
for name in CHANGED:
 put(D/"origin"/(name+".hepta"),old[name])
 if name in ("softmax_group","softmax_forward_group"):
  assert old[name].count(old_sub)==1
  changed=old[name].replace(old_sub,new_sub,1);put(D/(name+".hepta"),changed)
 else:changed=(D/(name+".hepta")).read_bytes()
 assert result.count(old[name])==1;result=result.replace(old[name],changed,1)
 details.append(dict(function=name,before_sha256=sha(old[name]),after_sha256=sha(changed)))
result+=b"".join((D/(n+".hepta")).read_bytes() for n in ADDED)
assert len(m.bodies(result))==1243
I=B/"native-source-review-logsoftmax-nan-instructions-v1"
for n in ("kernel-record.json","float32-logsoftmax-function.bin","float32-logsoftmax-disassembly.txt"):put(D/"official"/n,(I/n).read_bytes())
put(D/"official/SoftMaxKernel.cpp",(A/"official/SoftMaxKernel.cpp").read_bytes())
dump(D/"derivation.json",dict(parent_source_sha256=PARENT,source_sha256=sha(result),changed=details,added=list(ADDED),last_axis_profile_operations=[20,21],global_arithmetic_unchanged=True,positive_SLEEF_helper_unchanged=True,all_backward_functions_unchanged=True))
files={str(p.relative_to(D)):sha(p.read_bytes()) for p in sorted(D.rglob("*")) if p.is_file()}
U=T/"softmax_logsoftmax_forward_union_f32"
dump(D/"source-contract.json",dict(schema="heptatorch.logsoftmax-last-axis-avx2-nan.source.v1",parent_source_sha256=PARENT,parent_functions=1242,functions=1243,source_sha256=sha(result),changed_functions=list(CHANGED),added_functions=list(ADDED),original_functions_unchanged=1239,source_files=files,parent_directory=U.name,parent_project_sha256=sha((U/"project.py").read_bytes()),parent_contract_sha256=sha((U/"source-contract.json").read_bytes()),global_arithmetic_unchanged=True,positive_SLEEF_helper_unchanged=True,backward_source_unchanged=True,native_executed=False,full_original800_inverse_verified=False,full_pytorch_rewrite_complete=False))
assert m.construct(parent)==result and m.recover_parent(result)==parent
u=importlib.util.spec_from_file_location("union_check",U/"project.py");v=importlib.util.module_from_spec(u);exec(compile((U/"project.py").read_bytes(),str(U/"project.py"),"exec"),v.__dict__);branches=v.recover_branches(parent)
O=B/"native-source-review-logsoftmax-nan-source-v1";O.mkdir(exist_ok=False);(O/"aggregate.hepta").write_bytes(result)
report=dict(status="PASS_LOGSOFTMAX_NAN_SOURCE_INVERSE_ONLY",source_sha256=sha(result),parent_source_sha256=PARENT,functions=1243,full_parent_inverse=True,complete_branch_source_sha256={k:sha(x) for k,x in branches.items()},native_executed=False,source800_complete_inverse_rerun=False,full_pytorch_rewrite_complete=False)
dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
