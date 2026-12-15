#!/usr/bin/env python3
"""Check one workflow parent-directory addition; no SOURCE, compiler, native or Torch."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
import yaml

def pin(value):
    data=value.encode() if isinstance(value,str) else value
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest())

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--inputs',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    data=json.loads(args.inputs.read_bytes())
    before,after=data['before'],data['after']
    assert pin(before)['git_blob_sha1']=='7fa1ffdc83230ec433a03fc30743e208eea7791c'
    assert pin(after)['git_blob_sha1']=='c0fc4cf4c2d040950d4a4f401dc1ec94e24be89f'
    block='      - name: Formal original parser and complete38-unit SOURCE\n        id: source\n        run: |\n'
    line='          mkdir "$RUNNER_TEMP/owned-sgd2090-native-ci/formal"\n'
    assert before.count(block)==1 and before.count(line)==0 and after.count(line)==1
    assert before.replace(block,block+line,1)==after
    assert after.replace(line,'',1)==before
    a,b=yaml.load(before,Loader=yaml.BaseLoader),yaml.load(after,Loader=yaml.BaseLoader)
    steps_a=a['jobs']['native_qualification']['steps']
    steps_b=b['jobs']['native_qualification']['steps']
    assert len(steps_a)==len(steps_b)==23
    source_a=[s for s in steps_a if s.get('id')=='source']
    source_b=[s for s in steps_b if s.get('id')=='source']
    assert len(source_a)==len(source_b)==1
    assert source_b[0]['run']=='mkdir "$RUNNER_TEMP/owned-sgd2090-native-ci/formal"\n'+source_a[0]['run']
    restored=copy.deepcopy(b)
    next(s for s in restored['jobs']['native_qualification']['steps'] if s.get('id')=='source')['run']=source_a[0]['run']
    assert restored==a
    shell_count=0
    for workflow in (a,b):
        for item in workflow['jobs']['native_qualification']['steps']:
            if 'run' in item:
                shell=re.sub(r'\$\{\{[^\n]*?\}\}', 'FROZEN_GITHUB_EXPRESSION',item['run'])
                check=subprocess.run(['bash','-n'],input=shell.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
                assert check.returncode==0, (item['name'],check.stderr.decode())
                shell_count+=1
    # Reuse the exact unchanged SOURCE admission expression, not a weaker proxy.
    source_tree=ast.parse(data['source'])
    main_node=next(n for n in source_tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    candidates=[n for n in main_node.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call)
                and isinstance(n.value.func,ast.Name) and n.value.func.id=='need'
                and n.value.args[-1].value=='fresh independent SOURCE output']
    assert len(candidates)==1
    expression=ast.Expression(body=candidates[0].value.args[0])
    code=compile(ast.fix_missing_locations(expression),'<exact-original-SOURCE-output-admission>','eval')
    with tempfile.TemporaryDirectory(prefix='owned2090-parent-fixture-') as temporary:
        root=Path(temporary).resolve(strict=True)
        repository=root/'repo';repository.mkdir()
        ci=root/'owned-sgd2090-native-ci';ci.mkdir()
        output=ci/'formal/source'
        namespace=dict(output=output,repository=repository)
        caught=None
        try:
            eval(code,{},namespace)
        except FileNotFoundError as error:
            caught=type(error).__name__
        assert caught=='FileNotFoundError' and not output.exists()
        command=['mkdir',str(ci/'formal')]
        created=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        assert created.returncode==0 and eval(code,{},namespace) is True and not output.exists()
        refused=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        assert refused.returncode!=0 and not output.exists()
    tree=ast.parse(data['verifier'])
    function=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='initial_inputs')
    verifier_segment=ast.get_source_segment(data['verifier'],function)
    assert "len(expected) == 126 and WORKFLOW not in expected" in verifier_segment
    assert "records[WORKFLOW]" in verifier_segment
    # The already delivered270 has the precise parent creation and needs no delta.
    w270=yaml.load(data['workflow270'],Loader=yaml.BaseLoader)
    source270=[s for job in w270['jobs'].values() for s in job['steps'] if s.get('id')=='source']
    assert len(source270)==1
    assert source270[0]['run'].startswith('mkdir "$RUNNER_TEMP/inherited270-saved2090-ci/formal"\n')
    assert pin(data['workflow270'])['git_blob_sha1']=='0f5251128927615e0f6a0b0b0aac20558568b22d'
    assert pin(data['rawlog'])['git_blob_sha1']=='4f4f7121d2de5cb2b02053564bd698c35d4feaa5'
    assert "FileNotFoundError: [Errno 2] No such file or directory: '/home/runner/work/_temp/owned-sgd2090-native-ci/formal'" in data['rawlog']
    report=dict(schema='heptatorch.owned2090.formal-parent-fix-static.v1',status='PASS_SOURCE_ONLY',
                original_run=49504298857,original_job=152402366620,original_failure_preserved=True,
                before=pin(before),after=pin(after),source=pin(data['source']),verifier=pin(data['verifier']),
                single_line_addition=True,full_inverse_equal=True,workflow_steps=23,
                all_other_YAML_unchanged=True,shell_syntax_checks=shell_count,
                exact_SOURCE_admission_fixture=dict(before='FileNotFoundError',after=True,second_mkdir='refused',SOURCE_output_created=False),
                workflow127_record_dynamic=True,all126_fixed_inputs_unchanged=True,
                inherited270=dict(workflow=pin(data['workflow270']),parent_creation_already_present=True,source_change=False),
                SOURCE_executed=False,cold_executed=False,native_executed=False,Torch_executed=False,
                numeric_qualification=False,original283_Version_gap_closed=False)
    raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
    with args.output.open('xb') as stream:stream.write(raw)
    print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
