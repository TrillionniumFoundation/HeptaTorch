import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
R=Path('/data/heptatorch-native2743-normal144-execution-v2')
OLD=Path('/data/heptatorch-native2743-normal144-v2-source-check-v2/repository/tests/typed_clone_view2743_native_v2')
FIXED=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2')
FIXED_REPO=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/repository')
ROOT=Path('/data/heptatorch-root26f138-r33-native2743')
PINS={'typed_clone_view2743_native_v2':'ec29a071e116b809bc34d00a78928bb29a8257a41d8ffb0d17ed49babde5a8ca',
 'fixed_torch_ci_v2':'39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46',
 'typed_retain48_ci_v1':'67026784ab878745e4ec543c3529ee37d29b17513db4af8a8398c57d5f7ac351',
 'typed_direct_view_clone2743_v1':'0aaf0aeaddbf6ad65d1f9f88bc92fbdf7449594298843481eb08bddc85874308'}
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
  blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+bytes([0])+raw).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
 'actual unoptimized -I -S -B source-only stage')
common_path=FIXED/'common.py'
need(pin(common_path.read_bytes())['sha256']=='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471','full fixed common')
spec=importlib.util.spec_from_file_location('normal144_stage_common',common_path)
common=importlib.util.module_from_spec(spec);spec.loader.exec_module(common)
source_inputs={}
source_inputs.update(common.source_manifest(OLD,PINS[OLD.name]))
source_inputs.update(common.source_manifest(FIXED,PINS[FIXED.name]))
raw=sys.stdin.buffer.read();data=json.loads(raw)
need(data['schema']=='heptatorch.normal144.exact-reference-source-stage.v1','entire exact stage input')
R.mkdir(parents=True,exist_ok=False);repo=R/'repository';repo.mkdir()
stage=R/'source-stage';stage.mkdir();(stage/'input.json').write_bytes(raw)
copied={}
def copy(source,target,expected=None):
 before=common.identity(source);body=common.read(source)
 need(expected is None or common.simple(before)==expected,'full exact source admission')
 target.parent.mkdir(parents=True,exist_ok=True)
 with target.open('xb') as stream:stream.write(body)
 os.chmod(target,before['mode'])
 after=common.identity(target)
 need(common.simple(after)==common.simple(before) and after['mode']==before['mode']
  and after['nlink']==1 and after['identity'][:2]!=before['identity'][:2],
  'new physical complete bytes and original mode without hardlink')
 source_inputs[str(source)]=before;copied[str(target)]=after
for original in (OLD,FIXED):
 for path in sorted(original.iterdir()):
  need(path.is_file() and not path.is_symlink(),'all and only ordinary complete source files')
  copy(path,repo/'tests'/original.name/path.name)
for row in data['files']:
 relative=common.safe(row['path']);body=row['content'].encode()
 need(pin(body)==row['pin'],'all staged reference source bytes match their immutable full Git blob')
 path=repo/relative;path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb') as stream:stream.write(body)
 path.chmod(0o644);copied[str(path)]=common.identity(path)
 need(common.simple(copied[str(path)])==common.simple(row['pin']),'entire source bytes physically written')
official=common.load_pins(FIXED)
for relative,wanted in official['reference_sources'].items():
 copy(FIXED_REPO/common.safe(relative),repo/common.safe(relative),common.simple(wanted))
index_relative=Path('reports/native_typed_clone2732_normal4_cloud_complete_v1/archive-index.json')
copy(ROOT/'repository'/index_relative,repo/index_relative,
 dict(bytes=1575659,sha256='54fbc1266dd95c7655c8023640c6e8505ac1420805717b64f51c47ca0322d416'))
compiled=[];manifests={}
for name,sha in PINS.items():
 manifests[name]=common.source_manifest(repo/'tests'/name,sha)
 for path in sorted((repo/'tests'/name).glob('*.py')):
  body=common.read(path);ast.parse(body);compile(body,str(path),'exec',dont_inherit=True,optimize=0)
  compiled.append(str(path))
native_check=common.module(repo/'tests/typed_clone_view2743_native_v2/verify-source.py','normal144_stage_native_checker').check()
direct_check=common.module(repo/'tests/typed_direct_view_clone2743_v1/verify-source.py','normal144_stage_direct_reference_checker').check()
common.unchanged(source_inputs);common.unchanged(copied)
need(not any(n=='torch' or n.startswith('torch.') for n in sys.modules),'no actual Torch during source staging')
result=dict(status='PASS_COMPLETE_NORMAL144_EXECUTION_REPOSITORY_SOURCE_STAGE_ONLY',source_inputs=source_inputs,
 copied_files=copied,manifests=manifests,compiled=compiled,native_check=native_check,direct_reference_check=direct_check,
 repository=str(repo),paired=str(ROOT/'new2743/paired'),basis_restored=str(ROOT/'normal4-basis-restored'),
 shared_fixed_environment_copied=False,old_reference_or_native_job_restarted=False,native_executed=False,
 Torch_executed=False,new_full_cold_build_executed=False,source_input=pin(raw))
common.save(stage/'report.json',result)
print(json.dumps(dict(status=result['status'],copied_files=len(copied),compiled=len(compiled),
 repository=str(repo),shared_fixed_environment_copied=False,native_executed=False,Torch_executed=False,
 report=pin((stage/'report.json').read_bytes())),sort_keys=True),flush=True)
