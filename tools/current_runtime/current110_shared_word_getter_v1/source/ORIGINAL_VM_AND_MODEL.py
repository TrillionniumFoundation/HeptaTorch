"""Execute the complete original205-function HIA closure and the one-body edit.

All memory events, inputs, outputs, first traps and mutated source controls are
retained. Stable redundant reads may disappear; stores and trap prefixes may not.
"""
from pathlib import Path
import base64,collections,gzip,hashlib,json,lzma,os,re,resource,signal,struct,time,zlib

ROOT=Path(__file__).resolve().parent
SOURCE=Path('/dev/shm/heptatorch-root-compact-model-inputs-v1/source')
MODEL_INPUT_ROOT=Path('/workspace/heptatorch-zero-flags-recovered-v2')
OUT=Path('/dev/shm/heptatorch-physical-cursor-u8-increments-v1/model-v1')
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

def unpack(row):
 packed=base64.b64decode(row['data_base64'],validate=True)
 need(pin(packed)==row['zlib'],'whole fixed compressed memory payload')
 d=zlib.decompressobj();raw=d.decompress(packed,row['raw']['bytes']+1)
 need(len(raw)<=row['raw']['bytes']and not d.unconsumed_tail,'original exact decoded memory bound')
 raw+=d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==row['raw'],'entire original memory payload and EOF')
 return raw

