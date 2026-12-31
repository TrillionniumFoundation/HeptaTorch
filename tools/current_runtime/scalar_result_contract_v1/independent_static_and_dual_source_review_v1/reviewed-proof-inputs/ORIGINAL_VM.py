"""Execute the complete original205-function HIA closure and the one-body edit.

All memory events, inputs, outputs, first traps and mutated source controls are
retained. Stable redundant reads may disappear; stores and trap prefixes may not.
"""
from pathlib import Path
import base64,collections,gzip,hashlib,json,lzma,os,re,resource,signal,struct,time,zlib

ROOT=Path(__file__).resolve().parent
SOURCE=Path('/dev/shm/heptatorch-root-compact-model-inputs-v1/source')
MODEL_INPUT_ROOT=Path('/workspace/heptatorch-zero-flags-recovered-v2')
OUT=Path('/dev/shm/heptatorch-root-capacity-souget-physical-cache-recovery-v2/model-v4')
MASK=(1<<64)-1
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
class Trap(Exception):
    def __init__(self,data):self.data=data
def parse(raw):
    functions={}
    for m in re.finditer(r'^fn (\w+)\(([^\n]*)\) -> \([^\n]*\) effects\([^\n]*\) entry\((\w+)\)\n([\s\S]*?)^end\n',raw,re.M):
        name,params,start,body=m.groups();regs={};blocks={}
        def reg(n):
            if n not in regs:regs[n]=len(regs)
            return regs[n]
        def arguments(s):return tuple(reg(x)for x in s.split(',')if x)
        for b in re.finditer(r'^block (\w+)\(([^\n]*)\)\n([\s\S]*?)(?=^block |\Z)',body,re.M):
            pp=tuple(reg(x.split(':')[0])for x in b[2].split(',')if x);code=[]
            for line in b[3].splitlines():
                l=line.strip()
                if not l:continue
                if l.startswith('ret('):code.append(('ret',arguments(l[4:-1])));continue
                if l.startswith('jump '):
                    x=re.fullmatch(r'jump (\w+)\(([^)]*)\)',l);need(x is not None,'complete source edge');code.append(('jump',x[1],arguments(x[2])));continue
                if l.startswith('branch '):
                    x=re.fullmatch(r'branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',l);need(x is not None,'complete source branch');code.append(('branch',reg(x[1]),x[2],arguments(x[3]),x[4],arguments(x[5])));continue
                x=re.fullmatch(r'(.+?) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?',l);need(x is not None,'complete source instruction '+l)
                lhs,op,args,meta=x.groups();fields=[x.split(':')for x in lhs.split(',')];need(len(fields)==1 or op=='call','actual multi-result closure instruction is an original call');dest=reg(fields[0][0])if len(fields)==1 else tuple(reg(x[0])for x in fields);typ=fields[0][1]if len(fields)==1 and len(fields[0])>1 else None
                code.append(('op',dest,typ,op,arguments(args),json.loads(meta)if meta else{}))
            blocks[b[1]]=(pp,tuple(code))
        need(start in blocks,'actual function entry');functions[name]=dict(text=m[0],start=start,blocks=blocks,registers=len(regs),calls=re.findall(r'"function":"(\w+)"',m[0]))
    return functions
