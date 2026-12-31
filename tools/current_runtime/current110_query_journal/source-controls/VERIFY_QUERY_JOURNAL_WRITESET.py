"""Complete callsite write-set and selected-entry control verification.

The entry fixtures are explicit cut tests, not native execution or a substitute
for full-query semantic execution. No original result is rewritten.
"""
from collections import deque
import hashlib
import json
from pathlib import Path
import re
import struct
import zipfile
import zlib

BASE = Path('/tmp/heptatorch-numeric-query-journal-recovery-v2/archive')
RUNTIME = Path('/tmp/heptatorch-numeric-query-journal-recovery-v2/baseline/source82/tools/current_runtime/source/runtime.hepta')
OUT = Path('/tmp/heptatorch-numeric-query-journal-recovery-v2/complete-writeset-recovery-v3')
EXPECTED = {'bytes':15697409,'sha256':'38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'}
HEADERS = [0,48,56,80,96,104,4016,4088,8192]
MASK = (1 << 64) - 1

def need(v,m):
    if not v: raise AssertionError(m)

def pin(b):
    return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}

def enc(v):
    return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def parse(text):
    out={}
    for m in re.finditer(r'^fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\([^\n]*\) entry\((\w+)\)\n([\s\S]*?)^end\n',text,re.M):
        name,params,returns,entry,body=m.groups()
        blocks={}
        for b in re.finditer(r'^block (\w+)\(([^\n]*)\)\n([\s\S]*?)(?=^block |\Z)',body,re.M):
            bn,bp,bl=b.groups()
            blocks[bn]={'params':[x.split(':')[0] for x in bp.split(',') if x],
                        'lines':[x.strip() for x in bl.splitlines() if x.strip()]}
        out[name]={'text':m[0],'params':[x.split(':')[0] for x in params.split(',') if x],
                   'entry':entry,'blocks':blocks,'calls':re.findall(r'"function":"(\w+)"',m[0])}
    return out

def instruction(line):
    m=re.fullmatch(r'(.+?) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?',line)
    need(m is not None,'parse complete instruction: '+line)
    left,op,args,meta=m.groups()
    lhs=[x.split(':')[0] for x in left.split(',')]
    return lhs,op,[x for x in args.split(',') if x],json.loads(meta) if meta else {}

def edge(text):
    m=re.fullmatch(r'(\w+)\(([^)]*)\)',text)
    need(m is not None,'edge '+text)
    return m[1],[x for x in m[2].split(',') if x]

def edges(line):
    if line.startswith('jump '):return None,[edge(line[5:])]
    m=re.fullmatch(r'branch (\w+) (\w+\([^)]*\)) (\w+\([^)]*\))',line)
    need(m is not None,'branch '+line)
    return m[1],[edge(m[2]),edge(m[3])]

def value(op,a,meta):
    if op=='const':return meta['value']
    if op=='select':
        return a[1] if a[0] is True else a[2] if a[0] is False else (a[1] if a[1]==a[2] else None)
    if op=='bool.and':
        return False if False in a else None if None in a else all(a)
    if op=='bool.or':
        return True if True in a else None if None in a else any(a)
    if op=='bool.not':return None if a[0] is None else not a[0]
    if any(x is None for x in a):return None
    if op.startswith('compare.'):
        return {'eq':lambda:a[0]==a[1],'ne':lambda:a[0]!=a[1],
                'lt':lambda:a[0]<a[1],'le':lambda:a[0]<=a[1],
                'gt':lambda:a[0]>a[1],'ge':lambda:a[0]>=a[1]}[op[8:]]()
    if op=='int.cast':return int(a[0])
    if op.startswith('int.add'):return (a[0]+a[1])&MASK
    if op.startswith('int.sub'):return (a[0]-a[1])&MASK
    if op.startswith('int.mul'):return (a[0]*a[1])&MASK
    if op.startswith('int.shl'):return (a[0]<<a[1])&MASK
    if op.startswith('int.shr'):return a[0]>>a[1]
    if op.startswith('int.div'):return a[0]//a[1]
    if op.startswith('int.rem'):return a[0]%a[1]
    if op=='bit.and':return a[0]&a[1]
    if op=='bit.or':return a[0]|a[1]
    if op=='bit.xor':return a[0]^a[1]
    return None

def closure(F,roots):
    seen=set();q=list(roots)
    while q:
        n=q.pop()
        if n in seen:continue
        need(n in F,'complete callee body '+n)
        seen.add(n);q.extend(F[n]['calls'])
    return seen

