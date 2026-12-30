"""Resume the unchanged checker from completed immutable phases, one layout at a time."""
from pathlib import Path
import json,os,re,resource,signal,subprocess,sys,time
import RUN_PHASES_LOCAL as P
C=P.C;N=P.N
PREVIOUS_DRIVER={'bytes':8429,'sha256':'b4ecdb4205ed96b50319f088db01070411c00daf41e20e8b9a13c177e7776090'}
PREFIX=P.PHASES[:5]
TASKS=['integer_case_%d_%02d'%(d,i) for d in (11,12) for i in range(20)]+P.PHASES[7:]
CASE_LIMITS=dict(P.LIMITS)  # Reuse the original local phase limits; production limits are untouched.

def identities():
    P.identities();C.need(C.pin((N/'RUN_PHASES_LOCAL.py').read_bytes())==PREVIOUS_DRIVER,'previous exact phase controller')
    C.need(len(TASKS)==50 and PREFIX==['typed_vm','admission','values','integer_layout_9','integer_layout_10'],'entire fixed completed prefix and remaining population')

def shapes():
    c=C.load_module(C.ORIGINAL_CASES,'original_fixed_resume_layouts')
    return [('scalar',[],[],0)]+list(c.GEOMETRIES)+[('vector%d-step%d'%(n,s),[n],[s],2) for n in (1,17,33,257) for s in (1,2)]

def child(name):
    identities();C.need(name in TASKS,'fixed remaining task');start=time.perf_counter()
    if name.startswith('integer_case_'):
        dtype,index=map(int,name.rsplit('_',2)[1:]);before,after,support,patch=C.source()
        label,shape,strides,offset=shapes()[index]
        result=C.check_memory_case(after,C.make_small(dtype,shape,strides,offset),label)
        limits=CASE_LIMITS
    else:result=P.run_phase(name);limits=P.LIMITS
    u=resource.getrusage(resource.RUSAGE_SELF)
    obj={'schema':'r54.logical-not.resumed-local-check-phase.v1','name':name,'result':result,
         'elapsed_seconds':time.perf_counter()-start,'cpu_seconds':u.ru_utime+u.ru_stime,'maxrss_kib':u.ru_maxrss,
         'checker':P.CHECKER,'vm':P.VM,'limits':limits,'native_executed':False,'Torch_executed':False}
    sys.stdout.buffer.write(C.enc(obj));sys.stdout.buffer.flush()

def prior():
    d=N/'checks-phased-v1';results={};records=[]
    for i,name in enumerate(PREFIX):
        p=d/(str(i).zfill(2)+'-'+name+'.PROCESS.json');r=json.loads(p.read_bytes())
        C.need(r['index']==i and r['name']==name and r['exit_code']==0,'complete actual passed prefix')
        raw=Path(r['stdout']['path']).read_bytes();err=Path(r['stderr']['path']).read_bytes()
        C.need(C.pin(raw)=={k:r['stdout'][k] for k in ('bytes','sha256')} and C.pin(err)=={k:r['stderr'][k] for k in ('bytes','sha256')} and not err,'exact original successful streams')
        obj=json.loads(raw);C.need(obj['name']==name and obj['checker']==P.CHECKER and obj['vm']==P.VM,'original check identity')
        results[name]=obj['result'];records.append({'process':r,'process_pin':C.pin(p.read_bytes())})
    failure=d/'05-integer_layout_11.PROCESS.json';failed=json.loads(failure.read_bytes())
    C.need(failed['exit_code']==-14 and failed['stdout']['bytes']==0 and failed['stderr']['bytes']==0,'keep original phase alarm without qualification')
    return results,records,{'path':str(failure),**C.pin(failure.read_bytes())}

def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)

PRIOR_RESUME={'bytes': 8155, 'sha256': '370755880a61b74ac72aa2aac635e4ac18469fe137278af2a7a17106b55d8baf'}

def completed_geometry_prefix(results):
    prior_path=N/'RESUME_PHASES_LOCAL.py'
    C.need(C.pin(prior_path.read_bytes())==PRIOR_RESUME,'exact previous complete resume controller')
    d=N/'checks-phased-v2';records=[]
    for i in range(11):
        name=TASKS[i];p=d/(str(i).zfill(2)+'-'+name+'.PROCESS.json');r=json.loads(p.read_bytes())
        C.need(r['index']==i and r['name']==name and r['exit_code']==0,'exact eleven completed geometry cases')
        raw=Path(r['stdout']['path']).read_bytes();err=Path(r['stderr']['path']).read_bytes()
        C.need(C.pin(raw)=={k:r['stdout'][k] for k in ('bytes','sha256')} and not err and C.pin(err)=={k:r['stderr'][k] for k in ('bytes','sha256')},'entire actual geometry streams')
        obj=json.loads(raw);C.need(obj['name']==name and obj['checker']==P.CHECKER and obj['vm']==P.VM,'exact original geometry checker')
        results[name]=obj['result'];records.append(r)
    f=d/'11-integer_case_11_11.PROCESS.json';failed=json.loads(f.read_bytes())
    C.need(failed['name']==TASKS[11] and failed['exit_code']==-14 and failed['stdout']['bytes']==failed['stderr']['bytes']==0,'retain original rank64 local alarm')
    return records,{'path':str(f),**C.pin(f.read_bytes())}

