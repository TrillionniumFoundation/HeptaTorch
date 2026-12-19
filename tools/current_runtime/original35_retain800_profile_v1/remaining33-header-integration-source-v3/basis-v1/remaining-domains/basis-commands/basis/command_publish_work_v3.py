"""Development complete original-domain publication wrapper paths."""
from pathlib import Path
import json,itertools
from command_domains_work_v3 import load,need,sha
from guard_abstract_v1 import derive
from command_domain_lemmas_v3 import f64_geometry_excludes_original_dtypes

D=Path(__file__).resolve().parent;a,h,_=load()
G=derive((D/'owner-domains-source-v3/basis-constructor/bounded_guard.py').read_bytes(),D/'owner-domains-source-v3/basis-constructor/bounded_guard.py')
need(a['publish_tensor']==h['publish_tensor'],'entire original publishing body unchanged')
geometry=f64_geometry_excludes_original_dtypes(a,G);rows=[];evidence={}
from command_rank_selection_v1 import prove as rank_prove
rank=rank_prove(a,h,G)
for opcode,dtype,error in itertools.product([x for x in range(115)if x!=3],range(4),(0,9)):
    state=G.Symbol('state');node=G.Symbol('node',minimum=1,maximum=65535);pointer=G.Symbol('descriptor');original=G.Symbol('original-publish-return')if error==0 else 0;calls=[]
    def dptr(args):need(args==(state,node),'one exact publishing descriptor');return pointer
    def getw(args):
        need(args[0]==state,'same original state');where=args[1]
        if type(where)is int:
            need(where in(0,8,4088),'explicit old header field');return{0:error,8:65536,4088:0}[where]
        need(isinstance(where,G.Symbol)and where.name==pointer.name,'same original descriptor')
        fields={0:G.Symbol('rank',minimum=0,maximum=4),32:G.Symbol('requires',minimum=0,maximum=1),40:G.Symbol('kind'),304:1,576:dtype}
        need(where.offset in fields,'explicit old field '+str(where.offset));return fields[where.offset]
    def publish(args):need(args==(state,node),'original publishing arguments');calls.append(args);return original
    def f64(args):need(args==(state,node),'proved non-F64 geometry');return 0
    readers={'dptr':dptr,'getw':getw};delegates={'publish_tensor':publish,'f64ad_geometry':f64,'ranknmmad3128_selected':f64}
    vm=G.GuardVM(a,readers=readers,delegates=delegates,inline=set(a)-set(readers)-set(delegates))
    try:got=vm.run('int64mm2962_publish',(state,node,opcode))
    except Exception as problem:
        raise ValueError(json.dumps(dict(opcode=opcode,dtype=dtype,error=error,problem=str(problem),path=vm.path[-14:]),sort_keys=True))from problem
    if error:
        oldvm=G.GuardVM(h,readers={'getw':getw,'dptr':dptr},inline=set(h)-{'getw','dptr'})
        need(oldvm.run('publish_tensor',(state,node))==0,'entire original publisher returns zero without writes after an existing error')
        need(got==0 and calls in([] ,[(state,node)]),'same original failed-state result and no added writes')
    else:need(got==original and calls==[(state,node)],'one unchanged original publishing call and result')
    trace=vm.evidence();key=sha(json.dumps(trace,sort_keys=True,separators=(',',':')).encode());evidence.setdefault(key,trace)
    rows.append(dict(opcode=opcode,dtype=dtype,error=error,complete_evidence_sha256=key))
report=dict(status='PASS_DEVELOPMENT_COMPLETE_ORIGINAL_PUBLICATION_PATHS',cases=len(rows),rows=rows,complete_evidence=evidence,geometry_postcondition=geometry,rank_postcondition=rank,numeric_qualification=False)
p=D/'command-publish-development-v3.json';p.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(dict(status=report['status'],cases=len(rows),bytes=p.stat().st_size,sha256=sha(p.read_bytes()))))
