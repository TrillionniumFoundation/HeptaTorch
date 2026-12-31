#!/usr/bin/env python3
"""Execute all original named-SGD112 and lifecycle52 on one current CI image."""
import argparse,ast,copy,hashlib,importlib.util,json,os,resource,stat,sys,time,traceback,types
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

FIXED = {'original_files': {'tests/integrated_compat_r53_v1/common.py': {'bytes': 7829, 'sha256': '2898490c9c252f2311f504ed287255f018418349e72898fac61c4c7c5ddad392'}, 'tests/integrated_compat_r53_v1/verify.py': {'bytes': 15075, 'sha256': 'cd767a69e8642248ed84c65fb18d67445b5b6890670aa170f11e47570d24379f'}, 'tests/integrated_compat_r53_v1/FROZEN_INPUTS.json': {'bytes': 4465, 'sha256': '035fa90fb485d4301b05b3492f0e06288a0ff46b28758ad9a7dfa3cc2f4a396e'}, 'tests/integrated_compat_r53_v1/FIXED_PLANS.json': {'bytes': 52729, 'sha256': '2db1b68d1d2a1721bd0163475d140b1f6eee1181cb1c21d51bc2766e0b04048c'}, 'tests/integrated_sgd_names_r54_v1/run.py': {'bytes': 8362, 'sha256': 'f08d5f81c6ef57686ba82b4ec5dbf23fd12f96c4b1e14be29b11d847b33a2f64'}, 'tests/integrated_sgd_names_r54_v1/qualify_current_c8fd.py': {'bytes': 9669, 'sha256': '88e70ff46067aa064a7a18ed347d79a15df5bcc6f17dfc8a0a379f67891850fe'}, 'tests/integrated_sgd_names_r54_v1/cases.py': {'bytes': 7869, 'sha256': 'bd7b7d865a1cabbe7040f18c5bb52467235d99c95fabb9ff23f25eb6d78f0ad2'}, 'tests/integrated_sgd_names_r54_v1/oracle.py': {'bytes': 2572, 'sha256': 'ae442ae215e38f0a608ed8eed7a1d2ca27fe15588f5c98704fc4e8b8f315c5be'}, 'tests/integrated_sgd_names_r54_v1/EXPECTED.json': {'bytes': 66197, 'sha256': '0300d063db4d4288b3b32238ec4256d2da1669e8e331e06f8484ba98e2754630'}, 'tests/integrated_sgd_names_r54_v1/FROZEN_INPUTS.json': {'bytes': 4204, 'sha256': 'e6e19ad9e7aba9761ef589e71d105fd62c91dd4a801e0fd6b0cd94d6733ccc49'}, 'tests/python_sgd_lifecycle_r52_v1/run.py': {'bytes': 15035, 'sha256': 'ce6602739995aa0b6bacfc411d6eb0a71523b8e1c5fba1ddfb1991ed98cbbcae'}, 'tests/page_cursor_native_r53_v1/run.py': {'bytes': 18870, 'sha256': 'a42abb0ead7f798b184256648e7d25f405ea5c2166143b533d1af58188a26f3d'}, 'tests/f32_multiaxis_sum_r53_v1/run.py': {'bytes': 14283, 'sha256': 'fb3e3f9124eef048730542e6f5d5998dc1dae3a9e236431f56bed374e90f92a7'}, 'tests/integrated_sgd_names_r54_v1/qualify.py': {'bytes': 8126, 'sha256': '14d60e57bda8935fe03dc33132847bfd0e4fc14e9900c51b28c4bbc319a7d97f'}, 'tests/python_adam_gradient_lifecycle_r53_v1/run.py': {'bytes': 17619, 'sha256': '3a444924f59e17e6bab830917736d7fc4b3b1f5eff256dd0e73eeea80da306b6'}, 'tests/python_adam_gradient_lifecycle_r53_v1/truthiness.py': {'bytes': 7973, 'sha256': 'acd7e8c426492fe7c7c88f2d6ea5895161dc990a615dd1312017f36c51a56bc5'}, 'tests/python_requires_grad_attribute_r53_v2/run.py': {'bytes': 13442, 'sha256': '838e4527aa913eb7ea45e63a9e2333f1879b2ba604f4435107653affbc34f813'}, 'tools/current_runtime/integrated_sgd_names_r54_v1/ci.py': {'bytes': 4729, 'sha256': '1642e5215dbfab6ce6547497e6c5d1feed1643acafde729aeff71bc86284898e'}, 'tools/current_runtime/integrated_sgd_names_r54_v1/upstream/LICENSE': {'bytes': 3464, 'sha256': 'bd018feef8825e88181c84eb7e3aa4eafb8f08a20d9fd6ef948569610c4a3e43'}, 'tools/current_runtime/integrated_sgd_names_r54_v1/upstream/optimizer.py': {'bytes': 52695, 'sha256': '4b0ecf48fa034f60e6ac1e5055846bbc907ec63c2f174b1bb81472354593075b'}, 'tools/current_runtime/integrated_sgd_names_r54_v1/upstream/sgd.py': {'bytes': 20307, 'sha256': 'a187e9eded4e5b6ac269b8000fe18688b84a8bad53be9daa670f73ab5456fd08'}}, 'bridge': {'bytes': 7627, 'sha256': 'cd7a5df6584bc190723f7bb2e359390148d40a7b860855f8e6c8c719a8d6b4d0'}, 'worker': {'bytes': 9449, 'sha256': '82fb3900180a04899d236fdd760857b1d7274eaed4940fa2b92f9cebdec66eea'}, 'inverse': {'bytes': 22566, 'sha256': '746cd238b6e1bd95700f0d9c13660b24f37144cccd814e931703a3596b4231b0'}, 'admission': {'bytes': 37615, 'sha256': '015be29c329201ec805be9883a6aea63ba444a9cb1a4b6a070a8cdb5eee5b7f0'}}
STAGE='capacity-sgd-lifecycle'
POLICY=dict(timeout_seconds=900,memory_max_bytes=4294967296,nice=19,cpu_quota=None)
ORIGINAL=dict(qualifier_seconds=900,group_seconds=600,native_session_seconds=120,child_cleanup_seconds=10,
              new_cpu_limit=None,new_memory_limit=None,new_outer_timeout=None)
