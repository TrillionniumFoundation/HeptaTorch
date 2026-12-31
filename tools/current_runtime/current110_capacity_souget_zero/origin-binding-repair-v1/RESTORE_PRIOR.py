"""Recover only exact previously published controls and original CI fixtures."""
import ast,base64,gzip,hashlib,json,shutil,zipfile
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-capacity-zero-origin-binding-repair-v1')
DURABLE=Path('/workspace/heptatorch-capacity-zero-origin-binding-repair-v1')
ZIP=Path('/dev/shm/heptatorch-root-zero52956927656/complete.zip')
OLD=Path('/workspace/heptatorch-capacity-souget-zero-formal-v1')
PREFIX='runtime/current110_capacity_souget_zero'
TEST='tests/current110_capacity_souget_zero/origin-binding-repair-v1'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def new(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole restored readback '+str(p))
def main():
 repo=ROOT/'prior';need(not repo.exists(),'create-only prior restoration')
 const=json.loads((ROOT/'PRIOR_CHECK_CONSTANTS.json').read_bytes());expected=const['EXPECTED'];paths=const['PATHS']
 gzipraw=(ROOT/'PRIOR_COMPLETE_OVERLAY_INVERSES.json.gz').read_bytes();need(pin(gzipraw)==const['INVERSE'],'whole prior14 gzip')
 doc=json.loads(gzip.decompress(gzipraw));need(len(doc['files'])==14,'all14 old inverse chains')
 for row in doc['files']:
  b=row['after']['whole_utf8'].encode();name=paths[row['name']];need(pin(b)==expected[name],'complete published chain endpoint');new(repo/name,b)
 new(repo/'tools/current_runtime/current110_capacity_souget_zero/COMPLETE_OVERLAY_INVERSES.json.gz',gzipraw)
 new(repo/'tests/current110_capacity_souget_zero/CHECK_FORMAL.py',(ROOT/'PRIOR_CHECK_FORMAL.py').read_bytes())
 fetched={'workflow.json':'.github/workflows/current110-capacity-souget-zero.yml'}
 for name in ('ROOT_PROFILE_METADATA_RELATION.json','OWNERS_V9_COMPLETE_RELATION.json','CAPACITY_COMPLETE_FUNCTION_INVERSE.json','SOUGET_COMPLETE_FUNCTION_INVERSE.json','VIEW_COMPLETE_FUNCTION_INVERSE.json'):
  fetched[name]='tools/current_runtime/current110_capacity_souget_zero/'+name
 for local,dest in fetched.items():
  b=(ROOT/'fetched'/local).read_bytes();need(pin(b)==expected[dest],'whole Git-fetched component');new(repo/dest,b)
 archive=ZIP.read_bytes();need(pin(archive)==dict(bytes=25165920,sha256='bbab42962635cf6416726ac2cad61e5409a52a4147563a45480515e9198b1f37'),'entire failed original ZIP')
 fixtures={};restored=[]
 with zipfile.ZipFile(ZIP)as z:
  for info in z.infolist():
   if not info.filename.startswith('restored/')or info.is_dir():continue
   n=info.filename[len('restored/'):];need('..'not in Path(n).parts,'ordinary restored path');b=z.read(info);dest=repo/PREFIX/n
   if dest.exists():need(dest.read_bytes()==b,'published and original CI whole equality')
   else:new(dest,b)
   restored.append(dict(path=n,**pin(b),CRC32=info.CRC))
  names={'ACTUAL_PROFILE.json':'restored/PROFILE.json','ACTUAL_SOURCE_REPORT.json':'source/REPORT.json','ACTUAL_FRESH65_REPORT.json':'native/result/REPORT.json','ACTUAL_COMPLETE110_INPUT_BINDING.json':'native/result/COMPLETE110_INPUT_BINDING.json','ACTUAL_FAILED_MACHINE_REPORT.json':'machine/result/REPORT.json','ACTUAL_MACHINE_REQUEST.json':'machine/result/REQUEST.json'}
  for name,member in names.items():
   b=z.read(member);new(repo/TEST/name,b);fixtures[name]=dict(path=TEST+'/'+name,zip_member=member,**pin(b))
 index=Path('/workspace/heptatorch-owner-capacity-machine-origin-repair-v1/install/tools/current_runtime/current110_owner_capacity/EXPECTED_SOURCE_INDEX.json').read_bytes()
 need(pin(index)==dict(bytes=23305,sha256='75e0894da68bb939a41187b8dec61cf6292f7266b4269613c3ba585f04e307fb'),'entire original source origin index')
 other=Path('/workspace/heptatorch-precision-owner-capacity-v1/actual-source-v3-small/SOURCE_INDEX.json').read_bytes();need(index==other,'independent complete original index copy')
 new(repo/TEST/'ACTUAL_SOURCE_ORIGIN_INDEX.json',index);fixtures['ACTUAL_SOURCE_ORIGIN_INDEX.json']=dict(path=TEST+'/ACTUAL_SOURCE_ORIGIN_INDEX.json',origin='complete preserved original capacity SOURCE_INDEX, same full bytes as independent actual-source-v3-small copy',**pin(index))
 oldmachine=(repo/paths['machine']).read_bytes();new(repo/TEST/'PRIOR_MACHINE.py',oldmachine);fixtures['PRIOR_MACHINE.py']=dict(path=TEST+'/PRIOR_MACHINE.py',origin='published cp107 complete machine64 controller',**pin(oldmachine))
 source=Path('/workspace/heptatorch-owner-bulk-formal-v3/frozen-repository')
 copies=json.loads((OLD/'EXACT_FORMAL_INPUT_COPIES.json').read_bytes())
 copied=[]
 for row in copies['files']:
  if not row['path'].startswith('tests/current110_original3043/original/'):continue
  b=(source/row['path']).read_bytes();need(pin(b)=={k:row[k]for k in ('bytes','sha256')},'entire original3043 frozen input');new(repo/row['path'],b);copied.append(row)
 need(len(copied)==23 and len(restored)==114,'all23 originals and114 actual restored files')
 for n,p in expected.items():need(pin((repo/n).read_bytes())==p,'all25 published prepared overlay '+n)
 profile=json.loads((repo/PREFIX/'PROFILE.json').read_bytes());need(len(profile['files'])==110,'original110 fixed source population')
 for n,p in profile['files'].items():need(pin((repo/PREFIX/n).read_bytes())==p,'entire restored source110')
 report=dict(schema='heptatorch.capacity-zero.machine-origin-repair.recovery.v1',status='PASS_COMPLETE_PRIOR_AND_ORIGINAL_FIXTURE_RECOVERY',archive=pin(archive),archive_run=52956927656,archive_job=163960098890,archive_artifact=18327700456,prior_commit='6c96bf2c8bd20bc866a665dff8353be49973835a',prepared_files=len(expected),restored=restored,fixtures=fixtures,original3043_input_files=copied,native_executed=False,CI_executed=False)
 new(DURABLE/'ACTUAL_RECOVERY_REPORT.json',enc(report));new(ROOT/'FIXTURES.json',enc(fixtures));print(json.dumps(dict(status=report['status'],report=pin(enc(report)),fixtures=len(fixtures)),sort_keys=True))
if __name__=='__main__':main()
