#!/usr/bin/env python3
"""Run all 285 original inputs with seven unchanged actions plus three rounding actions."""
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
    parser.add_argument('--gate',choices=['noad285'],required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--temporary-root',type=Path,required=True)
    args=parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False);(output/'processes').mkdir()
    controller_root=Path(__file__).parent
    inverse=json.loads((controller_root/'controller-inverse.json').read_bytes())
    controller_before={p.name:pin(p.read_bytes()) for p in controller_root.iterdir() if p.is_file()}
    assert len(controller_before)==6
    for target,basis,changes,identity_name in [
        ('run.py','basis-controller.py',inverse['edits'],'current'),
        ('isolated_data_tmp_entry.py','basis-entry.py',inverse['entry_edits'],'entry')]:
        raw=(controller_root/target).read_bytes();restored=raw.decode()
        assert pin(raw)==inverse[identity_name]
        for edit in reversed(changes):
            assert restored.count(edit['new'])==edit['count']
            restored=restored.replace(edit['new'],edit['old'])
        assert restored.encode()==(controller_root/basis).read_bytes()
    temporary_root=args.temporary_root.absolute()
    assert temporary_root.is_relative_to(Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-rounding-successor-scratch-v3'))
    prior=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-qualification-v2/noad285/observed.json')
    prior_raw=prior.read_bytes();prior_observed=json.loads(prior_raw)
    assert prior_observed['status']=='FAIL_ORIGINAL_NATIVE_OR_RAW_REPLAY' and not prior_observed['numerical_qualified']
    save(output/'previous-controls-fail-observed.json',prior_raw)
    producer=REPOSITORY/'tests/current_runtime_process.py';original=producer.read_bytes()
    assert len(original)==9586 and pin(original)['sha256']==PROCESS_SHA
    spec=importlib.util.spec_from_file_location('unified_l9_original_complete_process_supervisor',producer)
    supervisor=importlib.util.module_from_spec(spec);spec.loader.exec_module(supervisor)
    process_rows=[]
    top=json.loads(BUILD.read_bytes())
    result=dict(schema='heptatorch.unified-l9.complete-noad-rounding-successor-gate-run.v3',status='FAIL_INCOMPLETE',
        gate=args.gate,source_sha256=top['source']['sha256'],native_sha256=top['native_sha256'],
        original_process_supervisor=dict(path=str(producer),**pin(original)),processes=process_rows,
        original_population_unchanged=False,original285_input_recipes_unchanged=True,
        original_seven_actions_and_numerical_predicates_unchanged=True,
        original_actions=7,successor_actions=10,original_operations=1995,added_rounding_operations=855,
        rounding_actions={'4':'trunc','5':'floor','6':'ceil'},rounding_predicate='every observed 64-bit word equal',
        previous_controls_fail=dict(path=str(prior),**pin(prior_raw)),
        controller_source_inverse_complete=True,entry_source_inverse_complete=True,
        earlier_failures_reclassified=False,full_pytorch_rewrite_complete=False)
    python=[sys.executable,'-I','-S','-B']
    def execute(label,argv,timeout=7200):
        directory=output/'processes'/label;directory.mkdir()
        argv=[str(x) for x in argv]
        original_argv=list(argv)
        if label in ('native','pure'):
            assert argv[:4]==python
            argv=python+[str(controller_root/'isolated_data_tmp_entry.py'),
                '--temporary-root',str(temporary_root/label),'--receipt',str(directory/'entry.json'),
                '--source-map',str(ROOT/'noad-rounding-publication-map-v3.json'),'--',*argv[4:]]
        save(directory/'original-request.json',js(dict(argv=original_argv,cwd=str(REPOSITORY),timeout_seconds=timeout)))
        save(directory/'request.json',js(dict(argv=argv,cwd=str(REPOSITORY),timeout_seconds=timeout)))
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
        print(json.dumps(dict(event='COMPLETE_ORIGINAL_STAGE',gate=args.gate,stage=label,
            exit_code=receipt['exit_code'],elapsed_seconds=receipt['elapsed_seconds'],
            stdout_bytes=receipt['stdout_bytes'],stderr_bytes=receipt['stderr_bytes'],
            stdout_EOF=receipt['stdout_EOF'],stderr_EOF=receipt['stderr_EOF'])),flush=True)
        if label in ('native','pure'):
            entry_receipt=json.loads((directory/'entry.json').read_bytes())
            assert entry_receipt['status']=='COMPLETE_ORIGINAL_GATE_ENTRY'
            assert entry_receipt['target_exit_code']==receipt['exit_code']
            assert entry_receipt['all_34_successor_source_files_unchanged']
            assert entry_receipt['source_map_unchanged'] and entry_receipt['entry_source_unchanged']
            assert entry_receipt['target_argv']==original_argv[4:]
        return receipt
    try:
        actual=TESTS/'unified_sqrt_l9_noad285_rounding_successor_v3'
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
            ref=execute('actual-reference',python+[actual/'reference_suite.py','--repository',NOAD_REPOSITORY,
                '--private-prefix',prefix,'--copied-manifest',manifest,'--output',output/'reference-v1'],7200)
            assert ref['exit_code']==0 and ref['stderr_bytes']==0
            reference=json.loads((output/'reference-v1/report.json').read_bytes())
            assert reference['status']=='PASS_COMPLETE_PRIVATE_ACTUAL_RANKN_F64_MATH285_REFERENCE'
            native=python+[actual/'native.py','--repository',NOAD_REPOSITORY,*common,
                '--reference-suite',output/'reference-v1','--baseline-binary',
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
            'noad285':('PASS_COMPLETE_RANKN_F64_MATH285_ROUNDING_SUCCESSOR',285),'route5':('PASS_REQUIRES_GRAD_FORWARD_PARITY',5)}
        status,cases=wanted[args.gate]
        native_cases=reports['native'].get('cases',len(reports['native'].get('results',[])))
        accepted=(native_receipt['exit_code']==pure_receipt['exit_code']==0 and
                  native_receipt['stderr_bytes']==pure_receipt['stderr_bytes']==0 and
                  reports['native']['status']==status and native_cases==cases and
                  reports['pure']['status'].startswith('PASS_COMPLETE_') and reports['pure']['cases']==cases)
        if args.gate in ['strict51','ad597']:accepted=accepted and reports['pure']['numerical_qualified'] is True
        if args.gate=='route5':accepted=accepted and reports['pure']['parity_qualified'] is True
        if args.gate=='noad285':
            accepted=accepted and reports['pure']['admitted_numerical_qualified'] is True
            accepted=accepted and reports['native']['operations']==reports['pure']['operations']==2850
            accepted=accepted and reports['native']['rounding_calls']==reports['pure']['rounding_calls']==855
            accepted=accepted and reports['native']['baseline_refusals']==reports['pure']['baseline_refusals']==455

        result.update(status='PASS_COMPLETE_NOAD_ROUNDING_SUCCESSOR_NATIVE_AND_RAW_REPLAY' if accepted else 'FAIL_NOAD_ROUNDING_SUCCESSOR_NATIVE_OR_RAW_REPLAY',
            numerical_qualified=accepted)
    except BaseException as error:
        result.update(status='FAIL_ORIGINAL_GATE_RUN',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    finally:
        assert producer.read_bytes()==original
        assert prior.read_bytes()==prior_raw
        assert controller_before=={p.name:pin(p.read_bytes()) for p in controller_root.iterdir() if p.is_file()}
        save(output/'observed.json',js(result))
    print(json.dumps(result,sort_keys=True),flush=True)
    return 0 if result['status']=='PASS_COMPLETE_NOAD_ROUNDING_SUCCESSOR_NATIVE_AND_RAW_REPLAY' else 1

if __name__=='__main__':raise SystemExit(main())
