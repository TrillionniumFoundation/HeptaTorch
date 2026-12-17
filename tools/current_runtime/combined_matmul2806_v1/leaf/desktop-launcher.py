"""Materialize frozen lowrank Half/BFloat16 leaf HIA and run both complete cold builds."""
import ast,hashlib,importlib.util,inspect,json,os,sys,traceback
from pathlib import Path
R=Path('/data/heptatorch-native-lowrank-half-leaf2780-candidate-v3')
PARENT=Path('/data/heptatorch-native2774-v12-retained160-candidate-v1/paired/composed/aggregate.hepta')
PROJECT=Path('/data/heptatorch-root26f138-r33-native2743/new2743/project')
TOOLS=Path('/data/heptatorch-native2774-v12-retained160-candidate-v1/paired/native-first/toolchain')
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2)+'\n')
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'actual -I -S -B')
raw=sys.stdin.buffer.read();request=json.loads(raw);files=request['files']
manifest_raw=files['source-manifest.json'].encode();need(pin(manifest_raw)==request['manifest'],'whole immutable source manifest')
manifest=json.loads(manifest_raw);need(set(files)==set(manifest['files'])|{'source-manifest.json'},'complete exact frozen source population')
for name,row in manifest['files'].items():
 need('/' not in name and name not in ('.','..') and pin(files[name].encode())==row,'complete ordinary package source')
 if name.endswith('.py'):ast.parse(files[name],filename=name)
need(hashlib.sha256(PARENT.read_bytes()).hexdigest()==manifest['parent']=='2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8','complete exact original2774 parent')
deps=json.loads(files['build-dependencies.json'])
for name,expected in deps['project_inputs'].items():
 b=(PROJECT/name).read_bytes();need({k:pin(b)[k] for k in ('bytes','sha256')}==expected,'complete original project dependency '+name)
for label,name in (('compiler','stack-module-compiler'),('linker_image16','stack-linker-session')):
 b=(TOOLS/name).read_bytes();need({k:pin(b)[k] for k in ('bytes','sha256')}==deps[label],'complete original native toolchain '+name)
R.mkdir(parents=True,exist_ok=False);source=R/'source';source.mkdir()
for name,text in files.items():
 p=source/name;p.write_bytes(text.encode());p.chmod(0o644);need(pin(p.read_bytes())==pin(text.encode()),'materialized whole source '+name)
(R/'request.json').write_bytes(raw)
spec=importlib.util.spec_from_file_location('whole_original_process_lowrank_half',source/'process.py');process=importlib.util.module_from_spec(spec);sys.modules[spec.name]=process;spec.loader.exec_module(process)
need(hashlib.sha256((source/'process.py').read_bytes()).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','whole original supervisor')
command=[sys.executable,'-I','-S','-B',str(source/'build.py'),'--project',str(PROJECT),'--parent',str(PARENT),'--compiler',str(TOOLS/'stack-module-compiler'),'--linker-image16',str(TOOLS/'stack-linker-session'),'--output',str(R/'paired'),'--timeout','900']
directory=R/'cold-process';directory.mkdir()
inspect.signature(process.execute).bind(command,directory,2400,cwd=R)
save(R/'source-admission.json',dict(status='PASS_FROZEN_SOURCE_AND_ORIGINAL_TOOLCHAIN',source_manifest=pin(manifest_raw),parent_sha256=manifest['parent'],source_sha256=manifest['source'],native_executed=False))
receipt=None;summary=None;failure=None
try:
 receipt=process.execute(command,directory,2400,cwd=R)
 need(receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0 and not receipt.get('timed_out') and not receipt.get('forced_cleanup') and not receipt.get('cleanup_errors') and not receipt.get('running_descendants_after_cleanup'),'complete actual independent cold supervisor terminal')
 report=json.loads((R/'paired/report.json').read_bytes())
 need(report['status']=='PASS_LOWRANK_HALF_LEAF2780_PAIRED_COLD_BUILD_ONLY' and report['functions']==2780 and report['source']['sha256']==manifest['source'] and report['complete_products_identical'] and report['complete_parent_inverse'] and report['all_inputs_unchanged'],'complete lowrank leaf paired result')
 summary=dict(status='PASS_LOWRANK_HALF_LEAF2780_COMPLETE_PAIRED_COLD_ONLY',source=report['source'],native_sha256=report['native_sha256'],functions=report['functions'],paired_products=report['paired_artifacts'],units={k:v['units'] for k,v in report['builds'].items()},report=pin((R/'paired/report.json').read_bytes()),native_numerics_executed=False,Torch_executed=False,clone_and_backward_not_yet_implemented_in_this_increment=True)
 print(json.dumps(summary,sort_keys=True),flush=True)
except BaseException as exc:
 failure=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc());raise
finally:
 save(R/'outcome.json',dict(schema='heptatorch.lowrank-half-leaf2780.desktop-cold-authority.v1',status=summary['status'] if summary else 'FAIL_LOWRANK_HALF_LEAF2780_COLD',summary=summary,failure=failure,receipt=receipt,original2774_source_qualification_not_transferred=True))
