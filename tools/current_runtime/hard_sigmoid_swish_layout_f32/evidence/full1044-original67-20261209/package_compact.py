#!/usr/bin/env python3
"""Build a scoped complete-file compact publication; preserve every selected original byte."""
import argparse,base64,hashlib,json,os,runpy,stat,sys
from pathlib import Path
B=Path('/home/qq/heptatorch-cbbf7222-20261208')
N=B/'hard-activation-layout-f32-full1044-v1'
O=B/'hard-sigmoid-swish-f32-full1044-v1'
V=B/'hard-activation-layout-original67-replay-v1'
S=B/'hard-activation-original67-replay-source-v1'
F=B/'hard-original-failure-prefix-readback-v1'
R=B/'development'
P=B/'hard-full1044-original67-compact-publication-v1'
PUBLIC='tools/current_runtime/hard_sigmoid_swish_layout_f32/evidence/full1044-original67-20261209/'
SCOPE=('Complete selected original source, derivation, authority, live and failed process, full original reports, full cases, '
       'full capture manifest and independent original67 replay evidence. This compact selection excludes raw Owner/Tensor/expected '
       'bodies and the full external input closure. It preserves prior execution outcomes and does not execute numerical code.')
PINNED={
 str(N/'ci.json'):'30ffb064c525623ff7879ab47b862d6b316aefc1cf3f7cd05fcedfb2c7ba72a7',
 str(N/'execution/process.json'):'ce4fcfcb33ed6beee7d9d8067d2a03167668f40ca27eb782e53784567795223f',
 str(N/'qualification/report.json'):'6150f7dc287349857fe5e4a3ec0d9439847eed73402acd835191776643c0128e',
 str(N/'qualification/capture/manifest.json'):'5e0621011292c493f241c5a0c1f2ab8dbf91356feb23c77739bb6ed9521d0c61',
 str(V/'readback.json'):'75e0299d9056a8284b85af6c0dde8a049d976535c34b5a369817282044fe56a4',
 str(V/'source-derivation.json'):'15485ffceb12a6f712f9c3e11b60d0f16a88f15c60362a6de6c5e097fd2fcf8b',
 str(V/'derived-qualify.py'):'52b7c72d7cfbbff44e41c0045542b8eed22f357750b95e5603786318469c8acd',
 str(F/'report.json'):'2dfd6139fd541c541d75e87c45595761738605f8fd1180b6a048ccc61f0a0eda',
 str(O/'execution/process.json'):'955bf608f9888e0ae366db7db7450dbfabc0c59cd96cceda8ada0a6f931e0298',
 str(S/'replay_qualification.py'):'0396c49f50cc75d6e20548779a15f513e540815bece93832d3f1924dce570398',
 str(S/'replay_state.py'):'b13da6b14c66c144f15e9555126da4cc18b95102b07ce998765271d9f1adf6fd',
 str(S/'replay_tensor.py'):'80092116fc748a019a3ac3ad6d9e8ba794cdb68adb584ad6314dd20c98584614',
 str(S/'capture_common.py'):'05c1fe6b1dfe7ca3f6b201c93fcd1411c1ec958805a640906f4c3ec4e0b41477'}
def need(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def rawjson(o):return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    p.chmod(0o444)
def read(p):
    need(p.resolve(strict=True)==p,'canonical source without symlinks')
    s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'regular single-link source')
    b=p.read_bytes();t=p.lstat()
    need((s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mode,t.st_mtime_ns,t.st_ctime_ns),'source unchanged during read')
    if str(p) in PINNED:need(sha(b)==PINNED[str(p)],'fixed original primary/source identity: '+str(p))
    return b
