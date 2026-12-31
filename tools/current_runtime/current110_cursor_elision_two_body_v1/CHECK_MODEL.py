import base64,collections,gzip,hashlib,json,os,resource,runpy,signal,struct,time,zlib
from pathlib import Path
R=Path(__file__).resolve().parent;O=R/'actual-model';assert not O.exists();O.mkdir();start=time.monotonic()
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));os.nice(19)
def alarm(a,b):raise TimeoutError('original complete model90second wall bound')
signal.signal(signal.SIGALRM,alarm);signal.alarm(90)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(n,b):
 with(O/n).open('xb')as s:s.write(b)
 need((O/n).read_bytes()==b,'complete output inverse')
manifest=json.loads((R/'parent-transport/MANIFEST.json').read_bytes());packed=bytearray()
for i,r in enumerate(manifest['parts']):
 raw=(R/'parent-transport'/r['name']).read_bytes();need(pin(raw)=={k:r[k]for k in('bytes','sha256')},'whole original transport');j=json.loads(raw);b=base64.b64decode(j['data_base64'],validate=True);need(j['index']==i and j['offset']==len(packed)and pin(b)==j['raw'],'whole decoded part');packed+=b
need(pin(packed)==manifest['compressed'],'whole original gzip');d=zlib.decompressobj(31);raw=d.decompress(packed,manifest['decoded']['bytes']+1);need(not d.unconsumed_tail,'original exact decoded cap');raw+=d.flush();need(d.eof and not d.unused_data and pin(raw)==manifest['decoded'],'whole original corpus CRC and EOF');parent=json.loads(raw)
need(parent['schema']=='heptatorch.physical-cursor.u8-increments.complete-source-model-proof.v1'and len(parent['cases'])==289 and len(parent['mutants'])==10,'complete original corpus')
vmraw=(R/'source/ORIGINAL_VM_AND_MODEL.py').read_bytes();need(pin(vmraw)=={'bytes':21927,'sha256':'4eb0d3d5787448a43e1c145d9db0453002819cff99c1bcd147a7e59d2b2d1031'},'entire original parse VM and event comparator')
M=runpy.run_path(str(R/'source/ORIGINAL_VM_AND_MODEL.py'),run_name='_complete_original_model_helpers');parse=M['parse'];execute=M['execute'];unpack=M['unpack'];pack_events=M['pack_events']
f=parse(parent['all205_original_bodies']);need(len(f)==205,'all205 original bodies');before_so=(R/'source/BEFORE_SO_UGET.hepta').read_text();after_so=(R/'source/AFTER_SO_UGET.hepta').read_text();before_view=(R/'source/BEFORE_VIEW.hepta').read_text();after_view=(R/'source/AFTER_VIEW.hepta').read_text()
need(before_view==parent['candidate'],'entire original observed u8 candidate');f.update(parse(before_so+before_view));g=dict(f);g.update(parse(after_so+after_view))
need(set(f)==set(g)and sorted(n for n in f if f[n]['text']!=g[n]['text'])==['so_uget','to_view_sync_requires'],'only two complete existing bodies change')
before_closure=''.join(f[n]['text']for n in sorted(f)).encode();after_closure=''.join(g[n]['text']for n in sorted(g)).encode();need(pin(before_closure)=={'bytes':921849,'sha256':'fba917fe2f5b711f896641a67d28c6000c365c2178563ed93cf888941ab1cdfc'}and pin(after_closure)=={'bytes':920953,'sha256':'31d9c569807535e141268d305b5f5e97f5fa072ca01b2bb91a32948ac3b5be30'},'whole preoffline current-runtime205 closures recovered exactly')
save('CURRENT_CLOSURE.hepta',before_closure);save('CANDIDATE_CLOSURE.hepta',after_closure)
inputs=parent['inputs'];cases=[];by_label={};stats=collections.Counter()
for prev in parent['cases']:
 label=prev['label'];need(label not in by_label,'unique original case');data=unpack(inputs[prev['input']['sha256']]);expected=unpack(inputs[prev['output']['sha256']]);need(pin(data)==prev['input']and pin(expected)==prev['output'],'all complete original input/output bytes')
 x,a=execute(f,data);y,b=execute(g,data);need(a==b==expected,'all Owner output bytes equal');need(x['outcome']==y['outcome']==prev['new']['outcome'],'all original outcomes and first traps equal');need(x['events']==y['events'],'every actual ordered load/store equal');need(x['calls']==y['calls']==prev['new']['calls'],'all original call multiplicities retained')
 events=pack_events(x['events']);need(unpack(events)==unpack(prev['new']['events']),'entire original observed memory stream exact')
 stats['cases']+=1;stats['first_traps']+=int(x['outcome']['first_trap']is not None);stats['write_cases']+=int(any(e[0]=='store'for e in x['events']));stats['exact_event_cases']+=1
 x['events']=events;y['events']=events;cases.append({'label':label,'input':prev['input'],'output':prev['output'],'before':x,'after':y,'original_observed_instructions':prev['new']['instructions']});by_label[label]=(data,expected,prev['new'])
