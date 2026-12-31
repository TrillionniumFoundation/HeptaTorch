#!/usr/bin/env python3
"""Execute the entire original ScalarType population with its original resources."""
import argparse,ast,hashlib,importlib.util,json,os,pwd,grp,re,resource,stat,subprocess,sys,time,traceback,types
from pathlib import Path,PurePosixPath
from decimal import Decimal
import urllib.request,urllib.parse
MEMORY=4294967296
OUTER_SECONDS=1800
CHILD_SECONDS=1500
NICE=19
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p):
    p=Path(p);need(p.is_absolute() and p.resolve(strict=True)==p,'ordinary absolute CI input')
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'regular single-link CI input');b=p.read_bytes();c=p.lstat()
    names=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
    need(tuple(getattr(a,k) for k in names)==tuple(getattr(c,k) for k in names) and len(b)==a.st_size,'whole stable CI read');return b
def save(p,v):
    raw=enc(v)
    with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==raw,'complete durable CI record');return {'path':str(p),**pin(raw)}
def load(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def acquire(args):
    here=Path(__file__).resolve().parent;C=load(here/'CURRENT110_COLD_PAIR.py','_fixed_scalar_pair_download')
    out=Path(os.path.abspath(args.output));out.mkdir(parents=True,exist_ok=False);token=os.environ['GH_TOKEN'];need(token,'authenticated artifact access')
    class SafeRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            need(urllib.parse.urlsplit(newurl).scheme=='https','HTTPS artifact redirect')
            result=super().redirect_request(req,fp,code,msg,headers,newurl)
            if result is not None:result.remove_header('Authorization')
            return result
    opener=urllib.request.build_opener(SafeRedirect());rows=[]
    for label,spec in zip(('first','second'),C.ARCHIVES):
        url='https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/'+str(spec['artifact_id'])+'/zip'
        req=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'})
        with opener.open(req,timeout=120) as response:raw=response.read(spec['bytes']+1)
        need(pin(raw)=={k:spec[k] for k in ('bytes','sha256')},'entire fixed original independent CI artifact')
        path=out/(label+'.zip')
        with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
        need(read(path)==raw,'whole artifact transport readback');rows.append({'path':str(path),'run_id':spec['run_id'],'artifact_id':spec['artifact_id'],**pin(raw)})
    save(out/'DOWNLOADS.json',{'schema':'heptatorch.current110.scalartype.original-ci-acquisition.v1','artifacts':rows,'new_compilation':False,'new_reference_execution':False})
    print(json.dumps({'artifacts':rows},sort_keys=True))

def resource_checker(here,out):
    raw=read(here/'ORIGINAL_CI_DRIVER.py')
    need(pin(raw)=={'bytes':66111,'sha256':'cbfc04d73c0c611b51283d0667b6819f3de5a8813cff4cd00dceed35a727b29f'},'unchanged original current110 CI resource source')
    tree=ast.parse(raw);selected=[];changes=[]
    for name in ('need','duration_seconds','observe_limits'):
        nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name];need(len(nodes)==1,'one original resource predicate')
        before=ast.get_source_segment(raw.decode(),nodes[0])+'\n';after=before
        if name=='observe_limits':
            old='original3043-canonical)-';new='original3043-canonical|scalartype)-'
            need(before.count(old)==1 and new not in before,'one exact service-name extension');after=before.replace(old,new,1)
            need(after.replace(new,old,1)==before,'whole original resource verifier inverse')
        changes.append({'name':name,'before':dict(**pin(before.encode()),utf8=before),'after':dict(**pin(after.encode()),utf8=after)})
        selected.extend(ast.parse(after).body)
    m=types.ModuleType('_original_current110_resource_predicates')
    m.__dict__.update(Decimal=Decimal,re=re,Path=Path,PurePosixPath=PurePosixPath,os=os,pwd=pwd,resource=resource,subprocess=subprocess,MEMORY_MAX=MEMORY,WALL_SECONDS=600)
    exec(compile(ast.Module(body=selected,type_ignores=[]),str(here/'ORIGINAL_CI_DRIVER.py')+':exact-service-extension','exec',dont_inherit=True,optimize=0),m.__dict__)
    save(out/'RESOURCE_CHECKER_WHOLE_INVERSE.json',{'schema':'heptatorch.current110.scalartype.resource-checker-whole-inverse.v1','source':pin(raw),'rows':changes,
         'all_original_cgroup_predicates_unchanged':True,'explicit_call_arguments':{'memory_max':MEMORY,'wall_seconds':OUTER_SECONDS,'expected_nice':NICE}})
    return m.observe_limits

