#!/usr/bin/env python3
"""Replay the production committed-input closure before any native CI stage."""
import argparse, ast, hashlib, json, subprocess, textwrap, time, types
from pathlib import Path

NAME='current110_owner_capacity'
TOOLS='tools/current_runtime/'
TEST='tests/'+NAME+'/'
STAGES=('copy112','fixed208','original3043-matching','original3043-canonical')
FIXED_FAILURES={
 'copy112':{'bytes':17828,'sha256':'04ffca348a72723b9910dcc0a57c107d71f1517511729c14cb1e199014e208a1'},
 'fixed208':{'bytes':17836,'sha256':'07c70576c01f58e28ca036de32ef75aaf21296b045300a4d0477673a0482e2c3'},
 'original3043-matching':{'bytes':17962,'sha256':'3b6fbc15544b903a30e348adc42d11a61de763e23383c208b9356002182d7f56'},
 'original3043-canonical':{'bytes':17970,'sha256':'560d27d879feae34909703c16627175d2388fe689604e42e42d9515500e813cf'},
}

def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(value):return {k:value[k]for k in ('bytes','sha256')}
def literal(raw,name):
    return ast.literal_eval(next(n.value for n in ast.parse(raw).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets)))
def bodies(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def module(path,raw):
    value=types.ModuleType('_owner_capacity_frozen_input_'+path.stem);value.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),value.__dict__)
    return value
def inverse(raw):
    q=json.loads(raw);before=q['before']['whole_utf8'].encode();after=q['after']['whole_utf8'].encode()
    need(pin(before)==ident(q['before'])and pin(after)==ident(q['after']),'complete frozen-binding inverse endpoints')
    value=before
    for row in q['steps']:
        at=row['offset'];a=row['removed'].encode();b=row['inserted'].encode()
        need(pin(value)==row['before']and value[at:at+len(a)]==a,'complete forward edit range')
        value=value[:at]+b+value[at+len(a):];need(pin(value)==row['after'],'complete forward intermediate')
    need(value==after,'complete forward endpoint')
    for row in reversed(q['steps']):
        at=row['offset'];a=row['removed'].encode();b=row['inserted'].encode()
        need(pin(value)==row['after']and value[at:at+len(b)]==b,'complete reverse edit range')
        value=value[:at]+a+value[at+len(b):];need(pin(value)==row['before'],'complete reverse intermediate')
    need(value==before,'complete reverse endpoint');return before,after,q

def old_frozen_blocks(raw):
    main=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=='main')
    nodes=[n for n in ast.walk(main)if isinstance(n,ast.If)and ast.unparse(n.test)=="args.stage.startswith('original3043-')"and ast.unparse(n.body[0])=='bind(root / ORIGINAL3043, ORIGINAL3043_PIN)']
    need(len(nodes)==1,'one complete original frozen-input branch')
    result={}
    for name,statements in [('original3043',nodes[0].body),('copy_fixed',nodes[0].orelse)]:
        need(isinstance(statements[-1],ast.Assign)and len(statements[-1].targets)==1 and isinstance(statements[-1].targets[0],ast.Name)and statements[-1].targets[0].id=='command','only subsequent execution command excluded from frozen binding replay')
        result[name]=statements[:-1]
    return result

