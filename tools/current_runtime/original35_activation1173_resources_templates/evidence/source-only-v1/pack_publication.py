#!/usr/bin/env python3
"""Package complete1173 resource source plus all94/53 source-control inputs and outputs."""
from pathlib import Path
import hashlib,io,json,lzma,os,re,stat,sys,tarfile
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d');R=B/'HeptaTorch'
S=R/'tools/current_runtime/original35_activation1173_resources_templates'
P=B/'publication-original35-resource1173-source-v2';E=S.relative_to(R).as_posix()+'/evidence/source-only-v1'
A=B/'original35-1173-resource-template-controls-v1';C=B/'original35-1173-resource-binder-controls-v1'
CONTRACT='298919ef06c3fdcedece6cd847497539f47742bc67aeb4113c0257297b3bd33e'
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def gitblob(b):return hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()
originals={};data={}
def read(p,pin=None):
 p=Path(p);st=p.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,'single regular file '+str(p))
 b=p.read_bytes();after=p.lstat();mode=stat.S_IMODE(st.st_mode)
 need((st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns)==
  (after.st_dev,after.st_ino,after.st_size,after.st_mode,after.st_mtime_ns,after.st_ctime_ns),'stable whole input')
 need(len(b)==st.st_size and (pin is None or sha(b)==pin),'whole input hash '+str(p))
 row=dict(path=str(p),bytes=len(b),mode=mode,sha256=sha(b))
 need(str(p) not in originals or originals[str(p)]==row,'single input identity')
 originals[str(p)]=row;data.setdefault(sha(b),b);return b
def output(relative,b,source=None):
 p=P/'payload'/relative;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 mode='100755' if source is not None and originals[str(source)]['mode']&0o111 else '100644'
 return dict(path=relative,mode=mode,type='blob',bytes=len(b),sha256=sha(b),git_blob_sha=gitblob(b),
  local_path=str(p),source_path=None if source is None else str(source))
def actual(receipt,job,stdout_size):
 x=json.loads(read(receipt));s=x['authoritative_status'];log=x['complete_log']
 need(s['job_id']==job and s['state']=='succeeded' and type(s['exit_code']) is int and s['exit_code']==0,'real successful source terminal')
 need(all(s[k] is True for k in ('audit_recorded','output_complete','output_durable','terminal_publication_confirmed'))
  and all(s[k] is False for k in ('timed_out','cancelled','automatic_retry')),'actual complete durable terminal')
 for name,size in (('stdout',stdout_size),('stderr',0)):
  row=log[name];raw=row['text'].encode();need(row['eof'] is True and row['offset']==0 and row['next_offset']==row['size']==len(raw)==size,'complete actual '+name)
  need(bytes.fromhex(row['bytes_hex'])==raw and s['log_bytes'][name]['stored']==s['log_bytes'][name]['seen']==size
   and s['log_synced'][name] is True and s['log_truncated'][name] is False and s['log_errors'][name] is None,'exact complete actual '+name)
 return s
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'pure isolated source packager')
controller_locks=[]
def artifact(p):
 if re.fullmatch(r'\.hepta-lock-[0-9a-f]{24}',p.name):
  st=p.lstat()
  need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and st.st_size==0 and not st.st_mode&0o111,
   'only exact empty ordinary controller lock is outside source census')
  controller_locks.append(str(p));return False
 return True
P.mkdir(exist_ok=False);rows=[]
contract_raw=read(S/'template-contract.json',CONTRACT);contract=json.loads(contract_raw)
need(contract['candidate_native_sha256'] is None and contract['baseline_preparation_sha256'] is None,'source templates remain unbound')
owned=set(contract['inputs'])|{'template-contract.json'}
need(len(owned)==17 and {p.name for p in S.iterdir() if artifact(p)}==owned,'exact whole production census')
for name in sorted(owned):
 p=S/name;b=read(p,CONTRACT if name=='template-contract.json' else contract['inputs'][name])
 rows.append(output(p.relative_to(R).as_posix(),b,p))
for path,row in json.loads(read(A/'complete-inputs.json')).items():
 b=read(path,row['sha256']);need(len(b)==row['bytes'] and originals[path]['mode']==row['mode'],'whole94 input and mode')
for name,row in json.loads(read(C/'complete-inputs.json')).items():
 b=read(S/name,row['sha256']);need(len(b)==row['bytes'],'whole53 input')
a=json.loads(read(A/'report.json'));c=json.loads(read(C/'report.json'))
need(a['status']=='PASS_SOURCE_ONLY_94_ORIGINAL_AND_COMPLETE_OWNER_REFUSALS' and
 a['original_refusals']==10 and a['additional_domain_refusals']==52 and a['full_owner_and_actual_request_refusals']==32
 and a['complete_template_file_inverses']==2 and a['native_executed'] is False and a['actual206_baseline_bound'] is False,'actual94 source-only result')
need(c['status']=='PASS_RESOURCE_BINDER_COMPLETE_SOURCE_INVERSES_AND_REFUSALS_ONLY' and c['refusal_count']==53
 and c['complete_owned_inputs']==16 and c['all_inputs_unchanged'] is True and c['whole_binder_parent_inverse'] is True
 and c['actual_native_image_bound'] is False and c['actual206_baseline_bound'] is False,'actual53 source-only result')
actual(A/'root-actual-process-receipt.json','1a2625ad4f7-10ced-5bc8',660)
actual(C/'root-actual-process-receipt.json','1a2626a4a4a-10ced-5c26',766)
for dirname,root in (('owner94',A),('binder53',C)):
 for p in sorted(root.rglob('*')):
  if p.is_dir() or not artifact(p):continue
  b=read(p);rows.append(output(E+'/'+dirname+'/'+p.relative_to(root).as_posix(),b,p))
