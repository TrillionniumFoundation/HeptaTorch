#!/usr/bin/env python3
"""Read only: entire fixed fb49 machine-code density census, with original decoder."""
import argparse,ast,base64,collections,gzip,hashlib,json,os,resource,signal,stat,struct,sys,time,types,zlib
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
N=B/'source/adam-lowp-rankn-fb49ad9f-native65-machine64-v1'
C=N/'nativefb49ad9f-lowp-adam-rankn-local-v1/cold'
P=B/'owner/adam-lowprecision-rankn-v1/actual-source-planner-v1/result/package'
FROZEN={
 'ORIGINAL_ABI3_DECODER.txt':(10326,'12fbfd3747ddfd62ddec44ed24986e9db85ae8956f4456f4dc8ccbf3918b7492'),
 'ORIGINAL_COMPLETE_BUILDER.py':(18797,'e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c'),
 'MOV32_AUTHORING.txt':(100542,'c390b9fd2d574678e092ad574ca6944e7d46ea99afb76e3792af0b9bcf6ceef3')}
FIXED={
 'native':(228963,'8bcaf0a8f5f833b0996d841a4a495b5f64a718df54c383fb9799b2c4172e637f'),
 'build':(110171,'75d1073f80ddce11869cbe52dd297862d84a8f72c6a07ffaf7dfa9356d0317cc'),
 'machine':(193493,'95a6af39c1ed9e39b362033a4094112ea939ed277ebbdcd097b27a40e1afe116'),
 'profile':(33807,'b091ce37e32e48298bd6f0b3e92cdfaf766dfd2328bbe8d191d12951eb33bfa0'),
 'runtime':(16095469,'fb49ad9f63ffeb5a35e047e003044fc8d0c695bca2dee4d1e5910cda1c4d4e80'),
 'image':(16654336,'992e129465962384731726e0115fcdc585540f5a457e0f79ba4c7368717e77fb'),
 'proof_zlib':(422231,'27c6629fa768a0d670c4c953bfe2cfff2ccb8f7d46edb1909fe3fee083206b5d'),
 'proof_raw':(4173616,'eb10dd91625e92cc784433609a484363dc2b77ef4b64336f93073592c53ef511'),
 'compiler':(716800,'fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d')}
COUNTS={'functions':4627,'blocks':44985,'instructions':212917,'units_planned':64}
FIELDS=('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def short(p):return {k:p[k] for k in ('bytes','sha256')}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def signature_json(sig):
 need(type(sig)is tuple and len(sig)==3 and all(type(group)is tuple and all(type(v)is bytes for v in group) for group in sig),'exact original signature types')
 value=[[v.decode('ascii') for v in group] for group in sig]
 need(tuple(tuple(v.encode('ascii') for v in group) for group in value)==sig,'whole reversible ASCII ABI signature')
 return value
def pairs(xs):
 d={}
 for k,v in xs:need(k not in d,'duplicate JSON');d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def read(p,want=None):
 p=Path(p);need(p.is_absolute() and not any(q.is_symlink() for q in (p,*p.parents)),'absolute ordinary input')
 with p.open('rb') as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),'regular input');b=f.read();z=os.fstat(f.fileno())
 ff=lambda s:[getattr(s,k) for k in FIELDS]
 need(ff(a)==ff(z)==ff(p.lstat()) and len(b)==a.st_size,'whole stable entity')
 row={'path':str(p),'nine_fields':ff(a),**pin(b)}
 if want is not None:need((row['bytes'],row['sha256'])==tuple(want),'whole fixed input '+str(p))
 need(str(p) not in WATCH or WATCH[str(p)]==row,'same input entity')
 WATCH[str(p)]=row
 return b
def write(p,b):
 with p.open('xb') as f:need(f.write(b)==len(b),'complete create-only write')
 need(p.read_bytes()==b,'whole output readback')
 return pin(b)
def selected(raw,names,extra):
 tree=ast.parse(raw);found=[]
 for name in names:
  ns=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name];need(len(ns)==1,'one entire function '+name);found.append(ns[0])
 env=dict(extra);exec(compile(ast.Module(body=found,type_ignores=[]),'fixed complete functions','exec'),env);return env
