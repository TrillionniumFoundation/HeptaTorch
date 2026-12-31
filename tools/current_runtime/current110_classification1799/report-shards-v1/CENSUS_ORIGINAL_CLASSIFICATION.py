#!/usr/bin/env python3
import gzip, hashlib, json, os, stat, time, zipfile
from pathlib import Path, PurePosixPath
ROOT=Path('/tmp/heptatorch-classification1799-run52918443892')
OUTPUT=Path('/tmp/heptatorch-classification1799-shards-v1/historical-evidence')
EXPECTED={'complete.zip':(79945722,'d46967aafd187d70e5dce54da837367f9c5f7970bdc0f82099e545bfb6d81ac4'),
          'references.zip':(41072322,'9232ae9393b2550ef96ffdd14e052e516d12df2429d9e4b23e334109c8243e87')}
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def ver(p):s=p.stat();return [getattr(s,n)for n in FIELDS]
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
    assert path.read_bytes()==raw
    return pin(raw)
OUTPUT.mkdir(mode=0o700,exist_ok=False)
reports=[];started=time.monotonic()
for filename,wanted in EXPECTED.items():
    archive=ROOT/filename;before=ver(archive);initial=archive.read_bytes();assert (len(initial),hashlib.sha256(initial).hexdigest())==wanted
    del initial
    rows={};selected={};bound=0
    with zipfile.ZipFile(archive)as z:
        names=z.namelist();assert len(names)==len(set(names))
        for item in z.infolist():
            name=item.filename;path=PurePosixPath(name)
            assert not path.is_absolute()and'..'not in path.parts and path.as_posix()==name.rstrip('/')
            assert not stat.S_ISLNK((item.external_attr>>16)&0xffff)
            h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(item.file_size).encode()+b'\x00');size=0
            with z.open(item)as f:
                while True:
                    block=f.read(1048576)
                    if not block:break
                    size+=len(block);h.update(block);g.update(block)
            assert size==item.file_size
            rows[name]={'bytes':size,'sha256':h.hexdigest(),'git_blob_sha':g.hexdigest(),
                        'crc32':item.CRC,'compressed_bytes':item.compress_size,'full_EOF_and_CRC_read':True}
            bound+=size
            assert bound<=1073741824
            base=path.name.lower()
            if base in {'report.json','readback.json','start.json','process.json','execution_args.json',
                        'observed_limits.json','complete_numerical_outputs.json','complete_preparation.json',
                        'complete_original_generic_preflight.json'}:
                raw=z.read(item);assert pin(raw)=={k:rows[name][k]for k in('bytes','sha256')}
                selected[name]=save(OUTPUT/filename.removesuffix('.zip')/'originals'/name,raw)
        numeric=[]
        if filename=='complete.zip':
            captured=json.loads(z.read('READBACK.json'))
            for name,row in captured['complete_files'].items():
                actual=rows['native-root/'+name]
                assert all(actual[k]==row[k]for k in('bytes','sha256'))
            assert len(captured['complete_files'])==36261
            index=json.loads(z.read('native-root/classification1799/COMPLETE_NUMERICAL_OUTPUTS.json'))
            for name,row in index['files'].items():
                actual=rows['native-root/classification1799/actual-numerical/'+name]
                capture=captured['complete_files']['classification1799/actual-numerical/'+name]
                assert all(actual[k]==row[k]for k in('bytes','sha256'))
                assert capture['original_version'][:7]==row['version']
                numeric.append(actual['bytes'])
            assert len(numeric)==35697 and sum(numeric)==55374791
    final=archive.read_bytes();assert (len(final),hashlib.sha256(final).hexdigest())==wanted and ver(archive)==before
    del final
    report={'schema':'heptatorch.classification1799.complete-failed-artifact-census.v1',
            'original_run':52918443892,'archive_name':filename,'archive':{'bytes':wanted[0],'sha256':wanted[1]},
            'archive_version':before,'all_members':rows,'member_count':len(rows),'member_bytes':bound,
            'selected_verbatim_originals':selected,'selected_original_count':len(selected),
            'all_original_native_capture_pins_verified':filename=='complete.zip',
            'all_numerical_file_bytes_verified':len(numeric),'numerical_bytes_verified':sum(numeric),
            'all_member_EOF_CRC_SHA256_GitSHA1_verified':True,'archive_final_physical_version_unchanged':True,
            'historical_run_status_rewritten':False,'new_native_execution':False,'new_pipeline_qualification':None}
    raw=enc(report);report_pin=save(OUTPUT/(filename+'.census.json'),raw)
    packed=gzip.compress(raw,compresslevel=9,mtime=0);assert gzip.decompress(packed)==raw
    packed_pin=save(OUTPUT/(filename+'.census.json.gz'),packed)
    reports.append({'archive':filename,'members':len(rows),'bytes':bound,'selected':len(selected),
                    'report':report_pin,'gzip':packed_pin})
save(OUTPUT/'SUMMARY.json',enc({'status':'PASS_ALL_ORIGINAL_ARCHIVE_MEMBERS_READ_ONLY','artifacts':reports,
    'elapsed_seconds':time.monotonic()-started,'historical_pipeline_remains_failed':True,'new_native_execution':False}))
print(json.dumps(reports,sort_keys=True),flush=True)
