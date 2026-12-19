"""Actual complete binary wrappers and retained original error transitions."""
import itertools,json
from _heptatorch_original_command_v1_common import need,sha

def prove(a,h,G,C):
    original_alias='halfscalar2975_previous_binary'
    alias=a[original_alias].replace(('fn '+original_alias+'(').encode(),b'fn binary(',1)
    structural=C.resource_binary_path(dict(a,binary=alias),h)
    for n in('public_f64_binary','terror','putw','getw','dptr','tensor_dtype'):
        need(a[n]==h[n],'complete original binary primitive unchanged: '+n)
    need(a['rankn_previous_valid'].replace(b'fn rankn_previous_valid(',b'fn valid(',1)==h['valid'],
         'complete old validation alias unchanged')
    rows=[];witnesses={};kinds=('zero','outside','dead','live')
    cases=itertools.product((1,2,3,4),range(4),range(4),kinds,kinds,(0,9))
    for opcode,ld,rd,lc,rc,initial in cases:
        outcomes=[]
        for role,bodies in(('actual',a),('canonical',h)):
            state=G.Symbol('state');ln=0 if lc=='zero'else 65536 if lc=='outside'else G.Symbol('left-node',minimum=1,maximum=65535)
            rn=0 if rc=='zero'else 65536 if rc=='outside'else G.Symbol('right-node',minimum=1,maximum=65535)
            lp=G.Symbol('left-descriptor');rp=G.Symbol('right-descriptor');memory={'error':initial,'writes':[]};calls=[]
            returned=G.Symbol('unchanged-original-arithmetic-result')
            def dptr(args):
                need(args[0]==state and args[1]in(ln,rn),'exact original binary operand descriptor')
                return lp if args[1]==ln else rp
            def getw(args):
                need(args[0]==state,'same binary state');where=args[1]
                if type(where)is int:
                    need(where in(0,8,4088),'explicit complete original state header')
                    return{0:memory['error'],8:65536,4088:0}[where]
                need(isinstance(where,G.Symbol)and where.name in(lp.name,rp.name),'original binary descriptor origin')
                left=where.name==lp.name
                fields={0:G.Symbol('arbitrary-original-rank',minimum=0,maximum=4),
                  32:G.Symbol('arbitrary-original-requires',minimum=0,maximum=1),
                  304:0 if(lc if left else rc)=='dead'else 1,576:ld if left else rd}
                need(where.offset in fields,'explicit original binary descriptor field '+str(where.offset))
                return fields[where.offset]
            def putw(args):
                need(args[:2]==(state,0)and args[2]==1,'only exact original failed-validation error write')
                memory['error']=1;memory['writes'].append(1);return 0
            def compute(args):
                need(args==(state,opcode,ln,rn),'complete old arithmetic arguments and order')
                calls.append(args);return returned
            readers={'dptr':dptr,'getw':getw};delegates={'putw':putw,'public_f64_binary':compute}
            vm=G.GuardVM(bodies,readers=readers,delegates=delegates,inline=set(bodies)-set(readers)-set(delegates))
            try:got=vm.run('binary',(state,opcode,ln,rn))
            except Exception as error:
                raise ValueError(json.dumps(dict(case=[opcode,ld,rd,lc,rc,initial],role=role,error=str(error),path=vm.path[-14:]),sort_keys=True))from error
            result=(got,memory['error'],memory['writes'],calls)
            evidence=vm.evidence();key=sha(json.dumps(evidence,sort_keys=True,separators=(',',':')).encode());witnesses.setdefault(key,evidence)
            outcomes.append((result,key))
        need(outcomes[0][0]==outcomes[1][0],'same complete original binary result, error writes and terminal calls')
        rows.append(dict(opcode=opcode,left_dtype=ld,right_dtype=rd,left_class=lc,right_class=rc,
          initial_error=initial,actual_evidence_sha256=outcomes[0][1],canonical_evidence_sha256=outcomes[1][1]))
    return dict(status='PASS_COMPLETE_ORIGINAL_BINARY_SOURCE_PATH_PARTITIONS',cases=len(rows),
      retained_complete_old_copysign_extension_proof=structural,rows=rows,complete_evidence=witnesses,
      old_dtype_domain=[0,1,2,3],old_rank_bounds=[0,4],original_error_writes_executed_in_source_interpreter=True,
      actual_native_tests_still_required=True,numerical_qualification=False)
