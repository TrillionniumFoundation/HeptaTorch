"""Complete old-protocol dispatch and finite UA-family scan induction."""
import itertools,json
from _heptatorch_original_command_v1_common import need,sha

OLD_MAGIC=int.from_bytes(b'HTORCH03','little')

def frame_and_outer(a,h,G,C):
    alias='adam_scalar64_previous_frame_valid'
    need(a[alias].replace(('fn '+alias+'(').encode(),b'fn frame_valid(',1)==h['frame_valid'],
         'complete retained original frame validator, including every malformed rejection')
    from _heptatorch_original_command_v1_current_delta import entry_guard_body
    from _heptatorch_original_command_v1_lookup import prove as current_lookup
    normalized,complex_prefix=entry_guard_body(a,h,G,C,current_lookup(a,h,G))
    old_entry=C.entry_guard(normalized,h['entry']);rows=[]
    for root,target,argc in(('frame_valid',alias,1),('entry','adam_scalar64_previous_entry',4)):
        for short in(False,True):
            args=tuple(G.Symbol('buffer-'+str(i))for i in range(argc));result=G.Symbol('unchanged-original-dispatch-result',maximum=(1<<32)-1 if argc==4 else G.U64_MAX);calls=[]
            def getr(actual):need(actual==(args[0],0),'only original full64 protocol magic read');return OLD_MAGIC
            def old(actual):need(actual==args,'all original entry or validator arguments preserved');calls.append(actual);return result
            vm=G.GuardVM(a,readers={'getr':getr},delegates={target:old},inline=set(a)-{'getr',target})
            vm.buffer_lengths={args[0]:G.Symbol('entire-short-buffer-domain',minimum=0,maximum=7)if short else G.Symbol('entire-readable-buffer-domain',minimum=8)}
            got=vm.run(root,args);need(got==result and calls==[args],'all complete outer protocol wrappers delegate once without writes')
            rows.append(dict(root=root,request_length_domain=[0,7]if short else[8,G.U64_MAX],evidence=vm.evidence()))
    return dict(status='PASS_COMPLETE_OLD_PROTOCOL_OUTER_WRAPPERS',old_magic=OLD_MAGIC,
      original_frame_alias_sha256=sha(a[alias]),complete_original_frame_sha256=sha(h['frame_valid']),
      complete_original_entry_guard=old_entry,complete_current_complex_prefix=complex_prefix,rows=rows)