def main():
 need(not OUT.exists(),'fresh independent arithmetic-candidate model output')
 OUT.mkdir(parents=True);start=time.monotonic()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 signal.signal(signal.SIGALRM,alarm);signal.alarm(90);os.nice(19)
 parent_root=Path('/dev/shm/heptatorch-physical-cursor-u8-increments-v1/parent/model')
 parent_report_raw=(parent_root/'REPORT.json').read_bytes()
 need(pin(parent_report_raw)==dict(bytes=3873,sha256='08d1bad597fd839b8d0de500fefc96a68c6e92a2748caff6ac00b741d9964e08'),'whole fixed actual physical-cursor model report')
 parent_report=json.loads(parent_report_raw)
 packed=(parent_root/'COMPLETE_PROOF.json.gz').read_bytes()
 need(pin(packed)==parent_report['proof']['compressed'],'whole fixed parent proof compressed identity')
 d=zlib.decompressobj(31);parent_raw=d.decompress(packed,parent_report['proof']['decoded']['bytes']+1)
 need(not d.unconsumed_tail,'parent exact decoded bound');parent_raw+=d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(parent_raw)==parent_report['proof']['decoded']==dict(bytes=5141658,sha256='0efd74bc1b04df1448ce35ffe85e3dffbe4096308434b59ab2330f09d6cb1e74'),'complete original289 proof CRC EOF and byte identity')
 parent=json.loads(parent_raw)
 need(parent['schema']=='heptatorch.view-sync-physical-cursor.complete-source-model-proof.v4'and len(parent['cases'])==289 and len(parent['mutants'])==10,'all original parent cases and actual rejected mutants')
 old_raw=parent['all205_original_bodies'].encode();f=parse(old_raw.decode())
 need(len(f)==205,'all205 complete original HIA functions, with no stubs')
 canonical_raw=Path('/workspace/heptatorch-root-integer-classification-v2/canonical110/source82/tools/current_runtime/source/runtime.hepta').read_bytes()
 need(pin(canonical_raw)==dict(bytes=15697409,sha256='38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'),'complete fixed canonical4470 source')
 canonical={m[1]:m[0]for m in re.finditer(r'^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\(\w+\)\n[\s\S]*?^end\n',canonical_raw.decode(),re.M)}
 need(len(canonical)==4470,'all4470 canonical whole functions')
 for name,fn in f.items():need(canonical.get(name)==fn['text'],'every complete original closure body equals canonical source')
 del canonical,canonical_raw
 relation_raw=(ROOT/'COMPLETE_CANDIDATE_RELATION.json').read_bytes()
 need(pin(relation_raw)==dict(bytes=30439,sha256='5f3d1a2b971df67c59e348d461d8c7bfdf2a5e35beb2553e31f686b87e1fb2df'),'complete fixed arithmetic source relation')
 relation=json.loads(relation_raw);new_raw=(ROOT/'CANDIDATE.hepta').read_bytes();new=new_raw.decode()
 need(pin(new_raw)==dict(bytes=6916,sha256='e4e0539acec1b33c31ff96e0d546ebfe093745a4ba6d7020d972aef3dcb448a8')and new==relation['after']['whole_utf8'],'complete fixed arithmetic candidate')
 need(parent['candidate']==relation['before']['whole_utf8']and pin(parent['candidate'].encode())==dict(bytes=7597,sha256='b599222415fc1b2b427db2ebf0db6eb85bcc75a67a9d2922559171ad6ca783a1'),'whole frozen physical-cursor predecessor')
 reverse=new_raw
 for step in reversed(relation['steps']):
  a,b=step['before_utf8'].encode(),step['after_utf8'].encode();at=step['offset']
  need(pin(reverse)==step['after']and reverse[at:at+len(b)]==b,'whole arithmetic inverse input')
  reverse=reverse[:at]+a+reverse[at+len(b):];need(pin(reverse)==step['before'],'whole arithmetic inverse output')
 need(reverse==parent['candidate'].encode(),'entire fixed parent restored by all33 edits')
 g=dict(f);g.update(parse(new));need([n for n in f if f[n]!=g[n]]==['to_view_sync_requires'],'one actual HIA function changed')
 old=f['to_view_sync_requires']['text'];suffix='block b6(v30:mutbuf,v31:u64,v32:u64)\n'
 need(old[old.index(suffix):]==new[new.index(suffix):],'entire canonical mutation and refusal suffix unchanged')
 parent_inputs=parent['inputs'];needed=set()
 for case in parent['cases']:
  for key in('input','output'):needed.add(case[key]['sha256'])
 need(needed==set(parent_inputs),'all complete original input/output containers, no omitted or added population')
 for sha,row in parent_inputs.items():need(row['raw']['sha256']==sha and pin(unpack(row))==row['raw'],'whole actual parent input/output representation')
 cases=[];statistics=collections.Counter();case_inputs={};highwater=[]
 for previous in parent['cases']:
  label=previous['label'];need(label not in case_inputs,'unique original case label')
  raw=unpack(parent_inputs[previous['input']['sha256']]);expected=unpack(parent_inputs[previous['output']['sha256']])
  need(pin(raw)==previous['input']and pin(expected)==previous['output'],'all exact original289 case memory identities')
  x,y,out=compare(f,g,raw)
  need(out==expected,'every actual output byte equals complete frozen physical-cursor output')
  for side,current in(('old',x),('new',y)):
   prior=previous[side]
   need(current['outcome']==prior['outcome']and current['calls']==prior['calls'],'every complete original outcome and call multiplicity unchanged')
   current['events']=pack_events(current['events'])
   need(current['events']['schema']==prior['events']['schema']and current['events']['format']==prior['events']['format']and current['events']['fields']==prior['events']['fields']and current['events']['records']==prior['events']['records'],'complete unchanged memory-event representation')
   need(unpack(current['events'])==unpack(prior['events']),'every ordered original physical-cursor load/store and first-trap prefix byte-identical')
   if side=='old':need(current['instructions']==prior['instructions'],'whole original canonical instruction count')
   else:need(current['instructions']<=prior['instructions'],'candidate pure arithmetic instruction count cannot increase')
  statistics['cases']+=1;statistics['first_traps']+=int(x['outcome']['first_trap']is not None)
  actual_events=unpack(y['events']);writes=any(actual_events[i]==2 for i in range(0,len(actual_events),12))
  statistics['write_cases']+=int(writes);statistics['exact_physical_cursor_event_cases']+=1
  row=dict(label=label,input=previous['input'],output=previous['output'],old=x,new=y,parent_physical=previous['new'])
  if 'cache_predecessor'in previous:row['historical_cache_predecessor']=previous['cache_predecessor']
  cases.append(row);case_inputs[label]=raw
  if label.startswith('actual-highwater-'):
   highwater.append(dict(label=label,parent_physical_instructions=previous['new']['instructions'],candidate_instructions=y['instructions'],removed_instructions=previous['new']['instructions']-y['instructions']))
 need(dict(statistics)==dict(cases=289,first_traps=58,write_cases=152,exact_physical_cursor_event_cases=289),'all unchanged complete cases, first traps and write populations')
 mutations=[
 ('wrong-stride',new.replace('sp_stride:u64 = const() {"value":672}','sp_stride:u64 = const() {"value":671}'),'actual-view-requires-0'),
 ('wrong-page-mask',new.replace('sp_mask:u64 = const() {"value":255}','sp_mask:u64 = const() {"value":511}'),'discontiguous-second-page'),
 ('inclusive-bound',new.replace('sn_more:bool = compare.lt(sn_next,sn_limit)','sn_more:bool = compare.le(sn_next,sn_limit)'),'all-inactive-1-False'),
 ('skip-active-view',new.replace('branch v29 b6(v17,v18,v19) scan_advance(v17,v18,v19,sv_limit,sv_active_logical,sv_active_physical)','jump scan_advance(v17,v18,v19,sv_limit,sv_active_logical,sv_active_physical)'),'actual-view-requires-0'),
 ('early-success',new.replace('branch sa_live b4(ak_s,ak_i,ak_pointer,ak_limit,ak_logical,ak_physical) scan_advance(ak_s,ak_i,ak_pointer,ak_limit,ak_logical,ak_physical)','jump b3()'),'first-view-word-trap-0'),
 ('ignore-active-high-byte',new.replace('za_fold7:u8 = bit.or(za_fold6,za_byte7)','za_fold7:u8 = bit.or(za_fold6,za_fold6)'),'zero-active-bit-56'),
 ('ignore-view-high-byte',new.replace('zv_fold7:u8 = bit.or(zv_fold6,zv_byte7)','zv_fold7:u8 = bit.or(zv_fold6,zv_fold6)'),'zero-view-bit-56'),
 ('reorder-active-loads',new.replace('  za_byte1:u8 = buffer.load(ak_s,za_index1)','  za_swap_index2:usize = int.add.wrap(za_index1,za_offset1)\n  za_byte1:u8 = buffer.load(ak_s,za_swap_index2)').replace('za_byte2:u8 = buffer.load(ak_s,za_index2)','za_byte2:u8 = buffer.load(ak_s,za_index1)'),'zero-active-bit-0'),
 ('omit-final-active-load',new.replace('za_byte7:u8 = buffer.load(ak_s,za_index7)','za_byte7:u8 = const() {"value":0}'),'first-active-word-trap-7'),
 ('skip-tag-transition-guard',new.replace('sc_same_tag:bool = compare.lt(sc_changed,sc_tag)','sc_same_tag:bool = const() {"value":true}'),'physical-cache-high-to-low-663')]
 need([(n,c)for n,_,c in mutations]==[(m['name'],m['input_case'])for m in parent['mutants']],'all original10 mutant purposes and original witnesses retained')
 previous_by={c['label']:c for c in parent['cases']};rejected=[]
 for label,text,case in mutations:
  need(text!=new,'actual mutant source differs: '+label);mut=dict(f);mut.update(parse(text))
  try:
   _,observed,mutant_out=compare(f,mut,case_inputs[case]);prior=previous_by[case]
   need(observed['outcome']==prior['new']['outcome']and mutant_out==unpack(parent_inputs[prior['output']['sha256']]),'actual mutant changes the original complete outcome or Owner bytes')
   need(unpack(pack_events(observed['events']))==unpack(prior['new']['events']),'actual mutant changes complete original memory-event order')
  except AssertionError as e:rejected.append(dict(name=label,input_case=case,error=str(e),whole_mutant_utf8=text))
  else:raise AssertionError('actual mutated HIA accepted '+label)
 proof=dict(schema='heptatorch.physical-cursor.u8-increments.complete-source-model-proof.v1',all205_original_bodies=old_raw.decode(),candidate=new,physical_cursor_predecessor=parent['candidate'],physical_cursor_original_proof=parent_report['proof'],whole_source_relation=pin(relation_raw),inputs=parent_inputs,cases=cases,mutants=rejected,all289_complete_inputs_outputs_outcomes_calls_and_memory_events_exact=True,all_original_mutant_witnesses_retained=True,original_mutation_suffix_unchanged=True,actual_highwater_costs=highwater)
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
 decoded=dict(bytes=decoded_bytes,sha256=decoded_hash.hexdigest());back=hashlib.sha256();back_bytes=0
 with gzip.open(OUT/'COMPLETE_PROOF.json.gz','rb')as stream:
  while True:
   chunk=stream.read(1<<20)
   if not chunk:break
   back.update(chunk);back_bytes+=len(chunk)
 need(dict(bytes=back_bytes,sha256=back.hexdigest())==decoded,'whole streamed proof gzip CRC and EOF inverse')
 compressed=(OUT/'COMPLETE_PROOF.json.gz').read_bytes()
 report=dict(schema='heptatorch.physical-cursor.u8-increments.actual-complete-source-model.v1',status='PASS_ALL289_COMPLETE_PARENT_MEMORY_EVENTS_AND_OUTPUT_BYTES_EXACT',counts=dict(statistics),mutants_rejected=len(rejected),closure_functions=205,all204_other_bodies_unchanged=True,original_mutation_suffix_unchanged=True,all_original_mutant_witnesses_retained=True,original_cpu_seconds=60,original_wall_seconds=90,original_address_space_bytes=1<<30,original_instruction_bound_per_case=12000000,whole_source_relation=pin(relation_raw),physical_cursor_original_proof=parent_report['proof'],proof=dict(compressed=pin(compressed),decoded=decoded),actual_highwater_costs=highwater,elapsed_seconds=time.monotonic()-start,native_executed=False,original3043_qualification=None,whole_run_speedup_claimed=False)
 signal.alarm(0);raw=enc(report);(OUT/'REPORT.json').write_bytes(raw);(ROOT/'MODEL_REPORT.json').write_bytes(raw)
 print(json.dumps(dict(status=report['status'],counts=report['counts'],mutants=report['mutants_rejected'],elapsed=report['elapsed_seconds'],proof=report['proof'],highwater=highwater),sort_keys=True))
if __name__=='__main__':main()
