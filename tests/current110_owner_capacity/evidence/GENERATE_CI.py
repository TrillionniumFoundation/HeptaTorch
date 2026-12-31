#!/usr/bin/env python3
"""Build executable CI supervision around the isolated exact source composition."""
import ast, hashlib, importlib.util, json
from pathlib import Path
ROOT=Path(__file__).parent
spec=importlib.util.spec_from_file_location('_derive_owner_capacity_controls',ROOT/'GENERATE_CONTROLS.v3.py')
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
R=ROOT/'integration-v3';I=R/'install';C=json.loads((R/'DERIVED_COMPONENTS.json').read_bytes())
T='tools/current_runtime/';N='current110_owner_capacity';P=T+N;TEST='tests/'+N
def read(p):return Path(p).read_bytes()
def fun(raw,name):
    text=raw.decode();node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name==name)
    return ast.get_source_segment(text,node).encode()+b'\n'
def put(n,b):G.put(I/n,b)
def pin(b):return G.pin(b)
def enc(v):return G.enc(v)
def need(v,m):return G.need(v,m)
base=G.own('current110_query_journal_ci.py')
helpers=['need','identity','plain_path','version','read','parse','save','duration_seconds','observe_limits','child']
prefix=b'#!/usr/bin/env python3\n"""One new, observed, source-only composition CI stage."""\n'+b'\n'.join(base.splitlines()[2:18])+b'\nMEMORY_MAX=4294967296\nWALL_SECONDS=600\n\n'
prefix+=b'\n'.join(fun(base,n)for n in helpers)
FIXED=json.loads((ROOT/'FIXED_INPUTS.json').read_bytes())
CONSTANTS=dict(profile=C['profile'],source_index=C['source_index'],source_relation=C['source_relation'],
    profile_relation=pin(read(ROOT/'actual-source-v3-small/PROFILE_WHOLE_RELATION.json')),
    constructor=C['source_constructor'],fixed=C['source_constructor_fixed'])
