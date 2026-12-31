#!/usr/bin/env python3
"""Run one consistent full-input mutation through the same complete reader."""
import argparse,copy,hashlib,json,os,shutil,signal,struct,subprocess,sys,time,zipfile
from pathlib import Path
R=Path('/workspace/heptatorch-scalar-result-contract-v1')
W=Path('/tmp/scalar-result-protocol-v1')
CASES={
 'unknown-label':('version-61102-0-default0','label','complete ordered protocol labels, frames and defaults'),
 'duplicate-missing-witness':('invalid-default-49-default0','duplicate','complete ordered protocol labels, frames and defaults'),
 'wrong-default-label':('version-61102-0-default0','default-label','complete ordered protocol labels, frames and defaults'),
 'code263-to265':('invalid-default-48-default0','code265','source-owned exact full protocol diagnostic'),
 'code264-to263':('invalid-kind-0-8-default0','code263','source-owned exact full protocol diagnostic'),
 'code265-to264':('version-61102-0-default0','code264','source-owned exact full protocol diagnostic'),
 'same-code-kind':('invalid-kind-0-8-default0','kind','independent exact complete77 command set'),
 'same-code-padding':('padding-61103-3-1-default0','padding','independent exact complete77 command set'),
 'same-code-opcode':('version-61103-0-default0','opcode','independent exact complete77 command set'),
 'wrong-packed-default':('version-61102-0-default47','context','source-owned exact full protocol diagnostic'),
 'changed-HIA-source':(None,'source','whole fixed content'),
 'changed-original-model':(None,'model','whole fixed content'),
 'changed-admission-source':(None,'admission','whole fixed content'),
}
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def dump(p,j):p.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n')
def frame_offsets(raw,magic):
 rows=[];at=0
 while at<len(raw):
  m,n=struct.unpack_from('<8sQ',raw,at);need(m==magic and at+16+n<=len(raw),'whole original envelope');rows.append((at+16,n));at+=16+n
 need(at==len(raw)and len(rows)==20411,'all actual20411 envelopes');return rows
