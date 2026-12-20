"""Exact public request bound and same-readbuf caller-chain proof.

The theorem is for the real public step route. It does not invent a bound for
arbitrary direct calls to tensor_join. No native buffers or Torch are executed.
"""
import collections,json
from ssa_paths import (ASSIGN,HEADER,JUMP,BRANCH,RET,Trace,body_parse,words,params,
                       expr,need,pin)
import history_effects_ng as H
LIMIT=1048576
W=('buffer',0)
LEN=('buffer_length',W)
BUFFER_TYPES={'buffer','readbuf','mutbuf'}

def all_calls(definitions,resolutions):
    rows=[]
    for key,raw in sorted(definitions.items()):
        for block,(_,lines)in body_parse(raw)[3].items():
            for position,line in enumerate(lines):
                m=ASSIGN.fullmatch(line)
                if m and m[2]=='call':
                    target=resolutions[(key,json.loads(m[4])['function'])]
                    rows.append(dict(caller=key,block=block,position=position,
                                     target=target,instruction=line))
    return rows

def ancestor_census(definitions,resolutions,exports):
    calls=all_calls(definitions,resolutions);reverse=collections.defaultdict(list)
    for row in calls:reverse[row['target']].append(row)
    seen={exports['tensor_join']};todo=list(seen)
    while todo:
        for row in reverse[todo.pop()]:
            if row['caller']not in seen:seen.add(row['caller']);todo.append(row['caller'])
    edges=[r for r in calls if r['caller']in seen and r['target']in seen]
    return seen,edges,calls

def control_edges(raw):
    _,entry,_,blocks=body_parse(raw);rows=[]
    for block,(_,lines)in blocks.items():
        line=lines[-1];j=JUMP.fullmatch(line);b=BRANCH.fullmatch(line)
        if j:rows.append((block,j[1],None))
        elif b:rows.extend(((block,b[2],True),(block,b[4],False)))
        else:need(RET.fullmatch(line)is not None,'every CFG block terminates explicitly')
    return entry,blocks,rows

def reachable(entry,edges,excluded=None):
    adjacency=collections.defaultdict(list)
    for a,b,truth in edges:
        if (a,b,truth)!=excluded:adjacency[a].append(b)
    seen={entry};todo=[entry]
    while todo:
        for b in adjacency[todo.pop()]:
            if b not in seen:seen.add(b);todo.append(b)
    return seen