prepare_main=r'''
CONSTANTS = @CONSTANTS@
INPUTS = @INPUTS@
DIRECTORY = 'tools/current_runtime/current110_owner_capacity'

def layout(repo,output,unit,head,run_id,attempt,job):
    need(re.fullmatch(r'[0-9a-f]{40}',head)and re.fullmatch(r'[1-9][0-9]*',run_id)and re.fullmatch(r'[1-9][0-9]*',attempt)and job=='owner_capacity','actual isolated CI identifiers')
    need(output.name=='prepare'and output.parent.name=='heptatorch-current110-owner-capacity-'+run_id+'-'+attempt,'exact fresh source preparation output')
    need(unit=='heptatorch-current110-owner-capacity-prepare-'+run_id+'-'+attempt,'same actual source service')
    need(not output.exists()and repo!=output and repo not in output.parents and output not in repo.parents,'fresh private preparation outside checkout')
    return output/'result'

def main(argv=None):
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('repo','output'):p.add_argument('--'+n,type=Path,required=True)
    for n in ('unit','head','run-id','run-attempt','job'):p.add_argument('--'+n,required=True)
    a=p.parse_args(argv);repo=plain_path(a.repo);output=plain_path(a.output)
    result_root=layout(repo,output,a.unit,a.head,a.run_id,a.run_attempt,a.job)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated source producer')
    output.mkdir(parents=True,exist_ok=False);start=time.monotonic();watched=[];error=None
    report=dict(schema='heptatorch.owner-v9.capacity-v2.ci-source-preparation.v1',status='FAIL',stage='prepare',head=a.head,run_id=a.run_id,run_attempt=a.run_attempt,job=a.job,
                input_files=[],native_execution=False,active_PROFILE_modified=False,application_qualification=None,full_SOURCE_admission=None)
    save(output/'START.json',report.copy())
    def bind(path,expected=None):
        raw,row=read(path,expected)
        try:relative=plain_path(path).relative_to(repo).as_posix()
        except ValueError:relative=None
        if relative is not None:
            committed=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(repo),'cat-file','blob',a.head+':'+relative],timeout=10,env={'PATH':'/usr/bin:/bin','LC_ALL':'C'})
            need(committed==raw,'whole committed preparation input '+relative)
            row.update(commit_path=relative,whole_commit_blob_equal=True,git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
        watched.append((path,raw,row));report['input_files'].append(row);return raw
    try:
        need(subprocess.check_output(['/usr/bin/git','-C',str(repo),'rev-parse','HEAD'],timeout=10,env={'PATH':'/usr/bin:/bin','LC_ALL':'C'}).decode().strip()==a.head,'same actual checkout head')
        bind(Path(__file__));report['limits']=observe_limits(a.unit,19,2147483648,90);save(output/'OBSERVED_LIMITS.json',report['limits'])
        report['python']=dict(executable=sys.executable,version=sys.version,platform=platform.platform(),machine=platform.machine(),image=read(Path(sys.executable).resolve())[1])
        controls=repo/DIRECTORY
        bind(controls/'PREPARE_OWNER_CAPACITY.v2.py',(CONSTANTS['constructor']['bytes'],CONSTANTS['constructor']['sha256']))
        bind(controls/'FIXED_INPUTS.json',(CONSTANTS['fixed']['bytes'],CONSTANTS['fixed']['sha256']))
        need({x.name for x in (controls/'source_inputs').iterdir()}==set(INPUTS),'exact closed16 preparation inputs')
        for name,row in sorted(INPUTS.items()):bind(controls/'source_inputs'/name,(row['bytes'],row['sha256']))
        original=INPUTS['BASELINE_PROFILE.json']
        bind(repo/'runtime/current110/PROFILE.json',(original['bytes'],original['sha256']))
        command=[sys.executable,'-I','-S','-B',str(controls/'PREPARE_OWNER_CAPACITY.v2.py'),'--inputs',str(controls/'source_inputs'),'--fixed',str(controls/'FIXED_INPUTS.json'),'--baseline',str(repo/'runtime/current110'),'--output',str(result_root)]
        save(output/'REQUEST.json',dict(schema='heptatorch.owner-v9.capacity-v2.ci-source-request.v1',argv=command,head=a.head,unit=a.unit,run_id=a.run_id,run_attempt=a.run_attempt,job=a.job,
            resource_policy=dict(memory_max_bytes=2147483648,timeout_seconds=90,nice=19,cpu_quota=None,rlimit_cpu_seconds=60),source_constructor=CONSTANTS['constructor'],fixed_inputs=CONSTANTS['fixed'],
            active_PROFILE_modified=False,native_build=None,application_qualification=None))
        resource.setrlimit(resource.RLIMIT_CPU,(60,60))
        code,stdout,stderr,process=child(command,repo,output,report['limits']['cgroup']);report['process']=process
        need(code==0 and not stderr,'complete private source constructor exit0')
        inner=parse(bind(result_root/'REPORT.json'))
        need(inner['status']=='PASS_COMPLETE110_COMPOSITION_SOURCE_ONLY'and inner['package']==str(result_root/'package')and inner['files']==110 and inner['changed_files']==5 and inner['unchanged_files']==105,'complete genuine private source report')
        for field,name in [('profile','package/PROFILE.json'),('source_index','SOURCE_INDEX.json'),('source_relation','SOURCE_RELATION.json'),('profile_relation','PROFILE_WHOLE_RELATION.json')]:
            need(inner[field]==CONSTANTS[field],'exact entire deterministic composition '+field)
            bind(result_root/name,(CONSTANTS[field]['bytes'],CONSTANTS[field]['sha256']))
        need(all(inner[k]is None for k in('native_build','machine_readback','numerical_qualification','full_SOURCE_admission')),'pure source result grants no later qualification')
        expected_stdout=dict(status=inner['status'],profile=inner['profile'],counts={k:inner['proofs']['combined_summary'][k]for k in('functions','blocks','instructions','units_planned')},physical=inner['proofs']['physical_counts'])
        need(parse(stdout)==expected_stdout,'complete actual source summary')
        report['source_result']=inner;report['status']='PASS_PRIVATE_OWNER_V9_CAPACITY_V2_SOURCE_ONLY'
        for path,raw,row in watched:
            after,reread=read(path,(row['bytes'],row['sha256']));need(after==raw and reread['version']==row['version'],'all preparation inputs unchanged')
        report['all_watched_inputs_unchanged']=True
    except BaseException:
        error=traceback.format_exc();report['error']=error;report['status']='FAIL'
    report['elapsed_seconds']=time.monotonic()-start;row=save(output/'REPORT.json',report)
    print(json.dumps(dict(status=report['status'],report=row,native_execution=False,application_qualification=None),sort_keys=True))
    if error:print(error,file=sys.stderr)
    return 1 if error else 0
if __name__=='__main__':raise SystemExit(main())
'''.replace('@CONSTANTS@',repr(CONSTANTS)).replace('@INPUTS@',repr(FIXED))
prepare=prefix+prepare_main.encode()
ast.parse(prepare);put(T+N+'_prepare_ci.py',prepare)

