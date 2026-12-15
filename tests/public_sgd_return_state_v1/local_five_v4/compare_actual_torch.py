#!/usr/bin/env python3
"""Actual fixed-wheel Torch isclose on all five new consumer captures.

No native execution or optimizer algorithm is performed. This local same-wheel
numeric diagnostic does not claim the original eleven-predicate private oracle
qualification: this environment has an observed local-wheel direct_url.
"""
import ast,hashlib,importlib.metadata,importlib.util,json,os,platform,resource,sys,time,traceback
from pathlib import Path

R=Path(__file__).resolve().parent
P=R/'repository/tests/public_sgd_owned_state_v1'
WHEEL=Path('/tmp/heptatorch_d911/torch-recovery-2/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl')
ANCHOR=Path('/workspace/scratch/96be4b2d4f31/native_ops/owned_sgd_native99_recovered_v1/compatibility/pytorch-official-wheel-members.json')
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(path):
 path=Path(path);s=path.stat();h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(s.st_size).encode()+b'\0');n=0
 with path.open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b);g.update(b);n+=len(b)
 e=path.stat();fields=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(fields(s)==fields(e)and n==s.st_size,'entire input stable')
 return dict(bytes=n,sha256=h.hexdigest(),git_blob_sha1=g.hexdigest(),metadata=list(fields(s)))
def save(path,value):
 with path.open('x')as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
