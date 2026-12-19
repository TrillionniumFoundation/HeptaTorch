#!/usr/bin/env python3
"""Enable ordinary F64 leaf views without weakening the existing AD validators."""
import argparse,hashlib,importlib.util,json,re
from pathlib import Path
PARENT=dict(bytes=12464498,sha256='73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859')
DELTA_BEFORE={'leaf_requires_grad': {'bytes': 1550, 'sha256': '6920fee62f526571e907e2d8b529d3381551ed375a29a89850a92fe0b3f5fe64'}, 'to_view_audit': {'bytes': 7756, 'sha256': 'd6dfce458a4dd3ff6fbb8f5b1d3cba55aaa150f13d19492512a129caf9a3dba4'}, 'typedclone2711_previous_tensor_row_release': {'bytes': 4931, 'sha256': '1ef8788d6e201f6b52b16b52f4ad08cd8d0d062bd2496b257151f94643aa3b0c'}}
DELTA_AFTER={'leaf_requires_grad': {'bytes': 2478, 'sha256': '66845646bb9647451ba6539429b51fa3fff22fc5e9a49c23700e78e277fad711'}, 'to_view_audit': {'bytes': 8135, 'sha256': '0a9f8b867d0d0b5b2798d8b1b1a967d2fe41714068a71195d34c59d91cab7bfd'}, 'typedclone2711_previous_tensor_row_release': {'bytes': 5210, 'sha256': 'fce1be7ed44f8e695935e8b5f26cdcc4abdd09c9011606eae2870dc781928b93'}, 'f64leafview_apply_v1': {'bytes': 1427, 'sha256': '7e0acb90fafe7816d446ef59421151fdd922b82bd28a213d8c3ed918ca206f09'}, 'f64leafview_plain_state_v1': {'bytes': 13758, 'sha256': '90c4640a6411c094686a214ec742b3911ebee00feb16cbce07c99c879107b2e1'}, 'f64leafview_previous_requires_v1': {'bytes': 1564, 'sha256': 'b97dbb39a05ab47ea8bfe30c353c8ef576db142a6dbdcfc385a0410a683d1ef2'}, 'f64leafview_valid_v1': {'bytes': 3052, 'sha256': '4e4cb98257a77d68556b1c3597a9eacf38d3c59c95186dc5204f1bdfd453a5b7'}}
CHECKERS={'basis-dense-builder.py': {'bytes': 18770, 'sha256': '46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71'}, 'basis-source-checker.py': {'bytes': 9493, 'sha256': '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'}, 'basis-ssa-slot-checker.py': {'bytes': 3762, 'sha256': '512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7'}}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def module(p,n):
 need(not p.is_symlink() and p.is_file(),'ordinary fixed checker file')
 need(pin(p.read_bytes())==CHECKERS[p.name],'complete checker bytes before import')
 need((p.stat().st_mode & 511)==420,'fixed checker mode0644')
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def rename(body,name):
 return re.sub(rb'^fn \w+\(',b'fn '+name.encode()+b'(',body,count=1)
def edit(body,before,after):
 a=before.encode();b=after.encode();need(body.count(a)==1,'unique complete edit');return body.replace(a,b,1)
def diff(before,after):
 import difflib
 a=before.decode().splitlines(keepends=True);b=after.decode().splitlines(keepends=True);r=[]
 for tag,i,j,k,l in difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_opcodes():
  if tag!='equal':r.append(dict(before=''.join(a[i:j]),after=''.join(b[k:l]),before_line=i,after_line=k))
 forward=a[:]
 for x in reversed(r):forward[x['before_line']:x['before_line']+len(x['before'].splitlines(keepends=True))]=x['after'].splitlines(keepends=True)
 need(''.join(forward).encode()==after,'complete forward edits')
 reverse=b[:]
 for x in reversed(r):reverse[x['after_line']:x['after_line']+len(x['after'].splitlines(keepends=True))]=x['before'].splitlines(keepends=True)
 need(''.join(reverse).encode()==before,'complete reverse edits');return r
