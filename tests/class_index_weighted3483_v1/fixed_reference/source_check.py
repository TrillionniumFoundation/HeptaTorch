"""Freeze all weighted inputs and retain complete fixed-reference custody contracts."""
import argparse, ast, contextlib, hashlib, io, json, math, stat, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent

def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary complete source')
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable full source')
    return raw
def previous(files):
    old={name[len('original-'):]:raw for name,raw in files.items() if name.startswith('original-')}
    index=json.loads(old['source-index.json'])
    need(len(index['files'])==13 and set(old)==set(index['files'])|{'source-index.json'},'entire original fourteen-file reference package')
    for name,want in index['files'].items():need(pin(old[name])==want,'entire original reference source '+name)
    ns={'__file__':str(HERE/'original-source_check.py'),'__name__':'weighted_original_reference_source_gate'}
    exec(compile(old['source_check.py'],'complete-original-reference-source-gate','exec'),ns)
    return old,ns
def validate(files):
    old,O=previous(files)
    original=O['validate'](old)
    derivation=json.loads(files['whole-reference-inverses.json'])
    need(derivation['schema']=='heptatorch.class-index-weighted.whole-reference-inverses.v1' and set(derivation['files'])=={'driver.py','run.py','collect.py'},'all three full reference inverses')
    for name,row in derivation['files'].items():O['inverse'](old[name],files[name],row)
    need(files['observer.py']==old['observer.py'] and pin(files['observer.py'])==derivation['original_observer_unchanged'],'whole original fourteen-field observer unchanged')
    def functions(raw):
        text=raw.decode();return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
    a,b=functions(old['collect.py']),functions(files['collect.py'])
    need(all(a[n]==b[n] for n in ('audit','pin','need','f32','frombits')),'whole original worker anti-process audit and scalar helpers')
    a,b=functions(old['run.py']),functions(files['run.py'])
    need(all(a[n]==b[n] for n in ('need','pin','load')),'whole original custody coordinator helpers')
    capture=io.StringIO()
    with contextlib.redirect_stdout(capture):exec(compile(files['make_cases.py'],'complete-weighted-input-generator','exec'),{'__name__':'weighted_raw_input_generation'})
    need(capture.getvalue().encode()==files['cases.json'],'all frozen weighted raw input bytes regenerated')
    plan=json.loads(files['cases.json'])
    need(plan['schema']=='heptatorch.class-index-weighted.normal-reference-cases.v1' and plan['expected_case_count']==len(plan['cases'])==len({x['name'] for x in plan['cases']})==96,'complete96 unique normal cases')
    need(plan['expected_cycle_count']==sum(x['cycles'] for x in plan['cases'])==192 and plan['expected_snapshot_count']==1602,'complete predeclared normal observations')
    need(plan['original_tensor_fields']==original['original_tensor_fields'] and len(plan['original_tensor_fields'])==14,'all original fourteen fields')
    need(plan['original203_recollected'] is False and plan['expected_outputs_computed'] is False,'independent new inputs without redoing old reference or computing expected output')
    for case in plan['cases']:
        need(case['entry']=='weighted_version2' and case['kernel'] in ('nll','ce') and case['reduction'] in (0,1,2),'normal weighted public API')
        need(case['lifecycle']=='normal' and case['expect_forward_error'] is False and case['expect_backward_error'] is False and case['cycles']==2,'no new error-lifecycle cases')
        need(case['grad_mode'] in ('none','prezero','clear_after_first'),'normal initial and accumulated gradient state')
        fixture=plan['fixtures'][case['fixture']]
        shape=fixture['input']['shape'];need(len(shape) in (1,2) and shape[-1]>0,'declared F32 input domain')
        need(fixture['weight']['shape']==[shape[-1]] and fixture['weight']['dtype']==0 and fixture['weight']['requires']==0,'class weights without weight differentiation')
        need(fixture['target']['dtype']==2 and fixture['target']['requires']==0,'original I64 labels')
        need(-(1<<63)<=fixture['ignore_index']<(1<<63),'complete signed ignore index')
        seed_shape=[shape[0]] if len(shape)==2 and case['reduction']==0 else []
        need(case['seed']['shape']==seed_shape,'complete original VJP seed shape')
        for value in (fixture['input'],fixture['target'],fixture['weight'],case['seed']):
            width={0:4,2:8}[value['dtype']];raw=bytes.fromhex(value['raw_hex'])
            count=value['storage_count'] if 'strides' in value else math.prod(value['shape'])
            need(len(raw)==count*width,'all raw physical typed input bytes')
            if 'strides' in value:
                need(len(value['shape'])==len(value['strides']) and all(n>=0 for n in value['shape']+value['strides']) and value['offset']>=0,'ordinary complete view geometry')
                if math.prod(value['shape']):need(value['offset']+sum((n-1)*s for n,s in zip(value['shape'],value['strides']))<count,'whole physical weight view extent')
    return plan
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated weighted source gate')
    parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--report',type=Path,required=True);a=parser.parse_args()
    raw=read(HERE/'source-index.json');index=json.loads(raw)
    need(index['schema']=='heptatorch.class-index-weighted.fixed-reference-source-index.v1','weighted source index')
    need(set(index['files'])|{'source-index.json'}=={p.name for p in HERE.iterdir()},'complete flat source closure')
    files={n:read(HERE/n) for n in index['files']}
    for name,body in files.items():
        need(pin(body)==index['files'][name],'whole source pin '+name)
        if name.endswith('.py'):ast.parse(body)
    plan=validate(files);old,O=previous(files);controls=[]
    tree=ast.parse(old['source_check.py']);main_node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    tests=next(ast.literal_eval(n.value) for n in main_node.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='tests' for t in n.targets))
    for name,before,after in tests:
        bad=dict(old);need(before in bad[name],'whole original corruption target');bad[name]=bad[name].replace(before,after,1)
        try:O['validate'](bad)
        except (ValueError,AssertionError):controls.append(dict(scope='original',file=name,status='REJECTED'))
        else:raise ValueError('original source corruption admitted')
    tests=[('run.py',b'fcntl.flock(lock,fcntl.LOCK_EX)',b'pass'),
           ('run.py',b'after=custody.verify(a.environment,a.environment_sha256)',b'after={}'),
           ('run.py',b'process.execute(command,directory,1200',b'process.execute(command,directory,1199'),
           ('collect.py',b'need(O.main()==0,"actual unchanged eleven predicates")',b'pass'),
           ('collect.py',b'sys.addaudithook(audit)',b'pass'),
           ('observer.py',b'"torch.int64": 2',b'"torch.int64": 0'),
           ('cases.json',b'"expected_case_count": 96',b'"expected_case_count": 95'),
           ('driver.py',b'y=operation(x,target,weight=weight,reduction=',b'y=operation(x,target,weight=None,reduction=')]
    for name,before,after in tests:
        bad=dict(files);need(before in bad[name],'real weighted source corruption');bad[name]=bad[name].replace(before,after,1)
        try:validate(bad)
        except (ValueError,AssertionError):controls.append(dict(scope='weighted',file=name,status='REJECTED'))
        else:raise ValueError('weighted source corruption admitted')
    need(len(controls)==15 and read(HERE/'source-index.json')==raw and all(read(HERE/n)==b for n,b in files.items()),'all original7/new8 rejection controls and whole input reread')
    report=dict(schema='heptatorch.class-index-weighted.fixed-reference-source.v1',status='PASS_COMPLETE_WEIGHTED_REFERENCE_SOURCE_ONLY',
                inputs={n:pin(b) for n,b in files.items()},source_index=pin(raw),cases=96,cycles=192,snapshots=1602,
                whole_reference_inverses=3,original_three_full_inverses_reexecuted=True,original_source_controls_reexecuted=7,
                complete_original_observer_fields=plan['original_tensor_fields'],negative_controls=controls,
                Torch_executed=False,native_executed=False,original203_recollected=False)
    with a.report.open('x') as stream:stream.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','cases','cycles','snapshots')}),flush=True)
if __name__=='__main__':main()
