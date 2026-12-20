"""Recover the previously built exact HIA bytes from a pinned C source and fragments.

This is a new recovery tool. It does not claim to be the lost original generator,
does not execute a tensor operation, and transfers no physical qualification.
"""
from pathlib import Path
import argparse,hashlib,json,re

PARENT='926250861e2ee4ec96d0abd0ec469e83229fd713c7d088dd06599d9ce015f4b8'
FULL_PARENT='d1caba58814172741d56c96c827c67a840384fe3e3ce3e68a91db5b553c0f55e'
TARGET='9d92c0cac5bd623aec3ce4d3b829942897205ba1d8f1be5505727d394d833420'
FULL_TARGET='15bc4a35d24399088c61eb30e0171a82d9cbf457569a04213b5ce483348293b8'
EXPECTED_BODIES={
 'to_view_refresh':'7de0c5bb649e31c6b852aff83579b13124bdc37daf7260cab464a898dc0fb1a2',
 'binary':'84a3cc6809c70cf0ad17b0aed0b047da3ed310e20cb2a04de8bf1986bbc57ea3',
 'reduce':'a58a4941fa4096bd77530cd59f9932077594ba70a0642def0c03dabf568c1534',
 'backward_command':'2a570ca5a1d6f5a454ec00f5cfc3faf1cfce55504bfd853f9b924c4a9cee9440',
 'retained_enable':'c8b159bd88529db3704fdb07dddaa793eb1868e1bc3361324793840c97981892',
 'publicinspect_lookup_v1':'2a2bd056199d06fc5bbde28a75eec3b2b5fb09f69f34a1ad19399d0b0e7ddf69',
 'matmul':'173561b21f951676edf3439f7376331f7b671011850eaa47160cf1c204394192',
}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2)+'\n').encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def change(old,before,after):
 if isinstance(before,str):before=before.encode()
 if isinstance(after,str):after=after.encode()
 assert old.count(before)==1
 new=old.replace(before,after,1);assert new.replace(after,before,1)==old
 return new
def append(body,blocks):
 assert body.endswith(b'end\n');return body[:-4]+blocks.encode()+b'end\n'
def subst(text,names):
 for old,new in names.items():text=re.sub(r'\b'+re.escape(old)+r'\b',new,text)
 return text
def refresh_blocks(label,args,nodes,success,failure,typed=False):
 def block(suffix):
  rename={n:label+'_'+suffix+'_'+n for n,t in args}
  decl=','.join(rename[n]+':'+t for n,t in args);values=','.join(rename[n]for n,t in args)
  return rename,decl,values
 lines=[]
 if typed:
  names={n:label+'_entry_'+n for n,t in args};decl=','.join(names[n]+':'+t for n,t in args);values=','.join(names[n]for n,t in args)
  lines.append('block '+label+'('+decl+')')
  conditions=[]
  for i,node in enumerate(nodes):
   prefix=label+'_dtype_'+str(i);state=names[args[0][0]]
   lines.extend([f'  {prefix}_p:u64 = call({state},{names[node]}) {{"function":"dptr"}}',f'  {prefix}_offset:u64 = const() {{"value":576}}',f'  {prefix}_at:u64 = int.add.wrap({prefix}_p,{prefix}_offset)',f'  {prefix}_value:u64 = call({state},{prefix}_at) {{"function":"getw"}}',f'  {prefix}_four:u64 = const() {{"value":4}}',f'  {prefix}_selected:bool = compare.eq({prefix}_value,{prefix}_four)'])
   conditions.append(prefix+'_selected')
  condition=conditions[0]
  if len(conditions)==2:
   condition=label+'_both';lines.append(f'  {condition}:bool = bool.and({conditions[0]},{conditions[1]})')
  assert len(conditions)in(1,2)
  lines.append('  branch '+condition+' '+label+'_refresh0('+values+') '+subst(success,names))
 for i,node in enumerate(nodes):
  names,decl,values=block('r'+str(i));name=label+'_refresh'+str(i)if typed or i else label
  lines.append('block '+name+'('+decl+')');prefix=label+'_call'+str(i)
  lines.extend([f'  {prefix}_result:u64 = call({names[args[0][0]]},{names[node]}) {{"function":"to_view_refresh"}}',f'  {prefix}_one:u64 = const() {{"value":1}}',f'  {prefix}_ok:bool = compare.eq({prefix}_result,{prefix}_one)'])
  target=label+'_refresh'+str(i+1)+'('+values+')'if i+1<len(nodes)else subst(success,names)
  lines.append('  branch '+prefix+'_ok '+target+' '+subst(failure,names))
 return '\n'.join(lines)+'\n'

