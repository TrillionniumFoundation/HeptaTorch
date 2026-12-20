"""Full current desktop paired/source physical admission for the unchanged480 suite."""
import json
from pathlib import Path
from types import SimpleNamespace

SCOPE = 'PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE'
PARENT_SOURCE = dict(bytes=12852747,sha256='e622bfcd33c68df0b267171cfff85cd134d3d3bd808f8c0880fd690184c46f69')
PARENT_PROJECTED = dict(bytes=11711768,sha256='c1419a962f49451cbe6ed3351fb139344ca159454fe7ec8b742c7969331b6424')
CURRENT_SOURCE = dict(bytes=12854820,sha256='64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5')
BEFORE = dict(bytes=5363,sha256='e79bdb0b2af1650398054be251200a6b7630669a08e566babbb7b60cc6d7f7df')
AFTER = dict(bytes=6396,sha256='2ab2e07568ae79346606c403cf19fdc574608ad8d1123092c0ddd40809d7ce79')
EXPECTED_NAMESPACE_CONTROLS = ['same_core_body','different_core_unit_and_body','duplicate_rng03','duplicate_owners']

def validate_layout(R, proof):
    need = R.need
    need(proof['original_partition_placement_preserved'] is False
         and proof['all_other_function_positions_order_and_bytes_preserved'] is True
         and proof['original31_function_relocation_count']==1
         and proof['moved_function']=='native_f32_glu_word'
         and proof['moved_function_body_unchanged'] is True
         and proof['original_math_and_new78_functions_unchanged'] is True,
         'one explicitly relocated unchanged definition and all other placement preserved')
    layout=proof['single_function_layout']
    need(R.pin(R.encode(layout))==dict(bytes=114319,sha256='797e41883dd99b33c9054185090db5613d145caf58808295eaccdeffff65faad'),
         'complete independently executed fixed31 layout plan')
    need(layout['source']==R.SOURCE and layout['projected']==R.PROJECTED
         and layout['before']==BEFORE and layout['after']==AFTER
         and layout['source_unit']=='scan3920v1_20' and layout['target_unit']=='scan3920v1_16'
         and layout['moved_function']=='native_f32_glu_word' and layout['insertion_index']==33
         and layout['moved_body']==dict(bytes=289,sha256='ff99217156f1926d96db9bd790c8ce14a3eab1caed7b11b7c0bc0671ad0ebf0b')
         and layout['all_other_function_positions_order_and_bytes_equal'] is True,
         'exact whole unchanged moved body and approved audit body')
    need(proof['external_calls']==layout['external_calls']==31897<=32768
         and proof['candidate_manifest']==dict(bytes=5578,sha256='bbe08b35bb66c1f6700bbe245d42a2201723bba48b48ef1d4bc4efddb8f90b30')
         and proof['changed_units']==['scan3920v1_16','scan3920v1_20']
         and proof['added_import_units']==['scan3920v1_20'],'exact actual two-unit import/relocation contract')
    rows=proof['original31_unit_inverses'];fixed=layout['whole31_unit_inverses']
    need(len(rows)==len(fixed)==31 and [r['name']for r in rows]==[r['name']for r in fixed],
         'all original31 units in the unchanged complete order')
    for row, original in zip(rows,fixed):
        changed=row['name']in('scan3920v1_16','scan3920v1_20')
        need(row['before']==original['original'] and row['after']==original['derived']
             and original['whole_forward_and_reverse_equal'] is True
             and row['whole_original_unit_inverse'] is True
             and row['function_order_unchanged'] is (not changed),'entire fixed unit inverse and only declared order changes')
        added=['native_f32_glu_word','scanad3845_view_state']if row['name']=='scan3920v1_20'else[]
        removed=['native_f32_glu_sigmoid_word']if row['name']=='scan3920v1_20'else[]
        need(row['added_actual_imports']==added and row['removed_actual_imports']==removed,
             'complete recomputed imports for every actual unit')
    checker=proof['checker_whole_inverse']
    need(checker['whole_original_inverse'] is True
         and checker['unchanged_admission_helpers']==['need','pin','encode','ident','read','save','module','closed','verify_patch','verify_builder'],
         'whole previous checker and every original physical/patch/builder helper')

