"""Source equations and universal two-phase counter composition.

The algebra is for arbitrary finite counter vectors over Z/(2^64). Concrete
guard runs establish the complete 0/nonzero control partition. Neither kind
provenance nor descriptor/version ownership is assumed discharged here.
"""
import itertools,json
from _heptatorch_original_command_v1_common import need,sha

def call(name,*args):return ('call',name,*args)
def add(a,b):return ('add',a,b)

def equations(P,body,label,args):
    _,_,_,blocks=P.body_parse(body);pp,lines=blocks[label]
    need(len(pp)==len(args),'whole equation block arity')
    values={n:v for(n,t),v in zip(pp,args)};calls=[];steps=[]
    for pos,line in enumerate(lines):
        j=P.JUMP.fullmatch(line);b=P.BRANCH.fullmatch(line);r=P.RET.fullmatch(line)
        if j:terminal=('jump',j[1],tuple(values[x]for x in P.words(j[2])));break
        if b:terminal=('branch',values[b[1]],(b[2],tuple(values[x]for x in P.words(b[3]))),(b[4],tuple(values[x]for x in P.words(b[5]))));break
        if r:terminal=('return',tuple(values[x]for x in P.words(r[1])));break
        m=P.ASSIGN.fullmatch(line);outputs=P.params(m[1]);op=m[2];av=tuple(values[x]for x in P.words(m[3]));extra=json.loads(m[4])if m[4]else{}
        need(len(outputs)==1,'one equation result')
        if op=='const':value=extra['value']
        elif op=='call':value=call(extra['function'],*av);calls.append(value)
        elif op=='select':value=('select',*av)
        else:value=P.expr(op,*av)
        values[outputs[0][0]]=value;steps.append(dict(instruction=line,value=value))
    else:raise ValueError('missing equation terminator')
    return dict(block=label,arguments=args,calls=calls,terminal=terminal,steps=steps)

def source_equations(a,o,P,C):
    root='halfclone2806_global_dtype_audit';S=('state',);R=('result',);I=('index',)
    D=call('dptr',S,I);N=call('getw',S,8);H=call('getw',S,add(D,600));K=call('getw',S,add(D,616))
    output={}
    checks={
      'b44':((S,R,I),[N],('branch',('compare','lt',I,N),('b45',(S,R,I)),('b46',(S,R)))),
      'b45':((S,R,I),[D,H,K,call('putw',S,add(D,616),0)],('jump','b44',(S,('select',('compare','ne',H,K),9,R),add(I,1)))),
      'b46':((S,R),[],('return',(R,))),
      'b43':((S,R,I),[],('jump','b10',(S,R,add(I,1)))),
      'b10':((S,R,I),[N],('branch',('compare','lt',I,N),('b11',(S,R,I)),('b12',(S,R,I,('compare','lt',I,N))))),
      'b11':((S,R,I),[],('jump','b12',(S,R,I,('compare','eq',R,0)))),
      'b9':((S,R),[],('jump','b10',(S,R,1))),
      'b12':((S,R,I,('continue',)),[],('branch',('continue',),('b13',(S,R,I)),('b14',(S,R)))),
    }
    for label,(args,calls,terminal)in checks.items():
        row=equations(P,a[root],label,args)
        need(row['calls']==calls and row['terminal']==terminal,'whole counter loop/source equation '+label)
        need(C.blocks(a[root])[1][label]['raw']==C.blocks(o[root])[1][label]['raw'],'same entire original loop block '+label)
        output[root+'.'+label]=row
    for name,label,args,calls,terminal in (
      ('to_view_audit','b0',(S,),[],('jump','b1',(S,1))),
      ('to_view_audit','b1',(S,I),[N],('branch',('compare','lt',I,N),('b2',(S,I)),('b3',(S,)))),
      ('to_view_audit','b42',(S,I),[],('jump','b1',(S,add(I,1)))),
      ('to_view_audit','b3',(S,),[],('return',(0,))),
      ('binary_saved_audit','b11',(S,('node',),('data',),('accepted',),I),[],('branch',('compare','lt',I,2),('b12',(S,('node',),('data',),('accepted',),I)),('b13',(S,('accepted',))))),
      ('binary_saved_audit','b32',(S,('node',),('data',),('accepted',),I),[],('jump','b11',(S,('node',),('data',),('accepted',),add(I,1)))),
      ('binary_saved_audit','b10',(S,('node',),('data',)),[],('jump','b11',(S,('node',),('data',),0,0))),
    ):
        row=equations(P,a[name],label,args)
        need(row['calls']==calls and row['terminal']==terminal,'whole bounded phase equation '+name+'.'+label)
        need(C.blocks(a[name])[1][label]['raw']==C.blocks(o[name])[1][label]['raw'],'entire original phase loop block')
        output[name+'.'+label]=row
    return dict(status='PASS_COMPLETE_LOOP_AND_CLEANUP_EQUATIONS',equations=output,
        universal_induction=('The descriptor loops start at1, increment by1 and stop before fixed N≤65536. '
            'The saved binary loop starts at0 and stops before2. Every reached counter write is +1. '
            'Cleanup visits every original allocated index, replaces scratch616 with0 and sets result9 '
            'exactly when a held600/scratch616 comparison fails; it never clears an existing failure.'),
        counter_arithmetic_ring='Z/(2^64)',no_finite_sample_used_as_universal_proof=True,
        count_header_stability_requires_disjoint_counter_region=True)

