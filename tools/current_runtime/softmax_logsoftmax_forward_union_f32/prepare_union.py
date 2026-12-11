#!/usr/bin/env python3
"""Prepare exact dual-parent forward union files and verify both inverse chains."""
import hashlib,importlib.util,json,runpy
from pathlib import Path
if not __debug__:raise RuntimeError("prepare refuses optimized Python")
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime";D=T/"softmax_logsoftmax_forward_union_f32"
def sha(x):return hashlib.sha256(x).hexdigest()
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
def dump(path,value):put(path,(json.dumps(value,sort_keys=True,indent=2)+"\n").encode())
s=importlib.util.spec_from_file_location("prepare_union",D/"project.py");m=importlib.util.module_from_spec(s);exec(compile((D/"project.py").read_bytes(),str(D/"project.py"),"exec"),m.__dict__)
primary=(B/"native-source-review-softmax-nan-source-v1/aggregate.hepta").read_bytes()
secondary=Path("/home/qq/heptatorch-work/20261211-1706-logsoftmax-sleef/candidate.hepta").read_bytes()
common=(B/"native-source-review-softmax-reduction-source-v1/aggregate.hepta").read_bytes()
assert sha(primary)==m.PRIMARY and sha(secondary)==m.SECONDARY and sha(common)==m.COMMON
p=m.bodies(primary);s=m.bodies(secondary);o=m.bodies(common)
assert {n for n in o if s[n]!=o[n]}==set(m.CHANGED)
assert {n for n in o if p[n]!=o[n]}=={"softmax_group","softmax_forward_group","native_softmax_sum_lane","native_softmax_sum_avx2"}
result=primary;details=[]
for name in m.CHANGED:
 merged=m.merge_body(o[name],p[name],s[name])
 put(D/"origin"/(name+".hepta"),p[name]);put(D/"secondary"/(name+".hepta"),s[name]);put(D/"common"/(name+".hepta"),o[name]);put(D/(name+".hepta"),merged)
 result=result.replace(p[name],merged,1)
 details.append(dict(function=name,common_sha256=sha(o[name]),primary_sha256=sha(p[name]),secondary_sha256=sha(s[name]),merged_sha256=sha(merged),secondary_replaced_block="b7",secondary_appended_blocks=["log_recompute","log_existing"],primary_preserved_blocks=["b2","b5","norm_reciprocal","norm_multiply"]))
for name in m.ADDED:put(D/(name+".hepta"),s[name]);result+=s[name]
assert len(m.bodies(result))==1242
dump(D/"derivation.json",dict(primary_source_sha256=m.PRIMARY,secondary_source_sha256=m.SECONDARY,common_source_sha256=m.COMMON,source_sha256=sha(result),changed_callers=details,added_helpers=list(m.ADDED),original_primary_functions_unchanged=1239))
parents={}
for key,directory in [("softmax_nan","softmax_lastdim_nan_f32"),("logsum","logsoftmax_lastdim_reduction_f32"),("sleef","logsoftmax_lastdim_sleef_log_f32")]:
 parents[key]=dict(directory=directory,project_sha256=sha((T/directory/"project.py").read_bytes()),contract_sha256=sha((T/directory/"source-contract.json").read_bytes()))
source_files={str(path.relative_to(D)):sha(path.read_bytes()) for path in sorted(D.rglob("*")) if path.is_file()}
dump(D/"source-contract.json",dict(schema="heptatorch.softmax-logsoftmax-forward-union.source.v1",primary_source_sha256=m.PRIMARY,secondary_source_sha256=m.SECONDARY,common_source_sha256=m.COMMON,source_sha256=sha(result),functions=1242,changed_functions=list(m.CHANGED),added_functions=list(m.ADDED),source_files=source_files,parent_modules=parents,full_dual_parent_byte_inverse=True,full_common_byte_inverse=True,native_executed=False,source800_complete_inverse_rerun=False,full_pytorch_rewrite_complete=False))
assert m.construct(primary,secondary)==result
back=m.recover_branches(result)
assert back["primary"]==primary and back["secondary"]==secondary and back["common"]==common
O=B/"native-source-review-forward-union-source-v1";O.mkdir(exist_ok=False)
(O/"aggregate.hepta").write_bytes(result)
report=dict(status="PASS_EXACT_DUAL_PARENT_BLOCK_UNION_SOURCE_ONLY",source_sha256=sha(result),functions=1242,branch_sha256={k:sha(v) for k,v in back.items()},full_dual_parent_inverse=True,full_common_parent_inverse=True,native_executed=False,source800_complete_inverse_rerun=False,full_pytorch_rewrite_complete=False)
dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
