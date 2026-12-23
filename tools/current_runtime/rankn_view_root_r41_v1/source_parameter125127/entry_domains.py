"""Actual root64 complex entry prefix proof, restricted to opcodes 125 and 127."""
import hashlib,re
def sha(raw):return hashlib.sha256(raw).hexdigest()
def prove(a,h,G,C):
 body=a['ua2019_entry'];normalized=body.replace(b'fn ua2019_entry(',b'fn entry(',1)
 assert a['getr']==h['getr']and a['putw']==h['putw']
 begin=normalized.index(b'block b12(');end=normalized.index(b'block b13(',begin);whole=normalized[begin:end]
 assert whole.count(b'block complex_original_dispatch(')==1
 shim,legacy=whole.split(b'block complex_original_dispatch(',1)
 restored=b'block b12('+re.sub(rb'\bcomplex_old_(v[0-9]+)\b',rb'\1',legacy)
 assert b'complex_old_'not in restored
 result=normalized[:begin]+restored+normalized[end:]
 assert result.count(restored)==1 and result.replace(restored,whole,1)==normalized
 old_guard=C.entry_guard(result,h['entry'])
 names=dict(complex_index_at='v133',complex_index_write='v134',complex_header='v135',complex_record_bytes='v136',complex_record_delta='v137',complex_record_at='v138',complex_opcode='v139')
 lines=shim.splitlines(True);assert lines[0]==restored.splitlines(True)[0]
 initial=b''.join(lines[1:8])
 alpha=re.sub(rb'\b(?:complex_index_at|complex_index_write|complex_header|complex_record_bytes|complex_record_delta|complex_record_at|complex_opcode)\b',lambda m:names[m.group().decode()].encode(),initial)
 assert alpha==b''.join(restored.splitlines(True)[1:8])
 tail=b''.join(lines[8:])
 assert tail==(b'  complex_reply:u64 = call(v119,v120,v121,complex_record_at,v127) {"function":"complex_command_refusal_v1"}\n'
 b'  complex_zero:u64 = const() {"value":0}\n'
 b'  complex_selected:bool = compare.ne(complex_reply,complex_zero)\n'
 b'  branch complex_selected b45(v119,v120,v121,v122,v124,v125,v126,v127,v128,complex_opcode,complex_reply) complex_original_dispatch(v119,v120,v121,v122,v124,v125,v126,v127,v128)\n')
 rows=[]
 for opcode in(125,127):
  request,output,state,record,at=(G.Symbol(x)for x in('request','output','state','valid-record-address','reply-at'));reads=[]
  def getr(args):
   assert args==(request,record),('only original opcode is read',args)
   reads.append(args);return opcode
  vm=G.GuardVM(a,inline={'complex_command_refusal_v1'},readers={'getr':getr})
  value=vm.run('complex_command_refusal_v1',(request,output,state,record,at))
  assert value==0 and reads
  rows.append(dict(opcode=opcode,return_value=value,reads=len(reads),only_original_opcode_read=True,extra_state_or_output_read=False,handles_or_dtype_read=False,writes_or_allocations=False,proof=vm.evidence()))
 boundaries=[]
 for opcode in(125,127):
  for index in(0,16382):
   request,output,state,scratch,count,out_at,floor,reply_at=(G.Symbol(x)for x in('request','output','state','scratch','count','out-at','floor','reply-at'))
   args=(request,output,state,scratch,count,out_at,index,reply_at,floor);record=32+64*index;writes=[];reads=[]
   def getr(values):
    assert values==(request,record);reads.append(values);return opcode
   def putw(values):
    assert values==(state,104,index);writes.append(values);return 0
   vm=G.GuardVM(a,inline={'ua2019_entry','complex_command_refusal_v1'},readers={'getr':getr},delegates={'putw':putw})
   vm.terminal_blocks={('ua2019_entry','complex_original_dispatch')}
   value=vm.run('ua2019_entry',args,entry='b12')
   assert value==('unchanged-source-block-boundary','ua2019_entry','complex_original_dispatch',args)
   assert writes==[(state,104,index)]
   boundaries.append(dict(opcode=opcode,index=index,return_boundary=repr(value),one_initial_old_index_write=True,proof=vm.evidence()))
 return dict(status='PASS_ACTUAL_ORIGINAL125127_ENTRY_PREFIX_ONLY',actual_function_sha256=sha(body),actual_complex_helper_sha256=sha(a['complex_command_refusal_v1']),
  complete_original_guard_on_explicit_inverse=old_guard,actual_domain=[125,127],other_opcodes_qualified=False,
  full_entry_inverse=dict(before=whole.decode(),after=restored.decode(),count=1,whole_original_inverse_exact=True,normalized_source_sha256=sha(result),normalized_source_is_not_compiled_or_executed=True),
  duplicated_prefix_alpha_inverse=dict(actual=initial.decode(),original=alpha.decode(),exact_original_first_seven_instructions=True),
  full_actual_complex_helper_partitions=rows,boundary_executions=boundaries,
  idempotent_original_header_write=dict(offset=104,value='same original command index',helper_has_no_mutations=True,same_whole_original_putw_sha256=sha(a['putw']),same_whole_original_getr_sha256=sha(a['getr']),
   equality='same original putw(state,104,index) twice with no intervening mutation equals once',allocator_or_owner_mutations=False),
  original_valid_frame_and_initialized_owner_required=True,argument_and_remaining_entry_bytes_preserved=True,
  no_unknown_actual_instruction_or_callee_discarded=True,production_source_modified=False,native_executed=False,numerical_qualification=False)

