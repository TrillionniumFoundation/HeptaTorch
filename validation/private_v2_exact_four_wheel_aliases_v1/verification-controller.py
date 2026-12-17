import hashlib,json,os,stat,sys,traceback
from pathlib import Path
root=Path('/data/heptatorch-26f138-private-v2-wheel-alias4-v1');out=root/'verification-v1';out.mkdir()
sys.path.insert(0,str(root));import wheel_alias4 as adapter
attempts=[]
def audit(event,args):
 if event in ('subprocess.Popen','os.system','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty') or event.startswith(('os.exec','os.spawn')):
  attempts.append(event);raise AssertionError(('process forbidden',event))
 if event=='import' and str(args[0]).split('.')[0]=='torch':
  attempts.append('torch import');raise AssertionError('Torch forbidden')
sys.addaudithook(audit)
report=dict(schema='heptatorch.private-v2.exact-four-aliases.independent-full-replay.v1',status='FAIL',processes_attempted=attempts)
try:
 original=Path('/data/heptatorch-26f138-public2541-v3/repository/tests/rankn_float_copysign_v1/reference_environment.py')
 current=adapter.verify(adapter.PREFIX,adapter.WHEEL,adapter.MANIFEST,original)
 oldroot=Path('/data/heptatorch-26f138-f64-arithmetic-u64max2504-v1/preflight/public_f64_arithmetic/execution-v1')
 oldraw=[(oldroot/('private-'+phase+'.json')).read_bytes() for phase in ('before','after')]
 assert oldraw[0]==oldraw[1]
 historical=json.loads(oldraw[0]);assert adapter.historical_equal(historical,current)
 installed={}
 for path in sorted(adapter.PREFIX.rglob('*')):
  if path.is_dir():continue
  before=path.lstat();state=hashlib.sha256();count=0
  with path.open('rb') as stream:
   while block:=stream.read(1<<20):state.update(block);count+=len(block)
  assert adapter.physical(path.lstat())==adapter.physical(before) and count==before.st_size
  installed[str(path)]=dict(**adapter.physical(before),sha256=state.hexdigest())
 assert len(installed)==17482 and not attempts
 report.update(status='PASS_COMPLETE_ALIAS4_PRIVATE_REPLAY',current_private_verification=current,historical_private_verification=historical,
  historical_bytes=len(oldraw[0]),historical_sha256=hashlib.sha256(oldraw[0]).hexdigest(),historical_before_after_bytes_equal=True,
  all_installed_files=installed,all_installed_file_bytes=sum(p['bytes'] for p in installed.values()),source_inputs={str(p):adapter.identity(p.read_bytes()) for p in sorted(root.iterdir()) if p.is_file()},
  all_actual_original_source_member_mode_copy_predicates_used=True,native_executed=False,Torch_executed=False,processes_executed=False)
except BaseException as error:
 report.update(error=repr(error),traceback=traceback.format_exc())
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
with (out/'report.json').open('xb') as f:f.write(raw)
print(json.dumps(dict(status=report['status'],report_bytes=len(raw),report_sha256=hashlib.sha256(raw).hexdigest(),files=len(report.get('all_installed_files',{})),error=report.get('error'))),flush=True)
sys.exit(0 if report['status'].startswith('PASS_') else 1)
