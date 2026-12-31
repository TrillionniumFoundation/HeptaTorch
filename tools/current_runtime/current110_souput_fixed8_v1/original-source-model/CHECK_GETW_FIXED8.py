"""Execute complete old/new HIA readers, including unchanged tagged addressing.

This is a bounded source-model check. It grants no native or 3043 admission.
"""
from pathlib import Path
import argparse,collections,gzip,hashlib,json,re,struct,time
MASK=(1<<64)-1
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def parse(raw):
    out={}
    for m in re.finditer(r'^fn (\w+)\(([^\n]*)\) -> \([^\n]*\) effects\([^\n]*\) entry\((\w+)\)\n([\s\S]*?)^end\n',raw,re.M):
        n,params,start,body=m.groups();blocks={}
        for b in re.finditer(r'^block (\w+)\(([^\n]*)\)\n([\s\S]*?)(?=^block |\Z)',body,re.M):
            blocks[b[1]]=([x.split(':')[0] for x in b[2].split(',') if x],[x.strip() for x in b[3].splitlines() if x.strip()])
        out[n]={'text':m[0],'start':start,'blocks':blocks,'calls':re.findall(r'"function":"(\w+)"',m[0])}
    return out
class Trap(Exception):
    def __init__(self,offset,length):self.data={'operation':'buffer.load','offset':offset,'buffer_bytes':length}
class VM:
    def __init__(self,funcs):self.f=funcs;self.reads=[];self.calls=[];self.steps=0
    def run(self,name,args):
        self.calls.append(name);f=self.f[name];bn=f['start'];values=args
        while True:
            params,lines=f['blocks'][bn];need(len(params)==len(values),'whole block arity');e=dict(zip(params,values))
            for l in lines:
                self.steps+=1;need(self.steps<20000,'bounded complete reader')
                if l.startswith('ret('):
                    a=[e[x] for x in l[4:-1].split(',') if x];return a[0] if len(a)==1 else tuple(a)
                if l.startswith(('jump ','branch ')):
                    if l.startswith('jump '):t=l[5:]
                    else:
                        b=re.fullmatch(r'branch (\w+) (\w+\([^)]*\)) (\w+\([^)]*\))',l);need(b is not None,'whole branch');t=b[2] if e[b[1]] else b[3]
                    b=re.fullmatch(r'(\w+)\(([^)]*)\)',t);need(b is not None,'whole edge');bn=b[1];values=[e[x] for x in b[2].split(',') if x];break
                m=re.fullmatch(r'(.+?) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?',l);need(m is not None,'whole instruction')
                left,op,aa,mm=m.groups();args=[e[x] for x in aa.split(',') if x];meta=json.loads(mm) if mm else {}
                if op=='const':v=meta['value']
                elif op=='call':v=self.run(meta['function'],args)
                elif op=='buffer.load':
                    b,i=args;self.reads.append({'offset':i,'value':b[i] if 0<=i<len(b) else None})
                    if not 0<=i<len(b):raise Trap(i,len(b))
                    v=b[i]
                elif op=='int.cast':v=int(args[0])&MASK
                elif op=='int.add.wrap':v=(args[0]+args[1])&MASK
                elif op=='int.mul.wrap':v=(args[0]*args[1])&MASK
                elif op=='int.sub.wrap':v=(args[0]-args[1])&MASK
                elif op=='int.shl.checked':need(0<=args[1]<64,'actual checked shift bound');v=(args[0]<<args[1])&MASK
                elif op=='int.shr.checked':need(0<=args[1]<64,'actual checked shift bound');v=args[0]>>args[1]
                elif op=='bit.and':v=args[0]&args[1]
                elif op=='bit.or':v=args[0]|args[1]
                elif op.startswith('compare.'):
                    a,b=args;v={'lt':a<b,'le':a<=b,'eq':a==b,'ne':a!=b,'gt':a>b,'ge':a>=b}[op[8:]]
                else:raise AssertionError('unsupported complete source operation '+op)
                fields=left.split(',');need(len(fields)==1,'single-result reader');e[fields[0].split(':')[0]]=v

def execution(f,raw,address):
    vm=VM(f)
    try:o={'return':vm.run('getw',[raw,address]),'trap':None}
    except Trap as e:o={'return':None,'trap':e.data}
    return {'outcome':o,'reads':vm.reads,'calls':vm.calls,'instructions':vm.steps}
def compare(a,b,raw,address):
    x=execution(a,raw,address);y=execution(b,raw,address)
    need({k:x[k] for k in ('outcome','reads','calls')}=={k:y[k] for k in ('outcome','reads','calls')},'return/complete ordered read bytes/calls/first trap equal')
    return x,y
