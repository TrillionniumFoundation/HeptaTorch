#!/usr/bin/env python3
"""Replay two actual CI failures at their production guards; never execute native or systemd."""
import argparse, ast, contextlib, copy, hashlib, io, json, shlex, sys, time, types
from pathlib import Path

NAME='current110_owner_capacity'
TOOLS='tools/current_runtime/'
TEST='tests/'+NAME+'/'
MESSAGE='fixed canonical compact8 source and original14 limits'
OLD_ORIGIN={'bytes':42712,'sha256':'b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c'}
NEW_ORIGIN={'bytes':23305,'sha256':'75e0894da68bb939a41187b8dec61cf6292f7266b4269613c3ba585f04e307fb'}
FIXED={
 'FAILED_MACHINE_REPORT.json':{'bytes':2292,'sha256':'6f4e563199b93dac04c3db62698d2d066716a2fe669b925f891d59cf69af5d3b'},
 'ACTUAL_PRIVATE_PROFILE.json':{'bytes':23296,'sha256':'d4db293a66c63a92904fab1e4755287cb91eca7757db823a7952d818ed0c012b'},
 'ACTUAL_SOURCE_INDEX.json':NEW_ORIGIN,
}

def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(row):return {k:row[k]for k in ('bytes','sha256')}
def bodies(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def literal(raw,name):
    return ast.literal_eval(next(n.value for n in ast.parse(raw).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets)))
def inverse(raw):
    q=json.loads(raw);before=q['before']['whole_utf8'].encode();after=q['after']['whole_utf8'].encode()
    need(pin(before)==ident(q['before'])and pin(after)==ident(q['after']),'complete exact repair endpoints')
    value=before
    for s in q['steps']:
        at=s['offset'];a=s['removed'].encode();b=s['inserted'].encode()
        need(pin(value)==s['before']and value[at:at+len(a)]==a,'whole repair forward interval')
        value=value[:at]+b+value[at+len(a):];need(pin(value)==s['after'],'whole repair forward identity')
    need(value==after,'whole repair forward endpoint')
    for s in reversed(q['steps']):
        at=s['offset'];a=s['removed'].encode();b=s['inserted'].encode()
        need(pin(value)==s['after']and value[at:at+len(b)]==b,'whole repair reverse interval')
        value=value[:at]+a+value[at+len(b):];need(pin(value)==s['before'],'whole repair reverse identity')
    need(value==before,'whole repair original recovered')
    return before,after,q
def guard(raw):
    nodes=[n for n in ast.walk(ast.parse(raw))if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)
           and isinstance(n.value.func,ast.Name)and n.value.func.id=='need'and len(n.value.args)==2
           and isinstance(n.value.args[1],ast.Constant)and n.value.args[1].value==MESSAGE]
    need(len(nodes)==1,'one exact production machine guard')
    return compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),'<exact-production-machine-origin-guard>','exec',dont_inherit=True,optimize=0)
def apply_guard(code,profile,profile_pin,limits,entry_pin=None):
    env={'need':need,'profile':profile,'E':types.SimpleNamespace(EXPECTED_PROFILE=entry_pin or profile_pin),
         'EXPECTED_PROFILE':profile_pin,'EXPECTED_LIMITS':limits}
    exec(code,env)
def denied(fn,message):
    try:fn()
    except AssertionError as e:
        need(str(e)==message,'unchanged exact production refusal');return str(e)
    raise AssertionError('missing exact rejection')

def collector_parser(raw):
    node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=='main')
    body=[]
    for statement in node.body:
        body.append(statement)
        if isinstance(statement,ast.Assign)and any(isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=='parse_args' for n in ast.walk(statement)):break
    need(body and isinstance(body[-1],ast.Assign),'actual collector parser prefix ends at parse_args')
    need(not any(isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr in ('mkdir','read_bytes','open','write_bytes','run','Popen') for s in body for n in ast.walk(s)),'parser-only prefix has no I/O or processes')
    return compile(ast.fix_missing_locations(ast.Module(body=body,type_ignores=[])),'<exact-production-collector-parser>','exec',dont_inherit=True,optimize=0)
def parser_call(code,argv):
    env={'argparse':argparse,'Path':Path,'argv':argv};stream=io.StringIO()
    try:
        with contextlib.redirect_stderr(stream):exec(code,env)
    except SystemExit as e:return {'exit':e.code,'stderr':stream.getvalue()}
    return {'exit':0,'stderr':stream.getvalue(),'args':vars(env['args'])}
