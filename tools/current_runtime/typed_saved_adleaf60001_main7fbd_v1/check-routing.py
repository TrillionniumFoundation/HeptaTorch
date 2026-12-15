#!/usr/bin/env python3
"""Bind fixed-main route ancestry and the appended Saved60001 allocation.

Read-only source analysis. Materializes review copies below one fresh output.
Does not import or execute product constructors, compiler, native ELF or Torch.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

MAIN = '7fbd4dc05fa0be49bd1658b52cfdf32a6bdabe88'
INPUT = (4517070, 'a3ed2b0d147e7eac846e402f60f977e8e02efc344cca20c1c7b60f7ee363d671')
CHECKER = (8092, '7e728ed7b251e7bb83922d1e96e5c1f683758602ee097ee8e6e108a71e3b6a68')
PARENT = (7102982, 'f31230b6b81658a790ec9a23d5edcf7d9794834565eba62ac04abd6766a0bbf0')
CANDIDATE = (7169339, '39cc470e7cbead686035b2f109b0c2ed9a8e246fb94c637ca1039f7ee3041acb')
EXPECTED_CHANGED = ['resource7_common2019_v1', 'typed_owned_momentum_view_v1',
    'typed_owned_sgd_combined_v1', 'typed_owned_sgd_maximize_v1', 'typed_owned_sgd_v1',
    'typed_owned_sgd_weight_decay_v1', 'typed_owned_training_v1', 'typed_training_v1',
    'unified_autograd_v1']

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def pin(raw, expected):
    got = identity(raw)
    need(all(got[k] == v for k,v in expected.items()), 'whole identity '+str(expected))
    return got

def pair(raw, expected):
    return pin(raw, dict(bytes=expected[0],sha256=expected[1]))

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()

def text_pin(text, expected):
    return pin(text.encode(),expected)

def tree_file(tree, relative):
    need(tree['truncated'] is False, 'complete directory tree')
    rows = [r for r in tree['tree'] if r['path'] == relative]
    need(len(rows) == 1 and rows[0]['type'] == 'blob' and rows[0]['mode'] == '100644',
         'one regular source tree member '+relative)
    return dict(bytes=rows[0]['size'],git_blob_sha1=rows[0]['sha'])

def route_rows(checker, raw, label):
    result = {}
    for i,m in enumerate(checker.FUNCTION.finditer(raw)):
        name, body = m[1].decode(), m[0]
        if name == 'command' or name.endswith(('_command','_emit_response','_emit')) or name in ('ua_family','ua_frame_family'):
            result[label+'/'+str(i)+'/'+name] = dict(**identity(body),text=body.decode(),
                direct_selectors=sorted(checker.direct_selectors(body)))
    return result

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'source-only isolated Python')
    ap=argparse.ArgumentParser()
    for n in ('inputs','original-checker','main','candidate','candidate-registry','candidate-changes','candidate-kernels','output'):
        ap.add_argument('--'+n,required=True,type=Path)
    a=ap.parse_args()
    raw=a.inputs.read_bytes(); pair(raw,INPUT); data=json.loads(raw)
    need(data['main']==MAIN and data['previous_main']=='fa111912acc9165225b956e16284feefad056a53',
         'both fixed observed heads')
    original_checker=a.original_checker.read_bytes();pair(original_checker,CHECKER)
    need(original_checker.decode()==data['registry_checker_text'],'whole original checker body')
    main_raw=a.main.read_bytes();pair(main_raw,PARENT)
    candidate=a.candidate.read_bytes();pair(candidate,CANDIDATE)
    registry=json.loads(data['registry_text'])
    registered=json.loads(a.candidate_registry.read_bytes())
    need(not a.output.exists(),'fresh output');a.output.parent.resolve(strict=True);a.output.mkdir()
    staged=a.output/'source-copies';staged.mkdir()
    oldreport=json.loads(data['previous_census_text'])
    oldrows={r['name']:r for r in data['previous_runtime_entries']}
    current_tree=data['current_runtime_tree']
    need(current_tree['truncated'] is False and current_tree['sha']=='28968c2e99f5ababd6cf9e76b8fffe53595b4b49',
         'whole fixed current_runtime tree')
    nowrows={r['path']:r for r in current_tree['tree']}
    need(len(oldrows)==588 and len(nowrows)==595 and set(oldrows)<=set(nowrows),
         'complete old/current directory populations, no hidden removed directory')
    changed=sorted(n for n in nowrows if n not in oldrows or oldrows[n]['sha']!=nowrows[n]['sha'])
    need(changed==EXPECTED_CHANGED==data['changed_directories'],'exact nine directory delta')
    for name,tree in data['changed_trees'].items():
        need(tree['sha']==nowrows[name]['sha'] and tree['truncated'] is False,'whole changed tree '+name)
    oldpins={}
    for name,text in data['previous_census_inputs'].items():
        parts=name.split('/');directory=parts[2]
        tree=data['previous_census_changed_trees'].get(directory)
        row=None
        if tree:
            items=[r for r in tree['tree'] if r['path']=='/'.join(parts[3:])]
            if items:
                row=tree_file(tree,'/'.join(parts[3:]))
        if row is None:
            row=oldreport['current_inputs'][name]
        oldpins[name]=text_pin(text,row)
    need(len(oldpins)==80,'all eighty original constructor inputs')
    expected_sources={}
    for directory in changed:
        tree=data['changed_trees'][directory]
        for row in tree['tree']:
            if row['type']=='blob' and not row['path'].startswith('upstream/') and row['path'].endswith(('.py','.js','.hepta')):
                name='tools/current_runtime/'+directory+'/'+row['path']
                expected_sources[name]=tree_file(tree,row['path'])
    need(set(expected_sources)==set(data['changed_source_pins']) and len(expected_sources)==25,
         'complete authored Python/JS/HIA files of all nine changed directories')
    current_pins={}
    for name,text in data['current_inputs'].items():
        if name in expected_sources:
            expected=expected_sources[name]
        elif name in data['supplement_pins']:
            expected=dict(data['supplement_pins'][name])
            need(set(expected)<= {'bytes','sha256','git_blob_sha1','mode'}, 'exact source pin schema')
            if 'mode' in expected:
                need(expected.pop('mode') == '100644', 'supplement remains a regular source tree member')
        else:
            need(name in oldpins and text==data['previous_census_inputs'][name],'unchanged inherited constructor '+name)
            if name.startswith('tools/current_runtime/'):
                directory=name.split('/')[2]
                need(directory not in changed and oldrows[directory]['sha']==nowrows[directory]['sha'],
                     'inherited full directory unchanged '+directory)
            expected=oldpins[name]
        current_pins[name]=text_pin(text,expected)
        need(re.search(r'(?<!\d)60001(?!\d)',text) is None and '3544385916372079688' not in text
             and 'saved_adleaf60001_' not in text,'new opcode, Hold magic and namespace absent in prior authored source '+name)
        path=staged/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
    need(len(current_pins)==102,'exact current source census')
    for row in oldreport['all_route_entries'].values():
        text_pin(row['text'],{k:row[k] for k in ('bytes','sha256','git_blob_sha1')})
        need('60001' not in row['text'] and '3544385916372079688' not in row['text'],
             'historical route body retained without new allocation')

    spec=importlib.util.spec_from_file_location('unchanged_main_registry_checker',a.original_checker)
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    admitted,retired,registry_inputs=checker.load_registry(staged,registry)
    old_result=checker.check_runtime(main_raw,admitted,retired,[225,226,227,229])
    retained_result=checker.check_runtime(candidate,admitted,retired,[225,226,227,229])
    need(registered['scope']==registry['scope']+[60001] and registered['extensions'][:-1]==registry['extensions']
         and registered['retired_conflicting_claims']==registry['retired_conflicting_claims'],
         'preserve all registered and retired claims, append one allocation')
    entry=registered['extensions'][-1]
    need(entry['opcode']==60001 and entry['handler']=='saved_adleaf60001_command'
         and entry['status']=='source-candidate-not-runtime-qualified','new candidate-only claim')
    for key,src in [('router',a.candidate_changes),('response',a.candidate_kernels)]:
        path=staged/entry[key]['path'];path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(src.read_bytes())
    rinputs={}
    router=checker.read_body(staged,entry['router'],rinputs)
    response=checker.read_body(staged,entry['response'],rinputs)
    need(checker.direct_selectors(router)=={60001},'exact new direct selector')
    checker.check_response(response,60001)
    appended=dict(admitted);appended[60001]=dict(entry=entry,router=router,response=response)
    new_result=checker.check_runtime(candidate,appended,retired,[225,226,227,229,60001])

    routes={};ast_count=0
    for name,text in data['current_inputs'].items():
        body=text.encode()
        if name.endswith('.py'):
            tree=ast.parse(body,filename=name);ast_count+=1
            for i,node in enumerate(ast.walk(tree)):
                if isinstance(node,ast.Constant) and isinstance(node.value,(str,bytes)):
                    literal=node.value.encode() if isinstance(node.value,str) else node.value
                    if b'fn ' in literal:
                        routes.update(route_rows(checker,literal,name+'/literal'+str(i)))
        elif name.endswith('.hepta'):
            routes.update(route_rows(checker,body,name))
    main_routes=route_rows(checker,main_raw,'fixed-program2275')
    candidate_routes=route_rows(checker,candidate,'candidate2296')
    need(all(60001 not in r['direct_selectors'] for r in routes.values())
         and all(60001 not in r['direct_selectors'] for r in main_routes.values()),
         'no existing direct selector in current authored routes or full reconstructed main endpoint')
    new_direct=[n for n,r in candidate_routes.items() if 60001 in r['direct_selectors']]
    need(len(new_direct)==1 and new_direct[0].endswith('/command'),'one new allocation and no alias')
    for name,text in data['current_inputs'].items():
        need((staged/name).read_bytes()==text.encode(),'all source copies unchanged after checks')
    report=dict(schema='heptatorch.saved60001.fixed-main7fbd.routing-result.v1',status='PASS_FIXED_SOURCE_ROUTING_ONLY',
        main=MAIN,previous_main=data['previous_main'],input_capsule=identity(raw),
        original_checker=identity(original_checker),directory_populations=dict(before=588,after=595),
        changed_directories=changed,changed_sources=expected_sources,current_inputs=current_pins,
        old80_verified=oldpins,previous_route_bodies=len(oldreport['all_route_entries']),
        previous_census=identity(data['previous_census_text'].encode()),python_ast_files=ast_count,
        complete_authored_routes=routes,complete_fixed_program_routes=main_routes,
        complete_candidate_routes=candidate_routes,exact_new_selector=new_direct,
        original_registry=identity(data['registry_text'].encode()),original_registry_inputs=registry_inputs,
        inherited_registry_check_parent=old_result,inherited_registry_check_candidate=retained_result,
        appended_registry_check_candidate=new_result,new_registry_inputs=rinputs,
        scope='Prior fully enumerated route families plus every authored Python/JS/HIA source in the nine changed current_runtime directories, and both complete live source endpoints; historical and parallel source packages are not asserted merged.',
        future_main_uninspected=True,compiler_executed=False,native_executed=False,runtime_qualified=False)
    (a.output/'report.json').write_bytes(encoded(report))
    print(json.dumps(dict(status=report['status'],current_sources=len(current_pins),changed_directories=len(changed),
        authored_routes=len(routes),main_routes=len(main_routes),candidate_routes=len(candidate_routes),
        old_routes=report['previous_route_bodies'],new_selector=new_direct,registered_present=new_result['present_opcodes']),sort_keys=True))

if __name__=='__main__':
    main()
