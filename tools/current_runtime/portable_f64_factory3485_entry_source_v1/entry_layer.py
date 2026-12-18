"""Whole ordered-consumer inverse and complete eight-header source admission."""
import gzip
from pathlib import Path

ORDERED_LOCK={'bytes':3145,'sha256':'be8e84b8f751c0b5cd89f71a2404c122fd939b345c264987bd98c9246b014c31'}
CHANGED_CONSUMERS={'common.py','source.py','layers.py','fixed-inputs.json','support.py','support-inverse.json'}


def consumer_inverse(K,here):
    basis=here/'basis-v2'
    lock=K.parse_json(K.read(basis/'inputs.json',ORDERED_LOCK,0o644)[0])
    K.need(set(K.census(basis))==set(lock['files'])|{'inputs.json'},'all seventeen original ordered consumer files')
    for name,want in lock['files'].items():K.read(basis/name,want,0o644)
    report=K.parse_json(K.read(here/'entry-consumer-inverse.json',mode=0o644)[0])
    K.need(set(report['files'])==CHANGED_CONSUMERS,'all six explicit entry-consumer changes')
    L=K.load(here/'layers.py','_entry3485_whole_consumer_inverse')
    for name in sorted(CHANGED_CONSUMERS):
        before=K.read(basis/name,lock['files'][name],0o644)[0]
        after=K.read(here/name,mode=0o644)[0]
        L.inverse(K,before,after,report['files'][name])
    for name in set(lock['files'])-CHANGED_CONSUMERS:
        K.need(K.read(here/name,mode=0o644)[0]==K.read(basis/name,lock['files'][name],0o644)[0],
               'every other original ordered consumer remains complete and unchanged')
    O=K.load(here/'control_order.py','_entry3485_original_ordered_consumer_inverse')
    old=O.consumer_inverse(K,basis)
    K.need(report['all_original_predicate_functions_retained'] is True
        and report['original_output_comparison_unchanged'] is True
        and report['historical_source_or_cold_qualification_transferred'] is False,
        'explicit entry layer retains every original source and output comparison')
    return dict(complete_ordered_consumer_inverse=report,complete_prior_ordering_inverse=old)


def complete(C,K,out,report):
    directory=out/'source-output';producer=out/'entry-producer'
    fixed=C.files(K,producer,'entry',True)
    M=K.load(producer/'source.py','_entry3485_unchanged_complete_producer')
    K.need({p.name for p in M.source_paths()}==set(fixed),'all eleven original entry producer inputs')
    K.need(K.same(M.PARENT,C.ARGUMENT) and K.same(M.SOURCE,C.SOURCE),'complete entry source endpoints')
    watch=M.Inputs()
    for p in M.source_paths():watch.bind(p)
    parent=watch.bind(out/'argument-output/aggregate.hepta',C.ARGUMENT['sha256'])
    raw=K.read(directory/'aggregate.hepta',C.SOURCE,0o644)[0]
    K.need(K.read(directory/'parent8c029.hepta',C.ARGUMENT,0o644)[0]==parent,'whole original argument parent retained')
    expected=M.prove(parent,raw,watch.bind)
    watch.recheck();expected.update(all_complete_inputs_unchanged=True,inputs=watch.records)
    K.need(K.same(report,expected),'entire original entry proof, static gates, and every physical input')
    K.need(K.read(directory/'entry-parameters.json',mode=0o644)[0]==M.encoded(expected['entry_parameter_gate']),
           'complete ordered parameter census for every one of 3485 functions')
    old,current=M.functions(parent),M.functions(raw)
    provenance={name:dict(parent=M.pin(old[name]),candidate=M.pin(current[name]),header_changed=name in M.CHANGED,
                         complete_block_body_unchanged=True) for name in old}
    K.need(K.read(directory/'function-provenance.json',mode=0o644)[0]==M.encoded(provenance),
           'all complete original blocks and exact eight header changes')
    for name,value in [('parent8c029.hepta.gz',parent),('aggregate.hepta.gz',raw)]:
        K.need(gzip.decompress(K.read(directory/name,mode=0o644)[0])==value,'whole original gzip CRC, EOF and bytes')
    K.need(report['functions']==3485 and report['units']==30 and report['unchanged_complete_functions']==3477
        and len(report['changed_functions'])==8 and report['all_3485_block_bodies_unchanged'] is True
        and report['entire_parent_inverse_exact'] is True,'all entry repair populations and full inverse')
    for name in ('compiler_executed','native_executed','Torch_executed','numerical_qualification_transferred'):
        K.need(report[name] is False,'entry source-only scope '+name)
    return dict(complete_original_report=expected,complete_fixed_producer_inputs=fixed,
                whole_input_and_output_comparisons_unchanged=True,native_or_Torch_executed=False)
