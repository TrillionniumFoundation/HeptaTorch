#!/usr/bin/env python3
"""Run real owned-SGD16 and all five original schedules on one exact image.

The long-schedule numeric words are captured for the separate unchanged Torch
isclose predicate. Structure, actual Version and all Owner checks run here.
"""
import argparse
import json
from pathlib import Path
import sys
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import HERE, IMAGE, ROOT, need, pin, plan, write
from admission import build, contract
from record_io import Inputs, census
from reference_input import read as read_reference
from captured import framework, run_original
from schedule_native import run as run_schedule


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build',type=Path,required=True)
    parser.add_argument('--expected-build-sha256',required=True)
    parser.add_argument('--expected-contract-sha256',required=True)
    parser.add_argument('--reference-output',type=Path,required=True)
    parser.add_argument('--expected-reference-report-sha256',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2]==(3,12),'fixed isolated CPython3.12 native controller')
    directory=args.build.absolute()
    need(directory.resolve(strict=True)==directory and directory.name=='native','actual fresh37 build namespace')
    binary=directory/'heptatorch'
    output=args.output.absolute()
    need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink()
         and not output.is_relative_to(ROOT),'independent absent actual result namespace')
    output.mkdir()
    inputs=Inputs()
    report=dict(schema='heptatorch.successor2044.owned-sgd-native-capture.v1',status='RUNNING',
        build_directory=str(directory),reference_directory=str(args.reference_output.absolute()),
        actual_original_argv=list(sys.orig_argv),original_argv=list(sys.argv),
        source_contract_sha256=args.expected_contract_sha256,build_report_sha256=args.expected_build_sha256,
        independent_reference_report_sha256=args.expected_reference_report_sha256,
        native_sha256=IMAGE,groups=dict(original16=[],schedule5=[]),
        original_explicit_state_283_gap='OPEN_UNCHANGED',Version_exceptions_allowed=0,
        long_schedule_numeric_status='PENDING_SEPARATE_ORIGINAL_TORCH_ISCLOSE',
        default_migration=False,full_original35_acceptance=False,Torch_executed=False,
        configured_per_child_address_limit=64<<20,original_per_frame_deadline_seconds=10,
        all_partial_outputs_preserved=True)
    failure=None
    try:
        table=contract(args.expected_contract_sha256,inputs)
        original_build,bodies=build(directory,args.expected_build_sha256,inputs)
        admitted_image=pin(inputs.bind(binary,IMAGE))
        need(admitted_image['bytes']==7864320,'actual complete061d successor image')
        report['complete_build']=dict(source_sha256=original_build['source_sha256'],
            native_sha256=original_build['native_sha256'],functions=len(bodies),units=len(original_build['units']),
            all_actual_build_inputs_and117_artifacts_admitted=True)
        original,schedules,reference_proof=read_reference(args.reference_output,
            args.expected_reference_report_sha256,inputs)
        report['independent_reference']=reference_proof
        specification=plan()
        context=framework()
        for group in ('original16','schedule5'):
            (output/group).mkdir()
        tasks=[]
        for index in specification['independent_groups']['original_owned_sgd16']['selected_indices']:
            tasks.append(('original16',index,original['rows'][index-1],None))
        recipes=specification['independent_groups']['original_schedule5']['schedules']
        for index,(recipe,observed)in enumerate(zip(recipes,schedules['rows']),1):
            tasks.append(('schedule5',index,observed,recipe))
        for group,index,observed,recipe in tasks:
            case_directory=output/group/('case-'+str(index).zfill(2))
            try:
                if group=='original16':
                    row,record=run_original(context,binary,case_directory,index,observed)
                else:
                    row,record=run_schedule(context,binary,case_directory,index,recipe,observed)
                need(record.session.binary_sha256==IMAGE and record.session.poll()==0,
                     'same actual image completed this child with original zero-exit/EOF checks')
                need(row==inputs.json(case_directory/'case-report.json'),
                     'complete actual per-case report equals physical original')
                entry=dict(index=index,path=str(case_directory),case=observed['case'],status=row['status'],
                    report=pin(inputs.bind(case_directory/'case-report.json')),
                    actual_pid=record.session.pid,native_sha256=record.session.binary_sha256,
                    actual_frames=row['frames'],full_Owner_captures=row['full_owner_captures'],
                    final_eight_table_reclamation=row['reclamation']['complete_eight_tables_reclaimed'])
            except BaseException as error:
                entry=dict(index=index,path=str(case_directory),case=observed['case'],status='FAIL',
                    error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
                path=case_directory/'case-report.json'
                if path.exists():
                    entry['partial_case_report']=pin(inputs.bind(path))
                traceback.print_exc(file=sys.stderr)
            report['groups'][group].append(entry)
            print(json.dumps(dict(group=group,**entry),sort_keys=True),flush=True)
            need(pin(inputs.bind(binary,IMAGE))==admitted_image,'complete current image unchanged between cases')
        native16=report['groups']['original16'];long5=report['groups']['schedule5']
        need(len(native16)==16 and [r['index']for r in native16]==
             specification['independent_groups']['original_owned_sgd16']['selected_indices']
             and all(r['status']=='PASS_REAL_OWNED_SGD_ORIGINAL_RECIPE'for r in native16),
             'all sixteen original owned-SGD recipes, original exact predicates and whole lifetimes')
        need(len(long5)==5 and [r['index']for r in long5]==[1,2,3,4,5]
             and all(r['status']=='PASS_OWNED_SGD_STRUCTURE_VERSION_PENDING_OFFICIAL_NUMERIC'for r in long5),
             'five complete native owned-state trajectories without a Version exception')
        step_counts=[len(inputs.json(Path(r['path'])/'case-report.json')['steps'])for r in long5]
        need(step_counts==[64,64,64,64,32]and sum(step_counts)==288,'all288 original actual native steps')
        report['counts']=dict(original_owned_sgd_cases=16,original_long_schedules=5,original_long_steps=step_counts,
            native_children=21,frames=sum(r['actual_frames']for r in native16+long5),
            full_Owner_captures=sum(r['full_Owner_captures']for r in native16+long5))
        need(build(directory,args.expected_build_sha256,inputs)[0]==original_build,
             'all original actual build fields, tools, sources and117 artifacts unchanged')
        need(contract(args.expected_contract_sha256,inputs)==table,'all complete native sources unchanged')
        need(inputs.recheck()==[],'all actual source, image and independent official inputs unchanged')
        report['status']='PASS_OWNED_SGD16_AND_LONG5_STRUCTURE_NUMERIC_CAPTURE_PENDING'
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
        whole=census(output,Inputs())
        write(output/'records.json',dict(schema='heptatorch.owned-sgd.complete-native-records.v1',
            status=report['status'],report=pin((output/'report.json').read_bytes()),
            **whole,self_excluded='records.json',native_sha256=IMAGE))
        print(json.dumps({k:report.get(k)for k in ('status','counts','error','long_schedule_numeric_status')},sort_keys=True))
    return 0 if report['status']=='PASS_OWNED_SGD16_AND_LONG5_STRUCTURE_NUMERIC_CAPTURE_PENDING' else 1


if __name__=='__main__':
    raise SystemExit(main())