extras={
 'owner_domain_controls.py':B/'continuation-inputs/original35-resource-template-controls1173-v1.py',
 'binder_controls.py':B/'continuation-inputs/original35-resource-binder-controls1173-v1.py',
 'physical-independent-review.json':B/'original35-1173-marker-physical-independent-review-v1.json',
 'pack_publication.py':Path(__file__).resolve(),
}
for name,p in extras.items():rows.append(output(E+'/'+name,read(p),p))
need(sha(read(extras['physical-independent-review.json']))=='31167881f727cb4cd22921090a60360c52147ac879f135d8f057eebbdc5f2897','whole independent same-owner review')
members=sorted(originals.values(),key=lambda x:x['path']);members_raw=enc(members)
archive=io.BytesIO()
with tarfile.open(fileobj=archive,mode='w',format=tarfile.PAX_FORMAT) as tf:
 for name,b in [('complete-members.json',members_raw)]+[('sha256/'+h,b) for h,b in sorted(data.items())]:
  t=tarfile.TarInfo(name);t.size=len(b);t.mode=0o600;t.mtime=0;t.uid=t.gid=0;t.uname=t.gname=''
  tf.addfile(t,io.BytesIO(b))
packed=lzma.compress(archive.getvalue(),preset=6)
need(len(packed)<9_000_000,'one bounded complete physical evidence archive')
decoded=lzma.decompress(packed);need(decoded==archive.getvalue(),'whole archive compression inverse')
with tarfile.open(fileobj=io.BytesIO(decoded),mode='r:') as tf:
 names=tf.getnames();need(len(names)==len(set(names))==len(data)+1,'unique complete content archive')
 need(tf.extractfile('complete-members.json').read()==members_raw,'whole member index')
 for row in members:
  b=tf.extractfile('sha256/'+row['sha256']).read();need(len(b)==row['bytes'] and sha(b)==row['sha256']
   and b==read(row['path'],row['sha256']) and originals[row['path']]['mode']==row['mode'],'all original bytes and modes roundtrip')
rows.append(output(E+'/complete-members.json',members_raw))
archive_row=output(E+'/complete-originals.tar.xz',packed);rows.append(archive_row)
index=dict(schema='heptatorch.resource1173.complete-source-evidence-archive.v1',archive=dict(path=archive_row['path'],
 bytes=len(packed),sha256=sha(packed),git_blob_sha=gitblob(packed)),members=len(members),
 original_bytes=sum(x['bytes'] for x in members),content_objects=len(data),members_sha256=sha(members_raw),
 all_original_bytes_and_modes_roundtrip=True,native_executed=False,all_originals_retained=True)
rows.append(output(E+'/archive-index.json',enc(index)))
readme=(
 '# Source-only resource admission for activation1173\n\n'
 'The17 production files and all inputs/outputs of the94 Owner/domain controls and53 binding controls are included. '
 'Both processes actually exited0, with660/766 stdout bytes, zero stderr and complete durable EOF. '
 'The independent review reads the complete physical Owner/root implementation.\n\n'
 'The archive contains'+str(len(members))+' complete original files ('+str(index['original_bytes'])+' bytes), '
 'deduplicated into'+str(len(data))+' content objects. complete-members.json preserves every original path, size, mode and SHA256. '
 'All bytes were read back against their originals. These are source and synthetic-predicate checks only.\n\n'
 'No native image or fresh206 baseline is bound by this publication. The unique1173 cold pair, full206 preparation, '
 'resource/dtype binding, final Owner reader, F64 execution and original35 execution remain separate required gates. '
 'No original numeric predicate, resource budget or acceptance denominator is changed. '
 'The full PyTorch target remains2590 native declarations /688 derivative declarations /17 system contracts, with0/0/0 closures.\n'
).encode()
rows.append(output(E+'/README.md',readme))
for path,row in list(originals.items()):read(path,row['sha256'])
manifest=dict(schema='heptatorch.source-publication.v1',status='PASS_PACKAGED_COMPLETE_SOURCE_ONLY_NO_NATIVE_EXECUTION',
 source_sha256=contract['candidate_source_sha256'],template_contract_sha256=CONTRACT,production_files=17,
 files=len(rows),source_refusals=[10,52,32,53],all_inputs_unchanged=True,archive=index,entries=rows,
 ignored_empty_controller_lock_paths=sorted(set(controller_locks)),
 native_executed=False,actual_native_image_bound=False,actual206_baseline_bound=False,numerical_qualification_transferred=False)
(P/'publication-manifest.json').write_bytes(enc(manifest))
(P/'complete-members.json').write_bytes(members_raw)
(P/'tree-entries.json').write_bytes(enc([dict(path=x['path'],mode=x['mode'],type='blob',sha=x['git_blob_sha']) for x in rows]))
(P/'binary-transport.json').write_bytes(enc(dict(path=archive_row['local_path'],sha256=sha(packed),bytes=len(packed),git_blob_sha=gitblob(packed))))
print(json.dumps(dict(status=manifest['status'],files=len(rows),production_files=17,originals=len(members),
 original_bytes=index['original_bytes'],content_objects=len(data),archive_bytes=len(packed),archive_sha256=sha(packed),
 manifest_sha256=sha((P/'publication-manifest.json').read_bytes())),sort_keys=True),flush=True)
