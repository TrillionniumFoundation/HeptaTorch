"""Read every actual native record; do not grant new numerical qualification."""
from pathlib import Path

from common import IMAGE, ROOT, need, pin, plan
from record_io import census

NATIVE_STATUS='PASS_OWNED_SGD16_AND_LONG5_STRUCTURE_NUMERIC_CAPTURE_PENDING'


def read(directory,expected_report_sha256,inputs):
    directory=Path(directory).absolute()
    need(directory.resolve(strict=True)==directory and directory.is_dir()
         and not directory.is_relative_to(ROOT),'actual independent native record directory')
    report=inputs.json(directory/'report.json',expected_report_sha256)
    need(report['schema']=='heptatorch.successor2044.owned-sgd-native-capture.v1'
         and report['status']==NATIVE_STATUS and report['changed_inputs']==[]and report['error']is None
         and report['native_sha256']==IMAGE and report['Version_exceptions_allowed']==0
         and report['original_explicit_state_283_gap']=='OPEN_UNCHANGED'
         and report['long_schedule_numeric_status']=='PENDING_SEPARATE_ORIGINAL_TORCH_ISCLOSE'
         and report['default_migration']is False and report['full_original35_acceptance']is False
         and report['Torch_executed']is False and report['all_partial_outputs_preserved']is True
         and report['configured_per_child_address_limit']==64<<20
         and report['original_per_frame_deadline_seconds']==10,'original full native execution scope')
    spec=plan()
    expected={'original16':spec['independent_groups']['original_owned_sgd16']['selected_indices'],
              'schedule5':[1,2,3,4,5]}
    need(set(report['groups'])==set(expected),'two independent complete native groups')
    cases={}
    pids=[]
    for group,indices in expected.items():
        entries=report['groups'][group]
        need([r['index']for r in entries]==indices,'complete original group case order')
        cases[group]=[]
        for entry in entries:
            path=directory/group/('case-'+str(entry['index']).zfill(2))
            need(entry['path']==str(path),'exact original case namespace without path projection')
            row=inputs.json(path/'case-report.json',entry['report'])
            transport=inputs.json(path/'transport/transport.json')
            need(entry['report']==pin(inputs.bind(path/'case-report.json'))
                 and entry['status']==row['status']and entry['case']==row['case']
                 and entry['actual_pid']==transport['pid']and entry['native_sha256']==IMAGE
                 and transport['executable_sha256']==IMAGE and transport['exit_code']==0
                 and transport['responses_before_stdin_eof']is True,
                 'original complete case receipt and actual process transport identity')
            need(type(entry['actual_pid'])is int and entry['actual_pid']>0,
                 'actual original positive PID, not a synthetic process row')
            need(entry['actual_frames']==row['frames']==transport['frames']
                 and entry['full_Owner_captures']==row['full_owner_captures']
                 and entry['final_eight_table_reclamation']is True
                 and row['reclamation']['complete_eight_tables_reclaimed']is True,
                 'all original frames, complete Owner captures and eight-table reclamation')
            if group=='original16':
                need(row['original_index']==entry['index']and row['Version_exceptions_allowed']==0
                     and row['status']=='PASS_REAL_OWNED_SGD_ORIGINAL_RECIPE'
                     and row['original_recipe_and_comparison_body_unchanged']is True,
                     'original sixteen whole recipe/comparison bodies')
            else:
                recipe=spec['independent_groups']['original_schedule5']['schedules'][entry['index']-1]
                need(row['index']==entry['index']and row['case']==recipe['case']
                     and row['status']=='PASS_OWNED_SGD_STRUCTURE_VERSION_PENDING_OFFICIAL_NUMERIC'
                     and row['Version_exceptions_allowed']==0
                     and row['original_explicit_state_283_gap']=='OPEN_UNCHANGED'
                     and row['numeric_assertion']=='PENDING_SEPARATE_ORIGINAL_TORCH_ISCLOSE'
                     and [x['step']for x in row['steps']]==list(range(1,recipe['steps']+1))
                     and all(x['status']=='STRUCTURE_AND_VERSION_PASS_NUMERIC_CAPTURED'for x in row['steps']),
                     'all exact five schedules and all288 original real native steps')
            cases[group].append((path,row,entry))
            pids.append(entry['actual_pid'])
    # PIDs identify real independent children. Sequential PID reuse is an OS
    # possibility and is not rejected by an invented uniqueness requirement.
    counts=dict(original_owned_sgd_cases=16,original_long_schedules=5,
        original_long_steps=[len(row['steps'])for _,row,_ in cases['schedule5']],
        native_children=len(pids),frames=sum(row['frames']for group in cases.values()for _,row,_ in group),
        full_Owner_captures=sum(row['full_owner_captures']for group in cases.values()for _,row,_ in group))
    need(counts==report['counts']and counts['original_long_steps']==[64,64,64,64,32],
         'independently recomputed full original native denominators')
    for path,row in report['inputs'].items():
        inputs.bind(Path(path),row)
        need(inputs.records[path]==row,'every actual producer source/input identity retained')
    manifest=inputs.json(directory/'records.json')
    need(manifest['schema']=='heptatorch.owned-sgd.complete-native-records.v1'
         and manifest['status']==report['status']and manifest['self_excluded']=='records.json'
         and manifest['native_sha256']==IMAGE
         and manifest['report']==pin(inputs.bind(directory/'report.json')),'original complete physical manifest role')
    population=census(directory,inputs,exclude=('records.json',))
    need(population=={key:manifest[key]for key in ('files','directories')},
         'every original native file and directory, exact bytes and all metadata; no ignored aliases')
    return report,cases,dict(report=manifest['report'],records=pin(inputs.bind(directory/'records.json')),
        native_directory=str(directory),counts=counts,complete_files=len(population['files']),
        complete_directories=len(population['directories']),actual_child_pids=pids,
        numerical_long_schedule_status='PENDING_SEPARATE_ORIGINAL_TORCH_ISCLOSE',
        native_or_Torch_executed_by_reader=False)
