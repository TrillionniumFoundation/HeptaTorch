#!/usr/bin/env python3
"""Strict source-only check for the independent SavedOriginal220 fixed16 reference package."""
import argparse,ast,hashlib,itertools,json,stat,subprocess
from pathlib import Path

def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def dumps(x):return json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n'
def functions(text):
    lines=text.splitlines(keepends=True)
    return {n.name:''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(text).body
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def literal(text,name):
    tree=ast.parse(text)
    for n in tree.body:
        if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets):
            return ast.literal_eval(n.value)
    raise AssertionError(name)
def collect_labels(statements,methods):
    out=[]
    for n in statements:
        if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call):
            call=n.value;f=call.func
            name=f.id if isinstance(f,ast.Name)else f.attr if isinstance(f,ast.Attribute)else None
            if name in methods:out.append(ast.literal_eval(call.args[methods[name]]))
    return out
def branches(statements,methods):
    conditional=[n for n in statements if isinstance(n,ast.If)and 'release_order' in ast.unparse(n.test)]
    need(len(conditional)==1,'one explicit final release-order branch')
    n=conditional[0];index=statements.index(n)
    prefix=collect_labels(statements[:index],methods)
    suffix=collect_labels(statements[index+1:],methods)
    need(not suffix,'no omitted post-release observation')
    return dict(prefix=prefix,saved_last=collect_labels(n.body,methods),
                tensor_last=collect_labels(n.orelse,methods))
