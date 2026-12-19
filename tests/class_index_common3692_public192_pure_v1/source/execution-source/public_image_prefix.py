"""Read the complete spatial and original NaN/Saved source evidence before both native builds."""
import importlib.util,json
from pathlib import Path
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
COMMON={"bytes":11825347,"sha256":"35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06"}
SOURCE={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"}
ND_PARENT={"bytes":11667462,"sha256":"1a4f15c7c51bbdafbb85e34513c2f68e99bf1b2f2cc927543079d4ec36f6f682"}
NAN_PARENT={"bytes":11610551,"sha256":"8f5728cdb9b1028a0e728cc9820d56316a74d99fe8a1e29e9fff99db900fe247"}
NATIVE={"bytes":13447168,"sha256":"57d0ac5576d3826a56d928a10256dffa767d20473d5e534531c4663c04532ac5"}
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
    if not v:raise ValueError(m)
def admit(build_output,bind):
    a=SimpleNamespace(build_output=Path(build_output));admit=bind
    resource_raw=admit(a.build_output/'report.json');resource=json.loads(resource_raw)
    pair_raw=admit(a.build_output/'build/report.json',resource['paired_report']);pair=json.loads(pair_raw)
    need(resource['status']=='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY' and resource['source']==SOURCE and
         resource['native']==NATIVE and resource['whole_3692_runtime_built'] and resource['all_original_resource_limits_preserved'] and
         resource['all_inputs_unchanged'],'exact complete production resource build')
    need(pair['status']=='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY' and pair['functions']==3692 and pair['units']==32 and
         pair['source']==SOURCE and pair['native']==NATIVE and pair['complete_products_identical'] and pair['inputs_unchanged'] and
         pair['native_limits_unchanged'],'whole paired production evidence')
    helper_path=HERE/'common_source_admission.py'
    helper_raw=admit(helper_path,{'bytes':17601,'sha256':'faced13bbb1703b249dbd391f46cde3c77721ef8fc5d342a7766aac902e62852'})
    spec=importlib.util.spec_from_file_location('ND192_complete_new_common_source',helper_path)
    helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    need(helper.SOURCE==SOURCE and helper.COMMON==COMMON,'complete new source helper identities')
    proof,source_admission=helper.admit(a.build_output/'build/source',a.build_output.parent/'package/source-package',admit)
    current_proof=json.loads(admit(a.build_output/'build/source/source-admission.json',helper.PROOF))
    need(source_admission['source']==SOURCE and source_admission['source_proof']==helper.PROOF and source_admission['all353_inputs_reread'] and source_admission['all17_whole_source_inverses'],'complete fresh3692 source and all original common gates')
    need(proof['status']=='PASS_COMPLETE_CORE3675_SOURCE_ONLY' and proof['source']==COMMON and proof['functions']==3675 and
         proof['whole_parent_byte_inverse'] and proof['all_inputs_unchanged'] and proof['unchanged_parent_functions']==3578 and
         len(proof['replaced_functions'])==17 and len(proof['added_functions'])==80 and
         len(proof['new_replaced_functions'])==3 and len(proof['new_added_functions'])==5 and proof['unchanged_previous_core_functions']==3667 and
         len(proof['all_ten_whole_source_inverses'])==10 and all(r['complete_byte_inverse'] for r in proof['all_ten_whole_source_inverses']) and
         all(proof[k] for k in ('complete_original_core_composer_executed','complete_corrected_ND_composer_executed',
             'original_five_core_controls_reexecuted','original_nineteen_ND_controls_reexecuted','all_sixteen_new_ND_controls_reexecuted',
             'whole_Adagrad_component_bodies_unchanged','whole_cumsum_component_bodies_unchanged','both_NaN_corrections_unchanged',
             'all_eighteen_ND_predecessor_functions_unchanged','all_eight_frozen_builders_unchanged')) and
         proof['highest_SSA_slot']<=2047 and proof['original_SSA_ceiling']==2047 and proof['original_max_block_arguments']==16 and
         len(proof['negative_controls'])==3 and all(r['status']=='REJECTED' for r in proof['negative_controls']) and
         proof['source_inputs_only'] and not proof['numerical_qualification_transferred'] and not proof['MSE_included'],
         'whole actual common source, original bounds and all ten complete inverses')
    donor=proof['complete_corrected_ND_source_proof']
    need(donor['candidate']=={'bytes':11678901,'sha256':'a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b'} and donor['functions']==3618 and
         donor['whole_parent_inverse'] and donor['all3618_original_SSA_checks'] and donor['complete_dense_source_envelope'] and
         donor['all18_original_ND_functions_unchanged'] and donor['spatial_input_ranks']==[3,4] and donor['class_axis']==1 and
         len(donor['complete_original_ND_negative_controls'])==19 and all(r['status']=='REJECTED' for r in donor['complete_original_ND_negative_controls']) and
         len(proof['complete_corrected_ND_negative_controls'])==16 and all(r['status']=='REJECTED' for r in proof['complete_corrected_ND_negative_controls']),
         'complete corrected donor and all19 original plus16 new controls')
    core=proof['complete_original_core_source_proof']
    need(core['status']=='PASS_COMPLETE_CORE3670_SOURCE_ONLY' and core['functions']==3670 and core['whole_parent_byte_inverse'] and
         len(core['component_proofs'])==6 and all(r['whole_source_reproduced'] and r['whole_parent_inverse'] for r in core['component_proofs']) and
         len(core['all_eight_whole_source_inverses'])==8 and all(r['complete_byte_inverse'] for r in core['all_eight_whole_source_inverses']) and
         len(core['complete_ND_predecessor_aliases'])==6 and len(core['both_NaN_corrections_preserved'])==2 and
         len(core['negative_controls'])==5 and all(r['status']=='REJECTED' for r in core['negative_controls']) and
         core['all_inputs_unchanged'] and core['complete_original_composer_inverse'] and not core['numerical_qualification_transferred'],
         'all current source stages, original aliases, NaN corrections and complete source inverses')
    maps=[]
    for name in ('native-first','native-second'):
        directory=a.build_output/'build'/name
        build_raw=admit(directory/'build.json',pair['builds'][name]['report']);build=json.loads(build_raw)
        admit(directory/'runtime.hepta',SOURCE);admit(directory/'heptatorch',NATIVE)
        need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==SOURCE['sha256'] and build['native_sha256']==NATIVE['sha256'] and
             build['functions']==3692 and build['units_planned']==32 and not build['objects_reused'] and build['all_inputs_unchanged'],
             'complete independently fresh native build')
        need(build['limits']['image_bytes']==16777216 and build['limits']['objects']==64 and build['limits']['instructions']==8192 and
             build['limits']['functions']==256 and build['limits']['stack_bytes']==8388608,'unchanged native source and image budgets')
        maps.append(json.loads(admit(a.build_output/'build'/(name+'-products.json'))))
    need(maps[0]==maps[1] and len(maps[0])==103 and maps[0]['heptatorch']['sha256']==NATIVE['sha256'],'all 103 paired product identities')
    for phase in pair['processes']:
        terminal=phase['terminal']
        need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and
             terminal['stderr_bytes']==0 and terminal['timeout_seconds']==1200 and not any(terminal.get(k) for k in BAD),
             'all unchanged build phase terminal predicates')
    return resource,pair,proof,maps,current_proof,source_admission
