"""Export complete original35 reports and invoke the fixed all-member preserver once."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import stat
import sys

ROOT=Path('/tmp/heptatorch-generator131-lookup-remaining35-c10d-v1')
EXPORT=Path('/tmp/heptatorch-generator131-lookup-remaining35-export-c10d-v1')
ARCHIVE=Path('/tmp/heptatorch-generator131-lookup-remaining35-preserved-c10d-v1')
HELPER=Path('/tmp/heptatorch-family-monitor-v5-preserve-c10d-v1.py')
HELPER_SHA='42f7a10ef8929a7b4d7487582c36e6c82cb5b6058851b367fd8dc32a2a397564'
ARCHIVE_NAME='HeptaTorch_Generator131_LookupRemaining35_CompleteOriginals_v1.zip'
REPORTS=('report.json','oracle24-worker/report.json','oracle24-pure/report.json',
         'native11-worker/report.json','native11-pure/report.json')

def need(ok,message):
    if not ok: raise ValueError(message)
def pin(path):
    h=hashlib.sha256(); n=0
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):
            h.update(block); n+=len(block)
    return dict(bytes=n,sha256=h.hexdigest())
def physical(path):
    s=path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'regular single-link source')
    return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mtime_ns=s.st_mtime_ns,
                ctime_ns=s.st_ctime_ns,mode=stat.S_IMODE(s.st_mode))
def save(path,obj):
    with path.open('x',encoding='utf-8') as f:
        json.dump(obj,f,sort_keys=True,indent=2,allow_nan=False); f.write('\n')
        f.flush(); os.fsync(f.fileno())

need(ROOT.resolve(strict=True)==ROOT,'original root is canonical')
need(EXPORT.resolve()==EXPORT and ARCHIVE.resolve()==ARCHIVE and not EXPORT.exists()
     and not ARCHIVE.exists(),'two independent new preservation outputs')
need(not EXPORT.is_relative_to(ROOT) and not ARCHIVE.is_relative_to(ROOT),'original root remains read-only')
need(shutil.disk_usage('/tmp').free>20*(1<<30),'original twenty GiB floor')
hp=physical(HELPER); helper=HELPER.read_bytes()
need(len(helper)==6109 and hashlib.sha256(helper).hexdigest()==HELPER_SHA,'entire fixed original preserver')
EXPORT.mkdir()
(EXPORT/'preserve-and-export.py').write_bytes(RAW_SOURCE)
(EXPORT/'fixed-preserver.py').write_bytes(helper)
report=ROOT/'results-v1/report.json'
rp=physical(report)
need((rp['device'],rp['inode'],rp['bytes'],rp['mtime_ns'],rp['ctime_ns'])==
     (2050,38814486,31289919,1797528218237642117,1797528218237642117),
     'same complete final report observed before preservation')
with report.open('r',encoding='utf-8') as f: final=json.load(f)
need(final['status']=='PASS_ALL_ORIGINAL35_AND_BOTH_COMPLETE_PURE_READERS'
     and type(final['cases']) is int and final['cases']==35
     and type(final['frames']) is int and final['frames']==4012
     and final['error'] is None and final['complete_private_before_after_equal'] is True
     and final['native_executed'] is True and final['Torch_executed'] is True
     and final['all_inputs_unchanged'] is True and len(final['processes'])==4
     and set(final['groups'])=={'oracle24','native11'},'actual complete original35 result')
need(final['full_original131_qualified'] is False and final['full_pytorch_rewrite_complete'] is False
     and final['complete_cold_build_qualified'] is False,'original qualification limits')
for terminal in final['processes']:
    need(terminal['exit_code']==0 and terminal['started'] is True
         and terminal['stdout_EOF'] is True and terminal['stderr_EOF'] is True
         and terminal['stderr_bytes']==0 and terminal['forced_cleanup'] is False
         and terminal['cleanup_errors']==[] and terminal['running_descendants_after_cleanup']==[],
         'all four complete original worker/pure terminals')
exports=[]
for relative in REPORTS:
    path=ROOT/'results-v1'/relative
    before=physical(path); original=pin(path)
    with path.open('r',encoding='utf-8') as f: value=json.load(f)
    if relative!='report.json':
        group,kind=relative.split('/')[0].rsplit('-',1)
        need(group in ('oracle24','native11') and kind in ('worker','pure'),'exact report population')
        expected='PASS_ORIGINAL_'+group.upper() if kind=='worker' else 'PASS_COMPLETE_ORIGINAL_'+group.upper()+'_PURE_REPLAY'
        need(value['status']==expected and type(value['cases']) is int
             and value['cases']==(24 if group=='oracle24' else 11)
             and value['frames']==final['groups'][group]['frames']
             and value['complete_Owner_endpoints']==final['groups'][group]['complete_Owner_endpoints']
             and final['groups'][group][kind]==original,'entire original group report binding')
        if kind=='pure':
            need(value['native_executed'] is False and value['Torch_executed'] is False
                 and value['processes_started']==0,'complete independent pure reader does not execute native')
    target=EXPORT/(relative.replace('/','--')+'.gz')
    with path.open('rb') as src,target.open('xb') as dst:
        with gzip.GzipFile(filename='',mode='wb',compresslevel=6,mtime=0,fileobj=dst) as z:
            for block in iter(lambda:src.read(1<<20),b''): z.write(block)
        dst.flush(); os.fsync(dst.fileno())
    h=hashlib.sha256(); n=0
    with gzip.open(target,'rb') as z:
        for block in iter(lambda:z.read(1<<20),b''):
            h.update(block); n+=len(block)
    need(dict(bytes=n,sha256=h.hexdigest())==original,'complete gzip raw SHA/CRC through EOF')
    need(physical(path)==before and pin(path)==original,'all original report bytes and identity unchanged')
    exports.append(dict(original_path=str(path),relative=relative,physical=before,original=original,
                        compressed=dict(path=str(target),**pin(target))))
    del value
before=ROOT/'results-v1/complete-private-before.json'
after=ROOT/'results-v1/complete-private-after.json'
need(pin(before)==pin(after),'both complete actual private custody reports match')
summary=dict(schema='heptatorch.generator35.actual-complete-report-export.v1',
    status='PASS_ALL_FIVE_COMPLETE_REPORTS_GZIP_READBACK',
    original_job_id='1a285014eff-774e-29b2',original_status=final['status'],cases=final['cases'],
    frames=final['frames'],complete_Owner_endpoints=final['complete_Owner_endpoints'],
    groups=final['groups'],private_custody=pin(before),processes=final['processes'],
    exports=exports,original_source_preserver=dict(bytes=len(helper),sha256=HELPER_SHA),
    native_executed_by_exporter=False,Torch_executed_by_exporter=False,
    full_original131_qualified=False,full_pytorch_rewrite_complete=False)
save(EXPORT/'report-export-readback.json',summary)
print(json.dumps(dict(status=summary['status'],cases=35,frames=4012,
    exports=[dict(relative=r['relative'],original=r['original'],compressed=r['compressed']) for r in exports]),
    sort_keys=True),flush=True)
need(physical(HELPER)==hp and HELPER.read_bytes()==helper,'fixed preserver unchanged')
sys.argv=[str(HELPER),'--output',str(ARCHIVE),'--archive-name',ARCHIVE_NAME,'--root','original35='+str(ROOT)]
runpy.run_path(str(HELPER),run_name='__main__')
need(physical(HELPER)==hp and HELPER.read_bytes()==helper,'fixed preserver unchanged after archive')
with (ARCHIVE/'readback.json').open('r') as f: archived=json.load(f)
need(archived['status']=='PASS_ALL_MEMBERS_SHA_MODE_CRC_EOF_AND_UNCHANGED_INPUTS',
     'entire original35 raw archive completed')
save(EXPORT/'complete-preservation-result.json',dict(
    schema='heptatorch.generator35.complete-preservation.v1',
    status='PASS_REPORT_EXPORT_AND_ALL_ORIGINAL_ROOT_MEMBERS',
    report_export=pin(EXPORT/'report-export-readback.json'),archive_readback=pin(ARCHIVE/'readback.json'),
    archive=archived['archive'],original_files=archived['original_files'],original_bytes=archived['original_bytes'],
    numerical_task_restarted=False,no_original_outcome_reclassified=True,full_pytorch_rewrite_complete=False))
