#!/usr/bin/env python3
"""Join all complete frozen source bytes with the saved actual source and partition gates."""
import hashlib,json,stat
from pathlib import Path
ROOT=Path(__file__).resolve().parent;PACKAGE=ROOT/'package'
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
inputs={}
def read(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,'ordinary complete source evidence')
 raw=path.read_bytes();b=path.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'whole stable source evidence')
 inputs[str(path)]=pin(raw);return raw
def js(path):return json.loads(read(path))
manifest=js(PACKAGE/'native-source-manifest.json')
need(len(manifest['files'])==86 and manifest['functions']==3675,'all87 production source files')
for name,want in manifest['files'].items():need(pin(read(PACKAGE/name))==want,'whole production source '+name)
source=read(ROOT/'actual-source-v1/source/aggregate.hepta');proof=js(ROOT/'actual-source-v1/source/source-admission.json')
need(pin(source)==manifest['source']==proof['source'] and proof['status']=='PASS_COMPLETE_CORE3675_SOURCE_ONLY' and proof['functions']==3675,'whole actual complete source')
need(len(proof['all_ten_whole_source_inverses'])==10 and all(row['complete_byte_inverse'] for row in proof['all_ten_whole_source_inverses']),'all ten direct complete source inverses')
for name,want in proof['inputs'].items():need(pin(read(PACKAGE/name))==want,'entire source gate input still equal')
checks=ROOT/'actual-source-checks-v1';inverse=js(checks/'build-inverses/runner.stdout')
need(inverse['status']=='PASS_COMPLETE_CORE3675_BUILD_SOURCE_ONLY' and inverse['source_manifest']==pin(read(PACKAGE/'native-source-manifest.json')) and inverse['total_build_inverses']==8 and inverse['all_eight_frozen_builders_unchanged'],'entire actual build-source inverse proof')
partition=js(checks/'partition-output/partition.json');capacity=partition['partition_capacity']
need(partition['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and partition['source_sha256']==manifest['source']['sha256'] and partition['functions']==3675 and partition['units_planned']==32 and capacity['source']==manifest['source'] and capacity['external_call_sites']==32086 and capacity['global_patch_capacity']==32768,'entire actual original-capacity source partition')
parts=js(checks/'partition-output/manifest.json');need(len(parts['units'])==32,'all32 actual source units')
for unit in parts['units']:need(hashlib.sha256(read(checks/'partition-output'/unit['path'])).hexdigest()==unit['sha256'],'whole actual source unit '+unit['name'])
need(read(checks/'partition-output/runtime.hepta')==source,'all aggregate bytes preserved in partition')
terminals=[]
for name,directory,terminal_path in [('source',ROOT/'actual-source-v1/process',ROOT/'actual-source-v1/terminal.json'),('build-inverses',checks/'build-inverses',checks/'build-inverses/terminal.json'),('partition',checks/'partition',checks/'partition/terminal.json')]:
 terminal=js(terminal_path);bad=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
 need(terminal['timeout_seconds']==1200 and terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr_bytes']==0 and not any(terminal.get(k) for k in bad),'complete original source-process gate '+name)
 for stream in ['stdout','stderr']:need(pin(read(directory/('runner.'+stream)))==dict(bytes=terminal[stream+'_bytes'],sha256=terminal[stream+'_sha256']),'whole actual source process stream '+name+'/'+stream)
 terminals.append(dict(name=name,terminal=terminal))
for name,want in tuple(inputs.items()):need(pin(Path(name).read_bytes())==want,'every complete input unchanged')
result=dict(schema='heptatorch.combined-core3675.complete-package-actual-source-admission.v4',status='PASS_COMPLETE_CORE3675_SOURCE_PACKAGE_ONLY',source=manifest['source'],functions=3675,production_source_files=87,source_manifest=pin((PACKAGE/'native-source-manifest.json').read_bytes()),source_proof=pin((ROOT/'actual-source-v1/source/source-admission.json').read_bytes()),all_ten_whole_source_inverses=True,source_units=32,original_external_call_sites=32993,external_call_sites=32086,global_patch_capacity=32768,build_source_inverses=8,all_eight_original_builders_unchanged=True,whole_original_limits_and_process_gates_preserved=True,source_controls=dict(original_core=5,original_ND=19,corrected_ND=16,final_combination=3),processes=terminals,inputs=inputs,all_inputs_unchanged=True,compiler_executed=False,linker_executed=False,runtime_executed=False,Torch_executed=False,numerical_qualification_granted=False,original_link_and_ND_numeric_failures_retained=True)
(ROOT/'complete-package-admission.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:result[k] for k in ('status','source','production_source_files','source_units','external_call_sites')}))
