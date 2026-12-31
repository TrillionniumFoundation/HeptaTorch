#!/usr/bin/env python3
"""Check an isolated TypeMeta projection using the complete frozen HIA VM.

This is a source model. It neither compiles nor executes a HIA native image.
The 24-byte representation is private and does not claim C++ object ABI.
"""
import argparse,collections,gzip,hashlib,importlib.util,json,os,resource,signal,struct,time,traceback,zlib
from pathlib import Path
MASK=(1<<64)-1
VM_PIN={'bytes':27185,'sha256':'7af35bd187ba36ff09a26ea55b47257ce04c5b2f2502ecdd60a4d5efa15b4045'}
HIA_PIN={'bytes':6508,'sha256':'e685913706b77a6dc3c069968b36df6ecacff1628e6e2bb11bf85d0620512493'}
CPP_PROOF_PIN={'bytes':3781564,'sha256':'9408b88bb7d4df11f2fb7d277a6f22b05f7125a22ec5d266c9b20991341d3929'}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def filepin(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 return {'bytes':n,'sha256':h.hexdigest()}
def emit(p,j):
 b=(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();p.write_bytes(b);need(p.read_bytes()==b,'whole written output');return pin(b)
def source_exact(M,raw):
 f=M.parse(raw);header='hia-asm.v1 hepta.hia.program.v8 typemeta_default_projection_candidate_v1\n'
 need(raw.startswith(header) and header+''.join(x['text']for x in f.values())==raw,'whole source parsed without ignored bytes')
 need(set(f)=={'typemeta_default_project_set_v1','typemeta_default_project_to_scalar_v1','typemeta_default_project_store_word_v1','typemeta_default_project_set_state_v1'},'complete four-function closure')
 need(all(set(x['calls'])<=set(f)for x in f.values()),'all calls bound to complete local functions')
 need(all('buffer.load('not in x['text']for x in f.values()),'no old memory byte is ever read by source operations')
 return f
def sym(name,lo=0,hi=MASK):return ('var',name,lo,hi)
def con(v):return ('const',v,v,v)
def interval(x):
 need(isinstance(x,tuple)and len(x)==4,'symbolic scalar value')
 return x[2],x[3]
def cmp(op,x,y):
 a,b=interval(x);c,d=interval(y)
 if op=='lt':r=True if b<c else False if a>=d else None
 elif op=='ge':r=True if a>=d else False if b<c else None
 elif op=='eq':r=True if a==b==c==d else False if b<c or d<a else None
 else:raise AssertionError('unsupported complete symbolic predicate '+op)
 need(r is not None,'partition must decide every actual source branch');return r
def symbolic(f,name,args):
 fn=f[name];regs=[None]*fn['registers'];block=fn['start'];values=args;trace=[];steps=0
 while True:
  params,code=fn['blocks'][block];need(len(params)==len(values),'symbolic edge arity')
  for i,v in zip(params,values):regs[i]=v
  for inst in code:
   steps+=1;need(steps<100,'finite entire pure projection path')
   if inst[0]=='ret':return [regs[k]for k in inst[1]],trace
   if inst[0]=='jump':block=inst[1];values=[regs[k]for k in inst[2]];break
   if inst[0]=='branch':
    _,cond,yes,ya,no,na=inst;need(type(regs[cond])is bool,'resolved source branch')
    trace.append({'block':block,'branch':regs[cond],'instruction':inst})
    block=yes if regs[cond]else no;values=[regs[k]for k in(ya if regs[cond]else na)];break
   _,dest,typ,op,aa,meta=inst;a=[regs[k]for k in aa]
   if op=='const':v=con(meta['value'])
   elif op.startswith('compare.'):v=cmp(op[8:],a[0],a[1])
   elif op=='select':need(type(a[0])is bool,'resolved select');v=a[1]if a[0]else a[2]
   else:raise AssertionError('entire pure symbolic instruction outside exact grammar '+op)
   regs[dest]=v
def concrete(M,f,name,args):
 vm=M.VM(f)
 try:value=vm.run(name,args);trap=None
 except M.Trap as e:value=None;trap=e.data
 return {'return':value,'trap':trap,'events':vm.events,'calls':dict(vm.calls),'steps':vm.steps}
def canonical_complex(i):return 8 if i==5 else 10 if i==7 else 9
def expected_state(raw,index):
 b=bytearray(raw)
 if len(b)<24:return 3,bytes(b),[]
 if index>=65536:return 2,bytes(b),[]
 struct.pack_into('<Q',b,0,index)
 if index<48:struct.pack_into('<Q',b,8,index);struct.pack_into('<Q',b,16,canonical_complex(index))
 extent=24 if index<48 else 8
 events=[['store',i,raw[i],b[i]]for i in range(extent)]
 return (0 if index<48 else 1),bytes(b),events
def observe_state(M,f,raw,index):
 b=bytearray(raw);observed=concrete(M,f,'typemeta_default_project_set_state_v1',[b,index])
 return {'input':raw.hex(),'incoming':index,'output':bytes(b).hex(),'observed':observed}
def validate_state_row(row):
 raw=bytes.fromhex(row['input']);index=row['incoming'];observed=row['observed'];b=bytes.fromhex(row['output'])
 status,after,events=expected_state(raw,index)
 need(observed['trap']is None,'projection must not trap on admitted or preflight-refused buffer')
 need(observed['return']==status,'projection state status')
 need(bytes(b)==after,'every state and suffix byte')
 need(observed['events']==events,'every store address, old byte, new byte and source order')
 return row
def validate_state(M,f,raw,index):
 return validate_state_row(observe_state(M,f,raw,index))
def mutation(M,f,key,label,edits,probe,validate):
 before=f[key]['text'];after=before
 for old,new in edits:need(after.count(old)==1,'one complete mutation site');after=after.replace(old,new)
 parsed=M.parse(after);need(set(parsed)=={key},'one whole mutated function');changed=dict(f);changed[key]=parsed[key]
 observed=None;rejected=None
 try:observed=probe(changed);validate(observed)
 except (AssertionError,M.Trap)as e:rejected={'type':type(e).__name__,'message':str(e),'trap':getattr(e,'data',None)}
 need(rejected is not None,'semantic mutant survived '+label)
 return {'label':label,'function':key,'before':before,'after':after,'before_pin':pin(before.encode()),'after_pin':pin(after.encode()),'edits':[{'before':a,'after':b}for a,b in edits],'observed':observed,'rejection':rejected}
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 root=a.root;out=a.output;need(not out.exists(),'fresh full source-model output');need(os.statvfs(root).f_bavail*os.statvfs(root).f_frsize>=64*1024**2,'original diagnostic disk reserve')
 out.mkdir();start=time.monotonic();signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('120-second complete model limit')));signal.alarm(120)
 vm_path=root/'ORIGINAL_VM.py';raw=vm_path.read_bytes();need(pin(raw)==VM_PIN,'complete unchanged original parser and VM')
 spec=importlib.util.spec_from_file_location('exact_original_vm',vm_path);M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
 source=(root/'TYPEMETA_DEFAULT_PROJECTION.hepta').read_bytes();need(pin(source)==HIA_PIN,'whole new isolated HIA source');f=source_exact(M,source.decode())
 proof_path=root/'cpp-source-replay/PROOF.json';proof_raw=proof_path.read_bytes();need(pin(proof_raw)==CPP_PROOF_PIN,'whole real C++ source-branch proof');cpp=json.loads(proof_raw);del proof_raw
 vector=cpp['uint16_index_branches']['setter_vector'];need(len(vector)==65536,'all original source-model index branches')
 success=cpp['uint16_index_branches']['success_rows'];need(len(success)==48,'all old scalar successes')
 for row in success:need(row['globals']=={'default_dtype':{'kind':'TypeMeta','index':row['index']},'default_dtype_as_scalartype':row['index'],'default_complex_dtype':{'kind':'TypeMeta','index':canonical_complex(row['index'])}},'all original source-derived success tuples')
 boxes=[(0,4),(5,5),(6,6),(7,7),(8,47),(48,65535),(65536,MASK)];cursor=0;abstract=[]
 old=[sym('old_index'),sym('old_cache'),sym('old_complex')]
 for lo,hi in boxes:
  need(lo==cursor and lo<=hi,'ordered disjoint complete unsigned incoming intervals');cursor=hi+1;incoming=sym('incoming',lo,hi)
  result,trace=symbolic(f,'typemeta_default_project_set_v1',old+[incoming])
  expected=[con(0),incoming,incoming,con(canonical_complex(lo))]if hi<48 else[con(1),incoming,old[1],old[2]]if hi<65536 else[con(2),*old]
  need(result==expected,'full pure state symbolic relation')
  got,conv_trace=symbolic(f,'typemeta_default_project_to_scalar_v1',[incoming]);conversion=[con(0),incoming]if hi<48 else[con(1 if hi<65536 else 2),con(0)]
  need(got==conversion,'full conversion symbolic relation')
  abstract.append({'lo':str(lo),'hi':str(hi),'set_result':result,'set_trace':trace,'to_scalar_result':got,'to_scalar_trace':conv_trace,'input_points':str(hi-lo+1),'full_four_word_points':str((hi-lo+1)*(1<<192))})
 need(cursor==1<<64 and sum(int(x['full_four_word_points'])for x in abstract)==1<<256,'entire 256-bit pure projection domain')
 emit(out/'FULL_DOMAIN_PROJECTION_PROOF.json',{'boxes':abstract,'old_words_are_unconstrained_u64':True,'old_Cpp_values_are_a_subset_of_this_projection':True,'coverage':str(1<<256)})
 data=out/'COMPLETE_UINT16_MODEL.jsonl.gz';raw_digest=hashlib.sha256();raw_bytes=0;lines=0;total_steps=0
 with data.open('xb')as sink,gzip.GzipFile(filename='',mode='wb',fileobj=sink,mtime=0,compresslevel=6)as z:
  for index in range(65536):
   old_values=[MASK^index,(index*17)&MASK,(MASK-index)&MASK];before=struct.pack('<QQQ',*old_values)+bytes((k*19+index)%256 for k in range(24))
   pure=concrete(M,f,'typemeta_default_project_set_v1',old_values+[index]);expected=(0,index,index,canonical_complex(index))if index<48 else(1,index,old_values[1],old_values[2])
   need(pure['trap']is None and pure['return']==expected and not pure['events'],'complete uint16 pure state relation')
   conv=concrete(M,f,'typemeta_default_project_to_scalar_v1',[index]);need(conv['trap']is None and conv['return']==((0,index)if index<48 else(1,0)) and not conv['events'],'complete uint16 toScalar relation')
   need(str(expected[0])==vector[index],'every HIA outcome compared to full source proof')
   observed=validate_state(M,f,before,index);total_steps+=pure['steps']+conv['steps']+observed['observed']['steps']
   row={'index':index,'cpp_source_branch':vector[index],'pure':pure,'conversion':conv,'state':observed}
   line=(json.dumps(row,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode();raw_bytes+=len(line);need(raw_bytes<=256*1024**2,'entire raw model proof bound');raw_digest.update(line);z.write(line);lines+=1
   if index%4096==0:need(data.stat().st_size<=16*1024**2,'entire compressed proof bound')
 need(lines==65536 and data.stat().st_size<=16*1024**2,'whole matrix population and compressed extent')
 decoder=zlib.decompressobj(16+zlib.MAX_WBITS);rhash=hashlib.sha256();nread=0;line_count=0;pending=b''
 with data.open('rb')as stream:
  while chunk:=stream.read(65536):
   decoded=decoder.decompress(chunk);nread+=len(decoded);need(nread<=256*1024**2,'decoded proof limit');rhash.update(decoded);pending+=decoded
   while b'\n'in pending:
    line,pending=pending.split(b'\n',1);row=json.loads(line);need(row['index']==line_count,'every complete ordered proof row');line_count+=1
  last=decoder.flush();rhash.update(last);nread+=len(last);pending+=last
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and not pending,'complete gzip CRC and EOF')
 need(nread==raw_bytes and rhash.hexdigest()==raw_digest.hexdigest() and line_count==65536,'full decoded proof inverse')
 boundary=[]
 for length in list(range(24))+[24,25,48]:
  before=bytes((i*31+127)%256 for i in range(length))
  for index in [0,5,7,47,48,65535,65536,MASK]:boundary.append(validate_state(M,f,before,index))
 emit(out/'ALL_BUFFER_AND_INPUT_BOUNDARIES.json',{'rows':boundary,'rows_count':len(boundary),'all24_short_buffer_lengths':True,'all_suffix_bytes_and_all_events_checked':True})
 old_values=[123,456,789];mutants=[]
 def expect_pure(v):need(v['trap']is None and v['return']==(1,48,456,789),'failed pure setter must retain new index and old cache/complex')
 mutants.append(mutation(M,f,'typemeta_default_project_set_v1','wrong-failed-new-index',[('ret(tm_unsupported_source_stop,tm_unsupported_index,tm_unsupported_cache,tm_unsupported_complex)','ret(tm_unsupported_source_stop,tm_unsupported_cache,tm_unsupported_cache,tm_unsupported_complex)')],lambda g:concrete(M,g,'typemeta_default_project_set_v1',old_values+[48]),expect_pure))
 raw=bytes([255]*48)
 mutants.append(mutation(M,f,'typemeta_default_project_set_state_v1','wrong-index-store-offset',[('tm_assign_index_at:u64 = const() {"value":0}','tm_assign_index_at:u64 = const() {"value":8}')],lambda g:observe_state(M,g,raw,48),validate_state_row))
 mutants.append(mutation(M,f,'typemeta_default_project_set_state_v1','omit-initial-index-write',[('  tm_assign_index_written:u64 = call(tm_assign_s,tm_assign_index_at,tm_assign_incoming) {"function":"typemeta_default_project_store_word_v1"}\n','')],lambda g:observe_state(M,g,raw,48),validate_state_row))
 mutants.append(mutation(M,f,'typemeta_default_project_set_state_v1','half-wrong-complex',[('tm_commit_complex_half:u64 = const() {"value":8}','tm_commit_complex_half:u64 = const() {"value":9}')],lambda g:observe_state(M,g,raw,5),validate_state_row))
 mutants.append(mutation(M,f,'typemeta_default_project_set_state_v1','short-buffer-admitted',[('required:u64 = const() {"value":24}','required:u64 = const() {"value":23}')],lambda g:observe_state(M,g,bytes([255]*23),5),validate_state_row))
 mutants.append(mutation(M,f,'typemeta_default_project_store_word_v1','wrong-byte-loop-width',[('tm_byte_eight:u64 = const() {"value":8}','tm_byte_eight:u64 = const() {"value":7}')],lambda g:observe_state(M,g,raw,48),validate_state_row))
 emit(out/'COMPLETE_SOURCE_MUTANTS.json',{'mutants':mutants,'actual_rejected':len(mutants),'original_parser_VM_used':True})
 report={'schema':'heptatorch.typemeta-default-projection.original-VM-model.v1','status':'PASS_ISOLATED_SOURCE_MODEL','source':HIA_PIN,'original_VM':VM_PIN,'Cpp_source_proof':CPP_PROOF_PIN,'functions':4,'full_u64_pure_boxes':len(abstract),'full_pure_domain':str(1<<256),'all_uint16_indices':65536,'buffer_boundary_rows':len(boundary),'actual_semantic_mutants_rejected':len(mutants),'total_concrete_VM_steps':total_steps,'complete_model':{'compressed':filepin(data),'raw':{'bytes':raw_bytes,'sha256':raw_digest.hexdigest()},'rows':65536,'full_JSON_CRC_EOF_readback':True},'elapsed_seconds':time.monotonic()-start,'nice':os.getpriority(os.PRIO_PROCESS,0),'limits':{'CPU':resource.getrlimit(resource.RLIMIT_CPU),'AS':resource.getrlimit(resource.RLIMIT_AS),'inner_alarm_seconds':120},'native_HIA_executed':False,'actual_Cpp_executed':False,'Torch_executed':False,'aggregate_resource_admission':False,'production_registry_changed':False,'whole_Cpp_frontend_qualified':False,'private_representation_bytes':24,'Cpp_ABI_layout_claim':False,'private_status_values':{'0':'successful scalar default','1':'unsupported TypeMeta source branch','2':'outside uint16 projection','3':'short private state buffer'},'original48_success_semantics_preserved_in_candidate':True,'old_production_commands_unchanged':True}
 emit(out/'REPORT.json',report);print(json.dumps({'status':report['status'],'rows':65536,'mutants':len(mutants),'elapsed_seconds':report['elapsed_seconds']}),flush=True)
if __name__=='__main__':main()