ROLES=('client14','canonical-client14')
def whole_inverse(proof,original,derived):
    need(set(proof)=={'schema','before','after','steps','whole_forward_equal','whole_inverse_equal'},'complete whole source inverse shape')
    left=proof['before']['whole_utf8'].encode();right=proof['after']['whole_utf8'].encode()
    need(left==original and right==derived and pin(left)=={k:proof['before'][k]for k in('bytes','sha256')}and pin(right)=={k:proof['after'][k]for k in('bytes','sha256')},'both complete source endpoints')
    value=left
    for step in proof['steps']:
        removed=step['removed'].encode();inserted=step['inserted'].encode()
        need(pin(value)==step['before']and value.count(removed)==1 and value.index(removed)==step['offset'],'whole unique forward source step')
        value=value[:step['offset']]+inserted+value[step['offset']+len(removed):]
        need(pin(value)==step['after'],'whole forward source identity')
    need(value==right,'entire forward source')
    for step in reversed(proof['steps']):
        removed=step['removed'].encode();inserted=step['inserted'].encode();at=step['offset']
        need(pin(value)==step['after']and value[at:at+len(inserted)]==inserted,'entire reverse source step')
        value=value[:at]+removed+value[at+len(inserted):];need(pin(value)==step['before'],'whole reverse source identity')
    need(value==left and len(proof['steps'])==4,'all four complete source inverses')
    return dict(before=pin(original),after=pin(derived),whole_forward_equal=True,whole_reverse_equal=True,edits=4)

def validate_named_case(case,observed,expected):
    need(observed['case']==case,'original exact named-SGD case')
    need(observed['status']=='PASS'and observed['matches_reference']is True and observed['native_obligations_valid']is True,'original named-SGD success and object obligations')
    need(observed['observation']==expected,'complete original named-SGD reference observation')
    return True

