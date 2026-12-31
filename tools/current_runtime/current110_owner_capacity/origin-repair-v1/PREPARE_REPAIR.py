#!/usr/bin/env python3
"""Create an isolated, fully reversible repair of two observed CI binding failures."""
import argparse, ast, copy, hashlib, json
from pathlib import Path

NAME = 'current110_owner_capacity'
TOOLS = 'tools/current_runtime/'
CONTROLS = TOOLS + NAME + '/'
TEST = 'tests/' + NAME + '/'
WORKFLOW = '.github/workflows/current110-owner-capacity.yml'
OLD_ORIGIN = {'bytes':42712,'sha256':'b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c'}
NEW_ORIGIN = {'bytes':23305,'sha256':'75e0894da68bb939a41187b8dec61cf6292f7266b4269613c3ba585f04e307fb'}

def need(ok, message):
    if not ok: raise AssertionError(message)

def pin(raw): return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value): return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(row): return {k:row[k] for k in ('bytes','sha256')}

def inverse(target, before, changes):
    value=before; steps=[]
    for at,removed,inserted in changes:
        need(value[at:at+len(removed)]==removed,'exact recorded edit range '+target)
        after=value[:at]+inserted+value[at+len(removed):]
        steps.append({'offset':at,'removed':removed.decode(),'inserted':inserted.decode(),'before':pin(value),'after':pin(after)})
        value=after
    reverse=value
    for s in reversed(steps):
        at=s['offset'];a=s['removed'].encode();b=s['inserted'].encode()
        need(pin(reverse)==s['after'] and reverse[at:at+len(b)]==b,'whole inverse intermediate')
        reverse=reverse[:at]+a+reverse[at+len(b):]
        need(pin(reverse)==s['before'],'whole inverse preceding identity')
    need(reverse==before,'whole original recovered')
    return value,{'schema':'heptatorch.owner-capacity.actual-machine-origin-repair.whole-source-inverse.v1',
        'target':target,'before':dict(pin(before),whole_utf8=before.decode()),
        'after':dict(pin(value),whole_utf8=value.decode()),'steps':steps,
        'whole_forward_equal':True,'whole_inverse_equal':True}

def one(raw, removed, inserted):
    need(raw.count(removed)==1,'one exact edit span')
    return [(raw.index(removed),removed,inserted)]