def validate_reports(R, binding, pair, proof, parent, first, second, grandparent, greatgrandparent):
    need = R.need
    need(set(binding) == {'schema','scope','pins','counts','root','reference','reference_pin','desktop9e83_status','current_pair_root'},
         'closed successor binding')
    need(set(binding['counts'])=={'paired_inputs','source_inputs','parent_source_inputs','grandparent_source_inputs','greatgrandparent_source_inputs','external_calls'}
         and all(type(v)is int and v>=0 for v in binding['counts'].values()),'exact successor population fields')
    expected_pins={'image':R.IMAGE,'first_build':R.BUILD,'second_build':R.SECOND_BUILD,'paired':R.PAIR,
                   'source_proof':R.PROOF,'source':R.SOURCE,'projected':R.PROJECTED}
    need(set(binding['pins'])==set(expected_pins)|{'parent_source_proof','grandparent_source_proof','greatgrandparent_source_proof'}
         and all(binding['pins'][k]==v for k,v in expected_pins.items()),'all complete frozen successor pins')
    need(binding['schema']=='scan3924.tracked-leaf.primary-binding.v4' and binding['scope']==SCOPE
         and binding['desktop9e83_status']=='UNKNOWN','separate successor scope')
    need(R.SOURCE == CURRENT_SOURCE and proof['source']==R.SOURCE and proof['projected']==R.PROJECTED,
         'exact one-body successor source')
    need(pair['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'
         and pair['schema']=='heptatorch.scan3924.f64-audit-tail.paired-native.v1'
         and pair['native']==R.IMAGE and pair['source']==R.SOURCE and pair['projected_source']==R.PROJECTED,
         'complete actual successor paired identities')
    need(pair['original_limits']==R.LIMITS and pair['original_native_image_limit_bytes']==16777216
         and pair['original_phase_timeout_seconds']==1200,'all original14 limits and original phase budget')
    need(pair['products_count']==len(pair['products'])==66 and pair['tool_processes']==64
         and len(pair['inputs'])==binding['counts']['paired_inputs'],'complete successor paired population')
    need(pair['all_inputs_unchanged'] and pair['all_products_whole_bytes_and_modes_identical']
         and pair['unchanged_portable_builders'] and not pair['numerical_qualification_granted']
         and not pair['full_pytorch_rewrite_complete'],'unchanged paired scope')
    need([row['name'] for row in pair['phases']]==['complete-source','native-first','native-second'],
         'all successor phases with original namespace controls inside complete source')
    for phase in pair['phases']:
        p=phase['receipt']
        need(p['started'] and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF']
             and p['stderr_bytes']==0 and 0<=p['elapsed_seconds']<=1200
             and p['timeout_seconds']==1200,'complete original phase outcome')
        need(not p['forced_cleanup'] and not p['cleanup_errors']
             and not p['running_descendants_after_cleanup'] and not p['terminated_process_groups'],
             'natural phase terminal')
    need(pair['build_reports']==[dict(path='native-first/build.json',**R.BUILD),
                                 dict(path='native-second/build.json',**R.SECOND_BUILD)],
         'both complete actual build pins')
    names=[]
    for row in pair['products']:
        p=Path(row['path'])
        need(not p.is_absolute() and '..'not in p.parts and p.as_posix()==row['path'],
             'exact normalized paired product name')
        names.append(row['path'])
    need(len(set(names))==66 and {'heptatorch','link.request.bin','manifest.json'}<=set(names),
         'all unique original66 products')
    for build in (first,second):
        need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['units_planned']==len(build['units'])==31
             and len(build['processes'])==32 and build['link_exit']==0 and build['limits']==R.LIMITS,
             'both original31 native gates')
        need(build['all_inputs_unchanged'] and not build['objects_reused'] and not build['torch_executed']
             and not build['runtime_qualified'],'unchanged build scope')
        need(build['source_sha256']==R.PROJECTED['sha256'] and build['native_bytes']==R.IMAGE['bytes']
             and build['native_sha256']==R.IMAGE['sha256']
             and build['manifest_sha256']==pair['candidate_manifest']['sha256'],'complete source/image/manifest join')
        need(build['compiler_sha256']=='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
             and build['linker_sha256']=='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68',
             'exact original compiler and linker')
        for p in build['processes']:
            need(p['started'] and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF']
                 and p['stderr_bytes']==0 and 0<=p['elapsed_seconds']<=1200,'all64 complete original tool outcomes')
    need(pair['complete_source_gate']==R.PROOF and proof['status']=='PASS_COMPLETE_PARENT_AND_TRACKED_LEAF_SOURCE_ONLY'
         and proof['schema']=='heptatorch.scan3924.tracked-leaf-source.v4','complete actual v4 source proof identity')
    need(proof['source_lock']==pair['source_index']==dict(bytes=1312,sha256='1f378f6698ab08c1974760d82b8746cc4f7549949c9f17864333a949c93dd863')
         and proof['candidate_manifest']==pair['candidate_manifest']==dict(bytes=5559,sha256='14acbfccafd7ca7752bacf92062d81b03944f442875dd357778f306787644690'),
         'whole original v4 source package and candidate manifest')
    need(proof['unit_count']==31 and proof['external_calls']==binding['counts']['external_calls']==31898
         and proof['external_call_headroom']==870 and len(proof['inputs'])==binding['counts']['source_inputs']==95,
         'complete actual v4 source input and external-call census')
    need(proof['original_limits']==dict({k:v for k,v in R.LIMITS.items()if k!='image_bytes'},link_bytes=8388608),
         'all unchanged original v4 source limits')
    need(proof['complete_original_parent_gate_executed'] and proof['complete_source_and_projected_inverses']
         and proof['all_earlier_audit_checks_and_legacy_fallback_preserved']
         and proof['changed_functions']==['rankn_descriptor_valid']
         and proof['unchanged_full_functions']==3923 and proof['unchanged_projected_functions']==3719,
         'one strict tracked-leaf branch and all other entire bodies unchanged')
    need(proof['full_function_population']==3924 and proof['projected_function_population']==3720
         and proof['module_namespaced_function_counts']==dict(core=3720,rng03=18,owners=10)
         and proof['legal_private_module_overlaps']==['get4','getr','getw','put4','putw','read4']
         and proof['original_namespace_negative_controls']==EXPECTED_NAMESPACE_CONTROLS,
         'whole v4 populations and all four original namespace controls')
    need(proof['original_partition_placement_preserved'] and proof['all_other_function_positions_order_and_bytes_preserved']
         and proof['original_math_and_new78_functions_unchanged'] and proof['additional_function_relocations']==0
         and proof['changed_units']==['scan3920v1_04'] and proof['added_import_units']==[],
         'only unit04 changes with no import or placement change')
    rows=proof['original31_unit_inverses'];parents=parent['original31_unit_inverses']
    need(len(rows)==len(parents)==31 and [r['name']for r in rows]==[r['name']for r in parents],
         'entire v4-to-v3 unchanged31 unit order')
    for row,previous in zip(rows,parents):
        need(row['before']==previous['after'] and row['whole_original_unit_inverse']
             and row['original_function_order_and_placement_preserved'],'whole actual v4 per-unit inverse chain')
        need((row['before']!=row['after']) is (row['name']=='scan3920v1_04'),'only unit04 actual bytes changed')
    whole=proof['whole_source_checks']
    need(set(whole)=={'full3924','retained3720'},'both complete v4 HIA grammars and call graphs')
    for name,functions,calls in [('full3924',3924,43912),('retained3720',3720,41034)]:
        row=whole[name]
        need(row['functions']==functions and row['calls']==calls and row['highest_ssa_slot']==1504
             and row['complete_call_DAG'] and row['complete_original_parser_and_all_function_checks'],
             'every current HIA body, SSA and complete acyclic call graph')
    need(proof['paired_builder_whole_inverse']['whole_original_inverse']
         and proof['paired_builder_whole_inverse']['unchanged_original_phase_supervisor'],
         'whole v4 paired builder and unchanged original1200 supervisor')
    need(proof['parent_source']==parent['source']==dict(bytes=12854503,sha256='41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398')
         and proof['parent_source_gate']==binding['pins']['parent_source_proof']
         and proof['parent_manifest']==parent['candidate_manifest']
         and pair['parent_manifest_sha256']==parent['candidate_manifest']['sha256'],
         'complete actual v4-to-v3 source/report/manifest join')
    need(not proof['compiler_executed'] and not proof['native_executed'] and not proof['numerical_qualification']
         and not proof['Torch_executed'] and not proof['full_pytorch_rewrite_complete']
         and proof['audit']==dict(process_attempts=0,Torch_import_attempts=0),'actual v4 pure source boundary')
    previous=SimpleNamespace(**dict(vars(R),SOURCE=parent['source'],PROJECTED=parent['projected'],PROOF=binding['pins']['parent_source_proof']))
    inherited_binding=dict(binding,counts=dict(binding['counts'],source_inputs=binding['counts']['parent_source_inputs'],
        parent_source_inputs=binding['counts']['grandparent_source_inputs'],grandparent_source_inputs=binding['counts']['greatgrandparent_source_inputs']),
        pins=dict(binding['pins'],parent_source_proof=binding['pins']['grandparent_source_proof'],grandparent_source_proof=binding['pins']['greatgrandparent_source_proof']))
    # This is a source ancestry join, not a fabricated historical paired-build receipt.
    source_anchor=dict(complete_source_gate=proof['parent_source_gate'],source_index=parent['source_lock'],
        candidate_manifest=proof['parent_manifest'],parent_manifest_sha256=parent['parent_manifest']['sha256'])
    validate_v3_source_gate(previous,inherited_binding,source_anchor,parent,grandparent,greatgrandparent)

