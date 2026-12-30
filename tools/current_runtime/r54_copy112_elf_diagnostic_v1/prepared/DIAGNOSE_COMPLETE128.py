#!/usr/bin/env python3
"""Read complete original/candidate64 ELF objects without executing native tools."""
import gc,gzip,hashlib,io,json,os,resource,signal,stat,struct,sys,tarfile,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
REQUEST_PIN={'bytes': 64137, 'sha256': '1e38603ecad7d3e66551ab67b5466965307e65605185d97e79df990f8b6459e9'}
def need(ok,why):
 if not ok:raise ValueError(why)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
watched={}
def read(row):
 p=Path(row['path']);before=p.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,'regular single-link complete input')
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),'rb')as f:
  a=os.fstat(f.fileno());raw=f.read(row['bytes']+1);z=os.fstat(f.fileno())
 stable=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 after=p.lstat()
 need(stable(before)==stable(a)==stable(z)==stable(after)and pin(raw)=={k:row[k]for k in('bytes','sha256')},'complete stable input '+str(p))
 need(str(p)not in watched or watched[str(p)]==row,'repeat whole input')
 watched[str(p)]=row;return raw
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,'whole create-only output');return dict(path=str(p),**pin(raw))
def restore_original_archive(row,dest):
 raw=read(row);need(not dest.exists(),'fresh whole original cold restoration');dest.mkdir()
 members={};rows={};modes={};total=0;archive_index=None
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:xz')as tar:
  for member in tar:
   name=member.name;p=Path(name)
   need(member.isfile()and not p.is_absolute()and p.parts and all(x not in('', '.', '..')for x in p.parts)
        and str(p)==name and name not in members,'unique regular safe complete original archive member')
   need(len(members)<512 and 0<=member.size<=33554432,'bounded whole cold archive member')
   total+=member.size;need(total<=134217728,'bounded whole cold archive bytes')
   with tar.extractfile(member)as f:data=f.read(member.size+1)
   need(len(data)==member.size,'complete original archive member bytes')
   need(member.mode in(0o500,0o600),'original complete archived mode')
   item=put(dest/name,data);os.chmod(dest/name,member.mode)
   need(stat.S_IMODE((dest/name).stat().st_mode)==member.mode and read(item)==data,'entire restored member and mode')
   members[name]=pin(data);rows[name]=item;modes[name]=member.mode
   if name=='ARCHIVE_INDEX.json':archive_index=json.loads(data)
   del data
 need(isinstance(archive_index,dict)and set(archive_index)=={'files'}
      and archive_index['files']=={name:p for name,p in members.items()if name!='ARCHIVE_INDEX.json'},'whole original archive index and exact population')
 need('native/build.json'in members and 'native/heptatorch'in members and 'native/link.request.bin'in members,'complete original cold native endpoints')
 need(set(rows)==set(str(p.relative_to(dest))for p in dest.rglob('*')if p.is_file()),'whole restored directory population')
 need(read(row)==raw,'original archive full reread unchanged')
 return dict(archive=row,root=str(dest),members=rows,original_modes=modes,archive_index=archive_index,
  total_bytes=total,member_count=len(members),all_archive_members_restored_and_read_back=True,original_archive_unchanged=True)
