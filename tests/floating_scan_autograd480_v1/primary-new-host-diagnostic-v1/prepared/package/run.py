#!/usr/bin/env python3
"""PRIMARY_NEW_HOST_DIAGNOSTIC: original480, exact image, unchanged observer/reference.\nHistorical desktop physical custody is not re-executed or reassigned.\n"""
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
ROOT=Path('/run/heptatorch-scan3924-primary-diagnostic-v1')
PACKAGE=ROOT/'observer'
OUTPUT=ROOT/'native-actual-v1'
IMAGE=dict(bytes=13639680,sha256='b47e9aac4c797c3f4a7218b25309127dba97b022166eb1dd83ddd6275ad73315')
BUILD=dict(bytes=48230,sha256='e08652c175012f3638fdb0ea8d29c33dffc53ce97a394c820feb7723a164355c')
PROOF=dict(bytes=194339,sha256='e23171cdb7e3780dd169a77b0baf9fb5541dd192cc8900d17f70efebc0e377ad')
LIMITS=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
INPUTS={}
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary physical input')
 b=p.read_bytes();need(identity(s)==identity(p.lstat())and len(b)==s.st_size,'whole stable input')
 q=pin(b)
 if want is not None:need(q=={k:want[k]for k in('bytes','sha256')},'whole actual pin '+str(p))
 row=dict(**q,mode=stat.S_IMODE(s.st_mode),identity=identity(s));key=str(p.resolve())
 need(key not in INPUTS or INPUTS[key]==row,'unchanged whole physical input');INPUTS[key]=row;return b
def module(name,p):
 raw=read(p);m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,p));sys.modules[name]=m;exec(compile(raw,str(p),'exec'),m.__dict__);return m
PAIR=dict(bytes=110515,sha256='8da615156c5afee8e1094cdd45ff1f6b44960f0997d927e68a9f4b3e0b465edb')
SECOND_BUILD=dict(bytes=48222,sha256='3e311659153b0f47253280c01db3b317606f4810b47f28686930c48976197bf2')
SOURCE=dict(bytes=12852747,sha256='e622bfcd33c68df0b267171cfff85cd134d3d3bd808f8c0880fd690184c46f69')
PROJECTED=dict(bytes=11711768,sha256='c1419a962f49451cbe6ed3351fb139344ca159454fe7ec8b742c7969331b6424')
def recorded_input(path,want):
 raw=read(path,want);actual=INPUTS[str(Path(path).resolve())]
 if 'mode'in want:need(actual['mode']==want['mode'],'complete recorded physical mode')
 if 'identity'in want:need(actual['identity']==want['identity'],'complete recorded physical identity')
 return raw
