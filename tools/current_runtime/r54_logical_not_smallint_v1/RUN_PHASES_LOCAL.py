"""Partition one frozen source checker without removing any test population."""
from pathlib import Path
import hashlib,json,os,resource,signal,subprocess,sys,time
import CHECK_LOGICAL_NOT as C
N=Path(__file__).resolve().parent
CHECKER={'bytes':25534,'sha256':'158298a4b7238f0be9d72cd8b76dbeb1380d8443886002119bc2737f628f60be'}
VM={'bytes':12453,'sha256':'694ad428847d489d1bfe66cf60e3e884093bdb15545581cc48030b97ee3b314a'}
PHASES=['typed_vm','admission','values']+['integer_layout_'+str(x) for x in (9,10,11,12)]+['legacy_layout_'+str(x) for x in (0,1,2,4,5,6)]+['failures','command','population','mutants']
LIMITS={'cpu_seconds':60,'alarm_seconds':90,'outer_seconds':95,'as_bytes':1536*1024*1024,'nice':19}

def identities():
    C.need(C.pin((N/'CHECK_LOGICAL_NOT.py').read_bytes())==CHECKER,'frozen full original checker identity')
    C.need(C.pin((N/'HIA_VM.py').read_bytes())==VM,'frozen complete typed VM identity')

def run_phase(name):
    identities();C.need(name in PHASES,'fixed phase')
    before,after,support,patch=C.source()
    if name=='typed_vm':
        signatures={n:C.H.signature(t) for n,t in after.items()}
        return {'typed_cfg':{n:C.H.validate(C.H.parse(after[n]),signatures) for n in support['interpreted']},'vm':C.check_vm()}
    if name=='admission':return C.check_admission(before,after)
    if name=='values':return C.check_values(before,after)
    if name.startswith('integer_layout_'):
        dtype=int(name.rsplit('_',1)[1]);C.need(dtype in (9,10,11,12),'fixed integer dtype')
        c=C.load_module(C.ORIGINAL_CASES,'original_fixed_layout_'+str(dtype))
        shapes=[('scalar',[],[],0)]+list(c.GEOMETRIES)
        shapes += [('vector%d-step%d'%(n,s),[n],[s],2) for n in (1,17,33,257) for s in (1,2)]
        rows=[C.check_memory_case(after,C.make_small(dtype,shape,strides,offset),label) for label,shape,strides,offset in shapes]
        return {'cases':len(rows),'rows':rows}
    if name.startswith('legacy_layout_'):
        dtype=int(name.rsplit('_',1)[1]);C.need(dtype in (0,1,2,4,5,6),'fixed legacy dtype')
        c=C.load_module(C.ORIGINAL_CASES,'original_legacy_layout_'+str(dtype));vm=C.H.VM(before);rows=[]
        shapes=[('scalar',[],[],0),c.GEOMETRIES[0],c.GEOMETRIES[6],c.GEOMETRIES[9]]
        for label,shape,strides,offset in shapes:
            recipe=c.make(dtype,shape,strides,offset)
            a=C.check_memory_case(after,recipe,'legacy-'+label,vm);b=C.check_memory_case(before,recipe,'legacy-'+label,vm)
            for k in ('output_strides','count','result_bytes','source_unchanged','allocation_events'):
                C.need(a[k]==b[k],'original complete legacy memory comparisons')
            rows.append(a)
        return {'cases':len(rows),'rows':rows}
    if name=='failures':return C.check_common_failures(before,after)
    if name=='command':return C.check_command(after)
    if name=='population':return C.population()
    if name=='mutants':return C.mutants(before,after)
    raise ValueError('unhandled phase')

def child(name):
    start=time.perf_counter();result=run_phase(name);u=resource.getrusage(resource.RUSAGE_SELF)
    obj={'schema':'r54.logical-not.local-check-phase.v1','name':name,'result':result,
         'elapsed_seconds':time.perf_counter()-start,'cpu_seconds':u.ru_utime+u.ru_stime,'maxrss_kib':u.ru_maxrss,
         'checker':CHECKER,'vm':VM,'limits':LIMITS,'native_executed':False,'Torch_executed':False}
    sys.stdout.buffer.write(C.enc(obj));sys.stdout.buffer.flush()

def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)

