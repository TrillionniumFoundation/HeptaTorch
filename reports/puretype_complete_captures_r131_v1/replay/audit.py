import gzip,hashlib,json,os,re,stat,struct,sys,traceback,zipfile
from pathlib import Path
Q=json.load(sys.stdin)
OUT=Path(Q['output']);OUT.mkdir(parents=True,exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
ledger={}
def read(p,w=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'whole ordinary file '+str(p));raw=p.read_bytes();z=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole file '+str(p));v=pin(raw)
 if w is not None:need(v=={k:w[k] for k in ('bytes','sha256')},'complete pinned file '+str(p))
 if str(p) in ledger:need(ledger[str(p)]==v,'same complete original input')
 ledger[str(p)]=v;return raw
def frames(raw,magic):
 out=[];at=0
 while at<len(raw):
  need(at+16<=len(raw),'whole outer envelope');tag,size=struct.unpack_from('<8sQ',raw,at);at+=16
  need(tag==magic and 32<=size<=1048576 and at+size<=len(raw),'exact transport envelope and complete bounded body')
  out.append(raw[at:at+size]);at+=size
 need(at==len(raw),'whole transport EOF');return out
def parse_request(raw):
 need(len(raw)>=32,'whole request header')
 magic,count,size,reserved=struct.unpack_from('<8s3Q',raw)
 valid=(magic==b'HTORCH03' and size==len(raw) and reserved==0 and count<=(len(raw)-32)//64)
 commands=[list(struct.unpack_from('<8Q',raw,32+64*i)) for i in range(count)] if valid else []
 return dict(valid=valid,commands=commands,count=count,bytes=size,reserved=reserved,magic_hex=magic.hex())
def parse_reply(raw):
 need(len(raw)>=32,'whole response header');magic,version,count,status=struct.unpack_from('<8s3Q',raw)
 need(magic==b'HTORSP03' and version==3,'complete original response magic and version')
 if status and len(raw)==32:
  need(count==0,'whole original refusal has zero count');return dict(status=status,header_record_count=count,records=[])
 need(status in (0,7),'only successful or diagnostic error response');at=32;records=[]
 for i in range(count+int(bool(status))):
  need(at+32<=len(raw),'complete record header');op,error,value,size=struct.unpack_from('<4Q',raw,at);at+=32
  need(at+size<=len(raw),'full record payload');payload=raw[at:at+size];at+=size
  need(error==(7 if status and i==count else 0),'exact successful prefix and final error')
  if op in (61100,61101):
   need(size==0,'pure type has no payload')
   if error:need(value==0 or 257<=value<=263,'declared diagnostic domain')
   else:need(value in (0,1) if op==61100 else value<=46,'declared type result encoding')
  if status and i==count:need(op in (61100,61101) and size==0,'complete final type diagnostic')
  records.append(dict(opcode=op,error=error,value=value,payload_hex=payload.hex()))
 need(at==len(raw),'whole response payload EOF');return dict(status=status,header_record_count=count,records=records)
def scope_audit(root,name,row,expected_success,native):
 directory=root/name;trace=json.loads(read(directory/'capture/frames.json'));transport=directory/('raw' if name=='matrix' else 'transport')
 requests=frames(read(transport/'requests.frames.bin'),b'HTOWNR01');responses=frames(read(transport/'responses.frames.bin'),b'HTOWNS01')
 t=json.loads(read(transport/'transport.json'))
 need(t['pid']==row['actual_native_pid'] and t['exit_code']==row['native_exit_code']==0 and t['executable_sha256']==native['sha256'] and t['responses_before_stdin_eof'] is True,'complete actual original native transport identity and EOF')
 need(len(trace)==len(requests)==len(responses)==t['frames']==row['frames'] and row['complete_Owner_endpoints']==2*len(trace) and len(t['rows'])==len(trace),'all and only frames and Owner endpoints')
 owners={};decoded=[];legacy_type_diagnostic_losses=[];refusals=0;pure_frames=0;diagnostics={}
 def owner(q):
  need(q['live']==1 and q['length']==q['raw']['bytes'] and (q['pointer']==0)==(q['length']==0),'complete original Owner slot')
  rel=Path(q['archive']['path']);need(not rel.is_absolute() and '..' not in rel.parts and len(rel.parts)==2 and rel.parts[0]=='owners','contained complete Owner archive')
  if str(rel) not in owners:
   compressed=read(directory/'capture'/rel,q['archive']);raw=gzip.decompress(compressed);need(pin(raw)==q['raw'],'complete raw Owner gzip inverse');owners[str(rel)]=(raw,q['archive'])
  raw,archive=owners[str(rel)];need(pin(raw)==q['raw'] and archive==q['archive'],'same whole Owner archive')
  need(not raw or len(raw)>=4096,'whole Owner header before family read')
  family=struct.unpack_from('<Q',raw,4088)[0] if raw else None
  need(family in (None,0,217,220) and q['family']==family,'complete committed family word from actual Owner bytes')
  return (q['pointer'],q['length'],q['live'],q['raw']['sha256'],family)
 previous=None
 for index,(entry,request,response,receipt) in enumerate(zip(trace,requests,responses,t['rows']),1):
  need(entry['frame']==receipt['frame']==index and receipt['pid']==t['pid'] and receipt['stdin_open'] is True and receipt['response_bytes']==len(response),'whole original per-frame transport receipt')
  need(pin(request)==entry['request'] and pin(response)==entry['response'],'whole request and response coupled to actual frame')
  before=owner(entry['before']);after=owner(entry['after'])
  if previous is not None:need(previous==before,'entire adjacent Owner chain')
  previous=after;req=parse_request(request);reply=parse_reply(response)
  for key in ('status','header_record_count','records'):need(entry[key]==reply[key],'whole captured response independently parsed')
  need('observation_error' not in entry,'all stored parse observations complete')
  if reply['status']:need(before==after,'every refused frame retains the exact original Owner mapping and bytes');refusals+=1
  if not req['valid']:need(reply==dict(status=100,header_record_count=0,records=[]),'original malformed entry refuses completely')
  else:
   commands=req['commands'];records=reply['records']
   if records:need(len(records)<=len(commands) and [r['opcode'] for r in records]==[c[0] for c in commands[:len(records)]],'complete executed prefix corresponds to literal command words')
   if not reply['status']:need(len(records)==len(commands),'successful frame executes every command')
   if commands and all(c[0] in (61100,61101) for c in commands):
    pure_frames+=1;need(before[1:]==after[1:],'every pure frame retains every Owner byte, extent, live flag and family')
    if not records:
     legacy_type_diagnostic_losses.append(dict(frame=index,commands=commands,response=pin(response),status=reply['status']))
     need(not expected_success and reply['status']==7 and len(response)==32,'only preserved historical diagnostic loss')
   if records and reply['status']==7:
    error=records[-1];diagnostics[str(error['value'])]=diagnostics.get(str(error['value']),0)+1
    need(error['opcode'] in (61100,61101) and error['error']==7 and error['payload_hex']=='','final complete error diagnostic')
  decoded.append(dict(request=req,response=reply,before=before,after=after))
 need({str(Path('owners')/p.name) for p in (directory/'capture/owners').iterdir()}==set(owners),'all and only complete captured Owner archives')
 linked=0
 def link(observation,kind):
  nonlocal linked
  need(1<=observation['frame']<=len(decoded),'observation frame bound');v=decoded[observation['frame']-1];res=v['response'];commands=v['request']['commands'];records=res['records']
  need(observation['status']==res['status'] and observation['family']==v['after'][4],'reported status/family are actual')
  if 'header_record_count' in observation:need(observation['header_record_count']==res['header_record_count'],'whole header count coupled')
  if 'words' in observation:need(commands==[observation['words']],'all eight literal command words coupled')
  if 'records' in observation:need(observation['records']==records,'all original record fields and payload coupled')
  if 'type_records' in observation:need(observation['type_records']==[r for r in records if r['opcode'] in (61100,61101)],'all mixed type records coupled')
  if 'type_inputs' in observation:need(observation['type_inputs']==[[c[0],c[2],c[3]] for c in commands[:len(records)] if c[0] in (61100,61101)],'all mixed type operands coupled')
  if 'inputs' in observation:need(observation['inputs']==[[c[0],c[2],c[3]] for c in commands[:len(records)]],'all pure executed input words')
  if 'attempted_inputs' in observation:need(observation['attempted_inputs']==[[c[0],c[2],c[3]] for c in commands],'whole attempted sequence including aborted tail')
  if 'original_read_records' in observation:need(observation['original_read_records']==[r for r in records if r['opcode'] not in (61100,61101)],'complete original live Tensor records and payload retained')
  if 'mutation_record' in observation:need(records[0]==observation['mutation_record'] and v['before']==v['after'],'actual mutation acknowledgment and exact rollback')
  for key in ('unexecuted_commands','unexecuted_after_failure'):
   if key in observation:need(observation[key]==len(commands)-len(records),'whole aborted tail census')
  if observation.get('complete_Owner_rollback'):need(v['before']==v['after'],'recorded exact rollback')
  if observation.get('complete_Owner_bytes_unchanged'):need(v['before'][1:]==v['after'][1:],'recorded whole Owner equality')
  if 'Owner_mapping_unchanged' in observation:need(observation['Owner_mapping_unchanged']==(v['before'][0]==v['after'][0]),'recorded exact mapping comparison')
  linked+=1
 for field in ('observations','pure_observations','protocol_boundaries','frame_boundaries','mixed_frames','foreign_preflight'):
  for observation in row.get(field,[]):link(observation,field)
 legacy_owner_count=0
 if (directory/'owners').exists():
  for p in sorted((directory/'owners').iterdir()):
   raw=gzip.decompress(read(p));need(p.name==hashlib.sha256(raw).hexdigest()+'.bin.gz','complete original fixture Owner archive inverse');legacy_owner_count+=1
 return dict(name=name,frames=len(trace),Owner_endpoints=2*len(trace),actual_pid=t['pid'],native_exit_code=t['exit_code'],transport=pin(read(transport/'transport.json')),frames_index=pin(read(directory/'capture/frames.json')),Owner_archives=len(owners),original_fixture_Owner_archives=legacy_owner_count,pure_frames=pure_frames,refused_frames=refusals,diagnostic_codes=diagnostics,linked_observations=linked,historical_lost_diagnostics=legacy_type_diagnostic_losses)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated independent raw replay')
 save(OUT/'request.json',Q)
 source_text=Q['source_text'].encode();need(pin(source_text)==Q['source_pin'],'entire authored replay source');compile(source_text,str(OUT/'audit.py'),'exec');(OUT/'audit.py').write_bytes(source_text)
 for name,text in Q['journals'].items():
  need('/' not in name and name.endswith('.json'),'literal journal filename');(OUT/name).write_text(text)
 source=Path(Q['observer']);index=json.loads(read(source/'source-index.json',Q['observer_index']))
 need({p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file()}==set(index['files'])|{'source-index.json'},'entire frozen observer source census')
 for name,w in index['files'].items():read(source/name,w)
 plan=json.loads(read(source/'cases.json'));need(plan['matrix']==[[op,a,b] for op in (61100,61101) for a in range(48) for b in range(48)],'complete literal plan')
 inv=json.loads(read(source/'protocol-clarification-inverse.json'))
 for name,proof in inv['files'].items():
  current=read(source/name,proof['derived']);old=read(proof['original_path'],proof['original']);reverse=current.decode()
  for e in reversed(proof['edits']):need(reverse.count(e['after'])==e['count'],'exact prior source clarification inverse');reverse=reverse.replace(e['after'],e['before'])
  need(reverse.encode()==old,'whole preexecution observer inverse')
 scopes=[]
 for spec in Q['scopes']:
  root=Path(spec['root']);summary=json.loads(read(root/'suite-summary.json',spec['summary']));report=json.loads(read(root/'actual/report.json',spec['report']));config=json.loads(read(root/'config.json',summary['config']))
  terminal=json.loads(read(root/'process/terminal.json'));need(terminal==summary['process'] and json.loads(read(root/'process/runner.json'))==terminal,'complete actual supervisor receipt agreement')
  for ch in ('stdout','stderr'):read(root/'process'/('runner.'+ch),dict(bytes=terminal[ch+'_bytes'],sha256=terminal[ch+'_sha256']))
  need(terminal['started'] is True and terminal['pid']>0 and terminal['exit_code']==(0 if spec['success'] else 1) and terminal['stdout_EOF'] is True and terminal['stderr_EOF'] is True and not any(terminal.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'whole actual original process terminal')
  need(report['source']==config['source']==spec['source'] and report['native']==config['native']==spec['native'] and report['functions']==config['functions']==spec['functions'] and report['case_source']==pin(read(source/'cases.json')),'entire new native identity and literal case source')
  read(Path(config['paired'])/'composed/aggregate.hepta',spec['source']);read(Path(config['paired'])/'native-first/heptatorch',spec['native'])
  read(config['admission'],config['admission_pin']);inputs=json.loads(read(root/'actual/inputs.json',report['inputs']))
  for name,w in inputs.items():read(name,w)
  need(report['status']==('PASS_COMPLETE_NATIVE_TYPE_OBSERVATIONS_AND_ORIGINAL_LIVE_FAMILY_CONTROLS' if spec['success'] else 'FAIL') and summary['strict_Torch_qualified'] is False,'keep actual statuses without migrating qualification')
  need(len(report['families'])==2 and [r['name'] for r in report['families']]==['dtype5-rank5-family217','dtype5-rank5-family220'],'exact two frozen family fixtures')
  groups=[scope_audit(root/'actual','matrix',report['matrix'],spec['success'],spec['native'])]
  groups += [scope_audit(root/'actual',r['name'],r,spec['success'],spec['native']) for r in report['families']]
  matrix=report['matrix']['observations'];actual=[[r['records'][0]['opcode'],r['left'],r['right']] for r in matrix]
  need(actual==plan['matrix'][:len(actual)],'whole matrix order and literal domain prefix')
  if spec['success']:
   need(len(actual)==4608 and report['matrix_observations']==4608 and report['frames']==sum(g['frames'] for g in groups)==4961 and report['complete_Owner_endpoints']==sum(g['Owner_endpoints'] for g in groups)==9922,'complete actual new matrix and Owner census')
   for group in [report['matrix']]+report['families']:
    need(len(group['protocol_boundaries'])==39 and len(group['frame_boundaries'])==4,'all original protocol and framing boundaries')
   for group in report['families']:
    need(len(group['pure_observations'])==36 and len(group['foreign_preflight'])==2 and len(group['mixed_frames'])==5 and group['insertion_labels']==plan['family_controls']['insert_before_labels'],'entire live-family interleaving control census')
    need([[r['words'][0],r['words'][2],r['words'][3]] for r in group['pure_observations']]==plan['interleaved_semantics']*3,'all original repeated literal inputs')
   need(not any(g['historical_lost_diagnostics'] for g in groups),'no missing diagnostic record on repaired image')
  else:need(any(g['historical_lost_diagnostics'] for g in groups) and report['error'],'preserve the actual historical diagnostic failure')
  scopes.append(dict(name=spec['name'],expected_status=report['status'],matrix_observations=len(matrix),groups=groups,frames=sum(g['frames'] for g in groups),Owner_endpoints=sum(g['Owner_endpoints'] for g in groups),source=spec['source'],native=spec['native'],process=terminal))
 oldsource=read(Q['old_runtime'],Q['old_runtime_pin']);matches=list(re.finditer(rb'^fn native_targeted_grad_error_single_request\([^\n]*\n[\s\S]*?^end\n',oldsource,re.M));need(len(matches)==1,'whole remaining old predicate')
 extra=matches[0][0];(OUT/'old-targeted-gradient-single-request.hepta').write_bytes(extra)
 for path,w in list(ledger.items()):read(path,w)
 audit=dict(schema='heptatorch.puretype-complete-raw-owner-replay.r131.v1',status='PASS_COMPLETE_RAW_REPLAY_AND_HISTORICAL_FAILURE_PRESERVATION',scopes=scopes,all_original_source_and_raw_bytes_unchanged=True,full_owner_mapping_and_bytes_checked=True,whole_transport_streams_and_EOF_checked=True,all_reported_observations_coupled_to_raw_records=True,host_expected_type_math_computed=False,Torch_executed=False,native_executed=False,strict_Torch_qualified=False,full_pytorch_rewrite_complete=False,additional_old_predicate=pin(extra),bound_files=len(ledger),inputs=ledger)
 save(OUT/'audit.json',audit)
 roots={**Q['archive_roots'],'raw-replay':str(OUT)}
 archive_dir=OUT/'checkpoint';archive_dir.mkdir();zpath=archive_dir/'HeptaTorch_PureType_Failed3308_Success3324_Complete_r131_v1.zip'
 entries=[]
 with zipfile.ZipFile(zpath,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for label,root in sorted(roots.items()):
   root=Path(root)
   for p in sorted(root.rglob('*')):
    if not p.is_file() or archive_dir in p.parents:continue
    raw=read(p);rel=label+'/'+p.relative_to(root).as_posix();mode=stat.S_IMODE(p.lstat().st_mode);zi=zipfile.ZipInfo(rel,date_time=(1980,1,1,0,0,0));zi.create_system=3;zi.external_attr=(stat.S_IFREG|mode)<<16;zi.compress_type=zipfile.ZIP_DEFLATED
    z.writestr(zi,raw);entries.append(dict(path=rel,original_path=str(p),mode=mode,**pin(raw)))
 with zipfile.ZipFile(zpath) as z:
  need(z.testzip() is None and z.namelist()==[e['path'] for e in entries],'entire original ZIP file census and CRC')
  for e in entries:need(pin(z.read(e['path']))=={k:e[k] for k in ('bytes','sha256')} and stat.S_IMODE(z.getinfo(e['path']).external_attr>>16)==e['mode'],'every complete ZIP raw byte and mode inverse')
 for e in entries:read(e['original_path'],e)
 manifest=dict(schema='heptatorch.complete-puretype-native-checkpoint.r131.v1',entries=entries,files=len(entries),uncompressed_bytes=sum(e['bytes'] for e in entries),archive=dict(path=str(zpath),**pin(zpath.read_bytes())),all_complete_raw_and_modes_inverse=True,Library_saved=False)
 save(archive_dir/'manifest.json',manifest)
 import base64
 raw=zpath.read_bytes();parts=OUT/'artifact-parts';parts.mkdir();rows=[]
 for i,at in enumerate(range(0,len(raw),42000)):
  block=raw[at:at+42000];encoded=base64.b64encode(block);name='part-%04d.base64.txt'%i;(parts/name).write_bytes(encoded)
  rows.append(dict(path=name,offset=at,raw=pin(block),encoded=pin(encoded)))
 save(parts/'plan.json',dict(schema='heptatorch.complete-artifact-base64-transport.r131.v1',archive=manifest['archive'],parts=rows,complete_decoded_bytes=sum(r['raw']['bytes'] for r in rows)))
 result=dict(status='PASS_COMPLETE_RAW_REPLAY_CHECKPOINT',audit=dict(path=str(OUT/'audit.json'),**pin((OUT/'audit.json').read_bytes())),archive=manifest['archive'],manifest=dict(path=str(archive_dir/'manifest.json'),**pin((archive_dir/'manifest.json').read_bytes())),files=len(entries),uncompressed_bytes=manifest['uncompressed_bytes'],transport_parts=len(rows),source_and_native_qualification_transferred=False,Library_saved=False)
 save(OUT/'summary.json',result);print(json.dumps(result,sort_keys=True),flush=True)
try:main()
except BaseException:
 save(OUT/'failure.json',dict(status='FAIL_READONLY_CAPTURE_AUDIT_PRESERVED',error=traceback.format_exc()));raise
