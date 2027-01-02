#!/usr/bin/env python3
"""Extend only current SGD mode4/5 finite learning-rate admission; preserve numerical inputs."""
import ast,hashlib,json,re
from pathlib import Path
W=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1')
PARENT=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/actual-source-v1/result/package/source82/tools/current_runtime/source/runtime.hepta')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 base=W/'source-v5/patch/PATCH.json';raw=base.read_bytes();assert pin(raw)['sha256']=='506188b48838a5dc1a791bea33a83523eefc35d0478e401aa189e70d1653c0a4'
 parent=PARENT.read_bytes();assert pin(parent)['sha256']=='e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719'
 defs={m.group(1):m.group(0)for m in re.finditer(r'(?ms)^fn ([A-Za-z_][A-Za-z_0-9]*)[^\n]*\n.*?^end\n',parent.decode())}
 name='r56_sgd_shared_call_9_v1';before=defs[name]
 needle='  branch entry_selected selected(entry_a0,entry_a1,entry_a2,entry_a3,entry_a4,entry_a5,entry_a6) other(entry_a0,entry_a1,entry_a2,entry_a3,entry_a4,entry_a5,entry_a6)'
 replacement='''  signed_lr_mask:u64 = const() {"value":9223372036854775807}
  signed_lr_magnitude:u64 = bit.and(entry_a1,signed_lr_mask)
  signed_lr_infinity:u64 = const() {"value":9218868437227405312}
  signed_lr_finite:bool = compare.lt(signed_lr_magnitude,signed_lr_infinity)
  signed_lr_four:u64 = const() {"value":4}
  signed_lr_five:u64 = const() {"value":5}
  signed_lr_mode4:bool = compare.eq(entry_mode,signed_lr_four)
  signed_lr_mode5:bool = compare.eq(entry_mode,signed_lr_five)
  signed_lr_current:bool = bool.or(signed_lr_mode4,signed_lr_mode5)
  signed_lr_selected:bool = bool.and(signed_lr_current,signed_lr_finite)
  signed_lr_validation_word:u64 = select(signed_lr_selected,signed_lr_magnitude,entry_a1)
  branch entry_selected selected(entry_a0,entry_a1,entry_a2,entry_a3,entry_a4,entry_a5,entry_a6) other(entry_a0,signed_lr_validation_word,entry_a2,entry_a3,entry_a4,entry_a5,entry_a6)'''
 assert before.count(needle)==1;after=before.replace(needle,replacement);assert after.count(replacement)==1 and after.replace(replacement,needle)==before
 assert re.findall(r'call\([^\n]+',before)==re.findall(r'call\([^\n]+',after)
 patch=json.loads(raw);patch['changed'][name]=after
 patch['relations'].append(dict(source=name,target=name,before=before,after=after,edits=[dict(before=needle,after=replacement,occurrences=1)]))
 patch['scope']['SGD_mode4_mode5_finite_signed_lr_admission']=True
 patch['scope']['SGD_original_numeric_lr_word_and_other_options_unchanged']=True
 patch['scope']['SGD_legacy_modes2_3_and_nonfinite_lr_admission_unchanged']=True
 out=W/'source-v6/patch';assert not out.exists();out.mkdir(parents=True)
 put(out/'PATCH.json',enc(patch));put(out/(name+'.before.hepta'),before.encode());put(out/(name+'.after.hepta'),after.encode())
 proof=dict(schema='heptatorch.steplr.signed-lr-admission.source.v1',original_patch=pin(raw),parent_runtime=pin(parent),before=before,after=after,edit=dict(before=needle,after=replacement),whole_body_inverse_equal=True,all_call_names_operands_order_unchanged=True,no_new_calls_reads_writes_traps=True,exact_domain='Only modes4/5 and finite binary64 lr words use absolute value for the existing configuration predicate. The configuration caller retains the original signed word for every numerical operation.',other_scalars_flags_nesterov_rule_unchanged=True,old_mode2_mode3_and_all_nonfinite_words_byte_identical_predicate=True,reference=dict(report=pin((W/'actual-signed-reference6-v1/result/REPORT.json').read_bytes()),terminal=pin((W/'actual-signed-reference6-v1/TERMINAL.json').read_bytes())),no_native_VM_Torch_execution=True)
 put(W/'source-v6/COMPLETE_SIGNED_LR_RELATION.json',enc(proof))
 old=(W/'CONSTRUCT_STEPLR113.v5.py').read_text();new=old;edits=[]
 def replace(a,b):
  nonlocal new
  assert new.count(a)==1,(a,new.count(a));new=new.replace(a,b);edits.append(dict(before=a,after=b))
 pr=pin(enc(patch));replace("PATCH_PIN={'bytes': 129443, 'sha256': '506188b48838a5dc1a791bea33a83523eefc35d0478e401aa189e70d1653c0a4'}",'PATCH_PIN='+repr({k:pr[k]for k in ('bytes','sha256')}))
 replace("NAME='current4648-native-steplr-typed-entry-v3'","NAME='current4648-native-steplr-signed-lr-v1'")
 replace("CHANGED={'command','sgd_scalar64_command_v1'}","CHANGED={'command','sgd_scalar64_command_v1','r56_sgd_shared_call_9_v1'}")
 replace("'exact two old and fourteen new bodies'","'exact three old and fourteen new bodies'")
 replace('all4632_other_old_bodies_unchanged=True','all4631_other_old_bodies_unchanged=True')
 replace('existing_SGD_bodies_preserved_beyond_scoped_dispatch=True','existing_SGD_math_bodies_preserved_with_scoped_finite_signed_lr_admission=True')
 assert ast.parse(new);inv=new
 for e in reversed(edits):assert inv.count(e['after'])==1;inv=inv.replace(e['after'],e['before'])
 assert inv==old
 put(W/'CONSTRUCT_STEPLR113.v6.py',new.encode());put(W/'CONSTRUCT_STEPLR113.v6.py.RELATION.json',enc(dict(before=old,after=new,edits=edits,whole_inverse_equal=True)))
 oldrun=(W/'RUN_STEPLR_SOURCE_ONCE.v5.py').read_text();newrun=oldrun;runed=[]
 def rr(a,b):
  nonlocal newrun
  n=newrun.count(a);assert n>0;newrun=newrun.replace(a,b);runed.append(dict(before=a,after=b,occurrences=n))
 rr('CONSTRUCT_STEPLR113.v5.py','CONSTRUCT_STEPLR113.v6.py');rr('source-v5/patch','source-v6/patch');rr('actual-source-v5','actual-source-v6')
 if 'd0c9a8d097e2b8caed0be549379b9d0f5dc6e340a07243c7729bee197c367102'in newrun:rr('d0c9a8d097e2b8caed0be549379b9d0f5dc6e340a07243c7729bee197c367102',pin(new.encode())['sha256'])
 ast.parse(newrun);iv=newrun
 for e in reversed(runed):assert iv.count(e['after'])==e['occurrences'];iv=iv.replace(e['after'],e['before'])
 assert iv==oldrun;put(W/'RUN_STEPLR_SOURCE_ONCE.v6.py',newrun.encode());put(W/'RUN_STEPLR_SOURCE_ONCE.v6.py.RELATION.json',enc(dict(before=oldrun,after=newrun,edits=runed,whole_inverse_equal=True)))
 print(json.dumps(dict(status='PASS_EXACT_SCOPED_SIGNED_LR_SOURCE_PREPARATION',patch=pr,constructor=pin(new.encode()),runner=pin(newrun.encode()))))
if __name__=='__main__':main()