def no_execution(event,args):
 if event in ('subprocess.Popen','os.system','os.fork','os.forkpty') or event.startswith(('os.exec','os.spawn','socket.connect')):raise RuntimeError('read-only density census')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();out=a.output
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated assertion-enabled Python')
 need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60) and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912) and os.getpriority(os.PRIO_PROCESS,0)==19,'actual independent60CPU90wall512MiB nice19')
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(90);out.mkdir(parents=True,exist_ok=False);census_started_monotonic=time.monotonic();cpu=time.process_time()
 read(Path(__file__))
 raw={n:read(Path(__file__).parent/'frozen'/n,w) for n,w in FROZEN.items()}
 decoder=selected(raw['ORIGINAL_ABI3_DECODER.txt'],('stack_modrm_size','stack_instruction'),{'readbuf':bytes,'u64':int,'byte':lambda b,i:b[i]})
 module=types.ModuleType('density_original_builder');module.__file__=str(Path(__file__).parent/'frozen/ORIGINAL_COMPLETE_BUILDER.py');exec(compile(raw['ORIGINAL_COMPLETE_BUILDER.py'],module.__file__,'exec'),module.__dict__)
 sys.addaudithook(no_execution)
 native=parse(read(N/'nativefb49ad9f-lowp-adam-rankn-local-v1/REPORT.json',FIXED['native']));build=parse(read(C/'build.json',FIXED['build']))
 mr=parse(read(N/'machine-v1/controls/result/REPORT.json',FIXED['machine']));profile=parse(read(P/'PROFILE.json',FIXED['profile']))
 need(native['status']=='PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY' and native['whole_inputs_after_equal'] is True and native['exit_code']==0 and native['stdout_EOF'] is True and native['stderr_EOF'] is True,'fixed completed native')
 need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['objects_reused'] is False and build['all_inputs_unchanged'] is True and len(build['units'])==64 and len(build['processes'])==65,'fixed complete actual65')
 need(mr['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY' and mr['all_inputs_unchanged'] is True and mr['imported_call_occurrences']==27230,'fixed complete machine')
 need(all(build[k]==v for k,v in COUNTS.items()) and profile['source_counts']==COUNTS and native['original14_limits']==mr['original_limits']==profile['original14_limits']==module.LIMITS,'unchanged source population and all14 caps')
 need(native['products']['actual_tool_processes']==build['processes'],'all65 actual terminal identity')
 read(C/'toolchain/stack-module-compiler',FIXED['compiler'])
 runtime=read(C/'runtime.hepta',FIXED['runtime']);need(runtime==read(P/'source82/tools/current_runtime/source/runtime.hepta',FIXED['runtime']),'same whole aggregate')
 aggregate=module.parse_source(runtime);need(all(aggregate[k]==COUNTS[k] for k in ('functions','blocks','instructions')),'whole original aggregate parser')
 image=read(C/'heptatorch',FIXED['image'])
 packed=read(N/'machine-v1/controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib',FIXED['proof_zlib'])
 zd=zlib.decompressobj();decoded=zd.decompress(packed,FIXED['proof_raw'][0]+1);need(zd.eof and not zd.unused_data and not zd.unconsumed_tail and (len(decoded),hashlib.sha256(decoded).hexdigest())==FIXED['proof_raw'],'whole original proof')
 proof=parse(decoded);need(len(proof['units'])==64 and proof['original_processes']==build['processes'],'whole64 original proof/process link');del decoded,packed
 author=raw['MOV32_AUTHORING.txt'].decode();tree=ast.parse(author);functions={n.name:ast.get_source_segment(author,n)+'\n' for n in tree.body if isinstance(n,ast.FunctionDef)}
 need(len(functions)==128,'entire fixed authoring population')
 names=('mem','load_var','store_var','emit','emit4','emit_bytes');selected_source={n:functions[n] for n in names}
 source_calls=[]
 for n in tree.body:
  if isinstance(n,ast.FunctionDef):
   for c in ast.walk(n):
    if isinstance(c,ast.Call) and isinstance(c.func,ast.Name) and c.func.id=='mem':source_calls.append({'function':n.name,'line':c.lineno,'complete_call':ast.get_source_segment(author,c)})
 source_record={'authoring':pin(raw['MOV32_AUTHORING.txt']),'entire_selected_functions':selected_source,'all_mem_call_sites':source_calls,'authoring_functions':128,'new_compiler_created':False}
 source_pin=write(out/'COMPLETE_EMITTER_SOURCE_CONTEXT.json',enc(source_record))
 gz_path=out/'COMPLETE_ALL64_DENSITY.jsonl.gz';file=gz_path.open('xb');gz=gzip.GzipFile(fileobj=file,mode='wb',compresslevel=6,mtime=0);proof_sha=hashlib.sha256();proof_bytes=0;proof_lines=0
 def record(x):
  nonlocal proof_bytes,proof_lines
  line=(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode();gz.write(line);proof_sha.update(line);proof_bytes+=len(line);proof_lines+=1
 record({'kind':'fixed-authority','scope':'read-only original instruction-boundary and density census; no new code qualification','source':dict(zip(('bytes','sha256'),FIXED['runtime'])),'image':dict(zip(('bytes','sha256'),FIXED['image'])),'decoder':pin(raw['ORIGINAL_ABI3_DECODER.txt']),'builder':pin(raw['ORIGINAL_COMPLETE_BUILDER.py']),'whole_machine_report':dict(zip(('bytes','sha256'),FIXED['machine']))})
 all_functions=[];units=[];duplicate_source=collections.defaultdict(list);duplicate_leaf_machine=collections.defaultdict(list);site_total=0;instruction_total=0;function_bytes=0;text_bytes=0;helper_bytes=0;global_core={};all_source_counts=collections.Counter();all_export_names=set()
 for expected,u,proc in zip(proof['units'],build['units'],build['processes'][:64]):
  name=u['name'];need(name==expected['name']==proc['name'],'whole ordered64')
  source=read(C/(name+'.hepta'),(proc['input_bytes'],proc['input_sha256']));need(source==read(Path(expected['original_source']['path']),(expected['original_source']['bytes'],expected['original_source']['sha256'])),'whole exact physical compiled source')
  parsed=module.parse_source(source,unit=True);need({k:parsed[k] for k in ('functions','blocks','instructions')}==expected['counts'],'complete actual unit source counts')
  if name in module.SUPPORT:need(hashlib.sha256(source).hexdigest()==module.SUPPORT[name],'unchanged fixed support unit')
  else:
   need(set(parsed['exports'])==set(parsed['definitions']),'all core ABI exports')
   for fn,body in parsed['definitions'].items():need(fn not in global_core and aggregate['definitions'].get(fn)==body,'whole unchanged aggregate body');global_core[fn]=name
  all_export_names.update(parsed['exports'])
  obj=read(C/(name+'.o'),(u['object_bytes'],u['object_sha256']));need((len(obj),hashlib.sha256(obj).hexdigest())==(proc['stdout_bytes'],proc['stdout_sha256']),'whole65 output to object')
  need(proc['exit_code']==0 and proc['started'] is True and proc['stdout_EOF'] is True and proc['stderr_EOF'] is True and proc['elapsed_seconds']<=120 and not proc.get('timed_out',False),'original tool terminal')
  need(not read(C/(name+'.stderr'),(proc['stderr_bytes'],proc['stderr_sha256'])),'whole zero original stderr')
  h=struct.unpack_from('<16sHHIQQQIHHHHHH',obj);need(h[0]==b'\x7fELF\x02\x01\x01'+bytes(9) and h[1:6]==(1,62,1,0,0) and h[7:]==(0,64,0,0,64,9,4),'whole fixed ELF envelope')
  sh=[struct.unpack_from('<IIQQQQIIQQ',obj,h[6]+64*i) for i in range(9)];need(h[6]+9*64==len(obj),'exact object EOF')
  ts,ss=sh[1],sh[8];need(ts[0:4]==(1,1,6,0) and ts[4]==64 and ts[8:]==(16,0),'actual full text section')
  text=obj[ts[4]:ts[4]+ts[5]];view=expected['decoded'];need(view['text_at']==ts[4] and view['text_sha256']==hashlib.sha256(text).hexdigest() and view['object_sha256']==hashlib.sha256(obj).hexdigest() and view['source_sha256']==hashlib.sha256(source).hexdigest(),'whole source/object/proof text link')
  need(view['stack_at']==ss[4] and view['stack_bytes']==ss[5] and list(parsed['signatures'])==[r['name'] for r in view['records']],'all declaration/stack names')
  total_sites=0;total_instructions=0;end=0;local_functions=0;fn_summaries=[]
  for r in view['records']:
   i=r['ordinal'];st=struct.unpack_from('<8Q',obj,ss[4]+64+i*64);need(st[0:6]==(i,r['offset'],r['size'],r['decoded_frame'],r['symbol'],int(r['imported'])) and st[-1]==0,'all exact binary stack records')
   if r['imported']:continue
   fn=r['name'];need(r['offset']==end and r['size']>0,'contiguous complete function extent');start=end;end+=r['size'];need(end<=len(text),'whole function text bound')
   body=parsed['definitions'][fn];fnraw=text[start:end];sizes=bytearray();sites=[];branches=[];boundaries=set();pos=start;calls=0
   while pos<end:
    code=decoder['stack_instruction'](text,pos,end);size,kind=code&255,code>>8;need(0<size<=15 and 0<=kind<16 and pos+size<=end,'every original instruction boundary')
    sizes.append((kind<<4)|size);boundaries.add(pos);rawinst=text[pos:pos+size]
    if kind==1:calls+=1
    if kind in (2,3):
     width=1 if kind==3 else 4;branches.append(pos+size+int.from_bytes(rawinst[-width:],'little',signed=True))
    if size==7 and rawinst[0]==0x48 and rawinst[1] in (0x89,0x8b) and rawinst[2]&0xc7==0x85:
     disp=int.from_bytes(rawinst[3:7],'little',signed=True)
     need(-r['decoded_frame']<=disp<0 and disp+8<=0,'entire original frame address')
     if -128<=disp<=127:sites.append({'offset':pos-start,'raw_hex':rawinst.hex(),'register':(rawinst[2]>>3)&7,'opcode':rawinst[1],'signed_displacement':disp,'potential_bytes_saved':3})
    pos+=size
   need(pos==end and sum(x&15 for x in sizes)==len(fnraw),'complete instruction partition EOF')
   need(all(start<=target<end and target in boundaries for target in branches),'all branch instruction boundaries')
   fp=pin(fnraw);sp=pin(body);summary={'unit':name,'name':fn,'ordinal':i,'offset':start,'bytes':len(fnraw),'machine_sha256':fp['sha256'],'source_sha256':sp['sha256'],'source_bytes':sp['bytes'],'frame_bytes':r['decoded_frame'],'decoded_instructions':len(sizes),'calls':calls,'candidate_disp8_sites':len(sites),'potential_disp8_bytes_saved':3*len(sites),'exported':fn in parsed['exports'],'signature':signature_json(parsed['signatures'][fn])}
   record({'kind':'complete-function-census','summary':summary,'whole_source_body_pin':sp,'whole_machine_body_pin':fp,'complete_instruction_partition':{'format':'u8 high4 kind low4 length; concatenated lengths cover whole function exactly','base64':base64.b64encode(sizes).decode(),**pin(bytes(sizes))},'all_candidate_sites':sites})
   duplicate_source[(fn,sp['sha256'])].append(summary)
   if calls==0:duplicate_leaf_machine[(fp['sha256'],json.dumps(signature_json(parsed['signatures'][fn]),sort_keys=True))].append(summary)
   all_functions.append(summary);fn_summaries.append(summary);local_functions+=1;total_sites+=len(sites);total_instructions+=len(sizes)
  tail=text[end:];need(len(tail) in (0,196,298),'original exact helper extent')
  urow={'name':name,'object':pin(obj),'source':pin(source),'text_bytes':len(text),'function_bytes':end,'fixed_helper_bytes':len(tail),'fixed_helper_sha256':hashlib.sha256(tail).hexdigest(),'local_functions':local_functions,'declarations':len(view['records']),'decoded_instructions':total_instructions,'candidate_disp8_sites':total_sites,'potential_disp8_bytes_saved':total_sites*3}
  record({'kind':'complete-unit-census','unit':urow,'helper_bytes_hex':tail.hex()});units.append(urow)
  site_total+=total_sites;instruction_total+=total_instructions;function_bytes+=end;text_bytes+=len(text);helper_bytes+=len(tail)
  print(json.dumps({'unit':name,'completed':len(units),'text_bytes':len(text),'candidate_sites':total_sites}),flush=True)
 need(len(units)==64 and len(all_functions)==4657 and set(global_core)==set(aggregate['definitions']) and len(global_core)==4627,'entire64 actual core and30 fixed support functions')
 duplicates=[{'name':k[0],'complete_source_sha256':k[1],'instances':v,'naive_duplicate_bytes':sum(x['bytes'] for x in v)-max(x['bytes'] for x in v)} for k,v in duplicate_source.items() if len(v)>1]
 leaf_duplicates=[{'machine_sha256':k[0],'same_typed_signature':json.loads(k[1]),'instances':v,'naive_duplicate_bytes':sum(x['bytes'] for x in v)-max(x['bytes'] for x in v)} for k,v in duplicate_leaf_machine.items() if len(v)>1]
 record({'kind':'complete-duplicate-census','whole_source_duplicates':duplicates,'identical_leaf_machine_and_ABI_groups':leaf_duplicates,'merging_not_proven_or_executed':True})
 gz.close();file.close();rawgz=gz_path.read_bytes();di=zlib.decompressobj(31);proofraw=di.decompress(rawgz,proof_bytes+1);need(di.eof and not di.unused_data and not di.unconsumed_tail and len(proofraw)==proof_bytes and hashlib.sha256(proofraw).hexdigest()==proof_sha.hexdigest() and proofraw.count(b'\n')==proof_lines,'complete density proof gzip CRC/EOF and decoded identity');del proofraw
 for row in list(WATCH.values()):read(Path(row['path']),(row['bytes'],row['sha256']))
 report={'schema':'heptatorch.fb49.original-machine-density-census.v1','status':'PASS_COMPLETE_ACTUAL64_MACHINE_DENSITY_CENSUS_ONLY','source':dict(zip(('bytes','sha256'),FIXED['runtime'])),'image':dict(zip(('bytes','sha256'),FIXED['image'])),'source_counts':COUNTS,'actual_local_function_instances':len(all_functions),'actual_core_functions':4627,'fixed_support_functions':30,'whole_object_count':64,'all_actual_instructions_decoded':instruction_total,'whole_text_bytes':text_bytes,'whole_function_bytes':function_bytes,'whole_helper_bytes':helper_bytes,'actual_image_headroom_bytes':122880,'candidate_disp8_sites':site_total,'potential_unrounded_text_bytes_saved':site_total*3,'new_compiler_executed':False,'new_objects_or_image_created':False,'potential_savings_are_not_new_image_measurement':True,'all_unit_rows':units,'largest_machine_functions':sorted(all_functions,key=lambda x:(-x['bytes'],x['unit'],x['name']))[:80],'whole_source_duplicate_groups':duplicates,'identical_leaf_machine_and_ABI_groups':leaf_duplicates,'complete_proof':pin(rawgz),'decoded_proof':{'bytes':proof_bytes,'sha256':proof_sha.hexdigest(),'lines':proof_lines},'complete_emitter_source_context':source_pin,'all_input_entities_unchanged':True,'watched_inputs':list(WATCH.values()),'limits':{'CPU_seconds':60,'wall_seconds':90,'AS_bytes':536870912,'nice':19},'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-census_started_monotonic,'original14_caps':module.LIMITS,'aggregate_cgroup_qualification':False,'full_SOURCE_admission':None,'runtime_qualified':False,'compiler_qualified':False,'full_pytorch_rewrite_complete':False}
 need(report['CPU_seconds']<=60 and report['wall_seconds']<=90,'actual census resources')
 rp=write(out/'REPORT.json',enc(report));signal.alarm(0)
 print(json.dumps({'status':report['status'],'report':rp,'instructions':instruction_total,'candidate_sites':site_total,'potential_unrounded_text_bytes_saved':site_total*3,'text_bytes':text_bytes,'CPU_seconds':report['CPU_seconds'],'wall_seconds':report['wall_seconds']},sort_keys=True),flush=True)
if __name__=='__main__':main()
