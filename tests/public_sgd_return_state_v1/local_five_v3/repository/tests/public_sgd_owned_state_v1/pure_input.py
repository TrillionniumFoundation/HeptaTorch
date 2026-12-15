"""Admit the complete independent21-case pure output and its original inputs."""
from pathlib import Path
from common import IMAGE, ROOT, need, pin
from record_io import census


def read(directory,expected_sha256,native_report,native_proof,inputs):
    directory=Path(directory).absolute()
    need(directory.resolve(strict=True)==directory and directory.is_dir()
         and not directory.is_relative_to(ROOT),'actual independent pure-output directory')
    report=inputs.json(directory/'report.json',expected_sha256)
    need(report['schema']=='heptatorch.successor2044.owned-sgd-pure-replay.v1'
         and report['status']=='PASS_COMPLETE_OWNED_SGD16_AND_ORIGINAL5_PURE_REPLAY'
         and report['changed_inputs']==[]and report['error']is None
         and report['native_executed']is False and report['Torch_executed']is False
         and report['Version_exceptions_allowed']==0 and report['native_sha256']==IMAGE
         and report['original_explicit_state_283_gap']=='OPEN_UNCHANGED'
         and report['long_schedule_numeric_status']=='PENDING_SEPARATE_ORIGINAL_TORCH_ISCLOSE'
         and report['default_migration']is False
         and report['complete_original_dynamic_case_reports_equal']is True
         and report['no_synthetic_original_process_rows']is True
         and report['all_original_eight_table_checks_retained']is True,
         'complete actual pure scope, no numerical claim substituted for the original Torch predicate')
    need(report['native_report_sha256']==native_proof['report']['sha256']
         and report['native_directory']==native_proof['native_directory']
         and report['source_contract_sha256']==native_report['source_contract_sha256']
         and report['original_native']==native_proof
         and report['independent_reference']==native_report['independent_reference']
         and report['counts']==native_report['counts'],'whole same original actual native/reference identities')
    need(set(report['groups'])==set(native_report['groups']),'both complete original groups')
    for group,rows in report['groups'].items():
        originals=native_report['groups'][group]
        need(len(rows)==len(originals),'no missing or additional original replay cases')
        for row,entry in zip(rows,originals):
            need(row['status']=='PASS_COMPLETE_ORIGINAL_REPLAY'
                 and row['index']==entry['index']and row['case']==entry['case']
                 and row['actual_original_pid']==entry['actual_pid']
                 and row['actual_original_report']==entry['report']
                 and row['frames']==entry['actual_frames']
                 and row['full_Owner_captures']==entry['full_Owner_captures']
                 and row['complete_case_report_equal']is True
                 and row['complete_original_transport_and_event_bytes_consumed']is True
                 and row['native_or_Torch_executed']is False,
                 'each whole actual native case and its exact frame/Owner replay')
    for path,row in report['inputs'].items():
        inputs.bind(Path(path),row)
        need(inputs.records[path]==row,'all original pure input identities remain the same physical files')
    manifest=inputs.json(directory/'records.json')
    need(manifest['schema']=='heptatorch.owned-sgd.complete-pure-records.v1'
         and manifest['status']==report['status']and manifest['self_excluded']=='records.json'
         and manifest['report']==pin(inputs.bind(directory/'report.json')),'original whole pure manifest')
    actual=census(directory,inputs,exclude=('records.json',))
    need(actual=={key:manifest[key]for key in('files','directories')},
         'exact whole pure-output population with full metadata and no ignored alias')
    return report,dict(directory=str(directory),report=manifest['report'],
        records=pin(inputs.bind(directory/'records.json')),counts=report['counts'],
        original_complete_native_records=report['original_native'],Version_exceptions_allowed=0,
        native_or_Torch_executed_by_reader=False)
