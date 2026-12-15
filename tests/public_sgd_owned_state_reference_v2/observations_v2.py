"""Strict v2 reader for original24 and the complete five lifecycle schedules."""
from common import PLAN_SHA, need, plan
from lifecycle_fields import observation_contract, schedule_lifecycle


def check(original,long_schedules):
    expected=plan()
    original_plan=expected['independent_groups']['original_owned_sgd16']
    need(original['schema']=='heptatorch.pinned-torch-optimizer-object-observations.v1'
         and original['status']=='OBSERVED'and original['cases']==original['expected_cases']==24
         and original['probe_errors']==0 and original['native_executed']is False
         and original['native_values_compared']==0 and all(original['source_files_unchanged'].values()),
         'entire original24 observed without target execution')
    need(original['probe_sha256']=='f69340170dc2e55886bca73a8d37265ba2c95a8c793c7633c7e8a22234cfa386'
         and original['case_plan']==original_plan['original_all_case_names']
         and len(original['rows'])==24 and [r['case']for r in original['rows']]==original['case_plan']
         and all(r['status']=='OBSERVED'and 'observation'in r for r in original['rows']),
         'all original names, order, bodies and raw observations retained')
    selected=[original['rows'][i-1]for i in original_plan['selected_indices']]
    need([r['case']for r in selected]==original_plan['selected_names']and len(selected)==16,
         'exact selected original16 owned-SGD inputs')
    schedule_plan=expected['independent_groups']['original_schedule5']
    need(long_schedules['schema']=='heptatorch.owned-sgd.original-five-official-observations.v2'
         and long_schedules['status']=='OBSERVED'and long_schedules['plan_sha256']==PLAN_SHA
         and long_schedules['expected_cases']==long_schedules['cases']==5
         and long_schedules['expected_steps']==long_schedules['steps']==288
         and long_schedules['native_executed']is False and long_schedules['native_values_compared']==0
         and long_schedules['source_recheck_errors']==[]and long_schedules['error']is None,
         'all five independent actual original schedules without native input')
    need(long_schedules['lifecycle_observation_contract']==observation_contract(),
         'one exact explicit lifecycle-v2 format; no unversioned field extension')
    need(len(long_schedules['rows'])==5,'complete schedule output population')
    lifecycle_rows=[]
    for i,(wanted,observed)in enumerate(zip(schedule_plan['schedules'],long_schedules['rows']),1):
        need(observed['index']==i and observed['recipe']==wanted and observed['case']==wanted['case']
             and observed['status']=='OBSERVED'and len(observed['steps'])==wanted['steps'],
             'complete exact original schedule identity')
        for step,row in enumerate(observed['steps'],1):
            need(row['step']==step and row['status']=='OBSERVED'
                 and set(row)=={'step','gradient_input','status','after_zero_grad','loss','growth_inputs','after_backward','after_step',
                     'state_lifecycle_before_reset','state_lifecycle_after_reset'},
                 'each original step retains generator input, zero, loss, backward and owned state')
            need([g['recipe']for g in row['growth_inputs']]==[g for g in wanted['growth']if g['step']==step],
                 'both original independent capacity-growth source values')
        lifecycle_rows.append(schedule_lifecycle(observed,wanted))
    need(sum(row['captures']for row in lifecycle_rows)==591,
         'all576 step captures and15 initial/destruction captures')
    return dict(reference_original_cases=24,selected_owned_SGD_cases=16,
        original_long_schedules=5,scheduled_steps=288,
        independent_groups=['original_owned_sgd16','original_schedule5'],
        old_explicit_state_Version_gap='OPEN_UNCHANGED',native_executed_by_reader=False,
        lifecycle_schema='heptatorch.public-sgd.lifecycle-observation-format.v2',
        lifecycle_step_records=576,lifecycle_capture_count=591,lifecycle_rows=lifecycle_rows,
        observed_Version_identity_and_exceptions_normalized=False,Torch_executed_by_reader=False)
