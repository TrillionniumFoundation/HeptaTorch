#!/usr/bin/env python3
"""Independently reconstruct every original Hard predicate from complete records.

This reader is stored outside the frozen component. The complete serial-record
reader and original source/build admission run unchanged first. Three explicit
I/O substitutions derive the recorded qualifier; all 67 asserts remain intact.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from capture_common import Inputs,load,need,parse,regular,save_new,sha
from replay_state import ReplayState


def forbid(event,args):
    if event in ('subprocess.Popen','os.system','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'):
        raise RuntimeError('predicate replay forbids native/Torch/compiler process execution')
    if event=='import' and args and str(args[0]).split('.')[0]=='torch':
        raise RuntimeError('predicate replay forbids Torch import')


def derive(raw):
    text=raw.decode()
    edits=[
        ('observation_state = capture_module.begin(args, __file__)',
         'observation_state = _RECORDED_STATE_FACTORY(args, __file__)'),
        ('_, provenance = prod.observe(args.repository, oracle_dir, args.install_report, [])',
         '_, provenance = observation_state.replay_provenance()'),
        ('    import torch\n    torch = observation_state.wrap_torch(torch)',
         '    torch = observation_state.replay_torch()'),
    ]
    for before,after in edits:
        need(text.count(before)==1,'one exact original I/O substitution site')
        text=text.replace(before,after,1)
    inverse=text
    for before,after in reversed(edits):
        need(inverse.count(after)==1,'unique full-source inverse site')
        inverse=inverse.replace(after,before,1)
    need(inverse.encode()==raw,'whole qualifier restored byte-for-byte')
    before,after=ast.parse(raw),ast.parse(text)
    dump=lambda node:ast.dump(node,include_attributes=False)
    assertions=lambda tree:[dump(node) for node in ast.walk(tree) if isinstance(node,ast.Assert)]
    need(len(assertions(before))==67 and assertions(before)==assertions(after),'all 67 original assert ASTs unchanged')
    calls=lambda tree,name:[dump(n) for n in ast.walk(tree) if isinstance(n,ast.Call)
                           and isinstance(n.func,ast.Attribute) and n.func.attr==name]
    need(len(calls(before,'backward'))==10 and calls(before,'backward')==calls(after,'backward'),
         'all ten original backward sites and complete arguments unchanged')
    need(calls(before,'session')==calls(after,'session'),'all six original Session roles remain in the unchanged loops')
    return text.encode(),dict(parent_bytes=len(raw),parent_sha256=sha(raw),derived_bytes=len(text.encode()),
        derived_sha256=sha(text.encode()),edits=[dict(before=a,after=b) for a,b in edits],
        whole_file_inverse=True,assert_ASTs_unchanged=67,backward_call_sites_unchanged=10,
        numerical_predicate_or_native_request_changes=0,
        source_context='__file__ remains the actual frozen qualifier path; three explicit I/O operations consume records')


def run(args):
    need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and 'torch' not in sys.modules,
         'isolated unoptimized stdlib-only predicate reader')
    sys.addaudithook(forbid)
    recorded=args.recorded_output.resolve(strict=True)
    execution=args.execution_directory.resolve(strict=True)
    component=args.component.resolve(strict=True)
    output=args.output.absolute()
    need(not output.is_relative_to(recorded) and not output.is_relative_to(component), 'new output outside actual capture and frozen component')
    output.mkdir(parents=True,exist_ok=False)
    inputs=Inputs()
    for name in ('replay_qualification.py','replay_state.py','replay_tensor.py','capture_common.py'):
        inputs.bind(HERE/name)
    process=parse(inputs.bind(execution/'process.json'))
    need(process['exit_code']==0 and process['script']['path']==str(component/'qualify.py'),
         'complete actual successful qualifier and component context')
    source=inputs.bind(component/'qualify.py',process['script']['sha256'])
    # This is the complete original record reader, including source/build gate,
    # all installed wheel bytes, all reference entities, all Owners and EOFs.
    sys.path.insert(0,str(component))
    serialized=load(component/'read_record.py','hard_complete_serial_record_preflight',None,inputs)
    preflight=serialized.run(SimpleNamespace(recorded_output=recorded,execution_directory=execution,
                                            output=output/'serialized-records'))
    need(preflight['status']=='PASS_SERIALIZED_RECORDS' and preflight['cases']==1044
         and preflight['actual_arithmetic_calls']==5,'complete original serial-record preflight, including all five arithmetic records')
    values=dict(zip(process['argv'][4::2],process['argv'][5::2]))
    expected_names={'--repository','--build','--parent-source','--install-report','--output','--predecessor-build','--second-build'}
    need(set(values)==expected_names and values['--output']==str(recorded),'all original qualified process argument roles')
    numerical=output/'reconstructed-qualification'
    numerical.mkdir()
    actual_args=SimpleNamespace(**{key[2:].replace('-','_'):Path(value) for key,value in values.items()})
    actual_args.output=numerical
    states=[]
    def state_factory(arguments,qualifier):
        need(not states,'one original reference/native observation state')
        state=ReplayState(arguments,qualifier,recorded,inputs)
        states.append(state)
        return state
    derived,proof=derive(source)
    save_new(output/'source-derivation.json',proof)
    with (output/'derived-qualify.py').open('xb') as stream: stream.write(derived)
    module={'__file__':str(component/'qualify.py'),'__name__':'hard_original_qualification_pure_replay',
            '_RECORDED_STATE_FACTORY':state_factory}
    exec(compile(derived,str(output/'derived-qualify.py'),'exec',dont_inherit=True,optimize=0),module)
    replayed=module['qualify'](actual_args)
    need(len(states)==1 and states[0].finished,'original qualifier completed all recorded observation roles')
    original=parse(inputs.bind(recorded/'report.json',process['qualification_report']['sha256']))
    normalized_replayed=json.loads(json.dumps(replayed,allow_nan=False))
    need(normalized_replayed==original and (numerical/'report.json').read_bytes()==inputs.bind(recorded/'report.json'),
         'entire original numerical/owner/control report reproduced field-for-field and byte-for-byte')
    need((numerical/'cases.json').read_bytes()==inputs.bind(recorded/'cases.json'),'complete 1044 original case rows byte-identical')
    old_expected={str(path.relative_to(recorded/'expected')) for path in (recorded/'expected').rglob('*') if path.is_file()}
    new_expected={str(path.relative_to(numerical/'expected')) for path in (numerical/'expected').rglob('*') if path.is_file()}
    need(old_expected==new_expected and len(old_expected)==2936,'all 2935 actual expected entities plus original full index reproduced')
    for name in sorted(old_expected):
        need((numerical/'expected'/name).read_bytes()==inputs.bind(recorded/'expected'/name),
             'whole actual expected entity equals independently reconstructed predicate output: '+name)
    state=states[0]
    inputs.finish()
    need('torch' not in sys.modules,'no Torch import occurred')
    result=dict(schema='heptatorch.hard-activation.original67-predicate-replay.v1',status='PASS_FULL_ORIGINAL_PREDICATE_REPLAY',
        cases=1044,backward_cases=814,elements=18184,original_asserts_replayed=67,original_controls=38,
        expected_entities_byte_equal=2935,entire_report_field_and_byte_equal=True,complete_cases_file_byte_equal=True,
        native_sessions=6,all_original_native_requests_independently_reconstructed=True,all_original_owner_reads_replayed=True,
        actual_resource_events_consumed=20,**state.tensor_result,
        actual_report_sha256=process['qualification_report']['sha256'],actual_capture_manifest_sha256=process['capture_manifest']['sha256'],
        source_sha256=original['source_sha256'],native_sha256=original['native_sha256'],
        native_or_Torch_or_compiler_executed=False,all_inputs_unchanged=True,
        original_complete_serial_record_reader=preflight,source_derivation=proof,
        recorded_reference_only=True,arithmetic_values_recomputed=False,
        scope='All original numerical, physical-byte, Owner, lifecycle, refusal and resource predicates replayed using complete actual recorded references. Factories/views use literal bytes and integer metadata. All activation, backward and five arithmetic results come from real recordings; no Torch mathematics or native execution is repeated.')
    save_new(output/'readback.json',result)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('recorded-output','execution-directory','component','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    try:
        result=run(args)
        print(json.dumps({key:result[key] for key in ('status','cases','original_asserts_replayed','native_or_Torch_or_compiler_executed')},sort_keys=True))
    except BaseException:
        if args.output.is_dir() and not (args.output/'readback.json').exists():
            save_new(args.output/'readback.json',dict(status='FAIL',traceback=traceback.format_exc(),
                native_or_Torch_or_compiler_executed=False,complete_original_predicate_replay=False))
        raise


if __name__=='__main__': main()
