import base64, hashlib, json, stat, zipfile
from pathlib import Path

OLD=Path('/workspace/scratch/c10d27f434b9/heptatorch-noalias-pair-reader-c10d-v1')
HERE=Path(__file__).resolve().parent
OUT=HERE/'publication-v1'
OUT.mkdir()
RESTORE=HERE/'restored-v2'
P='reports/portable_f64_factory3485_noalias_cold_v1/isolated-pair-reader-v2/'
T='reports/portable_f64_factory3485_noalias_cold_v1/unchanged-single-bind-timing-v2/'

def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def js(obj):return (json.dumps(obj,sort_keys=True,indent=2)+'\n').encode()
files={}
def add(path,raw,mode='100644'):
    assert path not in files
    files[path]={'path':path,'bytes':len(raw),'sha256':sha(raw),'git_blob_sha1':git(raw),'mode':mode,'content':base64.b64encode(raw).decode(),'encoding':'base64'}
def addfile(path,local):add(path,local.read_bytes())

old={x['path']:x for x in json.loads((OLD/'minimal-upload.json').read_bytes())}
for item in json.loads((OLD/'publication-v2/upload.json').read_bytes()):
    path=item['path'];raw=base64.b64decode(item['content'],validate=True)
    if path in old:
        if raw==base64.b64decode(old[path]['content'],validate=True):continue
        assert path==P+'README.md'
        path=P+'complete-evidence/README.md'
    add(path,raw,item['mode'])
for name in ['publish_prepare.py','publish_prepare_v2.py','archive-v1-failure.json','publication-v2.stdout','publication-v2.stderr']:
    addfile(P+'complete-evidence/'+name,OLD/name)

members={}
for base,label in [(OLD/'timing6178-evidence','original-process-records'),(OLD/'timing6178-report-chunks','original-report-transport'),(OLD/'timing6178-preserved-chunks','preserved-transport')]:
    for path in sorted(base.rglob('*')):
        if path.is_file():members[label+'/'+str(path.relative_to(base))]=path
for name in ['all-call-timings.json','report.json','executed-timing.py','preservation.json','offhost-readback.json']:
    members['restored/'+name]=RESTORE/name
for name in ['timing-v1.py','timing-v2.py','timing-v2-inverse.json','derive-timing-v2.py','preserve-timing.py','readback_timings.py']:
    members['source/'+name]=OLD/name
for name in ['readback_timings_v2.py','readback-script-inverse.json','readback-v1-failure.json']:
    members['source/'+name]=HERE/name
manifest=[]
archive=OUT/'complete-originals.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name,path in sorted(members.items()):
        before=path.stat();raw=path.read_bytes();after=path.stat()
        assert all(getattr(before,k)==getattr(after,k) for k in ['st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns']) and before.st_nlink==1
        info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.create_system=3;info.external_attr=before.st_mode<<16;info.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(info,raw)
        manifest.append({'path':name,'bytes':len(raw),'sha256':sha(raw),'git_blob_sha1':git(raw),'mode':stat.S_IMODE(before.st_mode)})
with zipfile.ZipFile(archive) as z:
    assert z.namelist()==[r['path'] for r in manifest] and z.testzip() is None
    for item in manifest:
        raw=z.read(item['path']);assert len(raw)==item['bytes'] and sha(raw)==item['sha256'] and git(raw)==item['git_blob_sha1']
        assert stat.S_IMODE(z.getinfo(item['path']).external_attr>>16)==item['mode']
raw=archive.read_bytes();assert raw[-22:-18]==b'PK\x05\x06'
parts=[]
for i,start in enumerate(range(0,len(raw),524288)):
    path=T+'complete-originals.zip.part-%03d'%i;block=raw[start:start+524288];add(path,block)
    parts.append({k:v for k,v in files[path].items() if k not in ['content','encoding']})
add(T+'complete-originals-manifest.json',js({'schema':'heptatorch.noalias3485.complete-timing-originals-archive.v1','archive':{'bytes':len(raw),'sha256':sha(raw),'git_blob_sha1':git(raw)},'parts':parts,'members':manifest,'all_members_complete_crc_sha_mode_and_eof_verified':True}))
for name in ['report.json.gz','preservation.json','offhost-readback.json']:
    addfile(T+name,RESTORE/name)
