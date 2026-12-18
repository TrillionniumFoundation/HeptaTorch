#!/usr/bin/env python3
"""Derive the original complete cumsum224 consumer for the corrected shared3675 image."""
from pathlib import Path
import hashlib,json,re,shutil
OLD=Path('/tmp/heptatorch-public-cumsum-core3670-v1/native')
PROD=Path('/run/heptatorch-combined-core3675-v4/package')
OUT=Path('/tmp/heptatorch-public-cumsum-core3675-v3')
OUT.mkdir(exist_ok=False)
HERE=OUT/'native';HERE.mkdir()
pin=lambda raw:dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
j=lambda v:(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
old_raw=(OLD/'source-lock.json').read_bytes();old_index=json.loads(old_raw)
assert old_index['schema']=='heptatorch.public-cumsum224.native-source.core3670.v1'
assert set(old_index['files'])=={p.relative_to(OLD).as_posix() for p in OLD.rglob('*') if p.is_file() and p.name!='source-lock.json'}
sources={}
for name,want in old_index['files'].items():
 raw=(OLD/name).read_bytes();assert pin(raw)==want
 sources[name]=raw;p=HERE/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
manifest_raw=(PROD/'native-source-manifest.json').read_bytes()
assert pin(manifest_raw)==dict(bytes=14333,sha256='8beb00eba97af3ec66fe53e45805027258f6f404d7e391fd26244bedb431a656')
manifest=json.loads(manifest_raw)
assert manifest['functions']==3675 and len(manifest['files'])==86
production_inputs={}
for name,want in manifest['files'].items():
 raw=(PROD/name).read_bytes();assert pin(raw)==want
 production_inputs[name]=want
(HERE/'basis/source-lock-core3670.json').write_bytes(old_raw)
(HERE/'basis/production3675-native-source-manifest.json').write_bytes(manifest_raw)
records=[]
def derive(name,basis_name,changes):
 original=sources[name];text=original.decode();rows=[]
 for before,after,count in changes:
  assert before and after and text.count(before)==count,(name,before,text.count(before),count)
  text=text.replace(before,after);rows.append(dict(before=before,after=after,count=count))
 derived=text.encode();inverse=text
 for row in reversed(rows):
  assert inverse.count(row['after'])==row['count'],(name,'inverse',row['after'])
  inverse=inverse.replace(row['after'],row['before'])
 assert inverse.encode()==original
 (HERE/basis_name).write_bytes(original);(HERE/name).write_bytes(derived)
 records.append(dict(basis_file=basis_name,derived_file=name,basis=pin(original),derived=pin(derived),changes=rows))
 return derived
derive('common.py','basis/common_core3670.py',[
 ('a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5',manifest['source']['sha256'],1),
 ('SOURCE_BYTES=11813908','SOURCE_BYTES=11825347',1),
 ('heptatorch.public-cumsum224.native-source.core3670.v1','heptatorch.public-cumsum224.native-source.core3675.v1',1)])
old_verify_line=' inverse_proof=json.loads(original_stdout.getvalue())\n'
new_verify_line=old_verify_line+''' successor_inverse=inverse_proof
 need(successor_inverse["status"]=="PASS_COMPLETE_CORE3675_BUILD_SOURCE_ONLY" and successor_inverse["source_files"]==87 and successor_inverse["total_build_inverses"]==8 and len(successor_inverse["new_complete_inverses"])==2 and all(x["complete_inverse"] for x in successor_inverse["new_complete_inverses"]) and successor_inverse["all_eight_frozen_builders_unchanged"] and successor_inverse["whole_original_limits_and_terminal_predicates_unchanged"] and successor_inverse["whole_original_supervisor_and_resource_unchanged"] and successor_inverse["all_inputs_unchanged"] and not successor_inverse["compiler_executed"] and not successor_inverse["linker_executed"] and not successor_inverse["runtime_executed"],"all eight complete production builder inverses and original predicates")
 inverse_proof=successor_inverse["complete_original_six_inverse_report"]
'''
part_marker=' for name,want in lock["builder_pins"].items():inputs.bind(build/"builder"/name,want)\n'
part_add=''' capacity_path=package/"basis-core3670/partition.py"
 planner=common.module(capacity_path,inputs.bind(capacity_path),"public_cumsum_full_capacity_planner")
 legacy_path=package/"basis-core3670/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"
 legacy_raw=inputs.bind(legacy_path)
 legacy=common.module(legacy_path,legacy_raw,"public_cumsum_full_original_partition")
 derived_partition,partition_inverse=planner.derive(legacy_raw)
 need(partition_inverse==json.loads(inputs.bind(package/"basis-core3670/partition-inverse.json")) and partition_inverse==successor_inverse["complete_original_partition_inverse"] and partition_inverse["complete_original_file_inverse"] and partition_inverse["all_original_limits_preserved"] and partition_inverse["linker_patch_capacity_unchanged"]==32768,"whole original partition inverse with its exact original capacity")
 support=build/"builder/tools/current_runtime/integrated_is_set_to1317_v1"
 planned,capacity=planner.pack(generated,inputs.bind(support/"rng03.hepta"),inputs.bind(support/"owners.hepta"),"combinedcore3675",legacy.build,legacy.partition)
 capacity["complete_original_partition_source_inverse"]=True
 capacity["partition_derivation"]=partition_inverse
 need(capacity==part["partition_capacity"] and capacity["source"]==CANDIDATE and capacity["functions"]==3675 and capacity["external_call_sites"]<=32768 and capacity["global_patch_capacity"]==32768 and capacity["all_original_unit_limits_preserved"] and capacity["all_complete_function_bodies_unchanged"] and capacity["whole_aggregate_bytes_unchanged"] and capacity["original_topological_order_unchanged"] and capacity["unchanged_support_sources"] and not capacity["numerical_qualification_granted"],"complete deterministic source packing reproduced under every original limit")
'''
units_marker=' need(runtime==generated and summary["functions"]==3675 and summary["units_planned"]==paired["units"],"whole unchanged original partition reader")\n'
cold=derive('cold_admission.py','basis/cold_admission_core3670.py',[
 ('CANDIDATE=dict(bytes=11813908,sha256=common.SOURCE)','CANDIDATE=dict(bytes=11825347,sha256=common.SOURCE)',1),
 ('PACKAGE_MANIFEST=dict(bytes=8049,sha256="5ba9b7f7b9158dac296727007fd376d4bf7a831f5880ce903a1a22b45ea10a20")','PACKAGE_MANIFEST=dict(bytes=14333,sha256="8beb00eba97af3ec66fe53e45805027258f6f404d7e391fd26244bedb431a656")',1),
 ('3670','3675',9),
 ('len(manifest["files"])==50','len(manifest["files"])==86',1),
 (old_verify_line,new_verify_line,1),
 (part_marker,part_marker+part_add,1),
 (units_marker,units_marker+' need([(entry["name"],source) for entry,source,parsed in units]==planned,"all complete emitted units equal the reproduced capacity plan")\n',1)])
readme=sources['README.md'].decode()
derive('README.md','basis/README_core3670.md',[
 ('# Public cumsum224 on combined core3670','# Public cumsum224 on corrected combined core3675',1),
 ('complete3670-function aggregate (11,813,908 bytes, SHA256 a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5)','complete3675-function aggregate (11,825,347 bytes, SHA256 35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06)',1),
 ('all three complete layers of build/resource controller inverses','all four complete layers of build/resource controller inverses and the whole original partition inverse',1)])
old_check=sources['check_source.py'].decode()
start=old_check.index('def verify(sources):\n');end=old_check.index('def main():\n',start)
new_verify='''def verify(sources):
 outer=json.loads(sources["combined-v4-inverse.json"])["records"]
 common.need(len(outer)==4,"all four complete corrected-core consumer inverses")
 proofs=[inverse(sources,row) for row in outer]
 old_index_raw=sources["basis/source-lock-core3670.json"]
 common.need(common.pin(old_index_raw)==OLD_LOCK_PIN,"complete original core3670 observer source index")
 old_index=json.loads(old_index_raw)
 mapping={row["derived_file"]:row["basis_file"] for row in outer}
 inherited={name:sources[mapping.get(name,name)] for name in old_index["files"]}
 for name,want in old_index["files"].items():common.need(common.pin(inherited[name])==want,"every complete old combined observer file retained")
 prior=common.module(HERE/"basis/check_source_core3670.py",sources["basis/check_source_core3670.py"],"public_cumsum_complete_original3670_source_check")
 result=prior.verify(inherited)
 common.need(len(result["negative_controls"])==18 and len(result["combined_negative_controls"])==8 and result["all26_source_controls_preserved"],"all twenty-six original controls actually executed")
 manifest_raw=sources["basis/production3675-native-source-manifest.json"]
 common.need(common.pin(manifest_raw)==dict(bytes=14333,sha256="8beb00eba97af3ec66fe53e45805027258f6f404d7e391fd26244bedb431a656"),"whole immutable corrected87-file producer manifest")
 manifest=json.loads(manifest_raw)
 common.need(manifest["source"]==dict(bytes=common.SOURCE_BYTES,sha256=common.SOURCE) and manifest["functions"]==3675 and len(manifest["files"])==86,"exact corrected producer source population")
 controls=[]
 for index,row in enumerate(outer):
  for target in (row["basis_file"],row["derived_file"]):
   bad=dict(sources);bad[target]+=b"# changed input\\n"
   try:inverse(bad,row)
   except ValueError:controls.append(dict(record=index,changed=target,rejected=True))
   else:raise ValueError("corrected consumer inverse accepted changed complete source")
 common.need(len(controls)==8,"all eight additional corrected-consumer whole-source rejection controls")
 result.update(complete_original3670_source_preserved=True,corrected_whole_file_inverses=proofs,
               corrected_inherited_source_files=len(inherited),source_files=len(sources),
               corrected_negative_controls=controls,all34_source_controls_preserved=True,
               corrected_core_numerical_qualification_transferred=False)
 return result
'''.replace('OLD_LOCK_PIN',repr(pin(old_raw)))
derive('check_source.py','basis/check_source_core3670.py',[(old_check[start:end],new_verify,1)])
declaration=dict(schema='heptatorch.public-cumsum224.core3675-consumer.v1',records=records,
 original_source_lock=pin(old_raw),candidate=manifest['source'],whole_production_manifest=pin(manifest_raw),
 all224_reference_and_engine_unchanged=True,all_original_resources_and_cold_predicates_unchanged=True,
 original26_source_rejections_retained=True,new_source_rejections=8,whole_corrected_partition_recomputed=True,
 native_identity_must_be_actual=True,numerical_qualification_transferred=False)
(HERE/'combined-v4-inverse.json').write_bytes(j(declaration))
for name in ('run.py','wrapper.py','engine.py','reference_admission.py','runtime_admission.py','transport.py','wire.py','abi_checks.py'):
 assert (HERE/name).read_bytes()==sources[name],name
all_files={p.relative_to(HERE).as_posix():pin(p.read_bytes()) for p in sorted(HERE.rglob('*')) if p.is_file()}
lock=dict(schema='heptatorch.public-cumsum224.native-source.core3675.v1',files=all_files)
(HERE/'source-lock.json').write_bytes(j(lock))
for p in HERE.rglob('*.py'):compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0)
assert all((OLD/n).read_bytes()==raw for n,raw in sources.items())
assert (OLD/'source-lock.json').read_bytes()==old_raw
assert (PROD/'native-source-manifest.json').read_bytes()==manifest_raw
for name,want in production_inputs.items():assert pin((PROD/name).read_bytes())==want
report=dict(status='PASS_COMPLETE_CONSUMER_DERIVATION_ONLY',source=manifest['source'],
 source_files=len(all_files)+1,whole_consumer_inverses=4,source_lock=pin((HERE/'source-lock.json').read_bytes()),
 production_manifest=pin(manifest_raw),whole_original_gate_sources_retained=len(sources)+1,
 all_original_eight_numeric_runtime_sources_unchanged=True,
 all_production_inputs_unchanged=True,old_consumer_unchanged=True,
 native=False,Torch=False,compiler=False,linker=False,numerical_qualification=False)
(OUT/'derivation-report.json').write_bytes(j(report))
shutil.copyfile(__file__,OUT/'prepare_consumer.py')
print(json.dumps(report,sort_keys=True))