def function_bodies(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--original',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--regression',type=Path,required=True)
    parser.add_argument('--actual',type=Path,required=True)
    args=parser.parse_args()
    need(not args.output.exists() and not args.output.is_symlink(),'create-only repaired installation')
    original={str(p.relative_to(args.original)):p.read_bytes() for p in args.original.rglob('*') if p.is_file()}
    need(len(original)==63,'complete original63 installed files')
    assets=json.loads(original[TEST+'CONTROL_ASSETS.json'])
    for name,row in assets['files'].items():need(pin(original[name])==row,'original installed whole identity '+name)
    need(pin(original[TOOLS+NAME+'_machine64.py'])=={'bytes':42282,'sha256':'1bcbba5deeecea1a354e94b40b4ab2a464ff6159914b56c312901d088da892bd'},'actual failed machine controller')
    need(pin(original[WORKFLOW])=={'bytes':20622,'sha256':'ace5d8fe671de7e2f0ecca3d3fd0e073d69857a0ba6afa9c621c1a9546cbd691'},'actual failed workflow')
    files=dict(original);changes=[];pin_pairs=[]
    def commit(name,edits):
        before=files[name];after,q=inverse(name,before,edits)
        need(after!=before,'nonempty repair '+name)
        files[name]=after
        invname=TEST+'inverses/'+Path(name).name+'.ACTUAL_MACHINE_ORIGIN_REPAIR_INVERSE.json'
        need(invname not in files,'new unique whole inverse')
        files[invname]=enc(q);changes.append({'target':name,'before':pin(before),'after':pin(after),'inverse':invname,'steps':len(q['steps'])})
        pin_pairs.append((pin(before),pin(after)))
        return after
    def identities(name,dependencies):
        value=files[name];edits=[]
        for dep in dependencies:
            old=pin(original[dep]);new=pin(files[dep]);need(old!=new and old['bytes']==new['bytes'],'same-length complete identity propagation '+dep)
            a=old['sha256'].encode();b=new['sha256'].encode();count=value.count(a)
            need(count>0,'dependency present '+name+' <- '+dep)
            for _ in range(count):
                at=value.index(a);edits.append((at,a,b));value=value[:at]+b+value[at+len(a):]
        return commit(name,edits)
    machine=TOOLS+NAME+'_machine64.py'
    before=files[machine]
    old=('profile["source_origin_index"] == '+json.dumps(OLD_ORIGIN)).encode()
    new=('profile["source_origin_index"] == '+json.dumps(NEW_ORIGIN)).encode()
    commit(machine,one(before,old,new))
    need(function_bodies(before)==function_bodies(files[machine]),'all original machine function/class bodies byte-identical')
    admission=CONTROLS+'CI_ADMISSION.py';factory=CONTROLS+'FACTORY.py';bridge=CONTROLS+'CI_BRIDGE.py';worker=CONTROLS+'SGD_RUN.py'
    identities(admission,[machine]);identities(factory,[admission])
    identities(TOOLS+NAME+'_api112.py',[admission,factory])
    cf=TEST+'COPY_FIXED_FROZEN_INPUTS.json';identities(cf,[admission])
    identities(TOOLS+NAME+'_copy_fixed.py',[cf])
    of=TEST+'ORIGINAL3043_FROZEN_INPUTS.json';identities(of,[admission])
    identities(TOOLS+NAME+'_original3043.py',[of])
    identities(bridge,[admission]);identities(worker,[bridge])
    wi=CONTROLS+'SGD_RUN_WHOLE_INVERSE.json';prior=json.loads(files[wi]);current=copy.deepcopy(prior)
    need(enc(prior)==files[wi] and len(prior['steps'])==4,'original four complete worker steps and encoding')
    value=prior['before']['whole_utf8'].encode();oldvalue=value
    oldsha=pin(original[bridge])['sha256'];newsha=pin(files[bridge])['sha256']
    for oldstep,step in zip(prior['steps'],current['steps']):
        at=step['offset'];removed=step['removed'].encode();inserted=step['inserted'].replace(oldsha,newsha).encode()
        need(pin(oldvalue)==oldstep['before'] and oldvalue[at:at+len(removed)]==removed,'original worker relation before')
        oldvalue=oldvalue[:at]+oldstep['inserted'].encode()+oldvalue[at+len(removed):]
        need(pin(oldvalue)==oldstep['after'],'original worker relation after')
        need(value[at:at+len(removed)]==removed,'unchanged worker edit locations')
        step['before']=pin(value);step['inserted']=inserted.decode();value=value[:at]+inserted+value[at+len(removed):];step['after']=pin(value)
    need(oldvalue==original[worker] and value==files[worker],'whole generated worker equals fixed worker endpoints')
    current['after']=dict(pin(value),whole_utf8=value.decode())
    commit(wi,[(0,files[wi],enc(current))])
    identities(TOOLS+NAME+'_sgd_lifecycle.py',[bridge,worker,wi,admission])
    identities(TOOLS+NAME+'_ci.py',[machine,admission,factory,TOOLS+NAME+'_api112.py',TOOLS+NAME+'_copy_fixed.py',TOOLS+NAME+'_original3043.py',bridge,worker,wi,TOOLS+NAME+'_sgd_lifecycle.py'])
    workflow=json.loads(files[WORKFLOW]);oldworkflow=copy.deepcopy(workflow);job=workflow['jobs']['owner_capacity']
    collections=[s for s in job['steps'] if NAME+'_collect.py' in s.get('run','')]
    need(len(collections)==1,'one actual collector command')
    command=collections[0]['run'];needle=' --root "$CURRENT110_CI_ROOT" --head '
    need(command.count(needle)==1,'one exact missing collector repo argument')
    collections[0]['run']=command.replace(needle,' --root "$CURRENT110_CI_ROOT" --repo "$GITHUB_WORKSPACE" --head ')
    preflight=next(s for s in job['steps'] if s.get('id')=='preflight')
    need(preflight['run'].endswith('\n'),'original preflight full command retained')
    preflight['run']+='python3 -I -S -B tests/current110_owner_capacity/test_machine_origin.py --repo "$GITHUB_WORKSPACE" --output "$CURRENT110_CI_ROOT/machine-origin-regressions.json" 2>&1 | tee "$CURRENT110_CI_ROOT/machine-origin-regressions.log"\n'
    need(enc(oldworkflow)==files[WORKFLOW],'original workflow exact JSON representation')
    commit(WORKFLOW,[(0,files[WORKFLOW],enc(workflow))])
    files[TEST+'test_machine_origin.py']=args.regression.read_bytes()
    fixtures={
       'FAILED_MACHINE_REPORT.json':('machine/result/REPORT.json',{'bytes':2292,'sha256':'6f4e563199b93dac04c3db62698d2d066716a2fe669b925f891d59cf69af5d3b'}),
       'ACTUAL_PRIVATE_PROFILE.json':('prepare/result/package/PROFILE.json',{'bytes':23296,'sha256':'d4db293a66c63a92904fab1e4755287cb91eca7757db823a7952d818ed0c012b'}),
       'ACTUAL_SOURCE_INDEX.json':('prepare/result/SOURCE_INDEX.json',NEW_ORIGIN),
    }
    for name,(path,row) in fixtures.items():
        raw=(args.actual/path).read_bytes();need(pin(raw)==row,'whole original actual regression fixture '+name)
        files[TEST+'actual_failure/'+name]=raw
    def updated(value):
        if isinstance(value,dict):
            for before,after in pin_pairs:
                if value==before:return copy.deepcopy(after)
            return {k:updated(v) for k,v in value.items()}
        if isinstance(value,list):return [updated(v) for v in value]
        return value
    assets2=updated(assets)
    for name in sorted(files):
        if name not in (TEST+'CONTROL_ASSETS.json',TEST+'test_integration.py'):
            assets2['files'][name]=pin(files[name])
    need(assets2['components']['source_index']==NEW_ORIGIN,'exact actual private source index remains fixed')
    need(files[TEST+'test_integration.py']==original[TEST+'test_integration.py'],'original complete14-group test unchanged')
    before=files[TEST+'CONTROL_ASSETS.json'];after=enc(assets2)
    _,asset_inverse=inverse(TEST+'CONTROL_ASSETS.json',before,[(0,before,after)])
    files[TEST+'CONTROL_ASSETS.json']=after
    for n,b in files.items():
        if n.endswith('.py'):ast.parse(b,filename=n)
        dst=args.output/n;dst.parent.mkdir(parents=True,exist_ok=True)
        with dst.open('xb') as f:f.write(b)
    evidence=args.output.parent/'evidence';evidence.mkdir(exist_ok=True)
    (evidence/'CONTROL_ASSETS_WHOLE_INVERSE.json').write_bytes(enc(asset_inverse))
    install=[{'path':n,**pin(b),'unchanged':n in original and b==original[n]} for n,b in sorted(files.items())]
    report={'schema':'heptatorch.owner-capacity.actual-machine-origin-repair.preparation.v1','status':'PREPARED_NOT_EXECUTED',
        'original_run':52917293421,'original_job':163828774064,'original_head':'90ed9393278ad7eef86926748245cae80efd1c93',
        'defects':['exact source-origin identity not rebound in machine64','collector omitted required --repo'],
        'source_origin_before':OLD_ORIGIN,'source_origin_after':NEW_ORIGIN,
        'changes':changes,'asset_inverse':'evidence/CONTROL_ASSETS_WHOLE_INVERSE.json','files':install,
        'original_files':len(original),'unchanged_original_files':sum(row['unchanged'] for row in install),
        'original_machine_function_bodies_unchanged':True,'original14_group_test_unchanged':True,
        'all_source_profile_and_model_populations_unchanged':True,'new_native_result':None,'new_machine_result':None,'new_application_results':None}
    (evidence/'PREPARATION.json').write_bytes(enc(report))
    print(json.dumps({'files':len(install),'changed_targets':len(changes),'installed_bytes':sum(len(x)for x in files.values()),'unchanged_original':report['unchanged_original_files']},sort_keys=True))

if __name__=='__main__':main()
