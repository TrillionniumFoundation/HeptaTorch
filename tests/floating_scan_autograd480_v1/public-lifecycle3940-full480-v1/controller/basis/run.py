#!/usr/bin/env python3
"""Actual unchanged fixed480 observer on the complete paired31 scan3924 image."""
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
ROOT=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-tracked-leaf-v4-full480-primary-v1')
PACKAGE=ROOT/'observer'
OUTPUT=ROOT/'native-actual-v1'
IMAGE={'bytes': 13639680, 'sha256': 'c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf'}
BUILD={'bytes': 47880, 'sha256': '6e5bdecd09fb7f5630af1156f5072821eb8bbcde1cd00c29456dbdb2bc79de64'}
PROOF={'bytes': 70940, 'sha256': 'e15eee03c1d8393996a74d8ea67392a7cc2659a7bb3fcaf21117cf6253a083de'}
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
PAIR={'bytes': 104263, 'sha256': '9a2e71408bf0542009fbaac652474d88ebc5012399920768a86c70e4b01001b6'}
SECOND_BUILD={'bytes': 47888, 'sha256': '776feea6dc5e2ba0679657abddebed7ed88a372f08f133f5c8ca0ed7ad553884'}
SOURCE={'bytes': 12854820, 'sha256': '64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5'}
PROJECTED={'bytes': 11713841, 'sha256': 'c5f1ce5c1cc325f8e6731d042d0ee6644759f0655be3d7f04730aa6476b3ab72'}
CURRENT_PAIR_ROOT=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-tracked-leaf-v4b-paired-native')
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
def main():
 os.umask(0o022);need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated Python')
 OUTPUT.mkdir(parents=True,exist_ok=False);original=OUTPUT/'original';original.mkdir()
 lock=read(PACKAGE/'source-lock.json',dict(bytes=2952,sha256='b02d8ee22b969023dded5de27ceb188420db38a4833dca9097b8a0a6e335685e'))
 for row in json.loads(lock)['files']:read(PACKAGE/row['path'],row)
 C=module('scan480_observer_source_check',PACKAGE/'source_check.py');source=C.validate(PACKAGE)
 buildraw,proofraw,pairraw=module('scan480_audit_tail_current_admission',Path(__file__).resolve().parent/'admission.py').admit(globals());binary=CURRENT_PAIR_ROOT/'native-first/heptatorch'
 (original/'paired.json').write_bytes(pairraw);(original/'second-build.json').write_bytes(read(CURRENT_PAIR_ROOT/'native-second/build.json',SECOND_BUILD))
 (original/'build.json').write_bytes(buildraw);(original/'source-checks.json').write_bytes(proofraw)
 (original/'observer-source-check.json').write_bytes(encode(source));(OUTPUT/'physical-before.json').write_bytes(encode(INPUTS))
 module('expand',PACKAGE/'expand.py');module('wire',PACKAGE/'wire.py');O=module('observe',PACKAGE/'observe.py')
 matrix=json.loads(read(PACKAGE/'cases.json'));observed=O.observe_all(binary,OUTPUT/'native',matrix)
 for path,row in list(INPUTS.items()):read(path,row)
 report=dict(schema='scan3924.tracked-leaf.complete480.paired31.primary.v4',host_scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE',historical_desktop9e83_status='UNKNOWN',historical_desktop9e83_restarted=False,current_complete_physical_admission_performed=True,status=observed['status'],native=IMAGE,build=BUILD,paired=PAIR,second_build=SECOND_BUILD,source_proof=PROOF,source_observer=pin(encode(source)),cases=480,snapshots=observed['snapshots'],successful_backward=observed['successful_backward'],Saved_errors=observed['Saved_errors'],frames=observed['frames'],native_report=pin((OUTPUT/'native/report.json').read_bytes()),inputs=INPUTS,all_inputs_unchanged=True,diagnostic_only=False,public31_gate_passed=True,production_native_qualified=False,numerical_comparison_performed=False,Torch_executed=False,original_reference_reexecuted=False,original35_qualified=False)
 (OUTPUT/'report.json').write_bytes(encode(report));print(json.dumps({k:report[k]for k in('status','cases','snapshots','frames','diagnostic_only','public31_gate_passed')},sort_keys=True))
 return int(report['status']!='PASS')
if __name__=='__main__':raise SystemExit(main())