def main():
    p=argparse.ArgumentParser()
    for name in ('package','parents','dependencies','candidate','native-core','output'):
        p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    need(not a.output.exists(),'new source-only report')
    read_before={}
    def read(path,expected=None):
        path=path.resolve(strict=True);before=path.stat()
        need(stat.S_ISREG(before.st_mode),'regular input')
        raw=path.read_bytes();after=path.stat()
        need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns,before.st_mode,before.st_nlink)==
             (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns,after.st_mode,after.st_nlink),'stable source read')
        identity=pin(raw)
        if expected is not None:need(identity==expected,('whole source identity',str(path)))
        read_before[str(path)]=(identity,(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns,after.st_mode,after.st_nlink))
        return raw
    parent_raw=read(a.parents)
    need(pin(parent_raw)['git_blob_sha1']=='b4d7e0da3bb1a1fbb37a18c5b7efe1abbbae8141','frozen parent inputs')
    parent=json.loads(parent_raw)
    proof=json.loads(read(a.package/'complete-derivation.json'))
    need(proof['schema']=='heptatorch.saved-original220.reference16.complete-derivation.v1','complete derivation schema')
    files=proof['files'];need(len(files)==9,'exact nine execution sources')
    oldbase='tools/ci/typed_saved219_reference_v1/'
    newbase='tools/ci/typed_saved_original220_reference_v1/'
    original=parent['original_files']
    need(proof['complete_parent_sources']==original,'all nine complete original parent bodies')
    for path,row in files.items():
        need(read(a.package/path,row['pin'])==row['text'].encode(),'whole generated source')
    transitions=[]
    for row in proof['derivations']:
        before=row['before'];after=row['after']
        need(before==original[row['parent_path']]and after==files[row['path']]['text'],'full endpoint text')
        need(pin(before)==row['before_pin']and pin(after)==row['after_pin'],'full endpoint pins')
        text=before
        for edit in row['edits']:
            need(pin(text)==edit['whole_before_pin']and text.count(edit['before'])==edit['count'],'complete forward stage')
            text=text.replace(edit['before'],edit['after'])
            need(pin(text)==edit['whole_after_pin'],'whole forward result')
        need(text==after,'whole forward text')
        for edit in reversed(row['edits']):
            need(pin(text)==edit['whole_after_pin']and len(edit['inverse_offsets'])==edit['count'],'whole inverse stage')
            for at in reversed(edit['inverse_offsets']):
                need(text[at:at+len(edit['after'])]==edit['after'],'exact inverse span')
                text=text[:at]+edit['before']+text[at+len(edit['after']):]
            need(pin(text)==edit['whole_before_pin'],'whole inverse stage bytes')
        need(text==before,'whole inverse text')
        transitions.append(dict(path=row['path'],edits=len(row['edits']),before=row['before_pin'],after=row['after_pin']))
    need(len(transitions)==6,'six complete derived modules/workflow; three exact reused bodies')
    plan_raw=files[newbase+'reference/fixed-inputs.json']['text']
    need(plan_raw==parent['native16_plan']and pin(plan_raw)['git_blob_sha1']=='7b3a0558ca7dbf3780a7c4fa1c77696c9a85224b',
         'entire original native16 recipes, source identity and two release orders')
    plan=json.loads(plan_raw)
    need(plan['case_count']==len(plan['cases'])==16 and set(plan['release_order'])=={r['case_id']for r in plan['cases']},'whole finite plan')
    need(set(plan['release_order'].values())=={'tensor-last','saved-last'},'both actual planned final orders')
    observer=files[newbase+'reference/reference-observer.py']['text']
    reader=files[newbase+'reader/reference_records.py']['text']
    worker=files[newbase+'reference/reference.py']['text']
    collector=files[newbase+'reference/collect.py']['text']
    summary=files[newbase+'reader/summarize_reference.py']['text']
    for name in ('need','snapshot','make_tensor','images','relations','group'):
        need(functions(observer)[name]==functions(original[oldbase+'reference/reference-observer.py'])[name],
             ('whole old observation helper',name))
    for name in ('record','ordinary_absolute','process','validate_snapshot'):
        need(functions(reader)[name]==functions(original[oldbase+'reader/reference_records.py'])[name],
             ('whole old strict reader helper',name))
    for path in ('reference/reference_support.py','reader/reader_support.py'):
        need(files[newbase+path]['text']==original[oldbase+path],'original complete support')
    fields=literal(reader,'FIELDS')
    need(fields==literal(original[oldbase+'reader/reference_records.py'],'FIELDS')and len(fields)==17,'all original17 fields')
    need(literal(observer,'PLAN_SHA')==pin(plan_raw)['sha256']and literal(observer,'PLAN_BYTES')==len(plan_raw.encode()),'observer plan pin')
    need(literal(worker,'OBSERVER_SHA')==pin(observer)['sha256']and literal(worker,'PLAN_SHA')==pin(plan_raw)['sha256'],'whole worker observer and input pins')
    sources=literal(reader,'SOURCES')
    need(sources=={name:(files[newbase+'reference/'+name]['pin']['bytes'],files[newbase+'reference/'+name]['pin']['sha256'])for name in
                  ('collect.py','fixed-inputs.json','reference-observer.py','reference.py','reference_support.py')},'reader binds all five current producer bodies')
    need(literal(reader,'COORDINATORS')==literal(original[oldbase+'reader/reference_records.py'],'COORDINATORS')
         and literal(reader,'PRIVATE_CODE')==literal(original[oldbase+'reader/reference_records.py'],'PRIVATE_CODE'),
         'unmodified complete original custody sources and private Python command')
    observe_node=ast.parse(functions(observer)['observe_one']).body[0]
    nested={n.name:n for n in observe_node.body if isinstance(n,ast.FunctionDef)}
    unpack=nested['unpack']
    need(isinstance(unpack.body[0],ast.Assign)and ast.unparse(unpack.body[0].value)=="owners[saved]._saved_other",
         'raw SavedVariable property is the actual unpack value')
    need(not any(isinstance(n,ast.Attribute)and n.attr=='detach'for n in ast.walk(unpack)),
         'no public unpack detach')
    need(not any(isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=='backward'for n in ast.walk(observe_node)),
         'no hidden backward invocation')
    need('weakref.ref(value)'in functions(observer)['observe_one']and 'del companion,product,owner'in functions(observer)['observe_one'],
         'no extra Python strong keepalive from the source or Mul output')
    need("values.clear();owners.clear();gc.collect()"in functions(observer)['observe_one'], 'final explicit cleanup')
    core=read(a.native_core,dict(bytes=15188,sha256='c966732a07a970a1a6b9b83d44378f3e7f41d20099af47a1138c3058cf0f8328',
                               git_blob_sha1='7ef10fdba05cb9fe695b41dd82517eae9cb2a404')).decode()
    native_tree=ast.parse(core)
    original_run=next(n for n in native_tree.body if isinstance(n,ast.ClassDef)and n.name=='OriginalRun')
    execute=next(n for n in original_run.body if isinstance(n,ast.FunctionDef)and n.name=='execute')
    native_labels=branches(execute.body,dict(observe=0,save=2,unpack=2,drop_saved=1,drop_tensor=1))
    actual_try=next(n for n in observe_node.body if isinstance(n,ast.Try))
    observer_labels=branches(actual_try.body,dict(record=0))
    need(native_labels==observer_labels,'all common lifecycle labels and both branch orders match unchanged native16')
    validate=ast.parse(functions(reader)['validate_observation']).body[0]
    states=next(ast.literal_eval(n.value)for n in validate.body if isinstance(n,ast.Assign)and
                any(isinstance(t,ast.Name)and t.id=='states'for t in n.targets))
    addstates=next(n.value for n in validate.body if isinstance(n,ast.AugAssign)and isinstance(n.target,ast.Name)and n.target.id=='states')
    need(isinstance(addstates,ast.IfExp),'explicit finite role table final-order selection')
    expected_counts=dict(cases=16,checkpoints=0,snapshots=0,fields=0,relationships=0,relationship_fields=0,saved_events=128,public_accesses=80)
    for row in plan['cases']:
        order=plan['release_order'][row['case_id']]
        finish=ast.literal_eval(addstates.body if order=='saved-last'else addstates.orelse)
        allstates=states+finish
        need([s[0]for s in allstates]==native_labels['prefix']+native_labels['saved_last'if order=='saved-last'else'tensor_last'],
             'complete reader checkpoint schedule matches original native')
        expected_counts['checkpoints']+=len(allstates)
        expected_counts['snapshots']+=sum(len(s[1])for s in allstates)
        expected_counts['relationships']+=sum(len(list(itertools.combinations(s[1],2)))for s in allstates)
    expected_counts['fields']=17*expected_counts['snapshots']
    expected_counts['relationship_fields']=4*expected_counts['relationships']
    need(expected_counts==dict(cases=16,checkpoints=304,snapshots=392,fields=6664,relationships=160,
                              relationship_fields=640,saved_events=128,public_accesses=80),'derived plan denominator, not an actual result')
    workflow_path='.github/workflows/typed-saved-original220-reference.yml'
    workflow=files[workflow_path]['text'];lines=workflow.splitlines()
    expected_line=next(l for l in lines if l.startswith('          expected = '))
    expected=ast.literal_eval(expected_line.split(' = ',1)[1])
    need(len(expected)==20,'whole 20-input workflow scope')
    before_lines=workflow.split('  workflow_dispatch:',1)[0].splitlines()
    paths=[l.strip()[2:]for l in before_lines if l.startswith('      - ')]
    need(set(paths)==set(expected)|{workflow_path}and len(paths)==21,'all exact input/self triggers, no unrelated broad trigger')
    need('branches: [codex/hia-native-20261210-closure]'in workflow and 'cancel-in-progress: false'in workflow,
         'actual publication branch and original no-cancellation behavior')
    need('runs-on: ubuntu-24.04'in workflow and 'timeout-minutes: 180'in workflow,
         'original runner and job wallclock limit')
    need('d23441a48e516b6c34aea4fa41551a30e30af803'in workflow
         and 'ea165f8d65b6e75b540449e92b4886f43607fa02'in workflow,
         'unchanged exact checkout/upload actions')
    actual_inputs={};python_modules=0
    for path,(size,digest)in expected.items():
        if path in files:raw=read(a.package/path)
        elif path=='tools/current_runtime/typed_saved_original220_v1/aggregate.hepta':raw=read(a.candidate,parent['candidate'])
        else:raw=read(a.dependencies/path,parent['reference_dependencies'][path])
        need(len(raw)==size and hashlib.sha256(raw).hexdigest()==digest,('workflow full input',path))
        actual_inputs[path]=pin(raw)
        if path.endswith('.py'):ast.parse(raw,filename=path);python_modules+=1
        elif path.endswith('.json'):json.loads(raw)
    need(python_modules==14,'same complete Python AST population including unchanged dependencies')
    runs=[];index=0
    while index<len(lines):
        if lines[index]=='        run: |':
            block=[];index+=1
            while index<len(lines)and (not lines[index].strip()or lines[index].startswith('          ')):
                block.append(lines[index][10:]if lines[index].startswith('          ')else '')
                index+=1
            text='\n'.join(block)+'\n'
            result=subprocess.run(['bash','-n'],input=text.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
            need(result.returncode==0,('whole captured shell syntax',result.stderr.decode(errors='replace')))
            runs.append(dict(identity=pin(text),exit_code=result.returncode,stdout_hex=result.stdout.hex(),stderr_hex=result.stderr.hex()))
        else:index+=1
    start=workflow.index("          python3.12 -I -S -B - <<'PY'\n")+len("          python3.12 -I -S -B - <<'PY'\n")
    end=workflow.index('\n          PY',start)
    inline='\n'.join(line[10:]for line in workflow[start:end].splitlines())+'\n'
    ast.parse(inline)
    need(collector.count('process.execute(command, destination, 900, cwd=repository)')==1
         and 'fcntl.flock(lock, fcntl.LOCK_EX)'in collector
         and 'wheel_members"] == 12567'in collector,'original900s supervisor, lock and whole12567 custody')
    need('before == after'in collector and 'source_inventory =='in collector and 'coordinator_inventory =='in collector,
         'entire installation and all executed source bytes rechecked')
    need('original_line_utf8=raw.decode' in summary and 'if failures:raise SystemExit(1)'in summary,
         'original lines and errors retained through finalized summaries')
    for path,(wanted,st)in read_before.items():
        pth=Path(path);now=pth.stat()
        need(pin(pth.read_bytes())==wanted and
             (now.st_dev,now.st_ino,now.st_size,now.st_mtime_ns,now.st_ctime_ns,now.st_mode,now.st_nlink)==st,'all input files unchanged through static check')
    report=dict(schema='heptatorch.saved-original220.reference16.source-only-check.v1',
        status='PASS_COMPLETE_SOURCE_AND_LIFECYCLE_BINDING_ONLY',
        files={p:r['pin']for p,r in files.items()},whole_inverses=transitions,
        original16_plan=pin(plan_raw),planned_denominator_only=expected_counts,
        original_native_core=pin(core),lifecycle_labels=native_labels,
        original_observation_helpers=proof['unchanged_helpers']['observer'],
        original_reader_helpers=proof['unchanged_helpers']['reader'],
        all17_fields=list(fields),same_direction_relation_fields=['same_tensor','same_storage','left_version','right_version'],
        source_inputs=actual_inputs,source_input_count=len(actual_inputs),Python_AST=14,
        inline_Python_AST=1,shell_syntax=runs,workflow_steps=sum(l.startswith('      - name:')for l in lines),
        complete_original_private_custody=True,original219_unchanged=True,public_unpack_detach=False,
        raw_TensorImpl_and_Python_identity_observed_not_predicted=True,
        actual_oracle=None,actual_comparison=None,Torch_imported=False,native_executed=False,
        compiler_executed=False,does_not_claim_autograd_metadata_restoration=True)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x')as f:f.write(dumps(report))
    print(dumps(dict(status=report['status'],production_files=len(files),source_inputs=20,Python_AST=14,
                     shell_syntax=len(runs),workflow_steps=report['workflow_steps'],result=pin(dumps(report)))),end='')
if __name__=='__main__':main()
