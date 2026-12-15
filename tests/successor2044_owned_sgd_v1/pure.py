#!/usr/bin/env python3
"""Reproduce all21 original owned-SGD executions from full frames and Owners.

No executable is started and no Torch module is imported. The actual reference
records, native streams and every full Owner are inputs to the original recipe
and metadata predicates. Long-schedule numeric tolerance is a separate stage.
"""
import argparse
import json
from pathlib import Path
import sys
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import IMAGE, ROOT, need, pin, plan, write
from admission import build, contract
from record_io import Inputs, census
from native_input import read as read_native
from reference_input import read as read_reference
from captured import framework, run_original
from schedule_native import run as run_schedule
from replay_record import ReplaySession, compare_capture


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native-directory',type=Path,required=True)
    parser.add_argument('--expected-native-report-sha256',required=True)
    parser.add_argument('--expected-contract-sha256',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2]==(3,12),'fixed isolated CPython3.12 pure reader')
    output=args.output.absolute()
    native_directory=args.native_directory.absolute()
    need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink()
         and not output.is_relative_to(ROOT)and not output.is_relative_to(native_directory),
         'new independent pure output, no mutation of original native records')
    output.mkdir()
    inputs=Inputs()
    report=dict(schema='heptatorch.successor2044.owned-sgd-pure-replay.v1',status='RUNNING',
        actual_original_argv=list(sys.orig_argv),original_argv=list(sys.argv),
        native_directory=str(native_directory),native_report_sha256=args.expected_native_report_sha256,
        source_contract_sha256=args.expected_contract_sha256,native_sha256=IMAGE,
        groups=dict(original16=[],schedule5=[]),native_executed=False,Torch_executed=False,
        original_explicit_state_283_gap='OPEN_UNCHANGED',Version_exceptions_allowed=0,
        long_schedule_numeric_status='PENDING_SEPARATE_ORIGINAL_TORCH_ISCLOSE',default_migration=False)
    failure=None
    try:
        table=contract(args.expected_contract_sha256,inputs)
        original,cases,physical=read_native(native_directory,args.expected_native_report_sha256,inputs)
        need(original['source_contract_sha256']==args.expected_contract_sha256,
             'the full same source contract governs producer and pure reader')
        directory=Path(original['build_directory'])
        admitted,bodies=build(directory,original['build_report_sha256'],inputs)
        need(admitted['native_sha256']==IMAGE and len(bodies)==2044,'exact actual37-object image and whole source')
        reference,schedules,reference_proof=read_reference(original['reference_directory'],
            original['independent_reference_report_sha256'],inputs)
        need(reference_proof==original['independent_reference'],'entire actual independent official proof')
        specification=plan()
        context=framework()
        for group in ('original16','schedule5'):
            for path,wanted,entry in cases[group]:
                replay=ReplaySession(path,inputs)
                if group=='original16':
                    row,record=run_original(context,None,path,entry['index'],
                        reference['rows'][entry['index']-1],replay_session=replay)
                else:
                    index=entry['index']-1
                    row,record=run_schedule(context,None,path,entry['index'],
                        specification['independent_groups']['original_schedule5']['schedules'][index],
                        schedules['rows'][index],replay_session=replay)
                result=compare_capture(record,replay,row)
                need(row==wanted and result['frames']==entry['actual_frames']
                     and result['full_Owner_captures']==entry['full_Owner_captures'],
                     'complete original case values, metadata, Versions, identities and capture counters')
                result.update(index=entry['index'],case=entry['case'],actual_original_pid=replay.pid,
                              actual_original_report=entry['report'],status='PASS_COMPLETE_ORIGINAL_REPLAY')
                report['groups'][group].append(result)
                print(json.dumps(dict(group=group,**result),sort_keys=True),flush=True)
        need([len(report['groups'][g])for g in ('original16','schedule5')]==[16,5],
             'all original sixteen and all five long trajectories replayed')
        totals=dict(native_children=21,
            frames=sum(x['frames']for rows in report['groups'].values()for x in rows),
            full_Owner_captures=sum(x['full_Owner_captures']for rows in report['groups'].values()for x in rows))
        need(all(totals[k]==original['counts'][k]for k in totals),
             'every actual original frame and every full Owner consumed once in original order')
        report.update(original_native=physical,independent_reference=reference_proof,
            counts=dict(original_owned_sgd_cases=16,original_long_schedules=5,
                        original_long_steps=[64,64,64,64,32],**totals),
            complete_original_dynamic_case_reports_equal=True,
            no_synthetic_original_process_rows=True,all_original_eight_table_checks_retained=True)
        need(read_native(native_directory,args.expected_native_report_sha256,inputs)[0]==original,
             'entire original native records remain unchanged after pure consumption')
        need(build(directory,original['build_report_sha256'],inputs)[0]==admitted,
             'all actual build fields and117 complete artifact identities unchanged')
        need(contract(args.expected_contract_sha256,inputs)==table and inputs.recheck()==[],
             'all complete source and original reference/native input bytes and metadata unchanged')
        report['status']='PASS_COMPLETE_OWNED_SGD16_AND_ORIGINAL5_PURE_REPLAY'
    except BaseException as error:
        failure=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        report.update(status='FAIL',error=failure)
        traceback.print_exc(file=sys.stderr)
    finally:
        report['changed_inputs']=inputs.recheck()
        if report['changed_inputs']:
            report['status']='FAIL'
        report['error']=failure
        report['inputs']=inputs.records
        write(output/'report.json',report)
        files=census(output,Inputs())
        write(output/'records.json',dict(schema='heptatorch.owned-sgd.complete-pure-records.v1',
            status=report['status'],report=pin((output/'report.json').read_bytes()),
            self_excluded='records.json',**files))
        print(json.dumps({k:report.get(k)for k in ('status','counts','error','long_schedule_numeric_status')},sort_keys=True))
    return 0 if report['status']=='PASS_COMPLETE_OWNED_SGD16_AND_ORIGINAL5_PURE_REPLAY' else 1


if __name__=='__main__':
    raise SystemExit(main())
