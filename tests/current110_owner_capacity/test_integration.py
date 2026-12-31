#!/usr/bin/env python3
"""Exercise the isolated composition and exact CI adapters without executing native code."""
import argparse, ast, copy, hashlib, json, re, subprocess, sys, time, types
from pathlib import Path
NAME='current110_owner_capacity'
TOOLS='tools/current_runtime/'
TEST='tests/'+NAME
def need(ok,message):
    if not ok:raise AssertionError(message)
def gate_need(ok,message):
    if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(row):return{k:row[k]for k in ('bytes','sha256')}
def module(path):
    m=types.ModuleType('_owner_capacity_test_'+path.stem);m.__file__=str(path)
    m.__dict__.update(need=gate_need,pin=pin,parse=json.loads,enc=enc,Path=Path)
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
    return m
def functions(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def literal(raw,name):
    return ast.literal_eval(next(n.value for n in ast.parse(raw).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets)))
def complete_inverse(q):
    before=q['before']['whole_utf8'].encode();after=q['after']['whole_utf8'].encode()
    need(pin(before)==ident(q['before'])and pin(after)==ident(q['after']),'complete source inverse endpoints')
    value=before
    for s in q.get('steps',[]):
        at=s['offset'];a=s['removed'].encode();b=s['inserted'].encode()
        need(pin(value)==s['before']and value[at:at+len(a)]==a,'whole forward step range')
        value=value[:at]+b+value[at+len(a):];need(pin(value)==s['after'],'whole forward intermediate')
    if 'steps'in q:need(value==after,'whole forward endpoint')
    value=after
    for s in reversed(q.get('steps',[])):
        at=s['offset'];a=s['removed'].encode();b=s['inserted'].encode()
        need(pin(value)==s['after']and value[at:at+len(b)]==b,'whole reverse step range')
        value=value[:at]+a+value[at+len(b):];need(pin(value)==s['before'],'whole reverse intermediate')
    if 'steps'in q:need(value==before,'whole reverse endpoint')
    return before,after
def refusal(fn,fragment):
    try:fn()
    except (AssertionError,ValueError)as e:
        need(fragment in str(e),'specific refusal: '+fragment+'; got '+str(e));return str(e)
    raise AssertionError('missing refusal: '+fragment)