def admit_paired():
 pairraw=read(ROOT/'paired-native-v3/paired.json',PAIR);pair=json.loads(pairraw)
 need(pair['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'and pair['native']==IMAGE and pair['source']==SOURCE and pair['projected_source']==PROJECTED,'complete current paired identities')
 need(pair['original_limits']==LIMITS and pair['original_native_image_limit_bytes']==16777216 and pair['original_phase_timeout_seconds']==1200,'all original14 limits and phase budget')
 need(pair['products_count']==len(pair['products'])==66 and pair['tool_processes']==64,'all paired products and processes')
 need(pair['all_inputs_unchanged']and pair['all_products_whole_bytes_and_modes_identical']and not pair['numerical_qualification_granted']and not pair['full_pytorch_rewrite_complete'],'original paired scope')
 need([v['name']for v in pair['phases']]==['namespace-controls','complete-source','native-first','native-second'],'all4 actual original phases')
 for phase in pair['phases']:
  p=phase['receipt'];need(p['started']and p['exit_code']==0 and p['stdout_EOF']and p['stderr_EOF']and p['stderr_bytes']==0 and 0<=p['elapsed_seconds']<=1200 and p['timeout_seconds']==1200,'whole original phase outcome')
  need(not p['forced_cleanup']and not p['cleanup_errors']and not p['running_descendants_after_cleanup']and not p['terminated_process_groups'],'natural original phase terminal')
 for path,want in pair['inputs'].items():recorded_input(path,want)
 need(pair['build_reports']==[dict(path='native-first/build.json',**BUILD),dict(path='native-second/build.json',**SECOND_BUILD)],'both complete original build pins')
 builds=[]
 for side,want in(('native-first',BUILD),('native-second',SECOND_BUILD)):
  root=ROOT/'paired-native-v3'/side;raw=read(root/'build.json',want);build=json.loads(raw);builds.append(raw)
  need(build['status']=='PASS_NATIVE_BUILD_ONLY'and build['units_planned']==len(build['units'])==31 and len(build['processes'])==32 and build['link_exit']==0 and build['limits']==LIMITS,'both original31 native gates')
  need(build['all_inputs_unchanged']and not build['objects_reused']and not build['torch_executed']and not build['runtime_qualified'],'both original build scope')
  need(build['source_sha256']==PROJECTED['sha256']and build['native_bytes']==IMAGE['bytes']and build['native_sha256']==IMAGE['sha256'],'both actual source/image')
  for p in build['processes']:
   need(p['started']and p['exit_code']==0 and p['stdout_EOF']and p['stderr_EOF']and p['stderr_bytes']==0 and 0<=p['elapsed_seconds']<=1200,'all64 original tool outcomes')
  for path,pinrow in build['inputs'].items():recorded_input(path,pinrow)
  for unit in build['units']:
   read(root/(unit['name']+'.o'),dict(bytes=unit['object_bytes'],sha256=unit['object_sha256']))
  link=build['processes'][-1];need(link['name']=='link','original last link receipt');read(root/'link.request.bin',dict(bytes=link['input_bytes'],sha256=link['input_sha256']))
  read(root/'heptatorch',IMAGE)
 need(len({v['path']for v in pair['products']})==66,'all unique original product names')
 for row in pair['products']:
  relative=Path(row['path']);need(not relative.is_absolute()and '..'not in relative.parts and relative.as_posix()==row['path'],'exact paired relative product')
  left=recorded_input(ROOT/'paired-native-v3/native-first'/relative,row);right=recorded_input(ROOT/'paired-native-v3/native-second'/relative,row)
  need(left==right,'all66 original paired product bytes and modes')
 proofraw=read(ROOT/'paired-native-v3/complete-source.json',PROOF);proof=json.loads(proofraw)
 need(pair['complete_source_gate']==PROOF and proof['status']=='PASS_COMPLETE_ORIGINAL_SOURCE_GATES_SCAN3924_V2','complete original source gate identity')
 need(proof['source']==SOURCE and proof['projected']==PROJECTED and proof['unit_count']==31 and proof['external_calls']==31894<=32768,'actual31 source and unchanged capacity')
 need(proof['original_limits']==dict({k:v for k,v in LIMITS.items()if k!='image_bytes'},link_bytes=8388608),'all original source limits')
 need(proof['complete3845_parent_inverse']and proof['complete_private_math_inverse']and proof['complete_body_inverses']==40 and proof['original32_partition_preserved']and proof['original800_selection_preserved'],'full unchanged parent/body/32/source800 inverses')
 need(not proof['compiler_executed']and not proof['native_executed']and not proof['numerical_qualification'],'source-only proof scope')
 for path,want in proof['inputs'].items():recorded_input(path,want)
 read(Path('/tmp/HeptaTorch-scanad3924-common-graph-H-v2/generated/aggregate.hepta'),SOURCE)
 read(ROOT/'reachable/aggregate.hepta',PROJECTED)
 return builds[0],proofraw,pairraw

REFERENCE=Path('/run/heptatorch-contract-recovered-v1/original480-restored/originals/reference/scan-ad-report.json')
REFERENCE_PIN=dict(bytes=10241724,sha256='a24c69bc9b314a47cc655850cad27720e889ae708cbcba270a1df08ee731aef2')
SCOPE='PRIMARY_NEW_HOST_DIAGNOSTIC'
def admit_primary_diagnostic():
 # This separate entry checks complete frozen original reports and the relocated
 # executable. It does not claim to re-read the historical desktop inputs/products.
 here=Path(__file__).resolve().parent
 lockraw=read(here/'source-lock.json');lock=json.loads(lockraw)
 need(not any(p.is_symlink()for p in here.rglob('*')),'new-host closed controller symlinks')
 need({p.relative_to(here).as_posix()for p in here.rglob('*')if p.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'new-host closed complete controller')
 for row in lock['files']:read(here/row['path'],row)
 gate=module('scan480_primary_diagnostic_source_check',here/'source_check.py').check(here)
 need(gate['status']=='PASS_SOURCE_ONLY'and gate['scope']==SCOPE,'explicit limited new-host entry')
 reference=read(REFERENCE,REFERENCE_PIN);ref=json.loads(reference)
 need(len(ref['rows'])==480,'all original480 fixed reference rows')
 cold=ROOT/'historical-cold'
 pairraw=read(cold/'paired.json',PAIR);pair=json.loads(pairraw)
 proofraw=read(cold/'complete-source.json',PROOF);proof=json.loads(proofraw)
 firstraw=read(cold/'native-first-build.json',BUILD);first=json.loads(firstraw)
 secondraw=read(cold/'native-second-build.json',SECOND_BUILD);second=json.loads(secondraw)
 need(pair['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'and pair['native']==IMAGE and pair['source']==SOURCE and pair['projected_source']==PROJECTED,'complete historical paired identities')
 need(pair['original_limits']==LIMITS and pair['original_native_image_limit_bytes']==16777216 and pair['original_phase_timeout_seconds']==1200,'all historical original14 limits and phase budget')
 need(pair['products_count']==len(pair['products'])==66 and pair['tool_processes']==64 and len(pair['inputs'])==207,'whole original paired population')
 need(pair['all_inputs_unchanged']and pair['all_products_whole_bytes_and_modes_identical']and not pair['numerical_qualification_granted']and not pair['full_pytorch_rewrite_complete'],'unchanged historical qualification scope')
 need([v['name']for v in pair['phases']]==['namespace-controls','complete-source','native-first','native-second'],'all4 historical phases')
 for phase in pair['phases']:
  p=phase['receipt'];need(p['started']and p['exit_code']==0 and p['stdout_EOF']and p['stderr_EOF']and p['stderr_bytes']==0 and 0<=p['elapsed_seconds']<=1200 and p['timeout_seconds']==1200,'whole historical original phase outcome')
  need(not p['forced_cleanup']and not p['cleanup_errors']and not p['running_descendants_after_cleanup']and not p['terminated_process_groups'],'natural historical terminal')
 need(pair['build_reports']==[dict(path='native-first/build.json',**BUILD),dict(path='native-second/build.json',**SECOND_BUILD)],'both complete original build pins')
 for build in(first,second):
  need(build['status']=='PASS_NATIVE_BUILD_ONLY'and build['units_planned']==len(build['units'])==31 and len(build['processes'])==32 and build['link_exit']==0 and build['limits']==LIMITS,'both historical31 gates')
  need(build['all_inputs_unchanged']and not build['objects_reused']and not build['torch_executed']and not build['runtime_qualified'],'unchanged historical build scope')
  need(build['source_sha256']==PROJECTED['sha256']and build['native_bytes']==IMAGE['bytes']and build['native_sha256']==IMAGE['sha256'],'whole historical source/image join')
  for p in build['processes']:
   need(p['started']and p['exit_code']==0 and p['stdout_EOF']and p['stderr_EOF']and p['stderr_bytes']==0 and 0<=p['elapsed_seconds']<=1200,'all64 historical tool outcomes')
 need(pair['complete_source_gate']==PROOF and proof['status']=='PASS_COMPLETE_ORIGINAL_SOURCE_GATES_SCAN3924_V2','complete historical source identity')
 need(proof['source']==SOURCE and proof['projected']==PROJECTED and proof['unit_count']==31 and proof['external_calls']==31894<=32768 and len(proof['inputs'])==86,'complete historical source population')
 need(proof['original_limits']==dict({k:v for k,v in LIMITS.items()if k!='image_bytes'},link_bytes=8388608),'all original source limits')
 need(proof['complete3845_parent_inverse']and proof['complete_private_math_inverse']and proof['complete_body_inverses']==40 and proof['original32_partition_preserved']and proof['original800_selection_preserved'],'all complete historical inverses')
 need(not proof['compiler_executed']and not proof['native_executed']and not proof['numerical_qualification'],'historical source-only scope')
 raw=read(ROOT/'image/heptatorch',IMAGE);s=(ROOT/'image/heptatorch').lstat()
 need(stat.S_IMODE(s.st_mode)==0o500 and raw[:4]==b'\x7fELF'and raw[4:6]==b'\x02\x01','exact relocated ELF64 little-endian image and mode')
 need(os.uname().machine in('x86_64','amd64')and sys.byteorder=='little','compatible fresh host architecture')
 (OUTPUT/'local-source-check.json').write_bytes(encode(gate))
 (OUTPUT/'host.json').write_bytes(encode(dict(scope=SCOPE,uname=list(os.uname()),python=sys.version,executable=sys.executable,argv=sys.argv,desktop_job_id='1a29085effc-774e-9e83',desktop_job_status='UNKNOWN',desktop_job_restarted=False)))
 (OUTPUT/'reference-identity.json').write_bytes(encode(dict(path=str(REFERENCE),**REFERENCE_PIN,reference_reexecuted=False)))
 return firstraw,proofraw,pairraw

def main():
 os.umask(0o022);need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated Python')
 OUTPUT.mkdir(parents=True,exist_ok=False);original=OUTPUT/'original';original.mkdir()
 lock=read(PACKAGE/'source-lock.json',dict(bytes=2952,sha256='b02d8ee22b969023dded5de27ceb188420db38a4833dca9097b8a0a6e335685e'))
 for row in json.loads(lock)['files']:read(PACKAGE/row['path'],row)
 C=module('scan480_observer_source_check',PACKAGE/'source_check.py');source=C.validate(PACKAGE)
 buildraw,proofraw,pairraw=admit_primary_diagnostic();binary=ROOT/'image/heptatorch'
 (original/'paired.json').write_bytes(pairraw);(original/'second-build.json').write_bytes(read(ROOT/'historical-cold/native-second-build.json',SECOND_BUILD))
 (original/'build.json').write_bytes(buildraw);(original/'source-checks.json').write_bytes(proofraw)
 (original/'observer-source-check.json').write_bytes(encode(source));(OUTPUT/'physical-before.json').write_bytes(encode(INPUTS))
 module('expand',PACKAGE/'expand.py');module('wire',PACKAGE/'wire.py');O=module('observe',PACKAGE/'observe.py')
 matrix=json.loads(read(PACKAGE/'cases.json'));observed=O.observe_all(binary,OUTPUT/'native',matrix)
 for path,row in list(INPUTS.items()):read(path,row)
 report=dict(schema='scan3924.primary-new-host-diagnostic.complete480.v1',host_scope=SCOPE,desktop_job_id='1a29085effc-774e-9e83',desktop_job_status='UNKNOWN',desktop_job_restarted=False,historical_full_reports_verified=True,historical_desktop_physical_admission_reexecuted=False,historical_product_custody_transferred=False,local_inputs_scope='complete original observer, controller, fixed reference, exact image, four complete historical reports',status=observed['status'],native=IMAGE,build=BUILD,paired=PAIR,second_build=SECOND_BUILD,source_proof=PROOF,source_observer=pin(encode(source)),cases=480,snapshots=observed['snapshots'],successful_backward=observed['successful_backward'],Saved_errors=observed['Saved_errors'],frames=observed['frames'],native_report=pin((OUTPUT/'native/report.json').read_bytes()),inputs=INPUTS,all_inputs_unchanged=True,diagnostic_only=True,public31_gate_passed=False,production_native_qualified=False,numerical_comparison_performed=False,Torch_executed=False,original_reference_reexecuted=False,original35_qualified=False)
 (OUTPUT/'report.json').write_bytes(encode(report));print(json.dumps({k:report[k]for k in('status','cases','snapshots','frames','diagnostic_only','public31_gate_passed')},sort_keys=True))
 return int(report['status']!='PASS')
if __name__=='__main__':raise SystemExit(main())
