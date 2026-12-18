#!/usr/bin/env python3
"""Finite source, graph-domain and process-reproducibility controls only."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import traceback
import types

ROOT=Path(__file__).resolve().parent
PACKAGE=ROOT/'repository/tools/current_runtime/portable_f64_factory3485_final_source_v2'
ORIGINAL_FE=Path('/workspace/scratch/c10d27f434b9/heptatorch-final3485-source-recovery-c10d-v2/fixed/fe')
PARENT=Path('/workspace/scratch/c10d27f434b9/heptatorch-factory3485-source-c10d-v2/fixed-a7-cold')
FACTORY=Path('/workspace/scratch/c10d27f434b9/heptatorch-final3485-source-recovery-c10d-v2/fixed/factory_consumer')


def load(path,name):
    module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module


def graph_source(edges):
    return {name:'fn '+name+'() -> (u64) effects(read,write,trap) entry(start)\nblock start()\n'+
        ''.join('  v'+str(i)+':u64 = call() {"function":"'+target+'"}\n' for i,target in enumerate(targets))+
        '  ret(0)\nend\n' for name,targets in edges.items()}


def acyclic_by_indegree(edges):
    degree={name:0 for name in edges}
    for targets in edges.values():
        for target in targets:degree[target]+=1
    pending=[name for name,n in degree.items() if n==0];count=0
    while pending:
        name=pending.pop();count+=1
        for target in edges[name]:
            degree[target]-=1
            if degree[target]==0:pending.append(target)
    return count==len(edges)


def calls_result(module,old,current):
    try:return dict(accepted=True,result=module.check_calls(old,current))
    except ValueError as exc:return dict(accepted=False,exception=str(exc))


def child(checker):
    module=load(checker,'_actual_fixed_deterministic_checker')
    edges={f'n{i:02d}':[f'n{j:02d}' for j in range(i+1,32)] for i in range(32)}
    edges['n31']=['n31'];current=graph_source(edges)
    try:module.check_calls(current,current)
    except ValueError:
        print(traceback.format_exc(),end='',flush=True)
    else:raise AssertionError('actual recursive graph must be refused')


def main(output):
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert not output.exists();output.mkdir()
    C=load(PACKAGE/'common.py','_control_common')
    expected=hashlib.sha256((PACKAGE/'inputs.json').read_bytes()).hexdigest()
    K,F,S,consumers=C.bootstrap(PARENT,FACTORY,expected)
    O=load(PACKAGE/'control_order.py','_control_order')
    positives=[];refusals=[]
    def passed(name,details):positives.append(dict(name=name,status='PASS',details=details))
    def reject(name,run):
        try:run()
        except (AssertionError,ValueError,KeyError,FileNotFoundError) as exc:
            refusals.append(dict(name=name,status='REJECTED_AS_REQUIRED',exception=str(exc),complete_traceback=traceback.format_exc()))
        else:raise AssertionError('control unexpectedly accepted: '+name)
    passed('complete17_consumer_lock_and_whole_inverse',O.consumer_inverse(K,PACKAGE))
    original={p.name:p.read_bytes() for p in ORIGINAL_FE.iterdir()}
    derived,proof=O.transform(K,original)
    passed('all33_inputs_and_exact_three_file_inverse',proof)
    assert (PACKAGE/'final_replay.py').read_bytes()==Path('/workspace/scratch/c10d27f434b9/heptatorch-final3485-source-recovery-c10d-v2/repository/tools/current_runtime/portable_f64_factory3485_final_source_v1/final_replay.py').read_bytes()
    passed('entire_original_output_equality_reader_unchanged',K.pin((PACKAGE/'final_replay.py').read_bytes()))
    original_module=load(ORIGINAL_FE/'basis-call-checker.py','_original_DAG')
    derived_path=output/'derived-checker.py';K.save(derived_path,derived['basis-call-checker.py'])
    derived_module=load(derived_path,'_derived_DAG')
    graphs=[]
    for mask in range(512):
        edges={f'n{i}':[f'n{j}' for j in range(3) if mask&(1<<(i*3+j))] for i in range(3)}
        current=graph_source(edges);old=calls_result(original_module,current,current);new=calls_result(derived_module,current,current)
        expected_graph=acyclic_by_indegree(edges)
        assert old['accepted'] is new['accepted'] is expected_graph
        if expected_graph:assert old==new
        else:assert 'native call graph is acyclic' in old['exception'] and 'native call graph is acyclic' in new['exception']
        graphs.append(dict(mask=mask,edges=edges,independent_indegree_accepted=expected_graph,original=old,derived=new))
    passed('all512_three_vertex_directed_graphs_with_independent_indegree_check',dict(graphs=graphs,accepted=sum(r['independent_indegree_accepted'] for r in graphs)))
    current=graph_source({'first':['external'],'last':[]})
    assert calls_result(original_module,current,current)==calls_result(derived_module,current,current)==dict(accepted=True,result={'external':[0]})
    passed('complete_original_external_dependency_result',dict(external=[0]))
    changed=dict(current);changed['first']=changed['first'].replace('external','different')
    assert not calls_result(original_module,current,changed)['accepted'] and not calls_result(derived_module,current,changed)['accepted']
    passed('original_external_change_rejected_in_both_domains',dict(rejected=True))
    arity=graph_source({'first':['last'],'last':[]});bad=dict(arity);bad['first']=bad['first'].replace('call()','call(1)')
    assert not calls_result(original_module,arity,bad)['accepted'] and not calls_result(derived_module,arity,bad)['accepted']
    passed('original_call_arity_rejected_in_both_domains',dict(rejected=True))
    physical=output/'physical-source';physical.mkdir();(physical/'fe-producer').mkdir()
    for name,raw in original.items():K.save(physical/'fe-producer'/name,raw)
    before=O.derive(C,K,physical,prepare=True);assert K.same(before,O.derive(C,K,physical))
    passed('all33_derived_copies_complete_physical_readback',before)
    static=load(physical/'ordered-fe-controls-producer/static_gates.py','_derived_loader')
    producer=static.original()
    assert producer.BASIS['basis-call-checker.py']==K.pin(derived['basis-call-checker.py'])
    passed('both_complete_pin_propagating_loaders_executed',dict(original_static_body_unchanged=True,checker=producer.BASIS['basis-call-checker.py']))
    L=load(PACKAGE/'layers.py','_derived_layers');spec=L.specifications(C,K,physical,sys.executable)
    assert spec['fe-controls']['argv'][4]==str(physical/'ordered-fe-controls-producer/controls.py')
    for key in ('fe-source','fe-relations','fe-domain'):assert Path(spec[key]['argv'][4]).parent==physical/'fe-producer'
    passed('actual_source_checks_keep_original_checker_controls_only_use_derived',spec)
    child_rows=[]
    for index in range(4):
        argv=[sys.executable,'-I','-S','-B',str(Path(__file__).resolve()),'--child',str(derived_path)]
        p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
        K.save(output/f'child-{index}.stdout',p.stdout);K.save(output/f'child-{index}.stderr',p.stderr)
        assert p.returncode==0 and not p.stderr and b'native call graph is acyclic' in p.stdout
        child_rows.append(dict(argv=argv,returncode=p.returncode,stdout=K.pin(p.stdout),stderr=K.pin(p.stderr),both_EOF=True))
    assert len({row['stdout']['sha256'] for row in child_rows})==1
    passed('four_fresh_isolated_Python_processes_exact_complete_traceback_equality',child_rows)
    for name in ('basis-call-checker.py','basis-factory-source.py'):
        bad=dict(original);bad[name]+=b'\n';reject('complete_original_pin_'+name,lambda b=bad:O.transform(K,b))
    reject('no_sort_expression',lambda:O.checker_ast(K,original['basis-call-checker.py'],original['basis-call-checker.py']))
    mutations=[('reverse_order',b'sorted(edges[name])',b'sorted(edges[name],reverse=True)'),
        ('drop_member',b'sorted(edges[name])',b'sorted(edges[name])[1:]'),
        ('skip_adjacency',b'sorted(edges[name])',b'[]'),
        ('weaken_cycle_predicate',b'name not in active',b'True'),
        ('weaken_arity_predicate',b'arity[target] == count',b'True'),
        ('weaken_external_predicate',b'external == original_external',b'True'),
        ('sort_root_loop',b'for name in current:',b'for name in sorted(current):'),
        ('omit_done_check',b'if name in done:',b'if False:'),
        ('change_full_traceback_positions',b'    def visit(name):',b'\n    def visit(name):')]
    for label,before_text,after_text in mutations:
        raw=derived['basis-call-checker.py'];assert raw.count(before_text)==1
        candidate=raw.replace(before_text,after_text,1)
        reject(label,lambda candidate=candidate:O.checker_ast(K,original['basis-call-checker.py'],candidate))
    good=proof['changed_files']['basis-call-checker.py']
    for label,field,value in [('wrong_offset','offset',0),('wrong_original_span','before','bad'),('wrong_derived_span','after','bad')]:
        edits=copy.deepcopy(good['edits']);edits[0][field]=value
        reject(label,lambda edits=edits:O.inverse(K,original['basis-call-checker.py'],derived['basis-call-checker.py'],edits))
    reject('repeat_control_copy_preparation',lambda:O.derive(C,K,physical,prepare=True))
    path=physical/'ordered-fe-controls-producer/controls.py';raw=path.read_bytes();path.write_bytes(raw+b'\n')
    reject('changed_complete_derived_copy',lambda:O.derive(C,K,physical))
    path.write_bytes(raw)
    (physical/'ordered-fe-controls-producer/extra').write_bytes(b'x')
    reject('extra_derived_source',lambda:O.derive(C,K,physical))
    (physical/'ordered-fe-controls-producer/extra').unlink()
    report=dict(status='PASS_DETERMINISTIC_CONTROL_SOURCE_AND_FINITE_GRAPH_CONTROLS_ONLY',
        positive_controls=len(positives),refusal_controls=len(refusals),positives=positives,refusals=refusals,
        source_consumer_lock_sha256=expected,consumer_inputs_before=consumers,
        fixed_inputs_unchanged=K.same(consumers,C.bootstrap(PARENT,FACTORY,expected)[3]),
        actual_complete_FE_controls_executed=False,full_source_chain_executed=False,
        native_or_Torch_executed=False,ordinary_Python_children_actual=4)
    K.save(output/'report.json',report)
    print(json.dumps(dict(status=report['status'],positive_controls=len(positives),refusal_controls=len(refusals),report=K.pin((output/'report.json').read_bytes())),sort_keys=True),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);p.add_argument('--child',type=Path);a=p.parse_args()
    if a.child is not None:child(a.child)
    else:main(a.output)
