import hashlib,json,os,stat,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path('/dev/shm/heptatorch-precision-capacity-applications-v2')
ZIP=Path('/tmp/heptatorch-capacity-success-52890534942/complete.zip')
REPO=Path('/home/runner/work/HeptaTorch/HeptaTorch')
RUN=Path('/home/runner/work/_temp/heptatorch-current110-capacity-52890534942-1')
OLD=Path('/workspace/heptatorch-precision-capacity-ci-v2')
INTEGRATION=Path('/workspace/heptatorch-precision-capacity-integration-v2/prepared')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(x,m):
 if not x:raise AssertionError(m)
def put(p,b,expected=None):
 need(not p.exists()and not p.is_symlink(),'create-only fixture '+str(p))
 need(not any(q.is_symlink()for q in p.parents),'ordinary fixture parents')
 if expected is not None:need(pin(b)=={k:expected[k]for k in('bytes','sha256')},'exact source pin '+str(p))
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete source readback');return dict(path=str(p),**pin(b))
need(not REPO.exists()and not RUN.exists(),'both historical paths absent before isolated fixture creation')
h=hashlib.sha256();count=0
with ZIP.open('rb')as f:
 while True:
  b=f.read(1048576)
  if not b:break
  h.update(b);count+=len(b)
need(count==49127382 and h.hexdigest()=='6e18088757d129118055712b0e85d0fb274b2a323d59cfdf5753d76732a29162','complete genuine CI ZIP')
REPO.mkdir(parents=True);RUN.mkdir(parents=True)
report=dict(schema='heptatorch.capacity-applications.local-genuine-ci-fixture.v2',origin='complete immutable CI52890534942 artifact and exact frozen control sources',original_JSON_bytes_rewritten=False,historical_paths_changed=False,native_execution=False,H_execution=False,CI_application_qualification=None,zip=dict(path=str(ZIP),bytes=count,sha256=h.hexdigest()),artifact=[],source=[])
with zipfile.ZipFile(ZIP)as z:
 inv=json.loads(z.read('_capacity-collection/COMPLETE_ARTIFACT_INVENTORY.json'))
 seen=set()
 for info in z.infolist():
  n=PurePosixPath(info.filename);need(not n.is_absolute()and '..'not in n.parts and str(n)==info.filename and info.filename not in seen,'unique canonical artifact member');seen.add(info.filename)
  need(not info.is_dir()and not stat.S_ISLNK(info.external_attr>>16),'ordinary exact artifact file')
  raw=z.read(info);need(len(raw)==info.file_size,'whole CRC-checked member')
  expected=inv['files'].get(info.filename)
  row=put(RUN.joinpath(*n.parts),raw,expected);report['artifact'].append(row)
 for info in z.infolist():
  if info.filename.startswith('restored/'):
   name=info.filename[len('restored/'):];report['source'].append(put(REPO/'runtime/current110'/name,z.read(info)))
 manifest=json.loads((INTEGRATION/'ASSETS.json').read_bytes())
 for name,row in manifest['files'].items():report['source'].append(put(REPO/'tools/current_runtime/current110_capacity_v2'/name,(OLD/name).read_bytes(),row))
 for name in('ASSETS.json','CI_INTEGRATION_CONTRACT.json'):report['source'].append(put(REPO/'tests/current110_capacity'/name,(INTEGRATION/name).read_bytes()))
 report['source'].append(put(REPO/'tools/current_runtime/current110_capacity_ci.py',(INTEGRATION/'current110_capacity_ci.py').read_bytes()))
 for name in('current110.py','current110_supervised65.py','current110_machine64.py'):
  report['source'].append(put(REPO/'tools/current_runtime'/name,(OLD/'original'/name).read_bytes()))
 rows=json.loads((ROOT/'fixture-toolchain/EXACT.json').read_bytes())
 for row in rows:
  b=(ROOT/'fixture-toolchain'/row['name']).read_bytes()
  if pin(b)!= {k:row[k]for k in('bytes','sha256')}:
   need(b.endswith(b'\n\n')and pin(b[:-1])=={k:row[k]for k in('bytes','sha256')},'only known apply-patch terminal LF');b=b[:-1]
  report['source'].append(put(REPO/'tools/current_runtime/current110_toolchain'/row['name'],b,row))
 b=z.read('toolchain/build/inputs/original-bootstrap-capsule.tar.xz')
 report['source'].append(put(REPO/'tools/current_runtime/current110_toolchain/bootstrap.tar.xz',b,dict(bytes=292156,sha256='9a8b8c92b1745ac5e27272cb711ff08f79595f79d37873e99c79764fd5014641')))
 for name in('CI_ADMISSION.py','TRANSITION.py'):
  report['source'].append(put(REPO/'tools/current_runtime/current110_capacity_apps'/name,(ROOT/'prepared'/name).read_bytes()))
 for stage in('source','toolchain','native','machine','capacity-semantics','capacity-prepare','capacity-native','capacity-machine','capacity-readback'):
  d=json.loads(z.read(stage+'/REPORT.json'))
  for row in d['input_files']:
   if 'commit_path'in row:
    need(pin(Path(row['path']).read_bytes())=={k:row[k]for k in('bytes','sha256')},'every original committed input recovered exactly')
report.update(status='PASS_COMPLETE_LOCAL_GENUINE_CI_FIXTURE',artifact_files=len(report['artifact']),source_files=len(report['source']))
out=ROOT/'LOCAL_REAL_CI_FIXTURE.json';need(not out.exists(),'fresh fixture report');out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],artifact_files=report['artifact_files'],source_files=report['source_files'],report=pin(out.read_bytes())),sort_keys=True))
