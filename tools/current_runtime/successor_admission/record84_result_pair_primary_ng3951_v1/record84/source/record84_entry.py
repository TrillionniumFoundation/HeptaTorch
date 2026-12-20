"""Exact upstream normal-return facts and reference guards for record84."""
import descriptor_copy_ng as C
import history_effects_ng as H
import record84_frames as F
from ssa_paths import Trace,expr,need,body_parse
W=F.W;add=F.add
def current_call_result(t,e):
    # Trace includes complete provenance; callers compare fields rather than
    # guessing an epoch for an opaque callee result.
    matches=[]
    def walk(x):
        if isinstance(x,tuple):
            if len(x)>=7 and x[0]=='call_result'and x[1]==(t['unit'],t['function'])and x[2:4]==(e['block'],e['position'])and x[5]==tuple(e['target'])and x[6:]==e['arguments']:matches.append(x)
            for y in x:walk(y)
        elif isinstance(x,dict):
            for y in x.values():walk(y)
        elif isinstance(x,list):
            for y in x:walk(y)
    walk(t['returns']);walk(t['events'])
    need(matches and all(x==matches[0]for x in matches),'one complete SSA actual-call result identity')
    return matches[0]
def constructors(vm,E):
    wrappers=[];rank=('interval',0,4,'complete_softmin_rank_domain');shape=('parameter',2)
    chain=[('typed_descriptor','unifiedhalf2876_previous_typed_descriptor'),
           ('unifiedhalf2876_previous_typed_descriptor','f64ad_previous_typed_descriptor'),
           ('f64ad_previous_typed_descriptor','scalar_previous_typed_descriptor')]
    for name,callee in chain:
        t=vm.run(E[name],{1:rank,3:1,4:0,5:0})
        need(len(t['events'])==1 and t['events'][0]['target']==list(E[callee])and t['events'][0]['arguments']==(W,rank,shape,1,0,0),'complete actual F32 wrapper forwards exact rank/shape/requires/own/dtype')
        result=current_call_result(t,t['events'][0])
        need(len(t['returns'])==1 and t['returns'][0]['values']==(result,),'F32 wrapper directly returns the actual delegated result')
        wrappers.append(dict(function=name,complete_trace=t,actual_target=callee))
    rows=[]
    for r in range(5):
        t=vm.run(E['scalar_previous_typed_descriptor'],{1:r,3:1,4:0,5:0})
        checked=C.check_constructor(t);paths=[]
        for p in t['returns']:
            seq=F.events(t,p)
            if p['values']==(0,):paths.append(dict(classification='actual zero-return prefix retained',complete_path=p));continue
            need(len(p['values'])==1,'one normal result');node=p['values'][0];d=('descriptor',W,node)
            fills=[e for e in seq if e['target'][1]=='memory_fill'];need(len(fills)==1 and fills[0]['arguments']==(W,d,672,0),'complete fresh descriptor zero dominates normal result')
            last={};all_stores=[];position=seq.index(fills[0])
            for i,e in enumerate(seq):
                if e['target'][1]=='putw':
                    k,b,o=C.address(e['arguments'][1])
                    if k=='descriptor'and b==d:
                        need(i>position,'all initialized descriptor stores follow whole zero');last[o]=e['arguments'][2];all_stores.append(e)
            need(last.get(200)==2 and last.get(304)==1 and last.get(32)==1 and last.get(240)==1,'normal successful F32 allocation-flag0 exact public/live/requires/descriptor240 fields')
            need(664 not in last,'no post-zero view-flag write in complete constructor path')
            need(node[0:4]==('read','getw',W,8),'new result is exact entry next-node value')
            need(dict(p['conditions']).get(expr('compare.ge',node,65536))is False,'exact original next-node guard on every success')
            next_stores=[e for e in seq if e['target'][1]=='putw'and e['arguments'][1]==8]
            need(len(next_stores)==1 and next_stores[0]['arguments']==(W,8,add(node,1)),'successful result publishes exact next-node successor')
            h=last.get(192);need(h is not None and h[0]=='call_result'and h[5]==E['so_slot_new']and h[6:]==(W,1),'tensor handle192 comes from actual family1 creation')
            slot_calls=[e for e in seq if e['target'][1]=='so_slot_lookup'and e['arguments']==(W,1,h)]
            need(slot_calls,'actual same-handle family1 row lookup')
            paths.append(dict(classification='complete normal nonzero constructor',complete_path=p,node=node,descriptor=d,
                 tensor_handle=h,matching_tensor_row_calls=slot_calls,all_descriptor_stores=all_stores,
                 established_words={200:2,304:1,32:1,240:1,664:0},next_node_after=add(node,1),
                 fresh_nonzero_valid_family1_liveness_import='Exact storage-capacity/so_slot_new normal-return admission and ownership premises from the independent constructor/slot proof remain required. No nonzero handle is inferred solely from the absence of an error-header write.'))
        need(any(p['classification']=='complete normal nonzero constructor'for p in paths),'every admitted rank has complete nonzero branch')
        rows.append(dict(rank=r,complete_trace=t,constructor_effect_certificate=checked,complete_paths=paths))
    return dict(status='PASS_COMPLETE_F32_OWN0_NORMAL_RETURN_WORDS',complete_rank_domain=[0,4],wrapper_chain=wrappers,
      scalar_constructor_all_ranks=rows,initial_public_count=2,initial_live=1,initial_view_flags=0,
      initial_requires=1,constructor_allocation_argument=0,initial_descriptor240=1,source_normal_return_facts_not_assumed=True,
      invalid_rank_population_not_claimed_here=True,constructor_callee_frames_remain_explicit=True)
