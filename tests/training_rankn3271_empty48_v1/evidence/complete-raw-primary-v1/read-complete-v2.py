from pathlib import Path,PurePosixPath
import gzip,hashlib,io,json,lzma,os,tarfile,time
ROOT=Path('/tmp/HeptaTorch-empty3271-complete-primary-v1')
ARCHIVE=ROOT/'complete-native-and-pure.tar.gz'
EXPECTED=dict(bytes=2781501,sha256='8e6359ef7b2c144b4b47385fc1e6c1d0e3377653e1fe706b7671e22a63cc890f')
TAR=dict(bytes=16599040,sha256='b159945a0faf01bd049ec916d33290bd2e8a6af959165636e13c0a2b409ce7d0')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(p):
 s=p.stat();assert p.is_file() and not p.is_symlink() and s.st_nlink==1
 return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,mode=s.st_mode&0o7777)
def put(p,b):
 if p.exists():assert p.read_bytes()==b
 else:
  with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def no_duplicates(pairs):
 d={}
 for k,v in pairs:assert k not in d,k;d[k]=v
 return d
def loads(b):return json.loads(b,object_pairs_hook=no_duplicates)
started=time.monotonic();before=ident(ARCHIVE)
s=os.statvfs(ROOT);assert s.f_bavail*s.f_frsize>=512<<20
b=ARCHIVE.read_bytes();assert pin(b)==EXPECTED
raw=gzip.decompress(b);assert pin(raw)==TAR
ledger=loads((ROOT/'transfer-ledger.json').read_bytes());assert ledger['complete'] and ledger['complete_prefix_bytes']==len(b) and len(ledger['complete_ranges'])==43
offset=0
for r in ledger['complete_ranges']:
 assert r['offset']==offset and r['version']==ledger['expected_version'] and r['size']==len(b)
 end=r['next_offset'];assert end>offset and end-offset<=65536
 assert hashlib.sha256(b[offset:end]).hexdigest()==r['chunk_sha256'] and r['eof']==(end==len(b));offset=end
assert offset==len(b)
payload={};modes={}
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as t:
 members=t.getmembers();assert len(members)==1841
 for m in members:
  p=PurePosixPath(m.name)
  assert m.isfile() and not m.issym() and not m.islnk() and not m.linkname
  assert m.name and '\x00' not in m.name and '\\' not in m.name
  assert not p.is_absolute() and p.as_posix()==m.name and all(x not in ('','..','.') for x in p.parts)
  assert m.name not in payload and m.mode==0o644 and m.size<=32<<20
  value=t.extractfile(m).read();assert len(value)==m.size
  payload[m.name]=value;modes[m.name]=m.mode
manifest_raw=payload['archive-manifest.json'];manifest=loads(manifest_raw)
assert manifest['schema']=='heptatorch.empty3271.complete-raw-archive.v1'
assert manifest['case_directories']==48 and manifest['native_and_pure_complete_results_equal'] is True
assert len(manifest['files'])==1840 and set(manifest['files'])==set(payload)-{'archive-manifest.json'}
for name,expected in manifest['files'].items():assert pin(payload[name])==expected,name
case_names={name.split('/')[2] for name in payload if name.startswith('native/execution/case-')}
assert case_names=={'case-%02d'%i for i in range(48)}
owner_cas=[]
for name,data in payload.items():
 if name.endswith('.owner.xz'):
  value=lzma.decompress(data);assert len(value)<=32<<20
  assert hashlib.sha256(value).hexdigest()==PurePosixPath(name).name[:-len('.owner.xz')],name
  owner_cas.append(dict(path=name,compressed=pin(data),uncompressed=pin(value)))
