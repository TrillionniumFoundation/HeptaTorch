#!/usr/bin/env python3
"""Build the complete3708 F64 Adam parameter successor twice under all original gates."""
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
FIXTURE={"bytes":11914640,"sha256":"756947746ecafa7a5f07683e954d894c5a85fb4e498487f4e26807ae316f33bc"}
PRIOR={'bytes':11813908,'sha256':'a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5'}
ND_SOURCE={'bytes':11678901,'sha256':'a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b'}
PARENT={'bytes':11610531,'sha256':'44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15'}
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
    for name in ('parent','builder','compiler','linker','supervisor','basis-native','actual-parent','adam-package','mse-package','common-native','patch-package','actual-common','prior-native','f64-package','actual-current','output'):
        ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args()
    for name in vars(a):setattr(a,name,getattr(a,name).resolve())
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked builder')
    os.umask(0o022);a.output.mkdir(parents=True,exist_ok=False)
    result=dict(schema='heptatorch.combined-core3708-adam-f64.paired-production-build.v1',status='FAIL_RETAINED',
        fixture_only=False,whole_3708_runtime_built=False,combined_public_APIs_qualified=False,full_PyTorch_rewrite_complete=False)
    inputs={};phases=[]
    try:
        def admit(path,want=None):
            raw=read(path);actual=pin(raw)
            if want is not None:need(actual==want,'complete frozen input '+str(path))
            inputs[str(Path(path).resolve())]=actual;return raw
        manifest=json.loads(admit(HERE/'native-source-manifest.json'))
        for name,want in manifest['files'].items():admit(HERE/name,want)
        basis_spec=importlib.util.spec_from_file_location('common3700_basis_admission',HERE/'source_admission.py')
        basis_admission=importlib.util.module_from_spec(basis_spec);basis_spec.loader.exec_module(basis_admission)
        basis_admission.admit_basis(a.basis_native,admit,a.common_native,a.prior_native)
        admit(a.actual_parent,basis_admission.PARENT)
        admit(a.actual_common,basis_admission.ACTUAL_COMMON)
        admit(a.actual_current,basis_admission.ACTUAL_CURRENT)
        admit(a.parent,PARENT);admit(a.supervisor,SUPERVISOR)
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
        source=a.output/'source'
        phase('source',HERE/'source-package/compose.py',['--parent',a.parent,'--basis-package',a.basis_native,'--actual-parent',a.actual_parent,'--adam-package',a.adam_package,'--mse-package',a.mse_package,'--common-package',a.common_native,'--patch-package',a.patch_package,'--actual-common',a.actual_common,'--prior-native',a.prior_native,'--f64-package',a.f64_package,'--actual-current',a.actual_current,'--output',source])
        admit(source/'aggregate.hepta',FIXTURE)
        spec=importlib.util.spec_from_file_location('common3700_complete_source_admission',HERE/'source_admission.py')
        S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
        successor,source_admission=S.admit(source,HERE/'source-package',a.basis_native,a.common_native,a.adam_package,a.mse_package,a.patch_package,a.prior_native,a.f64_package,admit,saved_parent=a.parent,actual_parent=a.actual_parent,actual_common=a.actual_common,actual_current=a.actual_current)
        save(a.output/'complete-source-admission.json',source_admission)
        need(successor['status']=='PASS_COMPLETE_CORE3675_SOURCE_ONLY' and successor['source']==S.COMMON and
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
        part=builder/'tools/current_runtime/integrated_is_set_to1317_v1';units=a.output/'partition'
        phase('partition',a.basis_native/'source-package/basis-core3692/basis-core3675/basis-core3670/partition.py',['--runtime',source/'aggregate.hepta','--rng',part/'rng03.hepta',
            '--owners',part/'owners.hepta','--name','combined-core3708-adam-f64','--prefix','combinedcore3708adamf64rank','--output',units])
        partition=json.loads(read(units/'partition.json'));count=partition['units_planned']
        need(partition['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and partition['source_sha256']==FIXTURE['sha256'] and
             0<count<=64,'whole fixture partition')
        capacity=partition['partition_capacity']
        need(capacity['status']=='PASS_SOURCE_ONLY' and capacity['source']==FIXTURE and capacity['functions']==3708 and
             capacity['units']==count and capacity['global_patch_capacity']==32768 and capacity['external_call_sites']<=32768 and
             capacity['complete_original_partition_source_inverse'] and capacity['all_original_unit_limits_preserved'] and
             capacity['whole_aggregate_bytes_unchanged'] and capacity['all_complete_function_bodies_unchanged'] and
             capacity['original_topological_order_unchanged'] and capacity['unchanged_support_sources'] and
             capacity['partition_derivation']['complete_original_file_inverse'] and
             capacity['partition_derivation']['original_outer_source_manifest_body_ABI_DAG_and_unit_checks_preserved'] and
             capacity['partition_derivation']['all_original_limits_preserved'] and not capacity['numerical_qualification_granted'],
             'complete original partition inverse and unchanged source under original global patch capacity')
        partition_products=inventory(units);products=[];builds={}
        for name in ('native-first','native-second'):
            output=a.output/name
            phase(name,builder/'tools/current_runtime/linker_image16_v1/portable.py',['--manifest',units/'manifest.json',
                '--source-root',units,'--compiler',a.compiler,'--linker',a.linker,'--output',output])
            raw=read(output/'build.json');build=json.loads(raw);native=pin(read(output/'heptatorch'))
            need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==FIXTURE['sha256'] and
                 build['functions']==3708 and build['native_sha256']==native['sha256'] and not build['objects_reused'] and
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
        result.update(status='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY',source=FIXTURE,functions=3708,units=count,
            native=builds['native-first']['native'],builds=builds,complete_products_identical=True,
            native_limits_unchanged=True,inputs_unchanged=True,inputs=inputs,
            complete_source_admission=pin(read(a.output/'complete-source-admission.json')),
            whole_3708_runtime_built=True,HIA_native_executed=False)
    except BaseException:result['error']=traceback.format_exc()
    result['processes']=phases;save(a.output/'report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','source','native','cases','snapshots','exact_word_comparisons','error')}),flush=True)
    return int(result['status']!='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY')


if __name__=='__main__':raise SystemExit(main())