def reference_guards(vm,E,name):
    need(name in('so_version_retain','so_version_release','so_storage_retain'),'exact selected reference operation')
    t=vm.run(E[name]);live_name='so_storage_live'if name=='so_storage_retain'else'so_version_live'
    lookup=[e for e in t['events']if e['target'][1]==live_name]
    need(len(lookup)==1 and lookup[0]['arguments']==(W,F.N),'exact live lookup for supplied handle')
    row=current_call_result(t,lookup[0]);offset=40 if name=='so_storage_retain' else 24
    count_read=[e for e in t['events']if e['target'][1]=='so_uget']
    need(len(count_read)==1 and count_read[0]['arguments']==(W,add(row,offset)),'sole exact source reference count read')
    counts=[]
    for p in t['returns']:
        for cond,want in p['conditions']:
            if isinstance(cond,tuple)and cond[0]=='compare':
                for v in cond[2:]:
                    if isinstance(v,tuple)and v[:4]==('read','so_uget',W,add(row,offset)):counts.append(v)
    need(counts and all(x==counts[0]for x in counts),'one exact reference read value and epoch');count=counts[0]
    zero=expr('compare.eq',row,0);is_retain=name.endswith('retain');cmp=expr('compare.ge',count,4294967295)if is_retain else expr('compare.eq',count,1)
    expected_update=add(count,1)if is_retain else expr('int.sub.wrap',count,1);rows=[]
    for p in t['returns']:
        c=dict(p['conditions']);seq=F.events(t,p);writes=[e for e in seq if e['target'][1]=='so_uput'];drops=[e for e in seq if e['target'][1]=='so_slot_drop']
        if c.get(zero)is True:
            need(p['values']==(1,)and not writes and not drops,'invalid live handle returns one with no counter or retirement effect')
            classification='invalid-live failure'
        elif c.get(cmp)is True:
            need(c.get(zero)is False,'counter branch dominated by nonzero live row')
            if is_retain:
                need(p['values']==(8,)and not writes and not drops,'actual limit refusal precedes every reference write')
                classification='count-limit refusal'
            else:
                need(len(drops)==1 and not writes and drops[0]['arguments']==(W,3,F.N),'count1 branch retires exact family3 handle only')
                need(p['values']==(current_call_result(t,drops[0]),),'retirement return is actual slot-drop status')
                classification='sole-reference retirement'
        else:
            need(c.get(zero)is False and c.get(cmp)is False,'actual checked normal update branch')
            need(len(writes)==1 and not drops and writes[0]['arguments']==(W,add(row,offset),expected_update),'exact single reference-word arithmetic update')
            need(p['values']==(0,),'normal reference update returns zero')
            classification='checked reference update'
        rows.append(dict(classification=classification,complete_path=p,complete_effect_sequence=seq))
    allowed={live_name,'so_uget','so_uput'}|({'so_slot_drop'}if not is_retain else set())
    need(all(e['target'][1]in allowed for e in t['events']),'no hidden writer or unchecked reference callee')
    return dict(status='PASS_ALL_REFERENCE_NORMAL_AND_FAILURE_SOURCE_GUARDS',function=name,complete_trace=t,
      full_classified_paths=rows,live_row=row,reference_count=count,reference_offset=offset,
      integer_rule='Live count is nonzero. Retain normal count<4294967295 makes +1 nonwrapping. Release non-retirement count!=1 therefore has count>=2 and count-1>=1.',
      physical_row_disjointness_required=True,global_counter_accounting_not_inferred=True)