def all_proc(path):
 with open(path,'rb')as f:return b''.join(iter(lambda:f.read(1<<16),b''))
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);sys.modules[name]=module
 exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),module.__dict__);return module
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize,'original comparison flags')
 need(sys.version_info[:2]==(3,12)and sys.implementation.name=='cpython'and platform.machine()=='x86_64','actual CPython3.12 x86-64')
 out=R/'actual-torch-isclose-v1';out.mkdir(exist_ok=False)
 frozen={}
 def bind(path,sha=None):
  row=pin(path)
  if sha is not None:need(row['sha256']==sha,'complete frozen source/input')
  frozen[str(path)]=row
  return row
 report=dict(schema='heptatorch.public-state-migration.actual-wheel-numeric-diagnostic.v1',status='RUNNING',
  qualification=False,original_private_reference_eleven_replayed=False,
  custody_scope='Full fixed wheel and all12567 immutable official installed members before/after; actual mappings and interpreter.',
  local_wheel_installation_not_original_private_environment=True,
  original_explicit_state283='OPEN_HISTORICAL_DIFFERENT_API',Version_exceptions_allowed=0,
  native_executed=False,optimizer_algorithm_executed=False,reference_schedules_reexecuted=False,
  actual_argv=list(sys.orig_argv))
 started=time.monotonic()
 try:
  bind(Path(__file__).resolve())
  bind(R/'official_member_helper.py','37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd')
  bind(ANCHOR,'0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0')
  wheel=bind(WHEEL,'0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3')
  need(wheel['bytes']==209530490,'complete original fixed wheel')
  reference_path=R/'original-official-five/observations.json'
  bind(reference_path,'27aef9bc42178addbe119b38e7a94d987f926c1f7061b714c1265b52c3a4ddce')
  reference=json.loads(reference_path.read_bytes())
  need(reference['cases']==5 and reference['steps']==288,'same whole original official five')
  plan=P/'plan.json';bind(plan,'899e57decc8244e8f207bd3057814c27470b9e4a697b737326f4ed968b32b1a2')
  recipes=json.loads(plan.read_bytes())['independent_groups']['original_schedule5']['schedules']
  native=[];proofs=[]
  for i in range(1,6):
   directory=R/'restored-original-actual'/('case-'+str(i))if i<5 else R/'case5-bounded-native-v1'
   path=directory/'case-report.json';current=bind(path);row=json.loads(path.read_bytes())
   pure=R/('pure-case'+str(i)+'-v1/report.json');bind(pure);proof=json.loads(pure.read_bytes())
   need(proof['status']=='PASS_BOUNDED_COMPLETE_MIGRATION_PURE_ONE_ORIGINAL_SCHEDULE'
        and proof['phase']=='pure'and proof['index']==i and proof['qualification']is False,'actual complete pure replay')
   need(proof['case_report']==current and proof['pure']['complete_case_report_equal']is True
        and proof['pure']['complete_original_transport_and_event_bytes_consumed']is True
        and proof['changed_inputs']==[] and proof['Version_exceptions_allowed']==0,'entire same-record pure identity and predicates')
   need(row['status']=='PASS_PUBLIC_STATE_MIGRATION_STRUCTURE_VERSION_PENDING_OFFICIAL_NUMERIC'
        and len(row['steps'])==recipes[i-1]['steps'] and row['reclamation']['complete_eight_tables_reclaimed']is True,'complete actual native case')
   native.append(row);proofs.append(proof)
  need([len(x['steps'])for x in native]==[64,64,64,64,32],'all original288 steps')
  sys.path.insert(0,str(P))
  from common import need as original_need
  helper=load(R/'official_member_helper.py','migration_official_members')
  comparison=load(P/'torch_compare.py','migration_original_torch_comparison')
  pair=load(P/'schedule_tensor.py','migration_original_raw_pair')
  bind(P/'torch_compare.py','b14d33b3b8ce494dbc793a26f7aa00a0557f3abdc0e7b5eea355ebfe4110ea25')
  bind(P/'schedule_tensor.py','ecb9ccbfb012fae1d205598606e0280c8e30c094010078901373aba4b4289c9a')
  source=P/'compare_schedule5.py';bind(source)
  tree=ast.parse(source.read_bytes(),filename=str(source));selected=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='execute']
  need(len(selected)==1,'one entire original numerical traversal')
  namespace=dict(need=original_need,traceback=traceback)
  exec(compile(ast.Module(body=selected,type_ignores=[]),str(source),'exec',dont_inherit=True,optimize=0),namespace)
  for name in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[name]='1'
  os.environ['ATEN_CPU_CAPABILITY']='avx2'
  need('torch'not in sys.modules,'Torch admission precedes actual import')
  import torch
  need(str(torch.__version__)=='2.15.0+cpu'and torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','actual fixed wheel version/build')
  need(all(getattr(torch.version,x,None)is None for x in ('cuda','hip','xpu')),'CPU-only fixed build')
  torch.set_num_threads(1);torch.set_num_interop_threads(1)
  need(torch.backends.cpu.get_cpu_capability()=='AVX2','actual AVX2')
  anchor=json.loads(ANCHOR.read_bytes());before=helper.installed_members(torch,anchor);save(out/'installed-before.json',before)
  maps=all_proc('/proc/self/maps');(out/'maps-before.bin').write_bytes(maps)
  need(str(Path(before['root'])/'torch/lib/libtorch_cpu.so').encode()in maps,'actual fixed libtorch mapping')
  distribution=importlib.metadata.distribution('torch')
  report['observed_environment']=dict(python=sys.version,executable=sys.executable,python_identity=pin(Path(sys.executable).resolve()),
   torch_version=str(torch.__version__),torch_git=torch.version.git_version,direct_url=json.loads(distribution.read_text('direct_url.json')),
   platform=dict(system=sys.platform,machine=platform.machine()),flags={k:getattr(sys.flags,k)for k in ('isolated','ignore_environment','no_user_site','dont_write_bytecode','optimize')})
  rows=namespace['execute'](torch,reference['rows'],native,recipes,comparison,pair)
  save(out/'comparisons.json',rows)
  after=helper.installed_members(torch,anchor);save(out/'installed-after.json',after)
  need(before==after,'complete12567 immutable official installed bytes unchanged')
  maps_after=all_proc('/proc/self/maps');(out/'maps-after.bin').write_bytes(maps_after)
  need(str(Path(after['root'])/'torch/lib/libtorch_cpu.so').encode()in maps_after,'actual fixed libtorch after')
  report.update(cases=len(rows),steps=sum(x['steps']for x in rows),numeric_queries=sum(x['numeric_queries_attempted']for x in rows),
   numeric_values=sum(x['compared_values_passed']for x in rows),numeric_requested=sum(x['numeric_elements_requested']for x in rows),
   failed_queries=sum(len(x['errors'])for x in rows),max_absolute_error=max(x['max_absolute_error']for x in rows),
   original_execute_whole_AST_sha256=hashlib.sha256(ast.dump(selected[0],include_attributes=False).encode()).hexdigest(),
   full_pure_frames=sum(x['frames']for x in proofs),full_pure_Owner=sum(x['full_Owner_captures']for x in proofs),
   immutable_members=before['count'],actual_Torch_executed=True)
  need(report['cases']==5 and report['steps']==288 and report['failed_queries']==0 and report['numeric_values']==report['numeric_requested']
       and all(x['status']=='PASS_ALL_ORIGINAL_TORCH_ISCLOSE'for x in rows),'every unchanged original Torch numerical predicate')
  need(all(pin(Path(path))==value for path,value in frozen.items()),'complete original inputs unchanged after real comparison')
  report['status']='PASS_ACTUAL_FIXED_WHEEL_TORCH_ISCLOSE_ALL288_LOCAL_DIAGNOSTIC'
 except BaseException as error:
  report.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
  traceback.print_exc()
 finally:
  report.update(inputs=frozen,elapsed_seconds=time.monotonic()-started,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  save(out/'report.json',report)
  print(json.dumps({k:report.get(k)for k in ('status','cases','steps','numeric_queries','numeric_values','failed_queries','max_absolute_error','max_rss_kib')},sort_keys=True),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
