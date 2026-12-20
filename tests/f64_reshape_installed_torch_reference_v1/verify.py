"""Restore all finite-reference originals and replay the fixed candidate comparison."""
import argparse,base64,hashlib,io,json,lzma,os,signal,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path,PurePosixPath
P=Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phy(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=phy(p);assert stat.S_ISREG(a[2])and a[3]==1 and p.resolve()==p;b=p.read_bytes();assert phy(p)==a;return b
def safe(s):
 p=PurePosixPath(s);assert p.as_posix()==s and p.parts and not p.is_absolute()and '..'not in p.parts and '\\'not in s;return p
def put(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert read(p)==b and stat.S_IMODE(p.lstat().st_mode)==mode
def snap(paths):return[dict(path=str(p),physical=phy(p),**pin(read(p)))for p in paths]
def unwrap(d):
 if d.get('status')=='fulfilled':d=d['value']
 assert not d.get('isError')
 if d.get('structuredContent'):
  d=d['structuredContent']
  while d.get('structuredContent'):d=d['structuredContent']
  return d
 return json.loads('\n'.join(c['text']for c in d['content']if c['type']=='text'))
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--output',type=Path,required=True);a.add_argument('--replay',action='store_true');args=a.parse_args();O=args.output.absolute();assert O.resolve()==O and not O.is_relative_to(P);O.mkdir(parents=True,exist_ok=False);at=time.monotonic()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 public=sorted(p for p in P.rglob('*')if p.is_file());pb=snap(public);put(O/'public-before.json',enc(pb))
 try:
  c=json.loads(read(P/'container.json'));assert c['schema']=='heptatorch.finite-installed-torch-container.v1';pieces=[]
  assert{r['path']for r in c['parts']}=={p.relative_to(P).as_posix()for p in(P/'parts').glob('*.b64')}
  for i,r in enumerate(c['parts']):
   assert r['path']=='parts/%04d.b64'%i;b=read(P/safe(r['path']));assert pin(b)==r['encoded']and b.count(b'\n')==1 and b.endswith(b'\n');raw=base64.b64decode(b[:-1],validate=True);assert base64.b64encode(raw)+b'\n'==b and pin(raw)==r['decoded'];pieces.append(raw)
  archive=b''.join(pieces);assert pin(archive)==c['archive'];decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=256<<20);raw=decoder.decompress(archive);assert decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64 and pin(raw)==c['raw_tar'];del pieces,archive,decoder
  index=None;seen=set();restored=[]
  with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as tar:
   for m in tar:
    assert m.isfile()and not m.linkname and m.mode==420;b=tar.extractfile(m).read()
    if index is None:
     assert m.name=='index.json'and pin(b)==c['index'];index=json.loads(b);put(O/'index.json',b);assert index['schema']=='heptatorch.finite-installed-torch-originals.v1'and len(index['members'])==c['count']==index['count'];objects={};names=set()
     for r in index['members']:
      safe(r['path']);assert r['path']not in names and 0<=r['mode']<=511;names.add(r['path']);objects.setdefault(r['sha256'],[]).append(r)
     assert len(objects)==c['unique_objects'];continue
    assert m.name.startswith('objects/');key=m.name[8:];assert key in objects and key not in seen and pin(b)['sha256']==key;seen.add(key)
    for r in objects[key]:
     assert pin(b)=={k:r[k]for k in('bytes','sha256')};p=O/'originals'/safe(r['path']);put(p,b,r['mode']);restored.append(p)
  assert seen==set(objects)and len(restored)==c['count']and sum(p.stat().st_size for p in restored)==c['logical_bytes'];del raw,b
  rb=snap(sorted(restored));put(O/'restored-before.json',enc(rb));R=O/'originals/root';keys={(r['bytes'],r['sha256'],r['mode'])for r in index['members']};registrations=0
  for name,expected in(('original',8),('inputs',19)):
   before=json.loads(read(R/(name+'-before.json')));after=json.loads(read(R/(name+'-after.json')));assert before==after and len(before)==expected
   for row in before:assert(row['bytes'],row['sha256'],stat.S_IMODE(row['physical'][2]))in keys;registrations+=1
  assert registrations==27
  actual=json.loads(read(R/'oracle-originals/report.json'));derived=json.loads(read(R/'installed-torch-reference.json'));assert actual['cases']==derived['cases']and actual['torch_git_version']==derived['torch_git_version']and actual['torch_version']==derived['torch_version']
  obs=json.loads(read(R/'whole-oracle-observations.json'));terminal=unwrap(obs['root_h_torch_oracle_check_status1_sdk']);assert terminal['exit_code']==0 and terminal['output_complete']and terminal['log_bytes']['stderr']['stored']==0 and not terminal['timed_out']
  assert read(P/'run.py')==read(R/'run.py')and read(P/'report.json')==read(R/'report.json')
  replay=None;equal=False
  if args.replay:
   F=O/'fresh-replay';F.mkdir();paths=['installed-torch-reference.json','reference-source-relation.json','whole-oracle-observations.json','upstream/target-commit.json','upstream/oracle-commit.json','upstream/target-tree.json','upstream/oracle-tree.json','upstream/target-pyproject.toml','upstream/oracle-pyproject.toml']
   for name in paths:p=R/name;put(F/name,read(p),stat.S_IMODE(p.lstat().st_mode))
   old=read(R/'run.py');code=old;changes=[(b"/tmp/HeptaTorch-numeric-native-fix-v1/native-first-v1",str(R/'inputs').encode()),(b"/tmp/heptatorch-root-flatten-review-v1/work/bindings/python/heptatorch",str(R/'inputs/bindings/heptatorch').encode())]
   for a,b in changes:assert code.count(a)==1;code=code.replace(a,b,1)
   inverse=code
   for a,b in reversed(changes):assert inverse.count(b)==1;inverse=inverse.replace(b,a,1)
   assert inverse==old;put(F/'run.py',code);put(O/'exact-controller-derivation.json',enc(dict(old=pin(old),new=pin(code),changes=[dict(old=a.decode(),new=b.decode(),occurrences=1)for a,b in changes],complete_inverse_identical=True)))
   argv=[sys.executable,'-I','-S','-B',str(F/'run.py')];put(O/'replay-request.json',enc(dict(argv=argv,cwd='/',timeout_seconds=300)));t=time.monotonic();expired=False
   with(O/'replay-stdout').open('xb')as so,(O/'replay-stderr').open('xb')as se:
    child=subprocess.Popen(argv,cwd='/',stdin=subprocess.DEVNULL,stdout=so,stderr=se,start_new_session=True)
    try:exit_code=child.wait(timeout=300)
    except subprocess.TimeoutExpired:expired=True;os.killpg(child.pid,signal.SIGKILL);exit_code=child.wait()
    so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
   replay=dict(exit_code=exit_code,timed_out=expired,elapsed_seconds=time.monotonic()-t,stdout=pin(read(O/'replay-stdout')),stderr=pin(read(O/'replay-stderr')),stdout_EOF=True,stderr_EOF=True);put(O/'replay-terminal.json',enc(replay));assert exit_code==0 and not expired and replay['stderr']['bytes']==0
   assert read(F/'native-cases.json')==read(R/'native-cases.json');rr=json.loads(read(F/'report.json'));assert rr['groups']==7 and rr['frames']==87 and rr['all_original_copied_control_inputs_physically_unchanged'];equal=True
   count=0
   for p in sorted((F/'cases').iterdir()):
    frames=[json.loads(l)for l in read(p/'frames.jsonl').decode().splitlines()]
    for kind in('request','response'):
     raw=read(p/(kind+'s.frames.bin'));offset=0
     for frame in frames:
      e=frame[kind];data=raw[offset:offset+e['bytes']];assert pin(data)=={k:e[k]for k in('bytes','sha256')};offset+=len(data)
     assert offset==len(raw)
    count+=len(frames)
   assert count==87
  ra=snap(sorted(restored));pa=snap(public);put(O/'restored-after.json',enc(ra));put(O/'public-after.json',enc(pa));assert rb==ra and pb==pa
  result=dict(status='PASS_COMPLETE_FINITE_REFERENCE_CUSTODY',originals=len(restored),logical_bytes=c['logical_bytes'],registered_input_occurrences=27,archive=c['archive'],single_crc64_xz=True,replay=replay,complete_numeric_results_identical=equal,all_public_and_restored_physical_identities_unchanged=True,strict_interoperability_qualified=False,source33_admitted=False,default_promoted=False,elapsed_seconds=time.monotonic()-at)
  put(O/'report.json',enc(result));print(json.dumps(result,sort_keys=True))
 except BaseException:
  put(O/'failure.json',enc(dict(traceback=traceback.format_exc(),qualified=False)));raise
if __name__=='__main__':main()