def functions(raw):
 return {m[1].decode():m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\n.*?^end\n',raw,re.M|re.S)}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in('source','full-source','fragments','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--write-aggregates',action='store_true');a=p.parse_args()
 raw=a.source.read_bytes();full=a.full_source.read_bytes()
 assert pin(raw)==dict(bytes=11856163,sha256=PARENT)
 assert pin(full)==dict(bytes=12997142,sha256=FULL_PARENT)
 fs=functions(raw);fullfs=functions(full)
 assert len(fs)==3745 and len(fullfs)==3949 and all(fullfs[n]==b for n,b in fs.items())
 helper=(a.fragments/'f64dirtyview_candidate_v1.hepta').read_bytes()
 assert pin(helper)==dict(bytes=3705,sha256='543f883bab4c2f4547a446c2a0309586cc5586fc0cc619abdd7c08640c1eba3e')
 edits={'to_view_refresh':(a.fragments/'to_view_refresh.new.hepta').read_bytes()}
 n=change(fs['binary'],'  branch v37 left_admit(kind_s,kind_operation,kind_left,kind_right) previous(kind_s,kind_operation,kind_left,kind_right)\n','  branch v37 dirty_binary(kind_s,kind_operation,kind_left,kind_right) previous(kind_s,kind_operation,kind_left,kind_right)\n')
 n=append(n,refresh_blocks('dirty_binary',[('s','mutbuf'),('op','u64'),('left','u64'),('right','u64')],['left','right'],'left_admit(s,op,left,right)','zero()'));edits['binary']=n
 n=change(fs['reduce'],'  branch sum_selected sum_admit(sum_s,sum_x) sum_legacy(sum_s,sum_op,sum_x)\n','  branch sum_selected dirty_sum(sum_s,sum_x) sum_legacy(sum_s,sum_op,sum_x)\n')
 n=append(n,refresh_blocks('dirty_sum',[('s','mutbuf'),('node','u64')],['node'],'sum_admit(s,node)','b1(s)'));edits['reduce']=n
 n=change(fs['backward_command'],'  branch a3 select(start_s,start_handle,start_seedhandle,start_retain,a1) zero()\n','  branch a3 dirty_backward(start_s,start_handle,start_seedhandle,start_retain,a1) zero()\n')
 n=append(n,refresh_blocks('dirty_backward',[('s','mutbuf'),('handle','u64'),('seed','u64'),('retain','u64'),('node','u64')],['node'],'select(s,handle,seed,retain,node)','zero()',typed=True));edits['backward_command']=n
 n=change(fs['retained_enable'],'  branch v4 zero() operation(v0,v1,v2)\n','  branch v4 zero() dirty_retained(v0,v1,v2)\n')
 n=append(n,refresh_blocks('dirty_retained',[('s','mutbuf'),('handle','u64'),('node','u64')],['node'],'operation(s,handle,node)','zero()',typed=True));edits['retained_enable']=n
 n=change(fs['publicinspect_lookup_v1'],'  result:u64 = call(es,eh) {"function":"publicmetadata3604_node"}\n  ret(result)\n','''  result:u64 = call(es,eh) {"function":"publicmetadata3604_node"}
  dirty_lookup_zero:u64 = const() {"value":0}
  dirty_lookup_live:bool = compare.ne(result,dirty_lookup_zero)
  branch dirty_lookup_live dirty_lookup(es,result) dirty_lookup_done(result)
''')
 n=append(n,refresh_blocks('dirty_lookup',[('s','mutbuf'),('node','u64')],['node'],'dirty_lookup_done(node)','dirty_lookup_failed()',typed=True)+'''block dirty_lookup_done(dirty_lookup_result:u64)
  ret(dirty_lookup_result)
block dirty_lookup_failed()
  dirty_lookup_failure:u64 = const() {"value":0}
  ret(dirty_lookup_failure)
''');edits['publicinspect_lookup_v1']=n
 n=change(fs['matmul'],'  branch v10 rank(right_s,right_a,right_b) zero()\n','  branch v10 dirty_matmul(right_s,right_a,right_b) zero()\n')
 n=append(n,refresh_blocks('dirty_matmul',[('s','mutbuf'),('left','u64'),('right','u64')],['left','right'],'rank(s,left,right)','zero()',typed=True));edits['matmul']=n
 n=change(fs['unifiedhalf2876_previous_command_argument'],'  branch sum_dtype_selected sum_argument_validate(v72,v73,v76) sum_argument_legacy(v72,v73,v76,typed_detach_enforce)\n','  branch sum_dtype_selected dirty_sum_argument(v72,v73,v76) sum_argument_legacy(v72,v73,v76,typed_detach_enforce)\n')
 n=append(n,refresh_blocks('dirty_sum_argument',[('s','mutbuf'),('opcode','u64'),('node','u64')],['node'],'sum_argument_validate(s,opcode,node)','b11(s)'));edits['unifiedhalf2876_previous_command_argument']=n
 assert len(edits)==8 and 'to_view_sync_requires'not in edits
 for name,wanted in EXPECTED_BODIES.items():assert pin(edits[name])['sha256']==wanted,(name,pin(edits[name]),wanted)
 def compose(source):
  out=source
  for name,new in edits.items():
   old=fs[name];assert out.count(old)==1 and old.splitlines()[0]==new.splitlines()[0]
   out=out.replace(old,new,1)
  out+=helper;back=out[:-len(helper)]
  for name,new in reversed(list(edits.items())):assert back.count(new)==1;back=back.replace(new,fs[name],1)
  assert back==source
  parsed=functions(out);before=functions(source)
  assert set(parsed)-set(before)=={'f64dirtyview_candidate_v1'}
  assert {n for n,b in before.items()if parsed[n]!=b}==set(edits)
  return out
 current=compose(raw);full_current=compose(full)
 assert pin(current)==dict(bytes=11870837,sha256=TARGET)
 assert pin(full_current)==dict(bytes=13011816,sha256=FULL_TARGET)
 a.output.mkdir(parents=True,exist_ok=False);rows=[]
 for name,new in edits.items():
  old=fs[name];oldp='inverses/'+name+'.old.hepta';newp='inverses/'+name+'.new.hepta'
  write(a.output/oldp,old);write(a.output/newp,new)
  rows.append(dict(function=name,original_file=oldp,replacement_file=newp,original=pin(old),replacement=pin(new)))
 helper_path='helpers/f64dirtyview_candidate_v1.hepta';write(a.output/helper_path,helper)
 rules=dict(only_version_dirty_views_rebased=True,strict_snapshot_less_than_current=True,requires_grad_sync_body_unchanged=True,only_previously_unrecorded_flag1_view=True,explicit_independent_leaf_flag3_excluded=True,typed_non_f64_refresh_unchanged=True,max_rank=4,max_count=256,dense_tracked_leaf_parent=True,all_addresses_in_parent=True,original_record_body_and_version_update_reused=True,old_state_error_never_cleared=True,unmutated_zero_edges_not_in_this_increment=True,original_limits_unchanged=True)
 spec=dict(schema='heptatorch.f64-version-dirty-view-rebase.delta.v1',previous=pin(raw),edits=rows,new_functions=[dict(function='f64dirtyview_candidate_v1',path=helper_path,identity=pin(helper),unit=3)],whole_function_relocation_requests=[dict(function='dtype_backward_admit',before=4,after=5,identity=pin(fs['dtype_backward_admit']))],source_rules=rules,numerical_qualification=False)
 write(a.output/'source-change.json',spec)
 if a.write_aggregates:write(a.output/'runtime.hepta',current);write(a.output/'full-aggregate.hepta',full_current)
 report=dict(schema='heptatorch.f64-version-dirty-view.exact-source-recovery.v1',status='PASS_EXACT_PRIOR_SOURCE_AND_FULL_INVERSE',source=pin(current),full_source=pin(full_current),parent_source=pin(raw),parent_full_source=pin(full),changed_functions=list(edits),new_functions=['f64dirtyview_candidate_v1'],projected_functions=len(functions(current)),full_functions=len(functions(full_current)),whole_source_inverse=True,all_other_functions_unchanged=True,source_change=pin((a.output/'source-change.json').read_bytes()),source_recovered_byte_for_byte=True,native_executed=False,prior_physical_qualification_transferred=False,old32_complete_originals_lost=True,old371_outcome='UNKNOWN_TRANSPORT_LOSS',generator_is_new_recovery_tool=True)
 write(a.output/'source-recovery-report.json',report);print(json.dumps(report,sort_keys=True),flush=True)

if __name__=='__main__':main()
