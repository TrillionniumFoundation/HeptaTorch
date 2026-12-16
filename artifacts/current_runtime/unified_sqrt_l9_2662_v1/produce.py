"""Package, retrieve, restore and independently cold-build the actual shared2662 image."""
import base64, hashlib, importlib.util, io, json, lzma, os, shutil, struct, subprocess, sys, tarfile, traceback
from pathlib import Path

ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
OUT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-portable-capsule-v1')
PREFIX='artifacts/current_runtime/unified_sqrt_l9_2662_v1'
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(raw)

payload=json.load(sys.stdin)
OUT.mkdir(parents=True,exist_ok=False)
published=OUT/'package';published.mkdir()
downloaded=OUT/'downloaded';downloaded.mkdir()
original_inputs={};members={};data={}
def include(path,name):
    assert name and not name.startswith('/') and '..' not in Path(name).parts
    assert path.is_file() and not path.is_symlink()
    raw=path.read_bytes();identity=pin(raw)
    assert str(path) not in original_inputs or original_inputs[str(path)]==identity
    original_inputs[str(path)]=identity
    row=dict(**identity,mode=path.stat().st_mode&0o777,original_path=str(path))
    if name in members:assert members[name]==row and data[name]==raw
    else:members[name]=row;data[name]=raw

paired_raw=(ROOT/'paired-v1/report.json').read_bytes();paired=json.loads(paired_raw)
reader_raw=(ROOT/'complete-build-recheck-v1.json').read_bytes();reader=json.loads(reader_raw)
assert paired['status']=='PASS_UNIFIED_SQRT_L9_PAIRED_COLD_BUILD_ONLY'
assert reader['status']=='PASS_COMPLETE_UNIFIED_SQRT_L9_BUILD_RECORD_RECHECK'
assert paired['source']==dict(bytes=8800562,sha256=SOURCE) and paired['native_sha256']==IMAGE
assert reader['source_sha256']==SOURCE and reader['native_sha256']==IMAGE
assert paired['functions']==2662 and paired['paired_artifacts']==160
assert reader['counts']==dict(native_products=320,native_processes=104,coordinator_processes=4)
assert reader['complete_files_rechecked']==1891 and reader['complete_reports_rechecked']==9
native=ROOT/'paired-v1/native-first'
expected=paired['builds']['native-first']['artifacts']
assert expected==paired['builds']['native-second']['artifacts'] and len(expected)==160
observed={}
for path in sorted(native.rglob('*')):
    assert not path.is_symlink()
    if path.is_file():
        relative=path.relative_to(native).as_posix()
        include(path,'native/'+relative)
        if relative!='build.json':observed[relative]=pin(path.read_bytes())
assert observed==expected
include(ROOT/'paired-v1/composed/aggregate.hepta','runtime/aggregate.hepta')
assert data['runtime/aggregate.hepta']==data['native/runtime.hepta']
assert pin(data['native/heptatorch'])==dict(bytes=10219520,sha256=IMAGE)
elf=data['native/heptatorch'];header=struct.unpack('<16sHHIQQQIHHHHHH',elf[:64])
assert header[0][:6]==b'\x7fELF\x02\x01' and header[1:3]==(2,62)
program_headers=[struct.unpack('<IIQQQQQQ',elf[header[5]+i*header[9]:header[5]+i*header[9]+56]) for i in range(header[10])]
assert len(program_headers)==2 and not any(row[0] in (2,3) for row in program_headers)
for path,identity in reader['reports'].items():
    path=Path(path);assert pin(path.read_bytes())==identity
    include(path,'evidence/'+path.relative_to(ROOT).as_posix())
for path in sorted((ROOT/'paired-v1/processes').rglob('*')):
    assert not path.is_symlink()
    if path.is_file():include(path,'evidence/'+path.relative_to(ROOT).as_posix())
for name in ('complete-build-recheck-v1.json','configuration.json','source-publication-map.json','reader-publication-map.json'):
    include(ROOT/name,'evidence/'+name)
