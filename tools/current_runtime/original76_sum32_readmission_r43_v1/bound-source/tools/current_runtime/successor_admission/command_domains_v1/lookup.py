"""Exact old lookup bodies plus actual bounded-rank wrapper proofs."""
import json
import re

def prove(actual,historical,G):
    def need(x,m):
        if not x:raise ValueError('complete lookup proof: '+m)
    import hashlib
    def sha(x):return hashlib.sha256(x).hexdigest()
    records={};truth=[]
    for flag in(0,1):
        vm=G.GuardVM(actual,inline={'native_softmin_protocol_public_count'})
        result=vm.run('native_softmin_protocol_public_count',(flag,))
        need((result==0)==(flag!=1),'whole public-count predicate equals old predicate on old flags')
        truth.append(dict(flag=flag,result=result,evidence=vm.evidence()))
    for public,alias in [('valid','rankn_previous_valid'),('public_node','rankn_previous_public_node'),('scalar_peek_public','rankn_previous_scalar_peek_public')]:
        body=actual[alias];normalized=body.replace(('fn '+alias+'(').encode(),('fn '+public+'(').encode(),1)
        inverse=[]
        if public!='valid':
            pattern=rb'  public_count:u64 = call\(([A-Za-z_][A-Za-z0-9_]*)\) \{"function":"native_softmin_protocol_public_count"\}\n  ([A-Za-z_][A-Za-z0-9_]*):u64 = const\(\) \{"value":0\}\n  ([A-Za-z_][A-Za-z0-9_]*):bool = compare.eq\(public_count,\2\)\n'
            if public=='scalar_peek_public':pattern=pattern.replace(b'  public_count:',b'  peek_public_count:').replace(b'\\(public_count,',b'\\(peek_public_count,')
            matches=list(re.finditer(pattern,normalized));need(len(matches)==1,'one complete public-count predicate region')
            m=matches[0];before=m[0];after=b'  '+m[2]+b':u64 = const() {"value":1}\n  '+m[3]+b':bool = compare.ne('+m[1]+b','+m[2]+b')\n'
            normalized=normalized[:m.start()]+after+normalized[m.end():];inverse.append(dict(actual=before.decode(),original=after.decode()))
        need(normalized==historical[public],'entire former lookup body preserved, including original errors and all checks: '+public)
        witnesses=[]
        for accepted in(False,True):
            state=G.Symbol('original-state');handle=G.Symbol('original-handle');node=G.Symbol('original-node',minimum=1,maximum=65535);pointer=G.Symbol('original-descriptor')
            inherited=(1 if public=='valid'else node)if accepted else 0;calls=[]
            def old(args):need(args==(state,handle),'exact original alias arguments');calls.append(args);return inherited
            def dptr(args):need(args==(state,handle if public=='valid'else node),'exact admitted descriptor');return pointer
            def getw(args):need(args==(state,pointer),'rank field only');return G.Symbol('original-rank',minimum=0,maximum=4)
            vm=G.GuardVM(actual,inline={public},delegates={alias:old},readers={'dptr':dptr,'getw':getw})
            result=vm.run(public,(state,handle));need(result==inherited and calls==[(state,handle)],'one exact inherited result and no added mutation')
            witnesses.append(dict(accepted=accepted,evidence=vm.evidence()))
        records[public]=dict(actual_sha256=sha(actual[public]),complete_alias_sha256=sha(body),complete_original_sha256=sha(historical[public]),complete_alias_inverse=inverse,witnesses=witnesses)
    return dict(status='PASS_COMPLETE_OLD_LOOKUPS_AND_ORIGINAL_RANK_WRAPPERS',original_rank_domain=[0,4],original_public_flag_domain=[0,1],public_count_predicate=truth,functions=records,original_owner_offset_path_proof_also_required=True,numerical_qualification_transferred=False)


# Keep the entire original proof and all of its predicates as an explicit
# source-continuation obligation; the complete current wrapper is proved first.
_retained_prove = prove
def prove(actual,historical,G):
    import sys
    from _heptatorch_original_command_v1_current_delta import lookup_delta
    C=sys.modules['_heptatorch_original_command_v1_original_routes']
    L=sys.modules['_heptatorch_original_command_v1_lemmas']
    return lookup_delta(actual,historical,G,C,L,_retained_prove)
