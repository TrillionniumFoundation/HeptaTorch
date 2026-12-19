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

SOURCE=dict(bytes=11914640,sha256='756947746ecafa7a5f07683e954d894c5a85fb4e498487f4e26807ae316f33bc')
PRODUCTION_ROOT=Path('/tmp/HeptaTorch-combined-core3708-adam-f64-native-H-v1/package')
BASIS_NATIVE=Path('/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/package')
ACTUAL_PARENT=Path('/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/native-sampled-v1/build/source/aggregate.hepta')

PRIOR=dict(bytes=11813908,sha256='a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5')
ND_SOURCE=dict(bytes=11678901,sha256='a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b')
LEGACY=dict(bytes=11718419,sha256='de0f20d8118312b241c916ee3c9a6a91502ec57916398749217b8bdd6c413577')

def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def check_source_proof(value,production_root,arguments,capture):
    J=module(Path(__file__).with_name('source_binding.py'),'adam_order_complete_saved_source_validation')
    return J.check_proof(value,production_root,arguments,capture)

def check_partition(value):
    need(value['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and value['source_sha256']==SOURCE['sha256'] and
         value['functions']==3708 and value['units_planned']==32 and value['complete_core_bodies_matched']==3708,
         'entire actual common-core partition')
    capacity=value['partition_capacity']
    need(capacity['status']=='PASS_SOURCE_ONLY' and capacity['source']==SOURCE and capacity['functions']==3708 and
         capacity['units']==32 and capacity['global_patch_capacity']==32768 and capacity['external_call_sites']==32492 and
         capacity['external_call_sites']<=32768 and capacity['complete_original_partition_source_inverse'] and
         capacity['all_original_unit_limits_preserved'] and capacity['whole_aggregate_bytes_unchanged'] and
         capacity['all_complete_function_bodies_unchanged'] and capacity['original_topological_order_unchanged'] and
         capacity['unchanged_support_sources'] and capacity['partition_derivation']['complete_original_file_inverse'] and
         capacity['partition_derivation']['original_outer_source_manifest_body_ABI_DAG_and_unit_checks_preserved'] and
         capacity['partition_derivation']['all_original_limits_preserved'] and not capacity['numerical_qualification_granted'],
         'unchanged original source, ordering, unit limits and global patch capacity')
    need(len(capacity['source_units'])==32 and sum(row['external_calls'] for row in capacity['source_units'])==32492 and
         all(row['bytes']<=1048576 and row['signatures']<=256 and row['functions']<=256 and
             row['instructions']<=8192 and row['blocks']<=2560 for row in capacity['source_units']),
         'every complete partition source and original unit budget')

def module(path,label):
    spec=importlib.util.spec_from_file_location(label,path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result

# The original Adagrad-only body join remains frozen in basis-build_admission.py.

def admit(build_root,production_root,output,config):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated complete ordinary production admission')
    build_root=Path(build_root).resolve();production_root=Path(production_root).resolve();output=Path(output).resolve()
    expected=config['production'];source=config['source'];native=config['native']
    need(production_root==PRODUCTION_ROOT and config['production_root']==str(PRODUCTION_ROOT) and
         config['basis_native']==str(BASIS_NATIVE) and config['actual_parent']==str(ACTUAL_PARENT),
         'exact original frozen current and parent producer locations')
    need(source==SOURCE and config['native_binding_pending'] is False and isinstance(native,dict) and
         native.get('bytes',0)>0 and len(native.get('sha256',''))==64,'complete actual common-image binding')
    need(expected['functions']==3708 and expected['units']==32 and expected['products']==103 and
         expected['source_files']==15,'entire declared combined production populations')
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
    J=module(Path(__file__).with_name('source_binding.py'),'adam_order_actual_source_binding')
    R=module(Path(__file__).with_name('complete_source_rebinding.py'),'adam_order_complete_source_rebinding')
    source_arguments=J.arguments(build_root,production_root,config,get)
    production_manifest_raw=get(production_root/'native-source-manifest.json',expected['source_manifest'])
    production_manifest=json.loads(production_manifest_raw)
    actual={str(p.relative_to(production_root)) for p in production_root.rglob('*') if p.is_file()}
    need(actual==set(production_manifest['files'])|{'native-source-manifest.json'} and
         len(actual)==expected['source_files'],'entire frozen production-source population')
    for name,want in production_manifest['files'].items():get(production_root/name,want)
    need(production_manifest['source']==source and production_manifest['production_parent']==PARENT and
         production_manifest['functions']==3708 and production_manifest['source_input_count']==5,'same complete production source ancestry')
    outer=obj(build_root/'report.json',expected['resource_report'])
    pair=obj(build_root/'build/report.json',expected['paired_report'])
    need(outer['status']=='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY' and outer['source']==source and
         outer['native']==native and outer['functions']==3708 and outer['units']==expected['units'] and
         outer['whole_3708_runtime_built'] and outer['all_inputs_unchanged'] and outer['all_original_resource_limits_preserved'] and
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
         pair['functions']==3708 and pair['units']==expected['units'] and pair['whole_3708_runtime_built'] and
         pair['complete_products_identical'] and pair['inputs_unchanged'] and pair['native_limits_unchanged'] and
         not pair['combined_public_APIs_qualified'],'all original complete paired-build predicates')
    ledger(pair['inputs'])
    parent_paths=[Path(path) for path,want in pair['inputs'].items() if want==PARENT]
    need(len(parent_paths)==1,'one complete original Saved3595 production ancestor')
    source_raw=get(build_root/'build/source/aggregate.hepta',source)
    proof_raw=get(build_root/'build/source/source-admission.json',expected['source_proof'])
    check_source_proof(json.loads(proof_raw),production_root,source_arguments,get)
    physical_proof_raw=get(build_root/'build/complete-source-admission.json',expected['physical_source_proof'])
    need([x['phase'] for x in pair['processes']]==['source','partition','native-first','native-second'],
         'all four original source, partition and cold build phases')
    for phase in pair['processes']:
        terminal(phase['terminal'],build_root/'build/processes'/phase['phase'],1200)
    partition=obj(build_root/'build/partition/partition.json');check_partition(partition)
    for path,want in partition['inputs'].items():need(pin(get(path))['sha256']==want,'complete actual partition input')
    partition_manifest=get(build_root/'build/partition/manifest.json')
    need(pin(partition_manifest)['sha256']==partition['manifest_sha256'],'complete partition manifest bytes')
    complete_manifest=json.loads(partition_manifest)
    need(complete_manifest['runtime']['path']=='runtime.hepta' and
         complete_manifest['runtime']['sha256']==source['sha256'] and len(complete_manifest['units'])==32,
         'exact frozen complete runtime and partition manifest')
    get(build_root/'build/partition'/complete_manifest['runtime']['path'],source)
    units={row['name']:row for row in complete_manifest['units']}
    need(len(units)==32 and set(units)=={row['name'] for row in partition['partition_capacity']['source_units']},
         'one declared actual path for every complete partition unit')
    for row in partition['partition_capacity']['source_units']:
        item=units[row['name']];path=Path(item['path'])
        need(item['sha256']==row['sha256'] and str(path)=='units/'+row['name']+'.hepta' and
             not path.is_absolute() and '..' not in path.parts,'exact manifested partition support/unit path')
        get(build_root/'build/partition'/path,{**row,'mode':0o644})
    products=[];processes=0
    for name in ('native-first','native-second'):
        directory=build_root/'build'/name
        b=obj(directory/'build.json',pair['builds'][name]['report'])
        need(b['status']=='PASS_NATIVE_BUILD_ONLY' and b['source_sha256']==source['sha256'] and
             b['native_sha256']==native['sha256'] and b['native_bytes']==native['bytes'] and b['functions']==3708 and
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
    common,source_admission=J.admit_source(build_root/'build/source',production_root,source_arguments,get)
    need(common==check_source_proof(json.loads(proof_raw),production_root,source_arguments,get),
         'whole new, parent and original3675 source proof chain')
    need(J.encoded(source_admission)==physical_proof_raw,'complete original actual physical source report bytes')
    inverse_stream=io.StringIO()
    with contextlib.redirect_stdout(inverse_stream):
        inverse_report=module(production_root/'verify_build.py','adam_order_all_original_build_inverses').main(
            J.verifier_argv(build_root/'build/source',source_arguments,config))
    inverse_text=inverse_stream.getvalue()
    need(json.loads(inverse_text)==inverse_report,'entire actual verifier result agrees with complete stdout')
    inverse_counts=J.check_verifier(inverse_report)
    ledger(inverse_report['inputs'])
    with (output/'complete-build-source-inverses.json').open('x') as stream:stream.write(inverse_text)
    get(output/'complete-build-source-inverses.json',pin(inverse_text.encode()))
    reproduced=output/'complete-production-source-reproduction'
    need(not reproduced.exists(),'fresh complete source reproduction output')
    composer=module(production_root/'source-package/compose.py','adam3695_complete_production_source_reproduction')
    get(ACTUAL_PARENT,dict(bytes=11877133,sha256='24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3'))
    previous_argv=sys.argv;captured=io.StringIO()
    try:
        sys.argv=[str(production_root/'source-package/compose.py')]
        for flag in J.SOURCE_FLAGS:
            sys.argv.extend((flag,str(reproduced if flag=='--output' else source_arguments[flag])))
        with contextlib.redirect_stdout(captured):result=composer.main()
        need(result in (None,0),'actual whole production composer success')
    finally:sys.argv=previous_argv
    rebuilt=get(reproduced/'aggregate.hepta',source);rebuilt_proof=get(reproduced/'source-admission.json')
    need(rebuilt==source_raw,'whole independently rerun production aggregate bytes match')
    check_source_proof(json.loads(rebuilt_proof),production_root,source_arguments,get)
    rebuilt_common,rebuilt_admission=J.admit_source(reproduced,production_root,source_arguments,get)
    need(rebuilt_common==common,'whole unchanged original3675 gate independently reproduced')
    rebuilt_physical_raw=J.encoded(rebuilt_admission)
    with (output/'reproduced-physical-source-admission.json').open('xb') as stream:stream.write(rebuilt_physical_raw)
    get(output/'reproduced-physical-source-admission.json',pin(rebuilt_physical_raw))
    rebinding=R.compare(proof_raw,rebuilt_proof,physical_proof_raw,rebuilt_physical_raw,
        str(build_root/'build/source'),str(reproduced),get)
    with (output/'complete-source-rebinding.json').open('xb') as stream:stream.write(J.encoded(rebinding))
    rebinding_pin=pin(get(output/'complete-source-rebinding.json'))
    stdout=captured.getvalue().encode()
    with (output/'production-source-reproduction.stdout').open('xb') as stream:stream.write(stdout)
    get(output/'production-source-reproduction.stdout',pin(stdout))
    for path,want in list(inputs.items()):get(path,want)
    report=dict(schema='heptatorch.adam3695.complete-production-admission.v1',
        status='PASS_COMPLETE_COMBINED_PRODUCTION_AND_ACTUAL_SOURCE_REPRODUCTION',source=source,native=native,
        production_manifest=pin(production_manifest_raw),paired_report=expected['paired_report'],
        resource_report=expected['resource_report'],source_proof=expected['source_proof'],
        production_source_files=expected['source_files'],functions=3708,units=expected['units'],
        paired_products=expected['products'],compiler_link_processes=processes,
        all_seventeen_complete_parent_source_inverses=True,all_original_source_controls_retained=True,
        complete_build_source_inverses=pin(inverse_text.encode()),complete_build_source_inverse_count=18,complete_build_source_inverse_counts=inverse_counts,
        complete_new_source_admission=source_admission,
        all12_component_inputs_reread=True,all353_original_source_inputs_reread=True,all364_original_native_package_inputs_reread=True,
        complete_original3675_source_gate_retained=True,original_pow_math_unchanged=True,
        original_two_F32_parameter_tail_orders_unchanged=True,original16_F32_matrix_and_observer_math_unchanged=True,
        complete_new_focused68_inputs_reread=True,exactly_eight_integration_bodies_changed=True,eight_F64_helpers_added=True,
        initial_hyperparameter_scope='exact dyadic F32 option carriers widened to F64; original powuf bias domain retained',
        full_precision_hyperparameters_qualified=False,nonexact_bias_domains_qualified=False,
        partition=pin((build_root/'build/partition/partition.json').read_bytes()),external_call_sites=32492,
        whole_production_composer_reexecuted=True,whole_aggregate_byte_equal=True,
        source_proof_raw_bytes_equal=(proof_raw==rebuilt_proof),complete_source_rebinding=rebinding_pin,
        actual_physical_source_proof=pin(physical_proof_raw),reproduced_source_proof=pin(rebuilt_proof),
        reproduced_physical_source_proof=pin(rebuilt_physical_raw),complete_rebinding_report=rebinding,
        original_native_limits_preserved=True,original_resource_limits_preserved=True,
        complete_product_bytes_and_modes_identical=True,all_complete_inputs_unchanged=True,
        inputs=inputs,native_executed_here=False,Torch_executed_here=False,compiler_or_linker_executed_here=False,
        numerical_qualification_granted=False)
    raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    path=output/'production-admission.json'
    with path.open('xb') as stream:stream.write(raw)
    return report,pin(raw)

