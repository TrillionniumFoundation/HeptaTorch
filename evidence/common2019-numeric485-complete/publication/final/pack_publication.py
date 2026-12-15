"""Retain complete Git publication authority and every raw Git stream."""
import base64,gzip,hashlib,json,pathlib,stat,sys
request=json.loads(sys.stdin.read());base=pathlib.Path(request['base'])
assert base.as_posix() in ('/home/qian-qi/heptatorch-1b03-generator131-complete-publication-v1','/home/qian-qi/heptatorch-1b03-numeric485-complete-publication-v1')
out=base/'final-publication-proof-v1';out.mkdir(exist_ok=False)
def read(p):
 p=pathlib.Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();b=p.lstat();assert all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns'));return raw
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
captured={}
def keep(name,raw):
 assert name not in captured and not pathlib.PurePosixPath(name).is_absolute() and '..' not in pathlib.PurePosixPath(name).parts
 captured[name]=dict(pin(raw),base64=base64.b64encode(raw).decode('ascii'))
def docfile(name,p):
 raw=read(p);keep(name,raw);return json.loads(raw)
published={};commands=0;stream_count=0
for phase in request['phases']:
 name=phase['name'];directory=base/phase['directory']
 h={}
 for key,body in phase['authority'].items():
  keep(name+'/h-'+key+'.json',body.encode());h[key]=json.loads(body)
 s,v=h['status'],h['streams']
 assert s['job_id']==v['job_id']==phase['job_id'] and s['state']=='succeeded' and s['exit_code']==0 and s['output_complete'] and s['output_durable'] and not s['timed_out'] and not s['cancelled']
 for ch in ('stdout','stderr'):
  r=v[ch];raw=bytes.fromhex(r['bytes_hex']);assert r['offset']==0 and r['eof'] and len(raw)==r['size']==r['next_offset']==s['log_bytes'][ch]['seen']==s['log_bytes'][ch]['stored'] and raw.decode()==r['text'] and not s['log_truncated'][ch]
 assert v['stderr']['size']==0
 report=docfile(name+'/report.json',directory/'report.json');prepared=docfile(name+'/prepared.json',directory/'prepared.json')
 manifest=docfile(name+'/manifest.json',base/phase['manifest'])
 assert report['status']=='PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK' and report['commit']==report['remote_readback']==phase['commit'] and report['tree']==phase['tree']
 assert report['branch']==request['branch'] and report['parent']==phase['parent'] and report['push_exit_code']==0
 assert report['checkout_head_before']==report['checkout_head_after']=='9417890f015a84467737e4565abf0b009487eeeb'
 assert report['real_index_before']==report['real_index_after'] and report['real_index_after']['sha256']=='a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128'
 assert report['files']==report['staged']==manifest['files'] and report['manifest']==pin(read(base/phase['manifest']))
 assert prepared['status']=='PREPARED_EXACT_FILES_COMMIT' and all(prepared[k]==report[k] for k in ('commit','tree','parent','branch','files','staged','publisher','manifest'))
 assert prepared['steps']==report['steps'][:-3]
 assert h['request']['args']==h['launch']['job']['args'] and h['request']['executable']==h['launch']['job']['executable']
 assert h['launch']['job']['id']==phase['job_id'] and h['request']['idempotency_key']==h['launch']['job']['idempotency_key']
 assert h['request']['args'][3]==str(base/'git-source/publisher.py') and h['request']['args'][h['request']['args'].index('--manifest')+1]==str(base/phase['manifest']) and h['request']['args'][h['request']['args'].index('--output')+1]==str(directory)
 publisher=read(base/'git-source/publisher.py');assert report['publisher']==pin(publisher)
 summary=json.loads(v['stdout']['text'])
 assert summary==dict(status=report['status'],commit=report['commit'],tree=report['tree'],branch=report['branch'],files=len(report['files']),bytes=sum(i['bytes'] for i in report['files']),shared_head=report['checkout_head_after'],shared_index_sha256=report['real_index_after']['sha256'])
 expected=set()
 for i,step in enumerate(report['steps']):
  assert step['exit_code']==0
  for ch in ('stdout','stderr'):
   file=str(i).zfill(3)+'.'+ch;expected.add(file);raw=read(directory/'git-streams'/file)
   assert pin(raw)==dict(bytes=step[ch+'_bytes'],sha256=step[ch+'_sha256'])
   keep(name+'/git-streams/'+file,raw);stream_count+=1
 assert {p.name for p in (directory/'git-streams').iterdir()}==expected
 commands+=len(report['steps'])
 for item in report['files']:
  raw=read(item['source']);assert pin(raw)=={k:item[k] for k in ('bytes','sha256')}
  assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==item['git_blob_sha1']
  assert item['path'] not in published;published[item['path']]=item
keep('publisher.py',read(base/'git-source/publisher.py'))
for name,body in request['extra'].items():keep('extra/'+name,body.encode())
keep('pack_publication.py',request['producer_source'].encode())
payload=dict(schema='heptatorch.complete-publication-capture.v1',scope=request['scope'],status='PASS_COMPLETE_PUBLICATION_AUTHORITY_AND_ALL_RAW_GIT_STREAMS',branch=request['branch'],commit=request['phases'][-1]['commit'],tree=request['phases'][-1]['tree'],git_commands=commands,git_streams=stream_count,published_files=published,captured_files=captured,all_published_source_bytes_unchanged=True,shared_checkout_unchanged=True,numerical_validation_executed_by_packer=False,full_pytorch_qualification=False)
raw=(json.dumps(payload,sort_keys=True,separators=(',',':'))+'\n').encode();compressed=gzip.compress(raw,compresslevel=9,mtime=0)
assert gzip.decompress(compressed)==raw
for name,body in [('proof.json',raw),('proof.json.gz',compressed),('proof.base64',base64.b64encode(compressed))]:
 with (out/name).open('xb') as f:f.write(body)
 (out/name).chmod(0o644)
receipt=dict(status=payload['status'],scope=request['scope'],commit=payload['commit'],tree=payload['tree'],branch=payload['branch'],git_commands=commands,git_streams=stream_count,published_files=len(published),captured_files=len(captured),uncompressed=pin(raw),gzip=pin(compressed),gzip_git_blob_sha1=hashlib.sha1(b'blob '+str(len(compressed)).encode()+b'\0'+compressed).hexdigest(),base64_bytes=len(base64.b64encode(compressed)),all_raw_file_bytes_retained=True)
with (out/'receipt.json').open('x') as f:json.dump(receipt,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps(receipt,sort_keys=True))
