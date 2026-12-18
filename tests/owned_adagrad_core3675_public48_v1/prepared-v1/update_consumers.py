#!/usr/bin/env python3
from pathlib import Path
import ast
import hashlib
import json

ROOT=Path(__file__).resolve().parent
APP=ROOT/'source';PREV=APP/'previous3633'
SOURCE=dict(bytes=11825347,sha256='35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06')
NATIVE=dict(bytes=13385728,sha256='47309913ebf4403ec3fdc01788d497299bca77d97195e4b856a5bde6a060e4fe')
PAIR=dict(bytes=39790,sha256='4555f696be707fe5a77f1b9abf761f58634ac395ed323d9b6be18110849b9119')
OUTER=dict(bytes=12916,sha256='0bbe063e2a6b0fb32e672619fc9bbab428b8e3fef1184bdda6d592b8b6e136c3')
edits={}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def change(name,changes):
    before=(PREV/name).read_text();value=before;rows=[]
    for old,new in changes:
        assert old and old!=new
        starts=[];cursor=0
        while True:
            at=value.find(old,cursor)
            if at<0:break
            starts.append(at);cursor=at+len(old)
        assert starts,(name,old[:100])
        for at in reversed(starts):value=value[:at]+new+value[at+len(old):]
        after_starts=[at+i*(len(new)-len(old)) for i,at in enumerate(starts)]
        rows.append(dict(before=old,after=new,occurrences=len(starts),offsets_before=starts,offsets_after=after_starts))
    if name.endswith('.py'):ast.parse(value)
    (APP/name).write_text(value)
    edits[name]=dict(schema='heptatorch.adagrad3675.complete-consumer-inverse.v1',name=name,
        before=pin(before.encode()),after=pin(value.encode()),edits=rows,complete_original_file_inverse=True)
    return value

old=(PREV/'native/native.py').read_text()
start=old.index("    resource_raw=admit(a.build_output/'report.json')")
end=old.index('    cases_raw=admit(a.cases);',start)
admission="""    config_raw=admit(HERE/'production-binding.json');config=json.loads(config_raw)
    need(config['source']==SOURCE and config['native']==NATIVE and config['native_binding_pending'] is False,
         'same actual complete common production binding')
    spec=importlib.util.spec_from_file_location('adagrad3675_complete_production_admission',HERE/'build_admission.py')
    A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
    production,production_pin=A.admit(a.build_output,HERE.parent/'production',a.output,config)
    for path,want in production['inputs'].items():admit(path,want)
    admit(a.output/'production-admission.json',production_pin)
    resource_raw=admit(a.build_output/'report.json',config['production']['resource_report'])
    pair_raw=admit(a.build_output/'build/report.json',config['production']['paired_report'])
"""
old_source=next(line for line in old.splitlines() if line.startswith('SOURCE='))
old_native=next(line for line in old.splitlines() if line.startswith('NATIVE='))
change('native/native.py',[(old_source,'SOURCE='+repr(SOURCE)),(old_native,'NATIVE='+repr(NATIVE)),
    (old[start:end],admission),('heptatorch.owned-adagrad3633.public-native-observation.v1','heptatorch.owned-adagrad3675.public-native-observation.v1'),
    ("        only_public_protocol_used=True,process_memory_accessed=False,host_expected_numeric_values_computed=False,\n",
     "        production_admission=production_pin,complete_new_production_admission=True,\n        only_public_protocol_used=True,process_memory_accessed=False,host_expected_numeric_values_computed=False,\n")])
change('native/run_native.py',[('heptatorch.owned-adagrad3633.public-native-resource.v1','heptatorch.owned-adagrad3675.public-native-resource.v1')])

binding=json.loads((APP/'binding.json').read_text())
binding.update(native=NATIVE,native_binding_pending=False,actual_paired_job='1a28b28eddc-774e-6673',
    actual_paired_request_digest='001e6cf43888c6d8a0754dc286400e575c0b556285454e5891375a035f84c22d',
    paired_build_report=PAIR,resource_build_report=OUTER,original_paired_future_launch_fenced=True,
    current_process_quiescence_verified=False)
