#!/usr/bin/env python3
"""Apply the complete partition-path correction to a fresh original public48 source tree."""
from pathlib import Path
import ast,hashlib,importlib.util,json,os,stat,sys
ROOT=Path('/tmp/HeptaTorch-adagrad-core3675-public48-H-v4')
OLD=Path('/tmp/HeptaTorch-adagrad-core3675-public48-H-v3')
SOURCE=ROOT/'source'
RULES=json.loads("{\"schema\":\"heptatorch.adagrad3675.partition-source-path-inverse.v2\",\"records\":[{\"path\":\"native/build_admission.py\",\"before\":{\"bytes\":26305,\"sha256\":\"e13e228fc23797dd5fd6c9a6b393421f9abb611a1de7bc99e6c0777ff8da635b\"},\"after\":{\"bytes\":26634,\"sha256\":\"8b2ad9e3f7fee06ae40afd20f654ad84d5e7f8d60eace53abaf593347b4ad791\"},\"edits\":[{\"before\":\"    for row in partition['partition_capacity']['source_units']:\\n        get(build_root/'build/partition'/(row['name']+'.hepta'),row)\",\"after\":\"    unit_paths=[dict(name=row['name'],path='units/'+row['name']+'.hepta',sha256=row['sha256'])\\n                for row in partition['partition_capacity']['source_units']]\\n    need(json.loads(partition_manifest)['units']==unit_paths,'all complete partition unit paths and hashes match the frozen manifest')\\n    for row in partition['partition_capacity']['source_units']:\\n        get(build_root/'build/partition/units'/(row['name']+'.hepta'),{**row,'mode':0o644})\",\"count\":1}],\"whole_original_file_inverse\":true},{\"path\":\"native/native-source-manifest.json\",\"before\":{\"bytes\":1999,\"sha256\":\"6e8f2ff69930e95a0728fdcf5ae6ba1101a2275527604f3cd3802ff1df7d3d39\"},\"after\":{\"bytes\":1999,\"sha256\":\"3ca6e5c056892427761491a3273046836d3769a89ac7e6c157e7e56a5d60f539\"},\"edits\":[{\"before\":\"26305\",\"after\":\"26634\",\"count\":1},{\"before\":\"e13e228fc23797dd5fd6c9a6b393421f9abb611a1de7bc99e6c0777ff8da635b\",\"after\":\"8b2ad9e3f7fee06ae40afd20f654ad84d5e7f8d60eace53abaf593347b4ad791\",\"count\":1}],\"whole_original_file_inverse\":true},{\"path\":\"source-manifest.json\",\"before\":{\"bytes\":29354,\"sha256\":\"927774288cf8543e5cb5932602fe9b4007d8a7f1359d882203a908630ab0897a\"},\"after\":{\"bytes\":29354,\"sha256\":\"27071a35d37830fe742bea80e5a5912cd5a799796dfebaec5b519c893049fef8\"},\"edits\":[{\"before\":\"26305\",\"after\":\"26634\",\"count\":1},{\"before\":\"e13e228fc23797dd5fd6c9a6b393421f9abb611a1de7bc99e6c0777ff8da635b\",\"after\":\"8b2ad9e3f7fee06ae40afd20f654ad84d5e7f8d60eace53abaf593347b4ad791\",\"count\":1},{\"before\":\"6e8f2ff69930e95a0728fdcf5ae6ba1101a2275527604f3cd3802ff1df7d3d39\",\"after\":\"3ca6e5c056892427761491a3273046836d3769a89ac7e6c157e7e56a5d60f539\",\"count\":1}],\"whole_original_file_inverse\":true}],\"original_source_files\":178,\"derived_source_files\":178,\"unchanged_source_files\":175,\"all_original_native_math_reference_and_reader_bodies_unchanged\":true,\"original_runtime_image_unchanged\":true,\"original_process_and_resource_limits_unchanged\":true}")
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    first=path.lstat()
    need(stat.S_ISREG(first.st_mode) and first.st_nlink==1 and not path.is_symlink(),'ordinary complete input')
    raw=path.read_bytes();last=path.lstat()
    need(len(raw)==first.st_size and all(getattr(first,k)==getattr(last,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole file')
    return raw
def save(path,value):
    with path.open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete successor')
need(not Path('/tmp/HeptaTorch-adagrad-core3675-public48-H-v1').exists(),'first future-fenced output remains absent')
need(not Path('/tmp/HeptaTorch-adagrad-core3675-public48-H-v2').exists(),'second future-fenced output remains absent')
need(pin(read(OLD/'native-observed-v1/report.json'))==dict(bytes=2136,sha256='b5eb6b74e24c747bd83c18946dbf870116e469ce415faf00ea3eddab57074a77'),'entire original failed attempt retained')
need(pin(read(OLD/'native-observed-v1/control/terminal.json'))==dict(bytes=1326,sha256='223358f14020e2fdb2f341ef744be64a8faf0ebbfcee2c4049bfbceca7a42a12'),'original failed observer terminal retained')
original_manifest=read(OLD/'source/source-manifest.json')
need(pin(original_manifest)==dict(bytes=29354,sha256='927774288cf8543e5cb5932602fe9b4007d8a7f1359d882203a908630ab0897a'),'whole original178 source manifest')
manifest=json.loads(original_manifest);expected={**manifest['files'],'source-manifest.json':pin(original_manifest)}
need(len(expected)==178 and set(expected)=={str(p.relative_to(OLD/'source')) for p in (OLD/'source').rglob('*') if p.is_file()},'entire original source population')
frozen={}
for name,want in expected.items():
    rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts and rel.as_posix()==name,'ordinary complete source path')
    raw=read(OLD/'source'/rel);need(pin(raw)==want,'complete original input '+name);frozen[name]=raw
rules={r['path']:r for r in RULES['records']};need(set(rules)=={'native/build_admission.py','native/native-source-manifest.json','source-manifest.json'},'only three declared whole-file edits')
derived={}
for name,raw in frozen.items():
    if name in rules:
        rule=rules[name];need(pin(raw)==rule['before'],'original inverse endpoint');text=raw.decode()
        for edit in rule['edits']:
            need(text.count(edit['before'])==edit['count'],'whole exact forward edit');text=text.replace(edit['before'],edit['after'])
        changed=text.encode();need(pin(changed)==rule['after'],'complete changed source identity')
        for edit in reversed(rule['edits']):
            need(text.count(edit['after'])==edit['count'],'whole exact inverse edit');text=text.replace(edit['after'],edit['before'])
        need(text.encode()==raw,'all original source bytes restored');raw=changed
    if name.endswith('.py'):ast.parse(raw,filename=name)
    derived[name]=raw
need(sum(derived[name]!=frozen[name] for name in frozen)==3,'exactly three changed complete files')
ROOT.mkdir(exist_ok=False);SOURCE.mkdir()
for name,raw in sorted(derived.items()):
    path=SOURCE/name;path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    path.chmod(0o644);need(read(path)==raw,'whole written source')
for name,want in expected.items():need(pin(read(OLD/'source'/name))==want,'all original sources remain unchanged')
mraw=read(SOURCE/'source-manifest.json')
need(pin(mraw)==dict(bytes=29354,sha256='27071a35d37830fe742bea80e5a5912cd5a799796dfebaec5b519c893049fef8'),'complete successor source manifest')
for name,want in json.loads(mraw)['files'].items():need(pin(read(SOURCE/name))==want,'all successor sources match closed manifest')
save(ROOT/'whole-patch-admission.json',dict(status='PASS_THREE_COMPLETE_SOURCE_INVERSES',records=RULES['records'],old_source_manifest=pin(original_manifest),new_source_manifest=pin(mraw),source_files=178,unchanged_source_files=175,native_executed=False,numerical_qualification=False))
supervisor=SOURCE/'production/native-basis-process.py'
need(pin(read(supervisor))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire original supervisor')
spec=importlib.util.spec_from_file_location('adagrad3675_original_source_supervisor',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
logs=ROOT/'source-process';logs.mkdir()
argv=[sys.executable,'-I','-S','-B',str(SOURCE/'check_source.py'),'--source',str(SOURCE),'--manifest-sha256',pin(mraw)['sha256'],'--output',str(ROOT/'source-admission.json')]
save(logs/'request.json',dict(argv=argv,cwd=str(ROOT),timeout_seconds=1200))
terminal=P.execute(argv,logs,1200,cwd=ROOT,mirror_stderr=True);save(logs/'terminal.json',terminal)
for stream in ('stdout','stderr'):need(pin(read(logs/('runner.'+stream)))==dict(bytes=terminal[stream+'_bytes'],sha256=terminal[stream+'_sha256']),'whole original source stream')
need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr_bytes']==0 and terminal['timeout_seconds']==1200 and not any(terminal.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'all original source terminal predicates')
proof=json.loads(read(ROOT/'source-admission.json'));need(proof['status']=='PASS_COMPLETE_ADAGRAD_PUBLIC48_SOURCE_ONLY' and proof['files']==178 and proof['cases']==48 and proof['cycles']==384 and proof['snapshots']==3450,'entire unchanged original source gate')
print(json.dumps(dict(status='PASS_COMPLETE178_PUBLIC_SOURCE_WITH_EXACT_PARTITION_PATHS',source_manifest=pin(mraw),source_proof=pin(read(ROOT/'source-admission.json')))),flush=True)
argv=[sys.executable,'-I','-S','-B',str(SOURCE/'native/run_native.py'),'--build-output','/tmp/HeptaTorch-combined-core3675-native-H-v2/native-sampled-v1','--supervisor',str(supervisor),'--repository','/tmp/HeptaTorch-joint-training3471-H-v1/repository','--output',str(ROOT/'native-observed-v1'),'--manifest-sha256','3ca6e5c056892427761491a3273046836d3769a89ac7e6c157e7e56a5d60f539']
save(ROOT/'native-launch-intent.json',dict(argv=argv,original_observer_timeout_seconds=1200,original_resource_profile_timeout_seconds=3600))
os.execv(sys.executable,argv)
