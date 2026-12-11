import hashlib,json,re
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
F=R/"tools/current_runtime/softmax_lastdim_reduction_f32_forward_qualification"
S=R/"tools/current_runtime/softmax_lastdim_reduction_f32"
H=R/"tools/current_runtime/logsoftmax_lastdim_reduction_f32"
O=Path("/home/qq/heptatorch-work/20261211-1706-logsoftmax")
pins={"fixture.py":"29aec0fc4056b8bd400d9dd9e2820883f18b50c7ed794572143bd017647fb5c8","prepare_reference.py":"d7462665410609f4f0917a30bc1512d1eaa455bd89da15eeec4b3f6fac1c8b76","qualify_native.py":"2348cbfe584e938c7ce62238538c880f71e6ff4b510bd153dd53e17e88c347c6","native_driver.hepta":"16f8ee8ba335904b2eabe60f16ef5a112ab10fbaa45239642e94178732211c9f"}
sha=lambda b:hashlib.sha256(b).hexdigest()
original={}
for name,pin in pins.items():
 raw=(F/name).read_bytes();assert sha(raw)==pin,(name,sha(raw));original[name]=raw
project_raw=(S/"project.py").read_bytes()
assert sha(project_raw)=="cfc8d3a3bc5a22346c72668f385f7befd46f9b422370fcaae72e9cd23cb664b7"
namespace={"__file__":str(S/"project.py"),"__name__":"frozen_finite_reduction"}
exec(compile(project_raw,str(S/"project.py"),"exec"),namespace)
grandparent=namespace["read"](B/"softmax-normalization-draft-v1/aggregate.hepta",namespace["PARENT"])
parent=namespace["construct"](grandparent);assert namespace["recover_parent"](parent)==grandparent
assert sha(parent)=="4a4b3690548c4d838e5a06f5c18bc4754c21516858ce217931dcd6200fcaf0bf"
H.mkdir(exist_ok=False);O.mkdir(exist_ok=False);(H/"origin").mkdir();(H/"derivation").mkdir()
for name,raw in original.items():(H/"derivation"/name).write_bytes(raw)
(H/"derivation"/"project.py").write_bytes(project_raw)
(O/"parent.hepta").write_bytes(parent)
defs=namespace["bodies"](parent);candidate=parent
for name in ("softmax_group","softmax_forward_group"):
 old=defs[name];text=old.decode();extra=name=="softmax_forward_group"
 args=["v114","v115","v116","v117","v118","v119","v120","v121","v122","v124"]
 if extra:args.append("forward_operation_b7")
 target='  v138:u64 = call(v124) {"function":"logf"}\n  jump b9('+",".join(args[:10]+["v138"]+args[10:])+")"
 assert text.count(target)==1,(name,target)
 code='''  log_rank:u64 = call(v114,v117) {"function":"getw"}
  log_one:u64 = const() {"value":1}
  log_after:u64 = int.add.wrap(v119,log_one)
  log_last:bool = compare.eq(log_after,log_rank)
  branch log_last log_recompute('''+",".join(args)+") log_existing("+",".join(args)+")"
 blocks=[]
 for prefix,label,recompute in (("lr","log_recompute",True),("le","log_existing",False)):
  aa=[prefix+str(i) for i in range(len(args))]
  blocks.append("block "+label+"("+",".join(v+(":mutbuf" if i==0 else ":u64") for i,v in enumerate(aa))+")")
  if recompute:
   blocks += ['  lr_zero:u64 = const() {"value":0}','  lr_four:u64 = const() {"value":4}','  lr_index:u64 = call(lr0,lr1,lr5,lr2,lr_zero) {"function":"soft_index"}','  lr_offset:u64 = int.mul.wrap(lr_index,lr_four)','  lr_base:u64 = int.add.wrap(lr7,lr_offset)','  lr_sum:u64 = call(lr0,lr_base,lr6) {"function":"native_softmax_sum_avx2"}','  lr_log:u64 = call(lr_sum) {"function":"logf"}','  jump b9('+",".join(aa[:9]+["lr_sum","lr_log"]+aa[10:])+")"]
  else:blocks += ['  le_log:u64 = call(le9) {"function":"logf"}','  jump b9('+",".join(aa[:10]+["le_log"]+aa[10:])+")"]
 assert text.endswith("end\n")
 new=(text.replace(target,code,1)[:-4]+"\n".join(blocks)+"\nend\n").encode()
 (H/"origin"/(name+".hepta")).write_bytes(old);(H/(name+".hepta")).write_bytes(new)
 assert candidate.count(old)==1;candidate=candidate.replace(old,new,1)
