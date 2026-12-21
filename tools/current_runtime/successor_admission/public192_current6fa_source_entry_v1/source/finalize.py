import base64,hashlib,json,pathlib,stat,sys
P=pathlib.Path('/var/tmp/HeptaTorch-public192-current-source-entry-publication-v1')
NS='tools/current_runtime/successor_admission/public192_current6fa_source_entry_v1'
Q=P/'repository'/NS
def sha(b):return hashlib.sha256(b).hexdigest()
def physical(p):
 s=p.lstat();return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def save(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x') as f:json.dump(obj,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def copy(src,dst):
 p=Q/dst;p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_bytes(src.read_bytes());p.chmod(0o644)
payload=json.load(sys.stdin)
control=P/'public-reader-control-v1';result=P/'public-reader-result-v1'
r=json.loads((result/'report.json').read_bytes());assert r['status']=='PASS_COMPLETE_CURRENT_SOURCE_ENTRY_CUSTODY' and r['audit_replay']['whole_report_byte_equal']
copy(Q/'publication-manifest.json','evidence/base-publication-manifest.json')
copy(P/'finalize-v1.py','source/finalize.py')
for name in ['request.json','exit.json','stdout.bin','stderr.bin']:copy(control/name,'evidence/public-reader-v1/control/'+name)
for name in ['report.json','public-inputs.json','restored-identities.json','audit-request.json','audit-exit.json','audit.stdout.bin','audit.stderr.bin']:copy(result/name,'evidence/public-reader-v1/'+name)
copy(result/'audit-replay/report.json','evidence/public-reader-v1/audit-report.json')
copy(result/'audit-replay/input-physical-ledger.json','evidence/public-reader-v1/audit-input-physical-ledger.json')
index=json.loads((Q/'complete-index.json').read_bytes());by_hash={x['sha256']:x for x in index['cas']}
duplicates=[]
for path in sorted((result/'audit-replay/inputs').rglob('*')):
 if not path.is_file():continue
 before=physical(path);b=path.read_bytes();h=sha(b);assert h in by_hash and len(b)==by_hash[h]['bytes'] and physical(path)==before
 duplicates.append({'path':str(path),'bytes':len(b),'sha256':h,'mode':stat.S_IMODE(before[2]),'physical':before,'payload_already_in_main_archive':'cas/'+h})
for row in json.loads((result/'restored-identities.json').read_bytes()):
 p=pathlib.Path(row['path']);assert physical(p)==row['fresh_physical'] and sha(p.read_bytes())==row['sha256'] and row['sha256'] in by_hash
save(Q/'evidence/public-reader-v1/replayed-input-payload-references.json',{'schema':'heptatorch.public-reader-replay-byte-references.v1','audit_input_copies':duplicates,'restored_originals':len(index['members']),'restored_identity_ledger':'restored-identities.json','restored_original_payloads':'../../complete-index.json','all_fresh_restored_originals_rechecked_unchanged':True,'new_physical_identity_not_historical_identity':True})
save(Q/'evidence/terminal-receipts.json',payload)
note={'schema':'heptatorch.public192-current6fa.publication-tail.v1','base_public_manifest_sha256':sha((Q/'evidence/base-publication-manifest.json').read_bytes()),'public_reader_report_sha256':sha((result/'report.json').read_bytes()),'base_archive_members':len(index['members']),'base_archive_contains_all_source_entry_and_static_audit_originals':True,'this_tail_adds_full_reader_control_and_identity_records':True,'repeated_fresh_input_bytes_referenced_by_complete_existing_CAS':True,'source33_qualified':False,'original35_qualified':False,'default_promoted':False}
save(Q/'publication-tail.json',note)
members=[]
for p in sorted(Q.rglob('*')):
 if p.is_file() and p.name!='publication-manifest.json':
  b=p.read_bytes();members.append({'path':p.relative_to(Q).as_posix(),'bytes':len(b),'sha256':sha(b)})
new={'schema':'heptatorch.public192-current6fa.publication.v1','namespace':NS,'members':members,'members_count':len(members),'native_executed':False,'source33_qualified':False,'original35_qualified':False}
(Q/'publication-manifest.json').write_text(json.dumps(new,sort_keys=True,indent=2)+'\n')
transport=P/'transport-final-v1';transport.mkdir(exist_ok=False);prepared=[]
for i,p in enumerate(sorted(x for x in Q.rglob('*') if x.is_file())):
 b=p.read_bytes();text=b.decode('utf-8');assert text.encode()==b;chunks=[];at=0;j=0
 while at<len(b):
  end=min(at+60000,len(b))
  while True:
   try:b[at:end].decode('utf-8');break
   except UnicodeDecodeError:end-=1
  chunk=b[at:end];q=transport/f'{i:04d}-{j:03d}.txt';q.write_bytes(chunk)
  chunks.append({'path':str(q),'bytes':len(chunk),'sha256':sha(chunk),'physical':physical(q)});at=end;j+=1
 if not b:
  q=transport/f'{i:04d}-000.txt';q.write_bytes(b);chunks.append({'path':str(q),'bytes':0,'sha256':sha(b),'physical':physical(q)})
 prepared.append({'path':NS+'/'+p.relative_to(Q).as_posix(),'relative':p.relative_to(Q).as_posix(),'source':str(p),'bytes':len(b),'sha256':sha(b),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'chunks':chunks})
save(P/'prepared-rows-final-v1.json',prepared)
raw=(P/'prepared-rows-final-v1.json').read_bytes();rdir=P/'prepared-rows-transport-v1';rdir.mkdir(exist_ok=False);rparts=[]
for i in range(0,len(raw),60000):
 b=raw[i:i+60000];b.decode('utf-8');q=rdir/f'{i//60000:03d}.txt';q.write_bytes(b);rparts.append({'path':str(q),'bytes':len(b),'sha256':sha(b)})
save(P/'final-publication-report.json',{'status':'PASS_COMPLETE_PUBLICATION_READY','public_files':len(prepared),'public_bytes':sum(x['bytes'] for x in prepared),'prepared_rows':{'path':str(P/'prepared-rows-final-v1.json'),'bytes':len(raw),'sha256':sha(raw),'parts':rparts},'manifest':{'bytes':(Q/'publication-manifest.json').stat().st_size,'sha256':sha((Q/'publication-manifest.json').read_bytes())},'source33_qualified':False,'original35_qualified':False})
print((P/'final-publication-report.json').read_text(),end='')