def verify(repo):
    repo=Path(repo).resolve();started=time.monotonic();driver_path=repo/TOOLS/(NAME+'_ci.py');raw=driver_path.read_bytes()
    assets=json.loads((repo/TEST/'CONTROL_ASSETS.json').read_bytes());C=assets['components']
    need(pin(raw)==C['ci']==assets['files'][TOOLS+NAME+'_ci.py'],'complete driver identity propagated to controls')
    old,new,relation=inverse((repo/TEST/'inverses'/str(NAME+'_ci.py.FROZEN_BINDING_REPAIR_INVERSE.json')).read_bytes())
    need(new==raw and pin(old)=={'bytes':70490,'sha256':'41de699dd29a51d527c5050fd5416356e421dc8253b3c2cf4819c9b1d90986cd'},'complete actual failed driver and installed repair')
    old_functions=bodies(old);new_functions=bodies(new)
    need(set(new_functions)-set(old_functions)=={'bind_committed_input','bind_frozen_family_inputs'}and all(new_functions[n]==b for n,b in old_functions.items()if n!='main'),'all original non-main functions including read/resource/process/machine proof unchanged')
    old_tree=ast.parse(old);new_tree=ast.parse(new);old_main=next(n for n in old_tree.body if isinstance(n,ast.FunctionDef)and n.name=='main')
    old_bind=next(n for n in old_main.body if isinstance(n,ast.FunctionDef)and n.name=='bind');old_lines=old.splitlines(keepends=True)
    old_bind_body=b''.join(old_lines[old_bind.body[0].lineno-1:old_bind.end_lineno])
    exact_shared_bind=('def bind_committed_input(root, head, path, pin, watched, report):\n'+textwrap.indent(textwrap.dedent(old_bind_body.decode()).replace('args.head','head'),'    ')).encode()
    need(new_functions['bind_committed_input']==exact_shared_bind,'entire original committed byte binding body retained with only explicit head parameter')
    def unchanged_top_level(tree):
        return [n for n in tree.body if not(isinstance(n,ast.FunctionDef)and n.name in ('main','bind_committed_input','bind_frozen_family_inputs'))and not(isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id in ('COPY_FIXED_INPUTS_PIN','ORIGINAL3043_INPUTS_PIN')for t in n.targets))]
    need(ast.dump(ast.Module(body=unchanged_top_level(old_tree),type_ignores=[]))==ast.dump(ast.Module(body=unchanged_top_level(new_tree),type_ignores=[])),'all remaining original constants imports declarations and function bodies unchanged')
    original_blocks=old_frozen_blocks(old)
    current=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=='bind_frozen_family_inputs')
    branch=next(n for n in current.body if isinstance(n,ast.If))
    need(ast.dump(ast.Module(body=branch.body,type_ignores=[]))==ast.dump(ast.Module(body=original_blocks['original3043'],type_ignores=[]))and ast.dump(ast.Module(body=branch.orelse,type_ignores=[]))==ast.dump(ast.Module(body=original_blocks['copy_fixed'],type_ignores=[])),'all original frozen binding statements retained exactly')
    D=module(driver_path,raw);OLD=module(driver_path,old)
    head=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(repo),'rev-parse','HEAD'],timeout=10,env={'PATH':'/usr/bin:/bin','LC_ALL':'C'}).decode().strip()
    need(len(head)==40 and all(c in '0123456789abcdef'for c in head),'actual local checkout commit required')
    watched=[];record={'input_files':[]};calls=[]
    def bind(path,expected=None):return D.bind_committed_input(repo,head,path,expected,watched,record)
    for stage in STAGES:
        start=len(record['input_files']);frozen=D.bind_frozen_family_inputs(repo,stage,bind);rows=record['input_files'][start:]
        need(len(rows)==(26 if stage.startswith('original3043-')else 34),'all original controller, frozen declaration and dependent input reads')
        calls.append({'stage':stage,'complete_input_reads':len(rows),'input_paths':[r['commit_path']for r in rows],'population':frozen['population']if 'population'in frozen else frozen['historical'][stage]['count']})
    propagation=[]
    for label,path_name,pin_name,controller_name,component in [('copy_fixed','COPY_FIXED_INPUTS','COPY_FIXED_INPUTS_PIN','COPY_FIXED','copy_fixed_inputs'),('original3043','ORIGINAL3043_INPUTS','ORIGINAL3043_INPUTS_PIN','ORIGINAL3043','original3043_inputs')]:
        value=getattr(D,path_name);input_raw=bind(repo/value);identity=pin(input_raw)
        worker_raw=bind(repo/getattr(D,controller_name),getattr(D,controller_name+'_PIN'))
        need(identity==C[component]==literal(worker_raw,'FROZEN_IDENTITY')and (identity['bytes'],identity['sha256'])==getattr(D,pin_name),'whole frozen identity reaches worker, outer controller and inventory')
        propagation.append({'family':label,'frozen_input':identity,'worker':pin(worker_raw),'outer_identity':list(getattr(D,pin_name))})
    reproduced=[]
    for stage in STAGES:
        fixture_raw=bind(repo/TEST/'second_failure'/stage/'REPORT.json',(FIXED_FAILURES[stage]['bytes'],FIXED_FAILURES[stage]['sha256']));fixture=json.loads(fixture_raw)
        frozen_name='ORIGINAL3043_FROZEN_INPUTS.json'if stage.startswith('original3043-')else'COPY_FIXED_FROZEN_INPUTS.json'
        need(fixture['status']=='FAIL'and fixture['stage']==stage and fixture['head']=='9caf7d8ddfa96e18ae3fb9daf349b9d4138d2c70'and 'process'not in fixture and fixture['error'].splitlines()[-1].endswith('/tests/current110_owner_capacity/'+frozen_name),'exact recorded pre-observer failure')
        statements=original_blocks['original3043'if stage.startswith('original3043-')else'copy_fixed']
        namespace=dict(OLD.__dict__,root=repo,bind=bind)
        try:exec(compile(ast.Module(body=statements,type_ignores=[]),str(driver_path),'exec',dont_inherit=True,optimize=0),namespace)
        except ValueError as error:
            expected='whole input digest differs: '+str(repo/TEST/frozen_name);need(str(error)==expected,'same real production read refusal with actual frozen file');message=str(error)
        else:raise AssertionError('stale original binding unexpectedly accepted')
        reproduced.append({'stage':stage,'original_report':pin(fixture_raw),'original_error':fixture['error'],'replayed_error':message,'observer_started':False})
    for path,before,row in watched:
        after,observed=D.read(path,(row['bytes'],row['sha256']))
        need(before==after and observed=={k:v for k,v in row.items()if k not in ('commit_path','whole_commit_blob_equal','git_blob_sha1')},'all complete watched input bytes and versions unchanged')
    need(all(r['whole_commit_blob_equal']for r in record['input_files']),'all actual reads bound to full commit blobs')
    return {'schema':'heptatorch.owner-capacity.real-frozen-binding-preflight.v1','status':'PASS_COMPLETE_ORIGINAL_FROZEN_BINDING_CLOSURE','checkout_head':head,'production_driver':pin(raw),'calls':calls,'original_binding_reads':sum(r['complete_input_reads']for r in calls),'input_identity_propagation':propagation,'actual_failures_reproduced':reproduced,'reproduced_failure_count':len(reproduced),'all_inputs':record['input_files'],'all_watched_inputs_unchanged':True,'original_commit_binding_body_retained':True,'all_other_original_module_statements_unchanged':True,'native_executed':False,'systemd_executed':False,'new_execution_qualification':None,'scope':'Execute the same production bind_committed_input/read and original frozen declaration closure on all four branches before native CI. No application, resource or native success inferred.','elapsed_seconds':time.monotonic()-started}

def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--repo',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();need(not a.output.exists(),'fresh report');report=verify(a.repo);a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('xb')as f:f.write(enc(report))
    print(json.dumps({'status':report['status'],'original_binding_reads':report['original_binding_reads'],'reproduced_failures':report['reproduced_failure_count'],'native_executed':False},sort_keys=True))
if __name__=='__main__':main()
