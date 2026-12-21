"""Verify and optionally restore the complete source-entry custody; never execute native/Torch."""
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
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=pathlib.Path,required=True);ap.add_argument('--restore',action='store_true');ap.add_argument('--replay-audit',action='store_true');a=ap.parse_args()
 need(not a.replay_audit or a.restore,'--replay-audit requires --restore')
 a.output.mkdir(parents=True,exist_ok=False);begun=time.monotonic();bound={}
 def bind(p):
  before=physical(p);need(stat.S_ISREG(before[2]) and before[-1]==1,'single regular public file '+str(p))
  raw=p.read_bytes();need(physical(p)==before,'public file changed during read')
  bound[str(p)]={'bytes':len(raw),'sha256':sha(raw),'physical':before,'mode':stat.S_IMODE(before[2])};return raw
 manifest=json.loads(bind(ROOT/'publication-manifest.json'));expected={}
 for row in manifest['members']:
  need(row['path'] not in expected,'duplicate public path');expected[row['path']]=row
  raw=bind(safe(ROOT,row['path']));need(len(raw)==row['bytes'] and sha(raw)==row['sha256'],'public complete bytes '+row['path'])
 actual={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file()}
 need(actual==set(expected)|{'publication-manifest.json'},'exact public member population')
 index=json.loads(bind(ROOT/'complete-index.json'));members=index['members'];unique={x['sha256']:x for x in index['cas']}
 need(len(unique)==len(index['cas']),'duplicate CAS row')
 need(len(members)==index['members_count'] and len({x['path'] for x in members})==len(members),'exact original population')
 by_sha=collections.defaultdict(list);originals={}
 for row in members:
  safe(pathlib.Path('.'),row['path']);need(row['sha256'] in unique and row['bytes']==unique[row['sha256']]['bytes'],'original CAS coverage')
  originals[row['path']]=row;by_sha[row['sha256']].append(row)
 need(sum(x['bytes'] for x in members)==index['logical_bytes'],'logical original byte total')
 observed=index['observed_inputs'];need(len(observed)==731,'complete observed population')
 for old,row in observed.items():
  key='current/real-entry-v1/actual-v1/'+row['cas'];need(key in originals,'observed CAS original '+old)
  x=originals[key];need(x['bytes']==row['bytes'] and x['sha256']==row['sha256'],'whole observed bytes '+old)
 archive=a.output/'complete-originals.tar.xz';h=hashlib.sha256();n=0
 with archive.open('xb') as f:
  for row in index['archive']['parts']:
   raw=bind(safe(ROOT,row['path']));need(len(raw)==row['encoded_bytes'] and sha(raw)==row['encoded_sha256'],'encoded part')
   need(raw.endswith(b'\n') and raw.count(b'\n')==1,'canonical base64 LF');data=base64.b64decode(raw[:-1],validate=True)
   need(base64.b64encode(data)+b'\n'==raw and len(data)==row['bytes'] and sha(data)==row['sha256'],'decoded part')
   f.write(data);n+=len(data);h.update(data)
 need((n,h.hexdigest())==(index['archive']['bytes'],index['archive']['sha256']),'complete archive bytes')
 restored=a.output/'originals';restored_rows=[];seen=set();selected={}
 selected_keys={'current/real-entry-v1/actual-v1/report.json','audit-final/actual-v1/report.json','current/prepared-v3/strict-build-reader-gap.json'}
 selected_hashes={originals[k]['sha256']:k for k in selected_keys}
 with archive.open('rb') as raw:
  xr=XZReader(raw)
  with tarfile.open(fileobj=xr,mode='r|') as tf:
   for info in tf:
    need(info.isfile() and info.name.startswith('cas/') and len(info.name)==68,'regular CAS archive member')
    key=info.name[4:];need(key in unique and key not in seen,'CAS population')
    row=unique[key];need(info.size==row['bytes'] and info.mode==0o644,'CAS mode/extent')
    member=tf.extractfile(info);mh=hashlib.sha256();mn=0;parts=[];temporary=a.output/'member.tmp'
    dest=temporary.open('xb') if a.restore else None
    try:
     while block:=member.read(65536):
      mh.update(block);mn+=len(block)
      if dest:dest.write(block)
      if key in selected_hashes:parts.append(block)
    finally:
     if dest:dest.close()
    need((mn,mh.hexdigest())==(row['bytes'],key),'complete CAS body')
    if key in selected_hashes:selected[selected_hashes[key]]=b''.join(parts)
    if a.restore:
     for original in by_sha[key]:
      p=safe(restored,original['path']);p.parent.mkdir(parents=True,exist_ok=True)
      with temporary.open('rb') as src,p.open('xb') as dst:shutil.copyfileobj(src,dst,65536)
      p.chmod(original['mode']);need(digest(p)==(original['bytes'],key) and stat.S_IMODE(p.stat().st_mode)==original['mode'],'restored bytes/mode')
      restored_rows.append({'path':str(p),'original':original['original_path'],'bytes':original['bytes'],'sha256':key,'mode':original['mode'],'fresh_physical':physical(p),'historical_physical':original['physical']})
     temporary.unlink()
    seen.add(key)
  while xr.read(65536):pass
  need(xr.finished and xr.n==index['tar']['bytes'] and xr.h.hexdigest()==index['tar']['sha256'],'complete tar bytes/single XZ EOF')
 need(seen==set(unique),'no missing CAS bodies')
 actual_report=json.loads(selected['current/real-entry-v1/actual-v1/report.json'])
 need(sha(selected['current/real-entry-v1/actual-v1/report.json'])=='e2ab9d0a48d4cfe184e717337933fb14b5e0948eb34884138ea9e815dc80f0f6','frozen real entry report')
 need(actual_report['status']=='PASS_REAL_PUBLIC192_SOURCE_CONTEXT_ONLY' and actual_report['complete_input_count']==731 and actual_report['registered_input_count']==717 and actual_report['actual_derivation_return_count']==2,'actual source-only population')
 for key in ('native_executed','Torch_executed','full33_executed','source33_qualified','original35_qualified','default_promoted','public192_numeric_executed'):need(actual_report[key] is False,'scope '+key)
 audit=json.loads(selected['audit-final/actual-v1/report.json'])
 need(sha(selected['audit-final/actual-v1/report.json'])=='dbb3f37d624eed72d1c4838bb012e2f93caf185d835869a1bdce4014f5dbbcc4','frozen static report')
 need(audit['callbacks']==33 and audit['other_callbacks_reviewed']==32 and audit['functions']==41 and audit['files']==25,'static inventory population')
 need(audit['target_modules_imported'] is False and audit['historical_generator_executed'] is False,'static-only audit')
 gap=json.loads(selected['current/prepared-v3/strict-build-reader-gap.json']);need(gap['strict_reader_not_executed'] and gap['strict_reader_not_relaxed'] and gap['manifest_not_rewritten'] and gap['build_json_not_rewritten'],'strict gap preserved')
 inverse_count=0
 if a.restore:
  c=restored/'current/prepared-v3';edits=json.loads((c/'whole-file-inverses.json').read_bytes())
  for rel,row in edits.items():
   p=c/'whole-file-inverses'/rel;before=p.with_suffix(p.suffix+'.before').read_bytes();after=p.with_suffix(p.suffix+'.after').read_bytes()
   need((len(before),sha(before))==(row['before_bytes'],row['original_sha256']) and (len(after),sha(after))==(row['after_bytes'],row['derived_sha256']),'whole source inverse identities')
   fwd=before;inv=after
   for edit in row['replacements']:
    old,new=edit['before'].encode(),edit['after'].encode();need(fwd.count(old)==edit['count']==1,'forward exact span');fwd=fwd.replace(old,new,1)
   for edit in reversed(row['replacements']):
    old,new=edit['before'].encode(),edit['after'].encode();need(inv.count(new)==edit['count']==1,'inverse exact span');inv=inv.replace(new,old,1)
   need(fwd==after and inv==before,'complete source roundtrip');inverse_count+=1
  save(a.output/'restored-identities.json',restored_rows)
 audit_replay=None
 if a.replay_audit:
  root=restored/'audit-final';output=a.output/'audit-replay'
  argv=[sys.executable,'-I','-S','-B',str(root/'source/audit.py'),'--input-root',str(restored/'audit-v4'),'--builder',str(root/'actual-v1/inputs/build.py'),'--runner',str(root/'actual-v1/inputs/preflight_original.py'),'--review-json',str(root/'source/review-input.json'),'--output',str(output)]
  save(a.output/'audit-request.json',{'argv':argv,'target_modules_imported':False,'native_executed':False})
  started=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=90)
  (a.output/'audit.stdout.bin').write_bytes(p.stdout);(a.output/'audit.stderr.bin').write_bytes(p.stderr)
  audit_replay={'exit_code':p.returncode,'elapsed_seconds':time.monotonic()-started,'stdout_bytes':len(p.stdout),'stdout_sha256':sha(p.stdout),'stderr_bytes':len(p.stderr),'stderr_sha256':sha(p.stderr),'target_modules_imported':False,'native_executed':False}
  save(a.output/'audit-exit.json',audit_replay);need(p.returncode==0 and not p.stderr,'fresh static replay')
  need((output/'report.json').read_bytes()==selected['audit-final/actual-v1/report.json'],'whole static report equality')
  audit_replay['whole_report_byte_equal']=True
 for path,row in bound.items():need(physical(pathlib.Path(path))==row['physical'] and digest(pathlib.Path(path))==(row['bytes'],row['sha256']),'public input unchanged')
 save(a.output/'public-inputs.json',bound)
 report={'status':'PASS_COMPLETE_CURRENT_SOURCE_ENTRY_CUSTODY','members':len(members),'logical_bytes':index['logical_bytes'],'unique_cas':len(unique),'unique_bytes':sum(r['bytes'] for r in unique.values()),'observed_inputs':731,'registered_inputs':717,'actual_derivation_returns':2,'restored':a.restore,'whole_file_inverses_rechecked':inverse_count,'audit_replay':audit_replay,'all_public_inputs_physically_unchanged':True,'source33_qualified':False,'original35_qualified':False,'default_promoted':False,'native_executed':False,'Torch_executed':False,'public192_numeric_executed':False,'elapsed_seconds':time.monotonic()-begun}
 save(a.output/'report.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