for map_name in ('source-publication-map.json','reader-publication-map.json'):
    m=json.loads((ROOT/map_name).read_bytes())
    for row in m['files']:
        path=Path(row['desktop_path']);assert pin(path.read_bytes())=={key:row[key] for key in ('bytes','sha256')}
        include(path,'source/'+path.relative_to(ROOT/'source').as_posix())
support=['tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py',
    'tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py',
    'tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta',
    'tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta',
    'tools/current_runtime/linker_image16_v1/portable.py',
    'tools/current_runtime/linker_image16_v1/native-lock.json',
    'tools/current_runtime/linker_input32_v1/portable.py','tools/stack_budget/inspect_stack.py']
for relative in support:include(ROOT/'source'/relative,'source/'+relative)
supervisor_path=Path('/data/heptatorch-26f138-f64trans2448-relu776-v1/repository/tests/current_runtime_process.py')
include(supervisor_path,'source/tests/current_runtime_process.py')
assert pin(supervisor_path.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
tar_stream=io.BytesIO()
with tarfile.open(fileobj=tar_stream,mode='w:',format=tarfile.USTAR_FORMAT) as archive:
    for name in sorted(members):
        item=tarfile.TarInfo(name);item.size=members[name]['bytes'];item.mode=members[name]['mode']
        item.uid=item.gid=item.mtime=0;item.uname=item.gname=''
        archive.addfile(item,io.BytesIO(data[name]))
tar_raw=tar_stream.getvalue()
packed=lzma.compress(tar_raw,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)
assert len(packed)<90*1024*1024
manifest=dict(schema='heptatorch.unified-l9.portable-native-capsule.v1',
    status='COMPLETE_ACTUAL_BUILD_ARTIFACTS_EXPLICIT_INTEL_L9_PROFILE',
    source=dict(bytes=8800562,sha256=SOURCE),native=dict(bytes=10219520,sha256=IMAGE),
    functions=2662,units=51,native_products=expected,members=members,
    archive=dict(path='payload.tar.xz',xz=pin(packed),tar=pin(tar_raw)),
    source_profile='Explicit Intel L9 sqrt and shared VML math evaluation profile; no automatic CPU dispatch.',
    ELF=dict(class_bits=64,endian='little',machine='x86_64',type='ET_EXEC',
        program_headers=program_headers,PT_INTERP=False,PT_DYNAMIC=False),
    compiler=pin(data['native/toolchain/stack-module-compiler']),
    linker=pin(data['native/toolchain/stack-linker-session']),
    complete_original_paired_build=pin(paired_raw),complete_original_source_build_reader=pin(reader_raw),
    complete_original_reader_counts=reader['counts'],complete_original_source_stages=20,
    complete_original_reader_files=1891,complete_original_reader_reports=9,
    both_original_cold_product_inventories_identical=True,
    same_image_numerical_gates='Separately recorded fresh same-image gates; this artifact manifest claims build qualification only.',
    historical_source_lineage_replay='Original absolute paths are preserved in historical reports and source composers. Their full lineage replay requires the original parent and donor evidence. Aggregate-to-native rebuild uses only the included project files.',
    independent_CI_qualified=False,default_image_promoted=False,coverage_registry_promoted=False,
    original35_admission_complete=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
manifest_raw=encoded(manifest);save(published/'capsule-manifest.json',manifest_raw);save(published/'payload.tar.xz',packed)
for name in ('restore.py','rebuild.py'):
    raw=payload[name].replace('__EXPECTED_MANIFEST_SHA__',pin(manifest_raw)['sha256']).replace('__EXPECTED_MANIFEST_BYTES__',str(len(manifest_raw))).encode()
    compile(raw,str(published/name),'exec');save(published/name,raw)
readme='''# Actual shared2662 HIA/native capsule\n\nThis package contains the complete 8,800,562-byte HIA aggregate and the matching 10,219,520-byte x86-64 Linux ELF, the exact native compiler and image16 linker, all 160 original first-cold-build products, both original build reports, the complete 20-stage source admission, all nine full reader reports and the original builder/helper sources. The original second-cold-build product inventory is identical. This is an explicit Intel L9 sqrt evaluation profile with shared VML math; it does not select a profile automatically.\n\nFrom this directory, with Python 3.12 and the XZ-capable standard library:\n\n```sh\npython3 -I -S -B restore.py --output /absolute/fresh/capsule\npython3 -I -S -B rebuild.py --capsule /absolute/fresh/capsule --output /absolute/fresh/rebuilt\n```\n\nThe restorer checks the entire manifest, one complete XZ stream, every regular tar member, SHA-256, length and mode before reporting success. The restored implementation is `runtime/aggregate.hepta`; the actual executable is `native/heptatorch`. Fixed compiler and linker snapshots are in `native/toolchain/`. The ELF has no interpreter or dynamic segment. It is the project native protocol executable; no Python tensor API compatibility claim follows from having an executable.\n\nThe independent fresh build partitions all 2662 HIA functions into the original 51 units, runs the included original builder and fixed native toolchain, and requires all 160 products to match the original build byte for byte. The new build checks every project input is inside the restored capsule or its freshly generated source partition. It does not need the original `/data` paths for aggregate-to-native rebuilding.\n\nHistorical reports and the complete source composer/reader are retained without editing their absolute paths. Replaying all twenty historical composition stages still requires their full parent/donor evidence. The portable native rebuild is a separate claim from that historical lineage replay. Fresh numerical gates are published separately against the exact source and ELF identities. This package does not transfer old-image results, qualify AMD behavior, promote the canonical/default image, close the original35 acceptance gate, update the coverage registry, or claim independent CI or a full PyTorch rewrite.\n\nManifest SHA-256: '''+pin(manifest_raw)['sha256']+'\n\nSource SHA-256: '+SOURCE+'\n\nELF SHA-256: '+IMAGE+'\n'
save(published/'README.md',readme.encode())
save(published/'produce.py',payload['producer_source'].encode())
for path,identity in original_inputs.items():assert pin(Path(path).read_bytes())==identity
print(json.dumps(dict(event='COMPLETE_CAPSULE_PACKED',files=len(members),logical_bytes=sum(v['bytes'] for v in members.values()),xz_bytes=len(packed),manifest=pin(manifest_raw))),flush=True)

gh=shutil.which('gh');assert gh
publication=[]
def publish(path,relative=None,retrieve=True):
    raw=path.read_bytes()
    made=subprocess.run([gh,'api','--method','POST','repos/TrillionniumFoundation/HeptaTorch/git/blobs','--input','-'],
        input=encoded(dict(encoding='base64',content=base64.b64encode(raw).decode())),capture_output=True,timeout=240)
    assert made.returncode==0,made.stderr.decode(errors='replace')
    sha=json.loads(made.stdout)['sha']
    got=subprocess.run([gh,'api','repos/TrillionniumFoundation/HeptaTorch/git/blobs/'+sha],capture_output=True,timeout=240)
    assert got.returncode==0,got.stderr.decode(errors='replace')
    body=json.loads(got.stdout)
    assert body['encoding']=='base64' and body['size']==len(raw)
    received=base64.b64decode(body['content']);assert received==raw
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha
    name=relative or path.name
    if retrieve:save(downloaded/name,received)
    row=dict(path=PREFIX+'/'+name,desktop_path=str(path),blob_sha=sha,git_sha=sha,
        encoding='base64' if path.suffix=='.xz' else 'utf-8',complete_git_readback_equal=True,**pin(raw))
    publication.append(row)
    print(json.dumps(dict(event='COMPLETE_CAPSULE_BLOB_READBACK',path=name,blob_sha=sha,**pin(raw))),flush=True)
for path in sorted(published.iterdir()):publish(path)
spec=importlib.util.spec_from_file_location('capsule_export_original_process_supervisor',supervisor_path)
supervisor=importlib.util.module_from_spec(spec);spec.loader.exec_module(supervisor)
processes=[]
def execute(label,argv):
    directory=OUT/'processes'/label;directory.mkdir(parents=True,exist_ok=False)
    argv=[str(value) for value in argv]
    save(directory/'request.json',encoded(dict(argv=argv,cwd=str(downloaded),timeout_seconds=1800)))
    receipt=supervisor.execute(argv,directory,1800,cwd=downloaded)
    processes.append(dict(stage=label,receipt=receipt))
    assert receipt['started'] and receipt['exit_code']==0 and receipt['stderr_bytes']==0
    assert receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup']
    assert not receipt.get('timed_out') and not receipt['cleanup_errors']
    assert not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups']
    for channel in ('stdout','stderr'):
        assert pin((directory/('runner.'+channel)).read_bytes())==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256'])
    return receipt
python=[sys.executable,'-I','-S','-B']
execute('restore-git-readback',python+[downloaded/'restore.py','--output',OUT/'restored'])
execute('portable-cold-rebuild',python+[downloaded/'rebuild.py','--capsule',OUT/'restored','--output',OUT/'rebuilt'])
restore=json.loads((OUT/'restored/restore-report.json').read_bytes())
rebuilt=json.loads((OUT/'rebuilt/report.json').read_bytes())
assert restore['status']=='PASS_COMPLETE_PINNED_CAPSULE_RESTORE'
assert rebuilt['status']=='PASS_COMPLETE_PORTABLE_COLD_BUILD_AND_ALL_160_PRODUCTS'
for path,identity in original_inputs.items():assert pin(Path(path).read_bytes())==identity
result=dict(schema='heptatorch.unified-l9.portable-capsule-publication-proof.v1',
    status='PASS_GIT_RETRIEVED_COMPLETE_CAPSULE_AND_FRESH_PORTABLE_COLD_BUILD',
    manifest=pin(manifest_raw),source=manifest['source'],native=manifest['native'],
    archive=manifest['archive'],complete_capsule_files=len(members),
    logical_file_bytes=sum(value['bytes'] for value in members.values()),
    complete_native_products=160,all_160_fresh_products_byte_equal=True,
    all_original_inputs_unchanged=True,original_inputs=original_inputs,
    restored_from_fresh_complete_Git_blob_GET=True,restore_report=pin((OUT/'restored/restore-report.json').read_bytes()),
    rebuild_report=pin((OUT/'rebuilt/report.json').read_bytes()),processes=processes,
    fresh_native_processes=52,fresh_coordinator_processes=2,
    independent_CI_qualified=False,default_image_promoted=False,runtime_qualified=False,
    original35_admission_complete=False,coverage_registry_promoted=False,full_pytorch_rewrite_complete=False)
save(OUT/'publication-proof.json',encoded(result))
report_paths=[(OUT/'publication-proof.json','verification/publication-proof.json'),
    (OUT/'restored/restore-report.json','verification/restore-report.json'),
    (OUT/'rebuilt/report.json','verification/rebuild-report.json'),
    (OUT/'rebuilt/native/build.json','verification/fresh-native-build.json'),
    (OUT/'rebuilt/source/partition.json','verification/fresh-partition.json')]
for root,subdir in ((OUT/'processes','verification/processes'),(OUT/'rebuilt/processes','verification/rebuild-processes')):
    for path in sorted(root.rglob('*')):
        if path.is_file():report_paths.append((path,subdir+'/'+path.relative_to(root).as_posix()))
for path,name in report_paths:publish(path,name,retrieve=False)
mapping=dict(schema='heptatorch.unified-l9.portable-capsule-publication-map.v1',
    status=result['status'],files=publication,verification=result,
    git_ref_modified=False,root_is_sole_ref_publisher=True)
save(OUT/'publication-map.json',encoded(mapping))
print(json.dumps(dict(status=result['status'],map=str(OUT/'publication-map.json'),map_identity=pin(encoded(mapping)),
    files=len(publication),capsule_files=len(members),archive_bytes=len(packed),fresh_products=160)),flush=True)
