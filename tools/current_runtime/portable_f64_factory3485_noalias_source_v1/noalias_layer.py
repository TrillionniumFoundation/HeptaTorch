"""Complete BF predecessor custody and one-command no-alias source relation."""
import gzip
from pathlib import Path

ENTRY_LOCK={'bytes':6186,'sha256':'2c8eec9a4528dc5d05fa27eb1f1790497994a7544ba2b26e6b0e43985ddcf8f1'}
CHANGED_CONSUMERS={'common.py','source.py','layers.py','entry_layer.py','fixed-inputs.json','support.py','support-inverse.json'}
CONTROL_NAMES=(
 '01_scratch_consumed_in_reachable_body','02_output_state_tail_arguments_swapped',
 '03_scratch_alias_tail_substitution','04_tail_return_discarded','05_factory_selector_changed',
 '06_reader_has_side_effecting_call','07_original_aliased_source_as_candidate',
 '08_factory_parser_argument_replaced','09_final_response_pointer_replaced',
 '10_original_error_guard_changed','11_unchanged_original_function_changed')
SOURCE_FILES={'parent-bf.hepta','aggregate.hepta','parent-bf.hepta.gz','aggregate.hepta.gz',
              'source-relation.json','entry-parameters.json','function-provenance.json','report.json'}
CONTROL_FILES={'report.json'}|{name+'/'+item for name in CONTROL_NAMES for item in ('mutation.bin','result.json')}


def consumer_inverse(K,here):
    basis=here/'basis-entry'
    lock=K.parse_json(K.read(basis/'inputs.json',ENTRY_LOCK,0o644)[0])
    K.need(set(K.census(basis))==set(lock['files'])|{'inputs.json'},'all thirty-seven complete BF consumer files')
    for name,want in lock['files'].items():K.read(basis/name,want,0o644)
    proof=K.parse_json(K.read(here/'noalias-consumer-inverse.json',mode=0o644)[0])
    K.need(set(proof['files'])==CHANGED_CONSUMERS,'all seven explicit noalias consumer changes')
    L=K.load(here/'layers.py','_noalias3485_complete_consumer_inverse')
    for name in sorted(CHANGED_CONSUMERS):
        L.inverse(K,K.read(basis/name,lock['files'][name],0o644)[0],
                  K.read(here/name,mode=0o644)[0],proof['files'][name])
    for name in set(lock['files'])-CHANGED_CONSUMERS:
        K.need(K.read(here/name,mode=0o644)[0]==K.read(basis/name,lock['files'][name],0o644)[0],
               'every other complete BF consumer file remains unchanged')
    E=K.load(basis/'entry_layer.py','_noalias3485_complete_original_BF_consumer')
    parent=E.consumer_inverse(K,basis)
    K.need(proof['all_original_output_comparisons_retained'] is True
        and proof['all_original_source_layers_retained'] is True
        and proof['historical_or_numerical_qualification_transferred'] is False,
        'new independent profile keeps every original source layer and comparison')
    return dict(complete_BF_consumer_inverse=proof,complete_prior_consumer_chain=parent)


def complete(C,K,out,source_report,controls_report):
    directory=out/'source-output';producer=out/'noalias-producer'
    fixed=C.files(K,producer,'noalias',True)
    M=K.load(producer/'source.py','_noalias3485_fixed_complete_producer')
    required={str(p.relative_to(producer)) for p in M.source_paths()}
    K.need(required|{'controls.py','execute.py','basis-process.py'}==set(fixed)
        and len(required)==20 and len(fixed)==23,'twenty fixed source inputs and three complete original outer files')
    K.need(K.same(M.PARENT,C.ENTRY) and K.same(M.SOURCE,C.SOURCE),'complete BF and E48 source endpoints')
    watch=M.Inputs()
    for p in M.source_paths():watch.bind(p)
    parent=watch.bind(out/'entry-output/aggregate.hepta',C.ENTRY['sha256'])
    candidate=K.read(directory/'aggregate.hepta',C.SOURCE,0o644)[0]
    K.need(K.read(directory/'parent-bf.hepta',C.ENTRY,0o644)[0]==parent,'entire rejected BF source preserved unchanged')
    expected=M.prove(parent,candidate,watch.bind)
    watch.recheck();expected.update(all_complete_inputs_unchanged=True,inputs=watch.records)
    K.need(K.same(expected,source_report),'complete original noalias proof and every actual physical input')
    for name,field in [('source-relation.json','source_relation'),('entry-parameters.json','entry_parameter_gate')]:
        K.need(K.read(directory/name,mode=0o644)[0]==M.encoded(expected[field]),'entire original noalias output '+name)
    entry,_=M.modules(watch)
    old,current=entry.functions(parent),entry.functions(candidate)
    provenance={name:dict(parent=M.pin(old[name]),candidate=M.pin(current[name]),
                         complete_body_unchanged=old[name]==current[name]) for name in old}
    K.need(K.read(directory/'function-provenance.json',mode=0o644)[0]==M.encoded(provenance),
           'all 3485 complete functions and exact one command difference')
    for name,value in [('parent-bf.hepta.gz',parent),('aggregate.hepta.gz',candidate)]:
        K.need(gzip.decompress(K.read(directory/name,mode=0o644)[0])==value,'whole original compressed source bytes')
    K.need(source_report['status']=='PASS_PUBLIC60029_NOALIAS_SOURCE_RELATION_AND_ORIGINAL_STATIC_GATES_ONLY'
        and source_report['functions']==3485 and source_report['unchanged_complete_functions']==3484
        and source_report['changed_functions']==['command'] and source_report['complete_BF_inverse_exact'] is True
        and source_report['old_three_helpers_unchanged'] is True and source_report['old_dispatcher_unchanged'] is True,
        'complete one-command specialization and unchanged original helper inventory')
    r=controls_report
    K.need(r['status']=='PASS_PUBLIC60029_SOURCE_AND_CAPABILITY_PROVENANCE_CONTROLS_ONLY'
        and type(r['positive_cases']) is int and r['positive_cases']==1
        and type(r['required_refusals']) is int and r['required_refusals']==11
        and tuple(x['name'] for x in r['refusals'])==CONTROL_NAMES
        and all(x['status']=='REFUSED' for x in r['refusals'])
        and r['all_complete_inputs_unchanged'] is True
        and K.same(r['parent'],C.ENTRY) and K.same(r['source'],C.SOURCE),
        'all original capability/source positive and eleven complete refusals')
    for report in (source_report,controls_report):
        for name in ('compiler_executed','native_executed','Torch_executed','numerical_qualification_transferred'):
            K.need(report[name] is False,'noalias source-only scope '+name)
    watch.recheck()
    return dict(complete_original_source_report=expected,complete_original_controls_report=r,
        complete_fixed_producer_inputs=fixed,all_original_complete_output_comparisons_retained=True,
        compiler_or_native_or_Torch_executed=False,historical_qualification_transferred=False)