newdefs=namespace["bodies"](candidate)
assert len(newdefs)==1235 and {n for n in defs if newdefs[n]!=defs[n]}=={"softmax_group","softmax_forward_group"}
project=project_raw.decode()
replacements=[
('Add the fixed AVX2 last-axis Softmax reduction order to frozen 1233 HIA.','Apply AVX2-order exponent summation to the frozen last-axis LogSoftmax path.'),
('PARENT="da2a9974906d5ffb55d370ad96796ab2a11c53c12420ced7e8693f4e53ef34c9"','PARENT="4a4b3690548c4d838e5a06f5c18bc4754c21516858ce217931dcd6200fcaf0bf"'),
('PARENT_FUNCTIONS=1233','PARENT_FUNCTIONS=1235'),
('ADDED=("native_softmax_sum_lane","native_softmax_sum_avx2")','ADDED=()'),
('heptatorch.softmax-last-axis-avx2-reduction.source.v1','heptatorch.logsoftmax-last-axis-reduction.source.v1'),
('original=candidate[:-len(suffix)]','original=candidate if not suffix else candidate[:-len(suffix)]'),
('complete frozen 1233 parent','complete frozen 1235 parent'),
('entire two-helper suffix','entire declared helper suffix'),
('original_functions_unchanged=1231','original_functions_unchanged=1233')]
for before,after in replacements:
 assert project.count(before)==1,(before,project.count(before));project=project.replace(before,after,1)
(H/"project.py").write_text(project)
source_files={str(p.relative_to(H)):sha(p.read_bytes()) for p in list((H/"origin").glob("*.hepta"))+list(H.glob("*.hepta"))+[H/"project.py"]}
contract=dict(schema="heptatorch.logsoftmax-last-axis-reduction.source.v1",parent_source_sha256=sha(parent),source_sha256=sha(candidate),functions=1235,parent_functions=1235,changed_functions=["softmax_group","softmax_forward_group"],added_functions=[],original_functions_unchanged=1233,source_files=source_files,softmax_and_nonlast_source_paths_unchanged=True,native_executed=False,full_pytorch_rewrite_complete=False)
(H/"source-contract.json").write_text(json.dumps(contract,sort_keys=True,indent=2)+"\n")
n={"__file__":str(H/"project.py"),"__name__":"new_project"};exec(compile(project,str(H/"project.py"),"exec"),n)
assert n["construct"](parent)==candidate and n["recover_parent"](candidate)==parent
(O/"candidate.hepta").write_bytes(candidate)
fixture=original["fixture.py"].decode();assert fixture.count("else 20")==1 and fixture.count("mode,group,2,1,20,len(state)")==1
fixture=fixture.replace("else 20","else 21").replace("mode,group,2,1,20,len(state)","mode,group,2,1,21,len(state)")
(H/"fixture.py").write_text(fixture)
driver=original["native_driver.hepta"].decode();assert driver.count('fop:u64 = const() {"value":20}')==1
driver=driver.replace('fop:u64 = const() {"value":20}','fop:u64 = const() {"value":21}')
(H/"native_driver.hepta").write_text(driver)
reference=original["prepare_reference.py"].decode().replace("torch.softmax","torch.log_softmax").replace("TORCH_SOFTMAX","TORCH_LOGSOFTMAX").replace("torch_softmax_row_words","torch_logsoftmax_row_words").replace("actual_softmax_boundary","actual_logsoftmax_boundary")
(H/"prepare_reference.py").write_text(reference)
q=original["qualify_native.py"].decode().replace('H.parent/"softmax_lastdim_reduction_f32/project.py"','H/"project.py"').replace('B/"softmax-normalization-draft-v1/aggregate.hepta"','Path("/home/qq/heptatorch-work/20261211-1706-logsoftmax/parent.hepta")').replace("TORCH_SOFTMAX","TORCH_LOGSOFTMAX")
q=q.replace('  assert versions["candidate"]["finite_regression_exact_cases"]==45\n  assert versions["parent"]["finite_regression_exact_cases"]<45\n','')
q=q.replace('PASS_NATIVE_FORWARD_FINITE_WITH_ACTUAL_SOFTMAX_BOUNDARY_BIT_DIFFERENCES','OBSERVED_NATIVE_LOGSOFTMAX_FORWARD_CANDIDATE')
q=q.replace('candidate_finite_regression_exact=45','candidate_finite_regression_exact=versions["candidate"]["finite_regression_exact_cases"]')
(H/"observe_native.py").write_text(q)
for p in H.rglob("*.py"):compile(p.read_bytes(),str(p),"exec")
derivation=dict(parent_fixture_files=pins,original_project_sha256=sha(project_raw),project_replacements=replacements,created_files={str(p.relative_to(H)):sha(p.read_bytes()) for p in H.rglob("*") if p.is_file()},source=contract,qualification_operation_changed_from_softmax_to_logsoftmax=True,observation_does_not_assert_numerical_success=True)
(H/"derivation.json").write_text(json.dumps(derivation,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":"PREPARED_LOGSOFTMAX_SUCCESSOR_AND_ACTUAL_REFERENCE_RUNNERS","directory":str(H),"workspace":str(O),"source_sha256":sha(candidate),"functions":len(newdefs),"parent_inverse":True,"native_executed":False},sort_keys=True),flush=True)