def validate_v3_source_gate(R,binding,pair,proof,parent,grandparent):
    need=R.need
    need(pair['complete_source_gate']==R.PROOF and proof['status']=='PASS_COMPLETE_PARENT_AND_RANK5_VIEW_AUDIT_SOURCE_ONLY',
         'complete actual v3 source proof identity')
    need(proof['source_lock']==pair['source_index']==dict(bytes=1174,sha256='7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39')
         and proof['candidate_manifest']==pair['candidate_manifest']==dict(bytes=5561,sha256='97fe19f86ff8e63661e2d8106ef2c390c6a069bffa246f372535e2be489fa47f'),
         'entire actual nine-file v3 source package and manifest')
    need(proof['unit_count']==31 and proof['external_calls']==binding['counts']['external_calls']==31898
         and proof['external_call_headroom']==870 and len(proof['inputs'])==binding['counts']['source_inputs']==98,
         'whole actual v3 source census and original32768 ceiling')
    need(proof['original_limits']==dict({k:v for k,v in R.LIMITS.items()if k!='image_bytes'},link_bytes=8388608),
         'all original v3 source limits')
    need(proof['complete_original_parent_gate_executed'] and proof['complete_source_and_projected_inverses']
         and proof['all_earlier_audit_checks_and_legacy_fallback_preserved']
         and proof['changed_functions']==['to_view_audit']
         and proof['unchanged_full_functions']==3923 and proof['unchanged_projected_functions']==3719,
         'only exact to_view_audit body changed over v2')
    need(proof['full_function_population']==3924 and proof['projected_function_population']==3720
         and proof['module_namespaced_function_counts']==dict(core=3720,rng03=18,owners=10)
         and proof['legal_private_module_overlaps']==['get4','getr','getw','put4','putw','read4']
         and proof['original_namespace_negative_controls']==EXPECTED_NAMESPACE_CONTROLS,
         'whole populations ownership and all4 actually rerun namespace controls')
    need(proof['original_partition_placement_preserved'] and proof['all_other_function_positions_order_and_bytes_preserved']
         and proof['original_math_and_new78_functions_unchanged'] and proof['additional_function_relocations']==0
         and proof['changed_units']==proof['added_import_units']==['scan3920v1_03'],
         'original placement unchanged and exactly one actual import unit')
    rows=proof['original31_unit_inverses'];parents=parent['original31_unit_inverses']
    need(len(rows)==len(parents)==31 and [r['name']for r in rows]==[r['name']for r in parents],
         'entire v3-to-v2 unchanged31 unit order')
    for row,previous in zip(rows,parents):
        need(row['before']==previous['after'] and row['whole_original_unit_inverse']
             and row['original_function_order_and_placement_preserved'],'whole actual per-unit inverse chain')
        need((row['before']!=row['after']) is (row['name']=='scan3920v1_03'),'only unit03 actual bytes changed')
    need(proof['paired_builder_whole_inverse']['whole_original_inverse']
         and proof['paired_builder_whole_inverse']['unchanged_original_phase_supervisor'],
         'whole v3 paired builder and original1200 supervisor')
    need(proof['parent_source']==parent['source']==dict(bytes=12853780,sha256='66b338e13b467b3e63d344766a882036166f8936adbb925a4eb8e60c926ff863')
         and proof['parent_source_gate']==binding['pins']['parent_source_proof']
         and proof['parent_manifest']==parent['candidate_manifest']
         and pair['parent_manifest_sha256']==parent['candidate_manifest']['sha256'],
         'complete actual current-to-v2 parent source/report/manifest join')
    need(not proof['compiler_executed'] and not proof['native_executed'] and not proof['numerical_qualification']
         and not proof['Torch_executed'] and not proof['full_pytorch_rewrite_complete']
         and proof['audit']==dict(process_attempts=0,Torch_import_attempts=0),'actual v3 pure source boundary')
    previous=SimpleNamespace(**dict(vars(R),SOURCE=parent['source'],PROJECTED=parent['projected']))
    validate_inherited_sources(previous,binding,parent,grandparent)

