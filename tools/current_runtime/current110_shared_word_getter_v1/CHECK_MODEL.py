import base64,collections,gzip,hashlib,json,os,resource,runpy,signal,time,zlib
from pathlib import Path
R=Path(__file__).resolve().parent;O=R/'actual-model';assert not O.exists();O.mkdir();start=time.monotonic()
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));os.nice(19)
def alarm(a,b):raise TimeoutError('original90second complete model wall bound')
signal.signal(signal.SIGALRM,alarm);signal.alarm(90)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(n,b):(O/n).write_bytes(b)
manifest=json.loads((R/'parent-transport/MANIFEST.json').read_bytes());packed=b''
for i,row in enumerate(manifest['parts']):
 raw=(R/'parent-transport'/row['name']).read_bytes();need(pin(raw)=={k:row[k]for k in('bytes','sha256')},'entire frozen parent part');j=json.loads(raw);b=base64.b64decode(j['data_base64'],validate=True);need(j['index']==i and j['offset']==len(packed)and pin(b)==j['raw'],'complete decoded original part');packed+=b
need(pin(packed)==manifest['compressed'],'complete parent gzip');d=zlib.decompressobj(31);raw=d.decompress(packed,manifest['decoded']['bytes']+1);need(not d.unconsumed_tail,'exact original decoded bound');raw+=d.flush();need(d.eof and not d.unused_data and pin(raw)==manifest['decoded'],'entire original proof CRC/EOF');parent=json.loads(raw)
need(parent['schema']=='heptatorch.cursor-elision-two-body.complete-source-model-proof.v1'and len(parent['cases'])==289,'complete exact previous candidate proof')
vm=(R/'source/ORIGINAL_VM_AND_MODEL.py').read_bytes();need(pin(vm)==dict(bytes=21927,sha256='4eb0d3d5787448a43e1c145d9db0453002819cff99c1bcd147a7e59d2b2d1031'),'original unmodified source VM')
M=runpy.run_path(str(R/'source/ORIGINAL_VM_AND_MODEL.py'),run_name='_original_complete_VM');parse=M['parse'];unpack=M['unpack'];pack_events=M['pack_events'];before=(R/'source/BEFORE_CLOSURE.hepta').read_text();after=(R/'source/AFTER_CLOSURE.hepta').read_text();need(before==parent['all205_after_bodies'],'entire original current205 closure');f=parse(before);g=parse(after);need(len(f)==len(g)==205 and sorted(n for n in f if f[n]['text']!=g[n]['text'])==['getw'],'only one of205 bodies changes');need(not g['so_uget']['calls'],'new shared helper has no calls')
def pack(b):
 c=zlib.compress(b,6);r=dict(raw=pin(b),zlib=pin(c),data_base64=base64.b64encode(c).decode());need(unpack(r)==b,'complete representation inverse');return r
class TraceVM(M['VM']):
 def __init__(self,funcs,owner):
  super().__init__(funcs);self.owner=owner;self.parents=[];self.call_trace=[]
 def value(self,v):
  if isinstance(v,bytearray):need(v is self.owner,'only the original Owner alias');return dict(owner=0,bytes=len(v))
  if isinstance(v,(list,tuple)):return[self.value(x)for x in v]
  need(v is None or type(v)in(int,bool),'complete scalar call value');return v
 def run(self,name,args):
  parent=self.parents[-1]if self.parents else None;entry=dict(event='enter',name=name,parent=parent,args=self.value(args),memory_event=len(self.events));self.call_trace.append(entry);self.parents.append(name)
  try:
   result=super().run(name,args);self.call_trace.append(dict(event='return',name=name,parent=parent,result=self.value(result),memory_event=len(self.events)));return result
  except M['Trap']as e:self.call_trace.append(dict(event='trap',name=name,parent=parent,trap=e.data,memory_event=len(self.events)));raise
  finally:self.parents.pop()
def execute(funcs,data,entry='to_view_sync_requires',args=None):
 b=bytearray(data);v=TraceVM(funcs,b)
 try:outcome=dict(return_value=v.run(entry,[b]+([]if args is None else args)),first_trap=None)
 except M['Trap']as e:outcome=dict(return_value=None,first_trap=e.data)
 return dict(outcome=outcome,events=v.events,calls=dict(v.calls),instructions=v.steps),bytes(b),v.call_trace
