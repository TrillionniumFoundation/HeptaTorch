#!/usr/bin/env python3
"""Verify the complete source-only partition successor and all unchanged originals."""
import ast,contextlib,hashlib,importlib.util,io,json,stat,sys
from pathlib import Path
ROOT=Path('/run/heptatorch-combined-core3670-partition-v1')
PACKAGE=ROOT/'package'
ORIGINAL=Path('/run/heptatorch-combined-core3670-v3/package')
PARTITION=ROOT/'actual-source-partition-v2'
SOURCE=Path('/run/heptatorch-combined-core3670-v3/source-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
inputs={}
def read(p,want=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete source')
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable full input')
 if want is not None:need(pin(b)==want,'whole source pin '+str(p))
 inputs[str(p)]=pin(b);return b
def module(name,p):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked source-only verifier')
manifest_raw=read(PACKAGE/'native-source-manifest.json',dict(bytes=8325,sha256='a4310efb517c0fec2f41fe2a6ec2fce11dcc306109e44b4fe29aabf19e344358'))
manifest=json.loads(manifest_raw);need(len(manifest['files'])+1==53,'all53 frozen source files')
need({str(p.relative_to(PACKAGE)) for p in PACKAGE.rglob('*') if p.is_file()}==set(manifest['files'])|{'native-source-manifest.json'},'whole actual source population')
for name,want in manifest['files'].items():
 b=read(PACKAGE/name,want)
 if name.endswith('.py'):ast.parse(b)
old=json.loads(read(ORIGINAL/'native-source-manifest.json',dict(bytes=8049,sha256='5ba9b7f7b9158dac296727007fd376d4bf7a831f5880ce903a1a22b45ea10a20')))
changed=[]
for name,want in old['files'].items():
 before=read(ORIGINAL/name,want);after=read(PACKAGE/name)
 if before!=after:changed.append(name)
need(sorted(changed)==['README.md','build-controller-derivations.json','build.py'],'only declared original package changes')
need(set(manifest['files'])-set(old['files'])=={'partition.py','partition-inverse.json'},'exactly two new source files')
lock=json.loads(read(PACKAGE/'native-builder-lock.json'))
for name,want in lock['builder_pins'].items():read(PACKAGE/'frozen-builder'/name,want)
verify=module('complete_original_build_inverse_checker',PACKAGE/'verify_build.py');captured=io.StringIO()
with contextlib.redirect_stdout(captured):verify.main()
build_proof=json.loads(captured.getvalue());need(build_proof['status']=='PASS_COMPLETE_ORIGINAL_BUILD_AND_RESOURCE_INVERSES' and len(build_proof['records'])==6,'all complete original builder inverses')
planner=module('complete_partition_inverse_checker',PACKAGE/'partition.py')
derived,inverse=planner.derive(read(planner.ORIGINAL));need(inverse==json.loads(read(PACKAGE/'partition-inverse.json')),'complete original partition inverse')
part=json.loads(read(PARTITION/'partition.json'));capacity=part['partition_capacity']
need(part['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and part['functions']==3670 and part['units_planned']==32 and not part['compiler_executed'] and not part['runtime_executed'],'actual pure complete partition result')
need(capacity['original_units']==capacity['units']==32 and capacity['original_external_call_sites']==32951 and capacity['external_call_sites']==32029 and capacity['global_patch_capacity']==32768 and capacity['complete_original_partition_source_inverse'] and capacity['partition_derivation']==inverse,'same actual source-capacity result')
for name,digest in part['inputs'].items():need(pin(read(name))['sha256']==digest,'every actual pure partition input unchanged')
original_partition=module('full_frozen_source_checker',planner.ORIGINAL)
partition_manifest=json.loads(read(PARTITION/'manifest.json'))
_,units,summary=original_partition.build.check_sources(partition_manifest,PARTITION,lambda p,sha=None:read(p) if sha is None else (read(p) if pin(read(p))['sha256']==sha else (_ for _ in ()).throw(ValueError('source SHA'))))
need(summary['functions']==3670 and summary['complete_core_bodies_matched']==3670 and summary['units_planned']==32,'original complete source bodies, imports, ABI and DAG')
for entry,raw,parsed in units:
 need(pin(raw)==dict(bytes=len(raw),sha256=entry['sha256']),'whole emitted unit')
expected_source=dict(bytes=11813908,sha256='a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5')
need(read(PARTITION/'runtime.hepta',expected_source)==read(SOURCE/'aggregate.hepta',expected_source),'entire aggregate byte unchanged')
source_proof_raw=read(SOURCE/'source-admission.json',dict(bytes=23160,sha256='74ec5792d796ad0612091f1ae11517d29753ff3a8705890f75698cfde038851f'))
source_proof=json.loads(source_proof_raw);need(len(source_proof['all_eight_whole_source_inverses'])==8 and all(x['complete_byte_inverse'] for x in source_proof['all_eight_whole_source_inverses']),'all eight completed source inverses retained')
for name,want in source_proof['inputs'].items():read(PACKAGE/name,want)
for name,want in list(inputs.items()):read(name,want)
result=dict(schema='heptatorch.core3670.partition-source-package-admission.v1',status='PASS_COMPLETE_SOURCE_ONLY_PARTITION_CAPACITY_SUCCESSOR',source=expected_source,source_files=53,source_manifest=pin(manifest_raw),whole_composition_proof=pin(source_proof_raw),whole_composition_inputs_unchanged=True,all_eight_source_inverses_preserved=True,all_six_builder_inverses=build_proof,partition_inverse=inverse,actual_partition_report=pin((PARTITION/'partition.json').read_bytes()),units=32,original_external_call_sites=32951,external_call_sites=32029,global_patch_capacity=32768,all_eight_original_builder_files_unchanged=True,all_original_limits_preserved=True,all_complete_function_bodies_unchanged=True,whole_aggregate_bytes_unchanged=True,actual_object_relocation_count_verified=False,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False,known_ND_numerical_failure_remains_open=True,original_failed_build_retained=True,inputs=inputs)
out=ROOT/'package-admission-v2.json'
with out.open('x') as f:f.write(json.dumps(result,indent=2,sort_keys=True)+'\n')
with (ROOT/'derived-partition-v2.py').open('xb') as f:f.write(derived)
print(json.dumps({k:result[k] for k in ('status','source_files','units','original_external_call_sites','external_call_sites','global_patch_capacity','source_manifest')}))
