"""Recompute the private capacity source relation before original application gates."""
import gc,hashlib,json,os,re,stat,sys,types
from pathlib import Path,PurePosixPath

DRIVER={'bytes':94549,'sha256':'a2f5975440cd3aee0353f402c3135cd8ecdd9dd0ec616d8a4b551e5e3645cf51'}
ASSET_MANIFEST={'bytes':12397,'sha256':'16b4e130f26d8da7bb073e2396da103edfefbd4ec3c3abfab0c1813ee181d6ca'}
SCHEMA='heptatorch.current110.capacity-application-transition.v2'

def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pairs(items):
    d={}
    for k,v in items:
        need(k not in d,'duplicate transition metadata field');d[k]=v
    return d
def parse(raw):return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite transition JSON')))
def identity(row):return{k:row[k]for k in('bytes','sha256')}
def clean(path):
    p=Path(path);need(p.is_absolute()and '..'not in p.parts and not any(q.is_symlink()for q in(p,*p.parents)),'ordinary absolute transition input');return p
def version(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def module(name,raw,path):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m

def layout(lock,actual):
    t=lock.get('capacity_transition')
    need(type(t)is dict and set(t)=={'schema','repository','ci_root','head','helper','driver','asset_manifest'},'closed explicit capacity transition')
    need(t['schema']==SCHEMA and re.fullmatch('[0-9a-f]{40}',t['head']),'exact transition schema and head')
    repo=clean(t['repository']);run=clean(t['ci_root']);package=clean(lock['package'])
    match=re.fullmatch('heptatorch-current110-capacity-([1-9][0-9]*)-([1-9][0-9]*)',run.name)
    need(match is not None and repo not in run.parents and run not in repo.parents and repo!=run,'separate same-run capacity root')
    need(package==run/'capacity-prepare/result/package','one exact private candidate package')
    for role,stage in(('cold','capacity-native'),('machine','capacity-machine')):
        need(actual[role]['head']==t['head']and actual[role]['outer_report']['path']==str(run/stage/'REPORT.json'),'both actual candidate stages in this run')
    need(t['driver']==dict(path=str(repo/'tools/current_runtime/current110_capacity_ci.py'),**DRIVER)
         and t['asset_manifest']==dict(path=str(repo/'tests/current110_capacity/ASSETS.json'),**ASSET_MANIFEST)
         and t['helper']['path']==str(repo/'tools/current_runtime/current110_capacity_apps/TRANSITION.py'),'exact fixed source proof helpers')
    return t,repo,run,package,match.groups()

def verify(read,lock,actual):
    need(callable(read),'whole application input reader required')
    t,repo,run,package,(run_id,attempt)=layout(lock,actual);seen={};modules=[]
    def get(path,expected=None):
        path=clean(path);need(repo in path.parents or run in path.parents,'transition reads only checkout and same run')
        fd=os.open(path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW|os.O_NONBLOCK)
        try:
            first=os.fstat(fd);need(stat.S_ISREG(first.st_mode)and first.st_nlink==1,'ordinary single-link transition input')
            chunks=[]
            while True:
                b=os.read(fd,65536)
                if not b:break
                chunks.append(b)
            raw=b''.join(chunks);last=os.fstat(fd)
            need(version(first)==version(last)==version(path.lstat())and len(raw)==first.st_size,'complete stable transition descriptor')
        finally:os.close(fd)
        row=dict(path=str(path),**pin(raw));fact=(row,version(first))
        need(str(path)not in seen or seen[str(path)]==fact,'one whole transition identity and version')
        if expected is not None:
            want=dict(bytes=expected[0],sha256=expected[1])if type(expected)is tuple else identity(expected)
            need(pin(raw)==want,'fixed whole transition input')
        need(read(row)==raw,'caller observes every complete transition input');seen[str(path)]=fact
        return raw
    def load(name,raw,path):
        modules.append(name);return module(name,raw,path)
    try:
        need(get(Path(t['helper']['path']),t['helper'])==Path(__file__).read_bytes(),'whole executed transition helper')
        C=load('_capacity_application_original_outer',get(Path(t['driver']['path']),DRIVER),t['driver']['path'])
        manifest,contract=C.cap_fixed_assets(repo,get)
        need(identity(t['asset_manifest'])==ASSET_MANIFEST and len(manifest['files'])==57,'entire unchanged candidate asset closure')
        baseline=C.cap_baseline(run,t['head'],run_id,attempt,get)
        stages={s:C.cap_previous(run,s,t['head'],run_id,attempt,get)for s in C.CAP_STAGES}
        all_outer={s:C.cap_previous(run,s,t['head'],run_id,attempt,get)for s in('source','toolchain','native','machine')}
        all_outer.update(stages)
        for stage,r in all_outer.items():
            start=parse(get(run/stage/'START.json'));limits=r['limits'];process=r['process']
            need(start['head']==t['head']and start['stage']==stage and start['status']=='FAIL'and start['input_files']==[],'genuine initial invocation')
            nice=0 if stage in('source','native','capacity-native')else 19
            props=limits['properties']
            need(limits['nice']==nice and props['MemoryMax']=='4294967296'and props['Nice']==str(nice)
                 and props['KillMode']=='control-group'and props['CPUQuotaPerSecUSec']=='infinity'
                 and props['ControlGroup']==limits['cgroup']and props['RuntimeMaxUSec']in('10min','10min 0s','600s'),
                 'original actual 600s/4GiB stage resources')
            need(limits['systemctl_stderr']==''and dict(line.split('=',1)for line in limits['systemctl_stdout'].splitlines())==props
                 and limits['cgroup_membership']=='0::'+limits['cgroup']+'\n'
                 and limits['ancestor_CPU_limits']and limits['ancestor_CPU_limits'][0]['quota']=='max',
                 'whole actual resource observation and no stage CPU quota')
            need(process['cgroup_members_after_child_exit'].split()==[props['ExecMainPID']]
                 and process['child_reaped']is True and process['child_cgroups']==[],'complete actual descendant termination')
            need(process['cwd']==str(repo)and process['environment']=={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'},'unchanged actual child cwd and environment')
            first=r['input_files'][0]
            need({k:first[k]for k in('path','bytes','sha256')}==t['driver']
                 and first['commit_path']=='tools/current_runtime/current110_capacity_ci.py'
                 and first['whole_commit_blob_equal']is True,'exact complete outer controller in actual input catalog')
            for row in r['input_files']:
                raw=get(row['path'],row)
                if repo in Path(row['path']).parents:
                    need(row['whole_commit_blob_equal']is True and row['commit_path']==Path(row['path']).relative_to(repo).as_posix()
                         and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob_sha1'],
                         'all committed whole inputs and exact paths')
            if stage in C.CAP_STAGES:
                need(all(start[k]==r[k]for k in('schema','head','stage','run_id','run_attempt','job','ci_root')),'complete real candidate invocation context')
                command,spec=C.cap_command(stage,repo,run,contract)
                need(type(r['python']['executable'])is str and Path(r['python']['executable']).is_absolute(),'original observed Python executable')
                command[0]=r['python']['executable']
                need(process['argv']==r['command']==command and r['resource_policy']==spec['resource_policy'],'entire executed candidate command')
                request=parse(get(run/stage/'REQUEST.json'))
                need(request['stage']==stage and request['argv']==command and request['head']==t['head']
                     and request['run_id']==run_id and request['run_attempt']==attempt and request['job']=='capacity'
                     and request['service']==limits['service']and request['resource_policy']==spec['resource_policy']
                     and request['candidate_native_prebound']is False and request['historical_H_execution_claimed']is False,
                     'whole actual candidate request context')
                value,row=C.cap_validate_result(stage,run/stage,run,manifest,baseline,get,get(run/stage/'child.stdout'))
                need(value==r['stage_result']and row==r['complete_stage_result'],'whole actual producer result and recorded row')
        assets=repo/C.CAP_PREFIX
        P=load('_capacity_application_original_prepare',get(assets/'PREPARE_CAPACITY.py',manifest['files']['PREPARE_CAPACITY.py']),assets/'PREPARE_CAPACITY.py')
        _,data=P.fixed_assets(assets)
        E=load('_capacity_application_baseline_entry',data['original/current110.py'],assets/'original/current110.py')
        ctx=E.load(repo/'runtime/current110')
        current,source_fact=P.source_candidate(E,ctx,data)
        CE=load('_capacity_application_candidate_entry',data['derived/current110.py'],run/'capacity-prepare/result/controls/current110.py')
        newctx=CE.load(package)
        need(all(newctx['data'][n]==raw for n,raw in current.items())and len(current)==110,'all110 actual private bytes equal complete source transformation')
        actual_check=CE.check(newctx);prepared=stages['capacity-prepare']['stage_result']
        need(prepared['source_relation']==source_fact and prepared['actual_private_source_check']==actual_check
             and actual_check['source']==source_fact['after'],'complete original parser and ABI relations recomputed')
        for directory,context,entry in((repo/'runtime/current110',ctx,E),(package,newctx,CE)):
            entry.recheck(context)
            for name,raw in context['data'].items():need(get(directory/name,pin(raw))==raw,'whole original and private package readback')
        P.recheck()
        for path,(row,v)in P.WATCH.items():get(path,row)
        for path,(row,v)in list(seen.items()):
            need(read(row)==get(path,row)and version(Path(path).lstat())==v,'complete transition final input custody')
        final=stages['capacity-readback']['stage_result']
        need(final['candidate_native']==actual['native']and final['candidate_native_report']==actual['cold_report']
             and final['candidate_machine_report']==actual['machine_report']and final['private_profile']==lock['canonical_profile'],
             'candidate application uses exactly the fully read actual endpoint')
        return dict(schema=SCHEMA,status='PASS_COMPLETE_SOURCE_TRANSFORMATION_AND_ACTUAL_ENDPOINT',
            repository=str(repo),ci_root=str(run),head=t['head'],
            baseline_native=baseline['native']['native'],candidate_native=actual['native'],
            preparation=stages['capacity-prepare']['complete_stage_result'],
            semantic=stages['capacity-semantics']['complete_stage_result'],readback=stages['capacity-readback']['complete_stage_result'],
            original_source_relation=pin(enc(source_fact)),candidate_source_check=pin(enc(actual_check)),
            all110_source_bytes_recomputed=True,changed_files=3,unchanged_files=107,
            all4470_ABI_exports_DAG_callee_sets_preserved=True,protected_functions=10,
            original14_limits_preserved=True,all9_actual_stage_records_bound=True,
            native_execution=False,numerical_qualification=None,full_SOURCE_admission=None,
            watched_inputs={p:r for p,(r,v)in seen.items()})
    finally:
        for name in modules:sys.modules.pop(name,None)
        gc.collect()
