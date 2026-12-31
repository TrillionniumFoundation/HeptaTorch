"""Retain every existing bounded diagnostic attempt; do not rerun a native child."""
import base64,collections,gzip,hashlib,io,json,lzma,struct,tarfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=Path('/dev/shm/heptatorch-numeric-highwater-custody-v2')
PREFIX='tools/current_runtime/current110_query_journal_bulk_io/highwater-diagnostics-v1'
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(p):
    s=p.stat();return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def frames(b,magic):
    rows=[];at=0
    while at<len(b):
        need(at+16<=len(b) and b[at:at+8]==magic,'complete original transport envelope')
        n=struct.unpack_from('<Q',b,at+8)[0];end=at+16+n
        need(end<=len(b),'complete original framed record');rows.append(b[at:end]);at=end
    need(at==len(b),'whole framed stream consumed');return rows
def put(name,b):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)
    need(p.read_bytes()==b,'complete retained UTF8 transport')
    return dict(name=name,path=str(p),install_target=PREFIX+'/'+name,**pin(b),git_blob_sha=gitsha(b))
def main():
    need(not OUT.exists(),'fresh custody directory');OUT.mkdir();sources=[];audits=[]
    for v in (1,2,3):
        p=Path('/tmp/heptatorch-numeric-highwater-v10-v'+str(v))
        r=json.loads((p/'REPORT.json').read_bytes());t=json.loads((p/'native/transport.json').read_bytes())
        need(r['status']=='FAIL_FIXED_WATERMARK_DIAGNOSTIC' and r['target']=='v10','all three retained attempts failed and ran v10 only')
        req=frames((p/'native/requests.frames.bin').read_bytes(),b'HTOWNR01');res=frames((p/'native/responses.frames.bin').read_bytes(),b'HTOWNS01')
        ee=[json.loads(x)for x in (p/'native/frames.jsonl').read_bytes().splitlines()]
        need(len(req)==len(ee)==t['attempted_frames'] and len(res)==t['completed_frames'],'all attempted/completed frames accounted')
        for i,e in enumerate(ee):
            need(e['frame']==i+1 and e['request']==pin(req[i]),'whole actual request bound to every original event')
            if i<len(res):need(e['response']==pin(res[i]),'whole actual response bound to every original event')
            else:need('transport_error'in e and 'response'not in e,'unanswered request remains an actual transport failure')
        for n in ('requests.frames.bin','responses.frames.bin','frames.jsonl'):
            need(t[n]==pin((p/'native'/n).read_bytes()),'complete terminal stream pin')
        timing_raw=(p/'COMPLETE_TIMING_EVENTS.jsonl').read_bytes();need(r['complete_timing_events']==pin(timing_raw),'all recorded timing events retained')
        timings=[json.loads(x)for x in timing_raw.splitlines()];need(len(timings)==r['actual_frame_events'],'recorded timing population')
        totals=collections.defaultdict(lambda:dict(frames=0,wall_nanoseconds=0,user_ticks=0,system_ticks=0))
        for e in timings:
            need(e['request']==pin(req[e['frame']-1][16:]),'every timing request bound to complete native frame')
            need(e['cpu_before']['start_ticks']==e['cpu_after']['start_ticks'],'one observed native incarnation per timing')
            for k in ('user','system'):need(e[k+'_ticks']==e['cpu_after'][k+'_ticks']-e['cpu_before'][k+'_ticks'],'exact observed native clock subtraction')
            z=totals[(e['phase'],e['key'])];z['frames']+=1
            for k in ('wall_nanoseconds','user_ticks','system_ticks'):z[k]+=e[k]
        owner_checks=[]
        for o in r['owners']:
            f=p/Path(o['compressed']['path']).name;packed=f.read_bytes();need(pin(packed)=={k:o['compressed'][k]for k in('bytes','sha256')},'complete compressed Owner pin')
            d=lzma.LZMADecompressor();raw=d.decompress(packed);need(d.eof and not d.unused_data and pin(raw)==o['whole_owner'],'whole original Owner bytes and complete LZMA EOF')
            need(struct.unpack_from('<Q',raw,8)[0]==o['next_node'],'actual retained historical descriptor watermark')
            owner_checks.append(dict(label=o['label'],frame=o['frame'],next_node=o['next_node'],whole_owner=pin(raw)))
        for f in sorted(x for x in p.rglob('*')if x.is_file()):sources.append(('attempt-v'+str(v)+'/'+f.relative_to(p).as_posix(),f))
        audits.append(dict(attempt=v,status=r['status'],error=r['error'],wall_seconds=r['elapsed_seconds'],child_user_seconds=r['child_user_seconds'],child_system_seconds=r['child_system_seconds'],
                           recorded_timing_events=len(timings),attempted_frames=len(req),completed_frames=len(res),groups_completed=len(r['groups']),terminal=t,owners=owner_checks,
                           complete_action_totals=[dict(phase=key[0],action=key[1],**val)for key,val in sorted(totals.items())]))
    probe=Path('/tmp/heptatorch-highwater-limit-probe-v1')
    for f in sorted(x for x in probe.rglob('*')if x.is_file()):sources.append(('limit-probe/'+f.relative_to(probe).as_posix(),f))
    local_names=['ACTUAL_CHILD_LIMIT_PROBE.json','COMPLETE_HIGHWATER_CONTROLLER_DERIVATION.json','COMPLETE_HIGHWATER_V2_TO_V3_DERIVATION.json','PROFILE_HIGHWATER.py','PROFILE_HIGHWATER_V2.py','PROFILE_HIGHWATER_V3.py','FREEZE_COMPLETE_HIGHWATER.py','FREEZE_COMPLETE_HIGHWATER_V2.py','COMPLETE_CUSTODY_READER_CORRECTION.json','README.md']
    for n in local_names:sources.append(('controllers/'+n,ROOT/n))
    deps=Path('/workspace/heptatorch-getw-fixed8-v1/profile-inputs')
    for n in ('_native.py','owner_observer.py','owner_client.py'):sources.append(('original-dependencies/'+n,deps/n))
    report=dict(schema='heptatorch.highwater.complete-actual-failure-audit.v1',status='PASS_CUSTODY_OF_THREE_FAILED_DIAGNOSTICS',attempts=audits,
                all_native_targets='v10 baseline only; so_uget candidate was never executed in these high-water attempts',
                independent_original3043=False,original3043_qualification=None,all_requested_watermarks_completed=False,
                measured_child_CPU_limit_anomaly=dict(attempt=2,requested_seconds=60,observed_seconds=71.810797,
                    actual_zero_frame_probe='parent and actual native child both inherited RLIMIT_CPU [60,60] and RLIMIT_AS [4294967296,4294967296]',cause='not established'),
                attempted_correction=dict(attempt=3,observed_native_tick_guard_seconds=59,observed_child_CPU_seconds=59.462121,groups_completed=15,watermarks_completed=[128,1024,2048],watermark3886_completed=False),
                journal_save_restore_dynamic_counts='not instrumented; not inferred from successful query counts',
                timing_scope='recorded per-frame wall and own-child clock ticks only; no extrapolation to original3043')
    report_raw=enc(report);(ROOT/'ACTUAL_COMPLETE_FAILURE_AUDIT.json').write_bytes(report_raw);sources.append(('audit/ACTUAL_COMPLETE_FAILURE_AUDIT.json',ROOT/'ACTUAL_COMPLETE_FAILURE_AUDIT.json'))
    logical=[];content={}
    for name,p in sources:
        before=version(p);b=p.read_bytes();need(before==version(p),'same whole original file version');h=pin(b);member='content/'+h['sha256'];content[member]=b
        logical.append(dict(logical=name,actual_path=str(p),original_version=before,**h,member=member))
    manifest=enc(dict(schema='heptatorch.highwater.complete-actual-custody.v1',logical_files=logical,files_count=len(logical),physical_bytes=sum(r['bytes']for r in logical),full_native_binary_included=False,native_binary_bound_by_existing_original_v10_custody=True))
    archive=io.BytesIO()
    with tarfile.open(fileobj=archive,mode='w',format=tarfile.USTAR_FORMAT)as tar:
        for name,b in [('MANIFEST.json',manifest),*sorted(content.items())]:
            info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o644;info.uid=info.gid=info.mtime=0;tar.addfile(info,io.BytesIO(b))
    decoded=archive.getvalue();packed=gzip.compress(decoded,compresslevel=6,mtime=0);need(gzip.decompress(packed)==decoded,'complete gzip inverse')
    with tarfile.open(fileobj=io.BytesIO(decoded),mode='r:')as tar:
        need(set(tar.getnames())=={'MANIFEST.json',*content},'complete tar member population')
        need(tar.extractfile('MANIFEST.json').read()==manifest,'complete custody manifest')
        for r in logical:need(pin(tar.extractfile(r['member']).read())=={k:r[k]for k in('bytes','sha256')},'every complete logical original file')
    (OUT/'complete-highwater-custody.tar.gz').write_bytes(packed);parts=[]
    for i,at in enumerate(range(0,len(packed),480000)):
        raw=packed[at:at+480000];parts.append(put('whole-custody/part-%03d.json'%i,enc(dict(schema='heptatorch.lossless-fixed-binary-part.v1',index=i,offset=at,raw=pin(raw),encoding='base64',data_base64=base64.b64encode(raw).decode()))))
    envelope=put('COMPLETE_HIGHWATER_CUSTODY.envelope.json',enc(dict(schema='heptatorch.highwater.complete-actual-custody-envelope.v1',compressed=pin(packed),decoded_tar=pin(decoded),complete_manifest=pin(manifest),logical_files=len(logical),parts=parts,whole_roundtrip_equal=True)))
    rows=[envelope,*parts]
    for n in [*local_names,'ACTUAL_COMPLETE_FAILURE_AUDIT.json']:rows.append(put(n,(ROOT/n).read_bytes()))
    (ROOT/'TRANSPORT_FILES.json').write_bytes(enc(rows));(OUT/'FILES.json').write_bytes(enc(rows))
    print(json.dumps(dict(status=report['status'],files=len(rows),logical_files=len(logical),archive=pin(packed),decoded_tar=pin(decoded),envelope=envelope),sort_keys=True))
if __name__=='__main__':main()
