import gzip,hashlib,io,json,pathlib,tarfile,zipfile
ROOT=pathlib.Path(__file__).resolve().parent
ARCHIVE=ROOT/'HeptaTorch_BF16Layout2934_Special4_DirectViewNaNFailure_CompleteOriginals_v1.zip'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def need(v,m):
    if not v:raise AssertionError(m)
raw=ARCHIVE.read_bytes();need(pin(raw)=={'bytes':321830,'sha256':'1bf277e0971fc2bc852d20d7eedbb740496cdb5c5d84386f3616b9e8d57f6d10'},'whole exact archive')
with zipfile.ZipFile(io.BytesIO(raw))as z:
    need(len(z.infolist())==3 and len(set(z.namelist()))==3,'exact three unique ZIP members')
    parts={n:z.read(n)for n in z.namelist()}
verification=json.loads(next(b for n,b in parts.items()if n.endswith('.verification.json')))
tgz=next(b for n,b in parts.items()if n.endswith('.tar.gz'))
mgz=next(b for n,b in parts.items()if n.endswith('.manifest.jsonl.gz'))
need(pin(tgz)=={k:verification['archive'][k]for k in ['bytes','sha256']},'whole tar gzip identity')
need(pin(mgz)=={k:verification['manifest'][k]for k in ['bytes','sha256']},'whole manifest gzip identity')
expected=[json.loads(line)for line in gzip.decompress(mgz).splitlines()]
observed=[];files={}
with gzip.GzipFile(fileobj=io.BytesIO(tgz))as stream:
    with tarfile.open(fileobj=stream,mode='r|')as t:
        for member in t:
            need(not pathlib.PurePosixPath(member.name).is_absolute() and '..'not in pathlib.PurePosixPath(member.name).parts,'bounded member path')
            row={'mode':member.mode,'path':member.name}
            if member.isdir():row['type']='directory'
            elif member.isfile():
                b=t.extractfile(member).read();need(len(b)==member.size and member.name not in files,'complete unique file')
                row.update(type='file',**pin(b));files[member.name]=b
            elif member.issym():row.update(type='symlink',target=member.linkname)
            else:raise AssertionError('unsupported archive member type')
            observed.append(row)
    while stream.read(1<<20):pass
need(observed==expected,'entire tar path/type/bytes/mode/link/SHA manifest')
need(len(observed)==verification['entries']==212 and len(files)==verification['files']==191 and sum(map(len,files.values()))==verification['original_bytes']==1220274,'full original scope')
def obj(p):return json.loads(files[p])
report=obj('actual-native-v1/actual/report.json')
need(pin(files['actual-native-v1/actual/report.json'])=={'bytes':4569,'sha256':'fb3975a3ba76bcf3b7231382c2c05c2cb0a233c3ecd02239fce384429e4c3028'},'actual failed report exact')
need(report['cases']==3 and report['planned_cases']==4 and len(report['failures'])==1 and report['failures'][0]['case']['id']=='d6-rank6-general-map-special-direct_view','frozen failure remains failure')
need(obj('actual-native-v1/build-binding-before.json')==obj('actual-native-v1/build-binding-after.json'),'complete original before/after build binder equality')
rows=obj('actual-native-v1/actual/owner-snapshots.json');owners={}
for row in rows:
    need(owners.setdefault(row['sha256'],row['bytes'])==row['bytes'],'unique Owner length')
prefix='actual-native-v1/actual/owners/'
need({n for n in files if n.startswith(prefix)}=={prefix+h+'.bin.gz'for h in owners},'exact all Owner CAS members')
unique_bytes=0
for h,size in owners.items():
    digest=hashlib.sha256();total=0
    with gzip.GzipFile(fileobj=io.BytesIO(files[prefix+h+'.bin.gz']))as stream:
        while b:=stream.read(1<<20):digest.update(b);total+=len(b)
    need(total==size and digest.hexdigest()==h,'entire actual Owner bytes gzip CRC/EOF/length/SHA')
    unique_bytes+=total
need(len(rows)==515 and len(owners)==124 and sum(row['bytes']for row in rows)==357201264,'all original Owner observations')
need(report['frames']==141 and report['owner_snapshots']==515,'original complete counter join')
ref='failure-preservation-custody/reference-and-fixture-originals/fixed-reference/actual/report.json'
need(pin(files[ref])=={'bytes':119419,'sha256':'5f7e07c1bb9aeba9f47f224b43ad94eb7761aa1d5d603a5cb5476afb91489dfa'},'whole original fixed Torch reference')
terminal=obj('failure-preservation-custody/native_status_raw.json');read=obj('failure-preservation-custody/native_read_raw.json')
need(terminal['job_id']==read['job_id']=='1a28696d607-774e-3b01' and terminal['state']=='failed'and terminal['exit_code']==1 and not terminal['timed_out']and not terminal['cancelled']and terminal['output_complete']and terminal['output_durable'],'actual unique native failure')
for channel in ['stdout','stderr']:
    r=read[channel];b=bytes.fromhex(r['bytes_hex']);need(r['offset']==0 and r['eof']and r['size']==r['next_offset']==len(b)and b.decode()==r['text'],'complete actual H process streams')
result={'status':'PASS_COMPLETE_2934_FAILED_SPECIAL4_ARCHIVE_READBACK_ONLY','archive':pin(raw),'entries':len(observed),'files':len(files),'original_bytes':sum(map(len,files.values())),'native_job':terminal['job_id'],'native_exit_code':1,'native_gate_status':report['status'],'completed_cases':3,'planned_cases':4,'frames':141,'owner_observations':515,'unique_owners':124,'owner_logical_bytes':357201264,'complete_unique_owner_bytes':unique_bytes,'all_archive_and_owner_SHA_CRC_EOF_modes':True,'complete_before_after_build_binding_equal':True,'new_numerical_execution':False,'runtime_qualification_added':False}
(ROOT/'failure-archive-readback.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps(result,sort_keys=True))
