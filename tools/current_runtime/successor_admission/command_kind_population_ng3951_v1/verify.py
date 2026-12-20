"""Restore every archived byte, then independently rerun all five proofs."""
import argparse,base64,gzip,hashlib,io,json,os,stat,subprocess,sys,tarfile,time
from pathlib import Path
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError(message)
def main():
 p=argparse.ArgumentParser();p.add_argument('--package',type=Path,default=Path(__file__).resolve().parent);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 index_raw=(a.package/'complete-source-evidence-index.json').read_bytes();index=json.loads(index_raw);pieces=[];cursor=0
 for row in index['pieces']:
  encoded=(a.package/row['file']).read_bytes();need(len(encoded)==row['file_bytes']and sha(encoded)==row['file_sha256'],'whole encoded piece')
  raw=base64.b64decode(encoded.strip(),validate=True);need(row['offset']==cursor and len(raw)==row['bytes']and sha(raw)==row['sha256'],'contiguous exact archive piece');pieces.append(raw);cursor+=len(raw)
 packed=b''.join(pieces);need(len(packed)==index['archive_bytes']and sha(packed)==index['archive_sha256'],'complete original gzip archive')
 h=hashlib.sha256();size=0
 with gzip.GzipFile(fileobj=io.BytesIO(packed),mode='rb')as stream:
  while True:
   chunk=stream.read(1<<20)
   if not chunk:break
   h.update(chunk);size+=len(chunk)
 need(size==index['raw_tar_bytes']and h.hexdigest()==index['raw_tar_sha256'],'complete decompressed original tar identity')
 restored=a.output/'restored';restored.mkdir();expected={r['path']:r for r in index['members']};need(len(expected)==len(index['members']),'unique archive inventory');seen={}
 with tarfile.open(fileobj=io.BytesIO(packed),mode='r|gz')as archive:
  for member in archive:
   relative=Path(member.name);need(member.isfile()and not relative.is_absolute()and '..'not in relative.parts and member.name in expected and member.name not in seen,'one safe regular inventoried member')
   row=expected[member.name];need(member.size==row['bytes']and member.mode==row['mode'],'member header identity')
   target=restored/relative;target.parent.mkdir(parents=True,exist_ok=True);digest=hashlib.sha256();count=0
   stream=archive.extractfile(member)
   with target.open('xb')as output:
    while True:
     chunk=stream.read(1<<20)
     if not chunk:break
     output.write(chunk);digest.update(chunk);count+=len(chunk)
   target.chmod(row['mode']);need(count==row['bytes']and digest.hexdigest()==row['sha256'],'every complete member SHA')
   seen[member.name]=dict(bytes=count,sha256=digest.hexdigest(),mode=stat.S_IMODE(target.stat().st_mode))
 need(set(seen)==set(expected),'complete member population restored')
 run=a.output/'independent-run';argv=[sys.executable,'-I','-S','-B',str(restored/'run_constructor_increment.py'),'--basis',str(restored/'inputs/basis'),'--artifact',str(restored/'inputs/artifact'),'--canonical',str(restored/'inputs/canonical800.hepta'),'--modules',str(restored/'source'),'--population',str(restored/'inputs/population'),'--output',str(run)]
 started=time.monotonic();process=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300);elapsed=time.monotonic()-started
 (a.output/'independent.stdout').write_bytes(process.stdout);(a.output/'independent.stderr').write_bytes(process.stderr)
 execution=dict(argv=argv,exit_code=process.returncode,elapsed_seconds=elapsed,stdout_bytes=len(process.stdout),stdout_sha256=sha(process.stdout),stderr_bytes=len(process.stderr),stderr_sha256=sha(process.stderr),stdin_inherited=True,timeout_seconds=300)
 (a.output/'independent-execution.json').write_text(json.dumps(execution,sort_keys=True,indent=2)+'\n');need(process.returncode==0 and not process.stderr,'independent source evaluator completed successfully')
 actual=json.loads((restored/'actual/report.json').read_bytes());fresh=json.loads((run/'report.json').read_bytes());need(actual['status']==fresh['status']=='PASS_CONDITIONAL_CONSTRUCTOR_LINKAGE_AND_ORIGINAL_REQUEST_INCREMENT','actual and independent status')
 compared=[]
 for name,row in actual['files'].items():
  first=(restored/'actual'/name).read_bytes();second=(run/name).read_bytes();need(first==second and len(first)==row['bytes']and sha(first)==row['sha256'],'whole proof object equality '+name)
  compared.append(dict(file=name,bytes=len(first),sha256=sha(first),whole_bytes_equal=True))
 for path,row in seen.items():
  p=restored/path;need(p.stat().st_size==row['bytes']and sha(p.read_bytes())==row['sha256']and stat.S_IMODE(p.stat().st_mode)==row['mode'],'restored source evidence unchanged '+path)
 report=dict(status='PASS_COMPLETE_RESTORE_AND_INDEPENDENT_SOURCE_PROOFS',index_sha256=sha(index_raw),archive_sha256=index['archive_sha256'],archive_bytes=len(packed),member_count=len(seen),member_bytes=sum(r['bytes']for r in seen.values()),every_member_verified=True,restored_members_unchanged=True,execution=execution,compared_complete_proof_objects=compared,native_executed=False,full_source33_admission='HOLD',qualification_transferred=False)
 (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k not in ['execution','compared_complete_proof_objects']}));return 0
if __name__=='__main__':raise SystemExit(main())
