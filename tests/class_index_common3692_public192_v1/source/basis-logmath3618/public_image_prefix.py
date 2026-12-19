"""Read the complete spatial and original NaN/Saved source evidence before both native builds."""
import json
from pathlib import Path
from types import SimpleNamespace
SOURCE={"bytes":11678901,"sha256":"a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b"}
ND_PARENT={"bytes":11667462,"sha256":"1a4f15c7c51bbdafbb85e34513c2f68e99bf1b2f2cc927543079d4ec36f6f682"}
NAN_PARENT={"bytes":11610551,"sha256":"8f5728cdb9b1028a0e728cc9820d56316a74d99fe8a1e29e9fff99db900fe247"}
NATIVE={"bytes":13185024,"sha256":"dd3b5130f6110de48b2f0954cb5279f07b3a52bbf8c157f849c8e854f9384002"}
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
    if not v:raise ValueError(m)
def admit(build_output,bind):
    a=SimpleNamespace(build_output=Path(build_output));admit=bind
    resource_raw=admit(a.build_output/'report.json');resource=json.loads(resource_raw)
    pair_raw=admit(a.build_output/'build/report.json',resource['paired_report']);pair=json.loads(pair_raw)
    need(resource['status']=='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY' and resource['source']==SOURCE and
         resource['native']==NATIVE and resource['whole_3618_runtime_built'] and resource['all_original_resource_limits_preserved'] and
         resource['all_inputs_unchanged'],'exact complete production resource build')
    need(pair['status']=='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY' and pair['functions']==3618 and pair['units']==31 and
         pair['source']==SOURCE and pair['native']==NATIVE and pair['complete_products_identical'] and pair['inputs_unchanged'] and
         pair['native_limits_unchanged'],'whole paired production evidence')
    proof=json.loads(admit(a.build_output/'build/source/source-admission.json'))
    current_proof=proof
    need(proof['status']=='PASS_COMPLETE_SPATIAL_LOGSOFTMAX_SOURCE_CORRECTION_ONLY' and
         proof['source']==SOURCE and proof['functions']==3618 and proof['all_inputs_unchanged'] and
         proof['proof']['whole_parent_inverse'] and proof['proof']['all3618_original_SSA_checks'] and
         proof['proof']['complete_dense_source_envelope'] and proof['proof']['parent']==ND_PARENT and
         proof['proof']['unchanged_original_functions']==3610 and len(proof['proof']['added'])==5 and
         set(proof['proof']['replacements'])=={'softmax_group','softmax_forward_group','back_softmax_group'} and
         proof['proof']['all18_original_ND_functions_unchanged'] and
         len(proof['negative_controls'])==16 and all(c['status']=='REJECTED' for c in proof['negative_controls']) and
         len(proof['proof']['complete_original_ND_negative_controls'])==19 and
         all(c['status']=='REJECTED' for c in proof['proof']['complete_original_ND_negative_controls']) and
         proof['proof']['spatial_input_ranks']==[3,4] and proof['proof']['class_axis']==1 and
         not proof['numerically_qualified'] and not proof['numerical_qualification_transferred'],
         'whole corrected arithmetic source and every original control')
    proof=json.loads(admit(a.build_output/'build/original-spatial-source/source-admission.json'))
    need(proof['proof']==current_proof['proof']['complete_original_ND_producer_replay'] and
         proof['negative_controls']==current_proof['proof']['complete_original_ND_negative_controls'],
         'actual complete original N-D producer and proof identity')
    need(proof['source']==ND_PARENT and proof['functions']==3613 and proof['all_inputs_unchanged'] and
         proof['status']=='PASS_COMPLETE_CLASS_INDEX_SPATIAL_SOURCE_ONLY' and proof['proof']['whole_parent_inverse'] and
         proof['proof']['all3613_original_SSA_checks'] and proof['proof']['complete_dense_source_envelope'] and
         proof['proof']['unchanged_original_functions']==3589 and len(proof['proof']['added'])==18 and
         len(proof['proof']['complete_original_aliases'])==6 and proof['proof']['spatial_input_ranks']==[3,4] and
         proof['proof']['class_axis']==1 and proof['proof']['class_weight_optional'] is True and
         len(proof['negative_controls'])==19 and all(c['status']=='REJECTED' for c in proof['negative_controls']) and
         not proof['numerically_qualified'] and not proof['numerical_qualification_transferred'],
         'whole spatial source inverse and all nineteen source controls')
    proof=proof['proof']['complete_original_parent_source_proof']
    need(proof['source']==NAN_PARENT and proof['functions']==3595 and proof['all_inputs_unchanged'] and
         proof['status']=='PASS_COMPLETE_WEIGHTED_NAN_SOURCE_CORRECTION_ONLY' and
         proof['proof']['whole_parent_byte_inverse'] and proof['proof']['changed_functions']==['classweight3471_backward','native_softmax_backward_add_f32'] and
         proof['proof']['unchanged_functions']==3593 and proof['proof']['new_functions']==0 and
         proof['proof']['all_original_SSA_checks'] and proof['proof']['original_call_ABI_and_DAG'] and
         proof['proof']['complete_dense_envelope'] and proof['proof']['all_global_arithmetic_and_saved_apis_unchanged'] and
         proof['whole_original_parent_source_reexecuted'] and len(proof['rejection_controls'])==13 and
         all(c['status']=='REJECTED' for c in proof['rejection_controls']) and not proof['numerically_qualified'],
         'entire new source correction and original thirteen source controls')
    proof=proof['parent_source_admission']
    need(proof['source']=={'bytes':11610531,'sha256':'44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15'} and proof['functions']==3595 and proof['all_inputs_unchanged'] and
         proof['proof']['complete_parent_byte_inverses']==dict(joint3471=True,weighted3483=True,rmsprop3583=True) and
         proof['proof']['complete_weighted_3483_implementation_preserved'] and
         proof['proof']['complete_RMSprop_3583_implementation_preserved'] and
         proof['proof']['unchanged_shared_functions']==3464 and proof['proof']['all_original_SSA_checks'] and
         proof['proof']['original_call_ABI_and_DAG'],'exact whole combined production source proof')
    maps=[]
    for name in ('native-first','native-second'):
        directory=a.build_output/'build'/name
        build_raw=admit(directory/'build.json',pair['builds'][name]['report']);build=json.loads(build_raw)
        admit(directory/'runtime.hepta',SOURCE);admit(directory/'heptatorch',NATIVE)
        need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==SOURCE['sha256'] and build['native_sha256']==NATIVE['sha256'] and
             build['functions']==3618 and build['units_planned']==31 and not build['objects_reused'] and build['all_inputs_unchanged'],
             'complete independently fresh native build')
        need(build['limits']['image_bytes']==16777216 and build['limits']['objects']==64 and build['limits']['instructions']==8192 and
             build['limits']['functions']==256 and build['limits']['stack_bytes']==8388608,'unchanged native source and image budgets')
        maps.append(json.loads(admit(a.build_output/'build'/(name+'-products.json'))))
    need(maps[0]==maps[1] and len(maps[0])==100 and maps[0]['heptatorch']['sha256']==NATIVE['sha256'],'all 100 paired product identities')
    for phase in pair['processes']:
        terminal=phase['terminal']
        need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and
             terminal['stderr_bytes']==0 and terminal['timeout_seconds']==1200 and not any(terminal.get(k) for k in BAD),
             'all unchanged build phase terminal predicates')
    return resource,pair,current_proof,maps
