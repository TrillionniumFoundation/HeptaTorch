#!/usr/bin/env python3
"""Read complete archived wire219 bytes; never execute the candidate or Torch."""
import argparse,base64,collections,gzip,hashlib,importlib.util,io,itertools,json,math,os,resource,stat,struct,sys,tarfile
from pathlib import Path,PurePosixPath
def need(ok,why):
 if not ok:raise AssertionError(why)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def samepin(b,p,why):
 q=pin(b)
 for k in ('bytes','sha256','git_blob_sha1'):
  if k in p:need(q[k]==p[k],why+':'+k)
 return q
def stable(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'regular local input '+str(p))
 b=p.read_bytes();z=p.lstat()
 sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
 need(sig(a)==sig(z)and len(b)==a.st_size,'stable local whole input')
 return b
def norm(v):return json.loads(json.dumps(v,sort_keys=True,allow_nan=False))
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 spec.loader.exec_module(m);return m
def frames(raw,magic):
 out=[];at=0
 while at<len(raw):
  need(at+16<=len(raw),'complete transport header')
  head,n=struct.unpack_from('<8sQ',raw,at);at+=16
  need(head==magic and 32<=n<=1<<20 and at+n<=len(raw),'framed transport bound')
  out.append(raw[at:at+n]);at+=n
 need(at==len(raw),'entire framed file')
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--inputs',required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated read-only review')
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CPU,(180,180))
 root=Path(a.inputs).resolve(strict=True);out=Path(a.output).resolve();need(not out.exists(),'new peer output only')
 raw=stable(root/'native36-capsule.json');samepin(raw,dict(bytes=771406,sha256='be93c37113046fa6792ec8a631363913bfb6bb0badc864027a3ec65a19841e0c'),'original capsule')
 cap=json.loads(raw);source_raw=stable(root/'test-sources.json')
 samepin(source_raw,cap['frozen_source'],'frozen14 package');source=json.loads(source_raw)
 cold_raw=stable(root/'cold-master.json');samepin(cold_raw,cap['own_cold'],'original cold master');cold=json.loads(cold_raw)
 encoded=json.loads(stable(root/'archive-carrier.json'))['original_base64_text']
 samepin(encoded.encode(),cap['archive']['base64_actual_carrier'],'whole original base64 carrier')
 archive=base64.b64decode(encoded,validate=True);samepin(archive,cap['archive'],'whole original archive')
 manifest=json.loads(cap['files']['complete-manifest.json']);samepin(archive,manifest['archive'],'original archive receipt')
 need(manifest['files']==789 and manifest['bytes']==15348318 and len(manifest['members'])==789,'entire789 census')
 need(manifest['whole_archive_member_reread']is True and manifest['original_files_unchanged']is True,'original archive closure')
 contents={};all_bytes=0
 with tarfile.open(fileobj=io.BytesIO(archive),mode='r:xz')as tf:
  for m in tf:
   n=m.name;p=PurePosixPath(n)
   need(n==p.as_posix()and not p.is_absolute()and all(x not in('','..','.')for x in p.parts),'canonical archive path')
   need(m.isreg()and n in manifest['members']and n not in contents,'exact regular unique member')
   row=manifest['members'][n];need(0<=m.size<=64<<20 and m.size==row['bytes']and m.mode==row['mode'],'original member extent/mode')
   body=tf.extractfile(m).read(m.size+1);samepin(body,row,'member '+n)
   physical=row['physical'];need(len(physical)==7 and physical[2]==m.size and stat.S_ISREG(physical[3])and stat.S_IMODE(physical[3])==m.mode and physical[6]==1,'original seven-field metadata')
   need(all(type(x)is int for x in physical),'lossless original integer metadata')
   contents[n]=body;all_bytes+=len(body)
 need(set(contents)==set(manifest['members'])and all_bytes==15348318,'complete original archive set')
 for n,t in cap['files'].items():
  if n!='complete-manifest.json':need(contents[n]==t.encode(),'entire small body '+n)
 sf=source['files'];need(len(sf)==14,'frozen14 sources')
 for n,t in sf.items():
  need(contents['execution-source/'+n]==contents['native/source/'+n]==t.encode(),'two complete original source copies '+n)
 sm=json.loads(sf['source-manifest.json'])
 need(set(sm['files'])==set(sf)-{'source-manifest.json'},'source manifest exact13')
 for n,p in sm['files'].items():samepin(sf[n].encode(),p,'frozen test member '+n)
 plan=json.loads(sf['fixed-inputs.json']);need(plan['case_count']==len(plan['cases'])==36,'whole fixed36 plan')
 need(len({r['case_id']for r in plan['cases']})==36,'36 unique recipes')
 out.mkdir();frozen=out/'frozen-readers';frozen.mkdir()
 for n,t in sf.items():
  q=frozen/n;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open('xb')as stream:stream.write(t.encode())
 observer=module(frozen/'native/support/observer.py','review219_observer')
 arena=module(frozen/'native/support/arena.py','review219_arena')
 core=module(frozen/'native/saved_core.py','review219_core')
 wire=module(frozen/'native/support/wire/protocol.py','review219_wire')
 # Only packet/parse, Memory, audit, snapshot17 and expected_data are invoked.
 # OwnerSession/Session, SavedRun, framework and every product entry stay unused.
 runner=json.loads(contents['process/runner.json'])
 need(runner==manifest['original_process'],'whole supervisor receipt')
 need(runner['started']is True and runner['exit_code']==0 and runner['forced_cleanup']is False and not runner['cleanup_errors']and not runner['running_descendants_after_cleanup'],'original natural process completion')
 need(runner['stdout_EOF']is True and runner['stderr_EOF']is True,'original double EOF')
 for channel in ('stdout','stderr'):
  b=contents['process/runner.'+channel]
  need(len(b)==runner[channel+'_bytes']and hashlib.sha256(b).hexdigest()==runner[channel+'_sha256'],'whole original '+channel)
 need(contents['process/runner.stderr']==b'','original empty stderr')
 need(runner['argv'][1:4]==['-I','-S','-B']and runner['argv'][-2:] == ['--output','/tmp/heptatorch_scope_saved219_v1/native-fixed36-v1/native'],'actual native argv')
 report=json.loads(contents['native/report.json']);pre=json.loads(contents['native/preflight.json'])
 need(report['build']==pre['build'],'original before build identity')
 build=report['build'];historical=build['historical_cold_report'];binding=historical['full_native_binding']['all120_artifacts']
 need(historical['status']=='PASS_OWN2090_LOCAL_COLD_ONLY'and(historical['objects'],historical['tool_processes'],historical['artifacts'])==(38,39,120),'cold declared counters')
 need(binding['functions']==2090 and binding['units']==38 and len(binding['artifacts'])==120,'complete120 artifact provenance')
 need(set(build['artifacts'])==set(binding['artifacts'])|{'build.json','manifest.json'},'122 physical build records')
 for n,p in binding['artifacts'].items():
  current=build['artifacts'][n]
  need((current['bytes'],current['sha256'])==(p['bytes'],p['sha256']),'current artifact digest '+n)
 need((build['artifacts']['heptatorch']['bytes'],build['artifacts']['heptatorch']['sha256'])==(8056832,'f1d2815b369be754b59efae4d7a05159268b07ec668d9c60cd7dcd96e36aa962'),'native219 identity')
 need((build['artifacts']['runtime.hepta']['bytes'],build['artifacts']['runtime.hepta']['sha256'])==(6586178,'aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df'),'2090 source identity')
 need(cold['actual_native']['sha256']==build['artifacts']['heptatorch']['sha256'],'separate cold master binds image')
 need(json.loads(contents['process/runner.stdout'])=={k:v for k,v in report.items()if k!='build'},'complete original printed report')
 need(cap['first_original_SDK']['session_id']==71882 and cap['terminal_original_SDK']['exit_code']==0,'original local native session')
 terminal=[json.loads(x)for x in cap['terminal_original_SDK']['output'].splitlines()]
 need(len(terminal)==2 and terminal[0]==json.loads(contents['process/runner.stdout'])and terminal[1]['process']==runner,'two original terminal JSON records')
 summaries=[];aggregate=collections.Counter();used=set()
 control_labels={'legacy-47-rejects-typed-format':1,'legacy-48-rejects-typed-format':1,'legacy-49-rejects-typed-format':1,'legacy-56-rejects-typed-format':1,'typed-check-refuses-Tensor':9,'refuse-schema':7,'refuse-action':7,'refuse-unused':7,'late-create-rollback':7,'late-unpack-rollback':7,'late-release-rollback':7,'changed-Version-check':6,'changed-Version-unpack':6,'released-mutated-saved-stale-check':9,'released-current-saved-stale-check':9}
 readonly={3,5,18,20,24,26,28,33,36}
 physical_frames=[1,2,4,6,7,8,9,10,11,12,13,14,15,16,17,19,21,22,23,25,27,29,30,31,32,34,35,37]
 for recipe in plan['cases']:
  cid=recipe['case_id'];prefix='native/'+cid+'/'
  def get(n):used.add(prefix+n);return contents[prefix+n]
  case=json.loads(get('case.json'));obs=json.loads(get('observations.json'));events=json.loads(get('events.json'));objects=json.loads(get('owner-objects.json'));transport=json.loads(get('transport/transport.json'))
  requests=frames(get('transport/requests.frames.bin'),b'HTOWNR01');responses=frames(get('transport/responses.frames.bin'),b'HTOWNS01')
  need(len(requests)==len(responses)==len(obs['frames'])==transport['frames']==37,'complete37 original frames')
  need(len(obs['owners'])==112 and len(events)==149,'112 Owners plus37 exchange events')
  need(transport['exit_code']==case['child_exit']==0 and transport['responses_before_stdin_eof']is True and transport['executable_sha256']==cold['actual_native']['sha256'],'original child identity/exit')
  need(len(transport['rows'])==37 and all(x['frame']==i+1 and x['pid']==transport['pid']and x['stdin_open']is True and x['response_bytes']==len(responses[i])for i,x in enumerate(transport['rows'])),'every original response before stdin EOF')
  parsed=[wire.parse(b)for b in responses]
  values={i:parsed[i-1][1][0]['value']for i in (1,2,4,19,25,27)}
  original,old,first,second,current,third=[values[i]for i in(1,2,4,19,25,27)]
  need(len(set(values.values()))==6,'six distinct actual handles')
  need(all(v>>24&255==1 for v in (original,first,second,third))and all(v>>24&255==5 for v in(old,current)),'actual typed handle roles')
  g=struct.pack('<'+'Q'*(4+2*len(recipe['shape'])),recipe['dtype'],len(recipe['shape']),recipe['offset'],recipe['storage_elements'],*recipe['shape'],*recipe['strides'])
  data=bytes.fromhex(recipe['physical_hex'])
  typed=lambda action,token:(219,1,action,token,0,0,0,0)
  query=lambda token:[(147,1,2,token,0,0,0,0),(147,1,3,token,0,0,0,0)]
  specs=[
   ('create-original',[(147,1,1,wire.Payload(g),len(g),wire.Payload(data),len(data),0)]),
   ('saved',[typed(1,original)]),('check-saved',[typed(2,old)]),('first-unpack',[typed(3,old)]),('query-first',query(first)),
   *[('legacy-'+str(op)+'-rejects-typed-format',[(op,old,0,0,0,0,0,0)])for op in(47,48,49,56)],
   ('typed-check-refuses-Tensor',[typed(2,original)]),
   ('refuse-schema',[(219,2,2,old,0,0,0,0)]),('refuse-action',[(219,1,0,old,0,0,0,0)]),('refuse-unused',[(219,1,2,old,0,0,0,1)]),
   ('late-create-rollback',[typed(1,original),(219,2,2,old,0,0,0,0)]),('late-unpack-rollback',[typed(3,old),(219,2,2,old,0,0,0,0)]),('late-release-rollback',[typed(4,old),(219,2,2,old,0,0,0,0)]),
   ('released-original',[(147,1,5,original,0,0,0,0)]),('check-after-source-drop',[typed(2,old)]),('second-unpack',[typed(3,old)]),('query-second',query(second)),
   ('mutate-alias',[(201,1,1,first,recipe['mutation_word'],0,0,0)]),('changed-Version-check',[typed(2,old)]),('changed-Version-unpack',[typed(3,old)]),('query-second',query(second)),
   ('resaved-current-version',[typed(1,first)]),('check-new-snapshot',[typed(2,current)]),('third-unpack',[typed(3,current)]),('query-third',query(third)),
   ('released-mutated-saved',[typed(4,old)]),('released-mutated-saved-stale-check',[typed(2,old)]),
   ('released-first',[(147,1,5,first,0,0,0,0)]),('released-second',[(147,1,5,second,0,0,0,0)]),('check-saved-with-one-alias',[typed(2,current)]),
   ('released-current-saved',[typed(4,current)]),('released-current-saved-stale-check',[typed(2,current)]),('query-third',query(third)),('released-last',[(147,1,5,third,0,0,0,0)])
  ]
  need(len(specs)==37,'complete frozen command schedule')
  cache={}
  for digest,o in objects.items():
   compressed=get(o['file']);need(len(compressed)==o['compressed_bytes']and hashlib.sha256(compressed).hexdigest()==o['compressed_sha256'],'original compressed Owner')
   need(0<=o['bytes']<=64<<20,'bounded whole Owner')
   with gzip.GzipFile(fileobj=io.BytesIO(compressed))as stream:b=stream.read(o['bytes']+1)
   need(len(b)==o['bytes']and hashlib.sha256(b).hexdigest()==o['sha256']==digest,'entire original Owner bytes')
   cache[digest]=b
  need({o['sha256']for o in obs['owners']}==set(objects),'entire Owner CAS membership')
  need([dict((k,v)for k,v in e.items()if k!='kind')for e in events if e['kind']=='owner']==obs['owners'],'all ordered Owner events')
  ex=[e for e in events if e['kind']=='exchange'];need(len(ex)==37,'37 exchange events')
  sequence=0
  for e in events:
   need(e['kind']in('owner','exchange'),'no hidden event')
   if e['kind']=='exchange':sequence+=1
   need(e['frame']==sequence,'actual event chronological frame')
  owner_by_key={}
  for o in obs['owners']:
   b=cache[o['sha256']];need(o['file']==objects[o['sha256']]['file']and o['length']==len(b)and o['live']==1 and ((o['pointer']==0)==(len(b)==0)),'complete original Owner state')
   need((o['label'],o['frame'])not in owner_by_key,'unique Owner label/frame');owner_by_key[o['label'],o['frame']]=o
  rollback=read_only=0
  for i,((label,commands),q,s,fr,event)in enumerate(zip(specs,requests,responses,obs['frames'],ex),1):
   error=control_labels.get(label,0);status,records=parsed[i-1]
   need(q==wire.packet(commands),'entire original request independently rebuilt '+label)
   need(fr['frame']==i and fr['label']==label and fr['commands']==len(commands)and fr['expected_status']==fr['observed_status']==status==error,'frame raw status/schema')
   need(fr['request_sha256']==hashlib.sha256(q).hexdigest()and fr['response_sha256']==hashlib.sha256(s).hexdigest(),'raw frame digest')
   need(event==dict(kind='exchange',frame=i,request_bytes=len(q),response_bytes=len(s),request_sha256=fr['request_sha256'],response_sha256=fr['response_sha256']),'entire original exchange event')
   need((not records)if error else([v['opcode']for v in records]==[v[0]for v in commands]),'complete response count/opcodes')
   before=owner_by_key[label+'-before',i-1];after=owner_by_key[label+'-after',i]
   if label.startswith('query-'):
    mem=observer.Memory(cache[before['sha256']]);actual=mem.tensor(commands[0][3]);meta,logical=records
    words=struct.unpack('<'+'Q'*(len(meta['payload'])//8),meta['payload'])
    expected=(1,actual['dtype'],actual['rank'],actual['numel'],actual['offset'],actual['storage_bytes']//actual['width'],actual['storage'],actual['version_handle'],actual['version'],0,0,0,actual['geometry_hold'],actual['geometry_bytes'],*actual['shape'],*actual['strides'])
    need(words==expected and meta['value']==logical['value']==actual['token'] and logical['payload'].hex()==actual['logical_hex'],'all original query/read fields bind actual Owner')
   if error or i in readonly:
    need((not error or before['pointer']==after['pointer'])and before['length']==after['length']and cache[before['sha256']]==cache[after['sha256']],'original full-byte equality; pointer additionally equal on refusal')
    need(fr['owner_before_sha256']==before['sha256']and fr['owner_after_sha256']==after['sha256']and fr['owner_length']==before['length']and fr['rollback']==bool(error)and fr['readonly']==(i in readonly),'all original unchanged-state fields')
    if error:rollback+=before['length']
    else:read_only+=before['length']
  need((rollback,read_only)==(obs['rollback_bytes'],obs['readonly_bytes'])==(case['rollback_bytes'],case['readonly_bytes']),'all original retained byte denominators')
  need(case['recipe']==recipe and case['case_id']==cid and case['frames']==37 and case['owners']==112,'whole case frozen identity')
  need([x['frame']for x in case['physical']]==physical_frames,'complete28 physical checkpoints')
  handles={};saved={};states={}
  for i in range(1,38):
   if i==1:handles['original']=original
   if i==2:saved['old']={'token':old,'version':0}
   if i==4:handles['first']=first
   if i==17:del handles['original']
   if i==19:handles['second']=second
   if i==25:saved['current']={'token':current,'version':1}
   if i==27:handles['third']=third
   if i==29:del saved['old']
   if i==31:del handles['first']
   if i==32:del handles['second']
   if i==34:del saved['current']
   if i==37:del handles['third']
   states[i]=(dict(handles),dict(saved))
  checked_physical=[];timeline=[];checked_owners=set()
  for oldphysical in case['physical']:
   i=oldphysical['frame'];label=specs[i-1][0]
   # Creation's public observation has its distinct frozen label.
   if i==1:label='created'
   if i==21:label='mutated-alias'
   need(oldphysical['label']==label,'physical original label')
   owner=owner_by_key[label+'-whole-owner',i];body=cache[owner['sha256']]
   need(oldphysical['owner_sha256']==owner['sha256']and oldphysical['owner_length']==len(body),'whole physical Owner binding')
   memory=observer.Memory(body);hs,sv=states[i]
   roles,audit=core.audit(memory,arena,hs,sv,recipe)
   need(norm(roles)==oldphysical['roles']and norm(audit)==oldphysical['audit'],'all eight original Owner tables and roles independently decoded')
   expected_raw,expected_logical=core.expected_data(recipe,i>=21)
   for role,v in roles.items():
    need((v['dtype'],v['rank'],v['shape'],v['strides'],v['offset'],v['storage_bytes'],v['numel'])==(recipe['dtype'],len(recipe['shape']),recipe['shape'],recipe['strides'],recipe['offset'],recipe['storage_elements']*recipe['width'],math.prod(recipe['shape'])),'actual tensor geometry')
    need((v['version'],v['physical_hex'],v['logical_hex'])==(int(i>=21),expected_raw,expected_logical),'actual Version/full raw bytes')
   checked=dict(label=label,frame=i,roles=roles,audit=audit,owner_sha256=owner['sha256'],owner_length=len(body))
   checked_physical.append(norm(checked));checked_owners.add(owner['sha256'])
   if label not in control_labels:
    selected={n:roles[n]for n in sorted(roles)}
    relations={x+'--'+y:dict(same_tensor=selected[x]['node']==selected[y]['node'],same_storage=selected[x]['storage']==selected[y]['storage'],left_version=selected[x]['version'],right_version=selected[y]['version'])for x,y in itertools.combinations(selected,2)}
    timeline.append(dict(label=label,snapshots={n:core.snapshot17(v)for n,v in selected.items()},relations=relations))
  empty=hashlib.sha256(b'').hexdigest();need(checked_owners|{empty}==set(cache),'all actual nonempty Owner byte states covered by whole eight-table audit')
  need(timeline==case['timeline']and checked_physical==case['physical'],'all complete raw physical and17-field timelines')
  controls=[dict(label=label,error=error,whole_owner_unchanged=True)for label,error in control_labels.items()]
  need(controls==case['controls'],'entire15 original rejection controls')
  need(case['status']==report['status']and case['Torch_reference_executed']is False and case['full_SavedVariable_qualification']is False,'native-only evidence boundary')
  fields=sum(len(x['snapshots'])*17 for x in timeline);snaps=sum(len(x['snapshots'])for x in timeline)
  need(all(len(s)==17 for t in timeline for s in t['snapshots'].values()),'all17 actual fields')
  aggregate.update(frames=37,owners=112,controls=15,snapshots=snaps,snapshot_fields=fields,alias_relations=sum(len(x['relations'])for x in timeline),readonly_bytes=read_only,rollback_bytes=rollback)
  summaries.append(dict(case_id=cid,frames=37,owners=112,controls=15,whole_table_states=len(checked_owners),physical_checkpoints=28,timeline_checkpoints=len(timeline),snapshots=snaps,snapshot_fields=fields,child_exit=0))
 for key,value in aggregate.items():need(report[key]==value,'whole aggregate '+key)
 need(report['completed_cases']==36 and report['original_plan_cases']==36 and report['complete_plan_run']is True and report['selected_case_ids']==[x['case_id']for x in plan['cases']]and not report['errors']and report['process_no_forced_cleanup']is True,'complete finite36 terminal')
 principal={'native/report.json','native/preflight.json','process/runner.json','process/runner.stdout','process/runner.stderr'}
 source_names={'execution-source/'+n for n in sf}|{'native/source/'+n for n in sf}
 need(set(contents)==used|principal|source_names,'entire789 actual output set accounted')
 result=dict(schema='heptatorch.nativeops.saved219.readonly-actual36-review.v1',status='PASS_RETAINED_ORIGINAL_BYTES_AND_NATIVE_OBSERVATIONS_ONLY',
  original_master=pin(raw),archive=pin(archive),original_files=789,original_payload_bytes=all_bytes,source_members=14,cases=36,totals=dict(aggregate),case_summaries=summaries,
  original_process=runner,all_metadata_integers_lossless=True,all_source_copies_exact=True,all_requests_independently_reconstructed=True,
  every_original_owner_state_decoded=True,all_eight_tables_and_original_record_values_exact=True,full_17_field_original_timelines_exact=True,
  cold_binding_boundary='Original complete120 artifact metadata and source/image digests cross-checked; candidate ELF and cold artifact bodies are not included in this native archive and were not executed or re-fetched by this reader.',
  original_Torch_executed=False,new_Torch_executed=False,new_native_executed=False,H=False,refs=False,
  not_claimed=['official SavedVariable parity','new product qualification beyond the original finite36 capture','formal cold replay','scope forthcoming generic ReplaySession integration','historical283 optimizer closure'])
 encoded_result=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with(out/'review.json').open('xb')as f:f.write(encoded_result)
 print(json.dumps({'result':result['status'],'report':pin(encoded_result),'totals':dict(aggregate),'cases':36,'members':789},sort_keys=True))
if __name__=='__main__':main()