def build_fixture(case,root):
 original=R/'OWNER_NATIVE_V2_COMPLETE.zip';need(pin(original.read_bytes())=={'bytes':2233438,'sha256':'6d96a3c7152275bda08df477f3a4cef2d945aa453461cf8c97e65efc6ac561b1'},'fixed complete original archive')
 before={}
 with zipfile.ZipFile(original)as z:
  for i in z.infolist():
   if not i.filename.startswith('native-observation/'):continue
   rel=Path(i.filename).relative_to('native-observation');raw=z.read(i);p=root/'native'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);before['native/'+rel.as_posix()]=pin(raw)
 need(len(before)==57,'all57 complete original native input files')
 inputs=root/'inputs';inputs.mkdir()
 model=Path('/workspace/heptatorch-root-capacity-souget-physical-cache-recovery-v2/CHECK_PHYSICAL_CACHE_V4.py')
 sources={'model':model,'admission':R/'SCALAR_PROTOCOL_ADMISSION.py','source':W/'source-closure/PURE_VALUE_CLOSURE.hepta'}
 paths={}
 for key,path in sources.items():
  p=inputs/path.name;raw=path.read_bytes();p.write_bytes(raw);paths[key]=p;before['inputs/'+p.name]=pin(raw)
 label,action,expected=CASES[case];changes=[]
 if action in sources:
  p=paths[action];raw=p.read_bytes()
  tokens={'source':(b'bad_dtype:u64 = const() {"value":263}',b'bad_dtype:u64 = const() {"value":262}'),'model':(b"'lt':x<y",b"'lt':x<=y"),'admission':(b'{263:7,264:38,265:32}',b'{263:8,264:38,265:32}')}
  old,new=tokens[action];need(raw.count(old)==1,'one exact original source mutation');at=raw.index(old);p.write_bytes(raw[:at]+new+raw[at+len(old):]);changes.append({'kind':action,'path':'inputs/'+p.name,'offset':at,'before_utf8':old.decode(),'after_utf8':new.decode()})
 else:
  native=root/'native';report=json.loads((native/'REPORT.json').read_bytes());trace=json.loads((native/'capture/frames.json').read_bytes());rows=report['protocol_refusals'];matches=[i for i,row in enumerate(rows)if row['label']==label];need(len(matches)==1,'one exact original refusal');index=matches[0];row=rows[index];old_row=copy.deepcopy(row);at=row['frame']-1
  if action=='label':row['label']+='-unexpected'
  elif action=='default-label':row['label']=row['label'].replace('-default0','-default1')
  elif action=='duplicate':
   other=next(x for x in rows if x['label']=='invalid-default-48-default0');row['label']=other['label'];row['commands']=copy.deepcopy(other['commands']);row['records']=copy.deepcopy(other['records'])
  elif action.startswith('code'):row['records'][0]['value']=(row['before_default']<<16)|int(action[4:])
  elif action=='kind':row['commands'][0][2]=48
  elif action=='padding':row['commands'][0][3]=2
  elif action=='opcode':row['commands'][0][0]=61104;row['records'][0]['opcode']=61104
  elif action=='context':row['records'][0]['value']&=65535
  else:raise ValueError('unknown fixed mutation')
  requests=bytearray((native/'raw/requests.frames.bin').read_bytes());responses=bytearray((native/'raw/responses.frames.bin').read_bytes())
  ro,rn=frame_offsets(requests,b'HTOWNR01')[at];so,sn=frame_offsets(responses,b'HTOWNS01')[at]
  need(rn==96 and sn==64 and row['status']==7 and row['header_record_count']==0,'complete one-command refusal frame')
  struct.pack_into('<8Q',requests,ro+32,*row['commands'][0]);record=row['records'][0];struct.pack_into('<4Q',responses,so+32,record['opcode'],record['error'],record['value'],0)
  trace[at]['request']=pin(bytes(requests[ro:ro+rn]));trace[at]['response']=pin(bytes(responses[so:so+sn]));trace[at]['records']=[{'opcode':record['opcode'],'error':record['error'],'value':record['value'],'payload_hex':''}]
  (native/'raw/requests.frames.bin').write_bytes(requests);(native/'raw/responses.frames.bin').write_bytes(responses);dump(native/'REPORT.json',report);dump(native/'capture/frames.json',trace)
  changes.append({'kind':action,'protocol_row_index':index,'frame':row['frame'],'whole_before_observation':old_row,'whole_after_observation':row,'request_envelope_offset':ro,'response_envelope_offset':so,'raw_request_response_and_trace_coupled':True})
 after={}
 for prefix in('native','inputs'):
  for p in sorted((root/prefix).rglob('*')):
   if p.is_file():after[p.relative_to(root).as_posix()]=pin(p.read_bytes())
 need(set(before)==set(after),'whole original fixture file population retained')
 changed=[{'path':name,'before':before[name],'after':after[name]}for name in before if before[name]!=after[name]]
 need(changed,'actual full input bytes changed')
 fixture={'schema':'heptatorch.scalar-result.actual-complete-input-mutation.v1','case':case,'expected_rejection':expected,'original_native_delivery_git':'202e577d45d892fc4544fe7a8a895d54a4d1b64a','complete_before_file_census':before,'complete_after_file_census':after,'changed_files':changed,'complete_edits':changes,'synthetic_mutation_fixture':True,'native_reexecuted':False,'Torch_reexecuted':False}
 dump(root/'FIXTURE.json',fixture);return paths,expected
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--case',choices=tuple(CASES),required=True);a=p.parse_args()
 need(shutil.disk_usage(R).free>=6*1024*1024,'complete4MiB archive plus2MiB reserve');need(shutil.disk_usage(W).free>=256*1024*1024,'bounded whole input fixture reserve')
 root=W/'mutations'/a.case;archive=R/('PROTOCOL_MUTANT_'+a.case+'.zip');need(not root.exists()and not archive.exists(),'fresh whole mutation output');root.mkdir(parents=True);paths,expected=build_fixture(a.case,root)
 reader=R/'VERIFY_SCALAR_PROTOCOL_OWNER.py';need(pin(reader.read_bytes())=={'bytes':15364,'sha256':'8446ff897bb237612ace5634f2259c8c5d3429e3e773df7a54bbe847cbf47ec6'},'same complete real reader entry')
 argv=[sys.executable,'-I','-S','-B',str(reader),'--native-root',str(root/'native'),'--reference-root',str(W/'reference/attempt-v3'),'--upstream-root',str(R/'upstream/target'),'--protocol-admission',str(paths['admission']),'--protocol-model',str(paths['model']),'--protocol-closure',str(paths['source']),'--output',str(root/'reader-output')]
 if os.getpriority(os.PRIO_PROCESS,0)<19:os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
 start=time.monotonic();timed_out=False
 with(root/'stdout').open('xb')as stdout,(root/'stderr').open('xb')as stderr:
  child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True)
  try:code=child.wait(timeout=1500)
  except subprocess.TimeoutExpired:timed_out=True;os.killpg(child.pid,signal.SIGKILL);code=child.wait(timeout=5)
  for f in(stdout,stderr):f.flush();os.fsync(f.fileno())
 elapsed=time.monotonic()-start;err=(root/'stderr').read_bytes();action=CASES[a.case][1];expected_final='ValueError: '+expected+(' '+str(paths[action])if action in paths else'');actual_final=err.decode().splitlines()[-1]if err else'';passed=code==1 and not timed_out and actual_final==expected_final and elapsed<1800
 terminal={'schema':'heptatorch.scalar-result.actual-complete-mutation-process.v1','case':a.case,'status':'PASS_EXPECTED_COMPLETE_READER_REJECTION'if passed else'FAIL_UNEXPECTED_COMPLETE_READER_RESULT','argv':argv,'pid':child.pid,'exit_code':code,'timed_out':timed_out,'child_reaped':True,'stdout_EOF':True,'stderr_EOF':True,'stdout':pin((root/'stdout').read_bytes()),'stderr':pin(err),'elapsed_seconds':elapsed,'expected_rejection':expected,'actual_expected_rejection_observed':passed,'expected_exception_last_line':expected_final,'actual_exception_last_line':actual_final,'child_timeout_seconds':1500,'outer_seconds':1800,'nice':19,'aggregate4GiB_claimed':False,'native_executed':False,'Torch_executed':False}
 dump(root/'PROCESS.json',terminal);rows=[];decoded=0;temporary=archive.with_suffix('.partial')
 members=[(p,p.relative_to(root).as_posix())for p in sorted(root.rglob('*'))if p.is_file()]+[(Path(__file__),'controls/RUN_PROTOCOL_MUTATION.py'),(reader,'controls/VERIFY_SCALAR_PROTOCOL_OWNER.py')]
 with zipfile.ZipFile(temporary,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for f,name in members:
   raw=f.read_bytes();decoded+=len(raw);need(decoded<=128*1024*1024,'complete fixture decoded bound');z.writestr(name,raw);rows.append({'path':name,**pin(raw)})
 need(temporary.stat().st_size<=4*1024*1024 and shutil.disk_usage(R).free>=2*1024*1024,'complete durable mutation archive and reserve')
 with zipfile.ZipFile(temporary)as z:
  need(len(z.infolist())==len(rows),'whole mutation member count')
  for row in rows:need(pin(z.read(row['path']))=={k:row[k]for k in('bytes','sha256')},'complete mutated member CRC/SHA inverse')
 with temporary.open('rb')as f:os.fsync(f.fileno())
 os.replace(temporary,archive);fd=os.open(R,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
 census={'schema':'heptatorch.scalar-result.complete-durable-mutation-census.v1','case':a.case,'archive':pin(archive.read_bytes()),'members':rows,'member_count':len(rows),'decoded_bytes':decoded,'all_complete_member_CRC_SHA_equal':True,'actual_process':terminal,'runtime_qualified':False}
 dump(R/('PROTOCOL_MUTANT_'+a.case+'_CENSUS.json'),census);print(json.dumps({'case':a.case,'status':terminal['status'],'elapsed_seconds':elapsed,'archive':census['archive'],'member_count':len(rows),'decoded_bytes':decoded},sort_keys=True));return int(not passed)
if __name__=='__main__':raise SystemExit(main())
