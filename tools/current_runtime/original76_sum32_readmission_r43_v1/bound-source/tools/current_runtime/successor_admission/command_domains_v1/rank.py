"""All return paths of the complete rankn matmul selector on original rows."""
import json,re
from _heptatorch_original_command_v1_common import need,sha

def prove(bodies,historical,G):
    name='ranknmmad3128_selected';_,entry,blocks=G.parse(bodies[name])
    need(entry=='start'and set(blocks)=={'start','kind','parents','ranks','no'},'entire selected function CFG')
    need(bodies['rankn_previous_valid'].replace(b'fn rankn_previous_valid(',b'fn valid(',1)==historical['valid'],'entire original validation called')
    edges={};returns=[];calls=[]
    for label,(_,lines)in blocks.items():
        targets=[]
        for position,line in enumerate(lines):
            m=G.ASSIGN.fullmatch(line)
            if m:
                need(m[3]in{'const','call','compare.eq','compare.ne','compare.lt','compare.le','compare.gt','compare.ge','bool.and','bool.or','select','int.add.wrap'},'pure complete selector instruction')
                if m[3]=='call':
                    callee=json.loads(m[5])['function'];need(callee in{'rankn_previous_valid','dptr','getw','ranknmmad3128_dtype'},'only admitted original lookup and pure dtype calls');calls.append(callee)
                continue
            edge=G.EDGE.fullmatch(line)
            if edge:targets=[edge[1]]if edge[1]else[edge[4],edge[6]]
            else:need(re.fullmatch(r'  ret\([A-Za-z_][A-Za-z0-9_]*\)\n',line)is not None,'entire selector terminator');returns.append(label)
            need(position==len(lines)-1,'final selector terminator')
        edges[label]=targets
    need(set(returns)=={'ranks','no'},'all possible complete function returns considered')
    def walk(label,path):
        need(label not in path,'finite selector CFG')
        for target in edges[label]:need(target in blocks,'declared target');walk(target,path+(label,))
    walk(entry,())
    state=G.Symbol('state');left=G.Symbol('parent-a');right=G.Symbol('parent-b');pa=G.Symbol('descriptor-a');pb=G.Symbol('descriptor-b')
    def dptr(args):
        need(args in((state,left),(state,right)),'actual selected parent descriptor origins');return pa if args[1]==left else pb
    def getw(args):
        need(args in((state,pa),(state,pb)),'only actual parent rank reads');return G.Symbol('original-parent-rank',minimum=0,maximum=4)
    vm=G.GuardVM(bodies,inline={name},readers={'dptr':dptr,'getw':getw})
    need(vm.run(name,(state,left,right),entry='ranks')==0,'all bounded original parent ranks reject extended matmul')
    no=G.GuardVM(bodies,inline={name});need(no.run(name,(),entry='no')==0,'every other return is literal zero')
    return dict(status='PASS_ALL_COMPLETE_SELECTOR_RETURN_PATHS_ON_ORIGINAL_RANKS',root=name,sha256=sha(bodies[name]),all_return_blocks=returns,all_calls=calls,all_original_allocated_descriptor_ranks=[0,4],complete_return_evidence=[vm.evidence(),no.evidence()],original_valid_body_unchanged=True,actual_runtime_tests_still_required=True)
