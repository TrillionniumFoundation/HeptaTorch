from pathlib import Path
import base64,hashlib,json,stat,tarfile
ROOT=Path('/run/heptatorch-compatibility776-resume-v1')
def norm(x):
 assert not x.get('isError');return x.get('structuredContent')or json.loads(''.join(c['text']for c in x['content']if c['type']=='text'))
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(v):return(json.dumps(v,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode()
info=norm(json.loads((ROOT/'archive-v3-actual-read-0-sdk.json').read_text())['value']);read=norm(json.loads((ROOT/'archive-v3-actual-read-1-sdk.json').read_text())['value'])
assert not read['truncated'];raws={}
for f in read['files']:
 b=f['text'].encode();assert f['eof']and pin(b)==dict(bytes=f['size'],sha256=f['sha256']);raws[Path(f['path']).name]=b
assert raws['archive-reports.py']==(ROOT/'archive-reports.py').read_bytes()and raws['source-lock.json']==(ROOT/'archive-source-lock.json').read_bytes()
index=json.loads(raws['index.json']);assert index['status']=='PASS_ALL_SEVEN_ORIGINAL_REPORT_PROCESS_FILES'and index['files']==len(index['original_files'])==7 and index['total_original_bytes']==25442806
assert index['archive']==dict(bytes=info['size'],sha256=info['sha256'])
base=ROOT/'direct-reports'/'seven-archive';data=bytearray();reads=[]
for offset in range(0,info['size'],65536):
 p=base/('%08d.bin'%offset);b=p.read_bytes();assert len(b)==min(65536,info['size']-offset)
 matches=[]
 for rp in sorted(base.glob('%08d-attempt-*-sdk.json'%offset)):
  sdk=json.loads(rp.read_text())
  if sdk.get('isError'):continue
  d=norm(sdk);assert d['path']==info['path']and d['version']==info['version']and d['size']==info['size']and d['offset']==offset and d['next_offset']==offset+len(b)and d['eof']==(d['next_offset']==info['size'])and base64.b64decode(d['data_base64'],validate=True)==b and hashlib.sha256(b).hexdigest()==d['chunk_sha256'];matches.append(rp)
 assert len(matches)==1;reads.append(dict(offset=offset,**pin(b),sdk_path=matches[0].relative_to(ROOT).as_posix(),sdk=pin(matches[0].read_bytes())));data.extend(b)
assert pin(data)==index['archive'];archive=ROOT/'complete-seven-reports.tar.xz';archive.write_bytes(data);archive.chmod(0o644)
out=ROOT/'complete-seven-reports';out.mkdir(exist_ok=False);saved={}
with tarfile.open(archive,'r:xz')as tar:
 ms=tar.getmembers();assert len(ms)==7
 for m,r in zip(ms,index['original_files']):
  assert m.isfile()and m.name==r['path']and m.mode==r['mode'];b=tar.extractfile(m).read();assert pin(b)=={k:r[k]for k in('bytes','sha256')};p=out/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(m.mode);assert p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==m.mode;saved[m.name]=b
outer=json.loads(saved['original/report.json']);native=json.loads(saved['original/native/report.json']);pure=json.loads(saved['original/native/physical-qualification.json']);receipt=json.loads(saved['original/execution/process.json'])
assert pin(saved['original/report.json'])==dict(bytes=12463512,sha256='e09b071778f670396bd24a3aba18283f9dd6f471bb5ed06a63b3fe4cbdb0737c')
assert pin(saved['original/native/report.json'])==dict(bytes=12877282,sha256='01ad7bf747ba2de37fb5ec686fc9df87bf5e7c3cb79ac953ec7709ad3100b7ad')
assert saved['original/native/physical-qualification.json']==(ROOT/'physical-qualification.json').read_bytes()
assert outer['status']=='PASS_ALL_ORIGINAL_TYPED_RELU776_WITH_EXPLICIT_CONTROLS7'and outer['native_executed']is True and outer['Torch_executed_here']is False and outer['all_inputs_unchanged']is True
assert native['status']=='PASS'and native['cases']==native['expected_cases']==len(native['results'])==776 and native['failures']==[] and native['native_sha256']==index['native_sha256']and native['source_sha256']==index['source_sha256']
assert all(r['status']=='PASS'and r['name']=='case-%03d'%i for i,r in enumerate(native['results']))
assert(native['frames'],native['checks'],native['owner_reads'],native['mapping_reads'])==(22104,76215,5753,8)
assert pure['cases']==pure['native_sessions']==776 and pure['protocol_controls']==90 and pure['actual_allocation_refusals']==pure['identical_request_recoveries']==4 and pure['physical_replay']is True and pure['bitwise_elements']==559727
assert outer['physical_qualification']==pure and outer['receipt']==receipt
assert saved['original/execution/process.json']==saved['original/execution/runner.json']and receipt['started']and receipt['exit_code']==0 and receipt['timeout_seconds']==1200 and receipt['stdout_EOF']and receipt['stderr_EOF']and receipt['stderr_bytes']==0
assert not any(receipt.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','running_descendants_after_cleanup','terminated_process_groups'))
for ch in('stdout','stderr'):assert pin(saved['original/execution/runner.'+ch])==dict(bytes=receipt[ch+'_bytes'],sha256=receipt[ch+'_sha256'])
(ROOT/'seven-reports-index.json').write_bytes(raws['index.json'])
summary=dict(schema='heptatorch.original-typedrelu776.complete-report-local-verification.v1',status='PASS_ALL_SEVEN_COMPLETE_ORIGINAL_REPORTS_AND_ALL776_RESULTS',archive=pin(data),original_bytes=sum(len(v)for v in saved.values()),files=7,chunk_reads=reads,archive_version=info['version'],cases=776,frames=22104,assertions=76215,owner_snapshots=5753,mapping_reads=8,bitwise_elements=559727,controls=90,allocation_refusals=4,native_or_Torch_executed=False,reference_resampled=False,full_raw_frame_and_bound_input_archive_pending=True,full_pytorch_rewrite_complete=False)
(ROOT/'seven-reports-local-verification.json').write_bytes(js(summary))
print(json.dumps({k:v for k,v in summary.items()if k!='chunk_reads'},sort_keys=True))
for label,j in(('outer',outer),('native',native)):
 print(label,{k:('dict '+str(len(v))if isinstance(v,dict)else'list '+str(len(v))if isinstance(v,list)else v)for k,v in j.items()})
