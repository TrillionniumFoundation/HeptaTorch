#!/usr/bin/env python3
"""Run the complete original API112 after actual current110 CI65 and machine64."""
import argparse,ast,copy,gc,hashlib,json,os,resource,stat,subprocess,sys,time,traceback,types
from pathlib import Path,PurePosixPath

def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def unique(rows):
    result={}
    for k,v in rows:
        need(k not in result,'duplicate JSON field');result[k]=v
    return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite JSON')))
def clean(path):
    p=Path(path)
    need(p.is_absolute()and '..'not in p.parts and not any(x.is_symlink()for x in (p,*p.parents)),'ordinary absolute path')
    return p
def version(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

WATCH={}
def observe(path):
    path=clean(path)
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
    try:
        first=os.fstat(fd);need(stat.S_ISREG(first.st_mode)and first.st_nlink==1,'regular single-link input')
        pieces=[]
        while True:
            block=os.read(fd,65536)
            if not block:break
            pieces.append(block)
        raw=b''.join(pieces);last=os.fstat(fd)
        need(version(first)==version(last)==version(path.lstat())and len(raw)==first.st_size,'stable complete physical input')
    finally:os.close(fd)
    row=dict(path=str(path),**pin(raw));fact=dict(input=row,version=list(version(first)))
    need(str(path)not in WATCH or WATCH[str(path)]==fact,'same input identity and version')
    WATCH[str(path)]=fact
    return row,raw
def read(row):
    current,raw=observe(Path(row['path']))
    need(current==row,'whole pinned input')
    return raw
def module(name,raw,path):
    scope=types.ModuleType(name);scope.__file__=str(path)
    scope.__dict__.update(need=need,pin=pin,enc=enc,parse=parse,Path=Path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),scope.__dict__)
    return scope
def put(root,name,raw):
    path=clean(root/name);need(path.is_relative_to(root),'create-only output under fresh root')
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    with path.open('xb')as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
    need(path.read_bytes()==raw,'complete output readback')
    return dict(path=str(path),**pin(raw))

INPUT_PINS={'ADMISSION.py': {'bytes': 19478, 'sha256': 'fc25f27055fabe67e4d329f2c27fd99f687f6191159dddc3847ff375fa585a17'}, 'ORIGINAL_CONTROLLER.py': {'bytes': 12176, 'sha256': '5794d5bad47d7fd4bec16a89c33b663b452401166f7c554748d3eefe0f1be4b2'}, 'ORIGINAL_LAUNCH.json': {'bytes': 543750, 'sha256': '23dbc1d592cea19bd7ae43c7c4a3a51bdb2702c584f9e07be7b0f77e5ca81fd8'}, 'ORIGINAL_PATCH.json': {'bytes': 427867, 'sha256': 'aa9d8eb38543eed596dfadc931af74affba0a752e944dacc4c671bd0c5af32a3'}, 'ORIGINAL_PLAN.json': {'bytes': 58357, 'sha256': '432a394960e1523a9c09c3d53d7396eec71360fa3efc9ebeb2234f9af5d1c3d4'}, 'ORIGINAL_REQUEST.json': {'bytes': 503290, 'sha256': '87bddbaf86d871853defb0747c3ae3929202997f67adc443b2f40c93a2ea0d53'}, 'REQUIRED_TEN_FUNCTIONS.json': {'bytes': 103547, 'sha256': '45f891d288a03aa98d02d6a7d288b78ad0b014803499c1df272da34d2888a3be'}, 'CI_ADMISSION.py': {'bytes': 37615, 'sha256': '015be29c329201ec805be9883a6aea63ba444a9cb1a4b6a070a8cdb5eee5b7f0'}}
FACTORY_PIN={'bytes': 12175, 'sha256': '6afc7296070721e675a69eb39673b67c827a7f73af1d7500a060de2a81a0b7b5'}

def refusal_checks(A,q,lock,actual):
    results=[]
    def no_read(row):raise AssertionError('refusal must occur before physical reads')
    def rejects(name,call):
        try:call()
        except ValueError as e:results.append(dict(name=name,status='PASS_EXPECTED_REFUSAL',error=str(e)))
        else:raise AssertionError('missing refusal: '+name)
    for key,value in [('ready',False),('native',dict(q['native'],sha256='0'*64)),('source_index',dict(q['source_index'],sha256='0'*64)),('cases',q['cases'][:-1]),('patches',q['patches'][:-1])]:
        bad=copy.deepcopy(q);bad[key]=value
        rejects('request_'+key,lambda bad=bad:A.api_admit(no_read,bad,lock,actual))
    for key in ('cpu_seconds','alarm_seconds','timeout_seconds','memory_max_bytes','nice'):
        bad=copy.deepcopy(q);bad['resources'][key]+=1
        rejects('original_budget_'+key,lambda bad=bad:A.api_admit(no_read,bad,lock,actual))
    for key in ('counts','limits','required_functions'):
        bad=copy.deepcopy(lock)
        if key=='required_functions':bad[key].pop(next(iter(bad[key])))
        else:bad[key][next(iter(bad[key]))]+=1
        rejects('complete_common_'+key,lambda bad=bad:A.api_verify_ci_endpoint(no_read,bad,actual))
    rejects('unbound_actual',lambda:A.api_admit(no_read,q,lock,None))
    need(len(results)==14,'complete refusal population')
    return results

