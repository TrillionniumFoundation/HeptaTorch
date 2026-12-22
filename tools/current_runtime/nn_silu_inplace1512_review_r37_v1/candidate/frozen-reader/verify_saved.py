"""Verify the complete SiLU inplace record, four frozen observers, and prior wire regressions.
No native program, compiler, Torch process, or network operation is launched.
"""
import argparse,contextlib,hashlib,io,json,os,pathlib,re,stat,struct,sys,tarfile,time
EXPECTED_CONFIG_SHA256="6fdc5e92817bdfa410640de404c56b478dd0ebe1d563ebba7fc494c4028b0109"
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
F=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),str(p);return {k:str(getattr(s,k))for k in F}
def fpin(p):
 h=hashlib.sha256();size=0
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);size+=len(b)
 return {'bytes':size,'sha256':h.hexdigest()}
def save(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode)
def audit(event,args):
 if event in('subprocess.Popen','os.system','os.fork','os.forkpty','pty.spawn','socket.__new__','ctypes.dlopen')or event.startswith(('os.exec','os.posix_spawn')):raise AssertionError('saved verification forbids '+event)
 if event=='import'and args and str(args[0]).split('.')[0]=='torch':raise AssertionError('saved verification forbids Torch import')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',required=True,type=pathlib.Path);p.add_argument('--main-archive',type=pathlib.Path);p.add_argument('--origin-archive',type=pathlib.Path);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 own=pathlib.Path(__file__).resolve().parent;cfgraw=(own/'config.json').read_bytes();assert hashlib.sha256(cfgraw).hexdigest()==EXPECTED_CONFIG_SHA256;cfg=json.loads(cfgraw)
 out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);sys.addaudithook(audit);start=time.monotonic()
 restored={};original_rows={};archive_inputs=[];archive_reports=[];fresh={};historical_failures=[]
 for arc in cfg['archives']:
  path=(a.main_archive if arc['name']=='main' else a.origin_archive)or pathlib.Path(arc['path'])
  before=physical(path);assert fpin(path)==arc['pin'];assert physical(path)==before;archive_inputs.append({'path':str(path),'physical':before,**arc['pin']})
  checks={};manifest=None;selected={}
  with tarfile.open(path,'r|gz')as tf:
   for member in tf:
    assert member.isfile()and member.name not in checks
    name=pathlib.PurePosixPath(member.name);assert not name.is_absolute()and '..'not in name.parts and str(name)==member.name
    raw=tf.extractfile(member).read();checks[member.name]={**pin(raw),'mode':member.mode}
    if member.name.endswith('/report.json')and len(raw)<1048576:
     try:prior=json.loads(raw)
     except (ValueError,UnicodeDecodeError):prior={}
     if isinstance(prior,dict)and isinstance(prior.get('failed_ids'),list)and prior['failed_ids']and isinstance(prior.get('cases'),int)and isinstance(prior.get('passed'),int):
      assert prior['cases']-prior['passed']==len(prior['failed_ids'])
      historical_failures.append({'archive':arc['name'],'path':member.name,'cases':prior['cases'],'passed':prior['passed'],'failed':len(prior['failed_ids']),'full_original_report':pin(raw)})
    if member.name=='manifest.json':
     assert pin(raw)==arc['manifest'];manifest=json.loads(raw);continue
    assert member.name.startswith('records/');rel=member.name[len('records/'):]
    take=arc['name']=='origins'or any(rel==pre or rel.startswith(pre+'/')for pre in cfg['restore_main_prefixes'])
    if take:
     dest=out/'records'/arc['name']/rel;save(dest,raw,member.mode);selected[rel]=dest
  assert manifest is not None
  rows=manifest['files'];expected={'records/'+row['path']:row for row in rows}
  assert len(expected)==len(rows)and set(checks)==set(expected)|{'manifest.json'}
  assert checks['manifest.json']['mode']==0o600
  for name,row in expected.items():
   assert checks[name]=={k:row[k]for k in('bytes','sha256','mode')},name
   if row['source']in original_rows:assert original_rows[row['source']]==row
   original_rows[row['source']]=row
   if row['path']in selected:
    q=selected[row['path']];restored[row['source']]=q;fresh[str(q)]={'physical':physical(q),'bytes':row['bytes'],'sha256':row['sha256']}
  archive_reports.append({'name':arc['name'],'files':len(rows),'members':len(checks),'original_bytes':sum(x['bytes']for x in rows),'restored_files':len(selected),'all_member_bytes_modes_verified':True,'archive':arc['pin'],'manifest':arc['manifest']})
 def loc(source):
  assert source in restored,source
  return restored[source]
 def rd(source):return loc(source).read_bytes()
 def js(source):return json.loads(rd(source))
 def invoke(source,args,logname):
  path=loc(source);raw=path.read_bytes();old_argv=sys.argv[:];old_path=sys.path[:]
  for name in list(sys.modules):
   if name=='heptatorch'or name.startswith('heptatorch.'):del sys.modules[name]
  cout=io.StringIO();cerr=io.StringIO();sys.argv=[str(path)]+list(map(str,args))
  try:
   with contextlib.redirect_stdout(cout),contextlib.redirect_stderr(cerr):
    try:exec(compile(raw,str(path),'exec'),{'__name__':'__main__','__file__':str(path)})
    except SystemExit as e:assert e.code in(0,None),e.code
  finally:sys.argv=old_argv;sys.path[:]=old_path
  save(out/'logs'/(logname+'.stdout.txt'),cout.getvalue().encode());save(out/'logs'/(logname+'.stderr.txt'),cerr.getvalue().encode());assert not cerr.getvalue(),logname
  return json.loads(cout.getvalue())
 semantics=[];relocations=[]
 for group in cfg['semantic_groups']:
  old_profile=js(group['profile']);profile=json.loads(enc(old_profile));assert len(profile['modules'])==13 and '_grad_mode.py'in profile['modules']
  for name,want in profile['modules'].items():assert pin(rd(old_profile['bindings']+'/'+name))==want
  profile['bindings']=str(loc(old_profile['bindings']+'/__init__.py').parent)
  for key,product in profile['products'].items():
   assert pin(rd(product['path']))=={k:product[k]for k in('bytes','sha256')};product['path']=str(loc(product['path']))
  profile_path=out/'relocated-profiles'/(group['name']+'.json');save(profile_path,enc(profile))
  original_profile_check=json.loads(enc(profile));original_profile_check['bindings']=old_profile['bindings']
  for key in original_profile_check['products']:original_profile_check['products'][key]['path']=old_profile['products'][key]['path']
  assert original_profile_check==old_profile
  for target,key in [('plan','plan'),('observer','observer')]:assert pin(rd(group[target]))==profile[key]
  for target,key in [('driver','driver_pin'),('compare','compare_pin')]:assert pin(rd(group[target]))==group[key]
  replay=out/'replay'/group['name'];r=invoke(group['driver'],['--profile',profile_path,'--plan',loc(group['plan']),'--observer',loc(group['observer']),'--replay',loc(group['actual']+'/case-results.json').parent,'--output',replay],group['name']+'-wire')
  assert r['cases']==r['sessions']==group['cases']and r['frames']==group['frames']and not r['native_executed']and not r['Torch_executed']and not r['body_failure_cases']
  compare=out/'compare'/group['name'];c=invoke(group['compare'],['--reference',loc(group['reference']+'/case-results.json').parent,'--native',replay,'--plan',loc(group['plan']),'--output',compare],group['name']+'-compare')
  assert c['cases']==c['passed']==group['cases']and not c['failed_ids']and c['compared_fields']==group['compared_fields']
  semantics.append({'name':group['name'],'cases':group['cases'],'frames':group['frames'],'compared_fields':c['compared_fields'],'complete_observer_and_frozen_compare_passed':True})
  relocations.append({'name':group['name'],'original_profile':pin(rd(group['profile'])),'relocated_profile':pin(enc(profile)),'changed_only_bindings_and_four_product_paths':True,'all_module_bytes_and_policies_unchanged':True})
  if 'original_driver'in group:
   original=rd(group['original_driver']);derived=rd(group['driver']);old=b"len(profile['modules'])==12";new=b"len(profile['modules'])==13 and '_grad_mode.py' in profile['modules']"
   assert original.count(old)==1 and derived==original.replace(old,new)and derived.replace(new,old)==original
 def frames(q,r,events):
  qi=ri=0
  for index,event in enumerate(events,1):
   assert event['frame']==index
   qm,qn=struct.unpack_from('<8sQ',q,qi);rm,rn=struct.unpack_from('<8sQ',r,ri);assert qm==b'HTOWNR01'and rm==b'HTOWNS01'and qn>0 and rn>=32
   qb=q[qi:qi+16+qn];rb=r[ri:ri+16+rn];assert len(qb)==16+qn and len(rb)==16+rn and event['request']==pin(qb)and event['response']==pin(rb)
   qi+=len(qb);ri+=len(rb)
  assert qi==len(q)and ri==len(r)
  return len(events)
 wires=[]
 for group in cfg['wire_groups']:
  base=group['regression'];origin=group['origin'];planraw=rd(base+'/frozen-native-session-plan.json');assert planraw==rd(origin+'/frozen-native-session-plan.json');plan=json.loads(planraw)
  mraw=rd(origin+'/scientific-manifest.json');assert pin(mraw)==group['scientific_manifest'];source_manifest=json.loads(mraw);bysource={x['source']:x for x in source_manifest['files']}
  assert plan['total_sessions']==len(plan['sessions'])==group['sessions']and plan['total_frames']==group['frames']
  nframes=0
  for task in plan['sessions']:
   index='%04d'%task['index'];orig=origin+'/sessions/'+index;new=base+'/sessions/'+index;sourcebase=task['transport_source'].rsplit('/',1)[0]
   data={}
   for name in('transport.json','requests.frames.bin','responses.frames.bin','frames.jsonl','stderr.bin','stdout-after-responses.bin'):
    raw=rd(orig+'/'+name);want=bysource[sourcebase+'/'+name];assert pin(raw)=={k:want[k]for k in('bytes','sha256')};data[name]=raw
   t=json.loads(data['transport.json']);q=data['requests.frames.bin'];r=data['responses.frames.bin'];ev=data['frames.jsonl']
   assert t['exit_code']==0 and t['clean_eof']and t['process_stopped']and not t['cleanup_errors']and t['error']is None
   assert not data['stderr.bin']and not data['stdout-after-responses.bin']
   assert pin(q)==t['requests.frames.bin']and pin(r)==t['responses.frames.bin']and pin(ev)==t['frames.jsonl']
   assert rd(new+'/requests.frames.bin')==q and rd(new+'/responses.frames.bin')==r and rd(new+'/expected-frames.jsonl')==ev and not rd(new+'/stderr.bin')
   term=js(new+'/terminal.json');request=js(new+'/request.json')
   assert term['status']=='PASS_EXACT_COMPLETE_NATIVE_SESSION'and term['native_started']and term['exit_code']==0 and not term['timed_out']and term['stdout_EOF']and term['stderr_EOF']and term['process_stopped']
   assert term['stdout']==pin(r)and term['expected_stdout']==pin(r)and term['stderr']['bytes']==0
   assert request['stdin']==pin(q)and request['expected_stdout']==pin(r)and request['source_transport']==task['transport_source']
   assert request['binary']['sha256']==cfg['native_image_sha256']
   count=frames(q,r,[json.loads(x)for x in ev.splitlines()]);assert count==task['frames']==t['attempted_frames']==t['completed_frames'];nframes+=count
  assert nframes==group['frames'];wires.append({'name':group['name'],'sessions':group['sessions'],'frames':nframes,'all_request_response_bytes_equal_frozen_originals':True})
 invbase=cfg['source_inverse'];old=rd(invbase+'/parent/tools/current_runtime/source/runtime.hepta');new=rd(invbase+'/current/tools/current_runtime/source/runtime.hepta');inverse=rd(invbase+'/inverse/tools/current_runtime/source/runtime.hepta')
 assert old==inverse and pin(new)['sha256']==cfg['runtime_sha256']
 regex=re.compile(rb'^fn (\w+)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n',re.M);po={m[1].decode():m[0]for m in regex.finditer(old)};pn={m[1].decode():m[0]for m in regex.finditer(new)}
 assert len(po)==3847 and len(pn)==3857
 changed=sorted(n for n in po if po[n]!=pn[n]);added=sorted(set(pn)-set(po));invreport=js(invbase+'/report.json')
 assert changed==invreport['changed_functions_restored']and len(changed)==10 and added==invreport['added_functions_removed']and len(added)==10
 reconstructed=old.split(b'\n',1)[0]+b'\n'+b''.join(po[n]if n in changed else pn[n]for n in po);assert reconstructed==old
 pm=js(invbase+'/parent/tools/current_runtime/source/manifest.json');cm=js(invbase+'/current/tools/current_runtime/source/manifest.json')
 assert len(pm['units'])==31 and len(cm['units'])==32
 for unit in pm['units']:
  oldunit=rd(invbase+'/parent/tools/current_runtime/source/'+unit['path']);invunit=rd(invbase+'/inverse/tools/current_runtime/source/'+unit['path']);assert oldunit==invunit and pin(oldunit)['sha256']==unit['sha256']
 builder=rd(invbase+'/current/tools/current_runtime/build.py');assert hashlib.sha256(builder).hexdigest()=='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
 scope={'__name__':'saved_source_check','__file__':str(loc(invbase+'/current/tools/current_runtime/build.py'))};exec(compile(builder,scope['__file__'],'exec'),scope)
 def source_read(p,sha):
  b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==sha;return b
 _,_,current_source_check=scope['check_sources'](cm,loc(invbase+'/current/tools/current_runtime/source/manifest.json').parent,source_read)
 _,_,inverse_source_check=scope['check_sources'](pm,loc(invbase+'/inverse/tools/current_runtime/source/manifest.json').parent,source_read)
 assert current_source_check['complete_core_bodies_matched']==3857 and inverse_source_check['complete_core_bodies_matched']==3847
 cold=js(cfg['cold_pair']+'/report.json');assert cold['objects']==32 and cold['all14_limits_unchanged']
 builds=[js(cold[k]+'/build.json')for k in('first','second')]
 assert builds[0]['units']==builds[1]['units']and builds[0]['limits']==builds[1]['limits']and len(builds[0]['limits'])==14
 for b in builds:
  assert b['objects_reused']==0 and len(b['units'])==32 and len(b['processes'])==33
  assert all(x['started']and x['exit_code']==0 and x['stdout_EOF']and x['stderr_EOF']and x['stderr_bytes']==0 for x in b['processes'])
 for item in cold['items']:
  for rel in item.get('relative_paths',[item['name']]):
   x=rd(cold['first']+'/'+rel);y=rd(cold['second']+'/'+rel);assert x==y and pin(x)=={k:item[k]for k in('bytes','sha256')}
 review=js(cfg['write_review']+'/report.json');assert review['current_runtime']['sha256']==cfg['runtime_sha256']and not review['generic_global_numeric_address_proof']
 assert review['all301_direct_buffer_memory_primitive_sites_unchanged']
 oldheader=rd(cfg['header_previous_runtime']);olddefs={m[1].decode():m[0]for m in regex.finditer(oldheader)};assert len(olddefs)==3855
 def prim(d):return [(n,line.strip())for n,b in d.items()for line in b.splitlines()if re.match(rb'\s*[^\n=]+=\s*(?:buffer|memory)\.',line)]
 assert prim(olddefs)==prim(pn)and len(prim(pn))==301
 assert all(olddefs[n]==pn[n]for n in review['stable_helpers'])
 for row in review['reviewed_functions']:assert pin(pn[row['function']])=={k:row[k]for k in('bytes','sha256')}
 mode_group=next(g for g in cfg['semantic_groups']if g['name']=='grad136');mode_plan=js(mode_group['plan']);mode_triplets=0;mode_refusals=0
 for case in mode_plan['cases']:
  b=mode_group['actual']+'/cases/'+case['id']+'/trace';q=rd(b+'/requests.frames.bin');r=rd(b+'/responses.frames.bin');events=[json.loads(x)for x in rd(b+'/frames.jsonl').splitlines()];qi=ri=phase=0;pending=None
  for index,event in enumerate(events,1):
   _,qn=struct.unpack_from('<8sQ',q,qi);_,rn=struct.unpack_from('<8sQ',r,ri);body=q[qi+16:qi+16+qn];response=r[ri+16:ri+16+rn];qi+=16+qn;ri+=16+rn
   _,count,total,_=struct.unpack_from('<8s3Q',body);assert total==len(body)and count>0;commands=[struct.unpack_from('<8Q',body,32+64*i)for i in range(count)]
   magic,version,nrows,status=struct.unpack_from('<8s3Q',response);assert magic==b'HTORSP03'and version==3
   if any(c[0]==60130 for c in commands):
    assert len(commands)==1 and status==0 and nrows==1 and len(response)==64
    opcode,error,value,length=struct.unpack_from('<4Q',response,32);assert opcode==60130 and error==0 and length==0 and value==commands[0][1]and value in(0,1)
    if value==0:assert phase==0;phase=1
    else:
     assert phase==2 and pending is not None and index==pending[0]+1;mode_triplets+=1;mode_refusals+=int(pending[1]!=0);phase=0;pending=None
   else:
    assert phase!=2
    if phase==1:phase=2;pending=(index,status)
  assert phase==0 and pending is None and qi==len(q)and ri==len(r)
 assert mode_triplets==514 and mode_refusals==2
 for path,item in fresh.items():
  q=pathlib.Path(path);assert physical(q)==item['physical']and fpin(q)=={k:item[k]for k in('bytes','sha256')}
 for item in archive_inputs:
  q=pathlib.Path(item['path']);assert physical(q)==item['physical']and fpin(q)=={k:item[k]for k in('bytes','sha256')}
 report={'status':'PASS_COMPLETE_SILU_INPLACE_3272_OBSERVERS_AND_4272_PRIOR_WIRES_SOURCE_INVERSE_TWO_COLD','archives':archive_reports,'preserved_historical_failed_comparisons':historical_failures,'complete136_mode_triplets':mode_triplets,'native_refusals_restored':mode_refusals,'observer_groups':semantics,'observer_cases':sum(x['cases']for x in semantics),'observer_frames':sum(x['frames']for x in semantics),'prior_wire_groups':wires,'prior_wire_sessions':sum(x['sessions']for x in wires),'prior_wire_frames':sum(x['frames']for x in wires),'source_functions':3857,'changed_old_functions':10,'added_functions':10,'unchanged_old_functions':3837,'parent_source_units_exact_inverse':31,'current_source_units':32,'cold_objects_each':32,'cold_processes_each':33,'all14_limits_unchanged':True,'all_restored_and_archive_current_bytes_nine_fields_unchanged':True,'restored_identities_distinct_from_historical':True,'explicit_profile_relocations':relocations,'Torch_executed':False,'native_executed':False,'compiler_executed':False,'default_changed':False,'source33':False,'original35':False,'full_pytorch_rewrite_complete':False,'elapsed_seconds':time.monotonic()-start}
 save(out/'report.json',enc(report));save(out/'restored-current-observations.json',enc(fresh));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
