"""Derive a separate factory3485 consumer from the complete fixed e891 sources."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OLD=Path('/workspace/scratch/c10d27f434b9/heptatorch-factory3485-source-c10d-v2')
OUT=ROOT/'repository/tools/current_runtime/portable_f64_factory3485_cold_v1'

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
    return m
def save(path,value):
    raw=value if type(value) is bytes else (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    path.write_bytes(raw);path.chmod(0o644)
    if path.read_bytes()!=raw:raise AssertionError('whole generated output')
    return raw

D=load(OUT/'derivation.py','factory3485_derivations_for_generation')
B=D.basis()
F=load(ROOT/'cold-build-functions.py','factory3485_explicit_function_replacements')
custody,custody_proof=D.derive_custody((OLD/'fixed-a7-cold/custody.py').read_bytes())
save(OUT/'custody.py',custody);save(OUT/'custody-inverse.json',custody_proof)
CUSTODY_SHA=hashlib.sha256(custody).hexdigest()
proofs={}

def derive_outer(name,changes):
    original=(OLD/'fixed-e891-cold'/name).read_bytes()
    D.need(D.pin(original)==D.OUTER_ORIGINALS[name],'complete frozen outer predecessor')
    current,inverse=B.transform(original,changes)
    before,after=B.definitions(original),B.definitions(current)
    D.need(set(before)==set(after),'full outer function population')
    changed={n for n in before if before[n]!=after[n]}
    D.need(changed==D.OUTER_CHANGED[name],str((name,changed,D.OUTER_CHANGED[name])))
    ast.parse(current)
    save(OUT/name,current)
    proofs[name]={'inverse':inverse,'changed_complete_functions':sorted(changed),'unchanged_complete_functions':sorted(set(before)-changed)}
    return current

build_original=(OLD/'fixed-e891-cold/build.py').read_bytes()
defs=B.definitions(build_original)
changes=[]
for name,replacement in (('sources',F.SOURCES),('source_namespace',F.NAMESPACE),('source_command',F.COMMAND),('command_plan',F.PLAN),('source_check',F.CHECK)):
    changes.append((defs[name].decode(),replacement+'\n',1))
changes.extend([
 ('Build e891 in a fresh profile after complete, isolated a7 and successor source replay.','Build factory3485 after isolated complete77, e891 and five original factory source gates.',1),
 ('CUSTODY_SHA256 = "f0e404c1ccb696eda9ae59445a5604dd144e7bb05f7d8f3892eb2641fff69b7e"','CUSTODY_SHA256 = "'+CUSTODY_SHA+'"',1),
 ('SUCCESSOR_COMMON = {"bytes": 12164, "sha256": "03a9648848f924eab56c189dbd779c0981e92e4ffb5a9a3c83b08ef8041099e4"}','SUCCESSOR_COMMON = {"bytes": 9765, "sha256": "dd4d6f6143ce06b35de0f8661c4714a5e05a0ac505ce86daf242f94d89b84c15"}',1),
 ('heptatorch.portable3478-int64.cold-plan.v1','heptatorch.factory3485.cold-plan.v1',1),
 ('"parent_source": K.PARENT_SOURCE, "context": context','"parent_source": K.E891_SOURCE, "base_source": K.PARENT_SOURCE, "context": context',1),
 ('("artifact-reader-inverse.json", context["whole_artifact_reader_inverse"]), ("plan.json", plan)','("artifact-reader-inverse.json", context["whole_artifact_reader_inverse"]), ("outer-producer-inverses.json", context["whole_outer_producer_inverses"]), ("plan.json", plan)',1),
 ('"e891-support-"','"factory3485-support-"',1),
 ('S.composition(C, K, Path(p["prepared"]), out / "composed")','S.base_composition(C, K, Path(p["prepared"]), out / "composed")',1),
 ('        K.save(out / "aggregate.hepta", K.read(Path(p["successor_prepared"]) / "generated/aggregate.hepta", K.SOURCE, 0o644)[0])\n','        K.save(out / "e891-parent-aggregate.hepta", K.read(Path(p["successor_prepared"]) / "generated/parent-e891.hepta", K.E891_SOURCE, 0o644)[0])\n        K.save(out / "aggregate.hepta", K.read(Path(p["successor_prepared"]) / "generated/aggregate.hepta", K.SOURCE, 0o644)[0])\n',1),
 ('all new consumer, original77, producer18, source results and physical identities unchanged','all current consumers, original77, e89118, factory9, writers4 and complete source results unchanged',1),
 ('"complete_successor_producer_files": 18, "actual_successor_admission_callees": 193','"complete_successor_producer_files": 9, "original_writer_files": 4, "complete_e891_producer_files": 18, "complete_factory_source_gates": 5, "actual_successor_admission_callees": 193',1),
 ('"successor_module_root": p["successor_module"], "successor_source_report_sha256"','"successor_module_root": p["successor_module"], "e891_consumer_package": p["e891_consumer"], "e891_source_root": p["e891_prepared"], "e891_module_root": p["e891_module"], "original_writer_basis_root": p["writer_basis"], "e891_source_report_sha256": context["e891_report_sha256"], "successor_source_report_sha256"',1),
 ('"artifact_reader_derivation": record(out / "provenance/artifact-reader-inverse.json"),','"artifact_reader_derivation": record(out / "provenance/artifact-reader-inverse.json"), "outer_producer_derivation": record(out / "provenance/outer-producer-inverses.json"),',1),
 ('"parent_aggregate": record(out / "parent-aggregate.hepta"),','"parent_aggregate": record(out / "parent-aggregate.hepta"), "e891_parent_aggregate": record(out / "e891-parent-aggregate.hepta"),',1),
 ('out / "e891-support-before.json"','out / "factory3485-support-before.json"',1),
 ('out / "e891-support-after.json"','out / "factory3485-support-after.json"',1),
 ('_E891_APPLY_SOURCE=apply_source, _E891_SUPPORT=check_support','_FACTORY3485_APPLY_SOURCE=apply_source, _FACTORY3485_SUPPORT=check_support',1),
 (':explicit-e891-fresh-cold',':explicit-factory3485-fresh-cold',1),
 ('heptatorch.portable3478-int64.cold-attempt-failure.v1','heptatorch.factory3485.cold-attempt-failure.v1',1),
 ('FAIL_SOURCE_DERIVED_E891_COLD_ATTEMPT','FAIL_SOURCE_DERIVED_FACTORY3485_COLD_ATTEMPT',1),
])
build=derive_outer('build.py',changes)

changes=[
 ('Complete e891 fresh-cold binding; invoke full source replay in a dedicated reader process.','Complete factory3485 binding; its permanent source audit hooks require a dedicated reader process.',1),
 ('CUSTODY_SHA256 = "f0e404c1ccb696eda9ae59445a5604dd144e7bb05f7d8f3892eb2641fff69b7e"','CUSTODY_SHA256 = "'+CUSTODY_SHA+'"',1),
 ('PROFILE_NAME = "portable3478_int64_source_derived_cold"','PROFILE_NAME = "factory3485_source_derived_cold"',1),
 ('PASS_COMPLETE_FRESH3478_INT64_NATIVE_ARTIFACTS_ONLY','PASS_COMPLETE_FRESH3485_FACTORY_NATIVE_ARTIFACTS_ONLY',1),
 ('heptatorch.e891.full-artifact-reader-binding.v1','heptatorch.factory3485.full-artifact-reader-binding.v1',1),
 ('PASS_COMPLETE_E891_NATIVE_ARTIFACTS_ONLY','PASS_COMPLETE_FACTORY3485_NATIVE_ARTIFACTS_ONLY',1),
 ('    return context, derived, original\n','    for field,role in (("e891_consumer_package","e891_consumer"),("e891_source_root","e891_prepared"),("e891_module_root","e891_module"),("original_writer_basis_root","writer_basis")):\n        K.need(top[field]==context["paths"][role],"actual complete pinned source role: "+field)\n    K.need(top["e891_source_report_sha256"]==context["e891_report_sha256"],"entire original e891 caller report unchanged")\n    return context, derived, original\n',1),
 ('heptatorch.portable3478-int64.source-derived-cold.build.v1','heptatorch.factory3485.source-derived-cold.build.v1',1),
 ('PASS_SOURCE_DERIVED_E891_FRESH_COLD_BUILD_ONLY','PASS_SOURCE_DERIVED_FACTORY3485_FRESH_COLD_BUILD_ONLY',1),
 ('independent e891 source-derived fresh-cold result','independent factory3485 source-derived fresh-cold result',1),
 ('("functions", 3478), ("units", 30)','("functions", 3485), ("units", 30)',1),
 ('("complete_successor_producer_files", 18), ("actual_successor_admission_callees", 193)','("complete_successor_producer_files", 9), ("original_writer_files", 4), ("complete_e891_producer_files", 18), ("complete_factory_source_gates", 5), ("actual_successor_admission_callees", 193)',1),
 ('("artifact-reader-inverse.json", context["whole_artifact_reader_inverse"]), ("closure-before.json", context)','("artifact-reader-inverse.json", context["whole_artifact_reader_inverse"]), ("outer-producer-inverses.json", context["whole_outer_producer_inverses"]), ("closure-before.json", context)',1),
 ('        "artifact_reader_derivation": directory / "provenance/artifact-reader-inverse.json",\n','        "artifact_reader_derivation": directory / "provenance/artifact-reader-inverse.json",\n        "outer_producer_derivation": directory / "provenance/outer-producer-inverses.json",\n',1),
 ('        "parent_aggregate": directory / "parent-aggregate.hepta",\n','        "parent_aggregate": directory / "parent-aggregate.hepta",\n        "e891_parent_aggregate": directory / "e891-parent-aggregate.hepta",\n',1),
 ('directory / "e891-support-before.json"','directory / "factory3485-support-before.json"',1),
 ('directory / "e891-support-after.json"','directory / "factory3485-support-after.json"',1),
 ('"producer/out/aggregate.hepta"','"source-output/aggregate.hepta"',1),
 ('    shared = composition["shared_training_bodies"]\n','    K.need(K.read(directory/"e891-parent-aggregate.hepta",K.E891_SOURCE,0o644)[0]==K.read(p["successor_prepared"]/"generated/parent-e891.hepta",K.E891_SOURCE,0o644)[0]==K.read(p["e891_prepared"]/"generated/aggregate.hepta",K.E891_SOURCE,0o644)[0],"all complete original e891 parent source bytes retained")\n    shared = composition["shared_training_bodies"]\n',1),
 ('"e891-support-"','"factory3485-support-"',1),
 ('heptatorch.portable3478-int64.cold-plan.v1','heptatorch.factory3485.cold-plan.v1',1),
 ('K.same(plan["parent_source"], K.PARENT_SOURCE) and K.same(plan["context"], context)','K.same(plan["parent_source"], K.E891_SOURCE) and K.same(plan["base_source"], K.PARENT_SOURCE) and K.same(plan["context"], context)',1),
 ('heptatorch.portable3478-int64.full-cold-binding.v1','heptatorch.factory3485.full-cold-binding.v1',1),
 ('PASS_COMPLETE_SOURCE_DERIVED_E891_COLD_BINDING','PASS_COMPLETE_SOURCE_DERIVED_FACTORY3485_COLD_BINDING',1),
 ('"parent_source": K.PARENT_SOURCE, "native_sha256"','"parent_source": K.E891_SOURCE, "base_source": K.PARENT_SOURCE, "native_sha256"',1),
 ('"functions": 3478, "units": 30','"functions": 3485, "units": 30',1),
 ('"successor_producer_inputs": 18, "actual_successor_admission_callees": 193','"successor_producer_inputs": 9, "original_writer_inputs": 4, "complete_e891_producer_inputs": 18, "complete_factory_source_gates": 5, "actual_successor_admission_callees": 193',1),
 ('dict(functions=3478, units=30, prefix="hiaoverlap3478", source=K.SOURCE["sha256"], linker=K.LINKER)','dict(functions=3485, units=30, prefix="hiafactory3485", source=K.SOURCE["sha256"], linker=K.LINKER)',1),
 ('original.check(first / "native", second / "native", 3478, "hiaoverlap3478")','original.check(first / "native", second / "native", 3485, "hiafactory3485")',1),
 ('heptatorch.portable3478-int64.double-cold.v1','heptatorch.factory3485.double-cold.v1',1),
 ('PASS_COMPLETE_SOURCE_DERIVED_E891_DOUBLE_COLD_ONLY','PASS_COMPLETE_SOURCE_DERIVED_FACTORY3485_DOUBLE_COLD_ONLY',1),
]
binding=derive_outer('binding.py',changes)
save(OUT/'producer-inverses.json',{'schema':'heptatorch.factory3485.outer-producer-inverses.v1','files':proofs,'scope':'COMPLETE_SOURCE_BYTES_ONLY_NO_EXECUTION_TRANSFER'})
K=load(OUT/'custody.py','factory3485_generated_custody')
lock={'schema':'heptatorch.factory3485.cold-consumer-inputs.v1','profile':K.PROFILE,'source_lock_sha256':K.SOURCE_LOCK,'parent_consumer_lock_sha256':K.PARENT_CONSUMER_LOCK,'successor_source_lock_sha256':K.SUCCESSOR_SOURCE_LOCK,'files':{name:K.pin((OUT/name).read_bytes()) for name in sorted(K.CODE_FILES)}}
lock_raw=save(OUT/'inputs.json',lock)
_,consumer=K.bootstrap(OUT,K.pin(lock_raw)['sha256'])
actual=D.verify_outer(K,OUT)
D.need(K.same(actual['files'],proofs),'full generated inverses independently read')
report={'schema':'heptatorch.factory3485.cold-producer-generation.v1','status':'PASS_COMPLETE_SOURCE_INVERSES_ONLY','files':consumer,'changed_complete_functions':{n:proofs[n]['changed_complete_functions'] for n in proofs},'unchanged_complete_functions':{n:proofs[n]['unchanged_complete_functions'] for n in proofs},'native_executed':False,'compiler_executed':False,'full_source_chain_executed':False,'historical_qualification_transferred':False}
save(ROOT/'cold-generation-report.json',report)
print(json.dumps({'status':report['status'],'lock':K.pin(lock_raw),'files':{n:K.pin((OUT/n).read_bytes()) for n in sorted(consumer)}},sort_keys=True))
