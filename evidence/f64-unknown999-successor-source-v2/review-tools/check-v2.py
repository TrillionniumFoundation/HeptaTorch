#!/usr/bin/env python3
"""Reconstruct the whole F64 successor source bindings; execute no ELF or Torch."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import types

def require(ok, label):
    if not ok:
        raise AssertionError(label)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def unique(pairs):
    out={}
    for key,value in pairs:
        require(key not in out, 'duplicate JSON key: '+key)
        out[key]=value
    return out

def load(path):
    return json.loads(Path(path).read_bytes(), object_pairs_hook=unique)

def read(path, expected=None):
    path=Path(path)
    before=path.lstat()
    require(stat.S_ISREG(before.st_mode) and not path.is_symlink(), 'regular source: '+str(path))
    raw=path.read_bytes()
    after=path.lstat()
    signature=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
    require(signature(before)==signature(after) and len(raw)==before.st_size, 'whole stable source')
    if expected is not None:
        require(identity(raw)=={k:expected[k] for k in ('bytes','sha256','git_blob_sha1')},
                'entire source identity: '+str(path))
    return raw

def whole_inverse(before, after, edits):
    current=before
    for edit in edits:
        count=edit.get('count',1)
        require(current.count(edit['before'])==count, 'complete forward edit uniqueness')
        current=current.replace(edit['before'],edit['after'])
    require(current==after, 'complete forward module bytes')
    for edit in reversed(edits):
        count=edit.get('count',1)
        if edit['after']:
            require(current.count(edit['after'])==count, 'complete inverse edit uniqueness')
            current=current.replace(edit['after'],edit['before'])
        else:
            # Deletions are anchored by the exact current full module produced by
            # replaying all prior edits, rather than by an empty-string replace.
            index=edits.index(edit)
            previous=before
            for earlier in edits[:index]:
                previous=previous.replace(earlier['before'],earlier['after'])
            require(previous.count(edit['before'])==count, 'exact deletion parent')
            require(previous.replace(edit['before'],'')==current, 'complete deletion inverse')
            current=previous
    require(current==before, 'entire predecessor recovered')

def function_texts(text):
    tree=ast.parse(text)
    lines=text.splitlines(keepends=True)
    return {node.name:''.join(lines[node.lineno-1:node.end_lineno])
            for node in tree.body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--inputs',type=Path,required=True)
    p.add_argument('--repository',type=Path,required=True)
    p.add_argument('--stage',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    require(__debug__ and sys.version_info[:2]==(3,12), 'CPython3.12 and all assertions enabled')
    inputs=load(a.inputs)
    repair=inputs['unknown_suffix_repair'];edits=repair['only_native_literal_edits']
    require(len(repair['original15'])==15 and repair['new_product_result'] is None,'original15 and no assumed execution')
    require(len(edits)==2 and all(e['before'].count('125')==1 and e['after']==e['before'].replace('125','999') for e in edits),'only two exact125 to999 literal changes')
    whole_inverse(repair['native_before'],repair['native_after'],edits)
    require(inputs['publication_files'][repair['new_prefix']+'overrides/native.py']==repair['native_after'],'whole bound native literal successor')
    root=a.repository.resolve(strict=True)
    stage=a.stage.resolve(strict=True)
    files=inputs['publication_files']
    require(len(files)==15 and len(inputs['original_sources'])==72, 'complete publication and original populations')
    publication={}
    for relative,text in sorted(files.items()):
        require(not Path(relative).is_absolute() and '..' not in Path(relative).parts, 'publication relative path')
        raw=text.encode('utf-8')
        require(read(root/relative)==raw, 'entire restored new source: '+relative)
        publication[relative]=identity(raw)
        if relative.endswith('.py'):
            ast.parse(raw,filename=relative)
            compile(raw,relative,'exec',dont_inherit=True,optimize=0)
    original={}
    for relative,pin in sorted(inputs['original_sources'].items()):
        original[relative]=identity(read(root/relative,pin))
    expected=dict(original)
    expected.update({k:v for k,v in publication.items() if not k.startswith('.github/workflows/')})
    require(expected==inputs['bootstrap'] and len(expected)==86, 'exact86 whole source bootstrap')
    prefix='tools/ci/f64_view2077_unknown_suffix_v2/'
    contract_raw=read(root/(prefix+'source-contract2077.json'))
    plan_raw=read(root/(prefix+'stage-files.json'))
    contract=json.loads(contract_raw,object_pairs_hook=unique)
    plan=json.loads(plan_raw,object_pairs_hook=unique)
    require(plan['contract']==identity(contract_raw) and len(plan['files'])==len(contract['files'])==77,
            '77 exact stage files and explicit external contract digest')
    require('tests/f64_view/source-contract2077.json' not in contract['files']
            and contract['contract_digest_passed_by_actual_cli'] is True, 'no self-digest loop')
    ast_files=[]
    for relative,row in sorted(plan['files'].items()):
        raw=read(root/row['source'],row['identity'])
        target=read(stage/relative,contract['files'][relative])
        require(raw==target and contract['files'][relative]['mode']==0o644
                and stat.S_IMODE((stage/relative).stat().st_mode)==0o644, 'complete stage mapping and mode')
        if relative.endswith('.py'):
            ast.parse(raw,filename=relative)
            compile(raw,relative,'exec',dont_inherit=True,optimize=0)
            ast_files.append(relative)
    require(read(stage/'tests/f64_view/source-contract2077.json')==contract_raw, 'staged contract exact')
    for directory in ('f64_view','numeric_predicates','half_logical'):
        actual={x.relative_to(stage).as_posix() for x in (stage/'tests'/directory).iterdir() if x.is_file()}
        wanted={x for x in contract['files'] if Path(x).parent==Path('tests')/directory}
        if directory=='f64_view':wanted.add('tests/f64_view/source-contract2077.json')
        require(actual==wanted, 'complete family directory population: '+directory)
    derivation=json.loads(files[prefix+'whole-module-inverse.json'],object_pairs_hook=unique)
    require(derivation==inputs['module_inverse'], 'three-module derivation exact')
    unchanged={}
    edits_count={}
    for relative,row in derivation['files'].items():
        before=read(root/relative).decode('utf-8')
        after=read(stage/relative).decode('utf-8')
        require(before==row['before_text'] and after==row['after_text']
                and identity(before.encode())==row['before'] and identity(after.encode())==row['after'],
                'whole predecessor and successor: '+relative)
        whole_inverse(before,after,row['edits'])
        old_functions=function_texts(before);new_functions=function_texts(after)
        same=[name for name in old_functions if old_functions[name]==new_functions.get(name)]
        allowed={'tests/f64_view/native.py':{'packet_controls','factory_view_packet'},
                 'tests/f64_view/run.py':{'profile','qualify','main'},
                 'tests/f64_view/qualify.py':{'main'}}[relative]
        require(set(old_functions)==set(new_functions)
                and {name for name in old_functions if old_functions[name]!=new_functions[name]}==allowed,
                'only exact named entry functions changed: '+relative)
        unchanged[relative]=same;edits_count[relative]=len(row['edits'])
    r=inputs['readonly_pair_inverse']
    require(read(root/'tools/ci/typed_chain2077_add_layout_cold_v1/pair.py').decode()==r['before']
            and files[prefix+'readonly_pair.py']==r['after'], 'full actual pair reader predecessor')
    require(identity(r['before'].encode())==r['before_identity']
            and identity(r['after'].encode())==r['after_identity'],'pair source identities')
    whole_inverse(r['before'],r['after'],r['edits'])
    old_pair=function_texts(r['before']);new_pair=function_texts(r['after'])
    pair_helpers=[k for k in old_pair if k!='main']
    require(set(new_pair)==(set(old_pair)-{'main'})|{'verify'}
            and all(old_pair[k]==new_pair[k] for k in pair_helpers), 'every original pair helper unchanged')
    install=inputs['official_install_inverse']
    require(install['whole_inverse_exact'] is True, 'installer inverse declaration')
    whole_inverse(install['before_text'],install['after_text'],install['edits'])
    require([e['count'] for e in install['edits']]==[4,2,1], 'only four namespace, two repo and one cd changes')
    for key in ('final_readme_inverse','final_workflow_inverse'):
        d=inputs[key]
        require(identity(d['before'].encode())==d['before_identity']
                and identity(d['after'].encode())==d['after_identity'], 'final non-product text identity')
        if key=='final_workflow_inverse':whole_inverse(d['before'],d['after'],d['edits'])
    workflow=files['.github/workflows/f64-view2077-original1124-unknown-v2.yml']
    require(workflow==inputs['final_workflow_inverse']['after']
            and install['after_text'] in workflow, 'whole final workflow and unchanged official installer')
    require(not re.search(r'__(?:PATHS|BOOT|PLAN|CONTRACT)__',workflow), 'no unbound workflow template slot')
    embedded=re.search(r"expected=json.loads\(r'''(.*?)'''\)",workflow)
    require(embedded and json.loads(embedded.group(1))==expected, 'complete86 embedded bootstrap')
    paths=re.search(r'    paths:\n(.*?)\n\npermissions:',workflow,re.S).group(1)
    actual_paths=[x[8:] for x in paths.splitlines()]
    require(actual_paths==sorted(list(expected)+['.github/workflows/f64-view2077-original1124-unknown-v2.yml'])
            and len(actual_paths)==87 and len(set(actual_paths))==87, '87 exact finite trigger paths')
    require('branches: [codex/hia-native-20261210-closure]' in workflow
            and 'workflow_dispatch' not in workflow and 'cancel-in-progress: false' in workflow
            and 'contents: read' in workflow and 'timeout-minutes: 120' in workflow,
            'push-only bounded independent CI')
    require(workflow.count(identity(plan_raw)['sha256'])==3
            and workflow.count(identity(contract_raw)['sha256'])==6,
            'all actual CLI plan/contract digests and one source bootstrap identity')
    step_starts=[m.start() for m in re.finditer(r'^      - name: ',workflow,re.M)]
    steps=[workflow[x:(step_starts[i+1] if i+1<len(step_starts) else len(workflow))]
           for i,x in enumerate(step_starts)]
    require(len(steps)==18, 'complete finite18 workflow steps')
    # The parent contains slashless --include directory arguments; namespace
    # replacement for source filenames does not rewrite these exact selectors.
    old_workflow=inputs['final_workflow_inverse']['before']
    old_starts=[m.start() for m in re.finditer(r'^      - name: ',old_workflow,re.M)]
    old_steps=[old_workflow[x:(old_starts[i+1] if i+1<len(old_starts) else len(old_workflow))]
               for i,x in enumerate(old_starts)]
    old_archives=[step for step in old_steps if 'python3.12 -I -S -B tools/archive_evidence.py ' in step]
    new_archives=[step for step in steps if 'python3.12 -I -S -B tools/archive_evidence.py ' in step]
    require(len(old_archives)==len(new_archives)==2, 'both complete archive invocations retained')
    archive_selection_checks=[]
    old_prefix='workspace/'+repair['old_prefix'].rstrip('/')
    new_prefix='workspace/'+repair['new_prefix'].rstrip('/')
    for archive_index,(before_step,after_step) in enumerate(zip(old_archives,new_archives)):
        before_selections=re.findall(r'--include\s+(\S+)',before_step)
        after_selections=re.findall(r'--include\s+(\S+)',after_step)
        wanted=[x.replace(old_prefix,new_prefix).replace('f64-view2077-original1124',
                'f64-view2077-original1124-unknown-v2') for x in before_selections]
        require(after_selections==wanted and len(after_selections)==len(set(after_selections))
                and after_selections.count(new_prefix)==1
                and not any(old_prefix in x for x in after_selections),
                'complete ordered archive selectors bind the independent successor')
        require(re.findall(r'--root\s+("[^"]+"|\S+)',before_step)
                ==re.findall(r'--root\s+("[^"]+"|\S+)',after_step),
                'all original archive root labels and values retained in order')
        archive_selection_checks.append(dict(index=archive_index,ordered_includes=after_selections,
            successor_source_selected_once=True,old_source_prefix_absent=True))
    shell_checks=[];inline_ast=[]
    for index,step in enumerate(steps):
        match=re.search(r'^        run: \|\n',step,re.M)
        if not match:continue
        lines=step[match.end():].splitlines(keepends=True)
        shell=''.join(line[10:] if line.startswith('          ') else line for line in lines)
        result=subprocess.run(['/bin/bash','-n'],input=shell.encode(),capture_output=True,check=False)
        require(result.returncode==0 and not result.stdout and not result.stderr, 'whole bash syntax step '+str(index))
        shell_checks.append(index)
        for name in ('PY_SOURCE','PYTORCH_INSTALL'):
            marker="<<'"+name+"'\n"
            if marker in shell:
                block=shell.split(marker,1)[1].split('\n'+name,1)[0]
                ast.parse(block,filename='workflow-step-'+str(index)+'-'+name)
                compile(block,'workflow-inline','exec',dont_inherit=True,optimize=0)
                inline_ast.append(name)
    require(len(shell_checks)==14 and sorted(inline_ast)==['PYTORCH_INSTALL','PY_SOURCE'],
            'complete14 shell bodies and both inline Python programs')
    bridge_raw=read(stage/'tests/f64_view/source_bridge2077.py')
    mod=types.ModuleType('complete_f64_2077_source_bridge')
    mod.__file__=str(stage/'tests/f64_view/source_bridge2077.py')
    exec(compile(bridge_raw,mod.__file__,'exec',dont_inherit=True,optimize=0),mod.__dict__)
    class Inputs:
        def bind(self,path,expected=None):
            raw=read(path)
            require(expected is None or hashlib.sha256(raw).hexdigest()==expected, 'exact source bridge input')
            return raw
    lineage=mod.verify(stage,Inputs(),{k:contract['files']['tests/f64_view/source-lineage2077.json'][k]
                                     for k in ('bytes','sha256','git_blob_sha1')})
    require((lineage['historical_functions'],lineage['current_functions'],lineage['unchanged'],
             lineage['changed'],lineage['added'])==(800,2077,724,76,1277)
            and lineage['complete_historical_inverse'] and lineage['complete_current_roundtrip']
            and not lineage['historical_qualification_transferred']
            and not lineage['product_executed'], 'actual complete whole source inverse')
    require(contract['counts']==dict(tensor_cases=1124,native_sessions=1175,accepted=852,geometry_errors=272,
            protocol_controls=19,protocol_refusals=17,protocol_view_successors=2,owner_controls=44,
            allocation_families=3,metadata_fields=15,raw_metadata_fields=13), 'all original group denominators')
    result=dict(schema='heptatorch.f64-view2077.complete-source-review-result.v1',
        status='PASS_COMPLETE_SOURCE_BINDINGS_AND_LOCAL_SYNTAX',
        publication_files=publication,original_inputs=72,bootstrap_inputs=86,stage_files=77,
        original_observer_fields=15,raw_metadata_fields=13,python_ast_files=ast_files,
        unchanged_top_level_bodies=unchanged,whole_module_edit_counts=edits_count,
        original_pair_helpers_unchanged=pair_helpers,readonly_pair_whole_edits=len(r['edits']),
        official_installer_edits=[e['count'] for e in install['edits']],
        workflow_steps=18,exact_trigger_paths=87,bash_syntax_steps=shell_checks,inline_python_ast=inline_ast,
        archive_selection_checks=archive_selection_checks,
        ancestry=dict(historical=800,current=2077,unchanged=724,changed=76,added=1277,
            historical_order_preserved=lineage['retained_relative_order_preserved'],
            complete_historical_inverse=True,complete_current_roundtrip=True),
        source_contract=identity(contract_raw),stage_plan=identity(plan_raw),
        original_F64_1124_executed=False,original_native1175_executed=False,Torch_executed=False,
        candidate_ELF_executed_by_this_checker=False,workflow_dispatched=False,
        historical_qualification_transferred=False,unknown_suffix_literal_edits=2,
        original_failed125_status=7,strict_unknown_status=4,unknown_suffix=999)
    raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    with a.output.open('xb')as stream:stream.write(raw)
    print(json.dumps(dict(status=result['status'],result=identity(raw),files=15,source_inputs=86,
        source_ancestry=result['ancestry'],workflow_steps=18),sort_keys=True),flush=True)
    return 0

if __name__=='__main__':
    raise SystemExit(main())
