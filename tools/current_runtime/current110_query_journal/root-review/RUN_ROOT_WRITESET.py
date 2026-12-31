import hashlib,importlib.util,json,subprocess,sys,time,zlib
from pathlib import Path
root=Path("/dev/shm/heptatorch-owner-journal-root-v9")
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
script=root/'VERIFY_QUERY_JOURNAL_WRITESET.py'
source=script.read_bytes();assert pin(source)=={'bytes':17779,'sha256':'415be9332c611e32b6580c03dfad05c0c5be592b37f635939174bc40488a6569'}
archive=Path('/tmp/heptatorch-numeric-query-journal-recovery-v2/archive/complete.zip')
h=hashlib.sha256()
with archive.open('rb')as f:
 while b:=f.read(1<<20):h.update(b)
archivepin={'bytes':archive.stat().st_size,'sha256':h.hexdigest()}
assert archivepin=={'bytes':273272619,'sha256':'b07b818361429de8c8040aa864119cb7e310f4093f72efa2d7a7096937096271'},archivepin
driver="import importlib.util; from pathlib import Path; p=Path("+repr(str(script))+"); s=importlib.util.spec_from_file_location('complete_original_writeset',p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); m.OUT=Path("+repr(str(root/'writeset-actual'))+"); m.main()"
started=time.monotonic()
try:
 p=subprocess.run(['python3','-c',driver],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
 out,err,code=p.stdout,p.stderr,p.returncode;timedout=False
except subprocess.TimeoutExpired as e:
 out,err,code=e.stdout or b'',e.stderr or b'',None;timedout=True
(root/'writeset.stdout.log').write_bytes(out);(root/'writeset.stderr.log').write_bytes(err)
report={'schema':'heptatorch.query-journal.v9.root-write-set-replay.v1','script':pin(source),'archive_complete_sha256_read':archivepin,'elapsed_seconds':time.monotonic()-started,'exit_code':code,'timed_out':timedout,'stdout':pin(out),'stderr':pin(err),'invocation':driver,'script_complete_final_read_unchanged':script.read_bytes()==source,'native_execution':None,'original3043_qualification':None}
(root/'WRITESET_PROCESS.json').write_bytes(enc(report))
assert code==0 and not timedout and report['script_complete_final_read_unchanged'],report
packed=(root/'writeset-actual/COMPLETE_WRITESET.json.zlib').read_bytes();d=zlib.decompressobj();proof=d.decompress(packed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
assert pin(proof)=={'bytes':4537114,'sha256':'482d756bd5d6e68ded0c2213918bb0d676c3ca0d5d031478805d0e9c6a838722'}
report['complete_original_proof_byte_equal']=True;report['proof']=pin(proof);report['compressed']=pin(packed);report['original_report']=json.loads((root/'writeset-actual/REPORT.json').read_bytes())
(root/'WRITESET_ROOT_REPORT.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