def family_scan(a,h,G,C):
    name='ua_frame_family';_,b=C.blocks(a[name])
    need(set(b)=={'start','scan','loop','record','selected','next','done','bad'},'entire family-scan CFG')
    need(b['loop']['lines']==['  v23:bool = compare.lt(v20,v19)\n',
      '  branch v23 record(v18,v19,v20,v21,v22) done(v21,v22)\n'],'complete bounded scan condition')
    need(b['record']['lines'][:5]==[
      '  v29:u64 = const() {"value":32}\n','  v30:u64 = const() {"value":64}\n',
      '  v31:u64 = int.mul.wrap(v26,v30)\n','  v32:u64 = int.add.wrap(v29,v31)\n',
      '  v33:u64 = call(v24,v32) {"function":"getr"}\n'],
      'exact original command-table address, independent of guard state')
    need(b['record']['lines'][-1]=='  branch v53 next(v24,v25,v26,v27,v28) selected(v24,v25,v26,v27,v51)\n',
      'one complete family classification guard')
    need(b['next']['lines']==['  v69:u64 = const() {"value":1}\n',
      '  v70:u64 = int.add.wrap(v66,v69)\n','  jump loop(v64,v65,v70,v67,v68)\n'],
      'exact induction step preserves both family and selected marker')
    _,original=C.blocks(h['frame_valid'])
    need(original['b1']['lines'][2]=='  v11:u64 = const() {"value":1048576}\n'
         and original['b10']['lines'][4:8]==[
           '  v44:u64 = const() {"value":32}\n','  v45:u64 = int.sub.wrap(v43,v44)\n',
           '  v46:u64 = const() {"value":64}\n','  v47:u64 = int.div.checked(v45,v46)\n'],
         'complete byte-exact original frame validator supplies count bound')
    maximum=(1048576-32)//64;need(maximum==16383,'original maximum valid record count')
    request=G.Symbol('request');state=G.Symbol('state');count=G.Symbol('valid-count',maximum=maximum);rows=[]
    def getw(args):need(args==(state,4088),'only existing original family word');return 0
    def count_read(args):need(args==(request,8),'whole original header count');return count
    vm=G.GuardVM(a,inline={name},readers={'getw':getw,'getr':count_read});vm.terminal_blocks={(name,'loop')}
    need(vm.run(name,(request,state))==('unchanged-source-block-boundary',name,'loop',(request,count,0,0,0)),
      'complete base case starts with original family zero and unselected marker')
    base=vm.evidence()
    for opcode in range(120):
        def getr(args):need(args==(request,32),'first record represents the identical value-only guard at each bounded record address');return opcode
        vm=G.GuardVM(a,inline={name},readers={'getr':getr});vm.terminal_blocks={(name,'next')}
        need(vm.run(name,(request,count,0,0,0),entry='record')==('unchanged-source-block-boundary',name,'next',(request,count,0,0,0)),
          'entire original opcode range leaves family and selected marker unchanged')
        rows.append(dict(opcode=opcode,evidence=vm.evidence()))
    index=G.Symbol('arbitrary-valid-record-index',maximum=maximum-1)
    vm=G.GuardVM(a,inline={name});vm.terminal_blocks={(name,'loop')}
    need(vm.run(name,(request,count,index,0,0),entry='next')==('unchanged-source-block-boundary',name,'loop',(request,count,G.add(index,1),0,0)),
      'complete symbolic nonoverflowing induction step')
    step=vm.evidence();vm=G.GuardVM(a,inline={name});need(vm.run(name,(0,0),entry='done')==0,'complete scan result is original zero')
    return dict(status='PASS_COMPLETE_ORIGINAL_FRAME_FAMILY_SCAN_INDUCTION',body_sha256=sha(a[name]),
      base=base,all_original_opcodes=rows,step=step,terminal=vm.evidence(),maximum_valid_record_count=maximum,
      all_command_addresses_in_original_valid_frame=True,induction_preserves_family_zero_and_no_selection=True,
      writes_or_allocations=False,numerical_qualification=False)

def original_owner_initialization(a,h,G,C):
    names=('init_state','so_state_size','so_data_base','so_state_init','so_uput')
    for name in names:need(a[name]==h[name],'whole original owner initializer unchanged: '+name)
    _,init=C.blocks(a['init_state'])
    need(init['b0']['lines'][2:6]==[
      '  v5:u64 = const() {"value":139264}\n','  v6:u64 = call(v1,v2) {"function":"so_state_size"}\n',
      '  v7:u64 = int.add.wrap(v5,v6)\n','  v8:bool = compare.ne(v4,v7)\n'],
      'original successful initialization requires the full bounded owner size')
    need(''.join(init['b2']['lines'][:7])==
      '  v16:u64 = const() {"value":0}\n  v17:usize = buffer.len(v12)\n'
      '  v18:u64 = int.cast(v17) {"mode":"wrap"}\n  v19:usize = int.cast(v16) {"mode":"wrap"}\n'
      '  v20:usize = int.cast(v18) {"mode":"wrap"}\n  v21:u8 = int.cast(v16) {"mode":"wrap"}\n'
      '  _ = buffer.fill_range(v12,v19,v20,v21)\n','entire original state is initialized to zero')
    bounds=[]
    for slots in(1<<n for n in range(2,17)):
        results=[]
        for pool in(16,1073741824):
            vm=G.GuardVM(a,inline={'so_state_size','so_data_base'})
            result=vm.run('so_state_size',(slots,pool));need(result==552*slots+144+pool,'exact original bounded size expression')
            results.append(dict(pool=pool,result=result,evidence=vm.evidence()))
        bounds.append(dict(slots=slots,monotone_pool_interval=[16,1073741824],pool_alignment=16,results=results))
    upper=139264+552*65536+144+1073741824
    need(4096<139264<=upper<(1<<32),'no full owner size overflow and every accepted state exceeds the new header read')
    return dict(complete_original_bodies={n:sha(a[n])for n in names},
      initialized_state_length_lower_bound=139264,initialized_state_length_upper_bound=upper,
      invalid_size_result_zero_still_cannot_initialize_short_state=True,
      original_zero_fill_preserved=True,owner_storage_writes_start_at=139264,
      remaining_initial_header_writes=[8,64],family_word4088_initially_zero=True,size_partitions=bounds,
      original_live_owner_transport_and_complete_owner_assertions_still_required=True)