def identity(b):return dict(bytes=len(b),sha256=sha(b),git_blob_sha1=blob(b),git_mode='100644')
def main():
    arg=argparse.ArgumentParser();arg.add_argument('--request',type=Path,required=True);a=arg.parse_args()
    request=json.loads(a.request.read_bytes());P.mkdir(exist_ok=False)
    controls=P/'controls';controls.mkdir()
    # Authorities are the exact JSON responses returned by the durable-process tools.
    for name,row in request['authority'].items():
        status=json.loads(row['terminal_text']);logs=json.loads(row['log_read_text'])
        exit_code=1 if name=='old-live-failure' else 0
        need(status['exit_code']==exit_code and status['state']==('failed' if exit_code else 'succeeded')
             and status['output_complete'] and status['output_durable'] and status['job_id']==logs['job_id'],'actual terminal authority')
        put(controls/name/'terminal.json',row['terminal_text'].encode())
        put(controls/name/'log-read.json',row['log_read_text'].encode())
        for key in ('stdout','stderr'):
            r=logs[key];b=bytes.fromhex(r['bytes_hex'])
            need(r['offset']==0 and r['eof'] and r['size']==len(b)==r['next_offset']
                 and status['log_bytes'][key]['seen']==status['log_bytes'][key]['stored']==len(b),'whole authoritative EOF stream')
            put(controls/name/key,b)
    extras={}
    def add(role,path):
        path=Path(path);need(role not in extras and str(path) not in extras.values(),'one complete selected source role')
        read(path);extras[role]=str(path)
    # Explicit primary roles remain stable even when the surrounding selected census grows.
    primary={'live-ci':N/'ci.json','live-process':N/'execution/process.json',
        'live-report':N/'qualification/report.json','live-cases':N/'qualification/cases.json',
        'live-capture-manifest':N/'qualification/capture/manifest.json',
        'replay-report':V/'readback.json','replay-source-derivation':V/'source-derivation.json',
        'replay-derived-qualifier':V/'derived-qualify.py','old-prefix-report':F/'report.json',
        'old-process':O/'execution/process.json'}
    for role,path in primary.items():add(role,path)
    def direct(label,base,exclude=()):
        for path in sorted(base.iterdir()):
            if path.is_file() and path.name not in exclude and str(path) not in extras.values():add(label+'/'+path.name,path)
    direct('replay-source',S);direct('replay-results',V);direct('old-prefix-results',F)
    add('old-prefix-reader',B/'hard-original-failure-prefix-reader-v1.py')
    add('replay-serialized-preflight',V/'serialized-records/readback.json')
    for label,base in [('live-root',N),('old-root',O)]:
        direct(label,base)
    for label,base in [('live-execution',N/'execution'),('old-execution',O/'execution')]:
        direct(label,base,('supervisor-python.bin',))
    direct('live-reader-execution',N/'reader-execution',('supervisor-python.bin',))
    direct('live-original-serialized-readback',N/'record-readback')
    direct('live-qualification',N/'qualification');direct('old-qualification',O/'qualification')
    direct('live-capture-top',N/'qualification/capture',('torch-calls.json',))
    direct('old-capture-top',O/'qualification/capture')
    for label,base in [('actual-expected-index',N/'qualification/expected'),('replayed-expected-index',V/'reconstructed-qualification/expected')]:
        matched=[p for p in sorted(base.iterdir()) if p.is_file() and p.suffix=='.json']
        need(matched,'complete expected index metadata exists')
        for path in matched:add(label+'/'+path.name,path)
    for path in (V/'reconstructed-qualification').iterdir():
        if path.is_file() and path.name in ('report.json','cases.json'):add('replayed-'+path.name,path)
    direct('frozen979-component',R/'tools/current_runtime/hard_sigmoid_swish_layout_f32')
    direct('original978-component',R/'tools/current_runtime/hard_sigmoid_swish_f32')
    for path in sorted(controls.rglob('*')):
        if path.is_file():add('authority/'+path.relative_to(controls).as_posix(),path)
    add('compact-driver',Path(__file__).resolve())
    add('portable-wrapper',a.request.with_name('read_publication.py'))
    config=dict(scope=SCOPE,allowed_root=str(B),raw_roots={},extra_files=extras,bound_input_reports={})
    config_raw=rawjson(config);put(P/'config.json',config_raw)
    tools=B/'audit/complete-custody-tools-v2'
    need(sha(read(tools/'package_archive.py'))=='544268cb993a2e8043e3387e298f97628eae65beb7e8e31cb87ee6ebc54d3b55','frozen complete-file packager')
    need(sha(read(tools/'verify_archive.py'))=='42065b4fcdd132b592fdf226ebb940931ee46cdfa96a147920e3e515d07224a4','frozen streaming reader')
    sys.argv=[str(tools/'package_archive.py'),'--config',str(P/'config.json'),'--expected-config-sha256',sha(config_raw),'--output',str(P/'archive-build')]
    runpy.run_path(str(tools/'package_archive.py'),run_name='__main__')
    build=P/'archive-build';receipt=json.loads((build/'receipt.json').read_bytes())
    manifest=json.loads((build/'MANIFEST.json').read_bytes())
    need(receipt['bound_inputs']==0 and manifest['bound_inputs']=={} and manifest['original_reports']=={},'selected-file scope explicitly excludes external closure')
    pub=P/'files';pub.mkdir()
    public={}
    def publish(name,b):
        need(name not in public,'unique public file');put(pub/name,b);public[name]=identity(b)
    for name in ('replay_qualification.py','replay_state.py','replay_tensor.py','capture_common.py'):
        publish('replay/'+name,read(S/name))
    publish('replay/installation.json',read(S/'installation.json'))
    plain={
      'readback/original67.json':V/'readback.json','readback/serialized-preflight.json':V/'serialized-records/readback.json',
      'readback/source-derivation.json':V/'source-derivation.json','readback/derived-qualify.py':V/'derived-qualify.py',
      'old-failure/prefix-readback.json':F/'report.json','old-failure/read_prefix.py':B/'hard-original-failure-prefix-reader-v1.py',
      'live/ci.json':N/'ci.json','live/process.json':N/'execution/process.json',
      'old-failure/process.json':O/'execution/process.json','old-failure/failure.json':O/'qualification/failure.json',
      'old-failure/current-case.json':O/'qualification/current-case.json',
      'old-failure/runner.stderr':O/'execution/runner.stderr'}
    for name,path in plain.items():publish(name,read(path))
    for path in sorted(controls.rglob('*')):
        if path.is_file():publish('authority/'+path.relative_to(controls).as_posix(),read(path))
    for name in ('package_archive.py','verify_archive.py','receipt.json','verification.json','config.json'):
        publish('archive-'+name if name.endswith('.json') else name,read(build/name))
    publish('package_compact.py',read(Path(__file__).resolve()))
    publish('read_publication.py',read(a.request.with_name('read_publication.py')))
    parts=[]
    with (build/'complete.tar.xz').open('rb') as stream:
        while b:=stream.read(30000):
            name='parts/selected.tar.xz.b64.part-%04d'%len(parts);encoded=base64.b64encode(b);publish(name,encoded)
            parts.append(dict(path=name,bytes=len(b),sha256=sha(b),encoded_bytes=len(encoded),encoded_sha256=sha(encoded)))
    roles={row['role']:row for row in manifest['members'].values()}
    anchors={role:{k:roles[role][k] for k in ('bytes','sha256','source_path')} for role in ['extra/'+k for k in primary]}
    index=dict(schema='heptatorch.complete-selected-archive-parts.v1',archive_bytes=receipt['archive_bytes'],
       archive_sha256=receipt['archive_sha256'],manifest_sha256=receipt['manifest_sha256'],
       original_files=receipt['original_files'],original_bytes=receipt['original_bytes'],anchors=anchors,parts=parts)
    publish('archive.json',rawjson(index))
    readme=('''# Hard1044 actual qualification and complete original67 replay evidence

The successful native979 run completed 1044 cases, 814 backward cases, 18184 elements and all 38 original controls.
A separate data-only reader then replayed all 67 original assertions, independently regenerated native requests,
read all captured Owner entities, and reproduced the complete report, cases file and all 2935 expected entities.
The live run and its later predicate replay are separate executions; the original serialized reader alone did
not replay all numerical predicates.

This compact package contains every byte of each selected file listed inside the single XZ/USTAR MANIFEST.
That includes the full 239406-byte original report, full 3242761-byte cases file, full 1938270-byte capture manifest,
complete actual process records, all four executed replay sources, the full derived qualifier, whole-file inverse,
frozen original and successor component sources, expected indexes and complete authority/EOF logs.
Nothing is substituted with a summary. The original 978 failure, its mismatch and failed child stderr, its
44 completed case rows and the independent FAILED_PREFIX integrity report remain present and classified as failure.

## Exact scope

This is a selected-file compact package. Raw request/response streams, all Owner images, Torch tensor blob bodies,
all 2935 expected bodies, complete installed-wheel bodies, supervisor/Python/native executable bodies and the full
bound input closure are not embedded here. The complete capture manifest and source/input manifests describe those
external entities; their hashes alone are not a replacement for the omitted bytes. The full raw archive is a
separate delivery. The archive has zero original_reports/bound_inputs in the generic custody schema for this
reason. Its receipt's generic complete-file status refers only to the complete selected file census.

The separate actual original67 replay (readback/original67.json) already verified the whole ambient reference
wheel and mapped libraries, all live raw streams and Owners. The portable compact reader merely verifies this
publication's serialization, exact primary identities and preserved scope; it never executes archived source,
Torch, native code, a compiler or the numerical predicates.

The original 978 failed at kind-00000000-layout-22-grad-0, shape [2,1,3]:
native stride [3,1,1] differed from actual Torch [3,3,1]. Its report and final capture manifest did not exist.
The prefix reader does not invent them or reclassify this run as a pass.

## Portable verification

Run with an externally trusted SHA256 for publication.json and place output outside this files directory:

    python3 -I -S -B read_publication.py --directory . --expected-manifest-sha256 TRUSTED_SHA --output ../readback.json

The wrapper checks every public file's full size, SHA256 and Git blob SHA1, strict canonical Base64, a single XZ
stream with no unused/trailing data, complete USTAR EOF and zero-only padding, every selected original member's
size/hash/mode, and the unchanged fixed archive reader. It does not extract archive files to their original paths.
''').encode()
    publish('README.md',readme)
    publication=dict(schema='heptatorch.hard1044-compact-publication.v1',scope=SCOPE,public_prefix=PUBLIC,
       source_root=str(B),files=public,archive=index,selected_complete_files=receipt['original_files'],
       selected_complete_bytes=receipt['original_bytes'],old_failure_preserved=True,
       all_raw_bodies_and_external_input_closure_included=False,numeric_execution_by_packager=False)
    pubraw=rawjson(publication);put(pub/'publication.json',pubraw)
    publication_sha=sha(pubraw)
    # The portable wrapper runs only serialized-data verification against the exact public file set.
    sys.argv=[str(pub/'read_publication.py'),'--directory',str(pub),'--expected-manifest-sha256',publication_sha,'--output',str(P/'portable-readback.json')]
    runpy.run_path(str(pub/'read_publication.py'),run_name='__main__')
    # Lossless groups of full UTF-8 public files, each <=60000 bytes including JSON escaping.
    rows=[]
    for name in sorted(set(public)|{'publication.json'}):
        b=read(pub/name);rows.append(dict(path=name,public_path=PUBLIC+name,**identity(b),text=b.decode('utf-8')))
    groups=[];batch=[]
    def emit(items):
        raw=rawjson(dict(schema='heptatorch.complete-text-file-group.v1',files=items))
        need(len(raw)<=60000,'complete transfer group <=60000 bytes')
        name='groups/group-%04d.json'%len(groups);put(P/name,raw)
        groups.append(dict(path=name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=blob(raw),files=[r['path'] for r in items]))
    for row in rows:
        trial=rawjson(dict(schema='heptatorch.complete-text-file-group.v1',files=batch+[row]))
        if len(trial)>60000 and batch:emit(batch);batch=[]
        batch.append(row)
    if batch:emit(batch)
    transfer=dict(schema='heptatorch.hard1044-complete-publication-transfer.v1',publication_directory=str(pub),
       publication_sha256=publication_sha,public_files=len(rows),public_bytes=sum(r['bytes'] for r in rows),
       groups=groups,all_original_public_file_bytes_included=True)
    transfer_raw=rawjson(transfer);put(P/'transfer-index.json',transfer_raw)
    result=dict(status='PASS_COMPLETE_SELECTED_PUBLICATION_AND_PORTABLE_READBACK',publication=str(pub/'publication.json'),
      publication_sha256=publication_sha,transfer_index=str(P/'transfer-index.json'),transfer_index_sha256=sha(transfer_raw),
      groups=len(groups),public_files=len(rows),public_bytes=transfer['public_bytes'],selected_files=receipt['original_files'],
      selected_bytes=receipt['original_bytes'],archive_sha256=receipt['archive_sha256'],archive_bytes=receipt['archive_bytes'],
      portable_readback=str(P/'portable-readback.json'),portable_readback_sha256=sha(read(P/'portable-readback.json')),
      native_or_Torch_or_compiler_executed=False,original_frozen_sources_unchanged=True)
    put(P/'delivery.json',rawjson(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