def actual_softmin_entry(vm,E):
    key=E['native_softmin_saved_result_unpack'];prefix=vm.run(key,cuts=('b11',))
    readers={'so_saved_live','graph_saved_check','dptr','getw','so_uget','so_slot_lookup','so_storage_live'}
    imports={'typed_descriptor','so_storage_retain','so_version_retain'};allowed=readers|imports|{'putw','so_uput','terror'}
    for e in prefix['events']:need(e['operation']=='call'and e['target'][1]in allowed,'every actual pre-record prefix call classified')
    paths=[]
    for p in prefix['returns']:
        seq=F.events(prefix,p);writes=[e for e in seq if e['target'][1]in('putw','so_uput')]
        if not p.get('target'):
            need(p['values']==(0,)and not writes,'all normal terminal prefix failures precede direct pair stores')
            paths.append(dict(classification='failed prefix before direct pair stores',complete_path=p,full_effect_sequence=seq));continue
        need(p['target']=='b11'and len(p['values'])==6,'exact real softmin stride-loop entry')
        owner,origin_pointer,node,d,counter,origin=p['values']
        need(owner==W and d==('descriptor',W,node)and origin_pointer==('descriptor',W,origin)and counter==0,'exact protected descriptor, original and zero loop index')
        ctor=[e for e in seq if e['target'][1]=='typed_descriptor'];need(len(ctor)==1,'one actual typed constructor')
        ce=ctor[0];need(ce['arguments'][0]==W and ce['arguments'][3:5]==(1,0),'exact requires1 allocation-flag0 constructor actual arguments')
        def positive_atoms(c,truth):
            if isinstance(c,tuple)and c[0]=='bool.and'and truth:
                return positive_atoms(c[1],True)+positive_atoms(c[2],True)
            if isinstance(c,tuple)and c[0]=='bool.or'and not truth:
                return positive_atoms(c[1],False)+positive_atoms(c[2],False)
            if isinstance(c,tuple)and c[0]=='not':return positive_atoms(c[1],not truth)
            return [(c,truth)]
        atoms=[a for c,t in p['conditions']for a in positive_atoms(c,t)]
        need((expr('compare.eq',ce['arguments'][5],0),True)in atoms,'actual successful geometry conjunction proves constructor dtype0')
        need((expr('compare.le',ce['arguments'][1],4),True)in atoms,'actual successful geometry conjunction proves rank<=4')
        need(current_call_result(prefix,ce)==node,'protected new node is actual constructor result')
        conditions=dict(p['conditions']);need(conditions.get(expr('compare.eq',node,0))is False,'actual constructor nonzero guard dominates continuation')
        data={};tensor={};row=None
        for e in writes:
            k,b,o=C.address(e['arguments'][1])
            if e['target'][1]=='putw':
                need(k=='descriptor'and b==d and o in(16,216,224,232),'complete exact prefix descriptor writes exclude public/live/handle/view state')
                need(o not in data,'one actual descriptor store at each field');data[o]=e
            else:
                need(k=='slot'and b[:3]==('slot',W,1)and o in(16,24,32,40),'complete exact selected family1 row writes')
                need(row is None or row==b,'same complete family1 row throughout prefix');row=b
                need(o not in tensor,'one actual tensor row store at each field');tensor[o]=e
        need(set(data)=={16,216,224,232}and set(tensor)=={16,24,32,40},'all eight actual prefix stores')
        h=row[3];need(h[0:4]==('read','getw',W,add(d,192)),'selected row is derived from the new descriptor192 word')
        for df,tf in((216,16),(224,24)):need(data[df]['arguments'][2]==tensor[tf]['arguments'][2],'complete pair same captured values')
        refs=[]
        for name,field in(('so_storage_retain',216),('so_version_retain',224)):
            es=[e for e in seq if e['target'][1]==name];need(len(es)==1 and es[0]['arguments']==(W,data[field]['arguments'][2]),'actual retain of exact paired handle')
            result=current_call_result(prefix,es[0]);need(conditions.get(expr('compare.ne',result,0))is False,'actual success-status guard for each retain before pair stores')
            refs.append(dict(operation=name,actual_call=es[0],result=result,success_guard=expr('compare.ne',result,0)))
        paths.append(dict(classification='complete established pair before stride loop',complete_path=p,new_node=node,new_descriptor=d,
          original=origin,original_descriptor=origin_pointer,actual_constructor=ce,new_tensor_row=row,
          complete_stores=writes,successful_retains=refs,rank=ce['arguments'][1]))
    loops=[]
    for rank in range(5):
        O=('original_node',);OD=('descriptor',W,O);N=('fresh_node',);ND=('descriptor',W,N)
        for i in range(rank+1):
            raw=vm.run(key,start='b11',initial_values=(W,OD,N,ND,i,O),cuts=('b11','b13'))
            s=F.specialize(raw,read_facts={('getw',W,OD):rank},
                reason='source-admitted rank0..4 is stable across the read-only origin-stride loop and protected separate destination writes')
            copies=[]
            for e in F.trace_events(s):
                need(e['target'][1]in('getw','putw'),'only exact loop word copy primitives')
                if e['target'][1]=='putw':
                    need(i<rank and e['arguments'][0:2]==(W,add(ND,128+8*i)),'exact bounded destination stride field')
                    v=e['arguments'][2];need(v[0:4]==('read','getw',W,add(OD,128+8*i)),'exact matching symbolic source stride value')
                    need(128<=128+8*i and 128+8*i+8<=160,'whole word stays before160')
                    copies.append(e)
            for p in s['returns']:
                if i<rank:need(p.get('target')=='b11'and p['values']==(W,OD,N,ND,i+1,O),'complete exact copy successor')
                else:need(p.get('target')=='b13'and p['values']==(W,N,O)and not copies,'actual exhausted boundary reaches record with same result and origin')
            loops.append(dict(rank=rank,index=i,specialization=s,complete_copy_effects=copies))
    suffix=vm.run(key,start='b13',initial_values=(W,('fresh_node',),('original_node',)))
    need(len(suffix['events'])==1 and suffix['events'][0]['target']==list(E['record'])and suffix['events'][0]['arguments']==(W,('fresh_node',),84,('original_node',),0),'exact original record84 invocation after complete loop')
    need(len(suffix['returns'])==1 and suffix['returns'][0]['values']==(current_call_result(suffix,suffix['events'][0]),),'actual saved-unpack returns the record result itself')
    return dict(status='PASS_EXACT_UPSTREAM_NORMAL_RESULT_AND_RECORD84_BOUNDARY',complete_prefix=prefix,classified_prefix_paths=paths,
      exhaustive_rank_domain_loops=loops,complete_record_suffix=suffix,
      prefix_field_facts_preserved_by_direct_code=True,
      origin_metadata_stability_and_callee_geometry_required=True,
      record_side_effects_not_inferred_from_pre_record_equations=True)
def prove(D,Q,E):
    vm=Trace(D,Q)
    ctor=constructors(vm,E)
    reference=[reference_guards(vm,E,n)for n in('so_storage_retain','so_version_retain','so_version_release')]
    readers=[H.effect_closure(n,D,Q,E)for n in('so_saved_live','graph_saved_check','so_storage_live','so_slot_lookup')]
    entry=actual_softmin_entry(vm,E)
    return dict(schema='heptatorch.ng3951.record84-exact-entry-and-reference-guards.v1',
      status='PASS_SOURCE_BOUND_EXACT_ENTRY_AND_REFERENCE_GUARDS',
      complete_constructor_normal_return=ctor,complete_reference_guard_proofs=reference,
      complete_prefix_reader_closures=readers,actual_softmin_record_boundary=entry,
      whole_ssa_type_maps=[dict(key=list(k),proof=v)for k,v in sorted(vm.type_proofs.items())],
      public_count_at_record_under_stated_callee_frames=2,live_word_at_record_under_stated_frames=1,
      view_flags_at_record_under_stated_frames=0,
      all_global_ownership_and_reference_accounting_proved=False,
      source33_admitted=False,default_runtime_promoted=False,native_executed=False,Torch_executed=False)
