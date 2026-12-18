#!/usr/bin/env python3
"""Owned F32 Adam/AMSGrad rankn: exact qualified 3427 parent, real HIA only."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT={"bytes":11188689,"sha256":"e3727544e7035d1ef4966da56a7b646eb84a2a1edf90f6508436c2ceea2ec6cf"}
CHECKER={"bytes":10383,"sha256":"04d3a17bb0352edfdf0dfdd736e9bc50736a0122a3b74adb218c8b475c240ae3"}
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def checker():
    p=HERE/'basis-checker.py';assert pin(p.read_bytes())==CHECKER
    spec=importlib.util.spec_from_file_location('owned_rankn_frozen_checker',p)
    c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c);return c
def rank_dispatch(name,low,high):
    return f'''fn {name}(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  pointer:u64 = call(s,node) {{"function":"dptr"}}
  rank:u64 = call(s,pointer) {{"function":"getw"}}
  four:u64 = const() {{"value":4}}
  high:bool = compare.gt(rank,four)
  branch high extended(s,node) previous(s,node)
block extended(es:mutbuf,en:u64)
  extended_result:u64 = call(es,en) {{"function":"{high}"}}
  ret(extended_result)
block previous(ps:mutbuf,pn:u64)
  inherited:u64 = call(ps,pn) {{"function":"{low}"}}
  ret(inherited)
end

'''
def fallback(name,prior,extra):
    return f'''fn {name}(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  inherited:u64 = call(s,node) {{"function":"{prior}"}}
  one:u64 = const() {{"value":1}}
  accepted:bool = compare.eq(inherited,one)
  branch accepted done(one) extended(s,node)
block extended(es:mutbuf,en:u64)
  additional:u64 = call(es,en) {{"function":"{extra}"}}
  ret(additional)
block done(result:u64)
  ret(result)
end

'''
def compose(parent):
    raw=parent.read_bytes();assert pin(raw)==PARENT,'entire qualified 3427 parent'
    c=checker();text=raw.decode();original=c.functions(text);assert len(original)==3427
    changed=dict(original);added=c.functions((HERE/'helpers.hepta').read_text());edits=[]
    def add(name,body):
        assert name not in changed and name not in added,name;added[name]=body.rstrip()+'\n'
    def renamed(name,target):return c.once(original[name],'fn '+name+'(','fn '+target+'(')
    def edit(name,before,after):
        changed[name]=c.once(changed[name],before,after)
        edits.append({'function':name,'before':before,'after':after})
    def replace_body(name,body):
        assert changed[name]==original[name];changed[name]=body.rstrip()+'\n'
        edits.append({'function':name,'complete_body_replacement':True})
    geometry=renamed('ranknmmad3128_geometry','owned_rankn_adam_geometry')
    geometry=c.once(geometry,'  v210:u64 = bit.or(v206,v209)','  v210:u64 = bit.or(v206,v150)')
    add('owned_rankn_adam_geometry',geometry)
    basic=renamed('ranknmmad3128_basic','owned_rankn_adam_basic')
    basic=c.once(basic,'"function":"ranknmmad3128_geometry"','"function":"owned_rankn_adam_geometry"')
    basic=c.once(basic,'  v53:u64 = bit.or(v49,v52)','  v53:u64 = bit.or(v49,v9)')
    basic=c.once(basic,'  v57:u64 = bit.or(v53,v56)','  v57:u64 = bit.or(v53,v9)')
    basic=c.once(basic,'  v270:u64 = select(v267,v268,v269)',
      '  owned_counts:u64 = call(metadata_s,v4) {"function":"owned_rankn_adam_counts"}\n'
      '  owned_exact:bool = compare.eq(owned_counts,v268)\n'
      '  owned_accepted:bool = bool.and(v267,owned_exact)\n'
      '  v270:u64 = select(owned_accepted,v268,v269)')
    add('owned_rankn_adam_basic',basic)
    leaf=renamed('ranknmmad3128_leaf','owned_rankn_adam_leaf')
    leaf=c.once(leaf,'"function":"ranknmmad3128_basic"','"function":"owned_rankn_adam_basic"')
    leaf=c.once(leaf,'  v55:bool = compare.eq(v51,v54)',
      '  owned_private_offset:u64 = const() {"value":312}\n'
      '  owned_private_at:u64 = int.add.wrap(v4,owned_private_offset)\n'
      '  owned_private:u64 = call(state_s,owned_private_at) {"function":"getw"}\n'
      '  owned_total:u64 = int.add.wrap(v54,owned_private)\n'
      '  v55:bool = compare.eq(v51,owned_total)')
    add('owned_rankn_adam_leaf',leaf)
    plain=renamed('ranknmmad3128_plain','owned_rankn_adam_plain')
    plain=c.once(plain,'"function":"ranknmmad3128_basic"','"function":"owned_rankn_adam_basic"')
    add('owned_rankn_adam_plain',plain)
    for name in ['ranknmmad3128_leaf','ranknmmad3128_any','rankn_descriptor_valid']:
        prior='owned_rankn_adam_previous_'+name
        add(prior,renamed(name,prior))
        extra='owned_rankn_adam_leaf' if name=='ranknmmad3128_leaf' else 'owned_rankn_adam_any'
        replace_body(name,fallback(name,prior,extra))
    prior='owned_rankn_adam_previous_private_tensor'
    add(prior,renamed('private_tensor',prior))
    replace_body('private_tensor','''fn private_tensor(s:mutbuf,node:u64,inc:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64,inc:u64)
  inherited:u64 = call(s,node,inc) {"function":"owned_rankn_adam_previous_private_tensor"}
  zero:u64 = const() {"value":0}
  accepted:bool = compare.ne(inherited,zero)
  branch accepted done(inherited) identity(s,node,inc)
block identity(is:mutbuf,inode:u64,ii:u64)
  physical:u64 = call(is,inode,ii) {"function":"rankn_previous_private_tensor"}
  identity_zero:u64 = const() {"value":0}
  live:bool = compare.ne(physical,identity_zero)
  branch live extended(is,inode,physical) done(identity_zero)
block extended(es:mutbuf,en:u64,ep:u64)
  structural:u64 = call(es,en) {"function":"owned_rankn_adam_any"}
  one:u64 = const() {"value":1}
  valid:bool = compare.eq(structural,one)
  empty:u64 = const() {"value":0}
  result:u64 = select(valid,ep,empty)
  ret(result)
block done(value:u64)
  ret(value)
end

''')
    for old,new in [('rankn_shape_base','owned_rankn_adam_shape_pointer'),('rankn_stride_base','owned_rankn_adam_stride_pointer')]:
        body=renamed(old,new)
        body=c.once(body,'  v1:u64 = call(s,node) {"function":"dptr"}\n','')
        body=body.replace('call(s,v1)','call(s,node)').replace('inline(s,v1)','inline(s,node)').replace('extended(s,v1,v2)','extended(s,node,v2)')
        add(new,body)
    for n in ['owned_adam_element','owned_amsgrad_element4']:
        # Every addressing call, and only those calls; arithmetic stays byte-identical.
        for old,new in [('taddr','owned_rankn_adam_address'),('owned_optimizer_gradient_value','owned_rankn_adam_gradient_value')]:
            before='"function":"'+old+'"';after='"function":"'+new+'"'
            occurrences=changed[n].count(before);assert occurrences==(3 if n=='owned_adam_element' else 4) if old=='taddr' else occurrences==1
            changed[n]=changed[n].replace(before,after);edits.append({'function':n,'before':before,'after':after,'occurrences':occurrences})
    edit('owned_adam_fill_group','"function":"public_f32"','"function":"owned_rankn_adam_public"')
    prior='owned_rankn_adam_previous_new_moment';add(prior,renamed('owned_adam_new_moment',prior))
    replace_body('owned_adam_new_moment',rank_dispatch('owned_adam_new_moment',prior,'owned_rankn_adam_moment'))
    add('owned_rankn_adam_zero_none',rank_dispatch('owned_rankn_adam_zero_none','history_member_zero_grad_none','ranknmmad3128_grad_clear'))
    add('owned_rankn_adam_zero',rank_dispatch('owned_rankn_adam_zero','history_member_zero_grad','owned_rankn_adam_zero_fill'))
    for old,new in [('history_member_zero_grad_none','owned_rankn_adam_zero_none'),('history_member_zero_grad','owned_rankn_adam_zero')]:
        edit('owned_adam_zero','"function":"'+old+'"','"function":"'+new+'"')
    add('owned_rankn_adam_publish',rank_dispatch('owned_rankn_adam_publish','publish_tensor','ranknmmad3128_publish'))
    publish_before='"function":"publish_tensor"';publish_after='"function":"owned_rankn_adam_publish"'
    assert changed['owned_adam_command'].count(publish_before)==2
    changed['owned_adam_command']=changed['owned_adam_command'].replace(publish_before,publish_after)
    edits.append({'function':'owned_adam_command','before':publish_before,'after':publish_after,'occurrences':2})
    for name in ['owned_amsgrad_audit_state3','owned_amsgrad_audit_state4']:
        edit(name,'  v323:u64 = int.add.wrap(v311,v322)','  v323:u64 = call(v304,v311) {"function":"owned_rankn_adam_shape_pointer"}')
        edit(name,'  v328:u64 = int.add.wrap(v306,v322)','  v328:u64 = call(v304,v306) {"function":"owned_rankn_adam_shape_pointer"}')
    edit('owned_adam_lerp_coordinate','  shapes:u64 = int.add.wrap(dd,d_96)','  shapes:u64 = call(dw,dd) {"function":"owned_rankn_adam_shape_pointer"}')
    edit('owned_adam_lerp_coordinate','  c_shapes:u64 = int.add.wrap(cd,c_96)','  c_shapes:u64 = call(cw,cd) {"function":"owned_rankn_adam_shape_pointer"}')
    edit('owned_adam_lerp_vector_lane','"function":"gradient_binding"','"function":"owned_rankn_adam_binding"')
    edit('owned_adam_lerp_vector_lane','  shapes:u64 = int.add.wrap(id,shape_base)','  shapes:u64 = call(iw,id) {"function":"owned_rankn_adam_shape_pointer"}')
    edit('owned_adam_lerp_vector_lane','  asbase:u64 = int.add.wrap(td,stride_base)','  asbase:u64 = call(tw,td) {"function":"owned_rankn_adam_stride_pointer"}')
    edit('owned_adam_lerp_vector_lane','  gsbase:u64 = int.add.wrap(tg,stride_base)','  gsbase:u64 = call(tw,tg) {"function":"owned_rankn_adam_stride_pointer"}')
    assert not set(original)&set(added)
    replaced={n for n in original if changed[n]!=original[n]};changed.update(added)
    c.verify_hia(changed,set(added)|replaced)
    actual=c.FUNCTION.sub(lambda m:changed[m[2]],text)+''.join(added.values())
    inverse=c.FUNCTION.sub(lambda m:original.get(m[2],''),actual)
    assert inverse==text,'entire parent byte inverse'
    assert len(c.functions(actual))==len(original)+len(added)
    for n in set(original)-replaced:assert changed[n]==original[n]
    report={'schema':'heptatorch.owned-rankn-adam3427.source.v1','status':'PASS_SOURCE_STRUCTURE_ONLY',
      'parent':PARENT,'source':pin(actual.encode()),'functions':len(changed),'preserved_functions':len(original)-len(replaced),
      'added_functions':list(added),'replaced_functions':sorted(replaced),'edits':edits,'whole_parent_byte_inverse':True,
      'domain':'CPU F32, existing structurally valid rank 5..64 trainable leaves with non-overlapping separable layout; existing descriptor count cap 16777216; low ranks unchanged',
      'preserved_contract':['96-byte state entries','3/4 Tensor state masks 14/30','scalar step','original arithmetic and signed-zero scalar/tail refinement','original optimizer reference census and ownership equality','generic low-rank public_node/valid/taddr/descriptor guards'],
      'source_inputs':{n:pin((HERE/n).read_bytes()) for n in ['compose.py','helpers.hepta','basis-checker.py']},
      'changed_functions':{n:{'before':pin(original[n].encode()) if n in original else None,'after':pin(changed[n].encode())} for n in sorted(replaced|set(added))},
      'native_compilation_executed':False,'numerical_tests_executed':False,'full_pytorch_rewrite_complete':False}
    delta='hia-asm.v1 hepta.hia.program.v8 owned_rankn_adam3427_overlay\n'+''.join(changed[n] for n in changed if n in replaced or n in added)
    return actual,delta,report,{n:original[n] for n in sorted(replaced)}
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    text,delta,report,before=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'aggregate.hepta').write_text(text);(a.output/'overlay.hepta').write_text(delta)
    (a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    (a.output/'complete-original-bodies.json').write_text(json.dumps(before,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['status','source','functions','preserved_functions']}),flush=True)
if __name__=='__main__':main()
