#!/usr/bin/env python3
"""Run each real profile production entry with complete local process capture."""
import argparse,hashlib,json,os,resource,signal,subprocess,sys,time,traceback
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
    need(not path.exists(),'create-only actual pipeline record');path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:need(stream.write(raw)==len(raw),'whole pipeline write');stream.flush();os.fsync(stream.fileno())
    need(path.read_bytes()==raw,'whole pipeline readback')
def limits():
    os.setsid();os.nice(19-os.getpriority(os.PRIO_PROCESS,0));resource.setrlimit(resource.RLIMIT_CPU,(1500,1500));resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--repository',type=Path,required=True);p.add_argument('--profile',choices=('r53','current110-scalartype'),required=True);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--build-first',type=Path);p.add_argument('--build-second',type=Path);p.add_argument('--observation',type=Path);p.add_argument('--evidence',type=Path);a=p.parse_args()
    repo=a.repository.resolve(strict=True);root=a.root.resolve();out=a.output.resolve();need(not root.exists() and not out.exists(),'fresh actual materialized profile and process records');out.mkdir(parents=True)
    label='current110' if a.profile=='current110-scalartype' else 'r53';control=repo/'tools/current_runtime'/('puretype_contract_'+label+'_v1')
    if label=='current110':
        need(a.build_first and a.build_second and a.observation and not a.evidence,'three complete original artifacts')
        material=['--build-first',str(a.build_first.resolve(strict=True)),'--build-second',str(a.build_second.resolve(strict=True)),'--observation',str(a.observation.resolve(strict=True))]
    else:
        need(a.evidence and not (a.build_first or a.build_second or a.observation),'original five exact R53 evidence roles');material=['--evidence',str(a.evidence.resolve(strict=True))]
    qualification='qualification-'+label;accounting='accounting-'+label
    commands=[('materialize',[sys.executable,'-I','-S','-B',str(control/'materialize.py'),*material,'--output',str(root)]),
              ('admit',[sys.executable,'-I','-S','-B',str(control/'run.py'),'--root',str(root),'--output',str(root/qualification)]),
              ('activate',[sys.executable,'-I','-S','-B',str(control/'activate_profile.py'),'--root',str(root),'--qualification',qualification,'--output',str(root/accounting)])]
    inputs={str(q):pin(q.read_bytes()) for q in (repo/'tools/acceptance_contracts.py',repo/'tools/check_acceptance.py',repo/'tools/acceptance_verifiers/puretype48_r53_v1.py',repo/'tools/acceptance_verifiers/puretype48_current110_v1.py',control/'materialize.py',control/'run.py',control/'activate_profile.py',repo/'tools/current_runtime/puretype_contract_r53_v1/SCOPE_INPUTS.json')}
    stages=[];started=time.monotonic();environment={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'}
    for name,argv in commands:
        stage=out/name;stage.mkdir();now=time.monotonic();child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=repo,env=environment,preexec_fn=limits);error=None
        try:stdout,stderr=child.communicate(timeout=1800)
        except BaseException:error=traceback.format_exc();os.killpg(child.pid,signal.SIGKILL);stdout,stderr=child.communicate(timeout=10)
        put(stage/'stdout',stdout);put(stage/'stderr',stderr)
        report={'name':name,'argv':argv,'cwd':str(repo),'environment':environment,'pid':child.pid,'exit_code':child.returncode,'elapsed_seconds':time.monotonic()-now,'stdout':pin(stdout),'stderr':pin(stderr),'stdout_EOF':True,'stderr_EOF':True,'child_reaped':True,'error':error,'local_bound':{'cpu_seconds':1500,'outer_seconds':1800,'RLIMIT_AS_bytes':4294967296,'nice':19},'local_RLIMIT_AS_claimed_as_aggregate_CI_memory':False}
        put(stage/'PROCESS.json',encode(report));stages.append(report)
        print(json.dumps({'stage':name,'exit_code':child.returncode,'elapsed_seconds':report['elapsed_seconds'],'stderr_bytes':len(stderr)},sort_keys=True),flush=True)
        if child.returncode!=0 or error is not None:break
    passed=len(stages)==3 and all(r['exit_code']==0 and r['error'] is None and r['stderr']['bytes']==0 for r in stages)
    acceptance=None
    if passed:
        acceptance=json.loads((root/accounting/'ACCEPTANCE.json').read_bytes())
        need(acceptance['accounting_status']=='PASS' and acceptance['full_upstream_schema_parity_count']==2 and acceptance['whole_project_status']=='HOLD' and acceptance['qualification_errors']==[] and all(acceptance['checks'].values()),'same actual full checker must count exactly the two complete declarations')
    for path,wanted in inputs.items():need(pin(Path(path).read_bytes())==wanted,'whole final source-control custody')
    report={'schema':'heptatorch.scalartype.production-chain.actual.v1','status':'PASS_REAL_MATERIALIZE_ADMIT_ACTIVATE_CHECK' if passed else 'FAIL','profile':a.profile,'root':str(root),'elapsed_seconds':time.monotonic()-started,'source_inputs':inputs,'stages':stages,'acceptance':acceptance,'default_R53_source_files_modified':False,'main_default_counts_changed':False,'new_native_execution':False,'new_reference_execution':False,'whole_pytorch_rewrite_complete':False}
    put(out/'REPORT.json',encode(report));print(json.dumps({'status':report['status'],'profile':a.profile,'elapsed_seconds':report['elapsed_seconds']},sort_keys=True));return int(not passed)
if __name__=='__main__':raise SystemExit(main())
