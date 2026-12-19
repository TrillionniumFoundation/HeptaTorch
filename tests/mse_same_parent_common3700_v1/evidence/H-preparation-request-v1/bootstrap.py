from pathlib import Path
import gzip,hashlib,json,os,stat,subprocess,sys,time,traceback,urllib.request
ROOT=Path('/tmp/HeptaTorch-mse-same-parent63-common3700-preparation-H-v1')
BUILD=Path('/tmp/HeptaTorch-combined-core3700-native-H-v1/native-sampled-v1')
COMMIT='c3f5517f2f62d36b1b1bc6abbf0569b5930d56a2'
BASE='tests/mse_same_parent_common3700_v1/'
COLD_JOB='1a28c0c6c7c-774e-6ea8'
SOURCE={'bytes':11900763,'sha256':'e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03'}
NATIVE={'bytes':13471744,'sha256':'020fe49aa06cf8374357cb3d828c7577bcdafe72866171805f3ac4c45a857ba6'}
PROOF={'bytes':1229792,'sha256':'9b30f13655ca869bf4db856da4503ae91a2cde6d4bcf6140d204d9de1b1f560b'}
SOURCE_ROWS=[{"path":"derive.py","bytes":7830,"sha256":"2e431ee063a56e2c5ee6a378de574fa631dbdc7e36151ce9280f8fa5fe63446d"},{"path":"source_check.py","bytes":5504,"sha256":"d6b9c0d6f98dcc8a359f5e02a8111e76d675db698e36f92b2b4f508d3744f5e6"},{"path":"prepare.py","bytes":7435,"sha256":"42b8414bd68e528ee6ad4ee28baebc7f7e8bf5606863ffe082b54c9df80c66a5"},{"path":"README.md","bytes":1177,"sha256":"241e32b9feeea2a253b63d66b20ddb191195caa5b410cc8fe8dcc7710edf2ec7"},{"path":"inputs-lock.json","bytes":1527,"sha256":"75a810b9e51515fb27a2c30cfdd818b3c5894cf14ae958d91083bca5dc86f290"},{"path":"source-lock.json","bytes":947,"sha256":"7510f884e8acd2faea2d755a1765ef9250cc88a965518e703dcc4d0c6ab936e6"}]
BUNDLES=[{"name":"original142-source.json.gz","compressed":{"bytes":356160,"sha256":"8ade94961002d0cbffffd660cf737b5008671b3095a9eec2e27b65c54d280615"},"raw":{"bytes":2600071,"sha256":"ccb5e362876162d8b14b5886d06e27d9b61af3eba2a12f6149f5d6c9c1c5e682"}},{"name":"joint37-source.json.gz","compressed":{"bytes":251473,"sha256":"2ee15295eda059bc887b631977de5e1e6dc648ba4ff0aa6508816faa679ee895"},"raw":{"bytes":1107007,"sha256":"6a8515502170779a8bb1cf390ee02f839726e7f43ac0a6ed77704cd6db943277"}}]
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary existing input')
    raw=p.read_bytes();z=p.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'whole stable input')
    return raw