def all_phases():
    identities();d=N/'checks-phased-v1';d.mkdir();process=[];results={};start=time.perf_counter()
    def limits():
        resource.setrlimit(resource.RLIMIT_CPU,(LIMITS['cpu_seconds'],LIMITS['cpu_seconds']))
        resource.setrlimit(resource.RLIMIT_AS,(LIMITS['as_bytes'],LIMITS['as_bytes']))
        os.nice(19);signal.alarm(LIMITS['alarm_seconds'])
    for i,name in enumerate(PHASES):
        out=d/(str(i).zfill(2)+'-'+name+'.stdout.json');err=d/(str(i).zfill(2)+'-'+name+'.stderr.log')
        t=time.perf_counter()
        with out.open('xb') as f,err.open('xb') as e:
            p=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'--phase',name],stdout=f,stderr=e,preexec_fn=limits,timeout=LIMITS['outer_seconds'])
        row={'index':i,'name':name,'exit_code':p.returncode,'elapsed_seconds':time.perf_counter()-t,
             'stdout':{'path':str(out),**C.pin(out.read_bytes())},'stderr':{'path':str(err),**C.pin(err.read_bytes())},'limits':LIMITS}
        process.append(row);write(d/(str(i).zfill(2)+'-'+name+'.PROCESS.json'),C.enc(row))
        print(json.dumps({'phase':name,'exit_code':p.returncode,'elapsed':row['elapsed_seconds'],'stdout_bytes':row['stdout']['bytes']},sort_keys=True),flush=True)
        if p.returncode!=0:
            write(d/'FAILED.json',C.enc({'processes':process,'first_failure':name,'qualification':False}));print(err.read_text(),flush=True);return
        C.need(not err.read_bytes(),'clean phase stderr')
        obj=json.loads(out.read_bytes());C.need(obj['name']==name and obj['checker']==CHECKER and obj['vm']==VM,'complete phase binding')
        results[name]=obj['result']
    C.need(list(results)==PHASES and len(PHASES)==17,'all seventeen phases in original order')
    before,after,support,patch=C.source();c=C.load_module(C.ORIGINAL_CASES,'aggregate_original_layouts')
    expected=[]
    shapes=['scalar']+[x[0] for x in c.GEOMETRIES]+['vector%d-step%d'%(n,s) for n in (1,17,33,257) for s in (1,2)]
    for dtype in (9,10,11,12):expected.extend((dtype,x) for x in shapes)
    for dtype in (0,1,2,4,5,6):expected.extend((dtype,'legacy-'+x) for x in ('scalar',c.GEOMETRIES[0][0],c.GEOMETRIES[6][0],c.GEOMETRIES[9][0]))
    layoutrows=[]
    for name in PHASES:
        if name.startswith(('integer_layout_','legacy_layout_')):
            part=results[name];C.need(part['cases']==len(part['rows']),'whole layout rows');layoutrows.extend(part['rows'])
    C.need([(x['dtype'],x['name']) for x in layoutrows]==expected and len(layoutrows)==104,'exact complete original104-case layout matrix')
    C.need(len(results['typed_vm']['typed_cfg'])==49,'entire49 interpreted body population')
    C.need(results['admission']['cases']==968 and len(results['admission']['rows'])==968,'entire admission population')
    C.need(results['failures']['cases']==19 and results['command']['cases']==180,'entire failure/protocol populations')
    C.need(len(results['mutants'])==19,'all original nineteen complete semantic mutants')
    C.need(results['population']['original_cases']==731 and results['population']['additional_cases']==244,'original plus separate new case plans')
    report={'schema':'r54.logical-not.complete-phased-local-checks.v1','status':'PASS_ALL_ORIGINAL_LOCAL_CHECKER_POPULATIONS',
            'checker':CHECKER,'vm':VM,'phased_driver':C.pin(Path(__file__).read_bytes()),'phase_order':PHASES,'processes':process,
            'baseline_runtime':support['runtime'],'patched_functions':{k:{x:v[x] for x in ('before','after')} for k,v in patch['functions'].items()},
            'typed_cfg':results['typed_vm']['typed_cfg'],'vm_extension_checks':results['typed_vm']['vm'],
            'admission':results['admission'],'values':results['values'],'complete_layout_and_fill':{'cases':104,'rows':layoutrows},
            'common_failures':results['failures'],'public_command':results['command'],'population':results['population'],'mutants':results['mutants'],
            'prior_monolithic_alarm':{'path':str(N/'checks-local-v1/PROCESS.json'),**C.pin((N/'checks-local-v1/PROCESS.json').read_bytes())},
            'elapsed_seconds':time.perf_counter()-start,'qualification':{'Torch_reference':False,'native':False,'full_SOURCE':False,'full_Owner':False},
            'boundary':'All original frozen checker functions and test rows are retained; layout matrix is partitioned by dtype. Complete HIA memory helpers execute; allocator/private/storage/Owner cuts remain explicit.'}
    write(d/'COMPLETE_RESULT.json',C.enc(report));print(json.dumps({'status':report['status'],'phases':17,'layout_cases':104,'elapsed':report['elapsed_seconds']},sort_keys=True),flush=True)

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--phase':child(sys.argv[2])
    elif len(sys.argv)==1:all_phases()
    else:raise ValueError('fixed local checker arguments')