class BeforeIO(Exception):pass
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--repo',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    repo=a.repo.resolve();need(not a.output.exists(),'fresh test report');start=time.monotonic();checks=[]
    controls=repo/TOOLS/NAME;assets=json.loads((repo/TEST/'CONTROL_ASSETS.json').read_bytes());C=assets['components'];reads={}
    for name,row in sorted(assets['files'].items()):
        path=repo/name;need(path.is_file()and not path.is_symlink(),'ordinary complete control '+name)
        raw=path.read_bytes();need(pin(raw)==row,'whole installed control '+name);reads[name]=row
        if name.endswith('.py'):ast.parse(raw,filename=name)
    checks.append(dict(name='all_installed_control_bytes_and_AST',passed=True,count=len(reads)))
    chains={};originals={};changed_definitions={}
    for path in sorted((repo/TEST/'inverses').glob('*.json')):
        q=json.loads(path.read_bytes());before,after=complete_inverse(q);chains.setdefault(q['target'],[]).append((before,after,path.name))
    allowed={
        NAME+'.py':{'main'},NAME+'_supervised65.py':set(),NAME+'_machine64.py':set(),
        'CI_ADMISSION.py':{'api_execution','ci_locks','api_verify_ci_endpoint'},
        'FACTORY.py':{'derive'},NAME+'_api112.py':{'main'},NAME+'_copy_fixed.py':{'main'},
        'CI_BRIDGE.py':{'request'},'SGD_RUN.py':{'ci_build'},NAME+'_sgd_lifecycle.py':{'main'},
        NAME+'_original3043.py':{'load_frozen'},NAME+'_ci.py':{'main','observe_limits'},
        NAME+'_collect.py':{'inventory','observe_services','main'},NAME+'_prepare_ci.py':{'observe_limits'},
        'test_integration.py':{'main'},
    }
    for target,edges in chains.items():
        endpoints=[x for x in edges if not any(x[0]==y[1]for y in edges)]
        need(len(endpoints)==1,'one explicit original endpoint for '+target)
        before=endpoints[0][0];value=before;used=[]
        while True:
            nxt=[x for x in edges if x[0]==value and x[2]not in used]
            if not nxt:break
            need(len(nxt)==1,'one whole control chain successor');value=nxt[0][1];used.append(nxt[0][2])
        need(len(used)==len(edges)and value==(repo/target).read_bytes(),'complete chain reaches installed target')
        originals[target]=before
        if target.endswith('.py'):
            old=functions(before);new=functions(value);need(set(old)<=set(new),'all original definitions retained')
            changed={n for n in old if old[n]!=new[n]}
            need(changed<=allowed[Path(target).name],'only explicitly bounded function edits '+target+repr(changed))
            changed_definitions[target]=dict(original=len(old),unchanged=len(old)-len(changed),changed=sorted(changed))
    checks.append(dict(name='all_whole_forward_reverse_chains_and_original_definitions',passed=True,chains=len(chains),steps=sum(len(json.loads(p.read_bytes()).get('steps',[]))for p in (repo/TEST/'inverses').glob('*.json')),definitions=changed_definitions))
    collector_target=TOOLS+NAME+'_collect.py'
    old_inventory=functions(originals[collector_target])['inventory']
    new_inventory=functions((repo/collector_target).read_bytes())['inventory']
    need(old_inventory.replace(b'heptatorch.capacity-ci.',b'heptatorch.owner-v9.capacity-v2.ci.')==new_inventory,'complete artifact inventory only changes schema identity')
    fixed=json.loads((controls/'FIXED_INPUTS.json').read_bytes());I={n:(controls/'source_inputs'/n).read_bytes()for n in fixed};B=json.loads(I['BASELINE_PROFILE.json'])
    need({x.name for x in (controls/'source_inputs').iterdir()}==set(I)and len(I)==16,'exact closed16 source inputs')
    base={n:(repo/'runtime/current110'/n).read_bytes()for n in B['files']}
    M=module(controls/'PREPARE_OWNER_CAPACITY.v2.py');combined,proofs,edits,ordered=M.derive(base,I,fixed)
    P=json.loads((controls/'EXPECTED_PROFILE.json').read_bytes());relation=json.loads((controls/'EXPECTED_SOURCE_RELATION.json').read_bytes())
    need({n:pin(b)for n,b in combined.items()}==P['files']and proofs==relation['proofs'],'complete original110 producer matches fixed combined proof')
    need(proofs['original14_limits']==C['limits']and len(C['limits'])==14 and C['limits']['image_bytes']==16777216,'all14 original limits')
    need(len(proofs['protected10'])==10 and proofs['whole110_orders_equal']and len(proofs['changed5'])==5 and len(proofs['unchanged105'])==105,'protected bodies and complete two-order composition')
    need(P['expected_native_sha256']is None and P['runtime_qualified']is False and P['full_pytorch_rewrite_complete']is False,'source-only no inherited qualification')
    checks.append(dict(name='actual_full110_original_parser_and_both_source_orders',passed=True,counts=proofs['combined_summary'],physical=proofs['physical_counts'],native_executed=False))
    for label,key,mutate,fragment in [
       ('capacity_body','FUNCTION.after.hepta',lambda b:b+b'\n','exact actual capacity110 endpoint'),
       ('owner_body','owners.v9.hepta',lambda b:b+b'\n','whole recorded Owner v9 endpoint'),
       ('owner_builder','OWNER9_EXECUTED_BUILDER.py',lambda b:b+b'\n','only complete support pin edit'),
       ('image_limit','OWNER9_PROFILE.json',lambda b:enc(dict(json.loads(b),original14_limits=dict(B['original14_limits'],image_bytes=33554432))),'unmodified original resource'),
       ('qualification','OWNER9_PROFILE.json',lambda b:enc(dict(json.loads(b),runtime_qualified=True)),'no inherited qualification')]:
        bad=dict(I);bad[key]=mutate(bad[key]);f=dict(fixed);f[key]=pin(bad[key])
        error=refusal(lambda:M.derive(base,bad,f),fragment);checks.append(dict(name='source_relation_reject_'+label,passed=True,error=error))
    del base,combined
    profile=pin((controls/'EXPECTED_PROFILE.json').read_bytes())
    entry=module(repo/TOOLS/(NAME+'.py'));supervisor=(repo/TOOLS/(NAME+'_supervised65.py')).read_bytes()
    machine=(repo/TOOLS/(NAME+'_machine64.py')).read_bytes();A=module(controls/'CI_ADMISSION.py')
    need(entry.EXPECTED_PROFILE==C['profile']==profile==literal(machine,'EXPECTED_PROFILE')==A.CI_PROFILE_PIN,'same fixed private PROFILE everywhere')
    need(A.CI_CONTROLLER_PINS==dict(cold=C['supervisor'],machine=C['machine'])and literal(supervisor,'EXPECTED_ENTRY')==literal(machine,'EXPECTED_ENTRY')==C['entry'],'whole entry/supervisor/machine pin closure')
    need(literal(machine,'EXPECTED_SUPERVISOR')==C['supervisor']and literal(machine,'EXPECTED_COUNTS')==A.CI_FIXED_COMMON['counts']==C['counts'],'all recomputed physical counts')
    cf=json.loads((repo/TEST/'COPY_FIXED_FROZEN_INPUTS.json').read_bytes())
    need(ident(cf['canonical_profile'])==profile and ident(cf['common_admission'])==C['admission']and ident(cf['canonical_entry'])==C['entry'],'copy112/fixed208 exact new profile/entry/gate')
    need(cf['historical']['copy112']['count']==112 and cf['historical']['fixed208']['count']==208 and len(cf['matching_client14'])==14 and len(cf['original'])==11,'complete original probe population')
    origcf=json.loads(originals[TEST+'/COPY_FIXED_FROZEN_INPUTS.json'])
    need({k:v for k,v in cf.items()if k not in ('canonical_profile','canonical_entry','common_admission')}=={k:v for k,v in origcf.items()if k not in ('canonical_profile','canonical_entry','common_admission')},'all original probe cases/references/resources unchanged')
    cp=module(repo/TOOLS/(NAME+'_copy_fixed.py'));need(cp.RESOURCES==cf['resources']and cp.RESOURCES['worker_timeout_seconds']==330 and cp.RESOURCES['comparator_timeout_seconds']==30 and cp.RESOURCES['outer_timeout_seconds']==420,'original330/30/420 probe bounds')
    o=json.loads((repo/TEST/'ORIGINAL3043_FROZEN_INPUTS.json').read_bytes());O=module(repo/TOOLS/(NAME+'_original3043.py'))
    need(o['population']==3043 and o['batch_size']==128 and o['batches']==24 and o['children']==48 and len(o['original'])==23 and O.RESOURCES==o['resources'],'all original3043 population/resources retained')
    oldo=json.loads(originals[TEST+'/ORIGINAL3043_FROZEN_INPUTS.json']);need({k:v for k,v in o.items()if k!='shared_ci_admission'}=={k:v for k,v in oldo.items()if k!='shared_ci_admission'},'all original3043 plan, references, and limits unchanged')
    need(O.RESOURCES['worker_timeout_seconds']==1200 and O.RESOURCES['outer_timeout_seconds']==1300,'both complete3043 original time limits')
    checks.append(dict(name='all_controller_profile_counts_and_original_populations',passed=True,api112=112,copy112=112,copy_raw_refusals=448,fixed208=208,sgd_named112=112,lifecycle52=52,matching3043=3043,canonical3043=3043))
    frozen_preflight=module(repo/TEST/'test_frozen_inputs.py').verify(repo)
    frozen_report=a.output.parent/'frozen-input-preflight.json'
    need(not frozen_report.exists(),'fresh complete frozen-input preflight output')
    with frozen_report.open('xb')as stream:stream.write(enc(frozen_preflight))
    need(frozen_report.read_bytes()==enc(frozen_preflight),'whole frozen-input preflight report readback')
    checks.append(dict(name='production_frozen_input_binding_closure_before_all_native_stages',passed=True,report=pin(enc(frozen_preflight)),complete_original_reads=frozen_preflight['original_binding_reads'],actual_failures_reproduced=frozen_preflight['reproduced_failure_count'],native_executed=False))
    F=module(controls/'FACTORY.py');need(F.INPUT_PINS['CI_ADMISSION.py']==C['admission'],'original factory uses exact common gate')
    api_raw=(repo/TOOLS/(NAME+'_api112.py')).read_bytes();need(literal(api_raw,'INPUT_PINS')==F.INPUT_PINS and literal(api_raw,'FACTORY_PIN')==C['factory'],'original API wrapper factory identities')
    api_assets={}
    for name,row in F.INPUT_PINS.items():
        path=controls/name if name=='CI_ADMISSION.py'else repo/'tools/current_runtime/current110_api112'/name
        raw=path.read_bytes();need(pin(raw)==row,'whole original API renderer input '+name);api_assets[name]=raw
    q=json.loads(api_assets['ORIGINAL_REQUEST.json']);q['output']='/tmp/heptatorch-owner-capacity-unbound-render-fixture';lock={'unit_test_only':True}
    request,rendered,inverse,worker,oldfn=F.api_render(api_assets,q,lock,None)
    F.verify_whole(inverse);newfn=F.api_function_bodies(rendered)
    need(all(newfn[n]==b for n,b in oldfn.items())and rendered.count(worker)==1,'all original API helper and full112 worker bytes retained')
    need(b'API_ACTUAL_LOCK=None'in rendered and b'(90,90)'in rendered and b'(536870912,536870912)'in rendered,'unit rendering stays unbound with original90CPU/512MiB')
    checks.append(dict(name='original_API112_full_worker_render_unbound',passed=True,original_helper_count=len(oldfn),whole_worker=pin(worker),controller=pin(rendered),actual_qualification=None))
    driver=module(repo/TOOLS/(NAME+'_ci.py'));prep=module(repo/TOOLS/(NAME+'_prepare_ci.py'))
    def no_io(*args,**kwargs):raise BeforeIO()
    for m,stages in [(driver,['source','toolchain','native','machine','api112','copy112','fixed208','sgd-lifecycle','original3043-matching','original3043-canonical']),(prep,['prepare'])]:
        oldpath=m.Path;m.Path=no_io
        try:
            for stage in stages:
                try:m.observe_limits('heptatorch-current110-owner-capacity-'+stage+'-123-1',0)
                except BeforeIO:pass
                else:raise AssertionError('valid exact service never reached I/O boundary')
            for invalid in ('heptatorch-current110-source-123-1','heptatorch-current110-owner-capacity-missing-123-1','heptatorch-current110-owner-capacity-source-123-1.service','heptatorch-current110-owner-capacity-source-x-1'):
                refusal(lambda:m.observe_limits(invalid,0),'explicit CI stage service name required')
        finally:m.Path=oldpath
    checks.append(dict(name='all11_exact_service_names_and8_refusals',passed=True,scope='Real first guard only; no synthetic cgroup claim.'))
    run=Path('/tmp/heptatorch-current110-owner-capacity-123-1')
    result=prep.layout(repo,run/'prepare','heptatorch-current110-owner-capacity-prepare-123-1','a'*40,'123','1','owner_capacity')
    need(result==run/'prepare/result','exact private source layout')
    for args,fragment in [
      ((repo,run/'prepare','heptatorch-current110-owner-capacity-prepare-123-2','a'*40,'123','1','owner_capacity'),'same actual source service'),
      ((repo,run/'prepare','heptatorch-current110-owner-capacity-prepare-123-1','a'*40,'123','1','cold-build'),'actual isolated CI identifiers'),
      ((repo,run/'source','heptatorch-current110-owner-capacity-prepare-123-1','a'*40,'123','1','owner_capacity'),'exact fresh source preparation output'),
    ]:refusal(lambda args=args:prep.layout(*args),fragment)
    try:A.ci_locks(no_io,run/'prepare/result/package',run/'native/result/REPORT.json',run/'machine/result/REPORT.json','a'*40)
    except BeforeIO:pass
    else:raise AssertionError('valid exact endpoint never reached read boundary')
    for package,native,machine,head,fragment in [
      (repo/'runtime/current110',run/'native/result/REPORT.json',run/'machine/result/REPORT.json','a'*40,'exact same-run privately composed source package'),
      (run/'prepare/result/package',run/'native/result/REPORT.json',run/'other/result/REPORT.json','a'*40,'same CI run input roots'),
      (run/'prepare/result/package',run/'native/result/REPORT.json',run/'machine/result/REPORT.json','0','explicit checkout commit')]:
        refusal(lambda:A.ci_locks(no_io,package,native,machine,head),fragment)
    refusal(lambda:A.api_actual_declaration(None),'complete genuine CI admission declaration')
    checks.append(dict(name='private_layout_endpoint_and_unbound_rejections',passed=True,negative_cases=7,actual_records_fabricated=False))
    wi=json.loads((controls/'SGD_RUN_WHOLE_INVERSE.json').read_bytes());before,after=complete_inverse(wi)
    need(after==(controls/'SGD_RUN.py').read_bytes()and len(wi['steps'])==4,'entire original four-edit SGD worker')
    changed={n for n,b in functions(before).items()if functions(after).get(n)!=b}
    need(changed=={'main'} and set(functions(after))-set(functions(before))=={'ci_build'},'original four-edit SGD relation adds only ci_build and its main call')
    prior_worker_relation=json.loads(originals[TOOLS+NAME+'/SGD_RUN_WHOLE_INVERSE.json'])
    need(prior_worker_relation['before']==wi['before'] and len(prior_worker_relation['steps'])==4,'identical original8362 worker and four recorded changes')
    old_bridge_literal=json.dumps(pin(originals[TOOLS+NAME+'/CI_BRIDGE.py']),separators=(',',':'))
    new_bridge_literal=json.dumps(C['bridge'],separators=(',',':'))
    need(all(old['removed']==new['removed'] and old['inserted'].replace(old_bridge_literal,new_bridge_literal)==new['inserted'] for old,new in zip(prior_worker_relation['steps'],wi['steps'])),'all original four SGD changes retained with exact bridge identity only')
    need(json.dumps(C['bridge'],separators=(',',':'))in after.decode(),'exact new bridge pin reaches generated original SGD worker')
    sf=literal((repo/TOOLS/(NAME+'_sgd_lifecycle.py')).read_bytes(),'FIXED')
    need(sf['bridge']==C['bridge']and sf['worker']==C['worker']and sf['inverse']==C['worker_inverse']and sf['admission']==C['admission'],'complete SGD nested identity closure')
    checks.append(dict(name='original_SGD_worker_and_nested_custody_pin_closure',passed=True,full_worker=pin(after),original_steps=4))
    wf=json.loads((repo/'.github/workflows/current110-owner-capacity.yml').read_bytes());job=wf['jobs']['owner_capacity']
    need(set(wf['on'])=={'push','workflow_dispatch'}and job['runs-on']=='ubuntu-24.04'and job['timeout-minutes']==150,'explicit isolated workflow')
    stage_rows=[('prepare',90,2147483648,19),('source',600,4294967296,0),('toolchain',600,4294967296,19),('native',600,4294967296,0),('machine',600,4294967296,19),('api112',130,536870912,19),('copy112',420,4294967296,19),('fixed208',420,4294967296,19),('sgd-lifecycle',900,4294967296,19),('original3043-matching',1300,4294967296,0),('original3043-canonical',1300,4294967296,0)]
    workflow_steps={s['id']:s for s in job['steps']if 'id'in s};bash=[]
    for step in job['steps']:
        if 'run'in step:
            r=subprocess.run(['/bin/bash','-n'],input=step['run'].encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5)
            need(r.returncode==0 and not r.stderr,'complete workflow shell syntax');bash.append(step.get('id',step['name']))
    for stage,wall,memory,nice in stage_rows:
        script=workflow_steps[stage]['run']
        for text in ('MemoryMax='+str(memory),'RuntimeMaxSec='+str(wall)+'s','Nice='+str(nice),'LimitCPU=infinity','KillMode=control-group','--wait --pipe --collect','service-launch-records/'+stage,'exit_code.txt','heptatorch-current110-owner-capacity-'+stage):
            need(text in script,'exact original stage budget and recorded launch '+stage+'/'+text)
        need('CPUQuota='not in script and '--property=MemoryAccounting=yes'in script,'no new quota / true memory observer')
        if stage in ('api112','copy112','fixed208','sgd-lifecycle','original3043-matching','original3043-canonical'):
            need(workflow_steps[stage]['if']=="${{ !cancelled() && steps.machine.outcome == 'success' }}",'independent groups after same full machine prerequisite')
    collection=[s for s in job['steps']if 'run'in s and NAME+'_collect.py'in s['run']]
    upload=[s for s in job['steps']if s.get('uses','').startswith('actions/upload-artifact@')]
    need(len(collection)==len(upload)==1 and collection[0]['if']==upload[0]['if']=='${{ always() }}'and upload[0]['with']['include-hidden-files']is True,'all failures retain complete artifacts')
    collect=module(repo/TOOLS/(NAME+'_collect.py'));need(tuple(x[0]for x in stage_rows)==collect.STAGES,'all11 actual services fully collected')
    checks.append(dict(name='workflow_all11_budgets_independent_groups_and_always_custody',passed=True,shells=len(bash),stage_resources=[dict(stage=n,wall_seconds=w,memory_max=m,nice=z)for n,w,m,z in stage_rows]))
    report=dict(schema='heptatorch.owner-v9.capacity-v2.complete-CI-preflight.v1',status='PASS_COMPLETE_SOURCE_AND_PURE_CI_ADAPTER_CHECKS',
      checks=checks,check_groups=len(checks),files=reads,private_profile=profile,canonical_profile_modified=False,
      source_files=110,changed=5,unchanged=105,original14_limits=C['limits'],
      actual_native_build=None,actual_machine64=None,actual_applications=None,full_SOURCE_admission=None,
      native_executed=False,scope='Local complete-source reconstruction and pure adapters. No fake CI/H records, no systemd or native execution.',
      elapsed_seconds=time.monotonic()-start)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('xb')as f:f.write(enc(report))
    print(json.dumps(dict(status=report['status'],check_groups=len(checks),controls=len(reads),elapsed_seconds=report['elapsed_seconds'],native_executed=False),sort_keys=True))
if __name__=='__main__':main()

