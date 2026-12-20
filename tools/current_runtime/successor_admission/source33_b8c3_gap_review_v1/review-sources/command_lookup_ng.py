"""Actual NG lookup proof with explicit, separately discharged kind provenance.

The two scan kinds are NOT silently removed from the old arbitrary-kind domain.
This module produces a conditional theorem. The original-request constructor
proof and complete actual-owner census must discharge its population premise.
"""
import json,re
from _heptatorch_original_command_v1_common import need,sha
from _heptatorch_original_command_v1_lemmas import readonly_closure

def successful_lookup_is_read_only(a,G):
    """A nonzero old lookup cannot have traversed either error writer."""
    roots={};closures={};allowed={'const','call','compare.eq','compare.ne','compare.lt','compare.le','compare.gt','compare.ge','bool.or','bool.and','bool.not','select','int.add.wrap','int.sub.wrap','int.mul.wrap','bit.and','bit.or','int.cast','int.div.checked','int.rem.checked','int.shl.checked','int.shr.checked'}
    for root in ('rankn_previous_public_node','resolve_handle'):
        name,entry,blocks=G.parse(a[root]);need(name==root,'complete lookup declaration')
        errors=[];calls=[]
        for label,(_,lines)in blocks.items():
            for position,line in enumerate(lines):
                if G.EDGE.fullmatch(line)or re.fullmatch(r'  ret\([A-Za-z_][A-Za-z0-9_]*\)\n',line):
                    need(position==len(lines)-1,'whole lookup terminator');continue
                m=G.ASSIGN.fullmatch(line);need(m is not None and m[3]in allowed,'complete lookup pure SSA operation')
                if m[3]!='call':continue
                extra=json.loads(m[5]);need(set(extra)=={'function'},'one static callee');callee=extra['function'];calls.append(callee)
                if callee=='terror':
                    need(position==len(lines)-2 and lines[-1]=='  ret('+m[1]+')\n','every direct error write returns that zero immediately')
                    errors.append(dict(block=label,instruction=line,return_instruction=lines[-1]))
                elif callee=='resolve_handle':need(root=='rankn_previous_public_node','only explicit indirect error route')
                elif callee not in closures:closures[callee]=readonly_closure(a,callee,G)
        roots[root]=dict(actual_sha256=sha(a[root]),complete_direct_callees=calls,error_tails=errors)
    need(len(roots['rankn_previous_public_node']['error_tails'])==3 and len(roots['resolve_handle']['error_tails'])==1,'all actual error tails')
    state=G.Symbol('same-state');handle=G.Symbol('same-handle');error_rows=[]
    for clean in (False,True):
        writes=[]
        def getw(args):need(args==(state,0),'terror only reads state error');return 0 if clean else G.Symbol('existing-error',minimum=1)
        def putw(args):need(args==(state,0,1),'terror only writes exact error word');writes.append(args);return 0
        vm=G.GuardVM(a,inline={'terror'},readers={'getw':getw},delegates={'putw':putw})
        need(vm.run('terror',(state,1))==0 and len(writes)==int(clean),'all error writes return zero')
        error_rows.append(dict(clean=clean,evidence=vm.evidence()))
    # This actual zero-handle path needs no reader/delegate. It must terminate
    # before any owner table load, independently of every other state word.
    vm=G.GuardVM(a,inline=set(a));need(vm.run('so_tensor_live',(state,0))==0,'zero resolved handle cannot name a live owner')
    no_owner=vm.evidence();calls=[]
    def state_word(args):need(args==(state,0),'only original error-prefix read');return 0
    def resolved_zero(args):need(args==(state,handle),'same original resolution arguments');calls.append('resolve_handle');return 0
    def error_zero(args):need(args==(state,1),'same terminal old error');calls.append('terror');return 0
    vm=G.GuardVM(a,inline={'rankn_previous_public_node','so_tensor_live','so_slot_lookup'},readers={'getw':state_word},delegates={'resolve_handle':resolved_zero,'terror':error_zero})
    need(vm.run('rankn_previous_public_node',(state,handle))==0 and calls==['resolve_handle','terror'],'an indirect resolution error cannot reach a nonzero lookup return')
    return dict(status='PASS_NONZERO_LOOKUP_HAS_NO_WRITES',roots=roots,complete_read_only_callee_closures=closures,error_writer_zero_returns=error_rows,zero_handle_owner_evidence=no_owner,zero_resolution_lookup_evidence=vm.evidence(),conclusion='Every returning nonzero lookup traverses only deterministic scalar operations and fixed-state loads. Repeating it without an intervening write returns the same node and cannot introduce a write.',original_memory_validity_owner_checks_still_required=True,native_executed=False)

