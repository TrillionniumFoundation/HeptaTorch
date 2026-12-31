#!/usr/bin/env python3
import hashlib,json,os,resource,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CONTROLS=ROOT/'repo/tools/current_runtime/current110_classification1799'
OUTPUT=ROOT/'original-controls-replayed-v1'
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def bounded():
    resource.setrlimit(resource.RLIMIT_CPU,(60,60))
    resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    os.nice(19)
OUTPUT.mkdir(mode=0o700,exist_ok=False)
before={p.name:pin(p.read_bytes())for p in CONTROLS.iterdir()if p.is_file()}
rows=[]
for role,command in [
    ('source-and-refusal',[sys.executable,'-I','-S','-B',str(CONTROLS/'CHECK_CLASSIFICATION1799_ROUTE.py'),
      '--controls',str(CONTROLS),'--classification-bank','/workspace/heptatorch-classification1799-recovery-v2/original92',
      '--runtime',str(ROOT/'canonical-runtime.hepta'),'--output',str(OUTPUT/'source-and-refusal')]),
    ('transport-and-workflow',[sys.executable,'-I','-S','-B',str(CONTROLS/'CHECK_CLASSIFICATION1799_READBACK.py'),
      '--controls',str(CONTROLS),'--workflow',str(ROOT/'repo/.github/workflows/current110-classification1799.yml'),
      '--output',str(OUTPUT/'transport-and-workflow')])]:
    started=time.monotonic()
    with (OUTPUT/(role+'.stdout')).open('xb')as out,(OUTPUT/(role+'.stderr')).open('xb')as err:
        p=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=out,stderr=err,preexec_fn=bounded,cwd=ROOT)
        timed_out=False
        try:code=p.wait(timeout=90)
        except subprocess.TimeoutExpired:timed_out=True;p.kill();code=p.wait(timeout=5)
        out.flush();err.flush();os.fsync(out.fileno());os.fsync(err.fileno())
    row={'role':role,'command':command,'exit_code':code,'timed_out':timed_out,'elapsed_seconds':time.monotonic()-started,
         'stdout':pin((OUTPUT/(role+'.stdout')).read_bytes()),'stderr':pin((OUTPUT/(role+'.stderr')).read_bytes()),
         'cpu_seconds':60,'outer_wall_seconds':90,'address_space_bytes':2147483648,'nice':19}
    rows.append(row)
    (OUTPUT/'PROCESS_RECORDS.json').write_bytes(enc(rows))
    assert code==0 and not timed_out,(role,code)
    result=json.loads((OUTPUT/role/'REPORT.json').read_bytes())
    row['actual_report']=pin((OUTPUT/role/'REPORT.json').read_bytes());row['checks_count']=result['checks_count'];row['refusals']=result['refusals']
after={p.name:pin(p.read_bytes())for p in CONTROLS.iterdir()if p.is_file()}
assert before==after
report={'status':'PASS_ALL_ORIGINAL_CLASSIFICATION_CONTROLS_WITH_REPAIRED_LAYOUT','processes':rows,'complete_inputs_unchanged':before,
        'native_executed':False,'Torch_executed':False,'new_formal_pipeline_qualification':None}
(OUTPUT/'REPORT.json').write_bytes(enc(report));print(json.dumps({'status':report['status'],'processes':rows},sort_keys=True))