class VM:
    def __init__(self,funcs):self.funcs=funcs;self.events=[];self.calls=collections.Counter();self.steps=0
    def run(self,name,args):
        self.calls[name]+=1;f=self.funcs[name];r=[None]*f['registers'];bn=f['start'];values=args
        while True:
            params,code=f['blocks'][bn];need(len(params)==len(values),'actual block arity')
            for k,v in zip(params,values):r[k]=v
            for instruction in code:
                self.steps+=1
                if self.steps>12000000:raise RuntimeError('complete source model per-case instruction bound')
                kind=instruction[0]
                if kind=='ret':
                    vals=[r[k]for k in instruction[1]];return vals[0]if len(vals)==1 else tuple(vals)
                if kind=='jump':bn=instruction[1];values=[r[k]for k in instruction[2]];break
                if kind=='branch':
                    _,cond,yes,ya,no,na=instruction;bn=yes if r[cond]else no;values=[r[k]for k in(ya if r[cond]else na)];break
                _,dest,typ,op,aa,meta=instruction;a=[r[k]for k in aa]
                if op=='const':v=meta['value']
                elif op=='call':v=self.run(meta['function'],a)
                elif op=='buffer.load':
                    b,i=a;good=0<=i<len(b);self.events.append(['load',i,b[i]if good else None])
                    if not good:raise Trap(dict(operation=op,offset=i,buffer_bytes=len(b)))
                    v=b[i]
                elif op=='buffer.store':
                    b,i,value=a;good=0<=i<len(b);self.events.append(['store',i,b[i]if good else None,value])
                    if not good:raise Trap(dict(operation=op,offset=i,buffer_bytes=len(b)))
                    need(0<=value<256,'typed actual u8 store');b[i]=value;v=None
                elif op=='buffer.len':v=len(a[0])
                elif op=='int.cast':v=int(a[0])&(255 if typ=='u8'else MASK)
                elif op=='int.add.wrap':v=(a[0]+a[1])&MASK
                elif op=='int.sub.wrap':v=(a[0]-a[1])&MASK
                elif op=='int.mul.wrap':v=(a[0]*a[1])&MASK
                elif op in('int.add.checked','int.mul.checked'):
                    v=a[0]+a[1]if op=='int.add.checked'else a[0]*a[1]
                    if not 0<=v<=MASK:raise Trap(dict(operation=op,args=a))
                elif op in('int.div.checked','int.rem.checked'):
                    if a[1]==0:raise Trap(dict(operation=op,args=a))
                    v=a[0]//a[1]if op=='int.div.checked'else a[0]%a[1]
                elif op in('int.shl.checked','int.shr.checked'):
                    if not 0<=a[1]<64:raise Trap(dict(operation=op,args=a))
                    v=(a[0]<<a[1])&MASK if op=='int.shl.checked'else a[0]>>a[1]
                elif op=='bit.and':v=a[0]&a[1]
                elif op=='bit.or':v=a[0]|a[1]
                elif op=='bit.xor':v=a[0]^a[1]
                elif op=='bool.and':v=bool(a[0]and a[1])
                elif op=='bool.or':v=bool(a[0]or a[1])
                elif op=='bool.not':v=not a[0]
                elif op=='select':v=a[1]if a[0]else a[2]
                elif op.startswith('compare.'):
                    x,y=a;v={'eq':x==y,'ne':x!=y,'lt':x<y,'le':x<=y,'gt':x>y,'ge':x>=y}[op[8:]]
                else:raise AssertionError('unsupported complete actual HIA instruction '+op)
                if isinstance(dest,tuple):
                    need(isinstance(v,tuple)and len(v)==len(dest),'entire original multiple-result call')
                    for k,value in zip(dest,v):r[k]=value
                else:r[dest]=v
def execute(f,raw):
    b=bytearray(raw);vm=VM(f)
    try:result=dict(return_value=vm.run('to_view_sync_requires',[b]),first_trap=None)
    except Trap as e:result=dict(return_value=None,first_trap=e.data)
    return dict(outcome=result,events=vm.events,calls=dict(vm.calls),instructions=vm.steps),bytes(b)
def compare(f,g,raw):
    x,a=execute(f,raw);y,b=execute(g,raw)
    need(x['outcome']==y['outcome'],'complete return and first trap equal')
    need(a==b,'every output Owner byte equal')
    need([e for e in x['events']if e[0]=='store']==[e for e in y['events']if e[0]=='store'],'every ordered byte store and partial write prefix equal')
    cursor=0
    for event in y['events']:
        while cursor<len(x['events'])and x['events'][cursor]!=event:cursor+=1
        need(cursor<len(x['events']),'all retained loads/stores form an ordered subsequence of actual original memory events');cursor+=1
    return x,y,a