def write(p,raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
    p.chmod(0o644);need(read(p)==raw,'complete created output readback')
def fetch(relative,wanted):
    url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/'+COMMIT+'/'+BASE+relative
    with urllib.request.urlopen(url,timeout=60) as response:raw=response.read(wanted['bytes']+1)
    need(pin(raw)==wanted,'whole immutable Git source '+relative);return raw
def materialize(folder,record):
    raw=fetch('evidence/source-inputs-v1/'+record['name'],record['compressed'])
    write(ROOT/'original-bundles'/record['name'],raw)
    decoded=gzip.decompress(raw);need(pin(decoded)==record['raw'],'complete gzip/raw source bundle')
    data=json.loads(decoded);need(len(data['files']) in (142,37),'complete original source bundle census')
    seen=set();rows=[]
    for f in data['files']:
        rel=Path(f['path']);need(not rel.is_absolute() and '..' not in rel.parts and rel.as_posix()==f['path'] and f['path'] not in seen,'complete ordinary unique source path')
        seen.add(f['path']);need(f['encoding']=='utf-8' and f['mode']==0o644,'complete source encoding and mode')
        b=f['content'].encode();wanted=dict(bytes=f['bytes'],sha256=f['sha256']);need(pin(b)==wanted,'every whole frozen source')
        write(folder/rel,b);rows.append(dict(path=f['path'],**wanted,mode=0o644))
    return dict(bundle=record,root=str(folder),files=rows)
def archive_cold():
    pair=json.loads(read(BUILD/'build/report.json'))
    need(pair['source']==SOURCE and pair['native']==NATIVE and pair['complete_products_identical'] and pair['units']==32,'actual shared complete cold candidate')
    selected=['report.json','build/report.json','build/source/source-admission.json','build/complete-source-admission.json',
        'build/native-first/build.json','build/native-second/build.json','build/native-first-products.json',
        'build/native-second-products.json','control/terminal.json','control/resource-report.json',
        'control/runner.stdout','control/runner.stderr']
    for entry in pair['processes']:
        for name in ('request.json','terminal.json','runner.stdout','runner.stderr'):
            selected.append('build/processes/'+entry['phase']+'/'+name)
    records=[]
    for name in selected:
        path=BUILD/name;raw=read(path)
        if name=='build/source/source-admission.json':need(pin(raw)==PROOF,'actual full cold source proof')
        records.append(dict(path=name,**pin(raw),mode=stat.S_IMODE(path.stat().st_mode),content=raw.decode('utf-8')))
    document=dict(schema='heptatorch.complete-common3700-cold-records.v1',source_root=str(BUILD),source=SOURCE,native=NATIVE,files=records)
    raw=encoded(document);compressed=gzip.compress(raw,mtime=0)
    need(gzip.decompress(compressed)==raw,'complete cold record gzip roundtrip')
    write(ROOT/'custody/complete-cold-records.json.gz',compressed)
    manifest=dict(schema='heptatorch.complete-common3700-cold-records-manifest.v1',status='PASS_COMPLETE_ORIGINAL_COLD_RECORDS',
        gzip=pin(compressed),raw=pin(raw),files=[{k:f[k] for k in ('path','bytes','sha256','mode')} for f in records],
        source=SOURCE,native=NATIVE,native_executed=False,Torch_executed=False,new_numerical_qualification=False)
    write(ROOT/'custody/manifest.json',encoded(manifest));return manifest
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original source preparation')
ROOT.mkdir(parents=True,exist_ok=False);report=dict(status='FAIL_RETAINED',native_executed=False,Torch_executed=False,numerical_qualification=False)
try:
    own=ROOT/'package';installed=[]
    for row in SOURCE_ROWS:
        wanted=dict(bytes=row['bytes'],sha256=row['sha256']);raw=fetch('source/'+row['path'],wanted)
        write(own/row['path'],raw);installed.append(dict(path=row['path'],**wanted,mode=0o644))
    original=ROOT/'basis-original142';joint=ROOT/'basis-joint37'
    old_receipt=materialize(original,BUNDLES[0]);joint_receipt=materialize(joint,BUNDLES[1])
    write(ROOT/'installation.json',encoded(dict(commit=COMMIT,package=installed,original=old_receipt,joint=joint_receipt)))
    custody=archive_cold()
    output=ROOT/'prepared'
    argv=[sys.executable,'-I','-S','-B',str(own/'prepare.py'),'--original-source',str(original),
          '--joint-factory',str(joint),'--build-output',str(BUILD),'--cold-job-id',COLD_JOB,
          '--source-lock-sha256','7510f884e8acd2faea2d755a1765ef9250cc88a965518e703dcc4d0c6ab936e6','--output',str(output)]
    write(ROOT/'request.json',encoded(dict(argv=argv,timeout_seconds=1200,cwd=str(ROOT))))
    started=time.monotonic();done=subprocess.run(argv,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200)
    write(ROOT/'stdout.bin',done.stdout);write(ROOT/'stderr.bin',done.stderr)
    process=dict(argv=argv,timeout_seconds=1200,elapsed_seconds=time.monotonic()-started,exit_code=done.returncode,stdout=pin(done.stdout),stderr=pin(done.stderr))
    report['process']=process;write(ROOT/'process.json',encoded(process))
    need(done.returncode==0 and not done.stderr,'entire original same-parent63 source and current cold preparation')
    actual_raw=read(output/'report.json');actual=json.loads(actual_raw)
    need(actual['status']=='PASS_COMPLETE_COMMON3700_SAME_PARENT63_PREPARATION_ONLY' and actual['source']==SOURCE and actual['native']==NATIVE and
         actual['source_proof']==PROOF and actual['cases']==63 and actual['frames']==2646 and actual['fields']==9072 and actual['all_inputs_unchanged'] and
         not actual['native_executed'] and not actual['Torch_executed'],'complete unchanged63 and actual current cold result')
    report.update(status='PASS_COMPLETE_COMMON3700_SAME_PARENT63_SOURCE_AND_COLD_BINDING_ONLY',source=SOURCE,native=NATIVE,
        prepared=pin(actual_raw),prepared_root=str(output),source_proof=PROOF,custody=custody['gzip'],
        cases=63,cycles=126,snapshots=756,frames=2646,fields=9072,all_inputs_unchanged=True,
        native_manifest=actual['native_manifest'],pure_source_lock=actual['pure_source_lock'])
except BaseException:report['error']=traceback.format_exc()
write(ROOT/'report.json',encoded(report));print(json.dumps(report,sort_keys=True),flush=True)
raise SystemExit(report['status']!='PASS_COMPLETE_COMMON3700_SAME_PARENT63_SOURCE_AND_COLD_BINDING_ONLY')
