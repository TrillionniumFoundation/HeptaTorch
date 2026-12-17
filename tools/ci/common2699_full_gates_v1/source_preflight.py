#!/usr/bin/env python3
"""Check whole gate inverses and optionally read every unchanged reference; no execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def no_execution(event, args):
    if event.startswith('subprocess.') or event in ('os.system','os.fork','os.forkpty','os.posix_spawn','os.exec'):
        raise RuntimeError('source/reference readback cannot execute a child: ' + event)


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--official-wheel',type=Path)
    parser.add_argument('--reference-inputs',type=Path)
    parser.add_argument('--prior-reference-inputs',type=Path)
    args=parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError('complete isolated source-only assertions required')
    if any(x is not None for x in (args.official_wheel,args.reference_inputs,args.prior_reference_inputs)):
        if not all(x is not None for x in (args.official_wheel,args.reference_inputs,args.prior_reference_inputs)):
            raise ValueError('supply all three complete reference/wheel inputs together')
    output=args.output.absolute()
    if output.exists() or output.is_relative_to(ROOT):raise ValueError('fresh outside-repository source review')
    output.mkdir(parents=True,exist_ok=False)
    sys.addaudithook(no_execution)
    result=dict(schema='heptatorch.common2699.hosted-source-reference-preflight.v1',status='RUNNING',
        native_executed=False,Torch_executed=False,compiler_executed=False,successor_runtime_qualified=False)
    try:
        driver=load(HERE/'driver.py','source_preflight2699_driver')
        retained=load(HERE/'retained_adapter.py','source_preflight2699_retained')
        coordinator=load(HERE/'run.py','source_preflight2699_coordinator')
        lock,before=coordinator.fixed_inputs()
        inverse={}
        for kind in ('logical','typed'):
            module=driver.native(kind)
            inverse[kind+'_native']=module['DERIVATION']
            source,proof,*unused=driver.pure_source(kind)
            compile(source,kind+'-whole-pure','exec')
            inverse[kind+'_pure']=proof
        for kind in ('retained','layout'):
            engine=retained.engine(kind)
            inverse[kind+'_reference']=engine.HOSTED_REFERENCE_DERIVATION
            inverse[kind+'_warning']=engine.HOSTED_WARNING_DERIVATION
            for phase,factory in (('native',retained.native),('pure',retained.replay)):
                inverse[kind+'_'+phase]=factory(kind).DERIVATION
        unused,inverse['original_unary_terminal_checks']=coordinator.unary_result_reader()
        result['complete_source_inverses']=inverse
        reference_reads={}
        if args.official_wheel is not None:
            for kind,reference in [('logical',args.prior_reference_inputs/'logical_not_reference'),
                                   ('typed',args.reference_inputs/'typed_reference')]:
                module=driver.native(kind)
                module['configure_reference'](args.official_wheel,args.reference_inputs)
                cases,rows,report=module['read_reference'](reference)
                reference_reads[kind]=dict(cases=len(cases),rows=len(rows),calls=report['calls'],
                    original_report=identity(reference/'report.json'),
                    complete_host_mapping=module['REFERENCE_CONTEXT']['proof'])
            for kind,reference in [('retained',args.reference_inputs/'retained_reference'),
                                   ('layout',args.reference_inputs/'layout_reference')]:
                engine=retained.engine(kind)
                engine.HOSTED_CONFIGURE_REFERENCE(args.official_wheel,args.reference_inputs)
                cases,rows,report=engine.support.read_reference(reference)
                reference_reads[kind]=dict(cases=len(cases),rows=len(rows),complete_original_receipt=report,
                    original_report=identity(reference/'report.json'))
            if {k:v['cases'] for k,v in reference_reads.items()}!={'logical':731,'typed':731,'retained':8,'layout':240}:
                raise ValueError('complete original reference populations')
            # Exercise real path and immutable-member refusal branches without changing an original input.
            portal=load(HERE/'reference_portable.py','source_preflight2699_negative_mapping')
            portal.configure_reference(args.official_wheel,args.reference_inputs)
            directory=args.reference_inputs/'typed_reference'
            original_process=json.loads((directory/'process.json').read_bytes())
            original_report=json.loads((directory/'report.json').read_bytes())
            mutations=[]
            for label,change in [('wrong-original-collector',lambda p:p['argv'].__setitem__(3,p['argv'][3]+'.wrong')),
                                 ('wrong-original-output',lambda p:p['argv'].__setitem__(5,p['argv'][5]+'.wrong'))]:
                candidate=json.loads(json.dumps(original_process));change(candidate)
                try:
                    portal.verify_original_invocation('typed',candidate,original_report,directory,
                        ROOT/'tests/rankn_typed_classify_v1',ROOT,
                        original_process['argv'][6:])
                except ValueError as error:mutations.append(dict(label=label,status='EXPECTED_REJECTION',message=str(error)))
                else:raise ValueError('corrupted original invocation admitted')
            result['mapping_negative_controls']=mutations
            result['all_original_reference_rows_read_to_gzip_EOF']=True
            result['complete_official_wheel_and_every_member_physically_read']=True
        after_lock,after=coordinator.fixed_inputs()
        if before!=after or lock!=after_lock:raise ValueError('all complete frozen source inputs unchanged')
        if 'torch' in sys.modules:raise ValueError('source/reference review imported Torch')
        result.update(status='PASS_COMPLETE_SOURCE_INVERSES_AND_UNCHANGED_REFERENCE_READERS' if reference_reads
                      else 'PASS_COMPLETE_SOURCE_INVERSES_ONLY',reference_reads=reference_reads,
                      source_inputs=before,all_complete_source_inputs_unchanged=True,
                      new_host_full12567_installation_measured=False)
    except BaseException:
        result.update(status='FAIL_SOURCE_REFERENCE_PREFLIGHT_PRESERVED',traceback=traceback.format_exc())
        raise
    finally:
        (output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(dict(status=result['status'],native_executed=False,Torch_executed=False,
                         reference_populations=list(result.get('reference_reads',{})))))


if __name__=='__main__':main()
