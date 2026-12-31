"""Full storage-word and tagged-getw source execution; no native admission."""
from pathlib import Path
import collections,gzip,hashlib,json,resource,signal,struct,time
ROOT=Path('/workspace/heptatorch-souget-fixed8-v1')
SOURCE=Path('/dev/shm/heptatorch-souget-fixed8-source-v1')
OUT=Path('/dev/shm/heptatorch-souget-fixed8-model-v1')
RUNTIME=Path('/workspace/heptatorch-root-integer-classification-v2/canonical110/source82/tools/current_runtime/source/runtime.hepta')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def alarm(a,b):raise TimeoutError('complete source model original90second bound')
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));signal.signal(signal.SIGALRM,alarm);signal.alarm(90)
need(not OUT.exists(),'fresh complete source model');OUT.mkdir();start=time.monotonic()
helper=Path('/workspace/heptatorch-getw-fixed8-v1/CHECK_GETW_FIXED8.py').read_bytes();need(pin(helper)=={'bytes':8723,'sha256':'f002243264b88de4401019b53d0a0f1124d74302b0a86e92ee1292c1e981c128'},'unchanged full source VM')
M={'__name__':'complete_frozen_reader_vm'};exec(compile(helper,'<complete_frozen_reader_vm>','exec'),M)
raw=RUNTIME.read_bytes();need(pin(raw)=={'bytes':15697409,'sha256':'38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'},'whole actual canonical runtime')
relation_raw=(SOURCE/'COMPLETE_FUNCTION_INVERSE.json').read_bytes();r=json.loads(relation_raw);f=M['parse'](raw.decode());need(len(f)==4470,'complete original4470')
old=r['before']['whole_utf8'];new=r['after']['whole_utf8'];need(f['so_uget']['text']==old,'entire original storage reader');g=dict(f);g.update(M['parse'](new))
need([n for n in f if f[n]!=g[n]]==['so_uget'],'one complete body changed')
need(f['so_uget']['calls']==g['so_uget']['calls']==[],'same no-callee primitive')
closure={'getw','object_address','so_uget','so_data_base'}
for n in closure-{'so_uget'}:need(f[n] is g[n],'all other full addressing bodies retained')
def execute(funcs,name,b,address):
 vm=M['VM'](funcs)
 try:o={'return':vm.run(name,[b,address]),'trap':None}
 except M['Trap'] as e:o={'return':None,'trap':e.data}
 return {'outcome':o,'reads':vm.reads,'calls':vm.calls,'instructions':vm.steps}
def compare(funcs,name,b,address):
 x=execute(f,name,b,address);y=execute(funcs,name,b,address)
 need({k:x[k] for k in ('outcome','reads','calls')}=={k:y[k] for k in ('outcome','reads','calls')},'complete ordered reads / first trap / value / calls equal')
 return x,y
cases=[];counts=collections.Counter();pairs=collections.Counter();traps=0
def one(label,name,b,address):
 global traps
 before=pin(b);x,y=compare(g,name,b,address);need(pin(b)==before,'no state mutation');counts[name]+=1;traps+=int(x['outcome']['trap'] is not None);pairs[(name,x['instructions'],y['instructions'])]+=1
 cases.append({'name':label,'entry':name,'input':before,'address':address,'outcome':x['outcome'],'complete_reads':x['reads'],'calls':x['calls'],'old_instructions':x['instructions'],'new_instructions':y['instructions']})
for name in ['getw','so_uget']:
 prefix=b'' if name=='getw' else bytes(139264)
 for length in range(81):
  b=prefix+bytes((i*37+11)&255 for i in range(length))
  for address in range(96):one('%s-every-extent-%d-%d'%(name,length,address),name,b,address)
 for at in range(8):
  for val in range(256):
   data=bytearray(8);data[at]=val;one('%s-single-byte-%d-%d'%(name,at,val),name,prefix+bytes(data),0)
 for address in [(1<<63)-9,(1<<63)-8,(1<<63)-1,1<<63,(1<<64)-8,(1<<64)-1]:one(name+'-extreme-'+str(address),name,prefix+bytes(range(128)),address)
for slots in [0,1,4,64,65536,(1<<63)-1,(1<<64)-1]:
 b=bytearray((i*29+3)&255 for i in range(300000));struct.pack_into('<Q',b,139280,slots)
 for rel in [0,1,7,8,4095,131071,(1<<63)-9,(1<<63)-8,(1<<63)-1]:one('tagged-%d-%d'%(slots,rel),'getw',bytes(b),(1<<63)|rel)
for length in range(139264,139289):one('tagged-header-first-trap-'+str(length),'getw',bytes((i*3+19)&255 for i in range(length)),1<<63)
for length in range(17):
 for offset in range(16):one('storage-wrap-%d-%d'%(length,offset),'so_uget',bytes((i*17)&255 for i in range(length)),((1<<64)-139264+offset)&((1<<64)-1))
mutants=[('wrong-base',new.replace('storage_base:u64 = const() {"value":139264}','storage_base:u64 = const() {"value":139265}'),bytes(139264)+b'\x01',0),('wrong-first-read',new.replace('offset_0:u64 = const() {"value":0}','offset_0:u64 = const() {"value":7}'),bytes(139264)+b'\x01',0),('wrong-shift',new.replace('shift_1:u64 = const() {"value":8}','shift_1:u64 = const() {"value":16}'),bytes(139264)+bytes(range(8)),0),('missing-last-byte',new.replace('ret(accumulator_8)','ret(accumulator_7)'),bytes(139264)+bytes(range(8)),0)]
refusals=[]
for label,body,b,address in mutants:
 wrong=dict(f);wrong.update(M['parse'](body))
 try:compare(wrong,'so_uget',b,address)
 except AssertionError as e:refusals.append({'name':label,'rejection':str(e),'whole_mutant':body})
 else:raise AssertionError('actual mutant accepted '+label)
proof=enc({'schema':'heptatorch.souget-fixed8.complete-source-cases.v1','cases':cases,'mutants':refusals,'complete_original_closure':{n:f[n]['text'] for n in sorted(closure)},'candidate':new})
packed=gzip.compress(proof,compresslevel=6,mtime=0);need(gzip.decompress(packed)==proof,'whole proof byte inverse');(OUT/'COMPLETE_PROOF.json.gz').write_bytes(packed)
report={'schema':'heptatorch.souget-fixed8.actual-source-model.v1','status':'PASS_COMPLETE_VALUES_READ_ORDER_FIRST_TRAPS','cases':len(cases),'cases_by_entry':dict(counts),'first_traps':traps,'mutants_rejected':len(refusals),'instructions':[{'entry':n,'old':a,'new':b,'cases':v} for (n,a,b),v in sorted(pairs.items())],'original_vm':pin(helper),'runtime':pin(raw),'relation':pin(relation_raw),'proof':{'compressed':pin(packed),'decoded':pin(proof)},'elapsed_seconds':time.monotonic()-start,'native_executed':False,'original3043_qualification':None}
signal.alarm(0);(OUT/'REPORT.json').write_bytes(enc(report));(ROOT/'MODEL_REPORT.json').write_bytes(enc(report));print(json.dumps({'status':report['status'],'cases':len(cases),'first_traps':traps,'refusals':len(refusals),'proof':report['proof'],'elapsed_seconds':report['elapsed_seconds']},sort_keys=True))