def request_origins(key,definitions,resolutions):
    """Finite may-origin fixed point over whole CFG, not one sampled path.

    Numeric operations cannot fabricate a readbuf. Unknown buffer-producing
    operations get distinct origin tags and cannot satisfy same-request.
    """
    raw=definitions[key];name,entry,pp,blocks=body_parse(raw)
    header=HEADER.fullmatch(raw.decode().splitlines(keepends=True)[0])
    result_types=words(header[3])
    incoming={b:[set()for _ in bp]for b,(bp,_)in blocks.items()}
    incoming[entry]=[{('input',i)}if t in BUFFER_TYPES else set()for i,(v,t)in enumerate(pp)]
    reached={entry};rounds=0;last_calls={};whole_types=[]
    while True:
        rounds+=1;need(rounds<=10000,'finite origin fixed-point budget')
        changed=False;current_calls={};type_rows=[]
        for block,(bp,lines)in blocks.items():
            if block not in reached:continue
            env={v:(t,set(origin))for (v,t),origin in zip(bp,incoming[block])}
            for position,line in enumerate(lines):
                m=ASSIGN.fullmatch(line)
                if m:
                    output,op=m[1],m[2];args=words(m[3])
                    need(all(a in env for a in args),'every request-origin operand is locally defined')
                    outs=params(output)if output!='_'else ()
                    extra=json.loads(m[4])if m[4]else {}
                    origin_sets=[set()for _ in outs]
                    if op=='call':
                        target=resolutions[(key,extra['function'])]
                        h=HEADER.fullmatch(definitions[target].decode().splitlines(keepends=True)[0])
                        need(tuple(env[a][0]for a in args)==tuple(t for v,t in params(h[2])),
                             'whole resolved call operand types')
                        need(tuple(t for v,t in outs)==words(h[3]),'whole resolved call result types')
                        current_calls[(block,position)]=dict(block=block,position=position,
                            target=target,argument_types=[env[a][0]for a in args],
                            argument_origins=[sorted(env[a][1])for a in args],instruction=line)
                        for i,(v,t)in enumerate(outs):
                            if t in BUFFER_TYPES:origin_sets[i]={('call-result',block,position,i)}
                    elif op in ('borrow.read','borrow.mut'):
                        need(len(args)==len(outs)==1 and env[args[0]][0]in BUFFER_TYPES
                             and outs[0][1]in BUFFER_TYPES,'whole buffer-borrow signature')
                        origin_sets[0]=set(env[args[0]][1])
                    elif op=='select' and outs and outs[0][1]in BUFFER_TYPES:
                        need(len(args)==3 and env[args[0]][0]=='bool'
                             and env[args[1]][0]==env[args[2]][0]==outs[0][1],
                             'whole selected-buffer types')
                        origin_sets[0]=env[args[1]][1]|env[args[2]][1]
                    else:
                        for i,(v,t)in enumerate(outs):
                            if t in BUFFER_TYPES:origin_sets[i]={('other-buffer-result',block,position,i)}
                    for (v,t),origins in zip(outs,origin_sets):
                        need(v not in env,'no local SSA redefinition')
                        env[v]=(t,origins)
                    type_rows.append(dict(block=block,position=position,operation=op,
                        argument_types=[env[a][0]for a in args],result_types=[t for v,t in outs]))
                    continue
                j=JUMP.fullmatch(line);b=BRANCH.fullmatch(line);r=RET.fullmatch(line);edges=[]
                if j:edges=[(j[1],words(j[2]))]
                elif b:
                    need(env[b[1]][0]=='bool','whole request-origin branch type')
                    edges=[(b[2],words(b[3])),(b[4],words(b[5]))]
                else:
                    need(r is not None,'whole request-origin terminator')
                    need(tuple(env[v][0]for v in words(r[1]))==result_types,'whole return types')
                for target,args in edges:
                    need(target in blocks and all(v in env for v in args),'defined whole CFG edge')
                    need(tuple(env[v][0]for v in args)==tuple(t for v,t in blocks[target][0]),
                         'whole CFG edge argument types')
                    if target not in reached:reached.add(target);changed=True
                    for i,v in enumerate(args):
                        old=len(incoming[target][i]);incoming[target][i].update(env[v][1])
                        changed|=len(incoming[target][i])!=old
        last_calls=current_calls;whole_types=type_rows
        if not changed:break
    declared={b for b in blocks}
    need(reached==reachable(entry,control_edges(raw)[2]),'complete syntactic reachability included')
    return dict(key=key,body=pin(raw),status='PASS_WHOLE_CFG_REQUEST_ORIGIN_FIXED_POINT',
        rounds=rounds,blocks_total=len(blocks),reachable_blocks=sorted(reached),
        unreachable_blocks=sorted(declared-reached),
        block_input_origins=[dict(block=b,parameters=blocks[b][0],
            origins=[sorted(s)for s in incoming[b]])for b in sorted(reached)],
        calls=[last_calls[k]for k in sorted(last_calls)],whole_instruction_type_flow=whole_types,
        scope='Buffer-origin and full call/edge types; numeric semantics are not claimed by this fixed point.')

def may_zero(value):
    if type(value)is int:return value==0
    if isinstance(value,tuple)and value[0]=='select':return may_zero(value[2])or may_zero(value[3])
    if isinstance(value,tuple)and value[0]=='call_result':return True
    raise ValueError('unclassified possible frame status '+repr(value))

def frame_bound(definitions,resolutions,exports):
    vm=Trace(definitions,resolutions);done={};active=set()
    def visit(key):
        if key in done:return
        need(key not in active,'acyclic complete frame-validator delegation')
        active.add(key)
        _,_,pp,blocks=body_parse(definitions[key])
        need(pp and tuple(t for _,t in pp)==('readbuf',),'validator takes exactly the original readbuf')
        tr=vm.run(key);delegates=set();paths=[]
        for event in tr['events']:
            need(event['operation']=='call','frame proof permits no hidden write primitive')
            callee=tuple(event['target']);args=event['arguments']
            if callee==exports['getr']:
                need(len(args)==2 and args[0]==W,'frame word reads use same input')
            else:
                need(args==(W,),'validator delegation preserves exact original readbuf')
                delegates.add(callee)
        for callee in sorted(delegates):visit(callee)
        for i,row in enumerate(tr['returns']):
            need(len(row['values'])==1,'one complete validator return')
            value=row['values'][0]
            if not may_zero(value):
                paths.append(dict(path=i,classification='NONZERO_REFUSAL',value=value));continue
            if isinstance(value,tuple)and value[0]=='call_result':
                target=value[5]
                need(target in delegates and value[6:]==(W,),'return exact delegated validator result')
                matching=[tr['events'][n]for n in row['events']
                          if tuple(tr['events'][n]['target'])==target]
                need(matching,'delegated result produced on this source path')
                paths.append(dict(path=i,classification='BOUND_BY_COMPLETE_CALLEE',callee=target))
            else:
                cond=dict(row['conditions'])
                need(cond.get(expr('compare.lt',LEN,32))is False,
                     'all possible-success leaf paths retain source minimum length')
                need(cond.get(expr('compare.gt',LEN,LIMIT))is False,
                     'all possible-success leaf paths retain exact source 1 MiB maximum')
                paths.append(dict(path=i,classification='BOUND_BY_EXACT_SOURCE_GUARDS',
                                  value=value,minimum=32,maximum=LIMIT))
        need(set(tr['blocks_visited'])==set(blocks),'complete validator CFG source coverage')
        done[key]=dict(key=key,body=pin(definitions[key]),complete_trace=tr,
            path_derivations=paths,whole_ssa_type_map=vm.type_proofs[key],
            status='PASS_ZERO_STATUS_IMPLIES_32_LE_LENGTH_LE_1048576')
        active.remove(key)
    visit(exports['frame_valid'])
    readers=H.effect_closure('getr',definitions,resolutions,exports)
    return dict(status='PASS_ALL_ACTUAL_FRAME_VALIDATOR_PATHS',root=exports['frame_valid'],
        minimum=32,maximum=LIMIT,validators=[done[k]for k in sorted(done)],
        complete_word_reader=readers,buffer_length_is_usize64=True,
        no_host_memory_size_assumption=True,no_finite_fixture_substitution=True)