need(dict(stats)=={'cases':289,'first_traps':58,'write_cases':152,'exact_event_cases':289},'entire original fixed population')

mutations=[
 ('wrong-stride',after_view.replace('sc_stride:u64 = const() {"value":672}','sc_stride:u64 = const() {"value":671}'),'actual-view-requires-0'),
 ('wrong-page-mask',after_view.replace('sp_mask:u64 = const() {"value":255}','sp_mask:u64 = const() {"value":511}'),'discontiguous-second-page'),
 ('inclusive-bound',after_view.replace('sn_more:bool = compare.lt(sn_next,sn_limit)','sn_more:bool = compare.le(sn_next,sn_limit)'),'all-inactive-1-False'),
 ('skip-active-view',after_view.replace('branch v29 b6(v17,v18,v19) scan_advance(v17,v18,v19,sv_limit,sv_active_physical)','jump scan_advance(v17,v18,v19,sv_limit,sv_active_physical)'),'actual-view-requires-0'),
 ('early-success',after_view.replace('branch sa_live b4(ak_s,ak_i,ak_pointer,ak_limit,ak_physical) scan_advance(ak_s,ak_i,ak_pointer,ak_limit,ak_physical)','jump b3()'),'first-view-word-trap-0'),
 ('ignore-active-high-byte',after_view.replace('za_fold7:u8 = bit.or(za_fold6,za_byte7)','za_fold7:u8 = bit.or(za_fold6,za_fold6)'),'zero-active-bit-56'),
 ('ignore-view-high-byte',after_view.replace('zv_fold7:u8 = bit.or(zv_fold6,zv_byte7)','zv_fold7:u8 = bit.or(zv_fold6,zv_fold6)'),'zero-view-bit-56'),
 ('reorder-active-loads',after_view.replace('  za_byte1:u8 = buffer.load(ak_s,za_index1)','  za_swap_index2:usize = int.add.wrap(za_index1,za_offset1)\n  za_byte1:u8 = buffer.load(ak_s,za_swap_index2)').replace('za_byte2:u8 = buffer.load(ak_s,za_index2)','za_byte2:u8 = buffer.load(ak_s,za_index1)'),'zero-active-bit-0'),
 ('omit-final-active-load',after_view.replace('za_byte7:u8 = buffer.load(ak_s,za_index7)','za_byte7:u8 = const() {"value":0}'),'first-active-word-trap-7'),
 ('skip-tag-transition-guard',after_view.replace('sc_same_tag:bool = compare.lt(sc_changed,sc_tag)','sc_same_tag:bool = const() {"value":true}'),'physical-cache-high-to-low-663')]
need([(n,c)for n,_,c in mutations]==[(m['name'],m['input_case'])for m in parent['mutants']],'all original10 mutation purposes and fixed witnesses')
def pack(raw):
 b=zlib.compress(raw,6);r=dict(raw=pin(raw),zlib=pin(b),data_base64=base64.b64encode(b).decode());need(unpack(r)==raw,'whole new memory representation');return r
mutants=[];mutant_outputs={}
for name,source,label in mutations:
 need(source!=after_view,'actual changed mutant source '+name)
 h=dict(g);changed=parse(source);need(set(changed)=={'to_view_sync_requires'},'one whole mutant body');h.update(changed)
 data,expected,prior=by_label[label];observed,out=execute(h,data);events=pack_events(observed['events'])
 differences=dict(outcome=observed['outcome']!=prior['outcome'],output=out!=expected,ordered_events=unpack(events)!=unpack(prior['events']))
 need(any(differences.values()),'actual HIA mutant rejected '+name);observed['events']=events;op=pin(out)
 if op['sha256']not in inputs:mutant_outputs[op['sha256']]=pack(out)
 mutants.append(dict(name=name,input_case=label,whole_mutant_utf8=source,observed=observed,output=op,differences=differences))
need(len(inputs)==431 and {c[k]['sha256']for c in parent['cases']for k in('input','output')}==set(inputs),'entire431 original input/output containers')
MASK=(1<<64)-1
def getter(funcs,raw,offset):
 b=bytearray(raw);vm=M['VM'](funcs)
 try:outcome=dict(return_value=vm.run('so_uget',[b,offset]),first_trap=None)
 except M['Trap']as e:outcome=dict(return_value=None,first_trap=e.data)
 return dict(outcome=outcome,events=vm.events,calls=dict(vm.calls),instructions=vm.steps),bytes(b)
getter_cases=[]
def getter_case(label,raw,base):
 offset=(base-139264)&MASK;x,a=getter(f,raw,offset);y,b=getter(g,raw,offset)
 need(x['outcome']==y['outcome']and x['events']==y['events']and x['calls']==y['calls']and a==b==raw,'complete isolated getter equality '+label)
 getter_cases.append(dict(label=label,whole_input_hex=raw.hex(),offset=offset,base=base,before=x,after=y))