driver=G.Edit('Owner-v9 actual formal10-stage driver',base)
for name,value in [('ENTRY',T+N+'.py'),('ENTRY_PIN',(C['entry']['bytes'],C['entry']['sha256'])),
 ('PROFILE','prepare/result/package/PROFILE.json'),('PROFILE_PIN',(C['profile']['bytes'],C['profile']['sha256'])),
 ('MACHINE',T+N+'_machine64.py'),('MACHINE_PIN',(C['machine']['bytes'],C['machine']['sha256'])),
 ('API112',T+N+'_api112.py'),('API112_PIN',(C['api112']['bytes'],C['api112']['sha256'])),
 ('COPY_FIXED',T+N+'_copy_fixed.py'),('COPY_FIXED_PIN',(C['copy_fixed']['bytes'],C['copy_fixed']['sha256'])),
 ('COPY_FIXED_INPUTS',TEST+'/COPY_FIXED_FROZEN_INPUTS.json'),('COPY_FIXED_INPUTS_PIN',(C['copy_fixed_inputs']['bytes'],C['copy_fixed_inputs']['sha256'])),
 ('SGD_LIFECYCLE',T+N+'_sgd_lifecycle.py'),('SGD_LIFECYCLE_PIN',(C['sgd164']['bytes'],C['sgd164']['sha256'])),
 ('ORIGINAL3043',T+N+'_original3043.py'),('ORIGINAL3043_PIN',(C['original3043']['bytes'],C['original3043']['sha256'])),
 ('ORIGINAL3043_INPUTS',TEST+'/ORIGINAL3043_FROZEN_INPUTS.json'),('ORIGINAL3043_INPUTS_PIN',(C['original3043_inputs']['bytes'],C['original3043_inputs']['sha256']))]:driver.assign(name,value)
api_inputs=G.literal(driver.value,'API112_INPUT_PINS')
api_inputs['CI_ADMISSION.py']=(C['admission']['bytes'],C['admission']['sha256']);api_inputs['FACTORY.py']=(C['factory']['bytes'],C['factory']['sha256']);driver.assign('API112_INPUT_PINS',api_inputs)
sgd_inputs=G.literal(driver.value,'SGD_LIFECYCLE_INPUT_PINS')
for n,k in [('CI_BRIDGE.py','bridge'),('SGD_RUN.py','worker'),('SGD_RUN_WHOLE_INVERSE.json','worker_inverse')]:sgd_inputs[n]=(C[k]['bytes'],C[k]['sha256'])
driver.assign('SGD_LIFECYCLE_INPUT_PINS',sgd_inputs)
driver.one('bind(root / PROFILE, PROFILE_PIN)','report["source_preparation"] = prepared_composition(root, output.parent, args.head, bind)\n            bind(output.parent / PROFILE, PROFILE_PIN)','same-run explicit private source and complete producer')
driver.all('str(root / "runtime/current110_query_journal")','str(output.parent / "prepare/result/package")','all original stages consume exact private package')
driver.one('bind(root / "tools/current_runtime/current110_api112" / name, identity)',
           'bind(root / ("tools/current_runtime/current110_owner_capacity" if name in ("CI_ADMISSION.py", "FACTORY.py") else "tools/current_runtime/current110_api112") / name, identity)','all8 original API inputs plus exact current gate/factory')
driver.one('bind(root / "tools/current_runtime/current110_api112/CI_ADMISSION.py",','bind(root / "tools/current_runtime/current110_owner_capacity/CI_ADMISSION.py",','same whole common SGD admission')
driver.one('bind(root / "tools/current_runtime/current110_sgd_lifecycle" / name, pin)',
           'bind(root / ("tools/current_runtime/current110_owner_capacity" if name in ("CI_BRIDGE.py", "SGD_RUN.py", "SGD_RUN_WHOLE_INVERSE.json") else "tools/current_runtime/current110_sgd_lifecycle") / name, pin)','all original SGD inputs and exact new three controls')
