#!/usr/bin/env python3
"""Preserve complete normal observations and the full new-production build."""
import base64
import hashlib
import io
import json
from pathlib import Path
import stat
import zipfile

ROOT=Path('/tmp/HeptaTorch-rmsprop-defaultF64-H-v1')
OUT=ROOT/'public-evidence-v1'
PREFIX='reports/owned_rmsprop_default3542_public_v1'
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'ordinary retained evidence '+str(path))
    raw=path.read_bytes();z=path.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable retained evidence')
    return raw
def js(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    actual=json.loads(read(ROOT/'public-compare-observed-v1/comparison/report.json'))
    need(actual['status']=='PASS_ALL_PUBLIC_EXACT_AND_TRANSCRIPTS' and actual['difference_count']==0 and
         actual['cases']==31 and actual['cycles']==154 and actual['snapshots']==1740 and actual['frames']==7691 and
         actual['f32_words']==5488 and actual['f64_words']==16 and actual['metadata_fields']==19140 and
         actual['original_public_regression']['difference_count']==0 and actual['public_F64_scalar_step_qualified'],
         'complete actually supervised F32/F64 public qualification')
    OUT.mkdir(parents=True,exist_ok=False);files=OUT/'files';files.mkdir();records={};retained={}
    def add(name,raw,origin):
        target=files/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as f:f.write(raw)
        target.chmod(0o644);need(read(target)==raw,'whole evidence copy')
        records[name]=dict(**pin(raw),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),origin=origin)
    source_groups=[('public-reference-source-v2','reference'),('public-native-source-v1','native'),('public-compare-source-v1','comparison')]
    for directory,group in source_groups:
        for path in sorted((ROOT/directory).iterdir()):
            if path.is_file():add('tests/owned_rmsprop_default3542_public_v1/'+group+'/'+path.name,read(path),str(path))
    direct={
      'build/resource-report.json':'build-observed-v1/report.json',
      'build/paired-report.json':'build-observed-v1/build/report.json',
      'build/first-build.json':'build-observed-v1/build/native-first/build.json',
      'build/second-build.json':'build-observed-v1/build/native-second/build.json',
      'build/first-products.json':'build-observed-v1/build/native-first-products.json',
      'build/second-products.json':'build-observed-v1/build/native-second-products.json',
      'build/terminal.json':'build-observed-v1/control/terminal.json',
      'build/resource-samples.json':'build-observed-v1/control/resource-report.json',
      'build/source-admission.json':'build-observed-v1/build/source/source-admission.json',
      'reference-custody-report.json':'public-reference-observed-v2/report.json',
      'native-resource-report.json':'public-native-observed-v1/report.json',
      'native-terminal.json':'public-native-observed-v1/control/terminal.json',
      'native-resource-samples.json':'public-native-observed-v1/control/resource-report.json',
      'comparison-report.json':'public-compare-observed-v1/comparison/report.json',
      'comparison-terminal.json':'public-compare-observed-v1/terminal.json',
      'comparison-supervised-report.json':'public-compare-observed-v1/report.json'}
    for target,source in direct.items():add(PREFIX+'/'+target,read(ROOT/source),str(ROOT/source))
    job_ids={
        'build':'1a28970e369-774e-583e','reference':'1a2897c14ab-774e-58bb','native':'1a2897ba253-774e-58b6',
        'comparison':'1a2897f3c4f-774e-58d9'}
    jobs=Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs');job_report={}
    for label,job in job_ids.items():
        directory=jobs/job;exit_raw=read(directory/'exit.json');terminal=json.loads(exit_raw)
        need(terminal['job_id']==job and terminal['output_complete'] and terminal['output_durable'] and
             not terminal['timed_out'] and not terminal['cancelled'] and
             not any(terminal['log_errors'].values()) and not any(terminal['log_truncated'].values()) and
             all(terminal['log_synced'].values()),'complete authoritative durable job')
        need(terminal['exit_code']==0,'exact observed durable terminal')
        for name in ('exit.json','exit.witness.json','launch.json','request.json','stdout.log','stderr.log'):
            raw=read(directory/name);add(PREFIX+'/durable/'+label+'/'+name,raw,str(directory/name))
            if name.endswith('.log'):
                stream=name.split('.')[0];need(len(raw)==terminal['log_bytes'][stream]['stored']==terminal['log_bytes'][stream]['seen'],
                                               'entire authoritative durable stream')
        job_report[label]=dict(job_id=job,terminal=pin(exit_raw))
    fence=read(jobs/'1a289797d0e-774e-58a7/launch.json')
    need(pin(fence)==dict(bytes=820,sha256='8205436aed9e858c8d51e51a5487541fcbf843a0cabf5257eab44e57e1f04393'),
         'complete formal original launch retirement fence')
    add(PREFIX+'/durable/reference-original-fenced/launch.json',fence,str(jobs/'1a289797d0e-774e-58a7/launch.json'))
    job_report['reference-original-fenced']=dict(job_id='1a289797d0e-774e-58a7',fence=pin(fence),
        historical_execution_outcome='unknown',future_original_launch_fenced=True,original_request_not_replayed=True)
    scan_roots=('source','parent3532','build-observed-v1','public-reference-source-v2','public-reference-observed-v2',
                'public-native-source-v1','public-native-observed-v1','public-compare-source-v1','public-compare-observed-v1')
    for directory in scan_roots:
        for path in sorted((ROOT/directory).rglob('*')):
            if path.is_file():retained[str(path.relative_to(ROOT))]=dict(**pin(read(path)),mode=stat.S_IMODE(path.stat().st_mode))
    add(PREFIX+'/retained-artifacts.json',js(dict(schema='heptatorch.owned-rmsprop-default3542.retained-public-evidence.v1',
        root=str(ROOT),files=retained,file_count=len(retained),logical_bytes=sum(x['bytes'] for x in retained.values()),
        native_binary_source_and_both_fixed_custody_files_retained=True,durable_jobs=job_report)),str(ROOT))
    # Lossless portable public reports plus every actual request/response byte.
    # Large build products and installation custody stay retained above by whole identities.
    archive_files={}
    for directory in ('public-native-observed-v1','public-reference-observed-v2','public-compare-observed-v1'):
        for path in sorted((ROOT/directory).rglob('*')):
            if path.is_file() and path.name not in ('custody-before.json','custody-after.json'):
                archive_files[str(path.relative_to(ROOT))]=read(path)
    for directory in ('build-observed-v1/control','build-observed-v1/build/control'):
        for path in sorted((ROOT/directory).rglob('*')):
            if path.is_file():archive_files[str(path.relative_to(ROOT))]=read(path)
    for path in sorted((ROOT/'build-observed-v1').rglob('*')):
        if path.is_file() and (path.name.endswith(('.stdout','.stderr')) or path.name in ('runner.json','terminal.json')):
            archive_files[str(path.relative_to(ROOT))]=read(path)
    prior=Path('/tmp/HeptaTorch-rmsprop-public3532-H-v1')
    for name,want in (
        ('public-reference-observed-v1/reference.json',dict(bytes=964039,sha256='70e8eb5258bfb8dd07a468e3a860fd047a36502a1fe0e6458647e6a3b6967b0e')),
        ('public-native-observed-v1/native/report.json',dict(bytes=1003085,sha256='4a0abae8d71ad307154522a9a007f894c9aad15e060c604f54678545a50c30b2'))):
        raw=read(prior/name);need(pin(raw)==want,'entire original 29-case regression observation')
        archive_files['prior-public29/'+name]=raw
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for name,raw in sorted(archive_files.items()):
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o100644<<16;archive.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    zipped=stream.getvalue();encoded=base64.b64encode(zipped);parts=[]
    for start in range(0,len(encoded),60000):
        name=PREFIX+'/portable-observations/'+f'part-{start//60000:03d}.base64';raw=encoded[start:start+60000]
        add(name,raw,'lossless base64 of deterministic complete observation ZIP');parts.append(dict(path=name,**pin(raw)))
    archive_manifest=dict(schema='heptatorch.owned-rmsprop-default3542.portable-observations.v1',
        encoding='Concatenate the complete ordered base64 parts, decode once, then read ZIP entries.',
        zip=pin(zipped),base64=pin(encoded),parts=parts,files={name:pin(raw) for name,raw in sorted(archive_files.items())},
        file_count=len(archive_files),logical_bytes=sum(len(raw) for raw in archive_files.values()),
        original_raw_public_protocol_streams_complete=True,reference_and_native_observations_complete=True)
    add(PREFIX+'/portable-observations/manifest.json',js(archive_manifest),'complete original observations')
    # Re-read every original retained file after building the portable evidence.
    for name,want in retained.items():need(pin(read(ROOT/name))=={key:want[key] for key in ('bytes','sha256')},'all complete retained inputs unchanged')
    index=dict(schema='heptatorch.owned-rmsprop-default3542.public-evidence-staging.v1',files=records,
        file_count=len(records),bytes=sum(x['bytes'] for x in records.values()),retained_files=len(retained),
        portable_files=len(archive_files),portable_zip=pin(zipped),whole_inputs_unchanged=True)
    with (OUT/'file-index.json').open('xb') as f:f.write(js(index))
    print(json.dumps({k:index[k] for k in ('file_count','bytes','retained_files','portable_files','portable_zip','whole_inputs_unchanged')}),flush=True)
if __name__=='__main__':main()
