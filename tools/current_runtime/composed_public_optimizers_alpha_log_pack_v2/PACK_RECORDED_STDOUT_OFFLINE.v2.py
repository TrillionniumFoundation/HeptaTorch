#!/usr/bin/env python3
"""Run only the future record/pack codec on complete, fixed, historical bytes."""
import argparse,contextlib,hashlib,importlib.util,json,os,resource,signal,sys,time
from pathlib import Path

FIXTURE=(32015,'587e5ab4d3084598f47ddece7e2c178997e31ff310237fe90c91e7647a6318bb')
READER=(21395,'02af473633e1d12a64925ad0e0f16d6e783e34c57bf471deab06d6b1a494dd1a')
EMITTER=(13214,'7cfe51adb880a14f04dcdcd736eccf49130cfc0e5a330a814498362ce44b8c24')

def need(v,m):
    if not v:raise AssertionError(m)

def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}

def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def load(path,name,expected):
    raw=path.read_bytes();need((len(raw),pin(raw)['sha256'])==expected,'exact complete prepared source')
    module=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path))
    exec(compile(raw,str(path),'exec'),module.__dict__)
    return module

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--inputs',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args();start=time.monotonic();c0=resource.getrusage(resource.RUSAGE_SELF)
    need(resource.getrlimit(resource.RLIMIT_CPU)==(30,30) and resource.getrlimit(resource.RLIMIT_AS)==(268435456,268435456) and os.getpriority(os.PRIO_PROCESS,0)==19,'original30CPU45wall256MiB nice19')
    signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('offline-pack45wall')));signal.alarm(45)
    raw_input=a.inputs.read_bytes();need((len(raw_input),pin(raw_input)['sha256'])==FIXTURE,'whole predeclared offline input manifest')
    inputs=json.loads(raw_input)
    r=load(Path(inputs['roles']['reader']['path']),'independent_log_reader',READER)
    snapshots={};identities={}
    for name,row in inputs['roles'].items():
        raw,identity=r.whole(Path(row['path']),max(16777216,row['bytes']))
        need(all(pin(raw)[k]==row[k]for k in('bytes','sha256','git_blob_sha')),'complete fixed role '+name)
        snapshots[name]=raw;identities[name]=identity
    original_snapshots=[]
    for row in inputs['originals']:
        raw,identity=r.whole(Path(row['path']),row['bytes'])
        need(all(pin(raw)[k]==row[k]for k in('bytes','sha256','git_blob_sha')),'complete fixed original '+row['role'])
        original_snapshots.append((row,raw,identity))
    need(len(original_snapshots)==67 and sum(len(b)for _,b,_ in original_snapshots)==2292257,'all67 old originals and exact decoded bytes')
    job=snapshots['original_job_log'];old=snapshots['original_stdout']
    job_rows=r.record_lines(job,r.V1,github_log=True)
    extracted=b''.join(job[loc['record_begin']:loc['line_end']]for _,loc in job_rows)
    need(extracted==old and len(job_rows)==277,'whole historical stdout equals all277 anchored job-log records')
    m=load(Path(inputs['roles']['new_emitter']['path']),'prepared_future_emitter_no_main',EMITTER)
    need(m.CAP==8388608 and m.CHUNK==24576 and tuple(m.ALLOWLIST)==r.ALLOWLIST,'complete66 source allowlist and unchanged8MiB')
    rows=r.record_lines(old,r.V1)
    for record,_ in rows:m.record(record['record'],{key:value for key,value in record.items()if key!='record'})
    need(b''.join(m.TRANSCRIPT)==old and m.TRANSCRIPT_BYTES==len(old),'new record serializer reproduces complete old stdout exactly')
    a.output.mkdir(parents=True,exist_ok=False)
    pack_path=a.output/'PACKED_LOG.txt'
    with pack_path.open('x',encoding='utf-8',newline='\n')as stream:
        with contextlib.redirect_stdout(stream):m.flush_pack(c0,start)
        stream.flush();os.fsync(stream.fileno())
    packed,packed_identity=r.whole(pack_path,r.LOG_CAP)
    files=[{'role':row['role'],**pin(raw),'old_current_physical_decimal_strings':identity}for row,raw,identity in original_snapshots]
    for name,row in inputs['roles'].items():
        need(r.whole(Path(row['path']),row['bytes'])==(snapshots[name],identities[name]),'complete original control/input unchanged '+name)
    for row,raw,identity in original_snapshots:
        need(r.whole(Path(row['path']),row['bytes'])==(raw,identity),'complete old original unchanged '+row['role'])
    need(a.inputs.read_bytes()==raw_input,'complete fixed manifest final reread')
    c1=resource.getrusage(resource.RUSAGE_SELF);cpu=(c1.ru_utime-c0.ru_utime)+(c1.ru_stime-c0.ru_stime);wall=time.monotonic()-start
    need(cpu<=30 and wall<=45,'complete observed offline codec limits')
    report={'schema':'heptatorch.full65.log-pack.actual-offline-producer.v2','status':'PASS_EXACT_OLD_STDOUT_COMPRESSED_ONLY',
            'inputs':pin(raw_input),'original_stdout':pin(old),'original_job_log':pin(job),'original_job_BOM_hex':job[:3].hex(),
            'job_log_record_count':len(job_rows),'serializer_records':len(rows),'packed_log':pin(packed),
            'packed_log_physical_decimal_strings':packed_identity,'ratio':len(packed)/len(old),'bytes_saved':len(old)-len(packed),
            'originals':files,'original_originals_unchanged':True,'original_workflow_manifest_TRIGGER_unchanged':True,
            'CPU_seconds':cpu,'wall_seconds':wall,'limits':inputs['declared_limits'],
            'future_emitter_main_executed':False,'future_record_and_flush_pack_executed':True,
            'native_or_Torch_or_CI_executed':False,'GitHub_one_minute_cat_retested':False,'qualification_inherited':False}
    r.create(a.output/'REPORT.json',enc(report));signal.alarm(0)
    print(json.dumps({'status':report['status'],'original_stdout':pin(old),'packed_log':pin(packed),'ratio':report['ratio'],'CPU_seconds':cpu,'wall_seconds':wall},sort_keys=True));return 0

if __name__=='__main__':raise SystemExit(main())