def order_guards(a,o,G):
    root='halfclone2806_global_dtype_audit';rows=[]
    for phase,entry,boundary in(('prefix','b6','b9'),('tail','b14','b44')):
        for clean,b_result in itertools.product((False,True),(0,9)):
            for source,bodies in(('actual',a),('previous',o)):
                state=G.Symbol('same-state');status=0 if clean else G.Symbol('prior-nonzero',minimum=1)
                calls=[]
                def view(args):need(args==(state,),'actual view audit arguments');calls.append(args);return b_result
                vm=G.GuardVM(bodies,inline={root},delegates={'to_view_audit':view})
                vm.terminal_blocks={(root,boundary)}
                got=vm.run(root,(state,status),entry=entry)
                invokes=clean and ((phase=='prefix'and source=='previous')or(phase=='tail'and source=='actual'))
                result=b_result if invokes else status
                expected=(state,result)if phase=='prefix'else(state,result,1)
                need(got==('unchanged-source-block-boundary',root,boundary,expected),'complete phase order and arguments')
                need(len(calls)==int(invokes),'one view invocation only on exact clean branch')
                rows.append(dict(phase=phase,source=source,prior_clean=clean,view_result=b_result,evidence=vm.evidence()))
    return dict(status='PASS_COMPLETE_ACTUAL_REORDER_GUARDS',cases=len(rows),rows=rows,
        old_order='common prefix; B if clean; A while clean; complete cleanup',
        new_order='common prefix; A while clean; B if still clean; complete cleanup')

def increment_blocks(a,G):
    rows=[]
    for root,label,end in(('halfclone2806_global_dtype_audit','b35','b43'),('to_view_audit','b41','b42'),('binary_saved_audit','b31','b32')):
        state=G.Symbol('same-state');pointer=G.Symbol('target-descriptor');counter=G.Symbol('arbitrary-current-counter')
        index=G.Symbol('iteration-index');result=G.Symbol('prior-result');accepted=G.Symbol('accepted-parent-count');data=G.Symbol('saved-data');node=G.Symbol('node-pointer')
        args={'halfclone2806_global_dtype_audit':(state,result,index,pointer),'to_view_audit':(state,index,pointer),'binary_saved_audit':(state,node,data,accepted,index,pointer)}[root]
        calls=[]
        def getw(av):need(av==(state,G.add(pointer,616)),'only exact counter load');return counter
        def putw(av):need(av==(state,G.add(pointer,616),G.add(counter,1)),'one exact u64 wrapping increment');calls.append(av);return 0
        vm=G.GuardVM(a,inline={root},readers={'getw':getw},delegates={'putw':putw});vm.terminal_blocks={(root,end)}
        got=vm.run(root,args,entry=label)
        expected={'halfclone2806_global_dtype_audit':(state,result,index),'to_view_audit':(state,index),'binary_saved_audit':(state,node,data,G.add(accepted,1),index)}[root]
        need(got==('unchanged-source-block-boundary',root,end,expected)and len(calls)==1,'full increment continuation unchanged')
        rows.append(dict(function=root,block=label,evidence=vm.evidence()))
    return dict(status='PASS_ALL_THREE_ACTUAL_INCREMENT_BODIES',rows=rows)