for name in ['timing-v1.py','timing-v2.py','timing-v2-inverse.json','derive-timing-v2.py','preserve-timing.py','readback_timings.py']:
    addfile(T+'source/'+name,OLD/name)
for name in ['readback_timings_v2.py','readback-script-inverse.json','readback-v1-failure.json']:
    addfile(T+'source/'+name,HERE/name)
for path in sorted((OLD/'timing6178-evidence').iterdir()):
    addfile(T+'original-process-records/'+path.name,path)
timing=json.loads((RESTORE/'report.json').read_bytes())
calls=json.loads((RESTORE/'all-call-timings.json').read_bytes())
def short(entry):return {k:v for k,v in entry.items() if k!='calls'}
summary={'schema':'heptatorch.noalias3485.complete-timing-observations.v1','status':'ACTUAL_UNCHANGED_SINGLE_BIND_DIAGNOSTIC_ONLY','original_job_id':'1a28a7317e0-774e-6178','original_pair605d_result':'TIMED_OUT_EXIT124','call_entries':calls['entry_count'],'repeated_code_objects_preserved':calls['repeated_filename_and_line_code_objects_preserved'],'measured_binding_elapsed_seconds':timing['measured_binding_elapsed_seconds'],'complete_binding_result_save_seconds':timing['complete_binding_result_save_seconds'],'total_elapsed_seconds':timing['total_elapsed_seconds'],'complete_reproduced_original_binding':timing['complete_reproduced_original_binding'],'complete_addaudithook_builtin_entries':timing['complete_addaudithook_builtin_entries'],'largest_self_time_entries':[short(e) for e in sorted(calls['entries'],key=lambda x:x['inlinetime'],reverse=True)[:20]],'four_bind_duration_not_inferred_from_profile':True,'pair_qualified':False,'source_reader_reexecuted_during_transport':False,'compiler_executed':False,'native_executed':False,'Torch_executed':False}
add(T+'observations.json',js(summary))
add(T+'README.md',b'# Complete unchanged single-bind timing evidence\n\nThe original pair 605d timed out at the unchanged 1200-second deadline. This directory preserves the separate 6178 diagnostic: exactly one unchanged original binding invocation, profiled under 4 GiB and one CPU, exited successfully. Its complete canonical binding result exactly reproduces the original A result. It grants no pair, profile or numerical qualification.\n\nAll 5,264 cProfile code-object entries and every recorded callee remain in the complete archive, together with the full original timing report, original requests, launches, authoritative terminals, stdout/stderr, source and fixed-version transport records. The archive manifest describes every decoded member and all split compressed bytes. The separate 6268 job only compressed and compared existing original files; no source reader was rerun.\n\nThe measured binding interval was 458.8335843109526 seconds under cProfile, followed by 18.316258380189538 seconds for the complete 288,169,229-byte canonical result. Profiling overhead and process lifetime differ from the future isolated four-reader run; these numbers are not substituted for that run. All original 96 product comparisons and the aggregate 1200-second / 4-GiB limits remain required.\n\nA local off-host duplicate write encountered ENOSPC. Its original script, error record and partial-output history remain preserved; a distinct output on tmpfs completed all three original-file decompression, CRC, EOF and whole-byte checks. This transport failure is not relabeled as a remote reader failure.\n')
addfile(T+'source/prepare-evidence-increment.py',Path(__file__))
(OUT/'upload.json').write_bytes(js(list(files.values())))
(OUT/'publication-manifest.json').write_bytes(js([{k:v for k,v in x.items() if k not in ['content','encoding']} for x in files.values()]))
print(json.dumps({'files':len(files),'bytes':sum(x['bytes'] for x in files.values()),'timing_archive_bytes':len(raw),'timing_archive_sha256':sha(raw),'timing_original_members':len(manifest),'timing_decoded_member_bytes':sum(x['bytes'] for x in manifest)},sort_keys=True))