def prove(a,previous,h,G,old_lookup):
    # Execute the complete frozen predecessor checker; current bodies are not
    # substituted into that checker or described as predecessor execution.
    ancestor=old_lookup.prove(previous,h,G)
    unchanged=('valid','scalar_peek_public','rankn_previous_valid','rankn_previous_public_node','rankn_previous_scalar_peek_public','native_softmin_protocol_public_count','resolve_handle','terror')
    need(all(a[n]==previous[n]for n in unchanged),'all inherited lookup/error bodies remain whole-byte exact')
    alias='scanad3845_previous_public_node'
    normalized=a[alias].replace(('fn '+alias+'(').encode(),b'fn public_node(',1)
    need(normalized==previous['public_node'],'whole current scan predecessor inverse to exact former public_node')
    need(previous['public_node'].replace(b'fn public_node(',('fn '+alias+'(').encode(),1)==a[alias],'whole alias forward reconstruction')
    purity=successful_lookup_is_read_only(a,G)
    selector=readonly_closure(a,'scanad3845_selected',G)
    rows=[];partitions=((0,63319),(63320,63320),(63321,63321),(63322,G.U64_MAX))
    need(partitions[0][0]==0 and partitions[-1][1]==G.U64_MAX and all(x[1]+1==y[0]for x,y in zip(partitions,partitions[1:])),'entire kind domain, including both new kinds')
    for low,high in partitions:
        state=G.Symbol('state');node=G.Symbol('node',minimum=1,maximum=65535);pointer=G.Symbol('descriptor');kind=low if low==high else G.Symbol('kind',minimum=low,maximum=high)
        def dptr(args):need(args==(state,node),'same selected descriptor');return pointer
        def getw(args):
            need(args[0]==state,'same selector state')
            if args[1]==8:return 65536
            need(args[1]==G.add(pointer,40),'only kind read');return kind
        vm=G.GuardVM(a,inline={'scanad3845_selected'},readers={'dptr':dptr,'getw':getw})
        value=vm.run('scanad3845_selected',(state,node));need(value==int(low in(63320,63321)),'full selector partition')
        rows.append(dict(kind_domain=[low,high],selected=value,evidence=vm.evidence()))
    paths=[]
    for accepted in(False,True):
        for low,high in ((0,63319),(63322,G.U64_MAX)):
            state=G.Symbol('state');handle=G.Symbol('handle');node=G.Symbol('node',minimum=1,maximum=65535);pointer=G.Symbol('descriptor');calls=[]
            inherited=node if accepted else 0
            def old(args):need(args==(state,handle),'exact inherited lookup arguments');calls.append(args);return inherited
            def dptr(args):need(args==(state,node),'same complete old descriptor');return pointer
            def getw(args):
                need(args[0]==state,'same original state')
                if args[1]==8:return 65536
                if args[1]==pointer:return G.Symbol('rank',minimum=0,maximum=4)
                need(args[1]==G.add(pointer,40),'explicit selected kind read');return G.Symbol('kind',minimum=low,maximum=high)
            vm=G.GuardVM(a,inline={'public_node',alias,'scanad3845_selected'},delegates={'rankn_previous_public_node':old},readers={'dptr':dptr,'getw':getw})
            result=vm.run('public_node',(state,handle))
            need(result==inherited and len(calls)==(2 if accepted else 1),'exact old result and success-only read-only repetition')
            paths.append(dict(first_lookup_accepted=accepted,kind_domain=[low,high],old_lookup_calls=len(calls),evidence=vm.evidence()))
    return dict(status='PASS_CONDITIONAL_NG_LOOKUP_THEOREM',original_rank_domain=[0,4],original_public_flag_domain=[0,1],predecessor_complete_lookup_proof=ancestor,unchanged_whole_bodies={n:sha(a[n])for n in unchanged},complete_public_node_alias_inverse=dict(actual_alias=alias,actual_sha256=sha(a[alias]),previous_sha256=sha(previous['public_node']),whole_inverse=True,whole_forward=True),complete_scan_selector_partition=rows,complete_scan_selector_read_only_closure=selector,repeated_successful_lookup=purity,actual_current_wrapper_paths=paths,population_obligation=dict(status='PENDING_SEPARATE_CONSTRUCTOR_SOURCE_AND_ACTUAL_OWNER_PROOF',required='Every descriptor queried by original recipes, including same-frame temporary descriptors, has kind outside {63320,63321}.',arbitrary_original_kind_domain_silently_narrowed=False),native_executed=False,runtime_qualification_transferred=False)