def main():
    a=argparse.ArgumentParser();a.add_argument('--runtime',type=Path,required=True);a.add_argument('--relation',type=Path,required=True);a.add_argument('--output',type=Path,required=True);q=a.parse_args()
    need(not q.output.exists(),'fresh model output');q.output.mkdir(parents=True);start=time.monotonic()
    raw=q.runtime.read_bytes();need(pin(raw)=={'bytes':15697409,'sha256':'38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'},'whole current runtime')
    rb=q.relation.read_bytes();r=json.loads(rb);f=parse(raw.decode());need(len(f)==4470,'all4470 original definitions');old=r['before']['whole_utf8'];new=r['after']['whole_utf8'];need(f['getw']['text']==old,'complete frozen old body')
    g=dict(f);g.update(parse(new));closure=set();queue=['getw']
    while queue:
        n=queue.pop()
        if n in closure:continue
        closure.add(n);queue.extend(f[n]['calls'])
    need(closure=={'getw','object_address','so_uget','so_data_base'},'complete four-body address closure')
    need(f['getw']['calls']==g['getw']['calls']==['object_address'],'one unchanged address-mapping call')
    for n in closure-{'getw'}:need(f[n] is g[n],'all actual address helpers retained')
    cases=[];sizes=collections.Counter();traps=0
    def one(label,b,address):
        nonlocal traps
        before=pin(b);x,y=compare(f,g,b,address);need(pin(b)==before,'no state mutation')
        traps+=int(x['outcome']['trap'] is not None);sizes[(x['instructions'],y['instructions'])]+=1
        cases.append({'label':label,'input':before,'address':address,'outcome':x['outcome'],'complete_reads':x['reads'],'calls':x['calls'],'old_instructions':x['instructions'],'new_instructions':y['instructions']})
    for length in range(81):
        b=bytes((i*37+11)&255 for i in range(length))
        for address in range(96):one('every-short-extent-%d-%d'%(length,address),b,address)
    for at in range(8):
        for val in range(256):
            b=bytearray(8);b[at]=val;one('single-byte-%d-%d'%(at,val),bytes(b),0)
    for slots in [0,1,4,64,65536,(1<<63)-1,MASK]:
        b=bytearray((i*29+3)&255 for i in range(300000));struct.pack_into('<Q',b,139280,slots)
        for rel in [0,1,7,8,4095,131071,(1<<63)-9,(1<<63)-8,(1<<63)-1]:one('tagged-%d-%d'%(slots,rel),bytes(b),(1<<63)|rel)
    for length in range(139264,139289):
        b=bytes((i*3+19)&255 for i in range(length));one('tagged-header-first-trap-%d'%length,b,1<<63)
    for address in [(1<<63)-9,(1<<63)-8,(1<<63)-1,1<<63,MASK-7,MASK]:one('extreme-address-'+str(address),bytes(range(128)),address)
    mutations=[('wrong-shift',new.replace('shift_1:u64 = const() {"value":8}','shift_1:u64 = const() {"value":16}'),bytes(range(8)),0),
      ('wrong-first-read',new.replace('offset_0:u64 = const() {"value":0}','offset_0:u64 = const() {"value":7}'),b'\x01',0),
      ('missing-tagged-mapping',new.replace('v2:u64 = call(v0,v1) {"function":"object_address"}','v2:u64 = bit.or(v1,v1)'),bytes(300000),(1<<63)),
      ('missing-eighth-byte',new.replace('ret(accumulator_8)','ret(accumulator_7)'),bytes(range(8)),0)]
    rejected=[]
    for label,text,b,ad in mutations:
        m=dict(f);m.update(parse(text))
        try:compare(f,m,b,ad)
        except AssertionError as e:rejected.append({'name':label,'rejection':str(e),'whole_mutant':text})
        else:raise AssertionError('actual mutated HIA must reject '+label)
    proof={'schema':'heptatorch.getw-fixed8.complete-model-cases.v1','cases':cases,'actual_mutants':rejected,'all_four_bodies':{n:f[n]['text'] for n in sorted(closure)},'candidate_body':new}
    full=enc(proof);packed=gzip.compress(full,compresslevel=6,mtime=0);need(gzip.decompress(packed)==full,'whole proof exact roundtrip');(q.output/'COMPLETE_PROOF.json.gz').write_bytes(packed)
    report={'schema':'heptatorch.getw-fixed8.complete-source-model.v1','status':'PASS_ORDERED_BYTES_VALUE_AND_FIRST_TRAP_SOURCE_MODEL','cases':len(cases),'first_trap_cases':traps,'actual_mutants_rejected':len(rejected),'full_read_trace_equal':True,'full_call_trace_equal':True,'owner_unchanged':True,'original_object_address_and_so_helpers_unchanged':True,'instruction_pairs':[{'old':a,'new':b,'cases':n} for (a,b),n in sorted(sizes.items())],'runtime':pin(raw),'relation':pin(rb),'proof':{'compressed':pin(packed),'decoded':pin(full)},'elapsed_seconds':time.monotonic()-start,'native_executed':False,'original3043_qualification':None}
    (q.output/'REPORT.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