def adapter(a,h,G,C,scan):
    need(scan['induction_preserves_family_zero_and_no_selection']is True,'complete old-record scan proof required')
    root='adam_scalar64_previous_entry';rows=[]
    for short,valid,reply_failure in itertools.product((False,True),(False,True),(False,True)):
        request,output,state,scratch=(G.Symbol(n)for n in('request','output','state','scratch'))
        args=(request,output,state,scratch);returned=G.Symbol('complete-original-entry-result',maximum=(1<<32)-1);calls=[];writes=[]
        def frame(actual):need(actual==(request,),'same complete original validator arguments');return 0 if valid else G.Symbol('original-invalid-frame-status',minimum=1)
        def family(actual):need(actual==(request,state),'complete family-scan arguments');return 0
        def getw(actual):
            need(actual in((state,4088),(output,24)),'only new family or old reply status reads')
            return 0 if actual[0]==state or not reply_failure else G.Symbol('arbitrary-original-reply-error',minimum=1)
        def putw(actual):need(actual==(state,4088,0),'new writes preserve the existing original zero family byte-for-byte');writes.append(actual);return 0
        def old(actual):need(actual==args,'all four original entry buffers retained');calls.append(actual);return returned
        delegates={'frame_valid':frame,'ua_frame_family':family,'putw':putw,'ua2019_entry':old}
        vm=G.GuardVM(a,inline={root},readers={'getw':getw},delegates=delegates)
        vm.buffer_lengths={output:G.Symbol('output-domain',maximum=31)if short else G.Symbol('output-domain',minimum=32),
          state:G.Symbol('complete-initialized-original-owner-state',minimum=139264,maximum=139264+552*65536+144+1073741824)}
        got=vm.run(root,args)
        need(got==returned and calls==[args],'one unchanged original entry result and invocation')
        count=0 if short or not valid else 1 if reply_failure else 2
        need(len(writes)==count,'only explicit zero-identity family writes occur')
        rows.append(dict(output_short=short,frame_valid=valid,reply_failure=reply_failure,
          zero_identity_writes=count,evidence=vm.evidence()))
    return dict(status='PASS_COMPLETE_ORIGINAL_ENTRY_ADAPTER_PATHS',actual_body_sha256=sha(a[root]),rows=rows,
      no_new_allocation_or_tensor_computation=True,old_live_owner_domain_required=True,
      short_uninitialized_state_is_not_granted_original_domain_qualification=True)

def prove(a,h,G,C):
    outer=frame_and_outer(a,h,G,C);scan=family_scan(a,h,G,C)
    initial=original_owner_initialization(a,h,G,C);entry=adapter(a,h,G,C,scan)
    return dict(status='PASS_COMPLETE_ORIGINAL_ENTRY_SOURCE_DOMAIN',outer_protocol=outer,
      family_scan_induction=scan,whole_original_owner_initialization=initial,entry_adapter=entry,
      whole_original_guard_inverse=G.complete_source_inverse,
      required_original_packet_magic='HTORCH03',required_original_command_domain=[0,119],
      required_original_session_family_word=0,all_actual_original_resource_and_numeric_recipes_still_required=True,
      native_executed=False,Torch_executed=False,numerical_qualification=False)

_retained_original_owner_initialization = original_owner_initialization
def original_owner_initialization(a,h,G,C):
    from _heptatorch_original_command_v1_current_delta import initializer_delta
    return initializer_delta(a,h,G,C,_retained_original_owner_initialization)