def object_detail(source,raw,I):
 need(raw[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<H',raw,16)[0]==1,'original ELF64 object')
 table=struct.unpack_from('<Q',raw,40)[0];width,count=struct.unpack_from('<HH',raw,58)
 need(width==64 and count==9 and table+width*count<=len(raw),'whole9 sections')
 sections=[struct.unpack_from('<IIQQQQIIQQ',raw,table+i*width)for i in range(count)]
 need(all(s[4]+s[5]<=len(raw)for s in sections),'whole section bounds')
 need(sections[1][1]==1 and sections[1][2]==6 and sections[1][8]==16,'original text')
 need(all(i==1 or not(s[2]&2)for i,s in enumerate(sections)),'no omitted allocated section')
 text=raw[sections[1][4]:sections[1][4]+sections[1][5]];symbols=[]
 s=sections[2];st=sections[3];strings=raw[st[4]:st[4]+st[5]]
 need(s[1]==2 and s[9]==24 and s[5]%24==0 and s[6]==3,'whole symtab')
 for at in range(s[4],s[4]+s[5],24):
  name,info,other,shndx,value,size=struct.unpack_from('<IBBHQQ',raw,at)
  need(name<len(strings)and b'\0'in strings[name:],'whole symbol name')
  symbols.append(dict(name=strings[name:strings.index(0,name)].decode(),info=info,other=other,section=shndx,value=value,size=size))
 relocs=[];r=sections[6]
 need(r[1]==4 and r[6]==2 and r[7]==1 and r[9]==24 and r[5]%24==0,'whole text RELA')
 for at in range(r[4],r[4]+r[5],24):
  offset,info,addend=struct.unpack_from('<QQq',raw,at);symbol=info>>32;kind=info&0xffffffff
  need(symbol<len(symbols)and kind in(1,2,4,10,11),'supported actual relocation')
  need(offset+(8 if kind==1 else 4)<=len(text),'whole relocation bounds')
  relocs.append(dict(offset=offset,symbol=symbol,type=kind,addend=addend))
 view=I.inspect(source,raw)
 for name,ordinal in view['exports'].items():
  symbol=symbols[view['records'][ordinal]['symbol']]
  need(symbol['name']==name and symbol['section']==1,'every exported function symbol')
 return dict(view=view,sections=[list(s)for s in sections],symbols=symbols,relocations=relocs,text=text)
def align(n,a):return(n+a-1)//a*a
def placement(objects,a):
 position=4096;bases=[]
 for obj in objects:
  position=align(position,a);bases.append(position);position+=len(obj['text'])
 return bases,align(position,4096),position
def relocated(objects,bases):
 exports={}
 for index,obj in enumerate(objects):
  for name,ordinal in obj['view']['exports'].items():
   symbol=obj['symbols'][obj['view']['records'][ordinal]['symbol']]
   need(name not in exports,'unique whole global symbol');exports[name]=4194304+bases[index]+symbol['value']
 result=[]
 for index,obj in enumerate(objects):
  data=bytearray(obj['text'])
  for r in obj['relocations']:
   symbol=obj['symbols'][r['symbol']]
   if symbol['section']==0:
    need(symbol['name']in exports,'every whole external resolves');target=exports[symbol['name']]
   elif symbol['section']==1:target=4194304+bases[index]+symbol['value']
   elif symbol['section']==65521:target=symbol['value']
   else:raise ValueError('unhandled actual relocation section')
   value=target+r['addend'];kind=r['type']
   if kind in(2,4):value-=4194304+bases[index]+r['offset']
   struct.pack_into({1:'<Q',2:'<i',4:'<i',10:'<I',11:'<i'}[kind],data,r['offset'],value)
  result.append(bytes(data))
 return result
def main():
 start=time.monotonic();cpu=time.process_time();request_raw=sys.stdin.buffer.read(1048577)
 need(pin(request_raw)==REQUEST_PIN,'entire exact fixed diagnosis request before output creation')
 q=json.loads(request_raw);out=Path(q['output'])
 need(not out.exists(),'fresh diagnostic output');out.mkdir()
 report=dict(schema='r54.copy112.autograd.complete128-object-readonly-link-diagnosis.v1',status='READING',
  compiler_executed=False,linker_executed=False,native_executed=False,
  native_qualified=False,original_SOURCE_qualified=False,full_pytorch_rewrite_complete=False)
 try:
  need(q['schema']=='r54.copy112.autograd.complete128-readonly-link-diagnosis.request.v1','explicit current read-only request schema')
  need(q['resource']==dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_bytes=536870912),'original frozen diagnostic limits')
  expected_keys={'schema','output','inspector','header_model','linker_source','actual_failed_job','resource','source_rows','object_rows','limits','original','candidate'}
  need(set(q)==expected_keys and q['actual_failed_job']=='1a2c8909203-49c7-27121','closed fixed current attempt request')
  indexes={}
  for role in('original','candidate'):
   item=q[role];root=Path(item['root']);indexes[role]=json.loads(read(item['source_index']))
   need(item['build']['path']==str(root/'build.json')and item['link_request']['path']==str(root/'link.request.bin'),'explicit existing actual cold endpoint paths')
   need(set(q['source_rows'][role])==set(q['object_rows'][role])and len(q['object_rows'][role])==64,'closed exact64 sources and objects per role')
   need({p.name for p in root.iterdir()if p.suffix=='.o'}=={name+'.o'for name in q['object_rows'][role]},'actual object directory membership exact64')
   need(indexes[role]['limits']==q['limits'],'all original14 source limits unchanged')
   for name,ob in q['object_rows'][role].items():
    need(ob['path']==str(root/(name+'.o')),'one exact physical object per selected role')
    actual=indexes[role]['source82']['tools/current_runtime/source/units/'+name+'.hepta']
    need(q['source_rows'][role][name]=={k:actual[k]for k in('bytes','sha256')},'whole current source row equals actual complete110 index')
  report['existing_cold_input_relation']=dict(original=q['original'],candidate=q['candidate'],object_rows=q['object_rows'],source_rows=q['source_rows'],archives_restored=False)
  model_raw=read(q['header_model']);source_raw=read(q['linker_source'])
  M=types.ModuleType('whole_original_header_source_model');exec(compile(model_raw,q['header_model']['path'],'exec'),M.__dict__)
  bodies={m[1].decode():m[0]for m in M.re.finditer(rb'^fn ([^\s(]+).*?^end\n',source_raw,M.re.M|M.re.S)}
  functions={name:M.parse(body)for name,body in bodies.items()};typed=M.validate(functions)
  need(len(bodies)==len(typed)==44,'complete current actual linker44 typed SSA/CFG functions')
  inspector=read(q['inspector']);need(pin(inspector)==dict(bytes=4962,sha256='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'),'whole unchanged original stack inspector')
  I=types.ModuleType('original_complete_stack_inspector');exec(compile(inspector,q['inspector']['path'],'exec'),I.__dict__)
  populations={};builds={};objects_by_role={}
  for role in('original','candidate'):
   item=q[role];build=json.loads(read(item['build']));builds[role]=build
   need(len(build['units'])==64 and len(build['processes'])==65 and build['objects_reused']is False,'both complete original64+1 attempts')
   need(all(p['exit_code']==0 and p['stdout_EOF']and p['stderr_EOF']and p['stderr_bytes']==0 for p in build['processes'][:64]),'all128 actual compiles clean')
   need(build['limits']==q['limits']and len(build['limits'])==14 and build['limits']['image_bytes']==16777216 and build['limits']['objects']==64,'all original14 image/object bounds')
   need(build['source_sha256']==indexes[role]['source82']['tools/current_runtime/source/runtime.hepta']['sha256'],'actual compiled aggregate matches complete source index')
   need({u['name']for u in build['units']}==set(q['object_rows'][role])and len(build['units'])==len(set(q['object_rows'][role])),'exact actual64 object population')
   root=Path(item['root']);objects=[];rows=[]
   for unit in build['units']:
    source_row=dict(path=str(root/(unit['name']+'.hepta')),**q['source_rows'][role][unit['name']])
    object_row=dict(path=str(root/(unit['name']+'.o')),bytes=unit['object_bytes'],sha256=unit['object_sha256'])
    need(object_row==q['object_rows'][role][unit['name']],'every complete object fixed to actual build row')
    source=read(source_row);raw=read(object_row);need(pin(source)['sha256']==unit['source_sha256'],'whole selected physical source')
    obj=object_detail(source,raw,I);objects.append(obj)
    rows.append(dict(name=unit['name'],source=source_row,object=object_row,text=pin(obj['text']),
      sections=obj['sections'],symbols=obj['symbols'],relocations=obj['relocations'],complete_original_inspection=obj['view']))
   stack=I.longest([o['view']for o in objects]);need({k:v for k,v in stack.items()if k!='per_function_path_bytes'}==build['stack'],'every original full machine stack graph recomputed')
   link=build['processes'][-1];need(link['name']=='link'and link['stdout_EOF']and link['stderr_EOF']and not link.get('timed_out',False),'complete original linker attempt')
   link_row=dict(path=str(root/'link.request.bin'),bytes=link['input_bytes'],sha256=link['input_sha256'])
   need(link_row==item['link_request'],'entire actual original link request fixed before read')
   request=read(link_row);need(request[:36]==b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step','whole unchanged link header')
   at=36
   for obj,unit in zip(objects,build['units']):
    size=struct.unpack_from('<Q',request,at)[0];at+=8
    need(size==unit['object_bytes']and hashlib.sha256(request[at:at+size]).hexdigest()==unit['object_sha256'],'every whole linker object payload')
    at+=size
   need(at==len(request),'exact whole link request EOF')
   populations[role]=dict(units=rows,whole_stack_graph=stack,text_bytes=sum(len(o['text'])for o in objects),
       object_bytes=sum(u['object_bytes']for u in build['units']),link_process=link,complete_link_request=link_row)
   objects_by_role[role]=objects
  old=builds['original'];new=builds['candidate']
  need(old['status']=='PASS_NATIVE_BUILD_ONLY'and old['native_bytes']==16773120
       and old['native_sha256']=='58adc45296b425a4895d26431acb0c192ba417ab30a70fa1cbb25a7ee3a1d9d4','fixed whole accepted original endpoint')
  need(old['compiler_sha256']==new['compiler_sha256']=='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'and old['linker_sha256']==new['linker_sha256']=='9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322','same actual native compiler/linker across both64 attempts')
  need(new['status']=='FAIL'and new['error']=='native tool refused: link'
       and new['processes'][-1]['exit_code']==2 and new['processes'][-1]['stdout_bytes']==new['processes'][-1]['stderr_bytes']==0,'fixed actual refused candidate link')
  native_row=dict(path=str(Path(q['original']['root'])/'heptatorch'),bytes=old['native_bytes'],sha256=old['native_sha256'])
  need(native_row==q['original']['native'],'exact fixed successful prior native row')
  native=read(native_row);need(native[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<H',native,16)[0]==2,'entire actual original ELF')
  need([u['name']for u in old['units']]==[u['name']for u in new['units']],'same original64 order')
  checkpoint=dict(schema='r54.copy112.autograd.complete128-object-size-checkpoint.v1',
    original_text_bytes=populations['original']['text_bytes'],candidate_text_bytes=populations['candidate']['text_bytes'],
    units={role:[dict(name=u['name'],source=u['source'],object=u['object'],text=u['text'])for u in p['units']]for role,p in populations.items()},
    complete_original_native=native_row,layout_reconstruction_passed=False,
    all128_objects_and_sources_fully_read=True,native_executed=False)
  report['size_checkpoint']=put(out/'OBJECT_SIZE_CHECKPOINT.json',enc(checkpoint))
  attempts=[];matches=[]
  for a in(1,8,16,32,64,256,4096):
   bases,length,end=placement(objects_by_role['original'],a);equal=False
   if length==len(native):
    image=bytearray(length);image[:4096]=native[:4096]
    texts=relocated(objects_by_role['original'],bases)
    for at,text in zip(bases,texts):image[at:at+len(text)]=text
    equal=bytes(image)==native
   attempts.append(dict(alignment=a,bytes=length,last_text_end=end,whole_original_image_equal=equal))
   if equal:matches.append((a,bases))
  need(len(matches)==1,'unique layout reproduces every original native byte and relocation')
  a,old_bases=matches[0];new_bases,new_length,new_end=placement(objects_by_role['candidate'],a)
  candidate_relocated=relocated(objects_by_role['candidate'],new_bases)
  candidate_relocated_pins=[pin(b)for b in candidate_relocated]
  del candidate_relocated
  def size_guard(last_text_end):
   work=bytearray(256);struct.pack_into('<Q',work,40,last_text_end);struct.pack_into('<Q',work,48,0)
   vm=M.VM(functions,cuts={('f0','b30')})
   try:result=vm.run('f0',[b'',bytearray(),work,4],entry='b26')
   except M.Cut as cut:
    need((cut.function,cut.block)==('f0','b30'),'only explicit original size-guard exit cut')
    need(cut.values[-1]==align(last_text_end,4096),'complete HIA guard derives same image length')
    return dict(admitted=True,entry='f0.b26',exit='f0.b30',steps=vm.steps,image_bytes=cut.values[-1],external_calls_cut=False)
   need(result==4294967294,'exact original HIA size refusal result')
   return dict(admitted=False,entry='f0.b26',result=result,steps=vm.steps,image_bytes=align(last_text_end,4096),external_calls_cut=False)
  original_guard=size_guard(placement(objects_by_role['original'],a)[2]);candidate_guard=size_guard(new_end)
  need(original_guard['admitted']is True and candidate_guard['admitted']==(new_length<=16777216),'actual current HIA size gate agrees with complete ELF layout')
  guard_proof=dict(current_linker_source=q['linker_source'],complete_model=q['header_model'],all44_typed_SSA_CFG=typed,
    original=original_guard,candidate=candidate_guard,scope='Original f0.b26 through size refusal or explicit b30 cut; ELF placement separately verified against every original native byte',
    object_scan_executed_in_source_VM=False,compiler_executed=False,linker_executed=False,native_executed=False)
  function_deltas=[];unit_deltas=[]
  for i,(oa,na)in enumerate(zip(populations['original']['units'],populations['candidate']['units'])):
   old_records={r['name']:r for r in oa['complete_original_inspection']['records']if not r['imported']}
   new_records={r['name']:r for r in na['complete_original_inspection']['records']if not r['imported']}
   for name in sorted(set(old_records)|set(new_records)):
    x,y=old_records.get(name),new_records.get(name)
    function_deltas.append(dict(unit=oa['name'],name=name,before=x,after=y,
       code_size_delta=(y['size']if y else 0)-(x['size']if x else 0),
       frame_delta=(y['decoded_frame']if y else 0)-(x['decoded_frame']if x else 0)))
   unit_deltas.append(dict(name=oa['name'],before_text=oa['text'],after_text=na['text'],
      text_size_delta=na['text']['bytes']-oa['text']['bytes'],
      old_native_offset=old_bases[i],projected_candidate_offset=new_bases[i]))
  for row in list(watched.values()):read(row)
  native_bytes=len(native)
  del native,image,texts,objects_by_role,objects,obj,raw,source,request
  gc.collect()
  complete=dict(populations=populations,all_function_deltas=function_deltas,all_unit_deltas=unit_deltas,
     full_original_native=native_row,full_layout_attempts=attempts,inputs=watched,complete_candidate_relocated_text=candidate_relocated_pins,current_linker_size_guard=guard_proof)
  decoded=(json.dumps(complete,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
  packed=gzip.compress(decoded,mtime=0);proof=put(out/'COMPLETE_OBJECT_LINK_DIAGNOSIS.json.gz',packed)
  need(gzip.decompress((out/'COMPLETE_OBJECT_LINK_DIAGNOSIS.json.gz').read_bytes())==decoded,'whole diagnostic compressed inverse')
  report.update(status='PASS_COMPLETE128_OBJECT_LINK_DIAGNOSIS_ONLY',proof=dict(compressed=proof,decoded=pin(decoded)),
    original_text_bytes=populations['original']['text_bytes'],candidate_text_bytes=populations['candidate']['text_bytes'],
    complete_text_delta=populations['candidate']['text_bytes']-populations['original']['text_bytes'],
    exact_original_native_bytes=native_bytes,verified_original_inter_object_alignment=a,
    projected_candidate_image_bytes=new_length,projected_candidate_last_text_end=new_end,
    projected_excess_over_original_image_bound=max(0,new_length-16777216),
    projection_is_not_an_executed_native_image=True,all128_complete_objects_and_sources_read=True,
    every_candidate_relocation_resolved=True,current_linker_size_guard=guard_proof,
    all_inputs_final_read_equal=True,whole_original_native_reconstructed_equal=True,
    unit_deltas=unit_deltas,changed_machine_functions=[x for x in function_deltas if x['code_size_delta']or x['frame_delta']],
    elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,
    maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  row=put(out/'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],report=row,proof=report['proof'],
      original_text_bytes=report['original_text_bytes'],candidate_text_bytes=report['candidate_text_bytes'],
      projected_candidate_image_bytes=new_length,projection_only=True),sort_keys=True),flush=True)
 except BaseException as exc:
  report.update(status='FAIL_COMPLETE128_OBJECT_LINK_DIAGNOSIS_ONLY',error=dict(type=type(exc).__name__,text=str(exc)),
    inputs=watched,elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu)
  put(out/'FAILURE_REPORT.json',enc(report));put(out/'FAILURE.txt',traceback.format_exc().encode());raise
if __name__=='__main__':main()
