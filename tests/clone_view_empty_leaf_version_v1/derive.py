#!/usr/bin/env python3
"""Derive one bounded empty-view leaf-gradient version successor from exact v12."""
import argparse,hashlib,json,re
from pathlib import Path
PARENT='2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8'
NAME='cloneview2748_chain_backward'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(('blob '+str(len(b))+'\\0').encode()+b).hexdigest())
def need(x,m):
    if not x:raise AssertionError(m)
def encode(v):return (json.dumps(v,sort_keys=True,indent=2)+'\\n').encode()
def function(text,name):
    a=text.index('fn '+name+'(');b=text.index('\\nend\\n',a)+5
    need(text.count('fn '+name+'(')==1,'one complete original function')
    return text[a:b]
def derive(raw):
    need(hashlib.sha256(raw).hexdigest()==PARENT,'whole exact original v12 HIA')
    whole=raw.decode();old=function(whole,NAME);current=old;edits=[]
    def edit(before,after):
        nonlocal current
        need(current.count(before)==1 and after not in current,'one entire expected source substitution')
        current=current.replace(before,after)
        edits.append(dict(before=before,after=after,count=1))
    # This one bit is computed only after the original source/seed/shape validation.
    old_metadata="""  v18:u64 = const() {"value":0}
  v19:bool = compare.eq(v15,v18)
  branch v19 walk(metadata_s,metadata_node,metadata_seed,v17) unsupported(metadata_s)
"""
    new_metadata="""  v18:u64 = const() {"value":0}
  v19:bool = compare.eq(v15,v18)
  metadata_root_pointer:u64 = call(metadata_s,metadata_node) {"function":"dptr"}
  metadata_count_offset:u64 = const() {"value":8}
  metadata_count_address:u64 = int.add.wrap(metadata_root_pointer,metadata_count_offset)
  metadata_root_count:u64 = call(metadata_s,metadata_count_address) {"function":"getw"}
  metadata_root_empty:bool = compare.eq(metadata_root_count,v18)
  branch v19 walk(metadata_s,metadata_node,metadata_seed,v17,metadata_root_empty) unsupported(metadata_s)
"""
    edit(old_metadata,new_metadata)
    blocks=['walk','copy','capture_copy','view','capture_view','view_vjp','consume_view_seed','parent','leaf']
    for block in blocks:
        pattern=re.compile(r'^block '+block+r'\\(([^\\n]*)\\)$',re.M)
        match=pattern.search(current)
        need(match is not None,'complete original block header')
        edit(match.group(0),'block '+block+'('+match.group(1)+','+block+'_root_empty:bool)')
    edges=[
      ('walk','leaf','walk_s,walk_node,walk_seed,walk_floor'),
      ('walk','copy','walk_s,walk_node,walk_seed,walk_floor'),
      ('copy','capture_copy','copy_s,copy_node,copy_seed,copy_floor'),
      ('copy','view','copy_s,copy_node,copy_seed,copy_floor'),
      ('capture_copy','parent','capture_copy_s,capture_copy_node,capture_copy_seed,capture_copy_floor'),
      ('view','capture_view','view_s,view_node,view_seed,view_floor'),
      ('capture_view','view_vjp','capture_view_s,capture_view_node,capture_view_seed,capture_view_floor'),
      ('view_vjp','consume_view_seed','view_vjp_s,view_vjp_node,view_vjp_seed,v35,view_vjp_floor'),
      ('consume_view_seed','parent','consume_view_seed_s,consume_view_seed_node,consume_view_seed_contribution,consume_view_seed_floor'),
      ('parent','walk','parent_s,v44,parent_seed,parent_floor'),
    ]
    for source,target,args in edges:
        edit(target+'('+args+')',target+'('+args+','+source+'_root_empty)')
    edit('  branch v51 consume_leaf_seed(leaf_s,leaf_node,leaf_seed,v49,leaf_floor) zero()',
         '  branch v51 empty_leaf_inspect(leaf_s,leaf_node,leaf_seed,v49,leaf_floor,leaf_root_empty) zero()')
    original_block='block consume_leaf_seed(consume_leaf_seed_s:mutbuf,consume_leaf_seed_node:u64,consume_leaf_seed_seed:u64,consume_leaf_seed_contribution:u64,consume_leaf_seed_floor:u64)'
    new_blocks="""block empty_leaf_inspect(empty_leaf_s:mutbuf,empty_leaf_node:u64,empty_leaf_seed:u64,empty_leaf_gradient:u64,empty_leaf_floor:u64,empty_leaf_root_empty:bool)
  empty_leaf_pointer:u64 = call(empty_leaf_s,empty_leaf_node) {"function":"dptr"}
  empty_leaf_count_offset:u64 = const() {"value":8}
  empty_leaf_count_address:u64 = int.add.wrap(empty_leaf_pointer,empty_leaf_count_offset)
  empty_leaf_count:u64 = call(empty_leaf_s,empty_leaf_count_address) {"function":"getw"}
  empty_leaf_zero:u64 = const() {"value":0}
  empty_leaf_nonempty:bool = compare.gt(empty_leaf_count,empty_leaf_zero)
  empty_leaf_needs_version:bool = bool.and(empty_leaf_root_empty,empty_leaf_nonempty)
  branch empty_leaf_needs_version empty_leaf_bump(empty_leaf_s,empty_leaf_node,empty_leaf_seed,empty_leaf_gradient,empty_leaf_floor) consume_leaf_seed(empty_leaf_s,empty_leaf_node,empty_leaf_seed,empty_leaf_gradient,empty_leaf_floor)
block empty_leaf_bump(empty_bump_s:mutbuf,empty_bump_node:u64,empty_bump_seed:u64,empty_bump_gradient:u64,empty_bump_floor:u64)
  empty_bump_result:u64 = call(empty_bump_s,empty_bump_gradient) {"function":"bump_version"}
  empty_bump_one:u64 = const() {"value":1}
  empty_bump_valid:bool = compare.eq(empty_bump_result,empty_bump_one)
  branch empty_bump_valid consume_leaf_seed(empty_bump_s,empty_bump_node,empty_bump_seed,empty_bump_gradient,empty_bump_floor) zero()
"""
    edit(original_block,new_blocks+original_block)
    inverse=current
    for row in reversed(edits):
        need(inverse.count(row['after'])==1,'one complete inverse edit')
        inverse=inverse.replace(row['after'],row['before'])
    need(inverse==old,'every original complete chain block recovered')
    new=whole.replace(old,current)
    need(new.count(current)==1 and new.replace(current,old)==whole,'entire 9MB HIA inverse')
    need(len(re.findall(r'^fn ',new,re.M))==len(re.findall(r'^fn ',whole,re.M))==2774,'all original2774 functions retained')
    original_functions={m.group(1):m.group(0) for m in re.finditer(r'^fn ([^(]+)\\([^\\n]*\\n.*?^end\\n',whole,re.M|re.S)}
    current_functions={m.group(1):m.group(0) for m in re.finditer(r'^fn ([^(]+)\\([^\\n]*\\n.*?^end\\n',new,re.M|re.S)}
    need(set(original_functions)==set(current_functions) and len(original_functions)==2774,'entire function census')
    changed=[name for name in original_functions if original_functions[name]!=current_functions[name]]
    need(changed==[NAME],'only one admitted clone/view chain function changes')
    return new.encode(),dict(schema='heptatorch.clone-view-empty-leaf-version.source-inverse.v1',
        status='PASS_COMPLETE_SOURCE_INVERSE_ONLY',parent=pin(raw),derived=pin(new.encode()),
        function=NAME,old_function=pin(old.encode()),new_function=pin(current.encode()),edits=edits,
        all2774_function_names_unchanged=True,unchanged_function_count=2773,
        original_admission_and_rollback_branches_retained=True,
        universal_identity_gradient_unchanged=True,old_bound_gradient_not_bumped=True,
        only_new_contribution_after_successful_identity_gradient=True,
        scope=dict(original_root_numel=0,original_leaf_numel_greater_than=0,
                   new_leaf_gradient_first_binding_version=2,other_cases_preserved=True),
        numerical_qualification_claimed=False),old,current
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    raw=a.parent.read_bytes();new,proof,old,current=derive(raw)
    for name,data in [('aggregate.hepta',new),('source-inverse.json',encode(proof)),('old-chain-backward.hepta',old.encode()),('new-chain-backward.hepta',current.encode())]:
        (out/name).write_bytes(data)
    need(a.parent.read_bytes()==raw,'parent unchanged')
    print(json.dumps({k:proof[k] for k in ('status','parent','derived','unchanged_function_count')},sort_keys=True))
if __name__=='__main__':main()

