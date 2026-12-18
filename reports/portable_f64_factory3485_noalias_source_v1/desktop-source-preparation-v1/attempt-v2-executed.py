"""New source attempt only after the original unknown identity is fenced and absent."""
import hashlib,json,os,stat,subprocess,sys
from pathlib import Path
PYTHON=Path("/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12")
ARGS=json.loads("[\"-I\",\"-S\",\"-B\",\"/tmp/heptatorch-final3485-noalias-python31216-source-inputs-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_noalias_source_v1/source.py\",\"--parent-consumer\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/repository/tools/current_runtime/portable_training3478_cold_v1\",\"--parent-source-package\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/repository/tools/current_runtime/portable_training3478_source_v1\",\"--parent-prepared\",\"/tmp/heptatorch-final3485-entry-python31216-parent-source-c10d-v1\",\"--e891-consumer\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/repository/tools/current_runtime/portable_training3478_int64_source_v1\",\"--e891-prepared\",\"/tmp/heptatorch-final3485-entry-python31216-e891-source-c10d-v1\",\"--e891-module\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/repository/tools/current_runtime/typed_overlap_training3478_int64_argument_v1\",\"--successor-module\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/factory/producer\",\"--writer-basis\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/factory/writer-basis\",\"--factory-consumer\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/fixed/factory_consumer\",\"--fe-module\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/fixed/fe\",\"--fe-basis\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/fixed/fe_basis\",\"--argument-module\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/fixed/argument\",\"--argument-controls\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/fixed/argument_controls/controls.py\",\"--compatibility-module\",\"/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/fixed/compatibility\",\"--entry-module\",\"/tmp/heptatorch-final3485-entry-consumer-build-desktop-c10d-v1/entry-producer\",\"--output\",\"/tmp/heptatorch-final3485-noalias-python31216-complete-source-c10d-v2\",\"--expected-parent-report-sha256\",\"d2207be11ff762f627fe87b9d3bc4eaa3939abd85d303479c871f3db0ab94e64\",\"--expected-e891-report-sha256\",\"d2b7266e99ddf22d5e299abfdfd344a4af37b6b72c0e910b9d355c9a19fdee61\",\"--expected-inputs-sha256\",\"94c0fbec0348bc0b62af12ba026b379af3cc6b12828fecddbec8213686f36ab5\",\"--noalias-module\",\"/tmp/heptatorch-final3485-noalias-python31216-source-inputs-c10d-v1/noalias-producer\"]")
OLD=Path('/tmp/heptatorch-final3485-noalias-python31216-complete-source-c10d-v1')
PROBE=Path('/tmp/heptatorch-final3485-noalias-python31216-original-fence-review-c10d-v2')
JOB=Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28a112587-774e-5e56')
UNIT='hepta-runtime-job-1a28a112587-774e-5e56'
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,b):
    with p.open('xb') as f:f.write(b)
    p.chmod(0o644);need(p.read_bytes()==b,'complete output readback')
need(sys.executable==str(PYTHON) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
     and __debug__ and sys.version_info[:3]==(3,12,16),'exact isolated source interpreter')
need(pin(PYTHON.read_bytes())==dict(bytes=13363368,sha256='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'),'whole original source Python')
need(not PROBE.exists() and not PROBE.is_symlink(),'new reconciliation evidence root')
PROBE.mkdir();write(PROBE/'executed.py',Path(__file__).read_bytes())
matches=[]
for p in JOB.iterdir():
    if p.is_file() and not p.is_symlink() and p.stat().st_size==820:
        raw=p.read_bytes()
        if hashlib.sha256(raw).hexdigest()=='4ec87b9100d83c56f95b47bcc58d76a2ce36cbbb618645542b849f11bb48cd05':
            matches.append(str(p));write(PROBE/'original-official-fence.json',raw)
need(len(matches)==1,'complete exact immutable official original fence')
need(not OLD.exists() and not OLD.is_symlink(),'original output remains absent; history remains unknown')
rows=[]
for name,scope in [('user',['--user']),('system',[])]:
    argv=['/usr/bin/systemctl',*scope,'show',UNIT,'--no-pager','--property=LoadState,ActiveState,SubState,MainPID,ExecMainPID']
    p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15,check=False)
    write(PROBE/(name+'.stdout'),p.stdout);write(PROBE/(name+'.stderr'),p.stderr)
    fields=dict(x.split('=',1) for x in p.stdout.decode().splitlines() if '=' in x)
    row=dict(scope=name,argv=argv,exit_code=p.returncode,fields=fields,stdout=pin(p.stdout),stderr=pin(p.stderr))
    rows.append(row)
    need(fields.get('LoadState')=='not-found' and fields.get('ActiveState')=='inactive'
         and fields.get('MainPID','0')=='0' and fields.get('ExecMainPID','0')=='0','original unit absent in '+name+' scope')
need(not OLD.exists() and not OLD.is_symlink(),'original output remains absent after both actual unit reads')
NEW=Path(ARGS[ARGS.index('--output')+1])
need(not NEW.exists() and not NEW.is_symlink() and NEW!=OLD,'new separate actual source output')
record=dict(status='PASS_ORIGINAL_FUTURE_FENCE_AND_BOTH_UNIT_ABSENCE_ONLY',historical_original_outcome='UNKNOWN',
            old_output=str(OLD),new_output=str(NEW),official_fence_paths=matches,actual_unit_reads=rows,
            new_source_argv=[str(PYTHON),*ARGS],original_request_replayed=False)
write(PROBE/'report.json',(json.dumps(record,sort_keys=True,indent=2)+'\n').encode())
os.execv(str(PYTHON),[str(PYTHON),*ARGS])