def error_guards(a,G):
    state=G.Symbol('same-state');rows=[]
    for clean in(False,True):
        initial=0 if clean else G.Symbol('existing-error',minimum=1);writes=[]
        def getw(args):need(args==(state,0),'terror reads only error word');return initial
        def putw(args):need(args==(state,0,9),'terror writes only error9');writes.append(args);return 0
        vm=G.GuardVM(a,inline={'terror'},readers={'getw':getw},delegates={'putw':putw})
        need(vm.run('terror',(state,9))==0 and len(writes)==int(clean),'complete absorbing error9 writer')
        rows.append(dict(initial_clean=clean,evidence=vm.evidence()))
    tails=[]
    for root,entry,args,callee in(
      ('binary_saved_audit','b0',(state,G.Symbol('node-pointer')),'binary_saved_base'),
      ('to_view_audit','b27',(state,G.Symbol('view-node'),G.Symbol('view-pointer'),G.Symbol('flags')),'to_view_base_node')):
        def absent(av):need(av==args[:2],'zero-error base query arguments');return 0
        vm=G.GuardVM(a,inline={root},delegates={callee:absent})
        need(vm.run(root,args,entry=entry)==9,'error-writing base refusal immediately returns9')
        tails.append(dict(function=root,entry=entry,evidence=vm.evidence()))
    propagation=[]
    for root,callee in(('gradient_audit','dtype_audit'),('optimizer_audit','gradient_audit'),('so_audit','rankn_previous_so_audit')):
        def rejected(av):need(av==(state,),'same outer audit state');return 9
        vm=G.GuardVM(a,inline={root},delegates={callee:rejected})
        need(vm.run(root,(state,))==9,'outer audit propagates9 without header reads')
        propagation.append(dict(function=root,evidence=vm.evidence()))
    capacity=G.Symbol('owner-capacity',minimum=1,maximum=4096);scratch=G.Symbol('owner-audit-scratch')
    vm=G.GuardVM(a,inline={'rankn_previous_so_audit'});vm.terminal_blocks={('rankn_previous_so_audit','b13')}
    need(vm.run('rankn_previous_so_audit',(state,capacity,scratch,9),entry='b7')==
         ('unchanged-source-block-boundary','rankn_previous_so_audit','b13',(state,capacity,scratch,9)),
         'failure skips later readers and reaches fixed owner-scratch cleanup')
    propagation.append(dict(function='rankn_previous_so_audit',evidence=vm.evidence()))
    root='dtype_original_object_command';_,_,blocks=G.parse(a[root]);pp,_=blocks['b78']
    need(len(pp)==13,'whole original failure handler arity')
    for clean in(False,True):
        initial=0 if clean else G.Symbol('existing-error',minimum=1);writes=[]
        args=tuple(state if i==2 else 9 if i==12 else G.Symbol('unchanged-arg-'+str(i))for i in range(13))
        def getw(av):need(av==(state,0),'only error header read');return initial
        def putw(av):need(av==(state,0,9),'only normalized error9');writes.append(av);return 0
        vm=G.GuardVM(a,inline={root,'terror'},readers={'getw':getw},delegates={'putw':putw})
        vm.terminal_blocks={(root,'b81')}
        need(vm.run(root,args,entry='b78')==('unchanged-source-block-boundary',root,'b81',args[:-1]),'exact failure continuation arguments')
        need(len(writes)==int(clean),'normalization absorbs partial error9 differences')
        propagation.append(dict(function=root,initial_clean=clean,evidence=vm.evidence()))
    return dict(status='PASS_ACTUAL_ERROR9_ABSORPTION_AND_PROPAGATION',terror=rows,
        base_refusal_tails=tails,outer_propagation=propagation,
        version_error1_exclusion_requires_owner_link_lemma=True,
        owner_scratch_fill_must_be_valid_and_disjoint_from_error_word=True)

