#!/usr/bin/env python3
"""Admit complete combined production sources and paired products before public observations."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import stat
import sys

NATIVE_LIMITS=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,
    link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,
    stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
RESOURCE_LIMITS=dict(schema='heptatorch.f32-triple3410.paired-resource.v1',startup_disk_bytes=8589934592,
    disk_reserve_bytes=2147483648,startup_memory_bytes=3221225472,memory_reserve_bytes=2147483648,
    group_output_cap_bytes=4294967296,stop_before_group_bytes=3758096384,sample_interval_seconds=2,timeout_seconds=3600)
BAD=('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors',
     'terminated_process_groups','running_descendants_after_cleanup')
PARENT=dict(bytes=11610531,sha256='44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15')
COMPILER=dict(bytes=729088,sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f')
LINKER=dict(bytes=450560,sha256='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68')
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')

SOURCE=dict(bytes=11825347,sha256='35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06')
PRIOR=dict(bytes=11813908,sha256='a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5')
ND_SOURCE=dict(bytes=11678901,sha256='a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b')
LEGACY=dict(bytes=11718419,sha256='de0f20d8118312b241c916ee3c9a6a91502ec57916398749217b8bdd6c413577')

def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def check_source_proof(value):
    successor=value;FIXTURE=SOURCE
    need(successor['status']=='PASS_COMPLETE_CORE3675_SOURCE_ONLY' and successor['source']==FIXTURE and
         successor['parent']==PARENT and successor['previous_core']==PRIOR and successor['functions']==3675 and
         successor['whole_parent_byte_inverse'] and successor['unchanged_parent_functions']==3578 and
         len(successor['replaced_functions'])==17 and len(successor['added_functions'])==80 and
         len(successor['new_replaced_functions'])==3 and len(successor['new_added_functions'])==5 and
         successor['unchanged_previous_core_functions']==3667 and
         len(successor['all_ten_whole_source_inverses'])==10 and
         all(row['complete_byte_inverse'] for row in successor['all_ten_whole_source_inverses']) and
         successor['complete_original_core_composer_executed'] and successor['complete_corrected_ND_composer_executed'] and
         successor['original_five_core_controls_reexecuted'] and successor['original_nineteen_ND_controls_reexecuted'] and
         successor['all_sixteen_new_ND_controls_reexecuted'] and successor['complete_donor_source_inputs_retained']==75 and
         successor['unchanged_original_RMSprop_math_functions']==16 and successor['whole_Adagrad_component_bodies_unchanged'] and
         successor['whole_cumsum_component_bodies_unchanged'] and successor['both_NaN_corrections_unchanged'] and
         successor['all_eighteen_ND_predecessor_functions_unchanged'] and successor['all_eight_frozen_builders_unchanged'] and
         successor['highest_SSA_slot']<=2047 and successor['original_SSA_ceiling']==2047 and
         successor['original_max_block_arguments']==16 and successor['all_inputs_unchanged'] and
         len(successor['negative_controls'])==3 and all(c['status']=='REJECTED' for c in successor['negative_controls']) and
         successor['source_inputs_only'] and not successor['numerical_qualification_transferred'] and
         not successor['MSE_included'] and successor['original_link_and_ND_numerical_failures_retained'],
         'complete corrected shared core, ten whole-source inverses and all original source gates')
    donor=successor['complete_corrected_ND_source_proof']
    need(donor['candidate']==ND_SOURCE and donor['functions']==3618 and donor['whole_parent_inverse'] and
         len(donor['complete_original_ND_negative_controls'])==19 and
         all(c['status']=='REJECTED' for c in donor['complete_original_ND_negative_controls']) and
         len(successor['complete_corrected_ND_negative_controls'])==16 and
         all(c['status']=='REJECTED' for c in successor['complete_corrected_ND_negative_controls']),
         'whole corrected N-D donor and all35 actual inherited/new source controls')
    proof=successor['complete_original_core_source_proof']
    need(proof['status']=='PASS_COMPLETE_CORE3670_SOURCE_ONLY' and proof['source']==PRIOR and
         proof['functions']==3670 and proof['whole_parent_byte_inverse'] and
         proof['unchanged_parent_functions']==3581 and len(proof['replaced_functions'])==14 and
         len(proof['added_functions'])==75 and len(proof['component_proofs'])==6 and
         all(p['whole_source_reproduced'] and p['whole_parent_inverse'] for p in proof['component_proofs']) and
         len(proof['all_eight_whole_source_inverses'])==8 and
         all(p['complete_byte_inverse'] for p in proof['all_eight_whole_source_inverses']) and
         proof['unchanged_previous_core_functions']==3637 and len(proof['complete_ND_predecessor_aliases'])==6 and
         len(proof['both_NaN_corrections_preserved'])==2 and proof['unchanged_original_RMSprop_math_functions']==16 and
         proof['whole_Adagrad_component_bodies_unchanged'] and proof['whole_cumsum_component_bodies_unchanged'] and
         proof['all_inputs_unchanged'] and proof['highest_SSA_slot']<=2047 and
         proof['original_SSA_ceiling']==2047 and proof['original_max_block_arguments']==16 and
         len(proof['negative_controls'])==5 and all(c['status']=='REJECTED' for c in proof['negative_controls']) and
         proof['previous_three_source_controls_retained'] and proof['complete_original_composer_inverse'] and
         not proof['numerical_qualification_transferred'],
         'all six complete stages, dependent parents and eight whole-source inverses')

def check_legacy_source_proof(proof):
    need(proof['status']=='PASS_COMPLETE_ADAGRAD_SOURCE_ONLY' and proof['source']==LEGACY and proof['functions']==3633 and
         proof['whole_parent_byte_inverse'] and proof['complete_parent_byte_inverse'] and proof['unchanged_parent_functions']==3593 and
         proof['unchanged_original_RMSprop_math_functions']==16 and len(proof['added_functions'])==38 and
         len(proof['complete_original_clone_inverses'])==24 and proof['old_optimizers_math_unchanged'] and len(proof['rejection_controls'])==4,
         'whole original Adagrad production source, all original bodies and original rejection controls')
    need(proof['parent']==PARENT and proof['all_original_SSA_checks'] and proof['original_SSA_ceiling']==2047 and
         proof['highest_SSA_slot']<=2047 and proof['original_max_block_arguments']==16 and
         proof['all_new_typed_CFG_checks'] and proof['complete_dense_envelope'] and proof['original_call_ABI_and_DAG'] and
         proof['all_inputs_unchanged'] and all(row['status']=='REJECTED' for row in proof['rejection_controls']) and
         set(proof['changed_parent_functions'])=={'owned_optimizer_command','optimizer_audit_record'},
         'every unchanged original Adagrad source gate and typed control')

def check_partition(value):
    need(value['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and value['source_sha256']==SOURCE['sha256'] and
         value['functions']==3675 and value['units_planned']==32 and value['complete_core_bodies_matched']==3675,
         'entire actual common-core partition')
    capacity=value['partition_capacity']
    need(capacity['status']=='PASS_SOURCE_ONLY' and capacity['source']==SOURCE and capacity['functions']==3675 and
         capacity['units']==32 and capacity['global_patch_capacity']==32768 and capacity['external_call_sites']==32086 and
         capacity['external_call_sites']<=32768 and capacity['complete_original_partition_source_inverse'] and
         capacity['all_original_unit_limits_preserved'] and capacity['whole_aggregate_bytes_unchanged'] and
         capacity['all_complete_function_bodies_unchanged'] and capacity['original_topological_order_unchanged'] and
         capacity['unchanged_support_sources'] and capacity['partition_derivation']['complete_original_file_inverse'] and
         capacity['partition_derivation']['original_outer_source_manifest_body_ABI_DAG_and_unit_checks_preserved'] and
         capacity['partition_derivation']['all_original_limits_preserved'] and not capacity['numerical_qualification_granted'],
         'unchanged original source, ordering, unit limits and global patch capacity')
    need(len(capacity['source_units'])==32 and sum(row['external_calls'] for row in capacity['source_units'])==32086 and
         all(row['bytes']<=1048576 and row['signatures']<=256 and row['functions']<=256 and
             row['instructions']<=8192 and row['blocks']<=2560 for row in capacity['source_units']),
         'every complete partition source and original unit budget')

def module(path,label):
    spec=importlib.util.spec_from_file_location(label,path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result

def legacy_body_join(legacy_raw,current_raw,proof,legacy_root):
    check_legacy_source_proof(proof)
    C=module(Path(legacy_root)/'basis-call-checker.py','adagrad3675_unchanged_full_body_join')
    before=C.functions(legacy_raw.decode());after=C.functions(current_raw.decode())
    need(len(before)==3633 and len(after)==3675,'both complete production body populations')
    names=proof['added_functions']+proof['changed_parent_functions']
    need(len(names)==len(set(names))==40,'all thirty-eight Adagrad additions and both whole entry routes')
    for name in names:need(before[name]==after[name],'entire unchanged Adagrad body '+name)
    math=[name for name in before if name.startswith('rmsprop_math_')]
    need(len(math)==16 and all(before[name]==after[name] for name in math),'all sixteen original RMSprop math bodies')
    return dict(Adagrad={name:pin(before[name].encode()) for name in sorted(names)},
                RMSprop={name:pin(before[name].encode()) for name in sorted(math)})

def admit(build_root,production_root,output,config):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated complete ordinary production admission')
    build_root=Path(build_root).resolve();production_root=Path(production_root).resolve();output=Path(output).resolve()
    expected=config['production'];source=config['source'];native=config['native']
    need(source==SOURCE and config['native_binding_pending'] is False and isinstance(native,dict) and
         native.get('bytes',0)>0 and len(native.get('sha256',''))==64,'complete actual common-image binding')
    need(expected['functions']==3675 and expected['units']==32 and expected['products']==103 and
         expected['source_files']==87,'entire declared combined production populations')
    inputs={}
    def get(path,want=None):
        path=Path(path);a=path.lstat()
        need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary complete production input '+str(path))
        raw=path.read_bytes();z=path.lstat()
        need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in
             ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete production input')
        value=pin(raw)
        if want is not None:
            need(value=={k:want[k] for k in ('bytes','sha256')},'exact complete production input '+str(path))
            if 'mode' in want:need(stat.S_IMODE(a.st_mode)==want['mode'],'same complete product mode')
        name=str(path);need(name not in inputs or inputs[name]==value,'single complete input identity')
        inputs[name]=value;return raw
    def obj(path,want=None):return json.loads(get(path,want))
    def ledger(rows):
        for path,want in rows.items():get(path,want)
    def process(value,timeout=None):
        need(value['started'] and value['exit_code']==0 and value['stdout_EOF'] and value['stderr_EOF'] and
             value['stderr_bytes']==0 and not any(value.get(k) for k in BAD),'all unchanged original terminal predicates')
        if timeout is not None:need(value['timeout_seconds']==timeout,'original process budget preserved')
    def terminal(value,directory,timeout):
        process(value,timeout)
        for stream in ('stdout','stderr'):
            get(directory/('runner.'+stream),dict(bytes=value[stream+'_bytes'],sha256=value[stream+'_sha256']))
        need(obj(directory/'terminal.json')==value,'whole saved original terminal')
    def resources(value):
        need(value['profile']==RESOURCE_LIMITS and value['sample_count']>0 and value['final_resource_violation'] is None and
             value['actual_process_resource_violation'] is None,'all original resource limits and actual observations')
        inv=value['complete_original_process_inverse']
        need(inv['complete_original_file_inverse'] and
             inv['original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged'] and
             inv['original_bytes']==SUPERVISOR['bytes'] and inv['original_sha256']==SUPERVISOR['sha256'],
             'complete original supervisor source inverse')
        need(value['minima']['disk_free_bytes']>=RESOURCE_LIMITS['disk_reserve_bytes'] and
             value['minima']['memory_available_bytes']>=RESOURCE_LIMITS['memory_reserve_bytes'] and
             max(value['peaks']['group_logical_bytes'],value['peaks']['group_allocated_bytes'])<
                RESOURCE_LIMITS['stop_before_group_bytes'],'all measured resource extrema')
    get(Path(__file__).resolve())
    production_manifest_raw=get(production_root/'native-source-manifest.json',expected['source_manifest'])
    production_manifest=json.loads(production_manifest_raw)
    actual={str(p.relative_to(production_root)) for p in production_root.rglob('*') if p.is_file()}
    need(actual==set(production_manifest['files'])|{'native-source-manifest.json'} and
         len(actual)==expected['source_files'],'entire frozen production-source population')
    for name,want in production_manifest['files'].items():get(production_root/name,want)
    need(production_manifest['source']==source and production_manifest['production_parent']==PARENT and
         production_manifest['functions']==3675,'same complete production source ancestry')
    outer=obj(build_root/'report.json',expected['resource_report'])
    pair=obj(build_root/'build/report.json',expected['paired_report'])
    need(outer['status']=='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY' and outer['source']==source and
         outer['native']==native and outer['functions']==3675 and outer['units']==expected['units'] and
         outer['whole_3675_runtime_built'] and outer['all_inputs_unchanged'] and outer['all_original_resource_limits_preserved'] and
         outer['whole_original_resource_implementation_unchanged'] and outer['whole_original_supervisor_unchanged'],
         'actual independently completed complete combined resource build')
    ledger(obj(build_root/'complete-inputs.json'))
    startup=obj(build_root/'resource-start.json')
    need(startup['profile']==RESOURCE_LIMITS and startup['actual']['disk_free_bytes']>=RESOURCE_LIMITS['startup_disk_bytes'] and
         startup['actual']['memory_available_bytes']>=RESOURCE_LIMITS['startup_memory_bytes'],
         'all original actual startup resource limits')
    terminal(outer['process'],build_root/'control',3600)
    resources(obj(build_root/'control/resource-report.json',outer['resource_report']))
    need(pair['status']=='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY' and pair['source']==source and pair['native']==native and
         pair['functions']==3675 and pair['units']==expected['units'] and pair['whole_3675_runtime_built'] and
         pair['complete_products_identical'] and pair['inputs_unchanged'] and pair['native_limits_unchanged'] and
         not pair['combined_public_APIs_qualified'],'all original complete paired-build predicates')
    ledger(pair['inputs'])
    parent_paths=[Path(path) for path,want in pair['inputs'].items() if want==PARENT]
    need(len(parent_paths)==1,'one complete original Saved3595 production ancestor')
    source_raw=get(build_root/'build/source/aggregate.hepta',source)
    proof_raw=get(build_root/'build/source/source-admission.json',expected['source_proof'])
    check_source_proof(json.loads(proof_raw))
    need([x['phase'] for x in pair['processes']]==['source','partition','native-first','native-second'],
         'all four original source, partition and cold build phases')
    for phase in pair['processes']:
        terminal(phase['terminal'],build_root/'build/processes'/phase['phase'],1200)
    partition=obj(build_root/'build/partition/partition.json');check_partition(partition)
    for path,want in partition['inputs'].items():need(pin(get(path))['sha256']==want,'complete actual partition input')
    partition_manifest=get(build_root/'build/partition/manifest.json')
    need(pin(partition_manifest)['sha256']==partition['manifest_sha256'],'complete partition manifest bytes')
    get(build_root/'build/partition/runtime.hepta',source)
    unit_paths=[dict(name=row['name'],path='units/'+row['name']+'.hepta',sha256=row['sha256'])
                for row in partition['partition_capacity']['source_units']]
    need(json.loads(partition_manifest)['units']==unit_paths,'all complete partition unit paths and hashes match the frozen manifest')
    for row in partition['partition_capacity']['source_units']:
        get(build_root/'build/partition/units'/(row['name']+'.hepta'),{**row,'mode':0o644})
    products=[];processes=0
    for name in ('native-first','native-second'):
        directory=build_root/'build'/name
        b=obj(directory/'build.json',pair['builds'][name]['report'])
        need(b['status']=='PASS_NATIVE_BUILD_ONLY' and b['source_sha256']==source['sha256'] and
             b['native_sha256']==native['sha256'] and b['native_bytes']==native['bytes'] and b['functions']==3675 and
             b['units_planned']==len(b['units'])==expected['units'] and len(b['processes'])==expected['units']+1 and
             not b['objects_reused'] and b['all_inputs_unchanged'] and b['limits']==NATIVE_LIMITS and b['link_exit']==0 and
             b['compiler_sha256']==COMPILER['sha256'] and b['linker_sha256']==LINKER['sha256'] and
             b['stack']['required_stack_bytes']<=8388608 and b['stack']['reserved_helper_and_startup_bytes']==4096 and
             b['linker_image16_derivation']['complete_original_source_inverse'],
             'every original cold-build, full budget, tool and stack predicate')
        for p in b['processes']:process(p)
        for u in b['units']:
            need(u['compiler_exit']==0 and u['compiler_stderr_bytes']==0 and u['functions']<=256 and
                 u['instructions']<=8192 and u['blocks']<=2560 and u['object_bytes']<=1048576,
                 'every original unit, instruction and object bound')
        processes+=len(b['processes']);ledger(b['inputs'])
        product=obj(build_root/'build'/(name+'-products.json'))
        need(len(product)==pair['builds'][name]['products']==expected['products'],'all declared paired products')
        required={'heptatorch','runtime.hepta','manifest.json','link.request.bin','link.stderr',
                  'toolchain/stack-module-compiler','toolchain/stack-linker-session'}
        for u in b['units']:required.update(u['name']+suffix for suffix in ('.hepta','.o','.stderr'))
        need(set(product)==required and {str(p.relative_to(directory)) for p in directory.rglob('*') if p.is_file()}==
             required|{'build.json'},'complete actual product population without omitted or added files')
        for name,want in product.items():get(directory/name,want)
        get(directory/'runtime.hepta',source);get(directory/'heptatorch',native)
        products.append(product)
    need(products[0]==products[1] and processes==2*(expected['units']+1),'all actual paired product bytes and modes identical')
    legacy_root=production_root.parent/'basis-adagrad3633'
    legacy_lock=obj(legacy_root/'source-lock.json',config['legacy_adagrad_source_lock'])
    need(len(legacy_lock['files'])==18 and {str(p.relative_to(legacy_root)) for p in legacy_root.rglob('*') if p.is_file()}==
         set(legacy_lock['files'])|{'source-lock.json'},'all nineteen unchanged original Adagrad source files')
    for name,want in legacy_lock['files'].items():get(legacy_root/name,want)
    legacy_proof_raw=get(production_root.parent/'basis-adagrad3633-source-admission.json',config['legacy_adagrad_source_proof'])
    legacy_proof=json.loads(legacy_proof_raw);check_legacy_source_proof(legacy_proof)
    inverse_stream=io.StringIO()
    with contextlib.redirect_stdout(inverse_stream):module(production_root/'verify_build.py','adagrad3675_all_original_build_inverses').main()
    inverse_text=inverse_stream.getvalue();inverse_report=json.loads(inverse_text)
    need(inverse_report['status']=='PASS_COMPLETE_CORE3675_BUILD_SOURCE_ONLY' and inverse_report['source_files']==87 and
         inverse_report['total_build_inverses']==8 and inverse_report['all_eight_frozen_builders_unchanged'] and
         inverse_report['whole_original_limits_and_terminal_predicates_unchanged'] and
         inverse_report['whole_original_supervisor_and_resource_unchanged'] and inverse_report['all_inputs_unchanged'],
         'all original and successor builder source inverses actually reexecuted')
    with (output/'complete-build-source-inverses.json').open('x') as stream:stream.write(inverse_text)
    get(output/'complete-build-source-inverses.json',pin(inverse_text.encode()))
    reproduced=output/'complete-production-source-reproduction'
    need(not reproduced.exists(),'fresh complete source reproduction output')
    spec=importlib.util.spec_from_file_location('adagrad3675_complete_combined_source_reproduction',production_root/'compose.py')
    composer=importlib.util.module_from_spec(spec);spec.loader.exec_module(composer)
    previous_argv=sys.argv;captured=io.StringIO()
    try:
        sys.argv=[str(production_root/'compose.py'),'--parent',str(parent_paths[0]),'--output',str(reproduced)]
        with contextlib.redirect_stdout(captured):result=composer.main()
        need(result in (None,0),'actual whole production composer success')
    finally:sys.argv=previous_argv
    rebuilt=get(reproduced/'aggregate.hepta',source);rebuilt_proof=get(reproduced/'source-admission.json',expected['source_proof'])
    need(rebuilt==source_raw and rebuilt_proof==proof_raw,'whole independently rerun production aggregate and source proof match')
    check_source_proof(json.loads(rebuilt_proof))
    stdout=captured.getvalue().encode()
    with (output/'production-source-reproduction.stdout').open('xb') as stream:stream.write(stdout)
    get(output/'production-source-reproduction.stdout',pin(stdout))
    legacy_reproduced=output/'original-adagrad-source-reproduction'
    need(not legacy_reproduced.exists(),'fresh original Adagrad source reproduction output')
    legacy_composer=module(legacy_root/'compose.py','adagrad3675_complete_original_math_composer')
    previous_argv=sys.argv;legacy_stdout=io.StringIO()
    try:
        sys.argv=[str(legacy_root/'compose.py'),'--parent',str(parent_paths[0]),'--output',str(legacy_reproduced)]
        with contextlib.redirect_stdout(legacy_stdout):result=legacy_composer.main()
        need(result in (None,0),'actual complete original Adagrad composer success')
    finally:sys.argv=previous_argv
    legacy_raw=get(legacy_reproduced/'aggregate.hepta',LEGACY)
    repeated_legacy_proof=get(legacy_reproduced/'source-admission.json',config['legacy_adagrad_source_proof'])
    need(repeated_legacy_proof==legacy_proof_raw,'complete original Adagrad proof byte equality')
    check_legacy_source_proof(json.loads(repeated_legacy_proof))
    legacy_stdout_raw=legacy_stdout.getvalue().encode()
    with (output/'original-adagrad-source-reproduction.stdout').open('xb') as stream:stream.write(legacy_stdout_raw)
    get(output/'original-adagrad-source-reproduction.stdout',pin(legacy_stdout_raw))
    body_join=legacy_body_join(legacy_raw,source_raw,legacy_proof,legacy_root)
    for path,want in list(inputs.items()):get(path,want)
    report=dict(schema='heptatorch.owned-adagrad3675.complete-production-admission.v1',
        status='PASS_COMPLETE_COMBINED_PRODUCTION_AND_ACTUAL_SOURCE_REPRODUCTION',source=source,native=native,
        production_manifest=pin(production_manifest_raw),paired_report=expected['paired_report'],
        resource_report=expected['resource_report'],source_proof=expected['source_proof'],
        production_source_files=expected['source_files'],functions=3675,units=expected['units'],
        paired_products=expected['products'],compiler_link_processes=processes,
        all_ten_complete_source_inverses=True,all_original_source_controls_retained=True,
        complete_build_source_inverses=pin(inverse_text.encode()),complete_build_source_inverse_count=8,
        original_adagrad_source=LEGACY,original_adagrad_source_proof=config['legacy_adagrad_source_proof'],
        original_adagrad_source_composer_reexecuted=True,all_24_original_clone_inverses_retained=True,
        all_four_original_adagrad_source_controls_retained=True,complete_original_math_body_join=body_join,
        partition=pin((build_root/'build/partition/partition.json').read_bytes()),external_call_sites=32086,
        whole_production_composer_reexecuted=True,whole_aggregate_and_proof_byte_equal=True,
        original_native_limits_preserved=True,original_resource_limits_preserved=True,
        complete_product_bytes_and_modes_identical=True,all_complete_inputs_unchanged=True,
        inputs=inputs,native_executed_here=False,Torch_executed_here=False,compiler_or_linker_executed_here=False,
        numerical_qualification_granted=False)
    raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    path=output/'production-admission.json'
    with path.open('xb') as stream:stream.write(raw)
    return report,pin(raw)