def group_order():
    return [(kind,role,count)for kind,count in [('named',56),('lifecycle',26)]for role in ROLES]

def all_groups(invoke):
    for kind,role,count in group_order():
        try:
            result=invoke(kind,role,count)
            need(result['kind']==kind and result['role']==role and result['total']==count,'complete independent group identity')
        except BaseException as error:
            result=dict(kind=kind,role=role,total=count,status='FAIL',native_processes=0,
                        error=dict(type=type(error).__name__,message=str(error)),traceback=traceback.format_exc())
        yield result

def named_readback(directory,role,custody,plan,expected,page,C,stdout,stderr):
    need(not stderr,'empty original named-SGD stderr')
    report=C.read(directory/'REPORT.json')
    need(report['schema']=='heptatorch.sgd-named-parameters.r54.v1'and report['mode']=='native'and report['role']==role,'entire original named-SGD schema')
    need(report['plan']==plan and [x['case']for x in report['cases']]==plan and report['total']==len(report['cases'])==56,'all56 original named-SGD cases and order')
    need(report['runner']==FIXED['worker']and report['native']==custody['native']and report['source_index']==custody['source_index']and report['build_report']==custody['build_report']and report['limits']==custody['limits'],'this exact current image and original limits')
    need(report['all_inputs_unchanged']is True and report['changed_inputs']==[]and report['native_execution_performed']is True,'original native whole-input custody')
    need(report['reference_provenance']==expected['reference_provenance']and report['full_optimizer_contract_qualified']is report['full_pytorch_rewrite_complete']is False,'exact frozen reference scope and no broader qualification')
    need(report['complete_ci65_machine64_recomputed']is True and report['historical_H_job_completion_claimed']is False and report['full_SOURCE_admission']is report['original32_qualification']is None,'fresh CI machine admission scope')
    need((directory/'PLAN.json').read_bytes()==C.json_bytes(plan),'whole original named-SGD plan')
    observations={x['case']['name']:x['observation']for x in expected['cases']}
    transports=[];failures=[]
    for case,observed in zip(plan,report['cases']):
        need(C.read(directory/(case['name']+'.json'))==observed,'complete original per-case observation')
        try:validate_named_case(case,observed,observations[case['name']])
        except BaseException as error:failures.append(dict(case=case['name'],error=repr(error),original_result=observed))
        try:
            transport=C.trace_record(page,directory/case['name'],custody['native'])
            need(transport==observed['transport'],'whole original native transport')
            transports.append(transport)
        except BaseException as error:failures.append(dict(case=case['name'],transport_error=repr(error)))
    need(report['passed']==sum(x['status']=='PASS'for x in report['cases'])and report['native_processes']==len(transports)and report['native_frame_pairs']==sum(x['completed_frames']for x in transports),'truthful original named-SGD counts')
    lines=[parse(x)for x in stdout.splitlines()]
    need(len(lines)==57 and lines[:-1]==[dict(case=x['case']['name'],status=x['status'])for x in report['cases']],'whole original named-SGD stdout population')
    need(lines[-1]=={k:report[k]for k in('mode','status','passed','total','native_processes','native_frame_pairs')},'whole named-SGD terminal summary')
    return dict(status='PASS'if report['status']=='PASS'and report['passed']==56 and len(transports)==56 and not failures else'FAIL',
                passed=report['passed'],total=56,transports=transports,failures=failures,
                native_frame_pairs=sum(x['completed_frames']for x in transports),report=C.file_pin(directory/'REPORT.json'))