def abstract(F,name,arguments):
    """Monotone constant propagation; joins widen conflicting constants."""
    f=F[name];states={f['entry']:arguments};q=deque([f['entry']]);visited=set();calls=[];steps=0
    while q:
        bn=q.popleft();b=f['blocks'][bn];env=dict(zip(b['params'],states[bn]));visited.add(bn);steps+=1
        need(steps<10000,'finite abstract CFG')
        for line in b['lines'][:-1]:
            lhs,op,args,meta=instruction(line);a=[env[x] for x in args]
            v=None if op=='call' else value(op,a,meta)
            if op=='call':calls.append({'block':bn,'callee':meta['function'],'arguments':a,'line':line})
            for n in lhs:env[n]=v
        term=b['lines'][-1]
        if term.startswith('ret('):continue
        cond,dests=edges(term)
        if cond is not None:
            c=env[cond]
            if c is True:dests=dests[:1]
            elif c is False:dests=dests[1:]
        for target,args in dests:
            incoming=[env[x] for x in args]
            need(len(incoming)==len(f['blocks'][target]['params']),'abstract edge arity')
            if target not in states:states[target]=incoming;q.append(target)
            else:
                prior=states[target];joined=[a if a==b else None for a,b in zip(prior,incoming)]
                if joined!=prior:states[target]=joined;q.append(target)
    return {'function':name,'reachable_blocks':sorted(visited),'all_states':states,'calls':calls,'iterations':steps}

class EntryCutVM:
    """Execute actual wrapper/query/finish/sync code with explicitly listed cuts."""
    def __init__(self,F,state,action,error,saved,view):
        self.F=F;self.state=state;self.action=action;self.error=error;self.saved=saved;self.view=view
        self.calls=[];self.blocks=[];self.writes=[];self.steps=0
    def run(self,name,args):
        self.calls.append(name)
        if name in ('native_f32_graph_external_owner_r46_v1','rankn_previous_public_node'):
            if self.error:
                struct.pack_into('<Q',self.state,0,self.error);self.writes.append((0,8,'explicit-query-error-cut'))
            if self.saved is not None:
                struct.pack_into('<Q',self.state,4016,self.saved);self.writes.append((4016,8,'explicit-query-saved-error-cut'))
            return 1
        if name=='native_half_complex_owned_graph_type_admit_r47_v1':return True
        if name=='to_view_base_node':return 2
        f=self.F[name];bn=f['entry'];vals=args
        while True:
            b=f['blocks'][bn];need(len(vals)==len(b['params']),'VM arity '+name+'/'+bn)
            env=dict(zip(b['params'],vals));self.blocks.append(name+'/'+bn)
            for line in b['lines']:
                self.steps+=1;need(self.steps<1000000,'bounded control fixture')
                if line.startswith('ret('):
                    a=[env[x] for x in line[4:-1].split(',') if x]
                    return a[0] if len(a)==1 else tuple(a)
                if line.startswith(('branch ','jump ')):
                    cond,dests=edges(line);target,av=dests[0 if cond is None or env[cond] else 1]
                    bn=target;vals=[env[x] for x in av];break
                lhs,op,av,meta=instruction(line);a=[env[x] for x in av]
                if op=='call':v=self.run(meta['function'],a)
                elif op=='buffer.len':v=len(a[0])
                elif op=='buffer.load':v=a[0][a[1]]
                elif op=='buffer.store':
                    need(0<=a[1]<len(a[0]),'bounded byte store');a[0][a[1]]=a[2]&255;v=None
                    if a[0] is self.state:self.writes.append((a[1],1,name))
                elif op=='buffer.fill_range':
                    need(a[1]+a[2]<=len(a[0]),'bounded fill');a[0][a[1]:a[1]+a[2]]=bytes([a[3]&255])*a[2];v=None
                    if a[0] is self.state:self.writes.append((a[1],a[2],name))
                else:
                    v=value(op,a,meta);need(v is not None,'supported concrete instruction '+line)
                if len(lhs)==1:env[lhs[0]]=v
                else:
                    need(isinstance(v,tuple) and len(v)==len(lhs),'multiple result fixture')
                    env.update(zip(lhs,v))

