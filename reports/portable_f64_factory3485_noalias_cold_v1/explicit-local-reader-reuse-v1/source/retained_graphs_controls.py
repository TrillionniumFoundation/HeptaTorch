"""Execute the original and derived complete two-phase comparison blocks on finite fixtures."""
import argparse,ast,hashlib,json,sys,types
from pathlib import Path

def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def module(raw,name):
    result=types.ModuleType(name);exec(compile(raw,name,'exec',dont_inherit=True,optimize=0),result.__dict__);return result
def block(raw,derived):
    tree=ast.parse(raw)
    body=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='bind')
    selected=next(n for n in body.body if isinstance(n,ast.For) and isinstance(n.target,ast.Name) and n.target.id=='phase')
    # Select the exact original two-phase loop, and only the adjacent declared cache statements.
    index=body.body.index(selected);nodes=body.body[index-1:index+2] if derived else [selected]
    if derived:
        need(isinstance(nodes[0],ast.Assign) and isinstance(nodes[2],ast.Delete),'exact cache lifetime statements')
        need(nodes[0].targets[0].id=='canonical_current' and nodes[2].targets[0].id=='canonical_current','cache variable')
    return compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),'complete-original-comparison-block','exec')
def observe(code,custody_raw,root,current,support):
    K=module(custody_raw,'fixed-original-custody');events=[];dumps=[]
    original_read,original_need=K.read,K.need
    def read(path,*a,**k):
        events.append(['read',Path(path).relative_to(root).as_posix()])
        return original_read(path,*a,**k)
    def check(ok,message):
        events.append(['need',bool(ok),message]);return original_need(ok,message)
    def dump(value,*args,**kwargs):
        if value is current:dumps.append([args,kwargs])
        return json.dumps(value,*args,**kwargs)
    K.read,K.need=read,check;K.json=types.SimpleNamespace(dumps=dump,loads=json.loads)
    namespace=dict(K=K,directory=root,current=current,support=support)
    try:
        exec(code,namespace)
        outcome=dict(returned=True)
    except BaseException as error:
        outcome=dict(returned=False,exception_type=type(error).__name__,message=str(error))
    return dict(outcome=outcome,original_reads_and_checks=events,current_serializations=dumps)
def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated active source controls')
    need(not args.output.exists(),'fresh finite source-control output');args.output.mkdir(mode=0o755)
    original=args.binding.read_bytes();source=args.source.read_bytes();custody=args.custody.read_bytes()
    D=module(args.producer.read_bytes(),'explicit-local-reference-derivation')
    changed,proof=D.binding(original);changed_source,source_proof=D.source(source)
    need(D.inverse(changed,original,'binding')[0]==original,'binding whole inverse')
    need(D.inverse(changed_source,source,'source')[0]==source,'source verify whole inverse')
    before_code,after_code=block(original,False),block(changed,True)
    spec=[('equal',{'v':[True,1,1.0,-0.0,'text']},None,None,True),
          ('key-order',{'b':2,'a':1},'source-binding-before.json',b'{"a":1,"b":2}\n',True),
          ('bool-int',{'v':True},'source-binding-before.json',b'{"v":1}\n',False),
          ('int-float',{'v':1},'source-binding-after.json',b'{"v":1.0}\n',False),
          ('signed-zero',{'v':-0.0},'source-replays/after/result.json',b'{"v":0.0}\n',False),
          ('surrogate-equivalence',{'v':'\U00010000'},'source-binding-before.json',b'{"v":"\\ud800\\udc00"}\n',True),
          ('duplicate-key',{'v':1},'source-binding-before.json',b'{"v":1,"v":1}\n',False),
          ('malformed-child',{'v':1},'source-replays/after/result.json',b'{\n',False),
          ('nonfinite-child',{'v':1},'source-replays/before/result.json',b'{"v":NaN}\n',False),
          ('parent-support-difference',{'v':1},'native-support-after.json',b'{}\n',False),
          ('successor-support-difference',{'v':1},'factory3485-support-before.json',b'{}\n',False)]
    rows=[]
    for label,current,changed_path,changed_bytes,want in spec:
        root=args.output/label;root.mkdir(mode=0o755)
        support={'complete_parent_support':{'all_original':True},'successor':{'whole':True}}
        for phase in ('before','after'):
            for path,value in [(f'native-support-{phase}.json',support['complete_parent_support']),
                               (f'factory3485-support-{phase}.json',support),
                               (f'source-binding-{phase}.json',current),(f'source-replays/{phase}/result.json',current)]:
                p=root/path;p.parent.mkdir(parents=True,exist_ok=True)
                raw=changed_bytes if path==changed_path else (json.dumps(value,sort_keys=True,allow_nan=False)+'\n').encode()
                p.write_bytes(raw);p.chmod(0o644)
        old=observe(before_code,custody,root,current,support);new=observe(after_code,custody,root,current,support)
        need(old['outcome']==new['outcome'] and old['outcome']['returned'] is want,'intended same whole outcome: '+label)
        need(old['original_reads_and_checks']==new['original_reads_and_checks'],'complete original physical read/check sequence: '+label)
        if want:need(len(old['current_serializations'])==4 and len(new['current_serializations'])==1,'one complete immutable canonical current')
        rows.append(dict(case=label,original=old,derived=new,expected_accept=want))
    refusals=[]
    for label,func in [('changed-binding',lambda:D.binding(original+b'\n')),('changed-source',lambda:D.source(source+b'\n')),
                       ('inverse-binding-mutation',lambda:D.inverse(changed+b'\n',original,'binding')),
                       ('inverse-source-mutation',lambda:D.inverse(changed_source+b'\n',source,'source'))]:
        try:func()
        except AssertionError as error:refusals.append(dict(case=label,message=str(error)))
        else:raise AssertionError('source mutation accepted: '+label)
    report=dict(schema='heptatorch.noalias3485.local-reader-graph-controls.v1',status='PASS_FINITE_ORIGINAL_COMPARISON_BLOCK_AND_FULL_SOURCE_INVERSES',
                binding=proof,source=source_proof,cases=rows,source_rejections=refusals,
                accepted=sum(r['expected_accept'] for r in rows),rejected=sum(not r['expected_accept'] for r in rows),
                complete_original_comparison_block_executed=True,complete_bind_executed=False,
                complete_source_verify_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
    for name,raw in [('binding.py',changed),('source.py',changed_source),('report.json',(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())]:
        p=args.output/name;p.write_bytes(raw);p.chmod(0o644);need(p.read_bytes()==raw,'whole source-only output')
    print(json.dumps({k:report[k] for k in ('status','accepted','rejected')},sort_keys=True),flush=True)
    return 0
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for n in ('binding','source','custody','producer','output'):parser.add_argument('--'+n,type=Path,required=True)
    return run(parser.parse_args())
if __name__=='__main__':raise SystemExit(main())