def w(b,at,value):struct.pack_into('<Q',b,at,value&MASK)
def state(count,tagged=False):
    pages=max(1,(count+255)//256);size=139264+144+pages*172032+8192;b=bytearray(size)
    w(b,8,count+1);w(b,139280,0)
    for p in range(pages):
        base=8192+p*172032 if not tagged else(1<<63)+p*172032
        w(b,4096+8*p,base)
    return b
def physical(b,logical):
    logical&=MASK
    return(139264+144+struct.unpack_from('<Q',b,139280)[0]*552+(logical&((1<<63)-1)))&MASK if logical>=1<<63 else logical
def dptr(b,index):return(struct.unpack_from('<Q',b,4096+8*(index>>8))[0]+672*(index&255))&MASK
def field(b,index,offset,value):w(b,physical(b,dptr(b,index)+offset),value)
def alarm(a,b):raise TimeoutError('complete source model original90second wall bound')
def main():
    need(not OUT.exists(),'fresh complete source model output');OUT.mkdir();start=time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));signal.signal(signal.SIGALRM,alarm);signal.alarm(90);os.nice(19)
    old_raw=(SOURCE/'COMPLETE_ORIGINAL_CLOSURE.hepta').read_bytes();f=parse(old_raw.decode());need(len(f)==205,'all205 complete original closure bodies')
    r=json.loads((ROOT/'CANONICAL_FUNCTION_INVERSE.json').read_bytes());old=r['before']['whole_utf8'];new=r['after']['whole_utf8']
    need(f['to_view_sync_requires']['text']==old,'entire original scan body');g=dict(f);g.update(parse(new));need([n for n in f if f[n]!=g[n]]==['to_view_sync_requires'],'one complete actual function changed')
    cache_raw=(MODEL_INPUT_ROOT/'INPUT_VIEW_CACHE.hepta').read_bytes();h=dict(f);h.update(parse(cache_raw.decode()))
    need(pin(cache_raw)==dict(bytes=3684,sha256='df0c9f4201d32fd4872eca15ed30f2f4399f62275f7b8b37c35c991b4352b80f'),'whole previously delivered cache predecessor')
    recovery=json.loads((MODEL_INPUT_ROOT/'MODEL_INPUT_RECOVERY.json').read_bytes());input_rows={r['label']:r for r in recovery['files']}
    def actual_input(label):
        row=input_rows[label];packed=(MODEL_INPUT_ROOT/'model-inputs'/Path(row['file']).name).read_bytes()
        need(pin(packed)==row['zlib'],'whole recovered original zlib container')
        dec=zlib.decompressobj();raw=dec.decompress(packed)+dec.flush()
        need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(raw)==row['raw']==row['source_case_input'],'complete original model Owner raw bytes and zlib EOF')
        return raw
    pure={'r43_local_getw_scan3920v1_25','getw','dptr','object_address','so_uget','so_data_base'}
    for n in pure:
        need(set(f[n]['calls'])<=pure and 'buffer.store('not in f[n]['text'],'complete read-only hoisted address closure')
    suffix='block b6(v30:mutbuf,v31:u64,v32:u64)\n';need(old[old.index(suffix):]==new[new.index(suffix):],'every original mutation/refusal block remains exact')
    identities=0
    for base in [0,1,139264,1<<63,MASK,MASK-671,MASK-172031]:
        for slot in range(255):need((base+slot*672+672)&MASK==(base+(slot+1)*672)&MASK,'complete within-page modular pointer identity');identities+=1
    cases=[];inputs={};statistics=collections.Counter();case_inputs={}
    def retain(raw):
        h=pin(raw)
        if h['sha256']not in inputs:
            packed=zlib.compress(raw,6);need(zlib.decompress(packed)==raw,'whole model memory inverse');inputs[h['sha256']]=dict(raw=h,zlib=pin(packed),data_base64=base64.b64encode(packed).decode())
        return h
    def pack_events(events):
        raw=bytearray(12*len(events))
        for i,e in enumerate(events):
            code=1 if e[0]=='load'else 2
            struct.pack_into('<BQBBB',raw,12*i,code,e[1],int(e[2]is not None),e[2]if e[2]is not None else 0,e[3]if code==2 else 0)
        compressed=zlib.compress(raw,6);back=zlib.decompress(compressed);need(back==raw,'whole actual memory-event binary inverse')
        for i,e in enumerate(events):
            code,at,present,before,after=struct.unpack_from('<BQBBB',back,12*i)
            restored=['load'if code==1 else'store',at,before if present else None]
            if code==2:restored.append(after)
            need(restored==e,'every original memory event roundtrips without omission')
        return dict(schema='heptatorch.complete-memory-event-fixed12.v1',format='<BQBBB',fields=['operation_1_load_2_store','u64_offset','old_byte_present','old_byte_or_zero','stored_byte_or_zero_for_load'],records=len(events),raw=pin(raw),zlib=pin(compressed),data_base64=base64.b64encode(compressed).decode())
    def one(label,b):
        raw=bytes(b);x,y,out=compare(f,g,raw);statistics['cases']+=1;statistics['first_traps']+=int(x['outcome']['first_trap']is not None);statistics['write_cases']+=int(any(e[0]=='store'for e in x['events']));statistics['original_view_base_calls']+=x['calls'].get('to_view_base_node',0)
        predecessor=None
        if label.startswith('zero-'):
            predecessor,predecessor_out=execute(h,raw)
            need(predecessor['outcome']==y['outcome'] and predecessor_out==out,'zero-only change preserves predecessor return/trap and complete Owner')
            need(predecessor['events']==y['events'],'zero-only change preserves every predecessor memory event in exact order')
            predecessor['events']=pack_events(predecessor['events']);statistics['exact_predecessor_event_cases']+=1
        x['events']=pack_events(x['events']);y['events']=pack_events(y['events'])
        row=dict(label=label,input=retain(raw),output=retain(out),old=x,new=y)
        if predecessor is not None:row['cache_predecessor']=predecessor
        cases.append(row);case_inputs[label]=raw
    for n in range(25):one('every-initial-header-extent-'+str(n),bytes(n))
    for n in [0,1,2,3,7,31,254,255,256,257,258,511,512]:
        for tagged in [False,True]:one('all-inactive-%d-%s'%(n,tagged),state(n,tagged))
    for n in [1,2,7,255,256,257]:
        for value in [1,1<<56,MASK]:
            b=state(n);field(b,n,304,value);one('active-nonview-%d-%d'%(n,value),b)
    for index in [1,2,255,256,257]:
        for pre_error in [0,7]:
            b=state(index+1);w(b,0,pre_error);field(b,index,304,1);field(b,index,664,2);one('original-refusal-%d-%d'%(index,pre_error),b)
    for cut in range(8):
        b=state(1);one('first-active-word-trap-'+str(cut),b[:8192+672+304+cut])
        b=state(1);field(b,1,304,1);one('first-view-word-trap-'+str(cut),b[:8192+672+664+cut])
    for cut in range(8):
        b=state(1);one('first-page-table-trap-'+str(cut),b[:4096+cut])
    for limit in [0,1,2,1<<63,MASK]:
        b=bytearray(16);w(b,8,limit);one('extreme-next-node-'+str(limit),b)
    b=state(257);w(b,4096+8,8192+2*172032);one('discontiguous-second-page',b)
    for base in [MASK,MASK-303,MASK-671,(1<<63)-1,(1<<63)+MASK//4]:
        b=state(3);w(b,4096,base);one('wrapping-logical-page-'+str(base),b)
    actual=actual_input('actual-original-boundary-owner')
    need(pin(actual)==dict(bytes=699024,sha256='09006b17af6af5babf832c7463021cc352bfa0e8c16f667424f8fc70494a361a'),'whole actual existing original Owner with view387')
    one('actual-original-boundary-owner',actual)
    for requires in [0,1,2,1<<63,MASK]:
        b=bytearray(actual);field(b,387,32,requires);one('actual-view-requires-'+str(requires),b)
    for flag in [0,2,3,5,255,MASK]:
        b=bytearray(actual);field(b,387,664,flag);field(b,387,32,0);one('actual-view-flag-'+str(flag),b)
    for word in [240,640,648,600,576,216,224,320]:
        b=bytearray(actual);field(b,387,word,0);one('actual-view-invalid-field-'+str(word),b)
    for n in [128,1024,2048]:
        raw=actual_input('actual-highwater-'+str(n));one('actual-highwater-'+str(n),raw)
    prior_raw=Path('/dev/shm/heptatorch-root-compact-model-inputs-v1/prior-model/COMPLETE_PROOF.json').read_bytes()
    need(pin(prior_raw)==recovery['whole_original_model_proof'],'entire published predecessor model proof identity')
    prior=json.loads(prior_raw);need(len(cases)==len(prior['cases'])==137,'all original137 model cases retained')
    for prior_case,current in zip(prior['cases'],cases):
        for key in ['label','input','output']:
            need(prior_case[key]==current[key],'all original137 labels and complete memory pins unchanged')
        for key in ['outcome','calls','instructions']:
            need(prior_case['old'][key]==current['old'][key],'complete original canonical model execution agrees with published proof')
        need(prior_case['old']['events']['raw']==current['old']['events']['raw'],'all original canonical memory events agree with published proof')
    del prior,prior_raw
    for bit in range(64):
        b=state(1);field(b,1,304,1<<bit);field(b,1,664,2);one('zero-active-bit-'+str(bit),b)
        b=state(1);field(b,1,304,1);field(b,1,664,1<<bit);one('zero-view-bit-'+str(bit),b)
    for cut in range(1,8):
        b=state(1);field(b,1,304,1);one('zero-active-nonzero-then-trap-'+str(cut),b[:8192+672+304+cut])
        b=state(1);field(b,1,304,1);field(b,1,664,1);one('zero-view-nonzero-then-trap-'+str(cut),b[:8192+672+664+cut])
    need(len(cases)==279 and statistics['exact_predecessor_event_cases']==142,'complete137 plus all142 targeted ordered zero-test cases')
    prior_compact_raw=Path('/dev/shm/heptatorch-root-physical-cache-model-reference-v1/COMPLETE_COMPACT_PROOF.json').read_bytes()
    prior_compact_pin=dict(bytes=5151995,sha256='00e1f8133060ba396c9da213eda5d8341ada6adc20d85bf3fd6c8e2a6bda2ecf')
    need(pin(prior_compact_raw)==prior_compact_pin,'entire frozen original279-case ordered-zero proof')
    prior_compact=json.loads(prior_compact_raw)
    need(prior_compact['all205_original_bodies']==old_raw.decode() and prior_compact['candidate']==r['compact_predecessor']['whole_utf8'] and prior_compact['cache_predecessor']==cache_raw.decode(),'complete original closure and both predecessor bodies')
    need(len(prior_compact['cases'])==len(cases)==279,'all279 ordered predecessor cases')
    def unpack(row):
        packed=base64.b64decode(row['data_base64'],validate=True);need(pin(packed)==row['zlib'],'whole compressed predecessor or candidate payload')
        dec=zlib.decompressobj();raw=dec.decompress(packed)+dec.flush()
        need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(raw)==row['raw'],'every complete decoded payload and EOF')
        return raw
    prior_costs=[]
    for prior_case,current in zip(prior_compact['cases'],cases):
        for key in ('label','input','output'):need(prior_case[key]==current[key],'complete279 labels and memory identities unchanged')
        for key in ('input','output'):
            sha=current[key]['sha256'];need(unpack(prior_compact['inputs'][sha])==unpack(inputs[sha]),'whole original279 and candidate Owner bytes equal')
        for side in ('old','new'):
            need(prior_case[side]['outcome']==current[side]['outcome'],'all279 complete outcomes equal')
            previous_calls=prior_case[side]['calls'];current_calls=current[side]['calls']
            for name in set(previous_calls)|set(current_calls):
                if side=='new' and name in pure:need(current_calls.get(name,0)<=previous_calls.get(name,0),'only pure read-only call multiplicities may decrease')
                else:need(current_calls.get(name,0)==previous_calls.get(name,0),'all other complete call multiplicities equal')
            before=prior_case[side]['events'];after=current[side]['events']
            need(before['schema']==after['schema'] and before['format']==after['format'] and before['fields']==after['fields'],'every memory event layout')
            previous_events=unpack(before);current_events=unpack(after)
            need(len(previous_events)==12*before['records'] and len(current_events)==12*after['records'],'every complete memory event extent')
            if side=='old':need(previous_events==current_events,'complete unchanged canonical memory-event bytes')
            else:
                need(b''.join(previous_events[i:i+12]for i in range(0,len(previous_events),12)if previous_events[i]==2)==b''.join(current_events[i:i+12]for i in range(0,len(current_events),12)if current_events[i]==2),'all complete ordered store bytes unchanged')
                cursor=0
                for at in range(0,len(current_events),12):
                    record=current_events[at:at+12]
                    while cursor<len(previous_events)and previous_events[cursor:cursor+12]!=record:cursor+=12
                    need(cursor<len(previous_events),'every retained memory event is an exact ordered predecessor record');cursor+=12
        need(prior_case['old']['instructions']==current['old']['instructions'],'whole unchanged canonical instruction count')
        need(current['new']['instructions']>0,'actual physical-cursor instruction count retained for each case')
        if 'cache_predecessor' in prior_case:
            need('cache_predecessor' in current,'complete cache predecessor execution retained')
            for key in ('outcome','calls','instructions'):need(prior_case['cache_predecessor'][key]==current['cache_predecessor'][key],'all142 original cache predecessor complete observations')
            need(unpack(prior_case['cache_predecessor']['events'])==unpack(current['cache_predecessor']['events']),'all142 complete cache predecessor memory event bytes')
        if current['label'].startswith('actual-highwater-'):
            prior_costs.append(dict(label=current['label'],previous_compact_instructions=prior_case['new']['instructions'],physical_cursor_instructions=current['new']['instructions'],removed_instructions=prior_case['new']['instructions']-current['new']['instructions']))
    del prior_compact,prior_compact_raw
    for gap in (0,1,7,31,303,511,663,664,670,671):
        b=state(3);w(b,139280,(1<<60)+64);w(b,4096,(MASK-gap-672-304)&MASK)
        one('physical-cache-high-to-low-'+str(gap),b)
    need(len(cases)==289,'all original279 plus10 guarded tag-crossing cases')
    mutations=[('wrong-stride',new.replace('sp_stride:u64 = const() {"value":672}','sp_stride:u64 = const() {"value":671}'),'actual-view-requires-0'),
               ('wrong-page-mask',new.replace('sp_mask:u64 = const() {"value":255}','sp_mask:u64 = const() {"value":511}'),'discontiguous-second-page'),
               ('inclusive-bound',new.replace('sn_more:bool = compare.lt(sn_next,sn_limit)','sn_more:bool = compare.le(sn_next,sn_limit)'),'all-inactive-1-False'),
               ('skip-active-view',new.replace('branch v29 b6(v17,v18,v19) scan_advance(v17,v18,v19,sv_limit,sv_active_logical,sv_active_physical)','jump scan_advance(v17,v18,v19,sv_limit,sv_active_logical,sv_active_physical)'),'actual-view-requires-0'),
               ('early-success',new.replace('branch sa_live b4(ak_s,ak_i,ak_pointer,ak_limit,ak_logical,ak_physical) scan_advance(ak_s,ak_i,ak_pointer,ak_limit,ak_logical,ak_physical)','jump b3()'),'first-view-word-trap-0')]
    mutations += [
        ('ignore-active-high-byte',new.replace('za_fold7:u8 = bit.or(za_fold6,za_byte7)','za_fold7:u8 = bit.or(za_fold6,za_fold6)'),'zero-active-bit-56'),
        ('ignore-view-high-byte',new.replace('zv_fold7:u8 = bit.or(zv_fold6,zv_byte7)','zv_fold7:u8 = bit.or(zv_fold6,zv_fold6)'),'zero-view-bit-56'),
        ('reorder-active-loads',new.replace('za_offset1:usize = const() {"value":1}','za_offset1:usize = const() {"value":2}').replace('za_offset2:usize = const() {"value":2}','za_offset2:usize = const() {"value":1}'),'zero-active-bit-0'),
        ('omit-final-active-load',new.replace('za_byte7:u8 = buffer.load(ak_s,za_index7)','za_byte7:u8 = const() {"value":0}'),'first-active-word-trap-7')]
    mutations.append(('skip-tag-transition-guard',new.replace('sc_same_tag:bool = compare.eq(sc_changed_tag,sc_zero)','sc_same_tag:bool = const() {"value":true}'),'physical-cache-high-to-low-663'))
    rejected=[]
    for label,text,case in mutations:
        need(text!=new,'actual mutant source differs: '+label);mut=dict(f);mut.update(parse(text))
        try:
            _,mutant,mutant_out=compare(f,mut,case_inputs[case])
            if case.startswith('zero-'):
                predecessor,predecessor_out=execute(h,case_inputs[case])
                need(mutant['outcome']==predecessor['outcome'] and mutant_out==predecessor_out and mutant['events']==predecessor['events'],'actual zero mutant differs from complete predecessor memory-event order')
        except AssertionError as e:rejected.append(dict(name=label,input_case=case,error=str(e),whole_mutant_utf8=text))
        else:raise AssertionError('actual mutated HIA accepted '+label)
    proof=dict(schema='heptatorch.view-sync-physical-cursor.complete-source-model-proof.v4',all205_original_bodies=old_raw.decode(),candidate=new,cache_predecessor=cache_raw.decode(),original137_proof=recovery['whole_original_model_proof'],original137_inputs_and_canonical_executions_equal=True,original279_proof=prior_compact_pin,all279_complete_owner_and_ordered_memory_event_subsequences=True,prior_compact_highwater_costs=prior_costs,inputs=inputs,cases=cases,mutants=rejected,pointer_identities=identities)
    decoded_hash=hashlib.sha256();decoded_bytes=0;pending=[];pending_chars=0
    def emit(stream,text):
        nonlocal decoded_bytes
        raw=text.encode();stream.write(raw);decoded_hash.update(raw);decoded_bytes+=len(raw)
    with (OUT/'COMPLETE_PROOF.json.gz').open('xb')as rawstream:
        with gzip.GzipFile(fileobj=rawstream,mode='wb',compresslevel=6,mtime=0)as stream:
            for token in json.JSONEncoder(sort_keys=True,separators=(',',':'),allow_nan=False).iterencode(proof):
                pending.append(token);pending_chars+=len(token)
                if pending_chars>=65536:emit(stream,''.join(pending));pending=[];pending_chars=0
            emit(stream,''.join(pending)+'\n')
    proof_decoded=dict(bytes=decoded_bytes,sha256=decoded_hash.hexdigest());back=hashlib.sha256();back_bytes=0
    with gzip.open(OUT/'COMPLETE_PROOF.json.gz','rb')as stream:
        while True:
            chunk=stream.read(1<<20)
            if not chunk:break
            back.update(chunk);back_bytes+=len(chunk)
    need(dict(bytes=back_bytes,sha256=back.hexdigest())==proof_decoded,'entire streamed source model proof inverse with gzip CRC and EOF')
    compressed=(OUT/'COMPLETE_PROOF.json.gz').read_bytes()
    report=dict(schema='heptatorch.view-sync-physical-cursor.actual-complete-source-model.v4',status='PASS_COMPLETE_OWNER_WRITES_FIRST_TRAPS_AND_ORDERED_READ_SUBSEQUENCE',counts=dict(statistics),mutants_rejected=len(rejected),closure_functions=205,
                original137_inputs_and_canonical_executions_equal=True,all142_zero_only_cases_exact_predecessor_memory_events=True,all279_complete_owner_and_ordered_memory_event_subsequences=True,original279_proof=prior_compact_pin,prior_compact_highwater_costs=prior_costs,original_cpu_seconds=60,original_wall_seconds=90,original_address_space_bytes=1<<30,original_mutation_suffix_unchanged=True,all204_other_bodies_unchanged=True,stable_no_write_address_closure=sorted(pure),within_page_pointer_identities=identities,
                actual_highwater_costs=[dict(label=c['label'],old_instructions=c['old']['instructions'],new_instructions=c['new']['instructions'],old_calls=c['old']['calls'],new_calls=c['new']['calls'])for c in cases if c['label'].startswith('actual-highwater-')],
                proof=dict(compressed=pin(compressed),decoded=proof_decoded),elapsed_seconds=time.monotonic()-start,native_executed=False,original3043_qualification=None)
    signal.alarm(0);raw=enc(report);(OUT/'REPORT.json').write_bytes(raw);(ROOT/'PHYSICAL_CACHE_MODEL_V4_REPORT.json').write_bytes(raw)
    print(json.dumps(dict(status=report['status'],counts=report['counts'],mutants=report['mutants_rejected'],elapsed=report['elapsed_seconds'],proof=report['proof']),sort_keys=True))
if __name__=='__main__':main()