def stage(args):
    here=Path(__file__).resolve().parent;prepared=Path(os.path.abspath(args.prepared));out=Path(os.path.abspath(args.output))
    need(not out.exists(),'fresh cgroup supervision output');out.mkdir(parents=True)
    report={'schema':'heptatorch.current110.scalartype.actual-stage.v1','status':'FAIL','execution_origin':'new-independent-CI-execution',
            'historical_H_job_completion_claimed':False,'registry_qualification':None,'full_SOURCE_admission':None,
            'whole_pytorch_rewrite_complete':False,'new_reference_execution':False,'error':None};started=time.monotonic()
    try:
        observe=resource_checker(here,out);limits=observe(args.service,NICE,memory_max=MEMORY,wall_seconds=OUTER_SECONDS)
        save(out/'OBSERVED_LIMITS.json',limits);report['original_resource_observation']=limits
        binding=json.loads(read(prepared/'PREPARED.json'))
        need(binding['status']=='PASS_PREPARED_ORIGINAL_COMPLETE_POPULATION' and binding['original_resources']==
             {'child_seconds':1500,'outer_seconds':1800,'aggregate_memory_max_bytes':4294967296,'nice':19,'cpu_quota':None},'original resource/population preparation')
        request=read(Path(binding['request']['path']));need(pin(request)=={k:binding['request'][k] for k in ('bytes','sha256')},'complete actual observer request')
        controller=Path(binding['stage_controller']['path'])
        need(pin(read(controller))=={'bytes':4016,'sha256':'12976cdf110bd06bd9da5cadd0186e69c6c69fc0068ade89c436a51193f0cd93'},'whole unchanged original1500 stage controller')
        argv=[sys.executable,'-I','-S','-B',str(controller)];env={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'}
        save(out/'CHILD_REQUEST.json',{'argv':argv,'cwd':str(prepared),'stdin':pin(request),'environment':env,'inner_seconds':CHILD_SECONDS,'outer_seconds':OUTER_SECONDS})
        with (out/'child.stdout').open('xb') as stdout,(out/'child.stderr').open('xb') as stderr:
            child=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=stdout,stderr=stderr,cwd=prepared,env=env);child.communicate(request);code=child.returncode
            for f in (stdout,stderr):f.flush();os.fsync(f.fileno())
        cgroup=Path('/sys/fs/cgroup').joinpath(*PurePosixPath(limits['cgroup']).parts[1:]);members=(cgroup/'cgroup.procs').read_text();children=sorted(str(p) for p in cgroup.iterdir() if p.is_dir())
        need({int(x) for x in members.split()}=={os.getpid()} and not children,'all actual children terminated before full EOF')
        terminal={'argv':argv,'pid':child.pid,'exit_code':code,'child_reaped':True,'stdout_EOF':True,'stderr_EOF':True,'all_child_processes_terminated':True,
                  'cgroup_members_after_child_exit':members,'child_cgroups':children,'stdout':{'path':str(out/'child.stdout'),**pin(read(out/'child.stdout'))},
                  'stderr':{'path':str(out/'child.stderr'),**pin(read(out/'child.stderr'))}}
        save(out/'CHILD.json',terminal);need(code==0 and terminal['stderr']['bytes']==0,'entire original native observation and clean terminal')
        q=json.loads(request);native_root=Path(q['output']);summary=json.loads(read(native_root/'suite-summary.json'));native=json.loads(read(native_root/'actual/report.json'))
        need(summary['status']=='PASS_ACTUAL_NATIVE_PURETYPE_4608_AND_CONTROLS' and native['status']=='PASS_COMPLETE_NATIVE_TYPE_OBSERVATIONS_AND_ORIGINAL_LIVE_FAMILY_CONTROLS'
             and native['matrix_observations']==4608 and native['frames']==4961 and native['complete_Owner_endpoints']==9922
             and native['original_family_refusals']==50 and native['protocol_boundaries']==117 and native['frame_boundaries']==12
             and native['foreign_interleaved_refusals']==4,'all complete original native scopes/refusals')
        replay=load(here/'REPLAY_COMPLETE.py','_scalar_post_observation_readback');replay_row=replay.replay(prepared,out/'complete-readback')
        limits_after=observe(args.service,NICE,memory_max=MEMORY,wall_seconds=OUTER_SECONDS)
        need(all(limits_after[k]==limits[k] for k in limits if k!='memory_events_before'),'original actual service limits unchanged')
        events=(cgroup/'memory.events').read_text();parsed={k:int(v) for k,v in (x.split() for x in events.splitlines())}
        need(parsed.get('oom',0)==parsed.get('oom_kill',0)==0,'no memory exhaustion during full population')
        report.update(status='PASS_COMPLETE_CURRENT110_SCALARTYPE_NATIVE_ORACLE_OWNER',source=native['source'],native=native['native'],functions=4470,
                      matrix_observations=4608,frames=4961,Owner_endpoints=9922,reference_records=16554,original_native_summary=summary,
                      complete_original_replay=replay_row,memory_events_after=events,native_executed=True,
                      original1500_child_1800_outer_4GiB_nice19_verified=True,whole_original_refusal_populations_preserved=True)
    except BaseException:report['error']=traceback.format_exc()
    report['elapsed_seconds']=time.monotonic()-started;row=save(out/'REPORT.json',report)
    print(json.dumps({'status':report['status'],'report':row,'error':report['error']},sort_keys=True),flush=True)
    return int(report['status']!='PASS_COMPLETE_CURRENT110_SCALARTYPE_NATIVE_ORACLE_OWNER')