def main():
    need(not OUT.exists(),'fresh write-set proof root')
    raw=RUNTIME.read_bytes();need(pin(raw)==EXPECTED,'whole actual runtime')
    F=parse(raw.decode());need(len(F)==4470,'all original runtime definitions')
    groups={'action2':closure(F,['native_f32_graph_external_owner_r46_v1']),
            'action3':closure(F,['rankn_previous_public_node','native_half_complex_owned_graph_type_admit_r47_v1']),
            'synchronization':closure(F,['to_view_sync_requires']),
            'state_header':closure(F,['state_header'])}
    need([len(groups[k]) for k in groups]==[395,392,205,13],'full independent closures')
    need('gradient_get_public' not in groups['action2']|groups['action3'],'Getter147 is outside both query closures')
    bodies=set().union(*groups.values())
    sinks={};sites=[]
    for gn,C in groups.items():
        primitive=[];putw=[]
        for n in sorted(C):
            for bn,b in F[n]['blocks'].items():
                for line in b['lines'][:-1]:
                    lhs,op,args,meta=instruction(line)
                    if op.startswith(('buffer.store','buffer.fill','buffer.copy','buffer.try_new','owner.drop','borrow.mut')):
                        primitive.append({'function':n,'block':bn,'op':op,'line':line})
                    if op=='call' and meta['function']=='putw':putw.append({'function':n,'block':bn,'arguments':args,'line':line})
                    if op=='call' and meta['function'] in ('f64dag_collect_v1','normalization_activation_collect32_r46_v1'):
                        sites.append({'group':gn,'caller':n,'block':bn,'callee':meta['function'],'arguments':args,'line':line})
        need(all(x['function']=='putw' and x['op']=='buffer.store' for x in primitive),'only complete putw primitive in '+gn)
        sinks[gn]={'primitive':primitive,'all_direct_putw_calls':putw}
    expected={'f64dag_collect_v1','normalization_activation_collect32_r46_v1','graph_saved_check','layernorm_original_graph_saved_check_r46_v1','normalization_cast_complex32_leaf_r47_v1','normalization_cast_fp8_leaf_r47_v1','terror'}
    for gn in ('action2','action3'):need({s['function'] for s in sinks[gn]['all_direct_putw_calls']}==expected,'every direct store-caller '+gn)
    need({s['function'] for s in sinks['synchronization']['all_direct_putw_calls']}=={'terror','to_view_sync_requires'},'all sync store-callers')
    need(not sinks['state_header']['all_direct_putw_calls'],'header admission has no writes')
    unique={(x['caller'],x['block'],x['callee'],tuple(x['arguments'])) for x in sites}
    need(len(unique)==2 and {x[0] for x in unique}=={'normalization_activation_boundary_r46_v1'},'all collector callsites, not shortest paths')
    callsite_proofs=[]
    for caller,bn,callee,args in sorted(unique):
        env={n:None for n in F[caller]['blocks'][bn]['params']}
        found=False
        for line in F[caller]['blocks'][bn]['lines'][:-1]:
            lhs,op,av,meta=instruction(line);a=[env[x] for x in av]
            if op=='call' and meta['function']==callee:
                need(len(a)==6 and a[-1]==0,'entire collector output pointer is exact constant zero')
                callsite_proofs.append({'caller':caller,'block':bn,'callee':callee,'arguments':av,'abstract_values':a,'full_block':F[caller]['blocks'][bn]});found=True
            v=None if op=='call' else value(op,a,meta)
            for n in lhs:env[n]=v
        need(found,'actual collector callsite present')
    out_proofs=[]
    for name in ('f64dag_collect_v1','normalization_activation_collect32_r46_v1'):
        a=[None]*len(F[name]['params']);a[-1]=0;p=abstract(F,name,a)
        need(not any(x['callee']=='putw' for x in p['calls']),'no optional-output stores reachable for out=0')
        out_proofs.append(p)
    allowed={0,4016};constant_store_proofs=[]
    for n in sorted(expected-{'f64dag_collect_v1','normalization_activation_collect32_r46_v1'}):
        for bn,b in F[n]['blocks'].items():
            env={x:None for x in b['params']}
            for line in b['lines'][:-1]:
                lhs,op,av,meta=instruction(line);a=[env[x] for x in av]
                if op=='call' and meta['function']=='putw':
                    need(a[1] in allowed,'all query store offsets exactly 0 or 4016')
                    constant_store_proofs.append({'function':n,'block':bn,'byte_offset':a[1],'line':line,'full_block':b})
                v=None if op=='call' else value(op,a,meta)
                for x in lhs:env[x]=v
    # Full original wrapper code is exercised through the real entry symbol.
    request=None
    with zipfile.ZipFile(BASE/'complete.zip') as z:
        with z.open('original3043-matching/result/actual/batches/0000/native/requests.frames.bin') as stream:
            for _ in range(1000):
                h=stream.read(16);need(len(h)==16,'real request prefix');_,length=struct.unpack('<8sQ',h);b=stream.read(length)
                if length==96 and struct.unpack_from('<Q',b,32)[0]==96 and struct.unpack_from('<Q',b,48)[0]==7:
                    request=b;break
    need(request is not None,'real selected request envelope')
    fixtures=[];all_wrapper=set()
    for action in (2,3):
        for error in (0,5,6,7):
            for family in (0,217,220):
                for view in (False,True):
                    r=bytearray(request);struct.pack_into('<Q',r,56,action);r[64:96]=bytes(32)
                    state=bytearray(200000)
                    def put(off,n):struct.pack_into('<Q',state,off,n)
                    put(8,4);put(4096,16384);put(4088,family);put(4016,999)
                    for node in (1,2,3):put(16384+node*672,1)
                    put(16384+2*672+32,1)
                    if view:put(16384+672+304,1);put(16384+672+664,1)
                    before=bytes(state);out=bytearray(512);vm=EntryCutVM(F,state,action,error,777 if error==6 else None,view)
                    returned=vm.run('entry',[r,out,state,bytearray(5056)])
                    ranges=[(n,n+8) for n in HEADERS]+[(16384+n*672+32,16384+n*672+40) for n in (1,2,3)]
                    need(all(any(a<=off and off+length<=b for a,b in ranges) for off,length,_ in vm.writes),'all complete selected-entry writes covered by journal')
                    need('gradient_get_public' not in vm.calls,'no Getter147 selected entry call')
                    qindex=vm.calls.index('native_f32_owned_graph_query_r46_v1')
                    if error==0:
                        findex=vm.calls.index('finish_command');sindex=vm.calls.index('to_view_sync_requires')
                        need(qindex<findex<sindex,'original query/finish/sync order')
                        need(returned==64 and struct.unpack_from('<Q',out,24)[0]==0,'normal original reply')
                    else:need(returned in (32,64) and struct.unpack_from('<Q',out,24)[0]==error,'original refusal reply '+str((action,error,family,view,returned,struct.unpack_from('<Q',out,24)[0],struct.unpack_from('<Q',state,0)[0])))
                    restored=bytearray(state)
                    for a,b in ranges:restored[a:b]=before[a:b]
                    need(restored==before,'complete journal recovery includes all writes')
                    all_wrapper.update(vm.calls)
                    fixtures.append({'action':action,'error_cut':error,'family':family,'view_fixture':view,'returned':returned,
                        'state_before':pin(before),'state_after':pin(state),'reply':pin(out[:returned]),
                        'writes':vm.writes,'complete_call_sequence':vm.calls,'complete_block_sequence':vm.blocks,
                        'whole_recovery_equal':True})
    bodies|=all_wrapper
    complete={'runtime':EXPECTED,'groups':{k:sorted(v) for k,v in groups.items()},'store_sinks':sinks,
              'all_collector_callsites':callsite_proofs,'collector_out_zero_cfg':out_proofs,'constant_query_stores':constant_store_proofs,
              'entry_cut_fixtures':fixtures,'complete_body_bindings':{n:{**pin(F[n]['text'].encode()),'whole_utf8':F[n]['text']} for n in sorted(bodies)}}
    rawproof=enc(complete);packed=zlib.compress(rawproof,9);d=zlib.decompressobj();need(d.decompress(packed)+d.flush()==rawproof and d.eof and not d.unused_data,'strict whole proof roundtrip')
    OUT.mkdir();(OUT/'COMPLETE_WRITESET.json.zlib').write_bytes(packed)
    report={'schema':'heptatorch.original3043.query-journal.complete-write-set.v1','status':'PASS_STATIC_AND_CONTROL_CUTS',
            'runtime':EXPECTED,'closure_counts':{k:len(v) for k,v in groups.items()},'all_collector_callsites':len(unique),
            'all_direct_query_store_callers':sorted(expected),'enabled_query_owner_word_offsets':[0,4016],
            'journal_header_word_offsets':HEADERS,'journal_descriptor_words':'dptr(i)+32 for every 1 <= i < original header[8]',
            'entry_cut_fixtures':len(fixtures),'complete_source_bodies':len(bodies),
            'proof':{'compressed':pin(packed),'decoded':pin(rawproof)},
            'cut_scope':['native_f32_graph_external_owner_r46_v1','rankn_previous_public_node','native_half_complex_owned_graph_type_admit_r47_v1','to_view_base_node'],
            'full_query_semantics_execution':None,'native_execution':None,'original3043_qualification':None,
            'method':'all full callsites and all direct primitive/store sites; monotone CFG constant propagation proves both optional outputs unreachable when out=0; real full entry/query/finish/sync control executed with explicit root/view-base cuts and complete byte write journal'}
    (OUT/'REPORT.json').write_bytes(enc(report));need(RUNTIME.read_bytes()==raw,'final complete source reread')
    print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
