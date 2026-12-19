#!/usr/bin/env python3
"""Derive an isolated dtype4 Adam/AdamW/AMSGrad candidate from actual7313 functions.

The initial adapter reads unchanged F32 option/config words and widens them.
It does not claim arbitrary Python F64 hyperparameter or bias-power parity.
"""
import argparse,hashlib,json,re
from pathlib import Path
PARENT=dict(bytes=11900931,sha256='3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc')
HEADER='hia-asm.v1 hepta.hia.program.v8 adam_parameter_f64_v1\n'
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def functions(text):
 return {m.group(1):m.group(0) for m in re.finditer(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([^\n]*\)\n.*?^end\n',text,re.M|re.S)}
def generate(directory,actual_index):
 basis={p.stem:p.read_text() for p in directory.glob('*.hepta')};helpers={};changes={};derivations=[]
 def source(name):
  body=basis[name];need(pin(body.encode())==actual_index[name],'whole actual7313 function '+name);return body
 def transform(body,patches):
  out=body;rows=[]
  for before,after in patches:
   n=out.count(before);need(n>0 and before!=after and after not in out,'whole exact unambiguous transformation')
   out=out.replace(before,after);rows.append(dict(before=before,after=after,occurrences=n))
  restored=out
  for r in reversed(rows):
   need(restored.count(r['after'])==r['occurrences'],'complete inverse count');restored=restored.replace(r['after'],r['before'])
  need(restored==body,'complete function byte inverse');return out,rows
 def clone(old,new,patches=()):
  need(new not in actual_index and new not in helpers,'fresh exact helper name')
  before=source(old);after,rows=transform(before,[('fn '+old+'(','fn '+new+'('),*patches]);helpers[new]=after
  derivations.append(dict(kind='clone',source_function=old,new_function=new,before=pin(before.encode()),after=pin(after.encode()),exact_replacements=rows,whole_byte_inverse=True))
 def change(name,patches):
  before=source(name);after,rows=transform(before,patches);changes[name]=after
  derivations.append(dict(kind='replacement',source_function=name,before=pin(before.encode()),after=pin(after.encode()),exact_replacements=rows,whole_byte_inverse=True))
 def add(name,args,body):
  need(name not in actual_index and name not in helpers,'fresh exact helper name')
  helpers[name]='fn '+name+'('+args+') -> (u64) effects(read,write,trap) entry(start)\nblock start('+args+')\n'+body.strip('\n')+'\nend\n'
 # IEEE ordered less-than: NaNs unordered; both zero signs compare equal.
 add('adam_f64_less','a:u64,b:u64',"""
  mask:u64 = const() {"value":9223372036854775807}
  inf:u64 = const() {"value":9218868437227405312}
  sign:u64 = const() {"value":9223372036854775808}
  zero:u64 = const() {"value":0}
  one:u64 = const() {"value":1}
  aa:u64 = bit.and(a,mask)
  bb:u64 = bit.and(b,mask)
  an:bool = compare.gt(aa,inf)
  bn:bool = compare.gt(bb,inf)
  nan:bool = bool.or(an,bn)
  magnitude:u64 = bit.or(aa,bb)
  both_zero:bool = compare.eq(magnitude,zero)
  unordered:bool = bool.or(nan,both_zero)
  sa:u64 = bit.and(a,sign)
  sb:u64 = bit.and(b,sign)
  negative:bool = compare.ne(sa,zero)
  different:bool = compare.ne(sa,sb)
  positive_less:bool = compare.lt(a,b)
  negative_less:bool = compare.gt(a,b)
  same_sign_less:bool = select(negative,negative_less,positive_less)
  less:bool = select(different,negative,same_sign_less)
  permitted:bool = bool.not(unordered)
  answer:bool = bool.and(permitted,less)
  result:u64 = select(answer,one,zero)
  ret(result)
""")
 clone('owned_amsgrad_maximum','adam_f64_maximum',[
  ('{"value":2147483647}','{"value":9223372036854775807}'),
  ('{"value":2139095040}','{"value":9218868437227405312}'),
  ('{"function":"ltf"}','{"function":"adam_f64_less"}')])
 add('adam_f64_gradient','s:mutbuf,parameter:u64,gradient:u64,cfg:u64',"""
  c32:u64 = const() {"value":32}
  decay_at:u64 = int.add.wrap(cfg,c32)
  decay32:u64 = call(s,decay_at) {"function":"getw"}
  decay64:u64 = call(decay32) {"function":"widen32"}
  magnitude:u64 = call(decay32) {"function":"absf"}
  zero:u64 = const() {"value":0}
  one:u64 = const() {"value":1}
  nonzero:bool = compare.ne(magnitude,zero)
  c40:u64 = const() {"value":40}
  scheme_at:u64 = int.add.wrap(cfg,c40)
  scheme:u64 = call(s,scheme_at) {"function":"getw"}
  coupled:bool = compare.eq(scheme,zero)
  enabled:bool = bool.and(nonzero,coupled)
  enabled_word:u64 = select(enabled,one,zero)
  c64:u64 = const() {"value":64}
  maximize_at:u64 = int.add.wrap(cfg,c64)
  maximize:u64 = call(s,maximize_at) {"function":"getw"}
  result:u64 = call(parameter,gradient,decay64,maximize,enabled_word) {"function":"rmsprop_f64_math_gradient"}
  ret(result)
""")
 clone('adam_parameter','adam_f64_parameter',[
  ('  v32:u64 = const() {"value":1065353216}','  v32:u64 = const() {"value":4607182418800017408}'),
  ('  v34:u64 = call(v33,v27) {"function":"mulf"}',
   '  lr64:u64 = call(v33) {"function":"widen32"}\n  decay64:u64 = call(v27) {"function":"widen32"}\n  v34:u64 = call(lr64,decay64) {"function":"mul64"}'),
  ('{"function":"subf"}','{"function":"sub64"}'),
  ('  v36:u64 = call(v25,v35) {"function":"mulf"}','  v36:u64 = call(v25,v35) {"function":"mul64"}')])
 add('adam_f64_lerp_layout','s:mutbuf,parameter:u64,average:u64,index:u64,start_value:u64,end_value:u64,weight:u64',"""
  lane:u64 = call(s,parameter,average,index) {"function":"owned_rmsprop_f64_vector_lane"}
  result:u64 = call(start_value,end_value,weight,lane) {"function":"rmsprop_f64_math_grad_avg"}
  ret(result)
""")
 mapping={'owned_rankn_adam_address':'owned_rmsprop_f64_address','owned_rankn_adam_gradient_value':'owned_rmsprop_f64_gradient_value',
 'owned_adam_gradient':'adam_f64_gradient','owned_adam_lerpf_layout':'adam_f64_lerp_layout','adam_parameter':'adam_f64_parameter',
 'owned_amsgrad_maximum':'adam_f64_maximum','get4':'getw','put4':'putw','subf':'sub64','mulf':'mul64','addf':'add64',
 'divf':'div64','fmaf':'native_elu_fma64','sqrtf':'l9_f64_sqrt_word','negf':'rmsprop_f64_math_neg'}
 for old,new in [('owned_adam_element','adam_f64_element'),('owned_amsgrad_element4','adam_f64_amsgrad_element4')]:
  body=source(old);patches=[]
  for name,address in [('v28','v27'),('v30','v29'),('v44','v43'),('v45','v5'),('v49','v48'),('v53','v52')]:
   before='  '+name+':u64 = call(v0,'+address+') {"function":"getw"}'
   after='  '+name+'_carrier32:u64 = call(v0,'+address+') {"function":"getw"}\n  '+name+':u64 = call('+name+'_carrier32) {"function":"widen32"}'
   patches.append((before,after))
  patches.extend([('  v12:u64 = const() {"value":4}','  v12:u64 = const() {"value":8}'),('{"value":1065353216}','{"value":4607182418800017408}')])
  for old_call,new_call in mapping.items():
   marker='{"function":"'+old_call+'"}'
   for line in body.splitlines():
    if marker in line:patches.append((line,line.replace(marker,'{"function":"'+new_call+'"}')))
  clone(old,new,patches)
 # All dtype4 arithmetic is selected before the old ordinary/AMSGrad dispatcher.
 clone('owned_amsgrad_element','adam_f64_previous_amsgrad_element')
 wrapper="""fn owned_amsgrad_element(w:mutbuf,parameter:u64,average:u64,square:u64,index:u64,cfg:u64,maximum:u64) -> (u64) effects(read,write,trap) entry(start)
block start(w:mutbuf,parameter:u64,average:u64,square:u64,index:u64,cfg:u64,maximum:u64)
  dtype:u64 = call(w,parameter) {"function":"tensor_dtype"}
  four:u64 = const() {"value":4}
  wide:bool = compare.eq(dtype,four)
  branch wide choose(w,parameter,average,square,index,cfg,maximum) previous(w,parameter,average,square,index,cfg,maximum)
block previous(ps:mutbuf,pp:u64,pm:u64,pv:u64,pi:u64,pc:u64,px:u64)
  original:u64 = call(ps,pp,pm,pv,pi,pc,px) {"function":"adam_f64_previous_amsgrad_element"}
  ret(original)
block choose(cs:mutbuf,cp:u64,cm:u64,cv:u64,ci:u64,cc:u64,cx:u64)
  zero:u64 = const() {"value":0}
  ams:bool = compare.ne(cx,zero)
  branch ams maximum(cs,cp,cm,cv,ci,cc,cx) ordinary(cs,cp,cm,cv,ci,cc)
block maximum(ms:mutbuf,mp:u64,mm:u64,mv:u64,mi:u64,mc:u64,mx:u64)
  updated_maximum:u64 = call(ms,mp,mm,mv,mi,mc,mx) {"function":"adam_f64_amsgrad_element4"}
  ret(updated_maximum)
block ordinary(os:mutbuf,op:u64,om:u64,ov:u64,oi:u64,oc:u64)
  updated_ordinary:u64 = call(os,op,om,ov,oi,oc) {"function":"adam_f64_element"}
  ret(updated_ordinary)
end
"""
 change('owned_amsgrad_element',[(source('owned_amsgrad_element'),wrapper)])
 change('owned_adam_fill_group',[('{"function":"owned_rankn_adam_public"}','{"function":"owned_rmsprop_real_rankn_public"}')])
 for name in ('owned_adam_initialize','owned_amsgrad_initialize4'):
  change(name,[('{"function":"owned_adam_new_moment"}','{"function":"owned_rmsprop_parameter_moment"}')])
 change('owned_adam_zero',[('{"function":"owned_rankn_adam_zero_none"}','{"function":"owned_rmsprop_parameter_zero_none"}'),('{"function":"owned_rankn_adam_zero"}','{"function":"owned_rmsprop_parameter_zero"}')])
 change('owned_adam_audit_entry',[('  v32:bool = compare.ne(v30,v31)','  real_dtype:u64 = call(v30) {"function":"runtime_default_scalar_dtype_valid"}\n  v32:bool = compare.eq(real_dtype,v31)')])
 dtype_check="""  inherited_bad:bool = compare.ne(v362,v363)
  state_dtype:u64 = call(v353,v358) {"function":"tensor_dtype"}
  dtype_offset:u64 = const() {"value":576}
  parameter_dtype_at:u64 = int.add.wrap(v355,dtype_offset)
  parameter_dtype:u64 = call(v353,parameter_dtype_at) {"function":"getw"}
  moment_matches:bool = compare.eq(state_dtype,parameter_dtype)
  scalar_valid:u64 = call(state_dtype) {"function":"runtime_default_scalar_dtype_valid"}
  scalar_matches:bool = compare.ne(scalar_valid,v363)
  is_step:bool = compare.eq(v357,v363)
  dtype_matches:bool = select(is_step,scalar_matches,moment_matches)
  dtype_bad:bool = bool.not(dtype_matches)
  v364:bool = bool.or(inherited_bad,dtype_bad)"""
 for name in ('owned_amsgrad_audit_state3','owned_amsgrad_audit_state4'):
  change(name,[('  v364:bool = compare.ne(v362,v363)',dtype_check)])
 need(len(helpers)==8 and len(changes)==8,'exact eight new functions and eight changed integration bodies')
 need('owned_adam_config' not in changes and 'owned_adam_element' not in changes and 'owned_amsgrad_element4' not in changes,'original config and both corrected F32 tails untouched')
 return helpers,changes,derivations,{name:source(name) for name in sorted({r['source_function'] for r in derivations})}
def produce(function_directory,snapshot_raw):
 snapshot=json.loads(snapshot_raw);need(snapshot['source']==PARENT and snapshot['function_count']==3700,'exact complete current-parent index')
 helpers,changes,derivations,originals=generate(function_directory,snapshot['whole_function_index'])
 files=dict([('helpers.hepta',HEADER+''.join(helpers.values())),('replacements.hepta',HEADER+''.join(changes.values())),('originals.hepta',HEADER+''.join(originals.values())),('derivations.json',json.dumps(derivations,sort_keys=True,indent=2)+'\n')])
 calls={callee for text in list(helpers.values())+list(changes.values()) for callee in re.findall(r'"function":"([^"]+)"',text)}
 need(calls<=set(snapshot['whole_function_index'])|set(helpers),'every actual production callee or explicit new helper exists')
 report=dict(status='SOURCE_ONLY_ADAM_TRUE_F64_PARAMETER_CANDIDATE',parent=PARENT,parent_snapshot=pin(snapshot_raw),source_function_count=3700,new_function_count=8,successor_function_count=3708,changed_functions=sorted(changes),new_functions=sorted(helpers),derivations=derivations,all_whole_inverse_checks_passed=True,all_callees_in_actual_parent_or_new_helpers=True,original_config_and_option_wire_unchanged=True,original_corrected_F32_tails_unchanged=True,initial_config_scope='F32 carrier widened to F64; only exact binary hyperparameters and unchanged original bias domain',true_F64_parameter_native_qualified=False,full_precision_hyperparameter_qualified=False,whole_PyTorch_rewrite_complete=False)
 files['source-report.json']=json.dumps(report,sort_keys=True,indent=2)+'\n'
 return files,report
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--functions',type=Path,required=True);p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 files,report=produce(a.functions,a.snapshot.read_bytes());a.output.mkdir(parents=True,exist_ok=False)
 for label,data in files.items():
  (a.output/label).write_text(data);(a.output/label).chmod(0o644)
 print(json.dumps({k:report[k] for k in ('status','successor_function_count','changed_functions','new_functions')}))
if __name__=='__main__':main()
