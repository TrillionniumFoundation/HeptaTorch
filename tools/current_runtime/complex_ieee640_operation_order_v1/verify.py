"""Restore this complete bounded source packet; optional source/model replay starts no native/Torch."""
import argparse,base64,collections,hashlib,json,lzma,pathlib,shutil,stat,subprocess,sys,tarfile,time
ROOT=pathlib.Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  while b:=f.read(65536):n+=len(b);h.update(b)
 return n,h.hexdigest()
def physical(p):
 s=p.lstat();return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def safe(root,relative):
 p=pathlib.PurePosixPath(relative)
 need(not p.is_absolute() and p.parts and all(x not in ('','..','.') for x in p.parts),'unsafe path '+relative)
 return root.joinpath(*p.parts)
def save(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x') as f:json.dump(obj,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
class XZReader:
 def __init__(self,raw):
  self.raw=raw;self.dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);self.pending=b'';self.finished=False;self.n=0;self.h=hashlib.sha256()
 def _more(self):
  if self.finished:return
  if self.dec.eof:
   need(not self.dec.unused_data and self.raw.read(1)==b'','concatenated/trailing XZ bytes')
   need(self.dec.check==lzma.CHECK_CRC64,'archive must use CRC64')
   self.finished=True;return
  compressed=self.raw.read(65536) if self.dec.needs_input else b''
  need(compressed or not self.dec.needs_input,'truncated XZ stream')
  self.pending=self.dec.decompress(compressed,max_length=65536)
 def read(self,n=-1):
  need(n>=0,'bounded reads required')
  pieces=[];remaining=n
  while remaining:
   if self.pending:
    take=self.pending[:remaining];self.pending=self.pending[len(take):];pieces.append(take);remaining-=len(take)
   elif self.finished:break
   else:self._more()
  out=b''.join(pieces);self.n+=len(out);self.h.update(out);return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=pathlib.Path,required=True);ap.add_argument('--restore',action='store_true');ap.add_argument('--replay-model',action='store_true');ap.add_argument('--basis',type=pathlib.Path);ap.add_argument('--toolchain',type=pathlib.Path);a=ap.parse_args()
 need(not a.replay_model or a.restore,'model needs restore');need(not a.basis or(a.restore and a.toolchain),'basis needs restore/toolchain');a.output.mkdir(parents=True,exist_ok=False);start=time.monotonic();bound={}
 def bind(p):
  before=physical(p);need(stat.S_ISREG(before[2])and before[-1]==1,'regular single file');b=p.read_bytes();need(physical(p)==before,'stable read');bound[str(p)]=dict(physical=before,bytes=len(b),sha256=sha(b));return b
 mf=json.loads(bind(ROOT/'publication-manifest.json'));expected={}
 for row in mf['members']:
  need(row['path']not in expected,'unique public path');b=bind(safe(ROOT,row['path']));need((len(b),sha(b))==(row['bytes'],row['sha256']),'public bytes');expected[row['path']]=row
 need({p.relative_to(ROOT).as_posix()for p in ROOT.rglob('*')if p.is_file()}==set(expected)|{'publication-manifest.json'},'whole public population')
 index=json.loads(bind(ROOT/'complete-index.json'));members=index['members'];unique={x['sha256']:x for x in index['cas']};need(len(unique)==len(index['cas']),'unique content identities');need(len(members)==index['members_count']and len({x['path']for x in members})==len(members),'complete selected original population')
 by_sha=collections.defaultdict(list)
 for row in members:
  safe(pathlib.Path('.'),row['path']);need(row['sha256']in unique and row['bytes']==unique[row['sha256']]['bytes'],'complete selected content');by_sha[row['sha256']].append(row)
 archive=a.output/'source-records.tar.xz';h=hashlib.sha256();n=0
 with archive.open('xb')as f:
  for row in index['archive']['parts']:
   b=bind(safe(ROOT,row['path']));need(len(b)==row['encoded_bytes']and sha(b)==row['encoded_sha256'],'encoded part');need(b.endswith(b'\n')and b.count(b'\n')==1,'canonical LF');data=base64.b64decode(b[:-1],validate=True);need(base64.b64encode(data)+b'\n'==b and len(data)==row['bytes']and sha(data)==row['sha256'],'decoded part');f.write(data);h.update(data);n+=len(data)
 need((n,h.hexdigest())==(index['archive']['bytes'],index['archive']['sha256']),'whole XZ');seen=set();restored=a.output/'originals';restored_rows=[]
 with archive.open('rb')as raw:
  xr=XZReader(raw)
  with tarfile.open(fileobj=xr,mode='r|')as tf:
   for info in tf:
    need(info.isfile()and info.name.startswith('cas/')and len(info.name)==68,'regular content member');key=info.name[4:];need(key in unique and key not in seen and info.size==unique[key]['bytes']and info.mode==0o644,'member identity');mh=hashlib.sha256();mn=0;tmp=a.output/'member.tmp'
    with tf.extractfile(info)as src:
     dst=tmp.open('xb')if a.restore else None
     try:
      while b:=src.read(65536):
       mh.update(b);mn+=len(b)
       if dst:dst.write(b)
     finally:
      if dst:dst.close()
    need((mn,mh.hexdigest())==(unique[key]['bytes'],key),'whole member')
    if a.restore:
     for row in by_sha[key]:
      dest=safe(restored,row['path']);dest.parent.mkdir(parents=True,exist_ok=True)
      with tmp.open('rb')as src,dest.open('xb')as dst:shutil.copyfileobj(src,dst,65536)
      dest.chmod(row['mode']);need(digest(dest)==(row['bytes'],key)and stat.S_IMODE(dest.stat().st_mode)==row['mode'],'whole restored bytes/mode');restored_rows.append(dict(path=str(dest),original=row['original_path'],historical_physical=row['physical'],fresh_physical=physical(dest),bytes=row['bytes'],sha256=key))
     tmp.unlink()
    seen.add(key)
  while xr.read(65536):pass
  need(xr.finished and(xr.n,xr.h.hexdigest())==(index['tar']['bytes'],index['tar']['sha256']),'complete tar and single CRC64 XZ EOF')
 need(seen==set(unique),'no missing content');replays=[]
 if a.restore:
  S=restored/'semantic';D=S/'materialized-v1/delta';old=(D/'before/complex_scalar_binary_forward_v1.hepta').read_bytes();new=(D/'after/complex_scalar_binary_forward_v1.hepta').read_bytes();change=json.loads((D/'source-change.json').read_bytes())
  need((len(old),sha(old))==(change['old']['bytes'],change['old']['sha256'])and(len(new),sha(new))==(change['new']['bytes'],change['new']['sha256']),'complete function pins')
  uold=(D/'unit19.before.hepta').read_bytes();unew=(D/'unit19.after.hepta').read_bytes();decl=(D/'div64-import.hepta').read_bytes()
  need(unew.count(new)==1 and unew.count(decl)==1 and unew.replace(new,old).replace(decl,b'',1)==uold,'complete unit inverse')
  bm=json.loads((D/'manifest.before.json').read_bytes());am=json.loads((D/'manifest.after.json').read_bytes());rm=json.loads(json.dumps(am));rm['name']=bm['name'];rm['runtime']=bm['runtime']
  for row,previous in zip(rm['units'],bm['units'],strict=True):
   if row['name']=='scan3920v1_19':row['sha256']=previous['sha256']
  need(rm==bm,'complete manifest inverse')
  T=S/'tests/ieee640-v1';inv=json.loads((T/'whole-file-inverses.json').read_bytes())
  for label,before,after in [('worker','run_ieee.py','run_native_subject.py'),('comparer','verify_ieee.py','verify_new_subject.py')]:
   b=(T/before).read_bytes();v=(T/after).read_bytes().decode()
   for row in reversed(inv[label]['replacements']):need(v.count(row['after'])==row['count'],'exact inverse span');v=v.replace(row['after'],row['before'])
   need(v.encode()==b,'whole worker/comparer inverse')
  previous=json.loads((restored/'reference/comparison-v1/report.json').read_bytes());current=json.loads((S/'comparison640-v1/report.json').read_bytes());model=json.loads((S/'model-v1/report.json').read_bytes())
  need(previous['status']=='FAIL_DIFFERENTIAL'and previous['passed']==526 and previous['failed']==114,'original failed114 retained')
  need(current['status']=='PASS_DIFFERENTIAL'and current['cases']==current['passed']==640 and current['failed']==0 and current['raw_frames']==20480 and current['finite_max_ulps']==4,'actual complete frozen640 result')
  need(current['source_sha256']==change['source_sha256']and current['image']==dict(bytes=13950976,sha256='4f7f605fa9299400c97b58803b7b21d1e29ac0c8ebcd289ed630f434bec2b1e0'),'actual new subject')
  need(model['status']=='PASS_FINITE_MODEL'and not model['failures']['candidate_vs_torch']and not model['failures']['original_vs_native']and len(model['failures']['rejected_negative_zero_alpha_vs_torch'])==22,'full model including rejected hypothesis')
  for name in('forward32-v1','reverse32-v1'):
   result=json.loads((S/name/'report.json').read_bytes());need(result['status']=='PASS'and result['cases']==result['passed']==32 and result['image']==current['image'],'published64 actual result')
  sel=json.loads((S/'selection143-v1/report.json').read_bytes());need(sel['status']=='PASS'and sel['cases']==sel['passed_cases']==114 and sel['controls']==sel['passed_controls']==29,'selection143 actual')
  reg=json.loads((S/'regressions322-v1/report.json').read_bytes());nest=json.loads((S/'nested24-v1/report.json').read_bytes());need(reg['status']=='PASS'and reg['total']==reg['passed']==322 and nest['status']=='PASS'and nest['cases']==nest['passed']==24,'322 and24 actual')
  def run(label,argv,seconds):
   (a.output/(label+'.request.json')).write_text(json.dumps(dict(argv=[str(x)for x in argv],timeout_seconds=seconds),sort_keys=True,indent=2)+'\n')
   t=time.monotonic();p=subprocess.run([str(x)for x in argv],capture_output=True,timeout=seconds);(a.output/(label+'.stdout.bin')).write_bytes(p.stdout);(a.output/(label+'.stderr.bin')).write_bytes(p.stderr);row=dict(name=label,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(p.stdout),stderr_bytes=len(p.stderr),elapsed_seconds=time.monotonic()-t);save(a.output/(label+'.terminal.json'),row);need(p.returncode==0 and not p.stderr,'actual replay');replays.append(row)
  if a.replay_model:
   run('model',[sys.executable,'-I','-S','-B',S/'source/model.py','--root',restored/'reference','--output',a.output/'model-replay'],120);actual=json.loads((a.output/'model-replay/report.json').read_bytes());previous=json.loads((S/'model-v1/report.json').read_bytes())
   need(actual['status']==previous['status']=='PASS_FINITE_MODEL'and all(actual[k]==previous[k]for k in('cases','groups','failures','policy')),'complete finite model semantic report')
  if a.basis:
   run('materialize',[sys.executable,'-I','-S','-B',S/'source/generate.py','--basis',a.basis,'--toolchain',a.toolchain,'--output',a.output/'materialized-replay'],150)
   x=json.loads((a.output/'materialized-replay/source-report.json').read_bytes());oldr=json.loads((S/'materialized-v1/source-report.json').read_bytes());need(x==oldr,'full source/report reproduction')
  save(a.output/'restored-identities.json',restored_rows)
 for path,row in bound.items():need(physical(pathlib.Path(path))==row['physical']and digest(pathlib.Path(path))==(row['bytes'],row['sha256']),'public inputs unchanged')
 save(a.output/'public-inputs.json',bound);report=dict(status='PASS_COMPLETE_IEEE640_SOURCE_PACKET',selected_originals=len(members),logical_bytes=index['logical_bytes'],restored=a.restore,replays=replays,all_public_inputs_physically_unchanged=True,full_native_custody_included=False,native_executed=False,torch_executed=False,source33_qualified=False,original35_qualified=False,default_promoted=False,elapsed_seconds=time.monotonic()-start);save(a.output/'report.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
