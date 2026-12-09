#!/usr/bin/env python3
"""Two named F64 sqrt successors at the unchanged original405/776 control slots."""
import ast
import hashlib
from pathlib import Path

TARGETS = ('tests/wide_neg/run.py', 'tests/typed_relu/run.py')
CONTRACT = '5a55033790dbdde56868873b13e125b931971f15d3b6d5907843b62d80c81336'
COMPANION_FILES = ('__init__.py','cases.py','reference.py','reader.py','native.py','run.py',
                   'source-contract.json','source-derivation.json')

def need(value, message):
    if not value: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()

def sites(relative):
    if relative not in TARGETS: return []
    suite = relative.split('/')[1]
    checked = (
        "    f64_sqrt_successors=[item for saved in report['results']\n"
        "        for item in saved['result']['f64_sqrt_control_successors']]\n"
        "    require([(item['source_suite'],item['source_case_index'],item['operation'])\n"
        "        for item in f64_sqrt_successors]==[(" + repr(suite) + ",404,11)]\n"
        "        and all(item['original_request_preserved'] is True\n"
        "            and item['explicit_successor'] is True and item['result_released'] is True\n"
        "            and item['complete_old_owner_inventory_preserved'] is True\n"
        "            and item['old_refusal_credited'] is False\n"
        "            and (item['frames'],item['owner_reads'],item['mapping_reads'])==(10,5,0)\n"
        "            and item['reference_sha256']==reference['f64_sqrt_successors']['report_sha256']\n"
        "            for item in f64_sqrt_successors),\n"
        "        'one explicitly named F64 sqrt success at original404 with unchanged request and full owner release')\n")
    if suite == 'wide_neg':
        pairs = [
            ('read_reference',
             "    return dict(report=report,blob=blob,report_sha256=sha(inputs.bind(directory/'report.json')))\n",
             "    from public_f64_sqrt_controls.reader import read_locator as read_sqrt_successors\n"
             "    f64_sqrt_successors=read_sqrt_successors(ROOT,inputs)\n"
             "    return dict(report=report,blob=blob,report_sha256=sha(inputs.bind(directory/'report.json')),\n"
             "        f64_sqrt_successors=f64_sqrt_successors)\n"),
            ('compare', '    controls=0;typed_relu_successors=[]\n',
             '    controls=0;typed_relu_successors=[];f64_sqrt_successors=[]\n'),
            ('compare',
             "                typed_relu_successors.append(relu_controls.compare(n,row,source,result,generator,typed_relu_reference,'wide_neg'))\n"
             "            else:\n",
             "                typed_relu_successors.append(relu_controls.compare(n,row,source,result,generator,typed_relu_reference,'wide_neg'))\n"
             "            elif spec['input']['dtype']==4 and operation==11:\n"
             "                from public_f64_sqrt_controls.native import successful_control as successful_f64_sqrt\n"
             "                f64_sqrt_successors.append(successful_f64_sqrt(n,row,operation,source,'wide_neg'))\n"
             "            else:\n"),
            ('compare',
             '        bitwise=True,controls=controls,allocation_control=allocation,typed_relu_successors=typed_relu_successors)\n',
             '        bitwise=True,controls=controls,allocation_control=allocation,typed_relu_successors=typed_relu_successors,\n'
             '        f64_sqrt_control_successors=f64_sqrt_successors)\n'),
            ('qualify',
             "    typed_relu_proof=relu_controls.qualify_successors(typed_relu_reference,typed_relu_successors,'wide_neg')\n",
             "    typed_relu_proof=relu_controls.qualify_successors(typed_relu_reference,typed_relu_successors,'wide_neg')\n" + checked),
            ('qualify',
             '        typed_relu_control_successors=typed_relu_proof,\n',
             '        typed_relu_control_successors=typed_relu_proof,\n'
             "        f64_sqrt_control_successors=f64_sqrt_successors,\n"
             "        f64_sqrt_reference_sha256=reference['f64_sqrt_successors']['report_sha256'],\n"
             "        old_unary_refusals_all_passed=False,\n"),
            ('main',
             "for directory in ('wide_neg','numeric_predicates','half_logical'):\n",
             "for directory in ('wide_neg','numeric_predicates','half_logical','public_f64_sqrt_controls'):\n"),
        ]
    else:
        pairs = [
            ('read_reference',
             '    unary_successors=read_unary_successors(ROOT,inputs)\n'
             "    return dict(report=report,blob=blob,report_sha256=sha(inputs.bind(directory/'report.json')),\n"
             '        unary_successors=unary_successors)\n',
             '    unary_successors=read_unary_successors(ROOT,inputs)\n'
             '    from public_f64_sqrt_controls.reader import read_locator as read_sqrt_successors\n'
             '    f64_sqrt_successors=read_sqrt_successors(ROOT,inputs)\n'
             "    return dict(report=report,blob=blob,report_sha256=sha(inputs.bind(directory/'report.json')),\n"
             '        unary_successors=unary_successors,f64_sqrt_successors=f64_sqrt_successors)\n'),
            ('compare',
             '    successful_unary_control_successors=[]\n',
             '    successful_unary_control_successors=[]\n'
             '    f64_sqrt_successors=[]\n'),
            ('compare',
             '                successful_unary_control_successors.append(successful_control(n,row,operation,source))\n'
             '            else:\n',
             '                successful_unary_control_successors.append(successful_control(n,row,operation,source))\n'
             "            elif spec['input']['dtype']==4 and operation==11:\n"
             '                from public_f64_sqrt_controls.native import successful_control as successful_f64_sqrt\n'
             "                f64_sqrt_successors.append(successful_f64_sqrt(n,row,operation,source,'typed_relu'))\n"
             '            else:\n'),
            ('compare',
             '        successful_unary_control_successors=successful_unary_control_successors)\n',
             '        successful_unary_control_successors=successful_unary_control_successors,\n'
             '        f64_sqrt_control_successors=f64_sqrt_successors)\n'),
            ('qualify',
             "            for item in unary_successors),'all ten named successes at the unchanged original protocol positions')\n",
             "            for item in unary_successors),'all ten named successes at the unchanged original protocol positions')\n" + checked),
            ('qualify',
             '        successful_unary_control_successors=unary_successors,old_unary_refusals_all_passed=False,\n',
             '        successful_unary_control_successors=unary_successors,old_unary_refusals_all_passed=False,\n'
             '        f64_sqrt_control_successors=f64_sqrt_successors,\n'
             "        f64_sqrt_reference_sha256=reference['f64_sqrt_successors']['report_sha256'],\n"),
            ('main',
             "for directory in ('typed_relu','wide_neg','half_neg','numeric_predicates','half_logical','typed_relu_controls'):\n",
             "for directory in ('typed_relu','wide_neg','half_neg','numeric_predicates','half_logical','typed_relu_controls','public_f64_sqrt_controls'):\n"),
        ]
    return [dict(function=fn,before=before,after=after,expected_count=1,
                 reason='explicit strict2 reference and successful original F64 sqrt request with full owner lifetime')
            for fn,before,after in pairs]