binding['production'].update(paired_report=PAIR,resource_report=OUTER)
for p in (APP/'binding.json',APP/'native/production-binding.json'):
    p.write_text(json.dumps(binding,sort_keys=True,indent=2)+'\n')

old=(PREV/'compare.py').read_text()
begin=old.index("    proof=obj(build_root/'build/source/source-admission.json')")
end=old.index("    need([row['phase'] for row in paired['processes']]",begin)
extension="""    import importlib.util
    config=obj(a.source/'binding.json')
    need(config==obj(a.source/'native/production-binding.json') and config['source']==N['source'] and
         config['native']==N['native'] and config['native_binding_pending'] is False,
         'same complete actual common-core binding in both producer and reader')
    spec=importlib.util.spec_from_file_location('adagrad3675_saved_production_source_checks',a.source/'native/build_admission.py')
    A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
    admission=obj(a.native/'native/production-admission.json',N['production_admission'])
    need(N['complete_new_production_admission'] and admission['status']=='PASS_COMPLETE_COMBINED_PRODUCTION_AND_ACTUAL_SOURCE_REPRODUCTION' and
         admission['source']==N['source'] and admission['native']==N['native'] and admission['functions']==3675 and
         admission['units']==32 and admission['paired_products']==103 and admission['compiler_link_processes']==66 and
         admission['production_source_files']==87 and admission['all_ten_complete_source_inverses'] and
         admission['all_original_source_controls_retained'] and admission['whole_production_composer_reexecuted'] and
         admission['whole_aggregate_and_proof_byte_equal'] and admission['original_native_limits_preserved'] and
         admission['original_resource_limits_preserved'] and admission['complete_product_bytes_and_modes_identical'] and
         admission['all_complete_inputs_unchanged'] and admission['original_adagrad_source_composer_reexecuted'] and
         admission['all_24_original_clone_inverses_retained'] and admission['all_four_original_adagrad_source_controls_retained'] and
         admission['complete_build_source_inverse_count']==8 and admission['external_call_sites']==32086 and
         not admission['native_executed_here'] and not admission['Torch_executed_here'] and
         not admission['compiler_or_linker_executed_here'] and not admission['numerical_qualification_granted'],
         'complete actual current production and retained original mathematical source gates')
    ledger(admission['inputs'])
    expected=config['production']
    need(admission['paired_report']==N['paired_build_report']==expected['paired_report'] and
         admission['resource_report']==N['resource_build_report']==expected['resource_report'] and
         admission['source_proof']==expected['source_proof'] and admission['production_manifest']==expected['source_manifest'],
         'every exact complete new source/build binding')
    production=obj(a.source/'production/native-source-manifest.json',expected['source_manifest'])
    need(set(production['files'])|{'native-source-manifest.json'}==
         {str(p.relative_to(a.source/'production')) for p in (a.source/'production').rglob('*') if p.is_file()} and
         len(production['files'])==86,'all87 complete production sources')
    for relative,want in production['files'].items():get(a.source/'production'/relative,want)
    proof_raw=get(build_root/'build/source/source-admission.json',expected['source_proof'])
    proof=json.loads(proof_raw);A.check_source_proof(proof)
    source_raw=get(build_root/'build/source/aggregate.hepta',N['source'])
    reproduced=a.native/'native/complete-production-source-reproduction'
    need(get(reproduced/'aggregate.hepta',N['source'])==source_raw and
         get(reproduced/'source-admission.json',expected['source_proof'])==proof_raw,
         'whole actual source reproduction and original build source/proof agree byte for byte')
    partition=obj(build_root/'build/partition/partition.json',admission['partition']);A.check_partition(partition)
    inverse=obj(a.native/'native/complete-build-source-inverses.json',admission['complete_build_source_inverses'])
    need(inverse['status']=='PASS_COMPLETE_CORE3675_BUILD_SOURCE_ONLY' and inverse['source_files']==87 and
         inverse['total_build_inverses']==8 and inverse['all_eight_frozen_builders_unchanged'] and
         inverse['whole_original_limits_and_terminal_predicates_unchanged'] and inverse['whole_original_supervisor_and_resource_unchanged'],
         'all eight full actual builder source inverses')
    legacy_root=a.source/'basis-adagrad3633';legacy_lock=obj(legacy_root/'source-lock.json',config['legacy_adagrad_source_lock'])
    need(set(legacy_lock['files'])|{'source-lock.json'}==
         {str(p.relative_to(legacy_root)) for p in legacy_root.rglob('*') if p.is_file()} and len(legacy_lock['files'])==18,
         'all19 complete original mathematical source files')
    for relative,want in legacy_lock['files'].items():get(legacy_root/relative,want)
    old_proof_raw=get(a.source/'basis-adagrad3633-source-admission.json',config['legacy_adagrad_source_proof'])
    legacy_reproduced=a.native/'native/original-adagrad-source-reproduction'
    need(get(legacy_reproduced/'source-admission.json',config['legacy_adagrad_source_proof'])==old_proof_raw,
         'entire actual original Adagrad source proof reproduced')
    old_proof=json.loads(old_proof_raw);A.check_legacy_source_proof(old_proof)
    old_raw=get(legacy_reproduced/'aggregate.hepta',A.LEGACY)
    need(A.legacy_body_join(old_raw,source_raw,old_proof,legacy_root)==admission['complete_original_math_body_join'],
         'all40 complete original Adagrad bodies and all16 original RMSprop math bodies checked independently')
"""
change('compare.py',[(old[begin:end],extension),
    ("build_outer['functions']==3633","build_outer['functions']==3675"),
    ("paired['functions']==3633","paired['functions']==3675"),
    ("build['functions']==3633","build['functions']==3675"),
    ("'whole_3633_runtime_built'","'whole_3675_runtime_built'"),
    ('heptatorch.owned-adagrad3633.public48-complete-join.v1','heptatorch.owned-adagrad3675.public48-complete-join.v1'),
    ("        inputs=inputs,audit=AUDIT,native_executed_here=False,Torch_executed_here=False,process_memory_accessed=False,\n",
     "        complete_new_production_admission=N['production_admission'],original_Adagrad_source_gates_retained=True,\n        complete_current_source_reproduction_verified=True,original_public_matrix_arithmetic_unchanged=True,\n        inputs=inputs,audit=AUDIT,native_executed_here=False,Torch_executed_here=False,process_memory_accessed=False,\n")])

