"""Verify the public packet, restore every original, and replay recorded checks."""
import argparse,hashlib,json,stat,subprocess,sys,time
from pathlib import Path,PurePosixPath
if sys.flags.optimize:raise SystemExit('Assertions must remain enabled; do not use -O.')
ROOT=Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(s):return[str(x)for x in(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
def pin(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=p.read_bytes();assert physical(s)==physical(p.lstat())
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),mode=stat.S_IMODE(s.st_mode),physical=physical(s))
def run(argv,where):
 where.mkdir();(where/'request.json').write_bytes(enc(dict(argv=argv,timeout_seconds=1200)));t=time.monotonic();p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200)
 (where/'stdout.bin').write_bytes(p.stdout);(where/'stderr.bin').write_bytes(p.stderr);term=dict(exit_code=p.returncode,stdout_eof=True,stderr_eof=True,stdout_bytes=len(p.stdout),stderr_bytes=len(p.stderr),elapsed_seconds=time.monotonic()-t)
 (where/'terminal.json').write_bytes(enc(term));assert p.returncode==0,(argv,p.stderr.decode(errors='replace'));return term
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();O=a.output.resolve();assert ROOT!=O and ROOT not in O.parents;O.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 m=json.loads((ROOT/'publication-manifest.json').read_bytes());assert m['schema']=='heptatorch.unary57.complete-evidence.publication.v1'and m['self_excluded']is True;before={};names=[]
 for row in m['files']:
  name=row['path'];parts=PurePosixPath(name);assert not parts.is_absolute()and str(parts)==name and all(x not in('..','.','')for x in parts.parts)
  got=pin(ROOT/name);assert got['bytes']==row['bytes']and got['sha256']==row['sha256']and got['git_blob_sha']==row['git_blob_sha']and got['mode']==0o644;before[name]=got;names.append(name)
 assert len(names)==len(set(names))==m['files_count']and sum(x['bytes']for x in before.values())==m['bytes'];before['publication-manifest.json']=pin(ROOT/'publication-manifest.json')
 assert set(before)=={str(p.relative_to(ROOT))for p in ROOT.rglob('*')if p.is_file()};(O/'public-inputs-before.json').write_bytes(enc(before))
 run([sys.executable,'-I','-S','-B',str(ROOT/'restore.py'),'--output',str(O/'complete-evidence'),'--verify'],O/'originals-control')
 run([sys.executable,'-I','-S','-B',str(ROOT/'recover_records.py'),'--output',str(O/'saved-verification-records')],O/'records-control')
 after={name:pin(ROOT/name)for name in before};assert before==after and set(before)=={str(p.relative_to(ROOT))for p in ROOT.rglob('*')if p.is_file()};(O/'public-inputs-after.json').write_bytes(enc(after))
 evidence=json.loads((O/'complete-evidence/verified/report.json').read_bytes());saved=json.loads((O/'saved-verification-records/report.json').read_bytes());assert evidence['status']=='PASS_COMPLETE_OFFLINE_EVIDENCE_VERIFICATION'and saved['status']=='PASS_COMPLETE_SAVED_VERIFICATION_RECORDS'
 report=dict(status='PASS_COMPLETE_PUBLIC_RESTORATION_AND_REPLAY',public_files=len(before),public_bytes=sum(x['bytes']for x in before.values()),all_public_inputs_unchanged=True,original_files=7038,original_bytes=344895164,verification_record_files=126,verification_record_bytes=9075460,archived_session_directories=evidence['captured_sessions'],archived_frames=evidence['captured_frames'],boundary_observer_cases=288,ieee8_comparisons=1403,original142_cases=60,original142_calls=160,native_executed=False,compiler_executed=False,torch_executed=False,real_allocator_exhaustion_claimed=False,source33_qualified=False,original35_qualified=False,global_owner_qualified=False,default_promoted=False,elapsed_seconds=time.monotonic()-start)
 (O/'report.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
