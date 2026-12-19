#!/usr/bin/env python3
"""Re-read the original36 actual outputs with one whole-source binding correction."""
from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys
HERE=Path(__file__).resolve().parent
OUTPUT=Path('/tmp/HeptaTorch-saved3840-reshape36-pure-binding-v2-H-v1')
ACTUAL=Path('/tmp/HeptaTorch-saved3840-reshape36-native-H-v1/native')
CONSUMER=Path('/tmp/HeptaTorch-saved3840-public-consumer-binding-H-v1/bound/reshape36/package/native')
REFERENCE=Path('/tmp/HeptaTorch-f64-reshape113-reference-complete-originals-H-v2/complete-originals.tar.gz')
REPORT=dict(bytes=15179957,sha256='3ea919497b549a9b9dd3ec5f2a73919f52fb6c302205034fad315836886f3c17')
IMAGE=dict(bytes=13381632,sha256='8d7b99003ef84ed707a7e529b42e990a609d1ea36e3e3b25d786b0ad4e275aac')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'complete ordinary input');b=p.read_bytes();need(ident(s)==ident(p.lstat())and pin(b)==want,'complete unchanged actual input');return b,ident(s)
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated checked interpreter')
 os.umask(0o022);need(not OUTPUT.exists(),'fresh pure-only output');OUTPUT.mkdir()
 lockraw=(HERE/'stage-lock.json').read_bytes();lock=json.loads(lockraw)
 need(not any(p.is_symlink()for p in HERE.rglob('*'))and{p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={'stage-lock.json'}|{r['path']for r in lock['files']},'complete closed strict source')
 ledger={}
 for r in lock['files']:
  p=HERE/r['path'];b,s=read(p,{k:r[k]for k in('bytes','sha256')});need(stat.S_IMODE(p.stat().st_mode)==r['mode']==0o644,'whole frozen0644 source');ledger[r['path']]=(b,s)
 original,identity=read(ACTUAL/'report.json',REPORT)
 reference,ridentity=read(REFERENCE,dict(bytes=1927496,sha256='46f754a0b39ff124d59bdef209f196c31afe90548cd532fca27751563f3db20b'))
 module(HERE/'comparison/compare.py','whole3840_pure36_source').source()
 need(pin((HERE/'basis-process.py').read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original supervisor')
 P=module(HERE/'basis-process.py','whole_original_process');control=OUTPUT/'strict-control';control.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(HERE/'comparison/compare.py'),'--package',str(CONSUMER),'--actual',str(ACTUAL),'--reference-archive',str(REFERENCE),'--output',str(OUTPUT/'strict'),'--report-bytes',str(REPORT['bytes']),'--report-sha256',REPORT['sha256'],'--image-bytes',str(IMAGE['bytes']),'--image-sha256',IMAGE['sha256']]
 receipt=P.execute(argv,control,1200,cwd=HERE,mirror_stderr=False)
 need(receipt['started']and receipt['exit_code']==0 and receipt['stdout_EOF']and receipt['stderr_EOF']and receipt['stderr_bytes']==0 and not any(receipt.get(k)for k in('timed_out','forced_cleanup','cleanup_errors','running_descendants_after_cleanup','execution_error')),'original full pure process')
 raw=(OUTPUT/'strict/report.json').read_bytes();r=json.loads(raw)
 need(r['cases']==r['passed']==36 and r['failed']==r['difference_count']==0 and r['fields']==2240 and r['expected_snapshots']==179 and r['fixed_reference_snapshots']==160 and r['exact_refusals']==12 and r['negative_atomic_fields']==126 and len(r['negative_controls'])==21,'entire original36 strict populations')
 need(r['actual']==REPORT and r['image']==IMAGE and not r['native_executed']and not r['Torch_executed']and r['forbidden_execution_events']==[],'actual unchanged native and original pure scope')
 need(read(ACTUAL/'report.json',REPORT)==(original,identity)and read(REFERENCE,pin(reference))==(reference,ridentity),'whole inputs unchanged after pure')
 for name,(b,s)in ledger.items():need(read(HERE/name,pin(b))==(b,s),'every original/current source unchanged')
 result=dict(status='PASS_WHOLE_ORIGINAL36_AFTER_EXACT3840_SOURCE_BINDING',actual=REPORT,image=IMAGE,strict_report=pin(raw),cases=36,passed=36,failed=0,fields=2240,snapshots=179,frames=r['frames'],exact_refusals=12,original_phase_seconds=1200,original_outer_seconds=3600,process=receipt,source_stage_lock=pin(lockraw),whole_original_failed9645_outputs_unchanged=True,reference_reexecuted=False,native_executed=False,Torch_executed=False,original35_qualified=False,original_private_Owner_tables_qualified=False)
 (OUTPUT/'report.json').write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