def envelope_gate(definitions,resolutions,exports,edges,origins):
    key=('owners.hepta','step_impl');raw=definitions[key]
    entry,blocks,cfg=control_edges(raw);params0,lines=blocks['envelope']
    need(len(lines)==4,'whole envelope gate body')
    first,second,third=(ASSIGN.fullmatch(x)for x in lines[:3])
    need(first and first[2]=='call'and resolutions[(key,json.loads(first[4])['function'])]==exports['frame_valid'],
         'actual envelope first invokes the real frame validator')
    status=params(first[1])[0][0]
    need(words(first[3])==(params0[0][0],),'frame validator receives the source request parameter')
    need(second and second[2]=='const'and json.loads(second[4])=={'value':0},'exact zero admission status')
    zero=params(second[1])[0][0]
    need(third and third[2]=='compare.eq'and words(third[3])==(status,zero),
         'admission is validator status equal to zero')
    test=params(third[1])[0][0];branch=BRANCH.fullmatch(lines[-1])
    need(branch and branch[1]==test and branch[2]=='start'and branch[4]=='invalid',
         'zero status takes only the original start edge')
    calls=[e for e in edges if e['caller']==key]
    need(len(calls)==1 and calls[0]['target']==exports['entry']and calls[0]['block']=='execute',
         'all same-chain step_impl execution sites are exactly the original entry call')
    original=reachable(entry,cfg);removed=reachable(entry,cfg,('envelope','start',True))
    need('execute'in original and 'execute'not in removed,'validated true edge dominates every execute visit')
    rows=[r for r in origins[key]['calls']if r['target']==exports['frame_valid']]
    need(len(rows)==1 and rows[0]['argument_origins'][0]==[('input',0)],
         'the dominated validator uses exactly the same request identity')
    return dict(status='PASS_EXACT_FRAME_SUCCESS_EDGE_DOMINATES_ENTRY',
        body=pin(raw),complete_cfg_edges=cfg,gate_block_source=lines,
        reachable_without_success_edge=sorted(removed),all_execution_calls=calls,
        retry_does_not_bypass_original_admission=True,request_input_index=0)

def join_request_guards(definitions,resolutions,exports):
    vm=Trace(definitions,resolutions);key=exports['tensor_join']
    tr=vm.run(key,cuts=('b21',))
    request=('buffer',0);owner=('buffer',1);offset=('parameter',4)
    count=('read','getr',request,offset,0)
    remaining=expr('int.sub.wrap',('buffer_length',request),offset)
    capacity=expr('int.div.checked',expr('int.sub.wrap',remaining,8),8)
    guards=[expr('compare.gt',offset,('buffer_length',request)),
            expr('compare.lt',remaining,8),expr('compare.eq',count,0),
            expr('compare.gt',count,capacity)]
    checked=[];expected_size=expr('int.add.wrap',8,expr('int.mul.wrap',count,16))
    for i,row in enumerate(tr['returns']):
        seq=[tr['events'][n]for n in row['events']]
        selected=[e for e in seq if e['target'][1]in('concat_shape','alloc')]
        if not selected:continue
        conditions=dict(row['conditions'])
        need(all(conditions.get(g)is False for g in guards),
             'every count consumer retains all exact original nonwrapping wire/count guards')
        for event in selected:
            if event['target'][1]=='alloc':
                need(event['arguments']==(owner,expected_size),
                     'actual allocation length is exactly 8+16*the guarded request count')
            else:
                need(event['arguments']==(request,owner,('parameter',2),('parameter',3),
                    expr('int.add.wrap',offset,8),count),'shape consumer receives same guarded count')
        checked.append(dict(path=i,consumers=selected,guards=[dict(expression=g,value=False)for g in guards]))
    need(checked and any(e['target'][1]=='alloc'for row in checked for e in row['consumers']),
         'complete reachable allocation count source included')
    return dict(status='PASS_EXACT_WIRE_COUNT_GUARDS_DOMINATE_SHAPE_AND_ALLOCATION',
        complete_entry_segment=tr,whole_ssa_type_map=vm.type_proofs[key],all_consumer_paths=checked)