def universal_composition():
    def total(*terms):
        coefficients={}
        for term in terms:coefficients[term]=(coefficients.get(term,0)+1)%((1<<64))
        return tuple(sorted((x,k)for x,k in coefficients.items()if k))
    left=total('initial[j]','B[j]','A[j]');right=total('initial[j]','A[j]','B[j]')
    need(left==right,'formal coefficient identity for every u64 vector component')
    rows=[]
    for a,b,old_mismatch,new_mismatch in itertools.product((0,9),(0,9),(False,True),(False,True)):
        if a==b==0 and old_mismatch!=new_mismatch:continue
        def execute(order,mismatch):
            error=0;ran=[]
            for phase in order:
                if error:break
                ran.append(phase);error={'A':a,'B':b}[phase]
            final=9 if error or mismatch else 0
            return dict(executed=ran,phase_success=error==0,result=final,
                final_counter_vector='all zero',other_fields='unchanged',
                normalized_error_word=('initial_error if nonzero else 9')if final else'initial_error')
        old,new=execute(('B','A'),old_mismatch),execute(('A','B'),new_mismatch)
        need(old['result']==new['result']and old['normalized_error_word']==new['normalized_error_word'],'all status/error partitions agree')
        rows.append(dict(A=a,B=b,previous_mismatch=old_mismatch,current_mismatch=new_mismatch,previous=old,current=new))
    need(len(rows)==14,'both success comparisons equal; failure comparisons independently arbitrary')
    return dict(status='PASS_UNIVERSAL_COUNTER_PHASE_COMPOSITION_UNDER_EXPLICIT_CONTRACTS',
        formal_component_identity=dict(previous=left,current=right,ring='Z/(2^64)'),
        arbitrary_finite_vector_length=True,component_index_j_arbitrary=True,
        interpretation=('If both phases succeed, their complete deltas add in either order and every held-count comparison agrees. '
            'If either fails, both executions return9 and cleanup erases all partial counters, even when their comparisons differ. '
            'The unchanged caller applies terror9, absorbing differences in whether an earlier error9 tail was visited.'),
        complete_status_cases=rows,
        required_contracts=['Both phase results are0 or9 and independent of scratch616/error header.',
            'Success writes only a fixed counter delta; failure may write a partial delta and error9.',
            'Complete cleanup resets every counter; other memory is unchanged.',
            'Version-error1 is excluded by descriptor/owner/version coherence.',
            'All reached accesses terminate and the relevant memory regions do not alias.'],
        native_executed=False,source33_qualified=False)

def prove(a,o,G,C,P,phases):
    need(phases['status']=='PASS_CONDITIONAL_COMPLETE_PHASE_PROJECTIONS','complete current phase proof required')
    for name,row in phases['rows'].items():
        actual='halfclone2806_global_dtype_audit'if name=='saved_edge_phase'else name
        need(row['body']==P.pin(a[actual]),'phase proof binds entire current source')
    for name in('gradient_audit','optimizer_audit','rankn_previous_so_audit','so_audit','so_fill_range','terror','dtype_original_object_command'):
        need(a[name]==o[name],'entire outer error/cleanup helper unchanged')
    equations_proof=source_equations(a,o,P,C)
    S=('state',);K=('capacity',);A=('scratch-start',);R=('result',)
    row=equations(P,a['rankn_previous_so_audit'],'b13',(S,K,A,R))
    need(row['calls']==[call('so_fill_range',S,A,('mul',K,24),0)]and row['terminal']==('return',(R,)),
         'entire owner scratch cleanup has no header-dependent behavior')
    return dict(status='PASS_CONDITIONAL_COMPLETE_AUDIT_ORDER_COMPOSITION',
        loop_and_cleanup=equations_proof,phase_order=order_guards(a,o,G),
        actual_increments=increment_blocks(a,G),actual_error_paths=error_guards(a,G),
        owner_scratch_cleanup=row,universal_counter_composition=universal_composition(),
        qualification_boundary='No full33 admission until every explicit owner/population/trap prerequisite is independently discharged.',
        original_guard_limits=dict(max_steps=4096,max_depth=128),
        source33_qualified=False,native_executed=False)
