"""Complete current SSA paths for the original absent-gradient F64 factory.

This is a source-domain checker. It neither creates native observations nor
changes any original factory, owner, response, reference or lifetime assertion.
"""
from pathlib import Path
import hashlib, json, re, sys, types

SOURCE='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'
PREVIOUS='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
CHANGED=('gradient_get_public','retained_query','tensor_row_release')

def need(ok,message):
    if not ok:raise ValueError('NG original F64 factory source: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def functions(raw):
    rows=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S))
    out={r[1].decode():r[0] for r in rows}
    need(len(out)==len(rows),'complete unique function inventory');return out

def prove(source,previous,G,contract,tombstone):
    need(__debug__ and not sys.flags.optimize,'all source predicates enabled')
    need(sha(source)==SOURCE and sha(previous)==PREVIOUS,'complete current and preceding sources')
    A,O=functions(source),functions(previous)
    need(len(A)==3747 and len(O)==3632,'both entire source populations')
    declared=contract['source_functions']
    need(len(declared)==13,'all thirteen original source functions')
    for n,row in declared.items():
        need(O[n]==row['text'].encode() and len(O[n])==row['bytes'] and sha(O[n])==row['sha256'],'complete original body '+n)
    need(tuple(sorted(n for n in declared if A[n]!=O[n]))==CHANGED,'only three changed original factory functions')
    for n in ('dptr','getw','so_slot_lookup','so_uget','retained_enabled','rankn_previous_public_node'):
        need(A[n]==O[n],'complete unchanged primitive '+n)
    alias='scanad3845_previous_tensor_row_release'
    need(A[alias].replace(('fn '+alias+'(').encode(),b'fn tensor_row_release(',1)==O['tensor_row_release'],'entire preserved original release wrapper')
    # The original constructor writes all 84 words. Its complete source body,
    # typed forwarding, and publication are among the ten unchanged bodies.
    words=tombstone['expected_descriptor_words'];need(len(words)==84,'original full descriptor contract')
    rows=[]
    for public in (0,1):
        state=G.Symbol('original-factory-state')
        anchor=G.Symbol('original-next-minus-one',minimum=0,maximum=65532)
        node=G.add(anchor,2);next_node=G.add(anchor,4)
        pointer=G.Symbol('factory-descriptor',minimum=1,maximum=G.U64_MAX-672)
        extent=G.Symbol('allocated-extent',minimum=0,maximum=(1<<30)-16)
        incarnation=G.Symbol('original-incarnation',minimum=1,maximum=G.U64_MAX-3)
        handle=G.Symbol('original-public-handle',minimum=1)
        handles={k:G.Symbol('allocated-owner-handle-'+str(k),minimum=1) for k in (1,2,3)}
        owner_rows={k:G.Symbol('allocated-owner-row-'+str(k),minimum=1,maximum=G.U64_MAX-64) for k in (1,2,3)}
        fields={i*8:v for i,v in enumerate(words)if type(v)is int}
        fields.update({0:1,8:2,16:G.add(extent,1<<63),24:0,32:1,40:0,64:node,96:2,104:0,112:0,120:0,128:1,136:0,144:0,152:0,192:handles[1],200:public,208:0,216:handles[2],224:handles[3],232:0,240:1,304:1,320:incarnation,576:4})
        need(len(fields)==84,'every original descriptor word present')
        tables={
          1:{0:G.Symbol('Tensor-generation',minimum=1,maximum=(1<<32)-1),8:1,16:handles[2],24:handles[3],32:0,40:16,48:node,56:0},
          2:{0:G.Symbol('Storage-generation',minimum=1,maximum=(1<<32)-1),8:1,16:extent,24:16,32:16,40:1,48:1,56:0},
          3:{0:G.Symbol('Version-generation',minimum=1,maximum=(1<<32)-1),8:1,16:0,24:1,32:0,40:0,48:0,56:0}}
        reads=[]
        def getw(args):
            need(args[0]==state,'same complete original state');at=args[1]
            if type(at)is int:
                need(at in (0,8,24,3992,4000,4008,4088),'explicit original session field '+str(at))
                value={0:0,8:next_node,24:G.Symbol('current-epoch',minimum=1),3992:0,4000:0,4008:0,4088:0}[at]
            else:
                need(isinstance(at,G.Symbol)and at.name==pointer.name and at.offset in fields,'full84 descriptor read '+repr(at));value=fields[at.offset]
            reads.append((repr(at),repr(value)));return value
        def dptr(args):need(args==(state,node),'same admitted original node');return pointer
        def slot(args):
            need(args[0]==state and args[1]in handles and args[2]==handles[args[1]],'only exact allocated Tensor/Storage/Version owner handle');return owner_rows[args[1]]
        def uget(args):
            need(args[0]==state,'same owner state');at=args[1]
            for k,p in owner_rows.items():
                if isinstance(at,G.Symbol)and at.name==p.name:
                    need(at.offset in tables[k],'entire owner row offset');return tables[k][at.offset]
            raise ValueError('undeclared owner read '+repr(args))
        def lookup(args):need(args==(state,handle),'exact original public lookup');return node
        for name,args in [('scanad3845_basic',(state,node)),('scanad3845_chain',(state,node)),('scanad3845_input',(state,node)),('gradient_get_public',(state,handle)),('retained_query',(state,handle)),('tensor_row_release',(state,node))]:
            if name=='tensor_row_release' and public:continue
            if name in ('gradient_get_public','retained_query')and not public:continue
            release=[];ret=G.Symbol('entire-original-release-result')
            def previous_release(v):need(v==(state,node),'entire original release arguments');release.append(v);return ret
            readers={'getw':getw,'dptr':dptr,'so_uget':uget,'so_slot_lookup':slot}
            delegates={'rankn_previous_public_node':lookup,alias:previous_release}
            forbidden={'putw','so_uput','terror','atomic_uput','reply_error'}
            vm=G.GuardVM(A,readers=readers,delegates=delegates,inline=set(A)-set(readers)-set(delegates)-forbidden,max_steps=4096)
            try:got=vm.run(name,args)
            except BaseException as error:
                raise ValueError(json.dumps(dict(function=name,public=public,error=str(error),path=vm.path[-20:]),sort_keys=True))from error
            expected=ret if name=='tensor_row_release'else 1 if name in ('scanad3845_basic','scanad3845_chain','scanad3845_input')else 0
            need(got==expected,'complete original factory outcome '+name)
            need((release==[(state,node)])is(name=='tensor_row_release'),'exact release delegation count')
            rows.append(dict(function=name,public=public,expected=repr(expected),evidence=vm.evidence(),state_reads=list(reads)))
    return dict(schema='heptatorch.NG.original-f64-factory-source-domain.v1',status='PASS_CURRENT_FULL_SSA_ORIGINAL_FACTORY_DOMAIN_ONLY',source_sha256=sha(source),previous_source_sha256=sha(previous),source_functions={n:dict(bytes=len(A[n]),sha256=sha(A[n]))for n in declared},changed_functions=list(CHANGED),rows=rows,rank=1,shape=[2],dtype=4,requires_grad=True,kind=0,gradient_bindings=[0,0,0],complete84_descriptor_and_three_owner_rows=True,original_guard_limits_unchanged=True,all_original_native_factory_and_owner_assertions_still_required=True,native_execution_performed=False,numerical_qualification_transferred=False)
