import hashlib,json,os,subprocess,time,zlib
from pathlib import Path
root=Path("/dev/shm/heptatorch-owner-journal-root-v9")
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
inputs={
'checker':(root/'CHECK_QUERY_JOURNAL_V9.py',{'bytes':16067,'sha256':'560445a189cbb80ea59386c3dde0ba04d330ea2839d3449bf375c792d539a22a'}),
'parser':(root/'VERIFY_QUERY_JOURNAL_WRITESET.py',{'bytes':17779,'sha256':'415be9332c611e32b6580c03dfad05c0c5be592b37f635939174bc40488a6569'}),
'runtime':(Path('/tmp/heptatorch-numeric-query-journal-recovery-v2/baseline/source82/tools/current_runtime/source/runtime.hepta'),{'bytes':15697409,'sha256':'38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'}),
'old':(Path('/tmp/heptatorch-numeric-query-journal-recovery-v2/baseline/source82/tools/current_runtime/source/units/owners.hepta'),{'bytes':20509,'sha256':'7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'}),
'new':(Path('/workspace/heptatorch-numeric-query-journal-recovery-v2/checkpoint/05-owners.hepta'),{'bytes':52179,'sha256':'91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c'})}
before={}
for k,(p,want) in inputs.items():
 b=p.read_bytes();assert pin(b)==want,(k,pin(b),want);before[k]=b
cmd=['python3',str(inputs['checker'][0]),'--runtime',str(inputs['runtime'][0]),'--old-owner',str(inputs['old'][0]),'--new-owner',str(inputs['new'][0]),'--output',str(root/'actual')]
t=time.monotonic()
try:
 p=subprocess.run(cmd,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
 code=p.returncode;out=p.stdout;err=p.stderr;timed_out=False
except subprocess.TimeoutExpired as e:
 code=None;out=e.stdout or b'';err=e.stderr or b'';timed_out=True
elapsed=time.monotonic()-t
(root/'stdout.log').write_bytes(out);(root/'stderr.log').write_bytes(err)
report={'schema':'heptatorch.query-journal.v9.root-control-execution.v1','command':cmd,'exit_code':code,'timed_out':timed_out,'elapsed_seconds':elapsed,'stdout':pin(out),'stderr':pin(err),'inputs':{k:{'path':str(p),**want}for k,(p,want) in inputs.items()},'complete_final_input_reads':all(p.read_bytes()==before[k]for k,(p,want)in inputs.items()),'native_qualification':None,'fresh65':None,'machine64':None,'original3043':None}
(root/'PROCESS.json').write_bytes(enc(report))
assert code==0 and not timed_out and report['complete_final_input_reads'],report
raw=(root/'actual/COMPLETE_PROOF.json.zlib').read_bytes();d=zlib.decompressobj();proof=d.decompress(raw)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
expected={'bytes':3354295,'sha256':'b16cddaa304e06d7f4243ae6ffa6e600004a68b376c475d5791d67d92f8dccc5'}
assert pin(proof)==expected,(pin(proof),expected)
report['complete_proof_equal_original']=True;report['proof']=pin(proof);report['compressed']=pin(raw);report['original_report']=json.loads((root/'actual/REPORT.json').read_bytes())
(root/'ROOT_REPORT.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
