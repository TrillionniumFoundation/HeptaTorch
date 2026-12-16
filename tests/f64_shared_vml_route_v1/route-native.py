#!/usr/bin/env python3
"""Observe both requires_grad tanh routes in the same exact native image.

This is a new real native parity probe. It does not edit the running AD597
record, reuse an old-image result, or compute expected tensor values on host.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module)
    return module

def execute(observer,row):
    spec=row['spec'];literal=struct.pack('<%dQ'%len(spec['logical_words']),*spec['logical_words'])
    generator,rng=observer.begin();outputs=[]
    for flag in (False,True):
        x=observer.create(4,spec['shape'],literal,flag)
        leaf,_=observer.tensor(x)
        observer.check('whole same original literal input',leaf['logical'],literal)
        y=observer.one(3,15,x)['value'];value,_=observer.tensor(y)
        observer.check('whole independent dense result',value['logical'],value['storage'])
        observer.check('source input is unchanged',observer.tensor(x)[0],leaf)
        outputs.append(dict(requires_grad=flag,logical_hex=value['logical'].hex(),
            metadata={k:v for k,v in value.items() if k not in ('logical','storage')}))
        observer.one(41,y);observer.one(41,x)
    observer.end(generator,rng)
    words=[struct.unpack('<%dQ'%(len(bytes.fromhex(x['logical_hex']))//8),bytes.fromhex(x['logical_hex'])) for x in outputs]
    differences=[dict(index=i,input_word=f'{spec["logical_words"][i]:016x}',noAD_word=f'{a:016x}',AD_word=f'{b:016x}')
                 for i,(a,b) in enumerate(zip(*words)) if a!=b]
    return dict(index=row['index'],shape=spec['shape'],elements=len(spec['logical_words']),
        complete_outputs=outputs,differences=differences,bitwise_equal=not differences,
        both_routes_reclaimed=True,complete_generator_unchanged=True)

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('gate-source','repository','observer-source','reference-source','build-report','source-package','reference-suite','output'):
        p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();sys.path.insert(0,str(a.gate_source.resolve(strict=True)))
    binding=load(a.gate_source/'binding.py','binding');evidence=load(a.gate_source/'evidence.py','evidence')
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);inputs=binding.initialize(a.observer_source)
    inputs.bind(Path(__file__).resolve());report=dict(status='FAIL_INCOMPLETE',native_executed=False,Torch_executed=False,
        host_expected_values_computed=False,results=[],structural_failures=[])
    try:
        context=binding.configure(a,inputs);reference=evidence.read_reference(a.reference_suite,context,inputs)
        original=context['original'];wire=original.load_wire(context['repository'],inputs.bind);Live,_=context['sessions']
        selected={324}
        for rank in range(5):
            selected.add(next(row['index'] for row in reference['report']['rows'] if row['spec']['operations']==[15]
                and len(row['spec']['shape'])==rank and row['spec']['logical_words']))
        for index in sorted(selected):
            row=reference['report']['rows'][index];directory=out/('case-%04d'%index);session=observer=None
            saved=dict(index=index,status='FAIL_STRUCTURAL')
            try:
                session=Live(context['build']/'heptatorch',wire,directory,inputs.bind);report['native_executed']=True
                observer=original.Observer(session,wire,reference);saved['result']=execute(observer,row)
                saved['status']='PASS_BOTH_ROUTE_WORDS_EQUAL' if saved['result']['bitwise_equal'] else 'FAIL_REQUIRES_GRAD_FORWARD_PARITY'
            except BaseException as error:
                saved['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
            finally:
                if session is not None:
                    try:saved['finish']=session.finish();saved['frame_endpoints']=session.frame_endpoints
                    except BaseException as error:saved.update(status='FAIL_STRUCTURAL',finish_error=str(error))
                saved['checks']=observer.checks if observer is not None else 0
                if directory.exists():binding.save(directory/'observation.json',saved)
            report['results'].append(saved)
            if saved['status']=='FAIL_STRUCTURAL':report['structural_failures'].append(index)
            print(json.dumps(dict(index=index,status=saved['status'],differences=len(saved.get('result',{}).get('differences',[])))),flush=True)
        _,after=binding.admit(a.build_report,a.source_package,context['reader'],inputs)
        binding.need(after==context['proof'],'whole paired build unchanged')
        inputs.recheck();report.update(status='PASS_REQUIRES_GRAD_FORWARD_PARITY'
            if all(v['status']=='PASS_BOTH_ROUTE_WORDS_EQUAL' for v in report['results']) else 'FAIL_REQUIRES_GRAD_FORWARD_PARITY',
            selected_original_case_ids=sorted(selected),source_sha256=binding.SOURCE,native_sha256=binding.IMAGE,
            complete_build_before=context['proof'],complete_build_after=after,all_inputs_unchanged=True,
            actual_reference=reference['report_identity'])
    except BaseException as error:
        report['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
    report['inputs']=inputs.records;binding.save(out/'report.json',report)
    print(json.dumps(dict(status=report['status'],cases=len(report['results']),structural_failures=report['structural_failures'])),flush=True)
    return 0 if report['status']=='PASS_REQUIRES_GRAD_FORWARD_PARITY' else 1

if __name__=='__main__':raise SystemExit(main())
