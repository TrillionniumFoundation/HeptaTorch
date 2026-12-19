"""Freeze115 complete sources and execute the original1200-second admission CLI."""
import gzip,base64,hashlib,importlib.util,json,os,re,sys,traceback
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-cumprod3844-complete-admission-H-v1')
CURRENT=Path('/tmp/HeptaTorch-float-cumprod3844-paired-native-H-v1')
PREVIOUS=Path('/tmp/HeptaTorch-f32-saved-binary-retains3840-H-v1')
PARENT_J=Path('/tmp/HeptaTorch-saved3840-complete-admission-H-v2')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,value):
 raw=value if isinstance(value,bytes)else encoded(value)
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw)
 path.chmod(0o644);need(path.read_bytes()==raw,'whole written bytes');return pin(raw)
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated interpreter')
need(len(sys.argv)==2 and re.fullmatch('[0-9a-f]{40}',sys.argv[1]),'actual source publication commit')
carrier_raw=sys.stdin.buffer.read(1048577)
need(pin(carrier_raw)==dict(bytes=460401,sha256='4cfc188413159d6da4546021085790b005cda7a8112bb1090789332f63952839'),'whole frozen source carrier')
carrier=json.loads(carrier_raw);need(carrier['schema']=='heptatorch.cumprod3844.complete-admission-carrier.v1','carrier schema')
packed=base64.b64decode(carrier['data_base64'],validate=True);need(pin(packed)==carrier['gzip'],'whole compressed source bytes')
raw=gzip.decompress(packed);need(pin(raw)==carrier['original']==dict(bytes=1379229,sha256='4d209714b843b4da3b37e4caac05bd03b833ccb9ab5ea8441d527f4820309b37'),'whole decompressed source bytes')
config=json.loads(raw);need(config['schema']=='heptatorch.cumprod3844.complete-admission-transport.v1' and len(config['files'])==115,'whole115 source population')
os.umask(0o022);ROOT.mkdir(exist_ok=False);save(ROOT/'source-carrier.json',carrier_raw);save(ROOT/'source-payload.json',raw)
package=ROOT/'package';package.mkdir();sources={}
for row in config['files']:
 rel=Path(row['path']);need(not rel.is_absolute()and '..'not in rel.parts and rel.as_posix()not in sources,'ordinary unique source path')
 data=row['content'].encode();need(pin(data)=={k:row[k]for k in('bytes','sha256')}and row['mode']==0o644
   and hashlib.sha1(b'blob '+str(len(data)).encode()+bytes([0])+data).hexdigest()==row['git_blob'],'entire frozen Git source and mode')
 save(package/rel,data);sources[rel.as_posix()]=pin(data)
roots=dict(source_root=CURRENT/'actual/source',build_root=CURRENT/'actual/native',
 basis=Path('/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis'),
 source_package=CURRENT/'package/source-package',runtime_package=CURRENT/'package',projection_package=CURRENT/'actual/projection-package',
 canonical=Path('/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/canonical800.hepta'),
 previous_source_root=PREVIOUS/'actual/source',previous_build_root=PREVIOUS/'actual/native/build',
 previous_basis=Path('/tmp/HeptaTorch-joint3837-public-entry-H-v2/actual/parent/inputs/build-basis'),
 previous_source_package=PREVIOUS/'package/source-package',previous_admission_package=PARENT_J/'package',
 previous_admission_report=PARENT_J/'actual/admission.json')
for p in roots.values():need(p.resolve(strict=True)==p,'whole explicit existing physical root')
binding=dict(schema='heptatorch.cumprod3844.complete-physical-binding.v1',roots={k:str(v)for k,v in roots.items()})
binding_raw=encoded(binding);binding_path=CURRENT/'actual/portable-admission-inputs.json'
save(ROOT/'input-binding.json',binding_raw);save(binding_path,binding_raw)
phases=[]
try:
 gate=module(package/'source_check.py','complete115_sources').validate()
 gate_pin=save(ROOT/'actual/source-check.json',gate)
 need(gate_pin==dict(bytes=59492,sha256='7d5e57a841202b2dfe080ec5bb77d92db77c1779af72ec254b78c13606a5c721'),'entire Primary/H source-gate equality')
 supervisor=package/'runtime/basis-process.py'
 need(pin(supervisor.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole unchanged original process supervisor')
 P=module(supervisor,'complete_admission_original_supervisor');control=ROOT/'admission-control';control.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(package/'run_admission.py')]
 for name in('source_root','build_root','basis','source_package'):argv+=['--'+name.replace('_','-'),str(roots[name])]
 argv+=['--output',str(ROOT/'actual/admission.json')]
 save(control/'request-intent.json',dict(argv=argv,cwd=str(ROOT),timeout_seconds=1200,source_publication_commit=sys.argv[1]))
 terminal=P.execute(argv,control,1200,cwd=ROOT,mirror_stderr=False)
 save(control/'terminal.json',terminal);phases.append(dict(name='complete-read-only-admission',terminal=terminal))
 need(terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']
  and terminal['stderr_bytes']==0 and terminal['timeout_seconds']==1200 and not any(terminal.get(k)for k in
  ('timed_out','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete original1200 child terminal')
 actual_raw=(ROOT/'actual/admission.json').read_bytes();actual=json.loads(actual_raw)
 need(actual['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'
  and actual['units']==31 and actual['products_per_side']==66 and actual['processes']==64 and actual['external_call_sites']==30931
  and actual['audit']==dict(process_attempts=0,Torch_import_attempts=0),'entire original admission predicates')
 for name,want in sources.items():need(pin((package/name).read_bytes())==want,'every whole source unchanged')
 need(binding_path.read_bytes()==binding_raw,'entire physical binding unchanged')
 report=dict(status='PASS_COMPLETE3844_READ_ONLY_PHYSICAL_ADMISSION',source=actual['source'],native=actual['native'],
  source_publication_commit=sys.argv[1],source_files=115,source_gate=gate_pin,actual_admission=pin(actual_raw),
  units=31,products_per_side=66,processes=64,external_call_sites=30931,original_global_patch_capacity=32768,
  original_phase_timeout_seconds=1200,audit=actual['audit'],all_sources_unchanged=True,all_original_limits_preserved=True,
  whole_physical_inputs=len(actual['inputs']),phases=phases,Torch_executed=False,new_native_executed=False,
  original35_qualified=False,numerical_qualification_granted=False,full_PyTorch_rewrite_complete=False)
 save(ROOT/'report.json',report);print(json.dumps({k:v for k,v in report.items()if k!='phases'},sort_keys=True),flush=True)
except BaseException:
 save(ROOT/'failure.json',dict(status='FAIL_COMPLETE3844_PHYSICAL_ADMISSION',error=traceback.format_exc(),phases=phases));raise