def validate_inherited_sources(R,binding,proof,parent):
    need=R.need
    need(proof['status']=='PASS_COMPLETE_PARENT_AND_SINGLE_AUDIT_TAIL_SOURCE_ONLY' and proof['source']==R.SOURCE and proof['projected']==R.PROJECTED,
         'complete reexecuted v2 source proof identity')
    need(proof['source_lock']==dict(bytes=1711,sha256='5e5d70a49db446fd579ec2180e98910bbeba78adc38d8442dc607bc7341e6c90') and proof['candidate_manifest']==dict(bytes=5578,sha256='bbe08b35bb66c1f6700bbe245d42a2201723bba48b48ef1d4bc4efddb8f90b30'),
         'entire reexecuted v2 source package and partition identity')
    need(proof['unit_count']==31 and proof['external_calls']==31897<=32768
         and len(proof['inputs'])==binding['counts']['parent_source_inputs']==90,'complete successor source census')
    need(proof['original_limits']==dict({k:v for k,v in R.LIMITS.items()if k!='image_bytes'},link_bytes=8388608),
         'all original source limits')
    need(proof['complete_original_parent_gate_executed'] and proof['complete_source_and_projected_inverses']
         and proof['all_earlier_audit_checks_and_legacy_fallback_preserved']
         and proof['changed_functions']==['f64_dtype_audit']
         and proof['unchanged_full_functions']==3923 and proof['unchanged_projected_functions']==3719,
         'one complete audit-body change and all other actual bodies unchanged')
    need(proof['full_function_population']==3924 and proof['projected_function_population']==3720
         and proof['module_namespaced_function_counts']==dict(core=3720,rng03=18,owners=10)
         and proof['legal_private_module_overlaps']==['get4','getr','getw','put4','putw','read4'],
         'whole original populations and namespace ownership')
    need(proof['original_namespace_negative_controls']==EXPECTED_NAMESPACE_CONTROLS,
         'all4 original namespace controls actually rerun')
    validate_layout(R, proof)
    need(proof['paired_builder_whole_inverse']['whole_original_inverse']
         and proof['paired_builder_whole_inverse']['unchanged_original_phase_supervisor'],
         'whole original paired builder and1200 supervisor')
    need(proof['parent_source']==PARENT_SOURCE and proof['parent_source_gate']==binding['pins']['grandparent_source_proof'],
         'complete actual reexecuted parent proof pin')
    need(parent['status']=='PASS_COMPLETE_ORIGINAL_SOURCE_GATES_SCAN3924_V2'
         and parent['source']==PARENT_SOURCE and parent['projected']==PARENT_PROJECTED
         and parent['unit_count']==31 and parent['external_calls']==31894<=32768
         and len(parent['inputs'])==binding['counts']['grandparent_source_inputs']==86,'whole original parent source census')
    need(parent['original_limits']==dict({k:v for k,v in R.LIMITS.items()if k!='image_bytes'},link_bytes=8388608)
         and parent['complete3845_parent_inverse'] and parent['complete_private_math_inverse']
         and parent['complete_body_inverses']==40 and parent['original32_partition_preserved']
         and parent['original800_selection_preserved'],'all complete inherited original source gates')
    need(parent['candidate_manifest']['sha256']=='89499f968c7d0d509df0757758f6fbbf17d25c06cf22fbde5e19d038f26b2fb5',
         'complete original carry manifest')
    for report in (parent,proof):
        need(not report['compiler_executed'] and not report['native_executed']
             and not report['numerical_qualification'],'complete source-only scope')
    need(proof['audit']==dict(process_attempts=0,Torch_import_attempts=0),'actual successor pure-source audit')

