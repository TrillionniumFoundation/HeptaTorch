#!/usr/bin/env python3
"""Run one complete original math gate and its complete independent raw replay."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
TESTS=ROOT/'source/tests'
BUILD=ROOT/'paired-v1/report.json'
PACKAGE=ROOT/'source/tools/current_runtime/unified_sqrt_l9_build_v1'
REPOSITORY=Path('/data/heptatorch-26f138-f64trans2448-relu776-v1/repository')
OBSERVER=Path('/data/heptatorch-26f138-f64math2448-wide-v2/source/tests/f64_transcendental_wide_v1')
AD_REFERENCE_SOURCE=Path('/data/heptatorch-26f138-f64ad597-reference-v3/source/tests/f64_unary_autograd_qualification_v1')
AD_REFERENCE=Path('/data/heptatorch-26f138-f64ad597-reference-v3/actual-v1')
SQRT_REFERENCE=Path('/data/heptatorch-26f138-f64-sqrt-public2475-audit-v1/actual-reference-v1')
NOAD_REPOSITORY=Path('/data/heptatorch-26f138-rankn-math-combined2504-gates-v1/repository')
PROCESS_SHA='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(value):return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
def save(path,raw):
    with path.open('xb') as stream:stream.write(raw)
def compact(report):
    keys=['status','cases','admitted_cases','operations','counts','frames','owner_reads','checks','summary',
          'failures','numerical_failures','structural_failures','numerical_qualified','parity_qualified',
          'complete_files_read','complete_owner_archives','complete_owner_observation_bytes','error']
    return {key:report.get(key) for key in keys}

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--gate',choices=['strict51','ad597','noad285','route5'],required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--temporary-root',type=Path,required=True)
    args=parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False);(output/'processes').mkdir()
    producer=REPOSITORY/'tests/current_runtime_process.py';original=producer.read_bytes()
    assert len(original)==9586 and pin(original)['sha256']==PROCESS_SHA
    spec=importlib.util.spec_from_file_location('unified_l9_original_complete_process_supervisor',producer)
    supervisor=importlib.util.module_from_spec(spec);spec.loader.exec_module(supervisor)
    process_rows=[]
    top=json.loads(BUILD.read_bytes())
    result=dict(schema='heptatorch.unified-l9.complete-math-gate-run.v1',status='FAIL_INCOMPLETE',
        gate=args.gate,source_sha256=top['source']['sha256'],native_sha256=top['native_sha256'],
        original_process_supervisor=dict(path=str(producer),**pin(original)),processes=process_rows,
        original_population_unchanged=True,comparison_predicates_unchanged=True,
        earlier_failures_reclassified=False,full_pytorch_rewrite_complete=False)
    python=[sys.executable,'-I','-S','-B']
    entry=Path(__file__).resolve().parent/'isolated_data_tmp_entry.py'
    expected_entry={'bytes': 4734, 'sha256': 'e337c4ef402b29f511f80ae4197388e7242848c218c6152ffc1b7af02a4906ad'}
    assert pin(entry.read_bytes())==expected_entry
    frozen_map=ROOT/'gate-publication-map.json'
    assert pin(frozen_map.read_bytes())==dict(bytes=40718,sha256='ae5c937626a7afb6eb79584c217a95bad816fbdee7a06b9cc81f6a03b3f1c63a')
    original_failed=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-qualification-v1')/args.gate
    failed_raw=(original_failed/'observed.json').read_bytes();failed=json.loads(failed_raw)
    assert failed['status']=='FAIL_ORIGINAL_NATIVE_OR_RAW_REPLAY' and not failed['numerical_qualified']
    save(output/'prior-failed-observed.json',failed_raw)
    result['environment_recovery']=dict(prior_observed_path=str(original_failed/'observed.json'),
        prior_observed=pin(failed_raw),prior_status=failed['status'],prior_failure_preserved=True,
        explicit_data_temporary_root=str(args.temporary_root.absolute()),entry=expected_entry,
        all_77_original_gate_files_unchanged=True,original_gate_argv_unchanged_except_output=True)
    def execute(label,argv,timeout=7200):
        directory=output/'processes'/label;directory.mkdir()
        argv=[str(x) for x in argv]
        original_target_argv=list(argv)
        assert argv[:4]==[sys.executable,'-I','-S','-B'] and label in ('native','pure')
        argv=[*python,str(entry),'--temporary-root',str(args.temporary_root.absolute()/label),
            '--receipt',str(directory/'entry.json'),'--source-map',str(frozen_map),'--',*argv[4:]]
        save(directory/'request.json',js(dict(argv=argv,cwd=str(REPOSITORY),timeout_seconds=timeout,
            original_target_argv=original_target_argv,explicit_temporary_entry=expected_entry)))
        print(json.dumps(dict(event='START_COMPLETE_ORIGINAL_STAGE',gate=args.gate,stage=label,argv=argv)),flush=True)
        receipt=supervisor.execute(argv,directory,timeout,cwd=REPOSITORY)
        save(directory/'process.json',js(receipt));process_rows.append(dict(stage=label,receipt=receipt))
        assert json.loads((directory/'runner.json').read_bytes())==receipt
        for channel in ['stdout','stderr']:
            raw=(directory/('runner.'+channel)).read_bytes()
            assert pin(raw)==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256'])
        assert receipt['started'] and receipt['stdout_EOF'] and receipt['stderr_EOF']
        assert not receipt['forced_cleanup'] and not receipt.get('timed_out')
        assert not receipt.get('execution_error') and not receipt.get('error')
        assert not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
        assert not receipt['terminated_process_groups']
        entry_receipt=json.loads((directory/'entry.json').read_bytes())
        assert entry_receipt['status']=='COMPLETE_ORIGINAL_GATE_ENTRY'
        assert entry_receipt['target_exit_code']==receipt['exit_code']
        assert entry_receipt['all_77_original_source_files_unchanged'] is True
        assert entry_receipt['target_argv']==original_target_argv[4:]
        assert pin(entry.read_bytes())==expected_entry
        print(json.dumps(dict(event='COMPLETE_ORIGINAL_STAGE',gate=args.gate,stage=label,
            exit_code=receipt['exit_code'],elapsed_seconds=receipt['elapsed_seconds'],
            stdout_bytes=receipt['stdout_bytes'],stderr_bytes=receipt['stderr_bytes'],
            stdout_EOF=receipt['stdout_EOF'],stderr_EOF=receipt['stderr_EOF'])),flush=True)
        return receipt
    try:
        actual=TESTS/('unified_sqrt_l9_'+args.gate+'_v1')
        common=['--build-report',BUILD,'--source-package',PACKAGE]
        if args.gate=='strict51':
            native=python+[actual/'native.py','--repository',REPOSITORY,*common,
                '--reference-suite',SQRT_REFERENCE,'--output',output/'native-v1']
            pure=python+[actual/'read.py','--records',output/'native-v1','--output',output/'pure-v1']
        elif args.gate=='ad597':
            native=python+[actual/'native.py','--repository',REPOSITORY,'--observer-source',OBSERVER,
                '--reference-source',AD_REFERENCE_SOURCE,*common,'--reference-suite',AD_REFERENCE,'--output',output/'native-v1']
            pure=python+[actual/'read.py','--records',output/'native-v1','--output',output/'pure-v1']
        elif args.gate=='noad285':
            prefix=Path('/data/heptatorch-26f138-f64-shared-tanh2475-noad285-v3/private-prefix-v1')
            manifest=Path('/data/heptatorch-26f138-f64-shared-tanh2475-noad285-v3/private-copy-manifest-v1.json')
            retained_reference=original_failed/'reference-v1'
            ref_raw=(original_failed/'processes/actual-reference/process.json').read_bytes();ref=json.loads(ref_raw)
            assert ref['exit_code']==0 and ref['stderr_bytes']==0 and ref['stdout_EOF'] and ref['stderr_EOF']
            assert ref['started'] and not ref['forced_cleanup'] and not ref['cleanup_errors']
            assert not ref['running_descendants_after_cleanup'] and not ref['terminated_process_groups']
            for channel in ('stdout','stderr'):
                raw=(original_failed/'processes/actual-reference'/('runner.'+channel)).read_bytes()
                assert pin(raw)==dict(bytes=ref[channel+'_bytes'],sha256=ref[channel+'_sha256'])
            reference_raw=(retained_reference/'report.json').read_bytes();reference=json.loads(reference_raw)
            assert reference['status']=='PASS_COMPLETE_PRIVATE_ACTUAL_RANKN_F64_MATH285_REFERENCE'
            save(output/'retained-actual-reference-process.json',ref_raw)
            result['retained_actual_reference']=dict(path=str(retained_reference),report=pin(reference_raw),
                original_process=ref,full_original_reference_reader_reexecutes=True)
            native=python+[actual/'native.py','--repository',NOAD_REPOSITORY,*common,
                '--reference-suite',retained_reference,'--baseline-binary',
                '/data/heptatorch-26f138-f64trans2448-candidate01/paired-v1/native-first/heptatorch',
                '--output',output/'native-v1']
            pure=python+[actual/'read.py','--records',output/'native-v1','--output',output/'pure-v1']
        else:
            route=TESTS/'unified_sqrt_l9_route_v1';ad=TESTS/'unified_sqrt_l9_ad597_v1'
            selected=['--gate-source',ad,'--repository',REPOSITORY,'--observer-source',OBSERVER,
                '--reference-source',AD_REFERENCE_SOURCE,*common,'--reference-suite',AD_REFERENCE]
            native=python+[route/'route-native.py',*selected,'--output',output/'native-v1']
            pure=python+[route/'route-read.py',*selected,'--native-producer',route/'route-native.py',
                '--records',output/'native-v1','--output',output/'pure-v1']
        native_receipt=execute('native',native)
        pure_receipt=execute('pure',pure)
        reports={}
        for label in ['native','pure']:
            raw=(output/(label+'-v1')/'report.json').read_bytes();report=json.loads(raw)
            reports[label]=report
            result[label]=dict(identity=pin(raw),observed=compact(report))
        result.update(native_exit=native_receipt['exit_code'],pure_exit=pure_receipt['exit_code'])
        wanted={'strict51':('PASS_COMPLETE_ACTUAL_F64_SQRT51',51),'ad597':('PASS_COMPLETE_ACTUAL_F64_AD597',597),
            'noad285':('PASS_COMPLETE_RANKN_F64_MATH285',285),'route5':('PASS_REQUIRES_GRAD_FORWARD_PARITY',5)}
        status,cases=wanted[args.gate]
        native_cases=reports['native'].get('cases',len(reports['native'].get('results',[])))
        accepted=(native_receipt['exit_code']==pure_receipt['exit_code']==0 and
                  native_receipt['stderr_bytes']==pure_receipt['stderr_bytes']==0 and
                  reports['native']['status']==status and native_cases==cases and
                  reports['pure']['status'].startswith('PASS_COMPLETE_') and reports['pure']['cases']==cases)
        if args.gate in ['strict51','ad597']:accepted=accepted and reports['pure']['numerical_qualified'] is True
        if args.gate=='route5':accepted=accepted and reports['pure']['parity_qualified'] is True
        result.update(status='PASS_COMPLETE_ORIGINAL_NATIVE_AND_RAW_REPLAY' if accepted else 'FAIL_ORIGINAL_NATIVE_OR_RAW_REPLAY',
            numerical_qualified=accepted)
    except BaseException as error:
        result.update(status='FAIL_ORIGINAL_GATE_RUN',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    finally:
        assert producer.read_bytes()==original
        save(output/'observed.json',js(result))
    print(json.dumps(result,sort_keys=True),flush=True)
    return 0 if result['status']=='PASS_COMPLETE_ORIGINAL_NATIVE_AND_RAW_REPLAY' else 1

if __name__=='__main__':raise SystemExit(main())