def lifecycle_readback(directory,role,custody,frozen,plans,page,C,V,stdout,stderr):
    need(not stderr,'empty original lifecycle stderr')
    spec=next(x for x in frozen['suites']if x['name']=='sgd26')
    role_files={n.removeprefix(role+'/'):identity for n,identity in custody['files'].items()if n.startswith(role+'/')}
    result=V.suite(directory,spec,plans['sgd26'],role_files,custody['native'],frozen,page)
    report=C.read(directory/'report.json')
    lines=[parse(x)for x in stdout.splitlines()]
    need(len(lines)==27 and lines[:-1]==[dict(case=x['case']['name'],status=x['status'],error=x.get('error',x.get('process_or_trace_error')))for x in report['cases']],'whole original lifecycle stdout population')
    need(lines[-1]=={k:report[k]for k in('status','passed','total','frames')},'whole original lifecycle terminal summary')
    need(report['numerical_oracle']=='independent exact dyadic arithmetic'and report['storage_lifetime_oracle']=='native weak lock and all eight Storage metadata words'and report['tensor_arithmetic']=='HIA native commands','original numerical and lifetime oracles')
    return dict(result,native_frame_pairs=result['capture_frames'])

def run_group(kind,role,count,out,bank,candidate,actual,qrow,bridge,custody,frozen,plans,plan,expected,page,C,V):
    name=kind+'-'+role;directory=out/name
    row=dict(kind=kind,role=role,total=count,status='FAIL',native_processes=0,error=None)
    if kind=='named':
        command=[sys.executable,'-I','-S','-B',str(bank/'tests/integrated_sgd_names_r54_v1/run.py'),
          '--mode','native','--candidate',str(candidate),'--source-index',actual['source_index']['path'],
          '--source-index-sha256',actual['source_index']['sha256'],'--binary',actual['native']['path'],
          '--expected-sha256',actual['native']['sha256'],'--build-report',actual['build']['path'],
          '--role',role,'--output',str(directory),'--ci-bridge',str(bridge),
          '--ci-request',qrow['path'],'--ci-request-sha256',qrow['sha256']]
    else:
        command=[sys.executable,'-I','-S','-B',str(bank/'tests/python_sgd_lifecycle_r52_v1/run.py'),
          '--client',str(candidate/role),'--binary',actual['native']['path'],'--expected-sha256',actual['native']['sha256'],
          '--output',str(directory),'--label','current110-same-ci-sgd-lifecycle']
    try:
        process=C.child(command,out,name,600);row['process']=process
        stdout_row,stdout=observe(out/(name+'.stdout'));stderr_row,stderr=observe(out/(name+'.stderr'))
        row['process_original']=observe(out/(name+'.process.json'))[0]
        need(process['command']==command and process['timeout_seconds']==600 and process['started']and process['stdout_EOF']and process['stderr_EOF']and not process['timed_out'],'actual original whole group termination')
        result=(named_readback(directory,role,custody,plan,expected,page,C,stdout,stderr)if kind=='named'else
                lifecycle_readback(directory,role,custody,frozen,plans,page,C,V,stdout,stderr))
        transports=result.get('transports',result.get('native_processes',[]))
        row.update(result,kind=kind,role=role,native_processes=len(transports),whole_original_transports=transports,stdout=stdout_row,stderr=stderr_row)
        need(process['exit_code']==(0 if result['status']=='PASS'else 1),'actual exit agrees with entire result')
        if process['status']!='PASS':row['status']='FAIL'
        need(row['total']==count,'unchanged complete group population')
    except BaseException as error:
        row.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error)),traceback=traceback.format_exc())
    return row

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in('package','native-report','machine-report','output'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--head',required=True);a=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'unoptimized isolated Python')
    repo=clean(Path(__file__).parents[2]);package=clean(a.package);out=clean(a.output)
    need(package==out.parent.parent/'capacity-prepare/result/package'and out.name=='result'and out.parent.name==STAGE and not out.exists()and repo not in out.parents and out not in repo.parents,'fresh original164 CI result')
    need(clean(a.native_report).parent.parent.parent==clean(a.machine_report).parent.parent.parent==out.parent.parent,'same actual CI run')
    out.mkdir(mode=0o700)
    report=dict(schema='heptatorch.current110.sgd112-lifecycle52.ci-result.v1',status='FAIL_CURRENT110_SGD112_AND_LIFECYCLE52',
      planned_named_cases=112,planned_lifecycle_cases=52,planned_native_processes=164,groups=[],native_execution=False,
      execution_origin='new-independent-CI-execution',historical_H_job_completion_claimed=False,
      historical_baseline112_not_rerun=True,original276_qualification=False,full_SOURCE_admission=None,
      original32_qualification=None,full_optimizer_contract_qualified=False,full_pytorch_rewrite_complete=False,error=None)
    started=time.monotonic()
    try:
        selfrow,selfraw=observe(clean(Path(__file__)));report['controller']=put(out,'CONTROLLER.py',selfraw)
        limits=parse(observe(out.parent/'OBSERVED_LIMITS.json')[1])
        need(limits['aggregate_memory_max_bytes']==POLICY['memory_max_bytes']and limits['runtime_max_seconds']==POLICY['timeout_seconds']and limits['nice']==19 and limits['service_CPU_quota']is None,'original900 wall bound and explicit independent CI memory envelope')
        need(Path('/proc/self/cgroup').read_text()=='0::'+limits['cgroup']+'\n','same observed application cgroup')
        cgp=Path('/sys/fs/cgroup').joinpath(*PurePosixPath(limits['cgroup']).parts[1:])
        need((cgp/'memory.max').read_text().strip()==str(POLICY['memory_max_bytes'])and os.getpriority(os.PRIO_PROCESS,0)==19,'actual aggregate memory and original nice')
        controls=repo/'tools/current_runtime/current110_sgd_lifecycle'
        bridge_path=repo/'tools/current_runtime/current110_capacity_apps/CI_BRIDGE.py';bridge_raw=read(dict(path=str(bridge_path),**FIXED['bridge']))
        B=module('_current110_sgd_lifecycle_bridge',bridge_raw,bridge_path)
        admission_path=repo/'tools/current_runtime/current110_capacity_apps/CI_ADMISSION.py'
        admission_raw=read(dict(path=str(admission_path),**FIXED['admission']))
        A=module('_current110_sgd_lifecycle_admission',admission_raw,admission_path)
        lock,actual=A.ci_locks(observe,package,a.native_report,a.machine_report,a.head)
        fact=A.api_verify_ci_endpoint(read,lock,actual)
        originals={name:read(dict(path=str(controls/'original'/name),**identity))for name,identity in FIXED['original_files'].items()}
        worker=read(dict(path=str(repo/'tools/current_runtime/current110_capacity_apps/SGD_RUN.py'),**FIXED['worker']))
        invraw=read(dict(path=str(repo/'tools/current_runtime/current110_capacity_apps/SGD_RUN_WHOLE_INVERSE.json'),**FIXED['inverse']))
        proof=whole_inverse(parse(invraw),originals['tests/integrated_sgd_names_r54_v1/run.py'],worker)
        report['worker_inverse']=put(out,'SGD_RUN_WHOLE_INVERSE.json',invraw)
        profile=parse(read(lock['canonical_profile']));candidate=out/'candidate110';candidate.mkdir()
        for name,identity in profile['files'].items():put(candidate,name,read(dict(path=str(package/name),**identity)))
        B.tree(candidate,profile['files'])
        bank=out/'original-repository';bank.mkdir()
        for name,raw in originals.items():put(bank,name,worker if name=='tests/integrated_sgd_names_r54_v1/run.py'else raw)
        report['original_worker']=put(out,'ORIGINAL_SGD_RUN.py',originals['tests/integrated_sgd_names_r54_v1/run.py'])
        q=dict(schema=B.REQUEST_SCHEMA,source_lock=lock,actual_lock=actual,candidate=str(candidate),
               bridge=dict(path=str(bridge_path),**FIXED['bridge']),admission=dict(path=str(admission_path),**FIXED['admission']))
        qrow=put(out,'ENDPOINT_REQUEST.json',enc(q));custody=B.custody(q)
        report['custody']=put(out,'CUSTODY.json',enc(custody))
        report['complete_admission']=put(out,'CI65_MACHINE64_ADMISSION.json',enc(fact))
        sys.path.insert(0,str(bank/'tests/integrated_compat_r53_v1'))
        import common as C
        import verify as V
        frozen,plans=C.frozen_inputs();page=C.page_module(frozen)
        cases=C.load_module(bank/'tests/integrated_sgd_names_r54_v1/cases.py','_fixed_current110_named_cases')
        plan=cases.plan();expected=parse(originals['tests/integrated_sgd_names_r54_v1/EXPECTED.json'])
        need(len(plan)==56 and expected['plan']==plan and expected['total']==56 and expected['status']=='PASS'and len(expected['cases'])==56,'complete original named reference and56-case plan')
        need(C.json_bytes(plan)==C.json_bytes([r['case']for r in expected['cases']]),'exact original reference case ordering')
        report.update(native=actual['native'],source_index=actual['source_index'],canonical_package=str(package),head=a.head,
            original_resources=ORIGINAL,ci_outer_policy=POLICY,whole_worker_relation=proof,
            reference_provenance=expected['reference_provenance'],original_frozen_inputs=pin(originals['tests/integrated_sgd_names_r54_v1/FROZEN_INPUTS.json']),
            current_source_qualified=False,source65_machine_admission_performed=True)
        for row in all_groups(lambda kind,role,count:run_group(kind,role,count,out,bank,candidate,actual,qrow,bridge_path,custody,frozen,plans,plan,expected,page,C,V)):
            report['groups'].append(row)
            print(json.dumps({k:row.get(k)for k in('kind','role','status','passed','total','native_processes','error')},sort_keys=True),flush=True)
        need([(r['kind'],r['role'],r['total'])for r in report['groups']]==group_order(),'all four complete current application groups ran independently')
        report.update(named_passed=sum(r.get('passed',0)for r in report['groups']if r['kind']=='named'),
                      lifecycle_passed=sum(r.get('passed',0)for r in report['groups']if r['kind']=='lifecycle'),
                      actual_native_processes=sum(r.get('native_processes',0)for r in report['groups']),
                      native_frame_pairs=sum(r.get('native_frame_pairs',0)for r in report['groups']))
        report['native_execution']=True if report['actual_native_processes']>0 else None
        if all(r['status']=='PASS'for r in report['groups'])and report['named_passed']==112 and report['lifecycle_passed']==52 and report['actual_native_processes']==164:
            report['status']='PASS_CURRENT110_SGD112_AND_LIFECYCLE52'
        for f in list(B.WATCH.values()):B.read(f['input'])
    except BaseException as error:
        report.update(status='FAIL_CURRENT110_SGD112_AND_LIFECYCLE52',error=dict(type=type(error).__name__,message=str(error)),traceback=traceback.format_exc())
    try:
        inventory={}
        for path in sorted(out.rglob('*')):
            need(not path.is_symlink(),'ordinary complete native evidence tree')
            if path.is_file():inventory[path.relative_to(out).as_posix()]=observe(path)[0]
        report['complete_output_inventory']=put(out,'COMPLETE_OUTPUT_INVENTORY.json',enc(inventory))
        for f in list(WATCH.values()):read(f['input'])
        report['all_inputs_unchanged']=True
    except BaseException as error:
        report.update(status='FAIL_CURRENT110_SGD112_AND_LIFECYCLE52',all_inputs_unchanged=False,
                      final_readback_error=dict(type=type(error).__name__,message=str(error)),final_readback_traceback=traceback.format_exc())
    report.update(watched_inputs=WATCH,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time(),
                  maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    row=put(out,'REPORT.json',enc(report))
    print(json.dumps(dict(status=report['status'],report=row,named_passed=report.get('named_passed',0),
      lifecycle_passed=report.get('lifecycle_passed',0),actual_native_processes=report.get('actual_native_processes',0),error=report['error']),sort_keys=True),flush=True)
    return 0 if report['status']=='PASS_CURRENT110_SGD112_AND_LIFECYCLE52'else 1

if __name__=='__main__':raise SystemExit(main())
