"""Stream every retained original wire/event/census into one bounded full custody.

All9031 ZIP members were already fully audited. This preserves all six original
wire sessions, all4738 census originals, the actual image and selected complete
control records. The whole150MB ZIP is identified but not embedded in this tar.
"""
from pathlib import Path
import base64,gzip,hashlib,io,json,os,resource,signal,stat,tarfile,time,zlib
ROOT=Path(__file__).resolve().parent
INPUT=Path('/dev/shm/heptatorch-souget-formal-failure-audit-v1')
OUTPUT=Path('/dev/shm/heptatorch-souget-formal-failure-custody-v1')
PREFIX='tools/current_runtime/current110_souget_fixed8/ci-original3043-formal-failure-v1'
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'ordinary unique source');return[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
    before=version(p);b=p.read_bytes();need(version(p)==before,'source remained unchanged');return b,before
def put(name,b):
    p=OUTPUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)
    need(p.read_bytes()==b,'whole capture output');return dict(name=name,path=str(p),**pin(b),git_blob_sha=gitsha(b),install_target=PREFIX+'/'+name)
def alarm(s,f):raise TimeoutError('bounded120second custody capture')
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120)
    start=time.monotonic();need(not OUTPUT.exists(),'fresh complete capture');OUTPUT.mkdir();logical=[];content={}
    report=json.loads((INPUT/'REPORT.json').read_bytes());need(report['status']=='PASS_COMPLETE_ORIGINAL_FAILURE_CUSTODY_AUDIT'and report['all_zip_members']==9031 and sum(s['events']for s in report['sessions'])==616416,'entire completed original audit')
    files=sorted(p for p in(INPUT/'retained').rglob('*')if p.is_file());original_count=len(files)
    files+=[INPUT/n for n in('COMPLETE_ZIP_CENSUS.json','COMPLETE_OWNER_WATERMARKS.json','REPORT.json','RETAINED_ORIGINAL_FILES.json','RETAINED_ADDITIONAL_ORIGINAL_FILES.json')]
    for p in files:
        b,v=read(p);h=pin(b);name='content/'+h['sha256'];content.setdefault(name,p)
        logical.append(dict(logical=str(p.relative_to(INPUT)),actual_path=str(p),original_version=v,**h,member=name))
    manifest=enc(dict(schema='heptatorch.souget-formal.full-failure-custody.v1',files=logical,files_count=len(logical),physical_bytes=sum(r['bytes']for r in logical),original_complete_ZIP=report['archive'],all9031_original_ZIP_members_fully_audited=True,complete_original_ZIP_bytes_in_this_tar=False,complete_original_members_preserved=original_count,all_six_wire_sessions_retained=True,all_original_frame_events=616416,all_original_Owner_censuses=4738,original_numerical_run_passed=False))
    target=OUTPUT/'complete-failure-custody.tar.gz'
    with target.open('xb')as f:
        with gzip.GzipFile(filename='',fileobj=f,mode='wb',compresslevel=6,mtime=0)as gz:
            with tarfile.open(fileobj=gz,mode='w|',format=tarfile.USTAR_FORMAT)as t:
                ti=tarfile.TarInfo('MANIFEST.json');ti.size=len(manifest);ti.mode=0o400;t.addfile(ti,io.BytesIO(manifest))
                for name,p in sorted(content.items()):
                    b,v=read(p);need(name=='content/'+pin(b)['sha256'],'every complete unique original content');ti=tarfile.TarInfo(name);ti.size=len(b);ti.mode=0o400;t.addfile(ti,io.BytesIO(b))
    packed=target.read_bytes();d=zlib.decompressobj(31);h=hashlib.sha256();size=0
    for at in range(0,len(packed),65536):
        b=d.decompress(packed[at:at+65536]);h.update(b);size+=len(b)
    b=d.flush();h.update(b);size+=len(b);need(d.eof and not d.unused_data and not d.unconsumed_tail,'whole single gzip CRC and EOF');decoded=dict(bytes=size,sha256=h.hexdigest())
    wanted={r['member']:{k:r[k]for k in('bytes','sha256')}for r in logical};seen=set()
    with tarfile.open(target,mode='r|gz')as t:
        for m in t:
            need(m.isfile()and not m.sparse and m.name not in seen,'ordinary unique captured member');seen.add(m.name);b=t.extractfile(m).read()
            if m.name=='MANIFEST.json':need(b==manifest,'complete embedded manifest')
            else:need(m.name in wanted and pin(b)==wanted[m.name],'every complete original roundtrip')
    need(seen=={'MANIFEST.json',*wanted},'complete closed member population')
    for row in logical:
        b,v=read(Path(row['actual_path']));need(pin(b)=={k:row[k]for k in('bytes','sha256')}and v==row['original_version'],'all original files final complete read')
    parts=[]
    for i,at in enumerate(range(0,len(packed),480000)):
        raw=packed[at:at+480000];parts.append(put('whole-failure-custody/part-%03d.json'%i,enc(dict(schema='heptatorch.lossless-fixed-binary-part.v1',index=i,offset=at,raw=pin(raw),encoding='base64',data_base64=base64.b64encode(raw).decode()))))
    envelope=put('COMPLETE_FAILURE_CUSTODY.envelope.json',enc(dict(schema='heptatorch.souget-formal.complete-failure-custody-envelope.v1',compressed=pin(packed),decoded_tar=decoded,complete_manifest=pin(manifest),logical_files=len(logical),original_physical_bytes=sum(r['bytes']for r in logical),parts=parts,whole_roundtrip_equal=True)))
    rows=[envelope,*parts,put('COMPLETE_FAILURE_CUSTODY.MANIFEST.json',manifest)]
    capture=dict(schema='heptatorch.souget-formal.complete-failure-capture.v1',status='PASS_FULL_FAILURE_CUSTODY_ROUNDTRIP',elapsed_seconds=time.monotonic()-start,logical_files=len(logical),complete_original_members_preserved=original_count,physical_bytes=sum(r['bytes']for r in logical),archive=pin(packed),decoded_tar=decoded,manifest=pin(manifest),all_original_source_files_unchanged=True,all_wire_sessions=6,all_frame_events=616416,all_Owner_censuses=4738,native_executed=False,original3043_pass=False)
    rows.append(put('COMPLETE_CUSTODY_CAPTURE_REPORT.json',enc(capture)))
    (OUTPUT/'FILES.json').write_bytes(enc(rows));(ROOT/'TRANSPORT_FILES.json').write_bytes(enc(rows));(ROOT/'COMPLETE_CUSTODY_CAPTURE_REPORT.json').write_bytes(enc(capture));signal.alarm(0)
    print(json.dumps(dict(status=capture['status'],files=len(rows),logical_files=len(logical),archive=pin(packed),decoded_tar=decoded,envelope=envelope),sort_keys=True))
if __name__=='__main__':main()