VALID=r'''fn f64leafview_valid_v1(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  inherited:u64 = call(start_s,start_node) {"function":"f64leafview_plain_state_v1"}
  one:u64 = const() {"value":1}
  checked:bool = compare.eq(inherited,one)
  branch checked fields(start_s,start_node) no()
block fields(field_s:mutbuf,field_node:u64)
  pointer:u64 = call(field_s,field_node) {"function":"dptr"}
  zero:u64 = const() {"value":0}
  off_kind:u64 = const() {"value":40}
  at_kind:u64 = int.add.wrap(pointer,off_kind)
  kind:u64 = call(field_s,at_kind) {"function":"getw"}
  leaf:bool = compare.eq(kind,zero)
  off_view:u64 = const() {"value":408}
  at_view:u64 = int.add.wrap(pointer,off_view)
  view:u64 = call(field_s,at_view) {"function":"getw"}
  view_one:u64 = const() {"value":1}
  genuine:bool = compare.eq(view,view_one)
  off_requires:u64 = const() {"value":32}
  at_requires:u64 = int.add.wrap(pointer,off_requires)
  requires:u64 = call(field_s,at_requires) {"function":"getw"}
  off_flags:u64 = const() {"value":664}
  at_flags:u64 = int.add.wrap(pointer,off_flags)
  flags:u64 = call(field_s,at_flags) {"function":"getw"}
  shifted:u64 = int.shl.checked(requires,view_one)
  expected_flags:u64 = bit.or(shifted,view_one)
  matching_flags:bool = compare.eq(flags,expected_flags)
  leaf_view:bool = bool.and(leaf,genuine)
  fields_ok:bool = bool.and(leaf_view,matching_flags)
  branch fields_ok base(field_s,field_node,pointer) no()
block base(base_s:mutbuf,base_node:u64,base_pointer:u64)
  base_id:u64 = call(base_s,base_node) {"function":"to_view_base_node"}
  base_zero:u64 = const() {"value":0}
  base_live:bool = compare.ne(base_id,base_zero)
  branch base_live history(base_s,base_node,base_pointer,base_id) no()
block history(history_s:mutbuf,history_node:u64,history_pointer:u64,history_base:u64)
  root_pointer:u64 = call(history_s,history_base) {"function":"dptr"}
  root_kind_offset:u64 = const() {"value":40}
  root_kind_at:u64 = int.add.wrap(root_pointer,root_kind_offset)
  root_kind:u64 = call(history_s,root_kind_at) {"function":"getw"}
  root_requires_offset:u64 = const() {"value":32}
  root_requires_at:u64 = int.add.wrap(root_pointer,root_requires_offset)
  root_requires:u64 = call(history_s,root_requires_at) {"function":"getw"}
  history_bits:u64 = bit.or(root_kind,root_requires)
  history_zero:u64 = const() {"value":0}
  no_history:bool = compare.eq(history_bits,history_zero)
  snapshot_offset:u64 = const() {"value":656}
  snapshot_at:u64 = int.add.wrap(history_pointer,snapshot_offset)
  snapshot:u64 = call(history_s,snapshot_at) {"function":"getw"}
  actual_version:u64 = call(history_s,history_node) {"function":"tversion"}
  version_valid:bool = compare.le(snapshot,actual_version)
  final_valid:bool = bool.and(no_history,version_valid)
  yes_value:u64 = const() {"value":1}
  no_value:u64 = const() {"value":0}
  result:u64 = select(final_valid,yes_value,no_value)
  ret(result)
block no()
  failure:u64 = const() {"value":0}
  ret(failure)
end
'''
WRAPPER=r'''fn leaf_requires_grad(start_s:mutbuf,start_handle:u64,start_flag:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_handle:u64,start_flag:u64)
  node:u64 = call(start_s,start_handle) {"function":"public_node"}
  zero:u64 = const() {"value":0}
  live:bool = compare.ne(node,zero)
  branch live select(start_s,start_handle,start_flag,node) absent()
block select(select_s:mutbuf,select_handle:u64,select_flag:u64,select_node:u64)
  pointer:u64 = call(select_s,select_node) {"function":"dptr"}
  dtype_offset:u64 = const() {"value":576}
  dtype_at:u64 = int.add.wrap(pointer,dtype_offset)
  dtype:u64 = call(select_s,dtype_at) {"function":"getw"}
  four:u64 = const() {"value":4}
  f64:bool = compare.eq(dtype,four)
  view_offset:u64 = const() {"value":408}
  view_at:u64 = int.add.wrap(pointer,view_offset)
  view:u64 = call(select_s,view_at) {"function":"getw"}
  one:u64 = const() {"value":1}
  is_view:bool = compare.eq(view,one)
  selected:bool = bool.and(f64,is_view)
  branch selected flag(select_s,select_handle,select_flag,select_node) previous(select_s,select_handle,select_flag)
block flag(flag_s:mutbuf,flag_handle:u64,flag_value:u64,flag_node:u64)
  flag_one:u64 = const() {"value":1}
  boolean:bool = compare.le(flag_value,flag_one)
  branch boolean validate(flag_s,flag_handle,flag_value,flag_node) bad_flag(flag_s)
block validate(validate_s:mutbuf,validate_handle:u64,validate_flag:u64,validate_node:u64)
  admitted:u64 = call(validate_s,validate_node) {"function":"f64leafview_valid_v1"}
  admitted_one:u64 = const() {"value":1}
  valid_view:bool = compare.eq(admitted,admitted_one)
  branch valid_view enable(validate_s,validate_handle,validate_flag) bad_view(validate_s)
block enable(enable_s:mutbuf,enable_handle:u64,enable_flag:u64)
  enabled:u64 = call(enable_s,enable_handle,enable_flag) {"function":"f64leafview_apply_v1"}
  ret(enabled)
block previous(previous_s:mutbuf,previous_handle:u64,previous_flag:u64)
  inherited:u64 = call(previous_s,previous_handle,previous_flag) {"function":"f64leafview_previous_requires_v1"}
  ret(inherited)
block bad_flag(flag_error_s:mutbuf)
  seven:u64 = const() {"value":7}
  flag_error:u64 = call(flag_error_s,seven) {"function":"terror"}
  ret(flag_error)
block bad_view(view_error_s:mutbuf)
  five:u64 = const() {"value":5}
  view_error:u64 = call(view_error_s,five) {"function":"terror"}
  ret(view_error)
block absent()
  absent_zero:u64 = const() {"value":0}
  ret(absent_zero)
end
'''
def derive(old):
 added={}
 added['f64leafview_previous_requires_v1']=rename(old['leaf_requires_grad'],'f64leafview_previous_requires_v1')
 state=rename(old['f64mmad2806_previous_f64ad_node_valid'],'f64leafview_plain_state_v1')
 view_edits=[
 ('v65:u64 = bit.or(v61,v64)','v65:u64 = bit.or(v61,v5)',408),
 ('v177:u64 = bit.or(v173,v176)','v177:u64 = bit.or(v173,v5)',640),
 ('v181:u64 = bit.or(v177,v180)','v181:u64 = bit.or(v177,v5)',648),
 ('v185:u64 = bit.or(v181,v184)','v185:u64 = bit.or(v181,v5)',656),
 ('v189:u64 = bit.or(v185,v188)','v189:u64 = bit.or(v185,v5)',664)]
 for a,b,offset in view_edits:state=edit(state,a,b)
 added['f64leafview_plain_state_v1']=state
 applied=rename(old['f64ad_previous_leaf_requires_grad'],'f64leafview_apply_v1')
 applied=edit(applied,'{"function":"view_previous_leaf_requires_grad"}','{"function":"dtype_original_leaf_requires_grad"}')
 added['f64leafview_apply_v1']=applied
 added['f64leafview_valid_v1']=VALID.encode()
 changed={'leaf_requires_grad':WRAPPER.encode()}
 audit=edit(old['to_view_audit'],
 '  jump b31(v206,v207,v208,v209,v211,v221)\n',
 '  branch v221 f64_leaf_view_flags(v206,v207,v208,v209,v211) b31(v206,v207,v208,v209,v211,v221)\nblock f64_leaf_view_flags(lv_s:mutbuf,lv_node:u64,lv_pointer:u64,lv_flags:u64,lv_base_pointer:u64)\n  lv_valid:u64 = call(lv_s,lv_node) {"function":"f64leafview_valid_v1"}\n  lv_one:u64 = const() {"value":1}\n  lv_refused:bool = compare.ne(lv_valid,lv_one)\n  jump b31(lv_s,lv_node,lv_pointer,lv_flags,lv_base_pointer,lv_refused)\n')
 changed['to_view_audit']=audit
 release=edit(old['typedclone2711_previous_tensor_row_release'],
 '  branch v58 incoming(validate_s,validate_node) bad(validate_s)\n',
 '  branch v58 incoming(validate_s,validate_node) f64_leaf_view(validate_s,validate_node)\nblock f64_leaf_view(lv_s:mutbuf,lv_node:u64)\n  lv_valid:u64 = call(lv_s,lv_node) {"function":"f64leafview_valid_v1"}\n  lv_one:u64 = const() {"value":1}\n  lv_accepted:bool = compare.eq(lv_valid,lv_one)\n  branch lv_accepted incoming(lv_s,lv_node) bad(lv_s)\n')
 changed['typedclone2711_previous_tensor_row_release']=release
 return added,changed,view_edits
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--checkers',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 parent=a.parent.read_bytes();need(pin(parent)==PARENT,'complete actual3786 parent identity')
 B=module(a.checkers/'basis-dense-builder.py','leafview_dense');C=module(a.checkers/'basis-source-checker.py','leafview_source');S=module(a.checkers/'basis-ssa-slot-checker.py','leafview_slots')
 old=B.parse_source(parent)['definitions'];need(len(old)==3811,'complete parent census')
 added,changed,view_edits=derive(old);need(not(set(added)&set(old)),'new names unoccupied')
 need({n:pin(old[n]) for n in changed}==DELTA_BEFORE,'all three prior whole bodies equal actual3790 donor')
 need({n:pin(b) for n,b in dict(changed,**added).items()}==DELTA_AFTER,'all seven whole bodies equal actual3790 donor')
 current={n:changed.get(n,b) for n,b in old.items()};current.update(added);header=parent[:parent.index(b'fn ')]
 source=header+b''.join(current.values());parsed=B.parse_source(source)['definitions']
 need(len(parsed)==3815 and set(parsed)==set(old)|set(added),'full candidate census')
 for n,b in parsed.items():C.check_function(n,b)
 slots=S.inspect_source(source,B);calls=0
 for n,b in parsed.items():
  for m in re.finditer(rb'call\(([^()]*)\) \{"function":"([^"]+)"\}',b):
   callee=m[2].decode();arity=len(m[1].split(b',')) if m[1] else 0
   if callee in parsed:
    args=parsed[callee].split(b'\n',1)[0].split(b'(',1)[1].split(b')',1)[0];need(arity==(len(args.split(b',')) if args else 0),'complete call ABI '+n+' to '+callee)
   calls+=1
 need(all(parsed[n]==b for n,b in old.items() if n not in changed),'all unrelated parent functions unchanged')
 restored=header+b''.join(old[n] if n in changed else parsed[n] for n in old);need(restored==parent,'complete parent inverse')
 a.output.mkdir(parents=True,exist_ok=False);(a.output/'functions').mkdir();(a.output/'originals').mkdir()
 records=[]
 for n,b in changed.items():
  (a.output/'originals'/(n+'.hepta')).write_bytes(old[n]);(a.output/'functions'/(n+'.hepta')).write_bytes(b)
  records.append(dict(name=n,before=pin(old[n]),after=pin(b),edits=diff(old[n],b)))
 clone_records=[]
 for n,b in added.items():(a.output/'functions'/(n+'.hepta')).write_bytes(b)
 for original,new in [('leaf_requires_grad','f64leafview_previous_requires_v1'),('f64mmad2806_previous_f64ad_node_valid','f64leafview_plain_state_v1'),('f64ad_previous_leaf_requires_grad','f64leafview_apply_v1')]:
  (a.output/'originals'/(original+'.hepta')).write_bytes(old[original]);clone_records.append(dict(original=original,derived=new,before=pin(old[original]),after=pin(added[new]),edits=diff(old[original],added[new])))
 (a.output/'aggregate.hepta').write_bytes(source)
 report=dict(schema='heptatorch.f64-leaf-view-joint3815.source.v1',status='PASS_COMPLETE_SOURCE_GRAMMAR_SSA_INVERSES',parent=pin(parent),source=pin(source),functions=len(parsed),calls=calls,unchanged_parent_functions=len(old)-len(changed),changed_functions=records,new_functions={n:pin(b) for n,b in added.items()},whole_clones=clone_records,view_fields_replaced_by_complete_view_predicate=[x[2] for x in view_edits],whole_parent_inverse=True,highest_ssa_slot=max(x['highest_ssa_slot'] for x in slots),domain='ordinary dtype4 rank0..4 genuine leaf view, untracked plain base, original full F64 geometry and gradient binding, original live base/Storage/Version/generation/census retained',native_executed=False,original14_qualified=False,original35_qualified=False)
 need(a.parent.read_bytes()==parent,'whole parent after source execution')
 for name,identity in CHECKERS.items():
  path=a.checkers/name;need(not path.is_symlink() and path.is_file() and pin(path.read_bytes())==identity and (path.stat().st_mode & 511)==420,'whole checker after source execution')
 report['checker_inputs']=CHECKERS;report['whole_inputs_rechecked']=True;report['whole_function_delta_matches_actual3790']=True;report['donor_source']=dict(bytes=12264510,sha256='2381859dc80af8a9d55313898d83558af91f07098de2c985c8b8bbc2cf062daf')
 (a.output/'source-admission.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print(json.dumps({k:report[k] for k in ['status','parent','source','functions','unchanged_parent_functions','highest_ssa_slot','whole_parent_inverse']},sort_keys=True))
if __name__=='__main__':main()