def complete_result(root,q,stdout,stderr):
    need(not stderr,'complete empty worker stderr')
    report_row,raw=observe(root/'REPORT.json');r=parse(raw)
    handoff_row,hraw=observe(root/'HANDOFF.json');h=parse(hraw)
    need(parse(stdout)==h and h==dict(status=r['status'],report=report_row,passed=r['passed'],planned=112,children=len(r['actual_children']),fatal=r['fatal']),'whole worker terminal summary and handoff')
    need(r['status']=='PASS_112_DEFAULT_OUTPUT_API_CASES'and r['passed']==r['planned_cases']==112 and r['fatal']is None and len(r['cases'])==len(r['actual_children'])==112,'all112 genuine complete native cases')
    need(r['native']==q['native']and r['source_index']==q['source_index']and r['source_client_members']==14 and r['changed_client_members']==3,'this current CI endpoint and full14 interface relation')
    need([x['case']for x in r['cases']]==q['cases'],'entire original case population and order')
    complex_cases=0
    for case,observed in zip(q['cases'],r['cases']):
        need(observed['status']=='PASS_DEFAULT_OUTPUT_CASE'and len(observed['outputs'])==2,'each complete original API case')
        need([x['entry']for x in observed['outputs']]==['method','function'],'both original public entry points')
        for output in observed['outputs']:
            need(output['values_hex']==case['expected_hex']and output['shape']==case['expected_shape']and output['dtype']=='bool'and output['requires_grad']is False and output['is_leaf']is True,'exact original values and metadata predicates')
        t=observed['transport']
        need(t['clean_eof']is True and t['exit_code']==0 and t['process_stopped']is True and t['cleanup_errors']==[] and t['error']is None,'complete native clean exit and EOF')
        if case['dtype']in('complex64','complex128'):complex_cases+=1
    need(complex_cases==18,'all18 original complex cases')
    expected_child=dict(executable=q['native']['path'],argv=[q['native']['path']],cwd=None,env={'PATH':''})
    need(all(c==expected_child for c in r['actual_children']),'all112 exact native launch declarations')
    need(r['original_copy112_execution']is False and r['original731_execution']is False and r['full_SOURCE_admission']is None and r['out_storage_qualified']is False and r['full_api_qualified']is False,'no broadened numerical or API qualification')
    inventory=r['complete_output_inventory']
    actual_names=set()
    for path in root.rglob('*'):
        need(not path.is_symlink(),'ordinary original API output tree')
        if path.is_file():actual_names.add(path.relative_to(root).as_posix())
    need(actual_names==set(inventory)|{'REPORT.json','HANDOFF.json'},'complete unchanged output inventory')
    for name,identity in inventory.items():
        p=PurePosixPath(name);need(not p.is_absolute()and '..'not in p.parts,'exact output inventory name')
        read(dict(path=str(root/name),**identity))
    return r,dict(report=report_row,handoff=handoff_row,original112_cases=True,original18_complex_cases=True,actual_native_children=112,whole_output_files=len(inventory)+2,whole_original_output_inventory_verified=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('package','native-report','machine-report','output'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--head',required=True)
    a=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated assertion-enabled Python')
    package=clean(a.package);out=clean(a.output);repo=clean(Path(__file__).parents[2])
    need(package==out.parent.parent/'capacity-prepare/result/package'and out.name=='result'and out.parent.name=='capacity-api112'and not out.exists()and repo not in out.parents and out not in repo.parents,'fresh current110 API result root')
    need(clean(a.native_report).parent.parent.parent==clean(a.machine_report).parent.parent.parent==out.parent.parent,'same CI run stage roots')
    out.mkdir(mode=0o700)
    result=dict(schema='heptatorch.current110.api112.ci-result.v1',status='FAIL_CURRENT110_API112',error=None,native_execution=False,execution_origin='new-independent-CI-execution',historical_H_job_completion_claimed=False,full_SOURCE_admission=None,runtime_qualified=False,full_pytorch_rewrite_complete=False)
    started=time.monotonic()
    try:
        self_row,self_raw=observe(clean(Path(__file__)))
        result['controller']=put(out,'CONTROLLER.py',self_raw)
        outer_limits=parse(observe(out.parent/'OBSERVED_LIMITS.json')[1])
        need(outer_limits['aggregate_memory_max_bytes']==536870912 and outer_limits['runtime_max_seconds']==130 and outer_limits['nice']==19 and outer_limits['service_CPU_quota']is None,'original API outer budget')
        cg=Path('/proc/self/cgroup').read_text();need(cg=='0::'+outer_limits['cgroup']+'\n','same actual API cgroup')
        cgp=Path('/sys/fs/cgroup').joinpath(*PurePosixPath(outer_limits['cgroup']).parts[1:])
        need((cgp/'memory.max').read_text().strip()=='536870912'and os.getpriority(os.PRIO_PROCESS,0)==19,'observed original aggregate API memory and nice')
        controls=repo/'tools/current_runtime/current110_api112'
        candidate_controls=repo/'tools/current_runtime/current110_capacity_apps'
        assets={}
        for name,identity in INPUT_PINS.items():assets[name]=read(dict(path=str((candidate_controls if name=='CI_ADMISSION.py'else controls)/name),**identity))
        factory_raw=read(dict(path=str(candidate_controls/'FACTORY.py'),**FACTORY_PIN))
        F=module('_current110_api112_factory',factory_raw,candidate_controls/'FACTORY.py')
        need(F.INPUT_PINS==INPUT_PINS,'closed original factory inputs')
        A=module('_current110_api112_ci_admission',assets['CI_ADMISSION.py'],candidate_controls/'CI_ADMISSION.py')
        lock,actual=A.ci_locks(observe,package,a.native_report,a.machine_report,a.head)
        files,fact=F.derive(assets,lock,actual,read,str(out/'probe'),sys.executable)
        result['prepared_files']={name:put(out,name,raw)for name,raw in files.items()}
        q=parse(files['REQUEST.ready.json']);bound_lock=parse(files['SOURCE_LOCK.json'])
        refusals=refusal_checks(A,q,bound_lock,actual)
        result['refusal_checks']=put(out,'REFUSAL_CHECKS.json',enc(refusals))
        execution=parse(files['EXECUTION.ready.json'])
        need(execution['args']==['-I','-S','-B','-c',files['RUN_PUBLIC_API.ready.py'].decode()]and execution['stdin'].encode()==files['REQUEST.ready.json']and execution['executable']==sys.executable and execution['env']=={}and execution['cwd']==str(repo),'whole exact CI controller launch')
        result.update(preparation=fact,source_index=q['source_index'],native=q['native'],resources=q['resources'],canonical_package=str(package),head=a.head)
        gc.collect()
        start=time.monotonic()
        with (out/'worker.stdout').open('xb')as stdout,(out/'worker.stderr').open('xb')as stderr:
            p=subprocess.Popen([execution['executable'],*execution['args']],stdin=subprocess.PIPE,stdout=stdout,stderr=stderr,cwd=repo,env={})
            p.communicate(files['REQUEST.ready.json']);code=p.returncode
            stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
        stdout_row,stdout_raw=observe(out/'worker.stdout');stderr_row,stderr_raw=observe(out/'worker.stderr')
        child=dict(argv=[execution['executable'],*execution['args']],cwd=str(repo),env={},pid=p.pid,exit_code=code,elapsed_seconds=time.monotonic()-start,stdin=pin(files['REQUEST.ready.json']),stdout=stdout_row,stderr=stderr_row,child_reaped=True)
        result['worker_process']=put(out,'WORKER_PROCESS.json',enc(child))
        need(type(code)is int and code==0,'original112 worker must actually exit0; complete original streams retained')
        native_result,proof=complete_result(out/'probe',q,stdout_raw,stderr_raw)
        need(native_result['source65_machine_admission']['native']==q['native']and native_result['source65_machine_admission']['source_index']==q['source_index']and native_result['source65_machine_admission']['all64_views_and_whole_stack_recomputed']is True,'worker re-executed complete common admission')
        result.update(status='PASS_CURRENT110_ORIGINAL112_DEFAULT_OUTPUT_API_CASES',native_execution=True,api_result=native_result,complete_actual_validation=proof,actual_native_children=112,planned_cases=112,passed=112,original18_complex_cases_passed=18)
    except BaseException as error:
        result.update(status='FAIL_CURRENT110_API112',error=dict(type=type(error).__name__,message=str(error)),traceback=traceback.format_exc())
    try:
        for fact in list(WATCH.values()):read(fact['input'])
        result['all_inputs_unchanged']=True
    except BaseException as error:
        result.update(status='FAIL_CURRENT110_API112',error=dict(type=type(error).__name__,message=str(error)),traceback=traceback.format_exc(),all_inputs_unchanged=False)
    result.update(watched_inputs=WATCH,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time(),maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    row=put(out,'REPORT.json',enc(result))
    print(json.dumps(dict(status=result['status'],report=row,planned=112,passed=result.get('passed',0),actual_native_children=result.get('actual_native_children',0),error=result['error']),sort_keys=True),flush=True)
    return 0 if result['status']=='PASS_CURRENT110_ORIGINAL112_DEFAULT_OUTPUT_API_CASES'else 1

if __name__=='__main__':raise SystemExit(main())
