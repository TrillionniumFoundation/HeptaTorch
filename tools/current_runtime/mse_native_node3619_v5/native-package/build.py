#!/usr/bin/env python3
"""Build the complete 3619-function public MSE-loss production source twice."""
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
FIXTURE={'bytes':11677464,'sha256':'5b59a4533856cb19be23f712406b87d8c45028aec45e3ae0cf0962bd15ca36ae'}
PARENT={'bytes':11625678,'sha256':'7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00'}
SOURCE_PROOF={'bytes':117308,'sha256':'bedb43be59e786c76ba7f8979ab4a5a29167a27b4695e790b2ffc1fc92e4b87b'}
PREVIOUS_FIXTURE={'bytes':11677336,'sha256':'6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34'}
PREVIOUS_SOURCE_PROOF={'bytes':82538,'sha256':'b79ba11480e0fd3f44acd122fd07f093e027632325e5a33bccb3b549120427aa'}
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
    for name in ('parent','builder','compiler','linker','supervisor','output'):
        ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args()
    for name in vars(a):setattr(a,name,getattr(a,name).resolve())
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked builder')
    os.umask(0o022);a.output.mkdir(parents=True,exist_ok=False)
    result=dict(schema='heptatorch.mse-loss3619.paired-production-build.v1',status='FAIL_RETAINED',
        fixture_only=False,whole_3619_runtime_built=False,public_MSE_API_qualified=False,full_PyTorch_rewrite_complete=False)
    inputs={};phases=[]
    try:
        def admit(path,want=None):
            raw=read(path);actual=pin(raw)
            if want is not None:need(actual==want,'complete frozen input '+str(path))
            inputs[str(Path(path).resolve())]=actual;return raw
        manifest=json.loads(admit(HERE/'native-source-manifest.json'))
        for name,want in manifest['files'].items():admit(HERE/name,want)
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
        phase('source',HERE/'source-package/compose.py',['--parent',a.parent,'--output',source])
        admit(source/'aggregate.hepta',FIXTURE)
        proof=json.loads(admit(source/'source-admission.json',SOURCE_PROOF))
        expected_rank_fields={"schema": "heptatorch.mse-native-node3619.source.v5", "status": "PASS_COMPLETE_MSE_DIRECT_RANK_SOURCE_ONLY", "source": {"bytes": 11677464, "sha256": "5b59a4533856cb19be23f712406b87d8c45028aec45e3ae0cf0962bd15ca36ae"}, "parent": {"bytes": 11625678, "sha256": "7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00"}, "previous_source": {"bytes": 11677336, "sha256": "6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"}, "functions": 3619, "changed_functions": ["gradient_direct"], "added_functions": [], "unchanged_previous_functions": 3618, "complete_original_v4_composer_executed": True, "whole_previous_v4_source_inverse": True, "whole_gradient_direct_body_inverse": True, "v4_source_proof_identity": {"bytes": 82538, "sha256": "b79ba11480e0fd3f44acd122fd07f093e027632325e5a33bccb3b549120427aa"}, "all_original_source_controls_reexecuted": True, "original_source_control_count": 18, "original_source_control_groups": [{"all_rejected": True, "count": 3, "name": "v4"}, {"all_rejected": True, "count": 3, "name": "original3608"}, {"all_rejected": True, "count": 3, "name": "core3617"}, {"all_rejected": True, "count": 4, "name": "capacity"}, {"all_rejected": True, "count": 5, "name": "contribution_hooks3619"}], "rank_guard": {"added_instructions": 3, "branch_predicate": "mh42", "comparison": "parent_rank == count_rank", "conjunction": "numel_equal AND rank_equal", "derived_body": {"bytes": 2920, "sha256": "f2c94049d2191f7b0c1aef947ca0df77cc6473d328ee09420fd1197ca65771cf"}, "function": "gradient_direct", "old_nonoverlap_and_ND_fallback_unchanged": True, "parent_rank_read": "getw(count_s,mh28)", "previous_body": {"bytes": 2792, "sha256": "45ee76cbaa6a9a7f08d5cdc07f7b5ec9efee205010f1d183624897aa5420fe12"}}, "original_SSA_ceiling": 2047, "original_max_block_arguments": 16, "public_opcode": 60121, "graph_tags": [63280, 63281, 63282], "explicit_edge_slots": [0, 1], "same_parent_edges_preserved": True, "actual_reduced_scalar_data_capacity": True, "original_public_wire_and_numeric_rules_unchanged": True, "all_inputs_unchanged": True, "numerical_qualification_transferred": False, "native_compilation_executed": False, "fixed_torch_reference_executed": False, "numerical_tests_executed": False, "public_MSE_API_qualified": False, "old14_field_Owner_qualification_complete": False, "full_PyTorch_rewrite_complete": False, "original_six_difference_history_retained": True}
        need(all(proof.get(name)==wanted for name,wanted in expected_rank_fields.items()),
             'complete new rank source, full body inverse, old bounds and qualification scope')
        expected_ancestors=[{"complete_byte_inverse": True, "functions": 3619, "name": "previous_v4", "removed_functions": [], "restored_functions": ["gradient_direct"], "source": {"bytes": 11677336, "sha256": "6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"}}, {"complete_byte_inverse": True, "functions": 3619, "name": "contribution_hooks3619", "removed_functions": [], "restored_functions": ["gradient_direct", "mse3608_backward"], "source": {"bytes": 11677305, "sha256": "e2941f12d913f46fab22b872a1e0ff2c26e9d29a7cbe48828bfe820869f38195"}}, {"complete_byte_inverse": True, "functions": 3617, "name": "core3617", "removed_functions": ["mse3608_previous_gradient_direct", "mse3608_previous_incoming_describe"], "restored_functions": ["gradient_direct", "incoming_describe", "mse3608_backward"], "source": {"bytes": 11670633, "sha256": "e16b76e77da0d0c11f6b7452325da704a50c995fb5dc5b2805420beab651b707"}}, {"complete_byte_inverse": True, "functions": 3608, "name": "original3608", "removed_functions": ["mse3608_selected", "mse3608_shape_count", "mse3608_gradient_word", "mse3608_bindex", "mse3608_raw_binary", "mse3608_backward", "mse3608_previous_partial_apply_node", "mse3608_capacity_descriptor", "mse3608_scalar_capacity", "mse3608_previous_gradient_direct", "mse3608_previous_incoming_describe"], "restored_functions": ["gradient_direct", "record_body", "incoming_describe", "partial_apply_node", "mse3602_tensor"], "source": {"bytes": 11638206, "sha256": "99cef7bcb2abdc3a9c8d8886041512035ac727a8b478fedf516ed1d265ecfc8b"}}, {"complete_byte_inverse": True, "functions": 3602, "name": "l1_3602", "removed_functions": ["mse3602_binary", "mse3602_emit", "mse3602_scalar_binary", "mse3602_tensor", "mse3602_command", "mse3602_previous_command", "mse3608_selected", "mse3608_shape_count", "mse3608_gradient_word", "mse3608_bindex", "mse3608_raw_binary", "mse3608_backward", "mse3608_previous_partial_apply_node", "mse3608_capacity_descriptor", "mse3608_scalar_capacity", "mse3608_previous_gradient_direct", "mse3608_previous_incoming_describe"], "restored_functions": ["command", "gradient_direct", "record_body", "incoming_describe", "partial_apply_node"], "source": {"bytes": 11625678, "sha256": "7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00"}}]
        need(proof['all_five_whole_source_inverses']==expected_ancestors,
             'all five complete previous-source byte inverses and exact ancestor identities')
        need(len(proof['negative_controls'])==4 and
             [row['name'] for row in proof['negative_controls']]==
             ['removed_parent_rank_predicate','rank_branch_bypassed','parent_rank_read_wrong_ABI','duplicate_gradient_direct'] and
             all(row['status']=='REJECTED' for row in proof['negative_controls']),
             'all four new rank controls actually rejected')
        expected_source_files={name[len('source-package/'):]:wanted for name,wanted in manifest['files'].items()
                               if name.startswith('source-package/')}
        need(len(expected_source_files)==133 and proof['inputs']==expected_source_files,
             'every complete current133 source file equals the source proof')
        need(proof['complete_rank_edit_inverse']==json.loads(admit(HERE/'source-package/rank-direct-inverse.json')),
             'entire actual rank edit record equals the frozen source record')
        original_proof=json.loads(admit(source/'previous-v4/source-admission.json',PREVIOUS_SOURCE_PROOF))
        need(original_proof==proof['complete_v4_source_proof'] and
             proof['v4_source_proof_identity']==PREVIOUS_SOURCE_PROOF,
             'entire previous82538-byte MSEv4 source proof retained unchanged')
        need(proof['dense_envelope']['functions']==3619 and
             proof['dense_envelope']['blocks']==original_proof['dense_envelope']['blocks'] and
             proof['dense_envelope']['instructions']==original_proof['dense_envelope']['instructions']+3 and
             proof['highest_SSA_slot']==original_proof['highest_SSA_slot']<=2047 and
             proof['complete_call_ABI_and_DAG']==original_proof['complete_call_ABI_and_DAG'],
             'whole original parser, SSA and call ABI with exactly three new rank instructions')
        proof=proof['complete_v4_source_proof']
        need(proof['status']=='PASS_COMPLETE_MSE_DEDICATED_GRAPH_SOURCE_ONLY' and proof['source']==PREVIOUS_FIXTURE and
             proof['parent']==PARENT and proof['functions']==3619 and proof['whole_source_chain_byte_inverses'] and
             proof['same_parent_edges_preserved'] and proof['explicit_edge_slots']==[0,1] and
             proof['actual_reduced_scalar_data_capacity'] and proof['original_public_wire_and_numeric_rules_unchanged'] and
             proof['all_inputs_unchanged'] and proof['original_SSA_ceiling']==2047 and
             proof['original_max_block_arguments']==16 and proof['public_opcode']==60121 and
             proof['reductions']==dict(none=0,mean=1,sum=2) and len(proof['negative_controls'])==3 and
             all(p['status']=='REJECTED' for p in proof['negative_controls']) and
             len(proof['source_chain']['original3608']['negative_controls'])==3 and
             len(proof['source_chain']['core3617']['negative_controls'])==3 and
             len(proof['source_chain']['core3617']['capacity_source_proof']['negative_controls'])==4 and
             len(proof['source_chain']['contribution_hooks3619']['negative_controls'])==5 and
             not proof['numerical_qualification_transferred'],
             'complete dedicated MSE graph, incoming contracts, explicit edges and all inherited source gates')
        part=builder/'tools/current_runtime/integrated_is_set_to1317_v1';units=a.output/'partition'
        phase('partition',part/'partition_portable.py',['--runtime',source/'aggregate.hepta','--rng',part/'rng03.hepta',
            '--owners',part/'owners.hepta','--name','mse-loss-public3619','--prefix','mseloss3619','--output',units])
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
                 build['functions']==3619 and build['native_sha256']==native['sha256'] and not build['objects_reused'] and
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
        result.update(status='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY',source=FIXTURE,functions=3619,units=count,
            native=builds['native-first']['native'],builds=builds,complete_products_identical=True,
            native_limits_unchanged=True,inputs_unchanged=True,inputs=inputs,
            whole_3619_runtime_built=True,HIA_native_executed=False)
    except BaseException:result['error']=traceback.format_exc()
    result['processes']=phases;save(a.output/'report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','source','native','cases','snapshots','exact_word_comparisons','error')}),flush=True)
    return int(result['status']!='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY')


if __name__=='__main__':raise SystemExit(main())