def prove(definitions,resolutions,exports):
    ancestors,edges,calls=ancestor_census(definitions,resolutions,exports)
    origins={key:request_origins(key,definitions,resolutions)for key in sorted(ancestors)}
    bound=frame_bound(definitions,resolutions,exports)
    edge_proofs=[]
    for edge in edges:
        candidates=[r for r in origins[edge['caller']]['calls']
                    if r['block']==edge['block']and r['position']==edge['position']]
        need(len(candidates)==1,'each actual selected edge has one full origin record')
        row=candidates[0]
        need(row['argument_types'][0]=='readbuf'and row['argument_origins'][0]==[('input',0)],
             'each request-to-tensor_join call forwards the same original readbuf')
        target_params=body_parse(definitions[edge['target']])[2]
        need(target_params[0][1]=='readbuf','forwarded target input zero is readbuf')
        edge_proofs.append(dict(**edge,request_origin=row['argument_origins'][0]))
    gate=envelope_gate(definitions,resolutions,exports,edges,origins)
    call_graph=[(r['caller'],r['target'],None)for r in edges]
    call_cut=(('owners.hepta','step_impl'),exports['entry'],None)
    without=reachable(exports['step'],call_graph,call_cut)
    need(exports['tensor_join']in reachable(exports['step'],call_graph)
         and exports['tensor_join']not in without,
         'every public-step call-graph route to tensor_join crosses the actual guarded entry call')
    count_guards=join_request_guards(definitions,resolutions,exports)
    max_count=(LIMIT-8)//8
    need(max_count==131071 and 8+16*max_count==2097144
         and ((8+16*max_count+15)//16)*16==2097152,
         'exact source-bound arithmetic upper limits')
    return dict(schema='heptatorch.ng3951.public-concat-request-bound.v1',
        status='PASS_PUBLIC_STEP_SOURCE_BOUND_WITH_EXPLICIT_CALLING_SCOPE',
        frame_admission=bound,source_gate=gate,exact_tensor_join_count_guards=count_guards,
        interprocedural_guard_domination=dict(status='PASS_PUBLIC_STEP_CALL_GRAPH_GUARD_CUT',
            removed_call_edge=call_cut,reachable_without_guarded_call=sorted(without),
            target=exports['tensor_join'],bypass_possible=False),
        complete_reverse_call_census=dict(functions=len(ancestors),edges=len(edges),all_linked_calls=len(calls),
             whole_function_bodies=[dict(key=k,**pin(definitions[k]))for k in sorted(ancestors)]),
        complete_request_origin_proofs=[origins[k]for k in sorted(origins)],
        all_actual_request_forwarding_edges=edge_proofs,
        integer_derivation=dict(frame_length_max=LIMIT,
            original_tensor_join_conditions=['0<=offset<=length','length-offset>=8',
              'count>0','count<=floor((length-offset-8)/8)'],
            count_max=max_count,array_requested_bytes_max=8+16*max_count,
            array_aligned_bytes_max=2097152,
            proof=['The source frame bound applies to the same readbuf on all actual ancestor edges.',
              'Unsigned offset>=0 and the existing offset<=length guard make both wire subtractions nonwrapping.',
              'The count guard implies 8*count<=length-offset-8<=1048568.',
              'Consequently count<=131071 and 8+16*count<=2097144<2**64.',
              'For 0<=i<count, offset+8+8*i+8<=offset+8+8*count<=length.',
              'For 0<=i<count, both parent/version words end at most 8+16*count bytes after array base.',
              'Physical span, live/free separation and ownership still require the separate layout/allocator premises.']),
        direct_unframed_tensor_join_scope=dict(bound_proved=False,
            required_count_bound='count <= floor((2**64-1-8)/16)',
            optional_defensive_guard_location='tensor_join b14: after count load/wire bounds, before concat_shape and allocation',
            proposed_condition_if_direct_unrestricted_API_is_admitted='reject count > 1152921504606846975 before forming 8+16*count',
            native_source_changed=False,
            reason='The public route already proves the stronger 1 MiB frame bound. Arbitrary direct exported helper calls are not granted that theorem.'),
        input_alias_and_valid_readbuf_premise='The caller supplies valid immutable HIA readbuf loans with the original ownership discipline.',
        tensor_owner_size_bound_used=False,
        native_executed=False,Torch_executed=False,source33_admitted=False,
        global_live_free_separation_proved=False,full_pytorch_rewrite_complete=False)

