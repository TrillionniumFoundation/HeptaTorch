#!/usr/bin/env python3
"""Derive ordinary CPU F64 RMSprop from the whole qualified 3542 source.

All original functions are retained verbatim except seven declared integration
points; their complete original bodies remain as aliases. The sixteen original
F32 arithmetic helpers and default-scalar dtype interface are unchanged.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
PARENT={'bytes':11479796,'sha256':'e2585890eb2a43c5ad64e7f37384c2dea48f57c90725b1a0c5adedfebc4fce9d'}
HEADER='hia-asm.v1 hepta.hia.program.v8 rmsprop_parameter_f64_v1\n'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(value,message):
    if not value:raise ValueError(message)
def functions(text):
    matches=list(re.finditer(r'^fn (\w+)\(.*?^end\n',text,re.M|re.S))
    need(len(matches)==len({m[1] for m in matches}),'unique whole source function population')
    return {m[1]:m[0] for m in matches}
def generate(parent):
    raw=Path(parent).read_bytes();need(pin(raw)==PARENT,'entire exact 3542 parent')
    original=functions(raw.decode());need(len(original)==3542,'complete parent population')
    helpers={};updated={};aliases={};derivations=[]
    def transform(text,patches):
        result=text;rows=[]
        for before,after in patches:
            count=result.count(before)
            need(count>0,'present entire source replacement '+before)
            need(before!=after and after not in result,'unambiguous source replacement '+after)
            result=result.replace(before,after)
            rows.append(dict(before=before,after=after,occurrences=count))
        inverse=result
        for row in reversed(rows):
            need(inverse.count(row['after'])==row['occurrences'],'whole inverse occurrence count')
            inverse=inverse.replace(row['after'],row['before'])
        need(inverse==text,'whole source body inverse')
        return result,rows
    def fresh(name):need(name not in original and name not in helpers and name not in aliases,'fresh helper '+name)
    def function(name,args,body):
        fresh(name)
        helpers[name]=f'fn {name}({args}) -> (u64) effects(read,write,trap) entry(start)\nblock start({args})\n'+body.strip('\n')+'\nend\n'
    def clone(source,name,patches=()):
        fresh(name)
        text,rows=transform(original[source],[('fn '+source+'(','fn '+name+'('),*patches])
        helpers[name]=text
        derivations.append(dict(source_function=source,new_function=name,original=pin(original[source].encode()),
            derived=pin(text.encode()),complete_original_function_inverse=True,exact_replacements=rows))
    def change(name,patches):
        text,rows=transform(original[name],patches)
        updated[name]=text;alias='rmsprop_f64_previous_'+name;fresh(alias)
        aliases[alias]=original[name].replace('fn '+name+'(','fn '+alias+'(',1)
        derivations.append(dict(source_function=name,original=pin(original[name].encode()),derived=pin(text.encode()),
            complete_original_alias=alias,complete_original_function_inverse=True,exact_replacements=rows))
    def dispatch(name,args,node_arg,f64,f32):
        parts=[p.split(':')[0] for p in args.split(',')]
        wide_args=','.join('w_'+p+':'+a.split(':')[1] for p,a in zip(parts,args.split(',')))
        old_args=','.join('o_'+p+':'+a.split(':')[1] for p,a in zip(parts,args.split(',')))
        function(name,args,f'''
  dtype:u64 = call(s,{node_arg}) {{"function":"tensor_dtype"}}
  f64:u64 = const() {{"value":4}}
  wide:bool = compare.eq(dtype,f64)
  branch wide selected({','.join(parts)}) previous({','.join(parts)})
block selected({wide_args})
  result:u64 = call({','.join('w_'+p for p in parts)}) {{"function":"{f64}"}}
  ret(result)
block previous({old_args})
  inherited:u64 = call({','.join('o_'+p for p in parts)}) {{"function":"{f32}"}}
  ret(inherited)
''')

    # Mathematical words are IEEE754 binary64; all scalar options remain F64.
    function('rmsprop_f64_math_neg','word:u64','''
  sign:u64 = const() {"value":9223372036854775808}
  negative:u64 = bit.xor(word,sign)
  ret(negative)
''')
    config_before='''  lr32:u64 = call(lr64) {"function":"narrow64"}
  alpha32:u64 = call(alpha64) {"function":"narrow64"}
  weight32:u64 = call(alpha64) {"function":"rmsprop_math_alpha_weight"}
  eps32:u64 = call(eps64) {"function":"narrow64"}
  wd32:u64 = call(wd64) {"function":"narrow64"}
  momentum32:u64 = call(momentum64) {"function":"narrow64"}'''
    config_after='''  lr_bits:u64 = bit.or(lr64,lr64)
  alpha_bits:u64 = bit.or(alpha64,alpha64)
  one_bits:u64 = const() {"value":4607182418800017408}
  weight_bits:u64 = call(one_bits,alpha64) {"function":"sub64"}
  eps_bits:u64 = bit.or(eps64,eps64)
  wd_bits:u64 = bit.or(wd64,wd64)
  momentum_bits:u64 = bit.or(momentum64,momentum64)'''
    config_patches=[(config_before,config_after)]+[(name+'32)',name+'_bits)') for name in ('lr','alpha','weight','eps','wd','momentum')]
    clone('rmsprop_math_config','rmsprop_f64_math_config',config_patches)
    arithmetic={'negf':'rmsprop_f64_math_neg','mulf':'mul64','addf':'add64','subf':'sub64',
                'divf':'div64','fmaf':'native_elu_fma64','sqrtf':'native_f64_sqrt_word'}
    math_names=['gradient','square_avg','grad_avg','denominator','momentum','parameter']
    for tail in math_names:
        source='rmsprop_math_'+tail;patches=[]
        for before,after in arithmetic.items():
            marker='{"function":"'+before+'"}'
            if marker in original[source]:patches.append((marker,'{"function":"'+after+'"}'))
        if tail=='grad_avg':
            patches += [
                ('  magnitude:u64 = call(weight) {"function":"absf"}',
                 '  magnitude_mask:u64 = const() {"value":9223372036854775807}\n  magnitude:u64 = bit.and(weight,magnitude_mask)'),
                ('{"value":1056964608}','{"value":4602678819172646912}'),
                ('  less:u64 = call(magnitude,half) {"function":"ltf"}\n  zero:u64 = const() {"value":0}\n  small:bool = compare.ne(less,zero)',
                 '  small:bool = compare.lt(magnitude,half)'),
                ('{"value":1065353216}','{"value":4607182418800017408}')]
        clone(source,'rmsprop_f64_math_'+tail,patches)

    # Existing public and rankN checks are retained; only the supported real
    # dtype predicate extends from F32 to the explicit pair F32/F64.
    clone('public_f32','owned_rmsprop_real_public',[
        ('  v14:bool = compare.ne(v12,v13)',
         '  valid_dtype:u64 = call(v12) {"function":"runtime_default_scalar_dtype_valid"}\n  v14:bool = compare.eq(valid_dtype,v13)')])
    clone('owned_rankn_adam_public','owned_rmsprop_real_rankn_public',[
        ('{"function":"public_f32"}','{"function":"owned_rmsprop_real_public"}')])
    clone('valid_f32','owned_rmsprop_f64_valid',[
        ('  v11:u64 = const() {"value":0}','  v11:u64 = const() {"value":4}')])
    clone('tgrad','owned_rmsprop_f64_tgrad',[
        ('{"function":"valid_f32"}','{"function":"owned_rmsprop_f64_valid"}')])
    clone('owned_rankn_adam_address','owned_rmsprop_f64_address',[
        ('  width:u64 = const() {"value":4}','  width:u64 = const() {"value":8}')])
    clone('owned_rankn_adam_gradient_value','owned_rmsprop_f64_gradient_value',[
        ('{"function":"owned_optimizer_gradient_value"}','{"function":"owned_rmsprop_f64_tgrad"}'),
        ('{"function":"owned_rankn_adam_address"}','{"function":"owned_rmsprop_f64_address"}'),
        ('  value:u64 = call(as,at) {"function":"get4"}',
         '  value:u64 = call(as,at) {"function":"getw"}')])
    clone('owned_adam_lerp_vector_lane','owned_rmsprop_f64_vector_lane',[
        ('  width:u64 = const() {"value":16}','  width:u64 = const() {"value":8}')])
    clone('owned_rmsprop_optional_address','owned_rmsprop_f64_optional_address',[
        ('{"function":"owned_rankn_adam_address"}','{"function":"owned_rmsprop_f64_address"}')])
    clone('owned_rmsprop_optional_lane','owned_rmsprop_f64_optional_lane',[
        ('{"function":"owned_adam_lerp_vector_lane"}','{"function":"owned_rmsprop_f64_vector_lane"}')])
    clone('owned_rmsprop_value_element','owned_rmsprop_f64_value_element',[
        ('  '+name+':u64 = const() {"value":4}',
         '  '+name+':u64 = const() {"value":8}') for name in ('four','cfour','bfour','ufour')]+[
        ('{"function":"rmsprop_math_'+tail+'"}','{"function":"rmsprop_f64_math_'+tail+'"}') for tail in math_names])
    clone('owned_rmsprop_element','owned_rmsprop_f64_element',[
        ('{"function":"'+before+'"}','{"function":"'+after+'"}') for before,after in (
            ('owned_rankn_adam_address','owned_rmsprop_f64_address'),
            ('owned_rmsprop_optional_address','owned_rmsprop_f64_optional_address'),
            ('owned_rankn_adam_gradient_value','owned_rmsprop_f64_gradient_value'),
            ('owned_rmsprop_optional_lane','owned_rmsprop_f64_optional_lane'),
            ('owned_rmsprop_value_element','owned_rmsprop_f64_value_element'))])

    clone('owned_rankn_adam_previous_new_moment','owned_rmsprop_f64_inline_moment',[
        ('  v8:u64 = call(v0,v3,v5,v6,v7) {"function":"descriptor"}',
         '  f64:u64 = const() {"value":4}\n  v8:u64 = call(v0,v3,v5,v6,v7,f64) {"function":"typed_descriptor"}')])
    clone('owned_rankn_adam_moment','owned_rmsprop_f64_extended_moment',[
        ('  made:u64 = call(ms,mz,mr,mc,mc,mz,mg,mh,mz) {"function":"rankn_make_descriptor"}',
         '  f64:u64 = const() {"value":4}\n  made:u64 = call(ms,f64,mr,mc,mc,mz,mg,mh,mz) {"function":"rankn_make_descriptor"}')])
    clone('owned_adam_new_moment','owned_rmsprop_f64_new_moment',[
        ('{"function":"owned_rankn_adam_moment"}','{"function":"owned_rmsprop_f64_extended_moment"}'),
        ('{"function":"owned_rankn_adam_previous_new_moment"}','{"function":"owned_rmsprop_f64_inline_moment"}')])
    dispatch('owned_rmsprop_parameter_moment','s:mutbuf,node:u64','node',
             'owned_rmsprop_f64_new_moment','owned_adam_new_moment')
    clone('history_member_zero_grad','owned_rmsprop_f64_inline_zero',[
        ('{"function":"valid_f32"}','{"function":"owned_rmsprop_f64_valid"}'),
        ('{"function":"put4"}','{"function":"putw"}')])
    clone('history_member_zero_grad_none','owned_rmsprop_f64_inline_zero_none',[
        ('{"function":"valid_f32"}','{"function":"owned_rmsprop_f64_valid"}')])
    clone('owned_rankn_adam_zero_fill','owned_rmsprop_f64_extended_zero',[
        ('{"function":"owned_rankn_adam_address"}','{"function":"owned_rmsprop_f64_address"}'),
        ('{"function":"put4"}','{"function":"putw"}')])
    clone('owned_rankn_adam_zero','owned_rmsprop_f64_zero',[
        ('{"function":"owned_rankn_adam_zero_fill"}','{"function":"owned_rmsprop_f64_extended_zero"}'),
        ('{"function":"history_member_zero_grad"}','{"function":"owned_rmsprop_f64_inline_zero"}')])
    clone('owned_rankn_adam_zero_none','owned_rmsprop_f64_zero_none',[
        ('{"function":"history_member_zero_grad_none"}','{"function":"owned_rmsprop_f64_inline_zero_none"}')])
    dispatch('owned_rmsprop_parameter_zero','s:mutbuf,node:u64','node','owned_rmsprop_f64_zero','owned_rankn_adam_zero')
    dispatch('owned_rmsprop_parameter_zero_none','s:mutbuf,node:u64','node','owned_rmsprop_f64_zero_none','owned_rankn_adam_zero_none')
    clone('owned_rmsprop_default_config','owned_rmsprop_f64_config',[
        ('  width:u64 = const() {"value":16}','  width:u64 = const() {"value":8}'),
        ('{"function":"rmsprop_math_config"}','{"function":"rmsprop_f64_math_config"}')])
    function('owned_rmsprop_parameter_config','s:mutbuf,group:u64,step_node:u64,parameter:u64','''
  dtype:u64 = call(s,parameter) {"function":"tensor_dtype"}
  f64:u64 = const() {"value":4}
  wide:bool = compare.eq(dtype,f64)
  branch wide selected(s,group,step_node) previous(s,group,step_node)
block selected(ws:mutbuf,wg:u64,wt:u64)
  result:u64 = call(ws,wg,wt) {"function":"owned_rmsprop_f64_config"}
  ret(result)
block previous(os:mutbuf,og:u64,ot:u64)
  inherited:u64 = call(os,og,ot) {"function":"owned_rmsprop_default_config"}
  ret(inherited)
''')

    # Integration changes retain the complete parent functions as exact aliases.
    change('owned_rmsprop_fill_group',[
        ('{"function":"owned_rankn_adam_public"}','{"function":"owned_rmsprop_real_rankn_public"}')])
    change('owned_rmsprop_initialize',[
        ('{"function":"owned_adam_new_moment"}','{"function":"owned_rmsprop_parameter_moment"}')])
    change('owned_rmsprop_audit_entry',[
        ('  v32:bool = compare.ne(v30,v31)',
         '  real_dtype:u64 = call(v30) {"function":"runtime_default_scalar_dtype_valid"}\n  v32:bool = compare.eq(real_dtype,v31)')])
    change('owned_rmsprop_audit_state',[
        ('  v364:bool = compare.ne(v362,v363)', '''  inherited_bad:bool = compare.ne(v362,v363)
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
  v364:bool = bool.or(inherited_bad,dtype_bad)''')])
    change('owned_rmsprop_apply',[
        ('  cfg:u64 = call(us,ug,step_node) {"function":"owned_rmsprop_default_config"}',
         '  cfg:u64 = call(us,ug,step_node,up) {"function":"owned_rmsprop_parameter_config"}')])
    # Use the same complete old element in the F32 arm; no F32 arithmetic edits.
    element_args='s:mutbuf,parameter:u64,square:u64,average:u64,momentum:u64,index:u64,cfg:u64'
    dispatch('owned_rmsprop_parameter_element',element_args,'parameter',
             'owned_rmsprop_f64_element','rmsprop_f64_previous_owned_rmsprop_element')
    element='''fn owned_rmsprop_element(s:mutbuf,parameter:u64,square:u64,average:u64,momentum:u64,index:u64,cfg:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,parameter:u64,square:u64,average:u64,momentum:u64,index:u64,cfg:u64)
  result:u64 = call(s,parameter,square,average,momentum,index,cfg) {"function":"owned_rmsprop_parameter_element"}
  ret(result)
end
'''
    change('owned_rmsprop_element',[(original['owned_rmsprop_element'],element)])
    change('owned_rmsprop_zero',[
        ('{"function":"owned_rankn_adam_zero_none"}','{"function":"owned_rmsprop_parameter_zero_none"}'),
        ('{"function":"owned_rankn_adam_zero"}','{"function":"owned_rmsprop_parameter_zero"}')])
    need(len(updated)==7 and len(aliases)==7,'seven exact integration changes and full aliases')
    return helpers,updated,aliases,derivations
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);a=p.parse_args()
    helpers,changes,aliases,derivations=generate(a.parent)
    for name,text in (('helpers.hepta',HEADER+''.join(helpers.values())),('replacements.hepta',HEADER+''.join(changes.values())),
                      ('aliases.hepta',HEADER+''.join(aliases.values())),('derivations.json',json.dumps(derivations,sort_keys=True,indent=2)+'\n')):
        (HERE/name).write_text(text)
    print(json.dumps(dict(helpers=len(helpers),replacements=len(changes),aliases=len(aliases),functions=3542+len(helpers)+len(aliases))))
if __name__=='__main__':main()