def recorded(R,path,want):
    raw=R.recorded_input(path,want)
    actual=R.INPUTS[str(Path(path).resolve())]
    if 'physical'in want:
        R.need(actual['identity']==want['physical'],'entire current source physical identity')
    return raw

def admit(namespace):
    R=SimpleNamespace(**namespace)
    here=Path(__file__).resolve().parent
    raw=R.read(here/'source-lock.json');lock=json.loads(raw)
    R.need(not any(p.is_symlink()for p in here.rglob('*')),'closed complete desktop controller symlinks')
    R.need({p.relative_to(here).as_posix()for p in here.rglob('*')if p.is_file()}
           =={r['path']for r in lock['files']}|{'source-lock.json'},'closed complete desktop controller members')
    for row in lock['files']:R.read(here/row['path'],row)
    gate=R.module('scan480_audit_tail_desktop_source_check',here/'source_check.py').check(here)
    R.need(gate['status']=='PASS_SOURCE_ONLY'and gate['scope']==SCOPE,'explicit full current desktop entry')
    binding=json.loads(R.read(here/'binding.json'))
    R.need(binding['root']==str(R.ROOT),'exact isolated desktop output root')
    reference=R.read(Path(binding['reference']),binding['reference_pin'])
    R.need(binding['reference_pin']==dict(bytes=10241724,sha256='a24c69bc9b314a47cc655850cad27720e889ae708cbcba270a1df08ee731aef2')
           and len(json.loads(reference)['rows'])==480,'complete unchanged480 fixed9b57 reference')
    current=Path(binding['current_pair_root'])
    R.need(current.is_absolute()and current==R.CURRENT_PAIR_ROOT,'exact current paired root')
    rows=(('paired.json',R.PAIR),('complete-source.json',R.PROOF),
          ('complete-source-parent-v3.json',binding['pins']['parent_source_proof']),
          ('native-first/build.json',R.BUILD),('native-second/build.json',R.SECOND_BUILD),
          ('complete-source-parent-v3-parent-v2.json',binding['pins']['grandparent_source_proof']),
          ('complete-source-parent-v3-parent-v2-parent.json',binding['pins']['greatgrandparent_source_proof']))
    raw_reports=[R.read(current/name,wanted)for name,wanted in rows]
    pair,proof,parent,first,second,grandparent,greatgrandparent=map(json.loads,raw_reports)
    validate_reports(R,binding,pair,proof,parent,first,second,grandparent,greatgrandparent)
    R.need(R.pin(raw_reports[2])==proof['parent_source_gate'] and R.pin(raw_reports[5])==parent['parent_source_gate'] and R.pin(raw_reports[6])==grandparent['parent_source_gate'],'whole actual three-level parent raw identities')
    for report in(pair,proof,parent,first,second,grandparent,greatgrandparent):
        for path,wanted in report['inputs'].items():
            R.need(Path(path).is_absolute(),'absolute complete recorded physical input')
            recorded(R,path,wanted)
    for side,build in(('native-first',first),('native-second',second)):
        directory=current/side
        for unit in build['units']:
            R.read(directory/(unit['name']+'.o'),dict(bytes=unit['object_bytes'],sha256=unit['object_sha256']))
        link=build['processes'][-1]
        R.need(link['name']=='link','original last linker receipt')
        R.read(directory/'link.request.bin',dict(bytes=link['input_bytes'],sha256=link['input_sha256']))
        image=R.read(directory/'heptatorch',R.IMAGE)
        R.need(image[:4]==b'\x7fELF'and image[4:6]==b'\x02\x01','actual complete ELF64 little-endian image')
    for row in pair['products']:
        relative=Path(row['path'])
        left=recorded(R,current/'native-first'/relative,row)
        right=recorded(R,current/'native-second'/relative,row)
        R.need(left==right,'all66 actual whole paired products and exact modes')
    R.need(R.os.uname().machine in('x86_64','amd64')and R.sys.byteorder=='little','actual native host architecture')
    original=R.OUTPUT/'original'
    (original/'reexecuted-parent-source.json').write_bytes(raw_reports[2])
    (original/'reexecuted-grandparent-source.json').write_bytes(raw_reports[5])
    (original/'reexecuted-greatgrandparent-source.json').write_bytes(raw_reports[6])
    (original/'controller-source-check.json').write_bytes(R.encode(gate))
    (R.OUTPUT/'reference-identity.json').write_bytes(R.encode(dict(path=binding['reference'],
        **binding['reference_pin'],reference_reexecuted=False)))
    (R.OUTPUT/'current-physical-admission.json').write_bytes(R.encode(dict(
        schema='scan3924.tracked-leaf.current-physical-admission.v4',status='PASS_CURRENT_COMPLETE_PHYSICAL_ADMISSION',
        scope=SCOPE,paired=R.PAIR,source_proof=R.PROOF,parent_source_proof=binding['pins']['parent_source_proof'],
        grandparent_source_proof=binding['pins']['grandparent_source_proof'],greatgrandparent_source_proof=binding['pins']['greatgrandparent_source_proof'],
        complete_seven_report_chain=True,all_original_v3_source_predicates_preserved=True,old_physical_qualification_transferred=False,
        first_build=R.BUILD,second_build=R.SECOND_BUILD,native=R.IMAGE,source=R.SOURCE,projected=R.PROJECTED,
        source_and_parent_inputs_fully_reread=True,all31_objects_each_side_read=True,
        complete66_products_each_side=True,all_recorded_modes_and_identities_checked=True,
        inputs=R.INPUTS,original_limits=R.LIMITS,deadline_seconds=1200,
        reference_reexecuted=False,Torch_executed=False,native_executed=False,numerical_qualification_granted=False,
        historical_desktop9e83_status='UNKNOWN',historical_desktop9e83_restarted=False)))
    return raw_reports[3],raw_reports[1],raw_reports[0]
