import contextlib,hashlib,importlib.util,io,json,os,stat,sys
from pathlib import Path,PurePosixPath
ROOT=Path('/tmp/HeptaTorch-adam-default-step3695-native-H-v1')
BASIS=Path('/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/package')
TRANSPORT=Path('/tmp/HeptaTorch-adam-default-step3695-native-transport-v1.json')
EXPECTED={"bytes":194998,"sha256":"be4cf09e9bef0c955939f9cf3af446a8cbf19b6ecd9906845024b230d1edac7c"}
MANIFEST={"bytes":4401,"sha256":"152a07f6c0b01542712d074440d78dca8b3bb502dab3761c885a8efaec07c177"}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary full input')
 raw=path.read_bytes();b=path.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole input');return raw
def save(path,value):
 with path.open('x') as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated complete native stage')
need(not Path('/tmp/HeptaTorch-combined-core3675-native-H-v1').exists(),'original future-fenced UNKNOWN output remains absent')
raw=read(TRANSPORT);need(pin(raw)==EXPECTED,'complete new source transport')
payload=json.loads(raw);need(payload['schema']=='heptatorch.adam3695.native-package-transport.v1' and len(payload['files'])==22 and len({r['path'] for r in payload['files']})==22,'all22 complete source files')
need(not ROOT.exists(),'fresh independent paired Adam3695 output');ROOT.mkdir();package=ROOT/'package';package.mkdir()
for row in payload['files']:
 name=PurePosixPath(row['path']);need(not name.is_absolute() and '..' not in name.parts and str(name)==row['path'],'ordinary relative source')
 data=row['content'].encode();need(pin(data)=={k:row[k] for k in ('bytes','sha256')},'whole source transport row')
 target=package/str(name);target.parent.mkdir(parents=True,exist_ok=True)
 with target.open('xb') as stream:stream.write(data)
 target.chmod(0o644);need(read(target)==data,'whole source write')
manifest_raw=read(package/'native-source-manifest.json');need(pin(manifest_raw)==MANIFEST,'whole frozen native source manifest');manifest=json.loads(manifest_raw)
need(set(manifest['files'])=={p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}-{'native-source-manifest.json'},'exact complete package population')
for name,want in manifest['files'].items():need(pin(read(package/name))==want,'all complete actual source files')
spec=importlib.util.spec_from_file_location('adam3695_whole_builder_verifier',package/'verify_build.py');V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V)
capture=io.StringIO()
with contextlib.redirect_stdout(capture):
 verified=V.main(['--basis-native',str(BASIS),'--source-proof','/tmp/HeptaTorch-adam-default-step3695-source-H-v1/source/source-admission.json'])
need(json.loads(capture.getvalue())==verified and verified['status']=='PASS_COMPLETE_ADAM3695_BUILD_SOURCE_ONLY' and verified['total_build_inverses']==12 and verified['all_original_limits_and_terminal_predicates_unchanged'],'complete actual new and original build verifier')
save(ROOT/'native-package-admission.json',verified)
lock=json.loads(read(package/'native-builder-lock.json'));original=BASIS/'source-package/basis-core3692/basis-core3675/basis-core3670'
need(len(lock['builder_pins'])==8,'all original builders')
for name,want in lock['builder_pins'].items():need(pin(read(original/'frozen-builder'/name))==want,'entire original frozen builder')
for name in ('compiler','linker'):need(pin(read(Path(lock[name])))==lock['tool_pins'][name],'entire original native tool')
parent=Path('/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1/build/source/aggregate.hepta')
actual=Path('/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/native-sampled-v1/build/source/aggregate.hepta')
need(pin(read(parent))==manifest['production_parent'] and pin(read(actual))==manifest['actual_parent_source'],'whole original and current actual parent sources')
need(read(TRANSPORT)==raw,'whole frozen transport unchanged')
print(json.dumps(dict(status=verified['status'],source=verified['source'],source_files=22,original_native_files=364,total_build_inverses=12,source_controls=len(verified['source_corruption_controls']))),flush=True)
argv=[sys.executable,'-I','-S','-B',str(package/'resource_build.py'),'--parent',str(parent),'--basis-native',str(BASIS),'--actual-parent',str(actual),'--builder',str(original/'frozen-builder'),'--compiler',lock['compiler'],'--linker',lock['linker'],'--supervisor',str(package/'native-basis-process.py'),'--repository','/tmp/HeptaTorch-joint-training3471-H-v1/repository','--output',str(ROOT/'native-sampled-v1')]
save(ROOT/'resource-launch-intent.json',dict(argv=argv,original_resource_controller_timeout_seconds=3600,original_phase_timeout_seconds=1200))
os.execv(sys.executable,argv)
