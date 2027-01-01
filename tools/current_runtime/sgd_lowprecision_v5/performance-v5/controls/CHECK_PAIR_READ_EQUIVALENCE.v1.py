#!/usr/bin/env python3
"""Exact source relation and successful-read premises, plus unchanged-VM controls.
No native/Torch execution or whole Owner qualification is conferred.
"""
import argparse,copy,gzip,hashlib,importlib.util,itertools,json,os,re,resource,signal,time,traceback
from pathlib import Path
A='r56_sgd_rankn_cached_address_v4';L='typed_load';P='r57_sgd_lowp_read_pair_v6';S='r57_sgd_lowp_store_address_v6';C='r57_sgd_lowp_checked_load_v5';LOOP='r57_sgd_lowp_loop_v5'
READS=[]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,w):
 need(p.is_absolute()and p.is_file()and not p.is_symlink(),'regular absolute input');keys=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns');before={k:getattr(p.stat(),k)for k in keys};b=p.read_bytes();need((len(b),pin(b)['sha256'])==w and {k:getattr(p.stat(),k)for k in keys}==before,'whole stable fixed input '+str(p));READS.append(dict(path=str(p),content=pin(b),physical=before));return b
def defs(b,n):
 ms=list(re.finditer(rb'^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n',b,re.M));d={m[1].decode():m[0].decode()for m in ms};need(len(ms)==len(d)==n,'whole source population');return d
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in('old','new','vm','closure','case00','case03','output'):ap.add_argument('--'+k,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False);resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)));t,c=time.monotonic(),time.process_time();R=dict(status='FAIL',schema='heptatorch.lowp-pair-read-exact-source-and-VM-controls.v1',native_executed=False,Torch_executed=False,host_callee_cuts=False,whole_Owner_qualification=False,controls=[],mutants=[])
 def emit(n,b):
  p=a.output/n;p.write_bytes(b);need(p.read_bytes()==b,'whole output');return dict(path=n,**pin(b))
 try:
  ob=read(a.old,(15789215,'015469e59111b68db0315fe26f6502682addf93eafcec70f1f54f522bdbe1095'));nb=read(a.new,(15794403,'e64d22676ec9fe55c202d6e542b6695f10b90e69e231cf90d6f1c53a11d004f5'));vb=read(a.vm,(7092,'35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c'));old,new=defs(ob,4539),defs(nb,4541)
  need(set(new)-set(old)=={P,S}and[n for n in old if old[n]!=new[n]]==[LOOP],'only loop replacement and2 additions')
  nl='  element_packed_words:u64,element_left_address:u64,element_right_address:u64 = call(element_s,element_left,element_right,element_index,element_rank) {"function":"r57_sgd_lowp_read_pair_v6"}\n  element_pair_mask:u64 = const() {"value":65535}\n  element_pair_shift:u64 = const() {"value":16}\n  element_left_word:u64 = bit.and(element_packed_words,element_pair_mask)\n  element_right_word:u64 = int.shr.checked(element_packed_words,element_pair_shift)\n'
  ol='  element_left_word:u64 = call(element_s,element_left,element_index,element_rank) {"function":"r57_sgd_lowp_checked_load_v5"}\n  element_right_word:u64 = call(element_s,element_right,element_index,element_rank) {"function":"r57_sgd_lowp_checked_load_v5"}\n'
  na='  element_target_address:u64 = call(element_s,element_target,element_left,element_right,element_index,element_rank,element_left_address,element_right_address) {"function":"r57_sgd_lowp_store_address_v6"}\n';oa='  element_target_address:u64 = call(element_s,element_target,element_index,element_rank) {"function":"r56_sgd_rankn_cached_address_v4"}\n'
  body=new[LOOP]
  for x,y in((nl,ol),(na,oa)):need(body.count(x)==1,'unique source edit');body=body.replace(x,y)
  need(body==old[LOOP],'complete loop inverse, all store/call/branch order retained')
  nr=read(a.closure,(408348,'df8e54e3e08bf91fd65e4813d68b6d64ac73689fd7bcb4783312e8f51737bf82'))
  for n,row in json.loads(nr)['functions'].items():
   need(pin(row['source'].encode())==row['content'],'full source-owned provider')
   if n in old:need(old[n]==new[n]==row['source'],'numeric callee unchanged')
   else:need(row['unit']=='rng03','original external provider');old[n]=new[n]=row['source']
  sp=importlib.util.spec_from_file_location('original_vm',a.vm);V=importlib.util.module_from_spec(sp);sp.loader.exec_module(V)
  roots=[A,L,'r57_sgd_lowp_lane_v5','r57_sgd_lowp_element_v5'];seen=set();todo=roots[:];parsed={};closure={}
  while todo:
   n=todo.pop()
   if n in seen:continue
   seen.add(n);closure[n]=old[n];f=V.parse(old[n]);parsed[n]=f;todo.extend(o[4]['function']for b in f['blocks'].values()for o in b['code']if o[0]=='op'and o[2]=='call')
  p=copy.deepcopy(parsed);bad=p[A]['blocks'].pop('corrupt');need(bad['code']==[('op',[['status9','u64']],'const',[],{'value':9}),('op',[['rejected','u64']],'call',['fs','status9'],{'function':'terror'}),('ret',['rejected'])],'sole address error block')
  need([o for b in p['terror']['blocks'].values()for o in b['code']if o[0]=='ret']==[('ret',['v13'])]and p['terror']['blocks']['b3']['code']==[('op',[['v13','u64']],'const',[],{'value':0}),('ret',['v13'])],'terror always returns0')
  need(p[L]['blocks']['complex_word_width']['code']==[('op',[['cw_limit','u64']],'const',[],{'value':8}),('op',[['cw_ok','bool']],'compare.le',['cw2','cw_limit'],{}),('branch','cw_ok','b0',['cw0','cw1','cw2'],'complex_width_bad',['cw0'])],'width2 cannot reach error writer');p[L]['blocks'].pop('complex_word_width');p[L]['blocks'].pop('complex_width_bad')
  readonly=set();todo=roots[:]
  while todo:
   n=todo.pop()
   if n in readonly:continue
   readonly.add(n)
   for b in p[n]['blocks'].values():
    for o in b['code']:
     if o[0]=='op':
      need(o[2]not in('buffer.store','buffer.copy_range'),'complete nonzero read and intervening closure has no writes')
      if o[2]=='call':todo.append(o[4]['function'])
  need('terror'not in readonly and'putw'not in readonly,'all actual successful-read paths pure')
  R['source_relation']=emit('COMPLETE_SOURCE_RELATION.json',enc(dict(before_loop=old[LOOP],after_loop=new[LOOP],new_helpers={n:new[n]for n in(P,S)},complete_read_closure=closure,readonly_functions=sorted(readonly),successful_address_precondition='nonzero return excludes the sole terror block',typed_load_precondition='literal width2 and original complete2-byte u8 loop',lifetime='same element before its first write; no cross-store caching',first_trap='original first address/load is retained; a duplicate is removed only after the same complete read already succeeded on unchanged bytes; all zero resolutions keep the full fallback')))
  # Each term represents one arbitrary input bit. The identity covers all2^32
  # lowp word pairs; it is distinct from the finite actual buffer tests below.
  left=[{str(i)}if i<16 else set()for i in range(64)];right=[{'r'+str(i)}if i<16 else set()for i in range(64)];upper=[set()for _ in range(16)]+right[:48];packed=[x|y for x,y in zip(left,upper)];dl=[packed[i]if i<16 else set()for i in range(64)];dr=packed[16:]+[set()for _ in range(16)];need(dl==left and dr==right,'exact32bit packing inverse');R['bit_relation']=dict(domain_bits=32,left=[sorted(x)for x in dl],right=[sorted(x)for x in dr])
  fixtures=[]
  for root,want in((a.case00,(252377,'34f33c266c5577e1b9b257138ac1ad220554e20a361ecf47db06140e2b3bb55d')),(a.case03,(150363,'8390af3bf86019ebb8f16f82058099d4dc262e143c5b1059adb8c1738d98725f'))):
   rb=read(root/'REPORT.json',want);report=json.loads(rb);need(report['case']in(0,3),'fixed cases');r=next(x for x in report['files']if x['path']=='public92-gradient-assignment.trial-owner.after.gz');z=read(root/r['path'],(r['content']['bytes'],r['content']['sha256']));s=gzip.decompress(z);need(pin(s)==r['decoded'],'whole actual Owner inverse');fixtures.append((report,s));emit('case-'+str(report['case'])+'.original-owner.gz',z)
  def observe(d,s,nodes,index,rank,newer):
   state=bytearray(s);m=V.VM(d,maximum_steps=20000000);left,right,target=nodes;error=None;result=None
   try:
    if newer:packed,la,ra=m.run(P,[state,left,right,index,rank]);lw,rw=packed&65535,packed>>16;address=m.run(S,[state,target,left,right,index,rank,la,ra])
    else:lw=m.run(C,[state,left,index,rank]);rw=m.run(C,[state,right,index,rank]);address=m.run(A,[state,target,index,rank])
    result=[lw,rw,address]
   except Exception as e:error=dict(type=type(e).__name__,message=str(e))
   return dict(result=result,error=error,owner=pin(bytes(state)),stores=m.stores,steps=m.steps,calls=dict(m.calls))
  for report,s in fixtures:
   for nodes in itertools.product(report['fixture']['nodes'],repeat=3):
    for index in(0,1,2):
     x=observe(old,s,nodes,index,report['spec']['rank'],False);y=observe(new,s,nodes,index,report['spec']['rank'],True)
     for key in('result','error','owner','stores'):need(x[key]==y[key],'original full VM '+key)
     R['controls'].append(dict(case=report['case'],nodes=nodes,index=index,rank=report['spec']['rank'],before=x,after=y))
  need(len(R['controls'])==162,'complete2x3x3x3x3 population')
  R['truncated_buffer_controls']=[]
  for report,s in fixtures:
   nodes=report['fixture']['nodes']
   for cut in(0,8,139264,len(s)-1):
    x=observe(old,s[:cut],nodes,0,report['spec']['rank'],False);y=observe(new,s[:cut],nodes,0,report['spec']['rank'],True)
    for key in('result','error','owner','stores'):need(x[key]==y[key],'original full VM truncated-buffer '+key)
    R['truncated_buffer_controls'].append(dict(case=report['case'],cut=cut,before=x,after=y))
  for n,x,y in[(P,'{"value":16}','{"value":15}'),(P,'ret(same_packed,same_left_address,same_left_address)','ret(same_left_word,same_left_address,same_left_address)'),(S,'ret(known_address)','known_mutant_zero:u64 = const() {"value":0}\n  ret(known_mutant_zero)')]:
   need(x in new[n],'real mutation location');d=dict(new);d[n]=d[n].replace(x,y,1);found=None
   for report,s in fixtures:
    for nodes in itertools.product(report['fixture']['nodes'],repeat=3):
     wanted=observe(old,s,nodes,0,report['spec']['rank'],False);got=observe(d,s,nodes,0,report['spec']['rank'],True)
     if any(wanted[k]!=got[k]for k in('result','error','owner','stores')):found=dict(case=report['case'],nodes=nodes,wanted=wanted,got=got);break
    if found:break
   need(found is not None,'actual changed helper refused');R['mutants'].append(dict(function=n,before=x,after=y,counterexample=found))
  before=list(READS)
  for row in before:
   read(Path(row['path']),(row['content']['bytes'],row['content']['sha256']));need(READS[-1]==row,'all final input bytes and physical identities')
  R['input_bindings_before']=before;R['input_bindings_after']=READS[len(before):];R['status']='PASS_EXACT_SOURCE_PREMISES_AND162_ORIGINAL_VM_CONTROLS_ONLY'
 except BaseException as e:R['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  R.update(CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t,limits=dict(CPU=90,wall=120,outer=150,AS=2147483648,VM_steps_per_instance=20000000,nice=19))
  if R['status'].startswith('PASS')and(R['CPU_seconds']>90 or R['wall_seconds']>120):R['status']='FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND'
  emit('REPORT.json',enc(R));print(json.dumps(dict(status=R['status'],CPU=R['CPU_seconds'],wall=R['wall_seconds'],controls=len(R['controls']),failure=R.get('failure'))),flush=True)
 return 0 if R['status'].startswith('PASS')else 1
if __name__=='__main__':raise SystemExit(main())
