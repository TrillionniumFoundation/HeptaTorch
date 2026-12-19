import gzip,hashlib,io,json,pathlib,stat,tarfile
R=pathlib.Path('/run/heptatorch-public-storage-reduction8-v1');O=R/'complete-primary-v1';O.mkdir(exist_ok=False)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
records={};data={}
groups=['reference-source-v1','reference-source-actual-v1','request-preparation-v1','native-source-v1','native-source-v2','native-source-actual-v2','native-actual-v1','pure-actual-v1','semantic-review-v1']
for group in groups:
 for p in sorted((R/group).rglob('*')):
  if p.is_dir():continue
  a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink();b=p.read_bytes();z=p.lstat()
  assert all(getattr(a,k)==getattr(z,k)for k in ('st_dev','st_ino','st_mode','st_size','st_nlink','st_mtime_ns','st_ctime_ns'))
  n=p.relative_to(R).as_posix();records[n]=dict(pin(b),mode=stat.S_IMODE(a.st_mode));data[n]=b
n=json.loads(data['native-actual-v1/report.json']);p=json.loads(data['pure-actual-v1/report.json'])
assert n['status']==p['status']=='FAIL'and n['rows']==p['rows']and n['differences']==p['differences']
assert n['cases']==p['cases']==8 and n['passed']==p['passed']==6 and n['failed']==p['failed']==2
assert n['frames']==p['frames']==240 and n['fields_compared']==p['fields_compared']==312
assert len(n['differences'])==2 and [x['case']for x in n['differences']]==[6,7]
assert all(x['node']=='loss'and x['field']=='storage_hex'and x['actual'][:8]==x['expected'][:8]for x in n['differences'])
for row in n['rows']:
 prefix='native-actual-v1/case-%03d/'%row['index'];receipt=json.loads(data[prefix+'transport.json'])
 assert json.loads(data[prefix+'result.json'])==row and row['process']==receipt
 assert receipt['started']and receipt['exit_code']==0 and receipt['stdout_EOF']and receipt['stderr_EOF']and not receipt['forced_cleanup']
 for name,w in receipt['streams'].items():assert pin(data[prefix+name])==w
 assert not data[prefix+'stderr.bin']and not data[prefix+'stdout.tail.bin']
manifest={'schema':'heptatorch.storage8.complete-primary-originals.v1','files':records,'native_report':pin(data['native-actual-v1/report.json']),'pure_report':pin(data['pure-actual-v1/report.json']),'scope':'Full local8 native/raw replay/source and immutable small reference originals. Remote full13MB before/after custody is in a separate archive, not claimed present here.','strict_status':'FAIL','cases':8,'passed':6,'failed':2,'fields':312,'differences':n['differences'],'full_results_equal':True}
mb=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode();stream=io.BytesIO()
with tarfile.open(fileobj=stream,mode='w',format=tarfile.USTAR_FORMAT)as t:
 for name,b,m in [('archive-manifest.json',mb,0o644)]+[(name,data[name],records[name]['mode'])for name in sorted(records)]:
  q=tarfile.TarInfo(name);q.size=len(b);q.mode=m;q.uid=q.gid=0;q.mtime=0;t.addfile(q,io.BytesIO(b))
whole=stream.getvalue();z=gzip.compress(whole,compresslevel=9,mtime=0)
(O/'complete-source-native-pure.tar.gz').write_bytes(z);(O/'archive-manifest.json').write_bytes(mb)
for name,w in records.items():assert pin((R/name).read_bytes())=={k:w[k]for k in ('bytes','sha256')}and stat.S_IMODE((R/name).stat().st_mode)==w['mode']
report={'status':'PASS_PRESERVATION_OF_STORAGE8_STRICT_FAIL','archive':pin(z),'tar':pin(whole),'members':len(records)+1,'files':len(records),'native_report':manifest['native_report'],'pure_report':manifest['pure_report'],'strict_cases':8,'passed':6,'failed':2,'fields':312,'exact_fields':310,'frames':240,'full_native_pure_results_equal':True,'all_originals_unchanged':True}
(O/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report))
