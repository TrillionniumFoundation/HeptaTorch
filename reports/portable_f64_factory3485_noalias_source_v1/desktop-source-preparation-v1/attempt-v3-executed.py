"""Fresh source attempt gated by two official future fences and current unit absence."""
import hashlib,json,os,stat,subprocess,sys
from pathlib import Path
PYTHON=Path("/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12")
ARGS=json.loads("[\"-I\",\"-S\",\"-B\",\"/tmp/heptatorch-final3485-noalias-python31216-source-inputs-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_noalias_source_v1/source.py\",\"--parent-consumer\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/repository/tools/current_runtime/portable_training3478_cold_v1\",\"--parent-source-package\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/repository/tools/current_runtime/portable_training3478_source_v1\",\"--parent-prepared\",\"/tmp/heptatorch-final3485-entry-python31216-parent-source-c10d-v1\",\"--e891-consumer\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/repository/tools/current_runtime/portable_training3478_int64_source_v1\",\"--e891-prepared\",\"/tmp/heptatorch-final3485-entry-python31216-e891-source-c10d-v1\",\"--e891-module\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/repository/tools/current_runtime/typed_overlap_training3478_int64_argument_v1\",\"--successor-module\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/factory/producer\",\"--writer-basis\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/factory/writer-basis\",\"--factory-consumer\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/fixed/factory_consumer\",\"--fe-module\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/fixed/fe\",\"--fe-basis\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/fixed/fe_basis\",\"--argument-module\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/fixed/argument\",\"--argument-controls\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/fixed/argument_controls/controls.py\",\"--compatibility-module\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/fixed/compatibility\",\"--entry-module\",\"/tmp/heptatorch-final3485-entry-consumer-build-desktop-c10d-v1/entry-producer\",\"--output\",\"/tmp/heptatorch-final3485-noalias-python31216-complete-source-c10d-v3\",\"--expected-parent-report-sha256\",\"d2207be11ff762f627fe87b9d3bc4eaa3939abd85d303479c871f3db0ab94e64\",\"--expected-e891-report-sha256\",\"d2b7266e99ddf22d5e299abfdfd344a4af37b6b72c0e910b9d355c9a19fdee61\",\"--expected-inputs-sha256\",\"94c0fbec0348bc0b62af12ba026b379af3cc6b12828fecddbec8213686f36ab5\",\"--noalias-module\",\"/tmp/heptatorch-final3485-noalias-python31216-source-inputs-c10d-v1/noalias-producer\"]")
ANCESTORS=json.loads("[{\"job_id\":\"1a28a112587-774e-5e56\",\"request_digest\":\"8b07d8e36fecc408521163191be7c14cac94c74e90a53daff7d91fd6662fdb70\",\"fence_sha256\":\"4ec87b9100d83c56f95b47bcc58d76a2ce36cbbb618645542b849f11bb48cd05\",\"output\":\"/tmp/heptatorch-final3485-noalias-python31216-complete-source-c10d-v1\"},{\"job_id\":\"1a28a13abb1-774e-5e68\",\"request_digest\":\"7865b3bd679c814a446ff9384912c7d42258bdf87335f170188d101f623b5307\",\"fence_sha256\":\"813c385e6525ad827ae0e7ab6269d9a5ff06ebaae028541bea1ce056c84f4f39\",\"output\":\"/tmp/heptatorch-final3485-noalias-python31216-complete-source-c10d-v2\"}]")
PROBE=Path('/tmp/heptatorch-final3485-noalias-python31216-two-fences-review-c10d-v3')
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
record=dict(status='PASS_TWO_FUTURE_FENCES_AND_FOUR_UNIT_ABSENCE_READS_ONLY',historical_outcomes='UNKNOWN',
            prior_attempts=records,new_output=str(new),new_source_argv=[str(PYTHON),*ARGS],original_requests_replayed=False)
write(PROBE/'report.json',(json.dumps(record,sort_keys=True,indent=2)+'\n').encode())
os.execv(str(PYTHON),[str(PYTHON),*ARGS])