prepare_validation=r'''
PREPARE_CONTROLLER_PIN = @PREPARE_PIN@
COMPOSITION_PINS = @CONSTANTS@

def prepared_composition(repo,run_root,head,bind):
    outer=parse(bind(run_root/'prepare/REPORT.json'));inner=parse(bind(run_root/'prepare/result/REPORT.json'))
    start=parse(bind(run_root/'prepare/START.json'));limits=parse(bind(run_root/'prepare/OBSERVED_LIMITS.json'))
    process=parse(bind(run_root/'prepare/CHILD.json'));request=parse(bind(run_root/'prepare/REQUEST.json'))
    need(outer['schema']==start['schema']=='heptatorch.owner-v9.capacity-v2.ci-source-preparation.v1'and outer['stage']==start['stage']=='prepare'and outer['head']==start['head']==head,'same real private composition execution')
    need(start['status']=='FAIL'and outer['status']=='PASS_PRIVATE_OWNER_V9_CAPACITY_V2_SOURCE_ONLY'and outer['source_result']==inner and outer['all_watched_inputs_unchanged']is True,'whole completed source producer')
    need(outer['limits']==limits and outer['process']==process and limits['aggregate_memory_max_bytes']==2147483648 and limits['runtime_max_seconds']==90 and limits['nice']==19 and limits['service_CPU_quota']is None,'actual source-only original90s/2GiB preparation envelope')
    need(process['exit_code']==0 and process['stdout_EOF']is True and process['stderr_EOF']is True and process['all_child_processes_terminated']is True and process['stderr']['bytes']==0,'complete source producer exit and EOF')
    need(process['argv']==request['argv']and process['cwd']==str(repo)and process['environment']=={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'},'exact actual source constructor invocation')
    for name in ('stdout','stderr'):
        row=process[name];need(row['path']==str(run_root/'prepare'/('child.'+name)),'exact source stream location')
        bind(Path(row['path']),(row['bytes'],row['sha256']))
    bind(repo/'tools/current_runtime/current110_owner_capacity_prepare_ci.py',(PREPARE_CONTROLLER_PIN['bytes'],PREPARE_CONTROLLER_PIN['sha256']))
    need(inner['status']=='PASS_COMPLETE110_COMPOSITION_SOURCE_ONLY'and inner['package']==str(run_root/'prepare/result/package')and inner['files']==110 and inner['changed_files']==5 and inner['unchanged_files']==105,'complete original110 composed source')
    for field,name in [('profile','package/PROFILE.json'),('source_index','SOURCE_INDEX.json'),('source_relation','SOURCE_RELATION.json'),('profile_relation','PROFILE_WHOLE_RELATION.json')]:
        row=COMPOSITION_PINS[field];need(inner[field]==row,'complete deterministic composition output '+field)
        bind(run_root/'prepare/result'/name,(row['bytes'],row['sha256']))
    need(all(inner[k]is None for k in('native_build','machine_readback','numerical_qualification','full_SOURCE_admission'))and outer['native_execution']is False and outer['active_PROFILE_modified']is False,'source producer does not inherit qualification')
    return dict(report=dict(path=str(run_root/'prepare/REPORT.json'),**identity(bind(run_root/'prepare/REPORT.json'))),profile=COMPOSITION_PINS['profile'],source_index=COMPOSITION_PINS['source_index'],source_relation=COMPOSITION_PINS['source_relation'],original14_limits=inner['proofs']['original14_limits'],native_qualification=None)
'''.replace('@PREPARE_PIN@',repr(pin(prepare))).replace('@CONSTANTS@',repr(CONSTANTS))
driver.one('def main(argv=None):',prepare_validation+'\n\ndef main(argv=None):','complete independently bound preparation before all original stages')
driver=driver.finish(T+N+'_ci.py')

collector=G.Edit('actual successful complete capacity artifact collector',read(G.OBS/'current110_capacity_apps_collect.py'))
stages=('prepare','source','toolchain','native','machine','api112','copy112','fixed208','sgd-lifecycle','original3043-matching','original3043-canonical')
collector.assign('STAGES',stages).assign('AUDIT','_owner-capacity-collection')
collector.one('unit="heptatorch-current110-"+stage+"-"+run_id+"-"+attempt','unit="heptatorch-current110-owner-capacity-"+stage+"-"+run_id+"-"+attempt','same explicit independent service identities')
collector.one('args.job=="capacity"','args.job=="owner_capacity"','new workflow job identity')
collector.one('root.name=="heptatorch-current110-capacity-"+args.run_id+"-"+args.run_attempt','root.name=="heptatorch-current110-owner-capacity-"+args.run_id+"-"+args.run_attempt','fresh combined artifact root')
collector.all('heptatorch.capacity-ci.','heptatorch.owner-v9.capacity-v2.ci.','explicit current custody schema')
collector.one('new-independent-CI-capacity-artifact-collection','new-independent-CI-owner-v9-capacity-v2-artifact-collection','new actual invocation origin')
collector=collector.finish(T+N+'_collect.py')

C.update(prepare_ci=pin(prepare),ci=pin(driver),collector=pin(collector))
G.put(R/'CI_COMPONENTS.json',enc(C))
print(json.dumps({'status':'COMPLETE_EXECUTABLE_CI_CONTROLS_DERIVED','prepare_ci':C['prepare_ci'],'driver':C['ci'],'collector':C['collector']},sort_keys=True))
