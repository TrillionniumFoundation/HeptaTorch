"""Development traces of complete public command wrappers on original commands."""
from pathlib import Path
import json
import itertools
from command_domains_work_v2 import load,need,sha
from command_domain_lemmas_v1 import f64_geometry_excludes_original_dtypes

D=Path(__file__).resolve().parent
a,h,G=load()
from guard_abstract_v1 import derive
G=derive((D/"owner-domains-source-v3/basis-constructor/bounded_guard.py").read_bytes(),D/"owner-domains-source-v3/basis-constructor/bounded_guard.py")
geometry=f64_geometry_excludes_original_dtypes(a,G)
rows=[];witnesses={}
for opcode,dtype,live,error in itertools.product([x for x in range(115)if x!=3],range(4),(False,True),(0,9)):
    request=G.Symbol('request');output=G.Symbol('output');state=G.Symbol('state')
    record=G.Symbol('record',minimum=32);at=G.Symbol('at');floor=G.Symbol('floor')
    node=G.Symbol('node',minimum=1,maximum=65535);pointer=G.Symbol('descriptor')
    arguments=(request,output,state,record,at,floor);calls=[]
    inherited=G.Symbol('original-command-return')
    def getr(args):
        need(args[0]==request,'same request')
        where=args[1];need(isinstance(where,G.Symbol)and where.name==record.name,'same record origin')
        return opcode if where.offset==0 else G.Symbol('record-word-'+str(where.offset))
    def getw(args):
        if args[0]==output:
            need(args[1]==G.add(at,16),'complete original reply word read');return G.Symbol('original-reply-word')
        need(args[0]==state,'same state')
        where=args[1]
        if type(where)is int:
            need(where in(0,8,4088),'explicit original header field');return{0:error,8:65536,4088:0}[where]
        need(isinstance(where,G.Symbol)and where.name==pointer.name,'same descriptor origin')
        fields={0:G.Symbol('rank',minimum=0,maximum=4),304:1,576:dtype,32:G.Symbol('requires',minimum=0,maximum=1),40:G.Symbol('kind')}
        need(where.offset in fields,'only explicit descriptor fields '+str(where.offset));return fields[where.offset]
    def dptr(args):
        need(args==(state,node),'current selected node only');return pointer
    def peek(args):
        need(args[0]==state and isinstance(args[1],G.Symbol)and args[1].name.startswith('record-word-'),'original argument handle')
        return node if live else 0
    def old(args):
        need(args==arguments,'all six original command arguments unchanged');calls.append(args);return inherited
    def f64(args):need(args==(state,node),'proved old dtype geometry');return 0
    delegates={'softmin_protocol_previous_command':old,'scalar_peek_public':peek,
               'rankn_previous_scalar_peek_public':peek,'f64ad_geometry':f64}
    readers={'getr':getr,'getw':getw,'dptr':dptr}
    vm=G.GuardVM(a,readers=readers,delegates=delegates,inline=set(a)-set(readers)-set(delegates))
    try:result=vm.run('command',arguments)
    except Exception as error:
        raise ValueError(json.dumps(dict(opcode=opcode,dtype=dtype,live=live,error=str(error),path=vm.path[-14:]),sort_keys=True))from error
    need(result==inherited and calls==[arguments],'one exact original command delegation and result')
    evidence=vm.evidence();key=sha(json.dumps(evidence,sort_keys=True,separators=(',',':')).encode());witnesses.setdefault(key,evidence)
    rows.append(dict(opcode=opcode,dtype=dtype,live=live,error=error,complete_evidence_sha256=key))
report=dict(status='PASS_DEVELOPMENT_COMPLETE_COMMAND_PREFIX',cases=len(rows),rows=rows,complete_evidence=witnesses,
            geometry_postcondition=geometry,actual_native_or_Torch_execution=False)
p=D/'command-prefix-development-v3.json';p.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],cases=len(rows),bytes=p.stat().st_size,sha256=sha(p.read_bytes()))))