native_raw=payload['native/execution/report.json'];pure_raw=payload['pure/execution/report.json']
assert pin(native_raw)==dict(bytes=1174273,sha256='e36267821e0490cf205519412dc024de1ba2d689d33fe2fabe8eff231a3bd24f')
assert pin(pure_raw)==dict(bytes=1174290,sha256='13766efa53796102115958017d1b18b04e7b92c18257450e754664b5b5a3b5c9')
n=loads(native_raw);p=loads(pure_raw)
differences={k:dict(native=n.get(k),pure=p.get(k)) for k in set(n)|set(p) if n.get(k)!=p.get(k)}
assert differences==dict(schema=dict(native='heptatorch.f64-empty-sgd48.native.v1',pure='heptatorch.f64-empty-sgd48.replay.v1'),status=dict(native='PASS_48_NATIVE_F64_EMPTY_SGD',pure='PASS_48_NATIVE_F64_EMPTY_SGD_FULL_RAW_REPLAY'),mode=dict(native='native',pure='replay'),native_executed_here=dict(native=True,pure=False))
mode_edits=[(b'"schema": "heptatorch.f64-empty-sgd48.replay.v1"',b'"schema": "heptatorch.f64-empty-sgd48.native.v1"'),(b'"status": "PASS_48_NATIVE_F64_EMPTY_SGD_FULL_RAW_REPLAY"',b'"status": "PASS_48_NATIVE_F64_EMPTY_SGD"'),(b'"mode": "replay"',b'"mode": "native"'),(b'"native_executed_here": false',b'"native_executed_here": true')]
restored=pure_raw
for old,new in mode_edits:assert restored.count(old)==1;restored=restored.replace(old,new)
assert restored==native_raw
assert n['cases']==n['sessions']==48 and n['failed_cases']==0 and len(n['results'])==48 and n['results']==p['results']
assert n['frames']==2736 and n['owner_reads']==7248 and n['mapping_reads']==1152 and n['prefix_rollbacks']==336 and n['stale_capability_rejections']==96 and n['actual_sgd_calls']==144 and n['actual_backward_calls']==0
assert n['native_sha256']=='6acae82ef12e0151621cf2bd1f37bfbbe4a999eab2e51323441900f173cbf571' and n['source_sha256']=='88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55'
assert n['all_frames_and_Owner_bytes_preserved'] and n['every_SGD_complete_Owner_bytes_and_non_Owner_mappings_preserved'] and n['source_reference_and_cold_inputs_unchanged']
assert not n['Torch_executed_here'] and not n['full_pytorch_rewrite_complete']
case_rows=[]
for i,result in enumerate(n['results']):
 r=result['result'];assert r['id']==i and r['status']=='PASS_EMPTY_GRADIENT_SGD_CASE' and r['terminal_all8_live_tables_and_complete_descriptors_checked'] and r['every_successful_SGD_all_Owner_bytes_and_non_Owner_mappings_unchanged']
 assert not r['expected_numerical_values_or_layouts_calculated_by_host']
 prefix='native/execution/case-%02d/'%i;names=[k for k in payload if k.startswith(prefix)]
 assert len(names)==38 and prefix+'all-frame-endpoints.json' in names and prefix+'finish.json' in names
 case_rows.append(dict(index=i,id=r['id'],status=r['status'],transport=result['transport'],archived_raw_files=len(names),full_native_pure_record_equal=result==p['results'][i]))
proof_files={}
for name in ('complete-cold-before.json','complete-cold-after.json','complete-reference-before.json'):
 assert payload['native/execution/'+name]==payload['pure/execution/'+name]
 proof_files[name]=pin(payload['native/execution/'+name])
assert payload['native/execution/complete-cold-before.json']==payload['native/execution/complete-cold-after.json']
after=ident(ARCHIVE);assert before==after and pin(ARCHIVE.read_bytes())==EXPECTED
report=dict(schema='heptatorch.empty3271.complete-primary-readback.v1',status='PASS_COMPLETE_ARCHIVE_1841_MEMBERS_ALL48_NATIVE_PURE_RECORDS',archive=EXPECTED,uncompressed_tar=TAR,archive_manifest=pin(manifest_raw),archive_member_count=1841,complete_pinned_file_count=1840,raw_case_directories=48,all_pinned_members_equal=True,no_duplicate_or_escaping_names=True,all_members_regular=True,archive_header_mode=0o644,original_source_modes_not_asserted_from_normalized_archive_headers=True,owner_CAS_complete_readback=owner_cas,whole_reports=dict(native=pin(native_raw),pure=pin(pure_raw),only_four_mode_fields_differ=differences,whole_original_native_bytes_recovered_after_four_exact_edits=pin(restored)),cases=case_rows,complete_cold_and_reference_proofs=proof_files,frames=2736,owner_reads=7248,mapping_reads=1152,successful_prefix_rollbacks=336,stale_capability_rejections=96,actual_sgd_calls=144,archive_physical_before=before,archive_physical_after=after,all_43_transfer_ranges_checked=True,original_H_physical_identities_not_rebased=True,reference_recollected=False,native_or_Torch_executed_here=False,Library_saved=False,elapsed_seconds=time.monotonic()-started)
put(ROOT/'archive-manifest.json',manifest_raw)
put(ROOT/'complete-readback.json',(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
print(json.dumps(dict(status=report['status'],archive=EXPECTED,members=1841,cases=48,owner_CAS=len(owner_cas),report=pin((ROOT/'complete-readback.json').read_bytes()),elapsed_seconds=report['elapsed_seconds']),sort_keys=True))