def collector_command(workflow):
    steps=workflow['jobs']['owner_capacity']['steps']
    matches=[s for s in steps if NAME+'_collect.py' in s.get('run','')]
    need(len(matches)==1,'one retained always collector')
    lines=[s for s in matches[0]['run'].splitlines()if NAME+'_collect.py' in s]
    need(len(lines)==1,'one exact collector command line')
    tokens=shlex.split(lines[0]);at=next(i for i,t in enumerate(tokens)if t.endswith(NAME+'_collect.py'))
    values={'$CURRENT110_CI_ROOT':'/tmp/heptatorch-current110-owner-capacity-52917293421-1',
            '$GITHUB_WORKSPACE':'/home/runner/work/HeptaTorch/HeptaTorch','$GITHUB_SHA':'90ed9393278ad7eef86926748245cae80efd1c93',
            '$GITHUB_RUN_ID':'52917293421','$GITHUB_RUN_ATTEMPT':'1','$GITHUB_JOB':'owner_capacity'}
    return [values.get(t,t)for t in tokens[at+1:]]

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();repo=args.repo.resolve();need(not args.output.exists()and not args.output.is_symlink(),'create-only regression report')
    start=time.monotonic();rows={};checks=[]
    def read(name):
        raw=(repo/name).read_bytes();rows[name]=pin(raw);return raw
    fixture={}
    for name,expected in FIXED.items():
        raw=read(TEST+'actual_failure/'+name);need(pin(raw)==expected,'exact immutable actual failure input '+name);fixture[name]=json.loads(raw)
    failed=fixture['FAILED_MACHINE_REPORT.json'];profile=fixture['ACTUAL_PRIVATE_PROFILE.json']
    need(failed['status']=='FAIL_DIAGNOSTIC_MACHINE_READBACK'and failed['units_decoded']==0
         and failed['error']=={'type':'AssertionError','text':MESSAGE},'recorded original machine failure occurred before decode')
    need(profile['source_origin_index']==NEW_ORIGIN,'actual prepared source index identity')
    machine_path=TOOLS+NAME+'_machine64.py';old,new,q=inverse(read(TEST+'inverses/'+NAME+'_machine64.py.ACTUAL_MACHINE_ORIGIN_REPAIR_INVERSE.json'))
    need(new==read(machine_path)and len(q['steps'])==1,'one exact machine source edit')
    removed=('profile["source_origin_index"] == '+json.dumps(OLD_ORIGIN)).encode();inserted=('profile["source_origin_index"] == '+json.dumps(NEW_ORIGIN)).encode()
    need(old.count(removed)==1 and old.replace(removed,inserted)==new,'only exact source-origin identity changed')
    need(bodies(old)==bodies(new),'all original machine function and class bodies unchanged')
    need(read(TOOLS+NAME+'/EXPECTED_PROFILE.json')==read(TEST+'actual_failure/ACTUAL_PRIVATE_PROFILE.json')
         and read(TOOLS+NAME+'/EXPECTED_SOURCE_INDEX.json')==read(TEST+'actual_failure/ACTUAL_SOURCE_INDEX.json'),'actual and expected whole source inputs identical')
    profile_pin=literal(new,'EXPECTED_PROFILE');limits=literal(new,'EXPECTED_LIMITS')
    need(pin(read(TEST+'actual_failure/ACTUAL_PRIVATE_PROFILE.json'))==profile_pin and len(limits)==14
         and limits['image_bytes']==16777216,'full private profile and all14 original limits')
    old_guard=guard(old);new_guard=guard(new)
    denied(lambda:apply_guard(old_guard,profile,profile_pin,limits),MESSAGE)
    apply_guard(new_guard,profile,profile_pin,limits)
    checks.append({'name':'actual_machine_origin_failure_reproduced_and_precisely_repaired','passed':True,'original_error':failed['error'],'original_units_decoded':0,'original_definition_count':len(bodies(old))})
    negatives=[]
    for label,change in [
       ('old_canonical_origin',lambda p:p.update(source_origin_index=OLD_ORIGIN)),
       ('origin_length',lambda p:p['source_origin_index'].update(bytes=NEW_ORIGIN['bytes']+1)),
       ('origin_sha256',lambda p:p['source_origin_index'].update(sha256='0'*64)),
       ('origin_extra_field',lambda p:p['source_origin_index'].update(extra=True)),
    ]:
        bad=copy.deepcopy(profile);change(bad);denied(lambda:apply_guard(new_guard,bad,profile_pin,limits),MESSAGE);negatives.append(label)
    for key in profile['source_counts']:
        bad=copy.deepcopy(profile);bad['source_counts'][key]+=1;denied(lambda:apply_guard(new_guard,bad,profile_pin,limits),MESSAGE);negatives.append('source_count_'+key)
    for key in limits:
        bad=copy.deepcopy(profile);bad['original14_limits'][key]+=1;denied(lambda:apply_guard(new_guard,bad,profile_pin,limits),MESSAGE);negatives.append('limit_'+key)
    denied(lambda:apply_guard(new_guard,profile,profile_pin,limits,dict(profile_pin,sha256='0'*64)),MESSAGE);negatives.append('entry_profile_pin')
    checks.append({'name':'retained_exact_machine_source_profile_and_limit_refusals','passed':True,'count':len(negatives),'cases':negatives})
    assets=json.loads(read(TEST+'CONTROL_ASSETS.json'));C=assets['components']
    admission=read(TOOLS+NAME+'/CI_ADMISSION.py');driver=read(TOOLS+NAME+'_ci.py')
    need(C['machine']==pin(new)==literal(admission,'CI_CONTROLLER_PINS')['machine'],'new complete machine reaches shared admission')
    machine_literals=[n for n in ast.walk(ast.parse(driver))if isinstance(n,ast.Constant)and n.value==pin(new)['sha256']]
    need(machine_literals,'new complete machine reaches outer driver')
    need(C['admission']==pin(admission),'whole shared admission identity')
    checks.append({'name':'new_machine_and_shared_admission_identity_closure','passed':True,'machine':pin(new),'admission':pin(admission)})
    wf_path='.github/workflows/current110-owner-capacity.yml'
    oldwf,newwf,wq=inverse(read(TEST+'inverses/current110-owner-capacity.yml.ACTUAL_MACHINE_ORIGIN_REPAIR_INVERSE.json'))
    need(newwf==read(wf_path),'exact new workflow bytes');oldobj=json.loads(oldwf);newobj=json.loads(newwf)
    reconstruct=copy.deepcopy(newobj)
    for oldstep,newstep in zip(oldobj['jobs']['owner_capacity']['steps'],reconstruct['jobs']['owner_capacity']['steps']):
        if oldstep.get('id')=='preflight' or NAME+'_collect.py' in oldstep.get('run',''):newstep['run']=oldstep['run']
    need(reconstruct==oldobj,'all original stage commands resources dependencies and upload retained')
    oldpre=next(s for s in oldobj['jobs']['owner_capacity']['steps']if s.get('id')=='preflight')['run']
    newpre=next(s for s in newobj['jobs']['owner_capacity']['steps']if s.get('id')=='preflight')['run']
    need(newpre.startswith(oldpre)and newpre[len(oldpre):].count('test_machine_origin.py')==1,'original complete preflight retained before new regression')
    collector=read(TOOLS+NAME+'_collect.py');code=collector_parser(collector)
    oldargv=collector_command(oldobj);newargv=collector_command(newobj)
    before=parser_call(code,oldargv);after=parser_call(code,newargv)
    need(before['exit']==2 and 'required: --repo' in before['stderr'],'actual collector argparse failure reproduced')
    need(after['exit']==0 and str(after['args']['repo'])=='/home/runner/work/HeptaTorch/HeptaTorch','exact explicit repository argument admitted')
    omit=newargv.copy();i=omit.index('--repo');del omit[i:i+2]
    abbreviated=[('--rep'if x=='--repo'else x)for x in newargv]
    for label,argv,fragment in [('missing_repo',omit,'required: --repo'),('abbreviated_repo',abbreviated,'required: --repo'),('unexpected_argument',newargv+['--unknown','x'],'unrecognized arguments')]:
        result=parser_call(code,argv);need(result['exit']==2 and fragment in result['stderr'],'exact collector refusal '+label)
    checks.append({'name':'actual_collector_missing_repo_reproduced_and_fixed','passed':True,'original_exit':before['exit'],'original_stderr':before['stderr'],'positive_parser_only':True,'negative_cases':3,'collector_body_unchanged':True})
    report={'schema':'heptatorch.owner-capacity.actual-machine-origin-and-collector-regressions.v1','status':'PASS_ACTUAL_FAILURE_GUARDS_AND_PIN_PROPAGATION',
       'original_run':52917293421,'original_job':163828774064,'checks':checks,'check_groups':len(checks),
       'negative_cases':len(negatives)+3,'all_inputs':rows,'elapsed_seconds':time.monotonic()-start,
       'scope':'Execute the exact production machine guard and collector argparse prefix using complete original failure inputs. No filesystem collector, native, machine decoder or systemd execution.',
       'native_executed':False,'machine64_executed':False,'actual_ci_qualification':None,'canonical_profile_modified':False}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('xb')as f:f.write(enc(report))
    print(json.dumps({'status':report['status'],'check_groups':len(checks),'negative_cases':report['negative_cases'],'native_executed':False},sort_keys=True))

if __name__=='__main__':main()