for bit in range(64):getter_case('single-bit-'+str(bit),(1<<bit).to_bytes(8,'little'),0)
getter_case('all-ones',bytes([255])*8,0)
getter_case('lane-pattern',bytes([1,2,4,8,16,32,64,128]),0)
for base in[0,1,7,16,139264,MASK,MASK-7]:
 for size in[0,1,7,8,9,32]:getter_case('boundary-'+str(base)+'-'+str(size),bytes((i*37+11)&255 for i in range(size)),base)
need(len(getter_cases)==108,'complete isolated getter population')
getter_mutants=[]
for name,source in[
 ('increment-two',after_so.replace('increment:usize = const() {"value":1}','increment:usize = const() {"value":2}')),
 ('highest-shift-fifty-five',after_so.replace('shift_7:u64 = const() {"value":56}','shift_7:u64 = const() {"value":55}')),
 ('omit-fifth-load',after_so.replace('byte_4:u8 = buffer.load(v0,index_4)','byte_4:u8 = const() {"value":0}'))]:
 need(source!=after_so,'actual getter mutation');h=dict(g);h.update(parse(source));raw=bytes([255])*8;offset=(-139264)&MASK;reference,_=getter(g,raw,offset);observed,out=getter(h,raw,offset)
 differences=dict(outcome=observed['outcome']!=reference['outcome'],ordered_events=observed['events']!=reference['events'],memory=out!=raw)
 need(any(differences.values()),'actual getter mutant rejected '+name)
 getter_mutants.append(dict(name=name,whole_mutant_utf8=source,whole_input_hex=raw.hex(),offset=offset,reference=reference,observed=observed,output_hex=out.hex(),differences=differences))
suffix='block b6(v30:mutbuf,v31:u64,v32:u64)\n'
need(before_view[before_view.index(suffix):]==after_view[after_view.index(suffix):],'entire original mutation/refusal suffix unchanged')
proof=dict(schema='heptatorch.cursor-elision-two-body.complete-source-model-proof.v1',parent_complete_proof=manifest,original_vm=pin(vmraw),all205_before_bodies=before_closure.decode(),all205_after_bodies=after_closure.decode(),original_inputs=inputs,cases=cases,original_mutants=mutants,mutant_outputs=mutant_outputs,getter_cases=getter_cases,getter_mutants=getter_mutants,all289_complete_inputs_outputs_outcomes_calls_and_memory_events_exact=True,all_original_mutant_witnesses_retained=True,original_mutation_suffix_unchanged=True,interpretation='64-bit integer and usize HIA source execution only; no new native compiler or runtime execution')
decoded_hash=hashlib.sha256();decoded_bytes=0;pending=[];pending_chars=0
with(O/'COMPLETE_PROOF.json.gz').open('xb')as target:
 with gzip.GzipFile(fileobj=target,mode='wb',compresslevel=6,mtime=0)as out:
  for token in json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False).iterencode(proof):
   pending.append(token);pending_chars+=len(token)
   if pending_chars>=131072:
    chunk=''.join(pending).encode();out.write(chunk);decoded_hash.update(chunk);decoded_bytes+=len(chunk);pending=[];pending_chars=0
  chunk=(''.join(pending)+'\n').encode();out.write(chunk);decoded_hash.update(chunk);decoded_bytes+=len(chunk)
decoded=dict(bytes=decoded_bytes,sha256=decoded_hash.hexdigest());compressed=(O/'COMPLETE_PROOF.json.gz').read_bytes();d=zlib.decompressobj(31);whole=d.decompress(compressed,decoded_bytes+1);need(not d.unconsumed_tail,'whole proof original decoded bound');whole+=d.flush();need(d.eof and not d.unused_data and pin(whole)==decoded,'complete output gzip CRC and EOF inverse');need(json.loads(whole)==proof,'complete proof JSON inverse including every integer')
elapsed=time.monotonic()-start
report=dict(schema='heptatorch.cursor-elision-two-body.actual-model-report.v1',status='PASS',elapsed_seconds=elapsed,statistics=dict(stats),complete_original_functions=205,unchanged_original_functions=203,original_input_output_containers=431,original_mutants_rejected=len(mutants),additional_getter_cases=len(getter_cases),additional_getter_mutants_rejected=len(getter_mutants),before_closure=pin(before_closure),after_closure=pin(after_closure),proof=dict(compressed=pin(compressed),decoded=decoded),all_original_memory_events_exact=True,all_original_call_multiplicities_exact=True,original_mutation_refusal_suffix_exact=True,resource_limits=dict(cpu_seconds=60,address_space_bytes=1073741824,wall_seconds=90,per_case_instructions=12000000,nice_increment=19),before_instructions=sum(c['before']['instructions']for c in cases),after_instructions=sum(c['after']['instructions']for c in cases),native_build_executed=False,native_runtime_executed=False,full_api_qualification=False)
save('REPORT.json',enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True),flush=True)