def expanded(trace):return[r for r in trace if not(r['name']=='so_uget'and r['parent']=='getw')]
inputs=parent['original_inputs'];need(len(inputs)==431,'all431 original input/output containers');cases=[];stats=collections.Counter();by_label={};introduced=0
for previous in parent['cases']:
 label=previous['label'];need(label not in by_label,'unique original case');data=unpack(inputs[previous['input']['sha256']]);expected=unpack(inputs[previous['output']['sha256']]);prior=previous['after'];x,a,xt=execute(f,data);y,b,yt=execute(g,data)
 need(a==b==expected and x['outcome']==y['outcome']==prior['outcome'],'every original full output and first trap');need(x['events']==y['events'],'entire ordered original memory stream');need(x['calls']==prior['calls']and x['instructions']==prior['instructions'],'entire original baseline execution');need(expanded(yt)==xt,'all ordered original call arguments returns traps and memory positions preserved after expansion of sole new pure helper')
 for n in set(x['calls'])|set(y['calls']):
  if n!='so_uget':need(x['calls'].get(n,0)==y['calls'].get(n,0),'all original call multiplicities preserved')
 added=sum(t['event']=='enter'and t['name']=='so_uget'and t['parent']=='getw'for t in yt);need(y['calls'].get('so_uget',0)-x['calls'].get('so_uget',0)==added,'exact new helper call count');introduced+=added
 ev=pack_events(x['events']);need(unpack(ev)==unpack(prior['events']),'whole frozen original memory bytes');stats['cases']+=1;stats['first_traps']+=int(x['outcome']['first_trap']is not None);stats['write_cases']+=int(any(e[0]=='store'for e in x['events']));stats['full_original_call_tree_equal_after_helper_expansion']+=1
 x['events']=ev;y['events']=ev;x['complete_call_tree']=pack((json.dumps(xt,sort_keys=True,separators=(',',':'))+'\n').encode());y['complete_call_tree']=pack((json.dumps(yt,sort_keys=True,separators=(',',':'))+'\n').encode());cases.append(dict(label=label,input=previous['input'],output=previous['output'],before=x,after=y,new_pure_helper_calls=added));by_label[label]=(data,expected,prior)
need(dict(stats)==dict(cases=289,first_traps=58,write_cases=152,full_original_call_tree_equal_after_helper_expansion=289),'entire fixed original population')

mutants=[];mutant_outputs={}
for old in parent['original_mutants']:
 name,label,source=old['name'],old['input_case'],old['whole_mutant_utf8'];need(source!=g['to_view_sync_requires']['text'],'actual original mutation');h=dict(g);h.update(parse(source));data,expected,prior=by_label[label];observed,out,tree=execute(h,data);events=pack_events(observed['events']);diff=dict(outcome=observed['outcome']!=prior['outcome'],memory=out!=expected,ordered_events=unpack(events)!=unpack(prior['events']));need(any(diff.values()),'original fixed mutant rejected '+name);observed['events']=events;observed['complete_call_tree']=pack(enc(tree));p=pin(out)
 if p['sha256']not in inputs:mutant_outputs[p['sha256']]=pack(out)
 mutants.append(dict(name=name,input_case=label,whole_mutant_utf8=source,observed=observed,output=p,differences=diff))
need(len(mutants)==10,'all ten original mutant purposes and witnesses')
getter_cases=[];getter_inputs={};MASK=(1<<64)-1
def getter_case(label,raw,offset):
 x,a,xt=execute(f,raw,'getw',[offset]);y,b,yt=execute(g,raw,'getw',[offset]);need(a==b==raw and x['outcome']==y['outcome']and x['events']==y['events']and expanded(yt)==xt,'all direct getter observations '+label);p=pin(raw)
 if p['sha256']not in getter_inputs:getter_inputs[p['sha256']]=pack(raw)
 x['events']=pack_events(x['events']);y['events']=pack_events(y['events']);x['complete_call_tree']=pack(enc(xt));y['complete_call_tree']=pack(enc(yt));getter_cases.append(dict(label=label,input=p,offset=offset,before=x,after=y))
for bit in range(64):getter_case('single-bit-'+str(bit),(1<<bit).to_bytes(8,'little'),0)
getter_case('all-ones',bytes([255])*8,0);getter_case('lane-pattern',bytes([1,2,4,8,16,32,64,128]),0)
for offset in[0,1,7,16,139264,MASK,MASK-7]:
 for size in[0,1,7,8,9,32]:getter_case('boundary-'+str(offset)+'-'+str(size),bytes((i*37+11)&255 for i in range(size)),offset)