old=(PREV/'check_source.py').read_text()
source_line=next(line for line in old.splitlines() if line.startswith('SOURCE='))
native_line=next(line for line in old.splitlines() if line.startswith('NATIVE='))
legacy_gate="""    previous=root/'previous3633'
    old_manifest=read('previous3633/source-manifest.json',dict(bytes=5398,sha256='4f6aa858895d10c96ddce2e00e01ed96b4e0ca715891fb987b7c798828a610ef'))
    old_index=json.loads(old_manifest)
    need({str(p.relative_to(previous)) for p in previous.rglob('*') if p.is_file()}==set(old_index['files'])|{'source-manifest.json'} and
         len(old_index['files'])==33,'all34 complete original public-source files retained')
    for name,want in old_index['files'].items():read('previous3633/'+name,want)
    spec=importlib.util.spec_from_file_location('adagrad3675_entire_previous_source_gate',previous/'check_source.py')
    original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
    previous_output=a.output.with_name(a.output.name+'.previous3633.json')
    previous_output.parent.mkdir(parents=True,exist_ok=True)
    argv=sys.argv;capture=io.StringIO()
    try:
        sys.argv=[str(previous/'check_source.py'),'--source',str(previous),'--manifest-sha256',pin(old_manifest)['sha256'],'--output',str(previous_output)]
        with contextlib.redirect_stdout(capture):returncode=original.main()
        need(returncode==0,'complete original public-source admission reexecuted')
    finally:sys.argv=argv
    previous_report_raw=previous_output.read_bytes();previous_report=json.loads(previous_report_raw)
    need(previous_report['status']=='PASS_COMPLETE_ADAGRAD_PUBLIC48_SOURCE_ONLY' and previous_report['files']==34 and
         previous_report['cases']==48 and previous_report['cycles']==384 and previous_report['snapshots']==3450 and
         previous_report['fixture']['checks_count']==45 and previous_report['whole_original_reader_inverse'] and
         previous_report['whole_original_native_inverse'] and previous_report['whole_original_resource_inverse'],
         'every unchanged original source gate and all45 original finite saved fixtures')
    successor=json.loads(read('successor-inverses.json'))
    need(set(successor['records'])=={'native/native.py','native/run_native.py','compare.py','check_source.py'},
         'all four changed original public programs have complete reversals')
    for name,record in successor['records'].items():inverse(read('previous3633/'+name),read(name),record)
    def definitions(raw):
        text=raw.decode();lines=text.splitlines(keepends=True)
        return {n.name:''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(text).body
                if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    old_native=definitions(read('previous3633/native/native.py'));new_native=definitions(read('native/native.py'))
    need(all(old_native[name]==new_native[name] for name in old_native if name!='main'),
         'all complete original public observation, scalar, state and transport functions unchanged')
    old_reader=read('previous3633/compare.py').decode();new_reader=read('compare.py').decode()
    need(old_reader[:old_reader.index('def main():')]==new_reader[:new_reader.index('def main():')],
         'whole original pure audit hook, packet decoder and public protocol reader unchanged')
    def math_body(text):return text[text.index('    differences=[];counts='):text.index('    result=dict(schema=')]
    need(math_body(old_reader)==math_body(new_reader),'entire original independent reference arithmetic and saved wire traversal unchanged')
    need(read('reader_checks.py')==read('previous3633/reader_checks.py'),'all original finite saved fixtures unchanged')
    for name in ref['files']:need(read('reference/'+name)==read('previous3633/reference/'+name),'entire unchanged reference source '+name)
    production=json.loads(read('production/native-source-manifest.json',binding['production']['source_manifest']))
    need(production['functions']==3675 and len(production['files'])==86 and
         set(production['files'])|{'native-source-manifest.json'}==
         {str(p.relative_to(root/'production')) for p in (root/'production').rglob('*') if p.is_file()},'all87 complete new production source files')
    for name,want in production['files'].items():read('production/'+name,want)
    legacy=json.loads(read('basis-adagrad3633/source-lock.json',binding['legacy_adagrad_source_lock']))
    need(len(legacy['files'])==18 and set(legacy['files'])|{'source-lock.json'}==
         {str(p.relative_to(root/'basis-adagrad3633')) for p in (root/'basis-adagrad3633').rglob('*') if p.is_file()},
         'all19 original Adagrad mathematical source files retained')
    for name,want in legacy['files'].items():read('basis-adagrad3633/'+name,want)
    read('basis-adagrad3633-source-admission.json',binding['legacy_adagrad_source_proof'])
    need(binding['native_binding_pending'] is False and binding['production']['functions']==3675 and
         binding['production']['units']==32 and binding['production']['products']==103 and
         binding==json.loads(read('native/production-binding.json')),'complete actual paired consumer binding')
"""
change('check_source.py',[(source_line,'SOURCE='+repr(SOURCE)),(native_line,'NATIVE='+repr(NATIVE)),
    ('import ast\n','import ast\nimport contextlib\nimport io\n'),
    ("len(paths)==34,'all thirty-four source files'","len(paths)==178,'all178 complete source files including frozen predecessors and production sources'"),
    ("binding['actual_paired_job']=='1a28a93d7d1-774e-6272'","binding['actual_paired_job']=='1a28b28eddc-774e-6673'"),
    ("    n=constants(read('native/native.py'));",legacy_gate+"    n=constants(read('native/native.py'));"),
    ('heptatorch.owned-adagrad3633.public-source-admission.v1','heptatorch.owned-adagrad3675.public-source-admission.v1'),
    ("        frozen_exact_policy_unchanged=True,fixture=fixture,inputs=inputs,native_executed=False,Torch_executed=False,\n",
     "        complete_previous_public_source_gate=previous_report,previous_source_gate_pin=pin(previous_report_raw),\n        previous_source_files=34,production_source_files=87,original_mathematical_source_files=19,\n        whole_original_observe_function_unchanged=True,whole_original_reader_and_math_body_unchanged=True,\n        frozen_exact_policy_unchanged=True,fixture=fixture,inputs=inputs,native_executed=False,Torch_executed=False,\n")])

(ROOT/'edit-records.json').write_text(json.dumps(edits,sort_keys=True,indent=2)+'\n')
print(json.dumps({name:record['after'] for name,record in edits.items()},sort_keys=True))