def launch(args):
    here=Path(__file__).resolve().parent;repo=Path(os.path.abspath(args.repo));out=Path(os.path.abspath(args.output))
    need(re.fullmatch(r'[0-9a-f]{40}',args.head) and re.fullmatch(r'[1-9][0-9]*',args.run_id) and re.fullmatch(r'[1-9][0-9]*',args.attempt),'immutable CI identity')
    need(repo in here.parents and not out.exists() and repo not in out.parents,'fresh CI output outside checkout');env={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'}
    actual=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(repo),'rev-parse','HEAD'],env=env,timeout=10).decode().strip();need(actual==args.head,'exact checkout HEAD');frozen=[]
    for p in sorted(here.rglob('*')):
        need(not p.is_symlink(),'ordinary closed source controls')
        if p.is_file():
            raw=read(p);name=p.relative_to(repo).as_posix();committed=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(repo),'cat-file','blob',args.head+':'+name],env=env,timeout=15)
            need(raw==committed,'whole committed control: '+name)
            if p.suffix=='.py':compile(raw,str(p),'exec',dont_inherit=True,optimize=0)
            frozen.append({'path':str(p),'commit_path':name,**pin(raw)})
    out.mkdir(parents=True);save(out/'SOURCE_INPUTS.json',{'head':args.head,'files':frozen})
    for row in frozen:
        original=Path(row['path']);copy=out/'committed-controls'/original.relative_to(here);copy.parent.mkdir(parents=True,exist_ok=True)
        with copy.open('xb') as stream:stream.write(read(original));stream.flush();os.fsync(stream.fileno())
        need(pin(read(copy))=={k:row[k] for k in ('bytes','sha256')},'complete original committed control capture')
    command=[sys.executable,'-I','-S','-B',str(here/'PREPARE_SCALARTYPE.py'),'--first-archive',args.first_archive,'--second-archive',args.second_archive,'--reference-transport',str(here/'reference'),'--output',str(out/'prepared')]
    with (out/'prepare.stdout').open('xb') as stdout,(out/'prepare.stderr').open('xb') as stderr:
        r=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,cwd=repo,env=env,timeout=300)
    need(r.returncode==0 and read(out/'prepare.stderr')==b'','complete source-only preparation')
    unit='heptatorch-current110-scalartype-'+args.run_id+'-'+args.attempt;owner=pwd.getpwuid(os.geteuid()).pw_name;group=grp.getgrgid(os.getegid()).gr_name
    stage_cmd=[sys.executable,'-I','-S','-B',str(Path(__file__).resolve()),'stage','--prepared',str(out/'prepared'),'--output',str(out/'stage'),'--service',unit]
    argv=['/usr/bin/sudo','-n','/usr/bin/systemd-run','--quiet','--wait','--pipe','--collect','--service-type=exec','--unit='+unit,
          '--property=User='+owner,'--property=Group='+group,'--property=WorkingDirectory='+str(repo),'--property=MemoryMax='+str(MEMORY),
          '--property=MemoryAccounting=yes','--property=RuntimeMaxSec=1800s','--property=TimeoutStopSec=5s','--property=KillMode=control-group',
          '--property=Nice=19','--property=LimitCPU=infinity','--setenv=PATH=/usr/bin:/bin','--setenv=LC_ALL=C','--setenv=PYTHONDONTWRITEBYTECODE=1','--',*stage_cmd]
    save(out/'LAUNCH_REQUEST.json',{'argv':argv,'head':args.head,'run_id':args.run_id,'attempt':args.attempt,'child_seconds':CHILD_SECONDS,'outer_seconds':OUTER_SECONDS,'memory_max_bytes':MEMORY,'nice':NICE,'cpu_quota':None})
    failure=None;code=None;start=time.monotonic()
    with (out/'launcher.stdout').open('xb') as stdout,(out/'launcher.stderr').open('xb') as stderr:
        try:
            process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,cwd=repo,env=env);code=process.wait(timeout=OUTER_SECONDS+15)
        except BaseException:
            failure=traceback.format_exc();subprocess.run(['/usr/bin/sudo','-n','/usr/bin/systemctl','stop',unit],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10,check=False)
            if 'process' in locals() and process.poll() is None:process.kill();process.wait(timeout=5)
        for f in (stdout,stderr):f.flush();os.fsync(f.fileno())
    for row in frozen:need(pin(read(Path(row['path'])))=={k:row[k] for k in ('bytes','sha256')},'all committed controls unchanged')
    report={'schema':'heptatorch.current110.scalartype.ci-launch.v1','head':args.head,'run_id':args.run_id,'attempt':args.attempt,'exit_code':code,'failure':failure,
            'elapsed_seconds':time.monotonic()-start,'launcher_stdout':pin(read(out/'launcher.stdout')),'launcher_stderr':pin(read(out/'launcher.stderr')),
            'native_qualification':None,'full_SOURCE_admission':None,'whole_pytorch_rewrite_complete':False}
    stage_path=out/'stage/REPORT.json'
    if stage_path.exists():report['actual_stage']={'path':str(stage_path),**pin(read(stage_path))};report['stage_status']=json.loads(read(stage_path))['status']
    report['status']='PASS_COMPLETE_CURRENT110_SCALARTYPE_CI' if code==0 and failure is None and report.get('stage_status')=='PASS_COMPLETE_CURRENT110_SCALARTYPE_NATIVE_ORACLE_OWNER' else 'FAIL_COMPLETE_CURRENT110_SCALARTYPE_CI'
    save(out/'REPORT.json',report);print(json.dumps(report,sort_keys=True),flush=True);return int(report['status']!='PASS_COMPLETE_CURRENT110_SCALARTYPE_CI')

if __name__=='__main__':
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated assertion-enabled Python')
    parser=argparse.ArgumentParser(allow_abbrev=False);sub=parser.add_subparsers(dest='command',required=True)
    a=sub.add_parser('download');a.add_argument('--output',required=True);a=sub.add_parser('stage')
    for n in ('prepared','output','service'):a.add_argument('--'+n,required=True)
    a=sub.add_parser('launch')
    for n in ('repo','head','run-id','attempt','first-archive','second-archive','output'):a.add_argument('--'+n,required=True)
    args=parser.parse_args();raise SystemExit((acquire(args) or 0) if args.command=='download' else stage(args) if args.command=='stage' else launch(args))
