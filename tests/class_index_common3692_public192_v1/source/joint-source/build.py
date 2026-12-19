#!/usr/bin/env python3
"""Build the complete weighted-loss and F64 RMSprop production source twice."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback

HERE=Path(__file__).resolve().parent
FIXTURE={"bytes":11678901,"sha256":"a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b"}
ND_PARENT={"bytes":11667462,"sha256":"1a4f15c7c51bbdafbb85e34513c2f68e99bf1b2f2cc927543079d4ec36f6f682"}
NAN_PARENT={'bytes':11610551,'sha256':'8f5728cdb9b1028a0e728cc9820d56316a74d99fe8a1e29e9fff99db900fe247'}
ORIGINAL_SAVED_SOURCE={'bytes':11610531,'sha256':'44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15'}
PARENT={'bytes':11554242,'sha256':'a34325a1a11606729e5eb0dbccd3133a1ac95635ea99d8b5daaac30912995b9e'}
SUPERVISOR={'bytes':9586,'sha256':'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'}
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')


def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink==1,'ordinary input '+str(path))
    raw=path.read_bytes();after=path.lstat()
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in
        ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input '+str(path))
    return raw
def save(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')
def inventory(root):
    products={}
    for path in sorted(root.rglob('*')):
        need(not path.is_symlink(),'ordinary native product')
        if path.is_dir():continue
        raw=read(path)
        if path.name!='build.json':products[path.relative_to(root).as_posix()]={**pin(raw),'mode':stat.S_IMODE(path.stat().st_mode)}
    return products


def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('parent','joint3471','weighted3483','previous3595','builder','compiler','linker','supervisor','output'):
        ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args()
    for name in vars(a):setattr(a,name,getattr(a,name).resolve())
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked builder')
    os.umask(0o022);a.output.mkdir(parents=True,exist_ok=False)
    result=dict(schema='heptatorch.class-index-spatial3618.paired-production-build.v2',status='FAIL_RETAINED',
        fixture_only=False,whole_3618_runtime_built=False,public_RMSprop_API_qualified=False,full_PyTorch_rewrite_complete=False)
    inputs={};phases=[]
    try:
        def admit(path,want=None):
            raw=read(path);actual=pin(raw)
            if want is not None:need(actual==want,'complete frozen input '+str(path))
            inputs[str(Path(path).resolve())]=actual;return raw
        manifest=json.loads(admit(HERE/'native-source-manifest.json'))
        for name,want in manifest['files'].items():admit(HERE/name,want)
        admit(a.parent,PARENT);admit(a.supervisor,SUPERVISOR)
        admit(a.joint3471,manifest['composition_parents']['joint3471'])
        admit(a.weighted3483,manifest['composition_parents']['weighted3483'])
        admit(a.previous3595,manifest['previous_combined_source'])
        lock=json.loads(admit(HERE/'native-builder-lock.json'))
        for name in ('compiler','linker'):admit(getattr(a,name),lock['tool_pins'][name])
        need(manifest['source']==FIXTURE and manifest['production_parent']==PARENT,'complete production source identities')
        builder=a.output/'builder'
        for relative,want in lock['builder_pins'].items():
            raw=admit(a.builder/relative,want);target=builder/relative;target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as stream:stream.write(raw)
            target.chmod(0o644);admit(target,want)
        spec=importlib.util.spec_from_file_location('rmsprop_original_process',a.supervisor)
        P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
        def phase(name,script,args):
            logs=a.output/'processes'/name;logs.mkdir(parents=True,exist_ok=False)
            argv=[sys.executable,'-I','-S','-B',str(script),*map(str,args)]
            save(logs/'request.json',dict(argv=argv,cwd=str(a.output),timeout_seconds=1200))
            terminal=P.execute(argv,logs,1200,cwd=a.output,mirror_stderr=True)
            save(logs/'terminal.json',terminal);phases.append(dict(phase=name,terminal=terminal))
            for stream in ('stdout','stderr'):
                need(pin(read(logs/('runner.'+stream)))==dict(bytes=terminal[stream+'_bytes'],sha256=terminal[stream+'_sha256']),
                     'complete original phase stream')
            need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and
                 terminal['stderr_bytes']==0 and not any(terminal.get(k) for k in BAD),'whole original phase terminal '+name)
            print(json.dumps(dict(phase=name,status='PASS',seconds=terminal['elapsed_seconds'])),flush=True)
        source=a.output/'parent-source'
        phase('parent-source',HERE/'basis-nd3613/basis-nan3595/compose.py',['--joint3471',a.joint3471,'--weighted3483',a.weighted3483,'--rmsprop3583',a.parent,'--previous3595',a.previous3595,'--output',source])
        admit(source/'aggregate.hepta',NAN_PARENT)
        proof=json.loads(admit(source/'source-admission.json'))
        need(proof['source']==NAN_PARENT and proof['functions']==3595 and proof['all_inputs_unchanged'] and
             proof['status']=='PASS_COMPLETE_WEIGHTED_NAN_SOURCE_CORRECTION_ONLY' and
             proof['whole_original_parent_source_reexecuted'] and
             proof['source_inputs']==manifest['nan_parent_source_producer_files'] and
             proof['proof']['parent']==ORIGINAL_SAVED_SOURCE and proof['proof']['whole_parent_byte_inverse'] and
             proof['proof']['changed_functions']==['classweight3471_backward','native_softmax_backward_add_f32'] and
             proof['proof']['unchanged_functions']==3593 and proof['proof']['new_functions']==0 and
             proof['proof']['complete_function_inverses']==manifest['complete_math_function_inverses'] and
             proof['proof']['all_original_SSA_checks'] and proof['proof']['original_call_ABI_and_DAG'] and
             proof['proof']['complete_dense_envelope'] and proof['proof']['whole_callers_unchanged'] and
             proof['proof']['all_global_arithmetic_and_saved_apis_unchanged'] and
             proof['proof']['original_SSA_ceiling']==2047 and proof['proof']['original_max_block_arguments']==16 and
             len(proof['rejection_controls'])==13 and all(c['status']=='REJECTED' for c in proof['rejection_controls']) and
             not proof['inherited_numerical_qualification'] and not proof['numerically_qualified'] and
             not proof['original_fourteen_field_qualification'] and not proof['process_memory_accessed'],
             'entire current mathematical source and complete source-only inverse')
        proof=proof['parent_source_admission']
        need(proof['source_inputs']==manifest['original_composer_files'] and
             len(proof['rejection_controls'])==4 and all(c['status']=='REJECTED' for c in proof['rejection_controls']),
             'whole reproduced original composer source and four original controls')
        need(proof['source']==ORIGINAL_SAVED_SOURCE and proof['functions']==3595 and proof['all_inputs_unchanged'] and
             proof['status']=='PASS_COMPLETE_WEIGHTED_AND_RMSPROP_SOURCE_COMPOSITION' and
             proof['proof']['parents']==manifest['composition_parents'] and
             set(proof['proof']['complete_parent_byte_inverses'])=={'joint3471','weighted3483','rmsprop3583'} and
             all(proof['proof']['complete_parent_byte_inverses'].values()) and
             proof['proof']['unchanged_shared_functions']==3464 and
             proof['proof']['complete_RMSprop_3583_implementation_preserved'] and
             proof['proof']['complete_weighted_3483_implementation_preserved'] and
             proof['proof']['all_original_SSA_checks'] and proof['proof']['original_call_ABI_and_DAG'] and
             proof['proof']['complete_dense_envelope'] and
             proof['proof']['saved_geometry_correction']['whole_previous3595_byte_inverse'] and
             proof['proof']['saved_geometry_correction']['previous_source']==manifest['previous_combined_source'] and
             proof['proof']['saved_geometry_correction']['changed_functions']==['classweight3471_nll','classweight3471_saved_weight'] and
             proof['proof']['saved_geometry_correction']['unchanged_previous_functions']==3593 and
             proof['proof']['saved_geometry_correction']['all_generic_saved_and_owner_implementations_unchanged'] and
             len(proof['proof']['weighted']['added'])==12 and len(proof['proof']['rmsprop']['added'])==112,
             'complete combined source with every parent byte inverse and original static gate')
        nan_proof=json.loads(read(source/'source-admission.json'))
        need(pin(read(source/'source-admission.json'))==manifest['nan_parent_source_proof'] and
             read(source/'source-admission.json')==read(HERE/'basis-nd3613/parent3595-source-admission.json'),
             'complete actually reproduced NaN parent source proof matches frozen original')
        parent_source=source;source=a.output/'original-spatial-source'
        phase('source',HERE/'basis-nd3613/compose.py',['--parent',parent_source/'aggregate.hepta','--output',source])
        admit(source/'aggregate.hepta',ND_PARENT)
        spatial=json.loads(admit(source/'source-admission.json'))
        domain=spatial['proof']
        need(spatial['status']=='PASS_COMPLETE_CLASS_INDEX_SPATIAL_SOURCE_ONLY' and
             spatial['source']==ND_PARENT and spatial['functions']==3613 and spatial['all_inputs_unchanged'] and
             spatial['source_inputs']==manifest['original_spatial_source_producer_files'] and
             domain['parent']==NAN_PARENT and domain['whole_parent_inverse'] and
             domain['complete_original_parent_source_proof']==nan_proof and
             domain['parent_source_proof']==manifest['nan_parent_source_proof'] and
             domain['functions']==3613 and domain['parent_functions']==3595 and
             domain['all3613_original_SSA_checks'] and domain['complete_dense_source_envelope'] and
             domain['original_SSA_ceiling']==2047 and domain['original_max_block_arguments']==16 and
             domain['unchanged_original_functions']==3589 and
             domain['spatial_input_ranks']==[3,4] and domain['class_axis']==1 and
             domain['class_weight_optional'] and domain['logits_dtype']=='F32' and domain['target_dtype']=='I64' and
             len(domain['complete_original_aliases'])==6 and all(x['complete_original_inverse'] for x in domain['complete_original_aliases']) and
             len(spatial['negative_controls'])==19 and all(x['status']=='REJECTED' for x in spatial['negative_controls']) and
             domain['composer_inverse']['complete_inverse'] and
             not spatial['native_compilation_executed'] and not spatial['fixed_torch_reference_executed'] and
             not spatial['numerical_qualification_transferred'] and not spatial['numerically_qualified'] and
             not spatial['process_memory_accessed'],
             'whole new spatial source, all original source gates and complete parent bytes')
        original_spatial_source=source
        source=a.output/'source'
        phase('logmath-source',HERE/'compose.py',['--parent',original_spatial_source/'aggregate.hepta','--output',source])
        admit(source/'aggregate.hepta',FIXTURE)
        corrected=json.loads(admit(source/'source-admission.json'));math=corrected['proof']
        need(corrected['status']=='PASS_COMPLETE_SPATIAL_LOGSOFTMAX_SOURCE_CORRECTION_ONLY' and
             corrected['source']==FIXTURE and corrected['functions']==3618 and corrected['all_inputs_unchanged'] and
             corrected['source_inputs']==manifest['source_producer_files'] and
             math['parent']==ND_PARENT and math['whole_parent_inverse'] and
             math['parent_source_proof']==manifest['original_spatial_source_proof'] and
             math['complete_original_parent_source_proof']==json.loads(read(HERE/'parent3613-source-admission.json')) and
             math['complete_original_ND_producer_replay']==spatial['proof'] and
             math['complete_original_ND_negative_controls']==spatial['negative_controls'] and
             math['functions']==3618 and math['parent_functions']==3613 and math['unchanged_original_functions']==3610 and
             set(math['added'])==set(manifest['new_math_functions']) and
             list(math['replacements'])==sorted(manifest['changed_math_functions']) and
             math['all18_original_ND_functions_unchanged'] and math['all3618_original_SSA_checks'] and
             math['complete_dense_source_envelope'] and math['original_SSA_ceiling']==2047 and
             math['original_max_block_arguments']==16 and math['composer_inverse']['complete_inverse'] and
             math['spatial_input_ranks']==[3,4] and math['class_axis']==1 and math['dtype']=='F32' and
             math['nonlast_maximum_initial_bits']=='ff800000' and math['maximum_ignores_unordered_inputs'] and
             math['sum_class_order_unchanged'] and math['full_eight_spatial_exp_lanes_and_scalar_tail'] and
             math['vector_logarithm_including_tail'] and math['backward_fused_subtraction'] and
             not math['original192_reference_changed'] and not math['original192_comparison_policy_changed'] and
             not math['numerical_qualification_transferred'] and not math['process_memory_accessed'] and
             len(corrected['negative_controls'])==16 and all(x['status']=='REJECTED' for x in corrected['negative_controls']) and
             not corrected['native_compilation_executed'] and not corrected['fixed_torch_reference_executed'] and
             not corrected['numerical_qualification_transferred'] and not corrected['numerically_qualified'] and
             not corrected['process_memory_accessed'],
             'complete new spatial arithmetic, all original N-D controls and unchanged public comparison')
        frozen_spatial=json.loads(read(HERE/'parent3613-source-admission.json'))
        observed_spatial=dict(spatial);frozen_spatial=dict(frozen_spatial)
        need(frozen_spatial.pop('parent_input')['sha256']==observed_spatial.pop('parent_input')['sha256']==NAN_PARENT['sha256'] and
             frozen_spatial==observed_spatial,'whole independently rerun original source proof; only explicit input path relocation')
        part=builder/'tools/current_runtime/integrated_is_set_to1317_v1';units=a.output/'partition'
        phase('partition',part/'partition_portable.py',['--runtime',source/'aggregate.hepta','--rng',part/'rng03.hepta',
            '--owners',part/'owners.hepta','--name','class-index-nd3618','--prefix','class_index_nd3618','--output',units])
        partition=json.loads(read(units/'partition.json'));count=partition['units_planned']
        need(partition['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and partition['source_sha256']==FIXTURE['sha256'] and
             0<count<=64,'whole fixture partition')
        partition_products=inventory(units);products=[];builds={}
        for name in ('native-first','native-second'):
            output=a.output/name
            phase(name,builder/'tools/current_runtime/linker_image16_v1/portable.py',['--manifest',units/'manifest.json',
                '--source-root',units,'--compiler',a.compiler,'--linker',a.linker,'--output',output])
            raw=read(output/'build.json');build=json.loads(raw);native=pin(read(output/'heptatorch'))
            need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==FIXTURE['sha256'] and
                 build['functions']==3618 and build['native_sha256']==native['sha256'] and not build['objects_reused'] and
                 build['all_inputs_unchanged'] and build['units_planned']==count and len(build['processes'])==count+1,
                 'fresh full fixture build')
            need(build['limits']['image_bytes']==16777216 and build['limits']['objects']==64 and
                 build['limits']['instructions']==8192 and build['limits']['functions']==256 and
                 build['limits']['stack_bytes']==8388608,'unchanged original native limits')
            need(build['compiler_sha256']==lock['tool_pins']['compiler']['sha256'] and
                 build['linker_sha256']==lock['tool_pins']['linker']['sha256'] and
                 build['linker_image16_derivation']['complete_original_source_inverse'],
                 'original tools and complete original builder source inverse')
            actual=inventory(output);required={'heptatorch','runtime.hepta','manifest.json','link.request.bin','link.stderr',
                'toolchain/stack-module-compiler','toolchain/stack-linker-session'}
            for unit in build['units']:required.update(unit['name']+suffix for suffix in ('.hepta','.o','.stderr'))
            need(set(actual)==required,'complete native product population')
            products.append(actual);save(a.output/(name+'-products.json'),actual)
            builds[name]=dict(native=native,report=pin(raw),products=len(actual))
        need(products[0]==products[1],'all paired fixture native products and modes identical')
        # Public finite-value observation runs separately against this exact paired image.
        for name,expected in zip(('native-first','native-second'),products):
            need(inventory(a.output/name)==expected and pin(read(a.output/name/'build.json'))==builds[name]['report'],
                 'complete paired native reread')
        need(inventory(units)==partition_products,'complete partition product reread')
        for path,want in inputs.items():need(pin(read(path))==want,'all complete fixture inputs unchanged')
        result.update(status='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY',source=FIXTURE,functions=3618,units=count,
            native=builds['native-first']['native'],builds=builds,complete_products_identical=True,
            native_limits_unchanged=True,inputs_unchanged=True,inputs=inputs,
            whole_3618_runtime_built=True,HIA_native_executed=False)
    except BaseException:result['error']=traceback.format_exc()
    result['processes']=phases;save(a.output/'report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','source','native','cases','snapshots','exact_word_comparisons','error')}),flush=True)
    return int(result['status']!='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY')


if __name__=='__main__':raise SystemExit(main())