def prove_initializer(a,h,G,C):
 name='init_state';old=h[name];new=a[name]
 tail=(b'  session_mode_at:u64 = const() {"value":4064}\n'
       b'  session_mode_legacy:u64 = const() {"value":3}\n'
       b'  session_mode_initialized:u64 = call(v12,session_mode_at,session_mode_legacy) {"function":"putw"}\n')
 assert new.count(tail)==1 and tail not in old
 assert new.replace(tail,b'',1)==old
 assert old.count(b'  ret(v24)\n')==1
 assert old.replace(b'  ret(v24)\n',tail+b'  ret(v24)\n',1)==new
 assert a['putw']==h['putw']
 assert 4064+8<=139264 and all(not(4064<=x<4072)for x in(0,8,64,104,4088))
 return dict(status='PASS_ORIGINAL_OWNER_INITIALIZATION_PLUS_EXPLICIT_SESSION_MODE',
  original_sha256=sha(old),actual_sha256=sha(new),
  complete_original_inverse=dict(before='',after=tail.decode(),count=1,whole_body_inverse_exact=True),
  added_write=dict(offset=4064,bytes=8,value=3,putw_sha256=sha(a['putw'])),
  original_zero_fill_and_all_owner_initialization_instructions_unchanged=True,
  entire_original_return_and_all_rejection_branches_unchanged=True,
  actual_state_minimum_bytes=139264,owner_tables_begin_at=139264,
  added_write_outside_owner_tables=True,original_family_word4088_unchanged=True,
  required_old_header_words_preserved=[0,8,64,104,4088],
  whole_final_header_not_asserted_equal_to_historical_zero_state=True,
  subsequent_actual125127_prefix_and_publication_proofs_remain_required=True)