def definitions(raw):
    text=raw.decode(); tree=ast.parse(text)
    return {node.name:ast.get_source_segment(text,node)
            for node in tree.body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}

def apply(relative, original):
    selected=sites(relative); current=original
    for row in selected:
        before,after=row['before'].encode(),row['after'].encode()
        need(current.count(before)==1 and after not in current,'one exact F64 sqrt successor anchor: '+relative)
        current=current.replace(before,after,1)
    restored=current
    for row in reversed(selected):
        before,after=row['before'].encode(),row['after'].encode()
        need(restored.count(after)==1,'one complete inverse successor anchor')
        restored=restored.replace(after,before,1)
    need(restored==original,'whole-file F64 sqrt control inverse')
    changed=sorted(name for name in definitions(original)
                   if definitions(original)[name]!=definitions(current)[name])
    need(not selected or changed==['compare','main','qualify','read_reference'],
         'only the four declared source, live and physical Replay interfaces change')
    compile(current,relative,'exec',dont_inherit=True,optimize=0)
    proof=dict(schema='heptatorch.canonical972.f64-sqrt-control-derivation.v1',
       applied=bool(selected),input_sha256=sha(original),derived_sha256=sha(current),
       whole_file_inverse_exact=True,affected_functions=changed,unique_replacement_sites=selected,
       original_case_counts={'wide_neg':405,'typed_relu':776},
       original_control_positions={'wide_neg':46,'typed_relu':90},
       strict_reference_rows=2,only_changed_request=(3,11,'unchanged original F64 source'),
       literal_input_words=[0x3ff0000000000000,0x8000000000000000],
       per_successor_census=dict(frames=10,owner_reads=5,mapping_reads=0),
       existing_Half_successors_unchanged=True,original_refusal_reports_preserved=True,
       native_execution_performed=False,numerical_qualification_transferred=False)
    return current,proof

def restore(relative, derived):
    restored=derived
    for row in reversed(sites(relative)):
        before,after=row['before'].encode(),row['after'].encode()
        need(restored.count(after)==1,'one reverse successor site')
        restored=restored.replace(after,before,1)
    generated,proof=apply(relative,restored)
    need(generated==derived,'complete forward/inverse successor roundtrip')
    return restored,proof
