"""Development complete-domain checks for current original-command source paths."""
from pathlib import Path
import hashlib
import itertools
import json
import re
import sys
import types

D=Path(__file__).resolve().parent
SOURCE='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
CANONICAL='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
def need(x,message):
    if not x:raise ValueError(message)
def sha(b):return hashlib.sha256(b).hexdigest()
def functions(b):
    m=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',b,re.M|re.S))
    a={x[1].decode():x[0]for x in m};need(len(a)==len(m),'all unique complete bodies');return a
def module(path,raw,name):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def load():
    s=(D/'actual-retained-runtime.hepta').read_bytes();c=(D/'prepared-consumers-originals-v1/restored/callback-originals-repository/tools/current_runtime/source/runtime.hepta').read_bytes()
    need(sha(s)==SOURCE and sha(c)==CANONICAL,'complete actual and historical source pins')
    a,h=functions(s),functions(c)
    p=D/'owner-domains-source-v3/basis-constructor/bounded_guard.py';raw=p.read_bytes()
    need(sha(raw)=='573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6','whole original read-only guard')
    old='                    elif op == "select":\n'
    new=('                    elif op == "bool.not":\n'
         '                        need(kind == "bool" and len(args) == 1 and type(args[0]) is bool and not extra, "pure boolean complement")\n'
         '                        value = not args[0]\n'+old)
    need(raw.count(old.encode())==1,'one exact pure-boolean extension anchor')
    derived=raw.replace(old.encode(),new.encode(),1)
    need(derived.replace(new.encode(),old.encode(),1)==raw,'whole original guard inverse')
    G=module(p,derived,'current_command_guard_private_boolean_extension')
    return a,h,G

def argument_domain(a,h,G,*,keep_evidence=False):
    for n in ('getw','dptr','tensor_dtype','scalar_previous_command_argument','public_optional','terror','putw','resolve_handle'):
        need(a[n]==h[n],'complete unchanged primitive or old dispatch body: '+n)
    from command_domain_lemmas_v1 import f64_geometry_excludes_original_dtypes
    geometry=f64_geometry_excludes_original_dtypes(a,G)
    rows=[];visited=set()
    for opcode,position,dtype,handle_case,error in itertools.product([x for x in range(120)if x!=3],(1,2,3),range(4),('zero','absent','live'),(0,9)):
        result=[]
        for role,bodies in [('actual',a),('canonical',h)]:
            s=G.Symbol('original-state');node=G.Symbol('original-node',minimum=1,maximum=65535)
            handle=0 if handle_case=='zero' else G.Symbol('original-handle',minimum=1)
            pointer=G.Symbol('original-descriptor');state={'error':error,'events':[]}
            def node_lookup(args):
                need(args==(s,handle),'exact original public lookup arguments')
                if state['error']:return 0
                if handle_case!='live':
                    state['error']=1;state['events'].append(('terror',1));return 0
                return node
            def valid(args):
                need(args==(s,node),'original valid node only')
                return 0 if state['error'] else 1
            def dptr(args):
                need(args==(s,node),'original descriptor origin');return pointer
            def getw(args):
                need(args[0]==s,'same original state buffer')
                where=args[1]
                if type(where)is int:
                    fields={0:state['error'],8:65536,4088:0}
                    need(where in fields,'explicit original header field: '+str(where));return fields[where]
                need(isinstance(where,G.Symbol)and where.name==pointer.name,'explicit original descriptor only')
                fields={0:G.Symbol('original-rank',minimum=0,maximum=4),8:G.Symbol('original-numel'),32:G.Symbol('original-requires',minimum=0,maximum=1),40:G.Symbol('original-kind'),304:1,576:dtype,584:G.Symbol('field584'),592:G.Symbol('field592'),608:G.Symbol('field608'),616:G.Symbol('field616'),624:G.Symbol('field624'),632:G.Symbol('field632'),664:G.Symbol('field664')}
                need(where.offset in fields,'explicit original descriptor field: '+str(where.offset))
                return fields[where.offset]
            def terror(args):
                need(args[0]==s and type(args[1])is int,'exact error arguments')
                state['error']=args[1];state['events'].append(('terror',args[1]));return 0
            delegates={'public_node':node_lookup,'rankn_previous_public_node':node_lookup,'valid':valid,'rankn_previous_valid':valid,'terror':terror}
            if role=='actual':
                def f64_geometry(args):
                    need(args==(s,node),'proven non-F64 geometry arguments');return 0
                delegates['f64ad_geometry']=f64_geometry
            readers={'getw':getw,'dptr':dptr}
            inline=set(bodies)-set(delegates)-set(readers)
            vm=G.GuardVM(bodies,readers=readers,inline=inline,delegates=delegates)
            try:value=vm.run('command_argument',(s,opcode,position,handle))
            except Exception as e:
                raise ValueError(json.dumps(dict(case=[opcode,position,dtype,handle_case,error],role=role,error=str(e),path=vm.path[-12:]),sort_keys=True))from e
            visited.update(vm.parsed)
            result.append((value,state['error'],state['events'],vm))
        left,right=result
        need(left[:3]==right[:3],'complete return/error effect mismatch '+repr((opcode,position,dtype,handle_case,error,left[:3],right[:3])))
        row=dict(opcode=opcode,position=position,dtype=dtype,handle=handle_case,initial_error=error,same_return_and_error_effects=True,actual_source_functions=sorted(left[3].parsed),canonical_source_functions=sorted(right[3].parsed))
        if keep_evidence:row.update(actual=left[3].evidence(),canonical=right[3].evidence())
        rows.append(row)
    return dict(status='PASS_DEVELOPMENT_ORIGINAL_COMMAND_ARGUMENT_DOMAIN',geometry_postcondition=geometry,cases=len(rows),actual_visited_bodies={n:sha(a[n])for n in sorted(visited)if n in a},rows=rows,numerical_execution=False)

def main():
    a,h,G=load();report=argument_domain(a,h,G)
    out=D/'command-argument-development-v3.json'
    with out.open('x')as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps(dict(status=report['status'],cases=report['cases'],visited=report['actual_visited_bodies'],report_bytes=out.stat().st_size,report_sha256=sha(out.read_bytes())),sort_keys=True))

if __name__=='__main__':main()