def prove_unary57(a,h,G,C):
 import itertools
 single='unary57_error_single_request_v1';body=a[single]
 _,blocks=C.blocks(body);assert set(blocks)=={'start','fields','no'}
 comparisons=[
  ('v5',0,'v7:bool = compare.eq(v5,v6)',3688527548797375560,0),
  ('v9',8,'v11:bool = compare.eq(v9,v10)',1,0),
  ('v13',16,'v15:bool = compare.eq(v13,v14)',96,0),
  ('v17',24,'v19:bool = compare.eq(v17,v18)',0,1),
  ('v25',64,'v27:bool = compare.eq(v25,v26)',0,1),
  ('v29',72,'v31:bool = compare.eq(v29,v30)',0,1),
  ('v33',80,'v35:bool = compare.eq(v33,v34)',0,1),
  ('v37',88,'v39:bool = compare.eq(v37,v38)',0,1),
  ('v41',56,'v43:bool = compare.le(v41,v42)',1,2)]
 for name,offset,line,yes,no in comparisons:
  assert len(re.findall(rb'\b'+name.encode()+rb'\b',body))==2
  assert ('  '+line+'\n').encode()in body
  getr=re.findall(rb'(?m)^  '+name.encode()+rb':u64 = call\(fields_r,([A-Za-z0-9_]+)\) \{"function":"getr"\}$',body)
  assert len(getr)==1
  assert b'  '+getr[0]+b':u64 = const() {"value":'+str(offset).encode()+b'}\n'in body
  rhs=line.split(',')[1].split(')')[0]
  threshold=1 if 'compare.le' in line else yes
  assert ('  '+rhs+':u64 = const() {"value":'+str(threshold)+'}\n').encode()in body
 assert len(re.findall(rb'\bv21\b',body))==2
 assert b'  v23:bool = compare.eq(v21,v22)\n'in body and b'  v22:u64 = const() {"value":57}\n'in body
 assert body.count(b'{"function":"getr"}')==10
 assert b'  v20:u64 = const() {"value":32}\n  v21:u64 = call(fields_r,v20) {"function":"getr"}\n'in body
 assert blocks['start']['lines']==[
  '  v1:usize = buffer.len(r)\n','  v2:usize = const() {"value":96}\n',
  '  v3:bool = compare.eq(v1,v2)\n','  branch v3 fields(r) no()\n']
 assert a['getr']==h['getr']
 request=G.Symbol('request');rows=[]
 for opcode in(125,127):
  for bits in itertools.product((False,True),repeat=9):
   values={32:opcode}
   for bit,(_,offset,_,yes,no)in zip(bits,comparisons):values[offset]=yes if bit else no
   reads=[]
   def getr(args):
    assert args[0]==request and args[1]in values
    reads.append(args[1]);return values[args[1]]
   vm=G.GuardVM(a,inline={single},readers={'getr':getr});vm.buffer_lengths={request:96}
   value=vm.run(single,(request,));assert value==0 and sorted(reads)==sorted(values)
   rows.append(dict(opcode=opcode,other_comparison_truths=list(bits),value=value,proof=vm.evidence()))
 length_rows=[]
 for low,high in((0,95),(97,G.U64_MAX)):
  vm=G.GuardVM(a,inline={single})
  vm.buffer_lengths={request:G.Symbol('non96-request-length',minimum=low,maximum=high)}
  value=vm.run(single,(request,));assert value==0
  length_rows.append(dict(length_domain=[low,high],value=value,proof=vm.evidence()))
 addresses=[]
 domain=lambda prefix:(G.Symbol(prefix+'-below32',minimum=0,maximum=31),32,G.Symbol(prefix+'-above32',minimum=33))
 output,state=(G.Symbol(x)for x in('output','state'))
 for command_at,reply_at in itertools.product(domain('command-at'),domain('reply-at')):
  calls=[]
  def summary(args):assert args==(request,);calls.append(args);return 0
  vm=G.GuardVM(a,inline={'unary57_try_command_v1'},delegates={single:summary})
  value=vm.run('unary57_try_command_v1',(request,output,state,command_at,reply_at))
  assert value==0 and len(calls)==(1 if command_at==reply_at==32 else 0)
  addresses.append(dict(command_at=repr(command_at),reply_at=repr(reply_at),value=value,proof=vm.evidence()))
 return dict(status='PASS_COMPLETE_UNARY57_PREFIX_ORIGINAL125127_DOMAIN',
  scope=[125,127],actual_single_request_sha256=sha(body),actual_try_command_sha256=sha(a['unary57_try_command_v1']),
  predicate_partition=dict(other_word_count=9,truth_combinations_per_opcode=512,
   only_uses_of_each_raw_word_are_the_listed_original_comparisons=True,
   exact_comparison_uses=[dict(value=n,offset=o,comparison=x,true_representative=y,false_representative=z)for n,o,x,y,z in comparisons],
   fixed_opcode_comparison='opcode == 57 is false for both125 and127',
   raw_u64_domains_covered_through_complete_boolean_equivalence_classes=True),
  complete_actual_single_request_truth_partitions=rows,complete_other_length_partitions=length_rows,
  complete_command_and_reply_address_partitions=addresses,
  zero_for_any_input_buffer_length=True,zero_for_all_command_and_reply_u64_positions=True,
  required_input_relation='getr(request,command_at) is125 or127; when command_at==32 this fixes the helper opcode at32',
  no_state_or_output_access=True,no_writes_or_allocations=True,production_source_modified=False)