for relative in[0,1,64,139264]:
 b=M['state'](1,True);offset=(1<<63)+relative;at=M['physical'](b,offset);need(0<=at and at+8<=len(b),'whole tagged fixture');b[at:at+8]=bytes([1,2,4,8,16,32,64,128]);getter_case('tagged-valid-'+str(relative),bytes(b),offset)
need(len(getter_cases)==112,'complete direct getter population')
symbolic=json.loads((R/'SYMBOLIC_PROOF.json').read_bytes());need(symbolic['status']=='PASS'and symbolic['source_after']==pin(g['getw']['text'].encode()),'whole actual symbolic result binding')
getter_mutants=[]
for m in symbolic['mutants']:
 source=m['source'];h=dict(g);h.update(parse(source));offset=1 if m['name']=='wrong-common-call-offset-zero'else 0;raw=bytes(range(1,10))if offset else bytes(range(1,9));x,a,xt=execute(f,raw,'getw',[offset]);y,b,yt=execute(h,raw,'getw',[offset]);diff=dict(outcome=x['outcome']!=y['outcome'],ordered_memory=x['events']!=y['events'],original_call_tree=xt!=expanded(yt),memory=a!=b);need(diff['outcome']or diff['ordered_memory']or diff['memory'],'actual valid-HIA getter mutation changes observable behavior');getter_mutants.append(dict(name=m['name'],whole_mutant_utf8=source,whole_input_hex=raw.hex(),offset=offset,reference=x,observed=y,differences=diff,reference_call_tree=xt,observed_call_tree=yt))
need(len(getter_mutants)==3,'all three valid-source getter mutants rejected')
proof=dict(schema='heptatorch.shared-word-getter.complete-source-model-proof.v1',all205_before_bodies=before,all205_after_bodies=after,parent_complete_proof=manifest,whole_original_VM=pin(vm),symbolic_proof=pin((R/'SYMBOLIC_PROOF.json').read_bytes()),original_inputs=inputs,cases=cases,original_mutants=mutants,mutant_outputs=mutant_outputs,getter_inputs=getter_inputs,getter_cases=getter_cases,getter_mutants=getter_mutants,only_new_internal_helper='getw calls unchanged pure so_uget after the complete original object_address call',full_original_call_tree_equal_after_expanding_that_helper=True,native_executed=False,full_api_qualification=False)
hash_decoded=hashlib.sha256();decoded_bytes=0;pending=[];characters=0
with(O/'COMPLETE_PROOF.json.gz').open('xb')as target:
 with gzip.GzipFile(fileobj=target,mode='wb',compresslevel=6,mtime=0)as out:
  for token in json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False).iterencode(proof):
   pending.append(token);characters+=len(token)
   if characters>=131072:
    b=''.join(pending).encode();out.write(b);hash_decoded.update(b);decoded_bytes+=len(b);pending=[];characters=0
  b=(''.join(pending)+'\n').encode();out.write(b);hash_decoded.update(b);decoded_bytes+=len(b)
decoded=dict(bytes=decoded_bytes,sha256=hash_decoded.hexdigest());compressed=(O/'COMPLETE_PROOF.json.gz').read_bytes();d=zlib.decompressobj(31);raw=d.decompress(compressed,decoded_bytes+1);need(not d.unconsumed_tail,'complete proof decoded bound');raw+=d.flush();need(d.eof and not d.unused_data and pin(raw)==decoded and json.loads(raw)==proof,'entire produced proof CRC EOF and exact JSON inverse')
report=dict(schema='heptatorch.shared-word-getter.actual-model-report.v1',status='PASS',elapsed_seconds=time.monotonic()-start,statistics=dict(stats),complete_functions=205,unchanged_functions=204,original_input_output_containers=431,actual_new_internal_helper_calls=introduced,all_original_ordered_memory_events_exact=True,all_original_call_arguments_returns_traps_and_order_preserved_after_helper_expansion=True,before_instructions=sum(c['before']['instructions']for c in cases),after_instructions=sum(c['after']['instructions']for c in cases),original_mutants_rejected=10,additional_getter_cases=112,additional_valid_HIA_getter_mutants_rejected=3,before_closure=pin(before.encode()),after_closure=pin(after.encode()),proof=dict(compressed=pin(compressed),decoded=decoded),original_limits=dict(cpu_seconds=60,wall_seconds=90,address_space_bytes=1<<30,instructions_per_case=12000000),native_executed=False,runtime_qualified=False,full_api_qualification=False)
save('REPORT.json',enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True),flush=True)
