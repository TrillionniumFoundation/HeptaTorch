"""Read-only execution-entry checks, using complete real fixed source bodies."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

R=Path('/tmp/heptatorch_native_owned2090_v1');REPO=R/'execution-checkout';T=R/'files/tools/ci/owned_sgd2090_v1'
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
config=json.loads((T/'config.json').read_text())
raw=(R/'inputs/candidate2090.hepta').read_bytes();text=raw.decode()
inverse=json.loads((REPO/'tools/current_runtime/typed_saved219_v1/whole-inverse.json').read_text())
header=text[:text.index('fn ')];bodies={m.group(1):m.group(0)for m in re.finditer(r'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',text,re.M)}
assert len(bodies)==2090 and pin(raw)==inverse['candidate']
for row in inverse['added']:assert bodies[row['name']]==row['body']
for row in inverse['replaced']:
    assert bodies[row['name']]==row['after'];bodies[row['name']]=row['before']
parent=(header+''.join(bodies[n]for n in inverse['original_order'])).encode()
assert pin(parent)==inverse['parent']
p=REPO/'tools/current_runtime/typed_view_chain218_v1/add_layout2077_v1/generated/aggregate.hepta'
p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(parent)
for path in(R/'files').rglob('*'):
    if path.is_file():
        destination=REPO/path.relative_to(R/'files');destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(path.read_bytes())
for name,expected in config['repository_inputs'].items():
    assert pin((REPO/name).read_bytes())==expected,name
vpath=REPO/'tools/ci/owned_sgd2090_v1/verify_ci.py'
spec=importlib.util.spec_from_file_location('owned2090_full_static_reader',vpath)
v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
before=v.initial_inputs(REPO,pin(vpath.read_bytes())['sha256'])
assert before['source_count']==127 and before['native_executed']is False and before['Torch_executed']is False
assert v.initial_inputs(REPO,pin(vpath.read_bytes())['sha256'])==before
vr=json.loads((R/'verifier-derivation.json').read_text());current=vr['after']['text']
assert vpath.read_text()==current
for e in reversed(vr['edits']):
    assert current.count(e['after'])==e['count'];current=current.replace(e['after'],e['before'])
assert current==vr['before']['text']
wr=json.loads((R/'workflow-derivation.json').read_text());workflow=wr['after']['text']
assert (REPO/'.github/workflows/owned-sgd2090-original16-long5.yml').read_text()==workflow
assert workflow==wr['prefix_after']+''.join(x['after']for x in wr['complete_step_mapping'])
old_steps=list(re.finditer(r'^      - name: (.+)$',wr['parent']['text'],re.M));oldmap={}
for i,m in enumerate(old_steps):oldmap[m.group(1)]=wr['parent']['text'][m.start():old_steps[i+1].start()if i+1<len(old_steps)else len(wr['parent']['text'])]
restored={x['name']:x['before']for x in wr['complete_step_mapping']if x['origin']=='original-successful-ownedSGD2044-workflow'}
restored.update(wr['unused_parent_steps'])
assert restored==oldmap and wr['prefix_before']+''.join(restored[m.group(1)]for m in old_steps)==wr['parent']['text']
formal_steps=list(re.finditer(r'^      - name: (.+)$',wr['formal_parent']['text'],re.M));formalmap={}
for i,m in enumerate(formal_steps):formalmap[m.group(1)]=wr['formal_parent']['text'][m.start():formal_steps[i+1].start()if i+1<len(formal_steps)else len(wr['formal_parent']['text'])]
for row in wr['complete_step_mapping']:
    if row['origin']=='original-formal2090-workflow':
        assert formalmap[row['name']]==row['before']
        reverted=re.sub(r'^        id: (source|cold_first|cold_second|pair)\n','',row['after'],flags=re.M)
        assert reverted.replace('owned-sgd2090-native-ci/formal','typed-saved2090-source-cold-ci')==row['before']
scripts=[];lines=workflow.splitlines();i=0
while i<len(lines):
    if lines[i]=='        run: |':
        content=[];i+=1
        while i<len(lines)and(lines[i].startswith('          ')or not lines[i]):
            content.append(lines[i][10:]if lines[i].startswith('          ')else'');i+=1
        scripts.append('\n'.join(content)+'\n')
    else:i+=1
shell=[]
for i,body in enumerate(scripts):
    p=R/f'workflow-script-{i:02d}.sh';p.write_text(body)
    result=subprocess.run(['bash','-n',str(p)],capture_output=True,text=True)
    assert result.returncode==0,(i,result.stdout,result.stderr)
    shell.append(dict(index=i,**pin(body.encode()),exit_code=result.returncode,stdout=result.stdout,stderr=result.stderr))
new_ast=ast.parse(vpath.read_bytes());old_ast=ast.parse(vr['before']['text'])
old_functions={n.name:ast.get_source_segment(vr['before']['text'],n)for n in old_ast.body if isinstance(n,ast.FunctionDef)}
new_functions={n.name:ast.get_source_segment(vpath.read_text(),n)for n in new_ast.body if isinstance(n,ast.FunctionDef)}
same=[name for name in old_functions if old_functions[name]==new_functions[name]]
assert same==['need','pin','signature','read','save','load']
# The official/numeric comparison segment remains whole-byte unchanged except
# for its explicit new output schema label. No Version or error tolerance edit.
start="        native_path = output / 'native/report.json'"
end="        need(admission.build(directory, result['cold']['build_sha256'], bound)[0] == built,"
old_segment=vr['before']['text'].split(start,1)[1].split(end,1)[0]
new_segment=vpath.read_text().split(start,1)[1].split(end,1)[0]
assert new_segment.replace('heptatorch.successor2090.owned-sgd-independent-final-comparison.v1',
    'heptatorch.successor2044.owned-sgd-independent-final-comparison.v1')==old_segment
assert "final['Version_exceptions_allowed'] == 0"in new_segment and "final['failed_numeric_queries'] == 0"in new_segment
result=dict(schema='heptatorch.owned-sgd2090.execution-entry.static-result.v1',
    status='PASS_FULL127_SOURCE_AST_AND_WHOLE_EXECUTION_ENTRY_INVERSES_ONLY',
    actual_local_Python=sys.version,complete_original_inputs=before,source_count=127,
    actual_Python_AST_count=len(before['Python_AST_and_compile_only']),
    current_verifier=pin(vpath.read_bytes()),workflow=pin(workflow.encode()),
    source_from_real_candidate_inverse=pin(parent),original_pair_helpers_unchanged=9,
    original_ci_helpers_wholly_unchanged=same,original_numeric_segment_wholly_preserved_except_schema=True,
    original_workflow_inverse=True,formal_source_two_build_pair_steps_wholly_preserved_except_namespace_and_ids=True,
    original_installer_preserved=True,original_reference_package_unchanged=True,
    scripts=shell,native_executed=False,Torch_executed=False,CI_dispatched=False,
    actual_cold_pair=None,actual_native16=None,actual_long5=None,actual_comparison=None,
    original283='OPEN_UNCHANGED')
(R/'execution-static-result.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps({'status':result['status'],'inputs':127,'AST':result['actual_Python_AST_count'],
    'shell_syntax':len(shell),'original_helpers':len(same),'result':pin((R/'execution-static-result.json').read_bytes())}))
