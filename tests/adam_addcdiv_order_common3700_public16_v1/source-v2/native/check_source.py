#!/usr/bin/env python3
"""Admit complete new16 observer sources and original gates before any backend execution."""
import argparse,ast,contextlib,copy,hashlib,importlib.util,io,json,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
CASES=dict(bytes=50144,sha256='df2acae232d181da2bf6d40c51de05d15f662c472edfd8ec7fb3fb3910ec1e55')
WIRE=dict(bytes=8001,sha256='718eb838bd5ad27dde5648963e42de51dfbd54ba37b5b205a746a76e797d6151')
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary complete source')
    raw=path.read_bytes();z=path.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'stable complete source')
    need(stat.S_IMODE(a.st_mode)==0o644,'all frozen source modes')
    return raw
def assignment(tree,name):
    rows=[ast.dump(n.value,include_attributes=False) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)]
    need(len(rows)==1,'one complete original literal '+name);return rows[0]
def function(tree,name):
    rows=[ast.dump(n,include_attributes=False) for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name==name]
    need(len(rows)==1,'one complete original function '+name);return rows[0]
def inverse(before,after,record):
    need(pin(before)==record['original'] and pin(after)==record['derived'] and record['complete_original_file_inverse'],'whole derivation endpoints')
    value=before.decode()
    for change in record['changes']:
        need(value.count(change['before'])==change['count'],'entire forward edit multiplicity')
        value=value.replace(change['before'],change['after'])
    need(value.encode()==after,'every complete successor byte reproduced')
    for change in reversed(record['changes']):
        need(value.count(change['after'])==change['count'],'entire inverse edit multiplicity')
        value=value.replace(change['after'],change['before'])
    need(value.encode()==before,'every original byte restored')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated full observer source gate')
    raw=read(HERE/'native-source-manifest.json');manifest=json.loads(raw)
    expected={**manifest['files'],'native-source-manifest.json':pin(raw)}
    paths=list(HERE.rglob('*'))
    need(all(not q.is_symlink() for q in paths) and {q.relative_to(HERE).as_posix() for q in paths if q.is_file()}==set(expected),'complete source population')
    inputs={}
    for name,want in expected.items():
        relative=Path(name);need(not relative.is_absolute() and '..' not in relative.parts,'ordinary relative source member')
        data=read(HERE/relative);need(pin(data)==want,'entire source pin '+name);inputs[name]=data
        if name.endswith('.py'):ast.parse(data,filename=name)
    need(len(inputs)==42,'complete42 current observer-source closure including whole original17')
    inverse(inputs['previous/check_source.py'],inputs['check_source.py'],json.loads(inputs['check_source-inverse.json']))
    records=[]
    for name,basis,proof in (('native.py','basis-native.py','native-inverse.json'),('run_native.py','basis-run_native.py','run_native-inverse.json'),('build_admission.py','basis-build_admission.py','build_admission-inverse.json')):
        record=json.loads(inputs[proof]);inverse(inputs[basis],inputs[name],record)
        old,new=ast.parse(inputs[basis]),ast.parse(inputs[name])
        names=('RESOURCE','SUPERVISOR','LIMITS','BAD') if name=='run_native.py' else (('NATIVE_LIMITS','RESOURCE_LIMITS','BAD','PARENT','COMPILER','LINKER','SUPERVISOR') if name=='build_admission.py' else ('BAD',))
        for label in names:need(assignment(old,label)==assignment(new,label),'whole original literal '+name+'/'+label)
        if name=='build_admission.py':
            for label in ('get','process','terminal','resources','ledger','obj'):need(function(old,label)==function(new,label),'entire original admission predicate '+label)
        records.append(dict(target=name,**{k:record[k] for k in ('original','derived','complete_original_file_inverse')},edits=len(record['changes'])))
    successor_inverses=[]
    for name,proof in (('native.py','native-inverse.json'),('build_admission.py','build_admission-inverse.json')):
        original=json.loads(inputs['previous/'+proof]);current=json.loads(inputs[proof]);count=len(original['changes'])
        need(current['original']==original['original'] and current['changes'][:count]==original['changes'],
             'entire unchanged original derivation remains first in the complete inverse')
        focused=dict(original=pin(inputs['previous/'+name]),derived=pin(inputs[name]),
            changes=current['changes'][count:],complete_original_file_inverse=True)
        inverse(inputs['previous/'+name],inputs[name],focused)
        successor_inverses.append(dict(target=name,original=focused['original'],derived=focused['derived'],
            edits=len(focused['changes']),complete_original_file_inverse=True))
    old_native=ast.parse(inputs['previous/native.py']);new_native=ast.parse(inputs['native.py'])
    for function_node in old_native.body:
        if isinstance(function_node,ast.FunctionDef):
            need(function(old_native,function_node.name)==function(new_native,function_node.name),
                 'whole original observer function unchanged '+function_node.name)
    need(inputs['run_native.py']==inputs['previous/run_native.py'] and
         inputs['public_wire.py']==inputs['previous/public_wire.py'] and
         inputs['cases.json']==inputs['previous/cases.json'],'whole original controller, wire and16 cases unchanged')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    spec=importlib.util.spec_from_file_location('adam_order_whole_previous17_gate',HERE/'previous/check_source.py')
    previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
    old_argv=sys.argv;previous_stdout=io.StringIO();previous_output=a.output.parent/'previous-native-source-admission.json'
    try:
        sys.argv=[str(HERE/'previous/check_source.py'),'--output',str(previous_output)]
        with contextlib.redirect_stdout(previous_stdout):previous.main()
    finally:sys.argv=old_argv
    previous_raw=read(previous_output);previous_report=json.loads(previous_raw)
    need(previous_report['status']=='PASS_COMPLETE_OBSERVER_SOURCES_ONLY' and previous_report['source_files']==17 and
         previous_report['option_sets']==64 and previous_report['F32_option_words']==320 and
         not previous_report['native_executed'] and not previous_report['Torch_executed'],
         'complete original17 source gate actually reexecuted unchanged')
    spec=importlib.util.spec_from_file_location('adam_order_complete_rebinding_controls',HERE/'rebinding_controls.py')
    controls_module=importlib.util.module_from_spec(spec);spec.loader.exec_module(controls_module)
    rebinding_output=a.output.parent/'complete-rebinding-controls.json'
    rebinding_result=controls_module.run()
    rebinding_raw=(json.dumps(rebinding_result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with rebinding_output.open('xb') as stream:stream.write(rebinding_raw)
    need(read(rebinding_output)==rebinding_raw,'complete actual rejection control report bytes')
    need(rebinding_raw==inputs['rebinding-control-report.json'],'all41 fixed complete rebinding rejection results exactly reproduced')
    need(pin(inputs['cases.json'])==CASES,'all untouched new16 mathematical cases')
    need(pin(inputs['public_wire.py'])==WIRE,'entire unchanged ordinary public wire and twelve Tensor fields')
    plan=json.loads(inputs['cases.json'])
    need(plan['expected_case_count']==len(plan['cases'])==16 and plan['expected_cycle_count']==128 and plan['expected_snapshot_count']==3104,'entire declared finite case census')
    need(plan['comparison']==dict(policy='exact_complete_finite_words_and_all_public_metadata',f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True),'original exact signed-zero comparison policy')
    native=ast.parse(inputs['native.py'])
    subset=[n for n in native.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='OPTIONS' for t in n.targets)]
    subset += [n for n in native.body if isinstance(n,ast.FunctionDef) and n.name=='options_words']
    scope={'struct':struct};exec(compile(ast.Module(body=subset,type_ignores=[]),'native-option-function','exec'),scope)
    literal={0.0:0x00000000,0.0625:0x3d800000,0.125:0x3e000000,0.25:0x3e800000,0.5:0x3f000000,0.75:0x3f400000}
    checked=[]
    for case in plan['cases']:
        groups=[dict(params=[],overrides={})]+case['initial_groups']+[g for c in case['cycles'] for g in c.get('add_groups',[])]
        need(len(groups)==4,'four complete default and group option sets per case')
        for i,g in enumerate(groups):
            options=dict(case['defaults'],**g['overrides'])
            expected_words=[literal[options[k]] for k in ('lr','beta1','beta2','eps','weight_decay')]+[int(options['amsgrad']),int(options['maximize']),0]
            words=scope['options_words'](options)
            need(words==expected_words and all(type(v) is int and 0<=v<=0xffffffff for v in words[:5]),'actual complete uint32 option ABI in uint64 carriers')
            checked.append(dict(case=case['name'],group=i,words=[f'{v:016x}' for v in words]))
    need(len(checked)==64,'all64 exact option sets and320 F32 carriers')
    controls=[]
    for label,mutate in [('wrong_observer_word',lambda b:b+b'\n'),('missing_inverse_edit',None)]:
        proof=json.loads(inputs['native-inverse.json']);after=inputs['native.py']
        if mutate:after=mutate(after)
        else:proof['changes'].pop()
        try:inverse(inputs['basis-native.py'],after,proof)
        except ValueError as error:controls.append(dict(name=label,status='REJECTED',error=str(error)))
        else:raise ValueError('corrupt source inverse accepted '+label)
    for name,data in inputs.items():need(read(HERE/name)==data,'every complete source unchanged')
    result=dict(schema='heptatorch.adam3695.public16-native-source-gate.v1',status='PASS_COMPLETE_OBSERVER_SOURCES_ONLY',
        source_files=len(inputs),whole_original_inverses=records,successor_whole_file_inverses=successor_inverses,
        complete_previous_source_gate=pin(previous_raw),complete_previous_source_gate_stdout=pin(previous_stdout.getvalue().encode()),
        complete_rebinding_controls=pin(rebinding_raw),original_limits_and_predicates_unchanged=True,
        whole_original_observer_functions_unchanged=True,actual_cold_image_bound=True,
        option_sets=64,F32_option_words=320,complete_option_rows=checked,cases=16,cycles=128,snapshots=3104,
        negative_controls=controls,inputs={n:pin(b) for n,b in inputs.items()},all_inputs_unchanged=True,
        native_executed=False,Torch_executed=False,numerical_qualification_granted=False,full_pytorch_rewrite_complete=False)
    with a.output.open('x') as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','source_files','option_sets','F32_option_words','cases','cycles','snapshots')}),flush=True)
if __name__=='__main__':main()