def all_remaining():
    identities();results,passed_prefix,failure=prior();records,geometry_alarm=completed_geometry_prefix(results);d=N/'checks-phased-v3';d.mkdir();start=time.perf_counter()
    for i,name in enumerate(TASKS):
        if i<11:continue
        limits=CASE_LIMITS if name.startswith('integer_case_') else P.LIMITS
        def setlimits():
            resource.setrlimit(resource.RLIMIT_CPU,(limits['cpu_seconds'],limits['cpu_seconds']))
            resource.setrlimit(resource.RLIMIT_AS,(limits['as_bytes'],limits['as_bytes']))
            os.nice(19);signal.alarm(limits['alarm_seconds'])
        out=d/(str(i).zfill(2)+'-'+name+'.stdout.json');err=d/(str(i).zfill(2)+'-'+name+'.stderr.log');t=time.perf_counter()
        with out.open('xb') as f,err.open('xb') as e:
            p=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'--phase',name],stdout=f,stderr=e,preexec_fn=setlimits,timeout=limits['outer_seconds'])
        row={'index':i,'name':name,'exit_code':p.returncode,'elapsed_seconds':time.perf_counter()-t,
             'stdout':{'path':str(out),**C.pin(out.read_bytes())},'stderr':{'path':str(err),**C.pin(err.read_bytes())},'limits':limits}
        records.append(row);write(d/(str(i).zfill(2)+'-'+name+'.PROCESS.json'),C.enc(row))
        print(json.dumps({'phase':name,'exit_code':p.returncode,'elapsed':row['elapsed_seconds'],'stdout_bytes':row['stdout']['bytes']},sort_keys=True),flush=True)
        if p.returncode!=0:
            write(d/'FAILED.json',C.enc({'records':records,'failed_phase':name,'qualification':False}));print(err.read_text(),flush=True);return
        raw=out.read_bytes();obj=json.loads(raw);C.need(not err.read_bytes() and obj['name']==name and obj['checker']==P.CHECKER and obj['vm']==P.VM,'complete remaining result and stream binding')
        results[name]=obj['result']
    C.need(list(results)==PREFIX+TASKS,'every required completed and resumed task')
    layout=[]
    for dtype in (9,10):layout.extend(results['integer_layout_'+str(dtype)]['rows'])
    for dtype in (11,12):layout.extend(results['integer_case_%d_%02d'%(dtype,i)] for i in range(20))
    for dtype in (0,1,2,4,5,6):layout.extend(results['legacy_layout_'+str(dtype)]['rows'])
    expected=[]
    for dtype in (9,10,11,12):expected.extend((dtype,x[0]) for x in shapes())
    c=C.load_module(C.ORIGINAL_CASES,'resumed_aggregate_expected')
    for dtype in (0,1,2,4,5,6):expected.extend((dtype,'legacy-'+x) for x in ('scalar',c.GEOMETRIES[0][0],c.GEOMETRIES[6][0],c.GEOMETRIES[9][0]))
    C.need([(x['dtype'],x['name']) for x in layout]==expected and len(layout)==104,'all original104 layout cases, exact order, no drop or substitution')
    C.need(len(results['typed_vm']['typed_cfg'])==49 and results['admission']['cases']==968 and len(results['admission']['rows'])==968,'complete original body/admission populations')
    C.need(results['failures']['cases']==19 and results['command']['cases']==180 and len(results['mutants'])==19,'all original refusal/control populations')
    C.need(results['population']['original_cases']==731 and results['population']['additional_cases']==244,'original731 and separate244 preserved')
    before,after,support,patch=C.source()
    report={'schema':'r54.logical-not.complete-resumed-local-checks.v1','status':'PASS_ALL_ORIGINAL_LOCAL_CHECKER_POPULATIONS',
            'checker':P.CHECKER,'vm':P.VM,'previous_driver':PREVIOUS_DRIVER,'resume_driver':C.pin(Path(__file__).read_bytes()),
            'passed_prefix':passed_prefix,'retained_phase_alarm':failure,'retained_geometry_alarm':geometry_alarm,'geometry_cases_reused':11,'resume_records':records,'complete_order':PREFIX+TASKS,
            'baseline_runtime':support['runtime'],'patched_functions':{k:{x:v[x] for x in ('before','after')} for k,v in patch['functions'].items()},
            'typed_cfg':results['typed_vm']['typed_cfg'],'vm_extension_checks':results['typed_vm']['vm'],
            'admission':results['admission'],'values':results['values'],'complete_layout_and_fill':{'cases':104,'rows':layout},
            'common_failures':results['failures'],'public_command':results['command'],'population':results['population'],'mutants':results['mutants'],
            'prior_monolithic_alarm':{'path':str(N/'checks-local-v1/PROCESS.json'),**C.pin((N/'checks-local-v1/PROCESS.json').read_bytes())},
            'elapsed_seconds':time.perf_counter()-start,'qualification':{'Torch_reference':False,'native':False,'full_SOURCE':False,'full_Owner':False},
            'boundary':'Same frozen checker and complete test population; immutable successful phases reused, remaining layouts run one original case per bounded process. No candidate source or checker predicate changed.'}
    write(d/'COMPLETE_RESULT.json',C.enc(report));print(json.dumps({'status':report['status'],'layout_cases':104,'preserved_prefix':5,'remaining_tasks':50,'elapsed':report['elapsed_seconds']},sort_keys=True),flush=True)

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--phase':child(sys.argv[2])
    elif len(sys.argv)==1:all_remaining()
    else:raise ValueError('fixed resume checker arguments')
