"""Fresh complete binding attempt gated by its official future fence and current unit absence."""
import hashlib,json,os,stat,subprocess,sys
from pathlib import Path
PYTHON=Path("/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12")
ARGS=json.loads("[\"-I\",\"-S\",\"-B\",\"/tmp/heptatorch-final3485-noalias-python31216-cold-inputs-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_noalias_cold_v1/binding.py\",\"--build\",\"/tmp/heptatorch-final3485-noalias-python31216-cold-A-c10d-v1\",\"--source-package\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/repository/tools/current_runtime/portable_training3478_source_v1\",\"--expected-source-report-sha256\",\"d2207be11ff762f627fe87b9d3bc4eaa3939abd85d303479c871f3db0ab94e64\",\"--expected-successor-report-sha256\",\"3e4a46ededd9b43ceab2f25e400983d6e336a7e6ba7dd0208240f775f0992533\",\"--expected-lock-sha256\",\"2b335d98d95f941f818564f40373d84446117ea3000250d2ffd61d431ae95fe5\",\"--output\",\"/tmp/heptatorch-final3485-noalias-python31216-cold-A-independent-bind-c10d-v2.json\"]")
ANCESTORS=json.loads("[{\"job_id\":\"1a28a34b075-774e-5f72\",\"request_digest\":\"17f6b39f27ded9ae4278b969aaaf3b426eea762348422a5661297907b0a2506c\",\"fence_sha256\":\"6abfb81b3106d11a7430403723966a009eaa05fd8dec72240810c490ea43b382\",\"output\":\"/tmp/heptatorch-final3485-noalias-python31216-cold-A-independent-bind-c10d-v1.json\"}]")
PROBE=Path('/tmp/heptatorch-final3485-noalias-python31216-cold-A-bind-fence-review-c10d-v2')
def need(x,m):
    if not x: raise AssertionError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,b):
    with p.open('xb') as f: f.write(b)
    p.chmod(0o644)
    need(p.read_bytes()==b,'whole original output readback')
need(sys.executable==str(PYTHON) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
     and __debug__ and sys.version_info[:3]==(3,12,16),'exact isolated source interpreter')
need(pin(PYTHON.read_bytes())==dict(bytes=13363368,sha256='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'),'whole original source Python')
need(not PROBE.exists() and not PROBE.is_symlink(),'fresh reconciliation output')
PROBE.mkdir()
write(PROBE/'executed.py',Path(__file__).read_bytes())
records=[]
for index,item in enumerate(ANCESTORS):
    job=Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs')/item['job_id']
    old=Path(item['output'])
    matches=[]
    for p in job.iterdir():
        st=p.lstat()
        if stat.S_ISREG(st.st_mode) and st.st_nlink==1 and st.st_size==820:
            raw=p.read_bytes()
            if hashlib.sha256(raw).hexdigest()==item['fence_sha256']:
                matches.append(str(p))
                write(PROBE/('%02d-official-fence.json'%index),raw)
    need(len(matches)==1,'whole fixed official fence '+item['job_id'])
    need(not old.exists() and not old.is_symlink(),'prior output absent; historical outcome remains UNKNOWN')
    rows=[]
    for name,scope in [('user',['--user']),('system',[])]:
        argv=['/usr/bin/systemctl',*scope,'show','hepta-runtime-job-'+item['job_id'],'--no-pager','--property=LoadState,ActiveState,SubState,MainPID,ExecMainPID']
        child=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15,check=False)
        write(PROBE/('%02d-%s.stdout'%(index,name)),child.stdout)
        write(PROBE/('%02d-%s.stderr'%(index,name)),child.stderr)
        fields=dict(line.split('=',1) for line in child.stdout.decode().splitlines() if '=' in line)
        rows.append(dict(scope=name,argv=argv,exit_code=child.returncode,fields=fields,stdout=pin(child.stdout),stderr=pin(child.stderr)))
        need(fields.get('LoadState')=='not-found' and fields.get('ActiveState')=='inactive'
             and fields.get('MainPID','0')=='0' and fields.get('ExecMainPID','0')=='0','prior unit absent in '+name+' scope')
    need(not old.exists() and not old.is_symlink(),'prior output remains absent after actual unit reads')
    records.append(dict(**item,official_fence_paths=matches,actual_unit_reads=rows,historical_outcome='UNKNOWN'))
new=Path(ARGS[ARGS.index('--output')+1])
need(not new.exists() and not new.is_symlink() and str(new) not in [x['output'] for x in ANCESTORS],'fresh independent source output')
record=dict(status='PASS_ONE_FUTURE_FENCE_AND_TWO_UNIT_ABSENCE_READS_ONLY',historical_outcomes='UNKNOWN',
            prior_attempts=records,new_output=str(new),new_binding_argv=[str(PYTHON),*ARGS],original_requests_replayed=False)
write(PROBE/'report.json',(json.dumps(record,sort_keys=True,indent=2)+'\n').encode())
os.execv(str(PYTHON),[str(PYTHON),*ARGS])
