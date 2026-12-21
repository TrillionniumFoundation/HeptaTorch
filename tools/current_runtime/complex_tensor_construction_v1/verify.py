"""Restore this complete bounded source packet; optional source/observation replay starts no native/Torch."""
import argparse,base64,collections,hashlib,json,lzma,pathlib,shutil,stat,subprocess,sys,tarfile,time,zlib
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
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=pathlib.Path,required=True);ap.add_argument('--restore',action='store_true');ap.add_argument('--replay-observations',action='store_true');ap.add_argument('--basis',type=pathlib.Path);ap.add_argument('--toolchain',type=pathlib.Path);a=ap.parse_args()
 need(not a.replay_observations or a.restore,'observation replay needs restore');need(not a.basis or(a.restore and a.toolchain),'basis needs restore/toolchain');a.output.mkdir(parents=True,exist_ok=False);start=time.monotonic();bound={}
 def bind(p):
  before=physical(p);need(stat.S_ISREG(before[2])and before[-1]==1,'regular single file');b=p.read_bytes();need(physical(p)==before,'stable read');bound[str(p)]=dict(physical=before,bytes=len(b),sha256=sha(b));return b
 mf=json.loads(bind(ROOT/'publication-manifest.json'));expected={}
 for row in mf['members']:
  need(row['path']not in expected,'unique public path');b=bind(safe(ROOT,row['path']));need((len(b),sha(b))==(row['bytes'],row['sha256']),'public bytes');expected[row['path']]=row
 need({p.relative_to(ROOT).as_posix()for p in ROOT.rglob('*')if p.is_file()}==set(expected)|{'publication-manifest.json'},'whole public population')
 envelope=json.loads(bind(ROOT/'index-envelope.json'));compressed=[]
 for row in envelope['parts']:
  b=bind(safe(ROOT,row['path']));need((len(b),sha(b))==(row['encoded_bytes'],row['encoded_sha256']),'index encoded part');need(b.endswith(b'\n')and b.count(b'\n')==1,'index canonical LF');v=base64.b64decode(b[:-1],validate=True);need(base64.b64encode(v)+b'\n'==b and(len(v),sha(v))==(row['bytes'],row['sha256']),'index decoded part');compressed.append(v)
 compressed=b''.join(compressed);need((len(compressed),sha(compressed))==(envelope['gzip']['bytes'],envelope['gzip']['sha256']),'index whole gzip')
 d=zlib.decompressobj(31);rawindex=d.decompress(compressed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,'single complete gzip index');need((len(rawindex),sha(rawindex))==(envelope['raw']['bytes'],envelope['raw']['sha256']),'whole index raw')
 index=json.loads(rawindex);members=index['members'];unique={x['sha256']:x for x in index['cas']};need(len(unique)==len(index['cas']),'unique content identities');need(len(members)==index['members_count']and len({x['path']for x in members})==len(members),'complete selected original population')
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
  C=restored/'construction';M=C/'materialized-v1';D=M/'delta';func='scalar_previous_typed_from_wire'
  old=(D/'before'/(func+'.hepta')).read_bytes();new=(D/'after'/(func+'.hepta')).read_bytes();change=json.loads((D/'source-change.json').read_bytes())
  need((len(old),sha(old))==(change['old']['bytes'],change['old']['sha256'])and(len(new),sha(new))==(change['new']['bytes'],change['new']['sha256']),'complete constructor pins')
  need(sha(old)=='2d097ada9ab7e4d0884a23d3c72020f66c78b983a9914682b3300e3f05dfc557'and sha(new)=='075827934414488763f41b1e7f42399bff57f5dd300db013d8322332ce2a2b89','frozen whole constructor')
  text=new.decode();need(text.count(change['after_edge'])==1,'one changed edge');text=text.replace(change['after_edge'],change['before_edge']);at=text.index('block b11(');text=text[:at]+change['removed_blocks']+text[at:];need(text.encode()==old,'complete constructor inverse')
  need(new[new.index(b'block b11('):]==old[old.index(b'block b11('):],'whole validation suffix preserved')
  uold=(D/'scan3920v1_27.before.hepta').read_bytes();unew=(D/'scan3920v1_27.after.hepta').read_bytes();need(unew.count(new)==1 and unew.replace(new,old)==uold,'whole unit27 inverse')
  bm=json.loads((D/'manifest.before.json').read_bytes());am=json.loads((D/'manifest.after.json').read_bytes());rm=json.loads(json.dumps(am));rm['name']=bm['name'];rm['runtime']=bm['runtime']
  for row,previous in zip(rm['units'],bm['units'],strict=True):
   if row['name']=='scan3920v1_27':row['sha256']=previous['sha256']
  need(rm==bm,'complete manifest inverse')
  pychange=json.loads((M/'python-delta/source-change.json').read_bytes());need([x['path']for x in pychange]==['_rankn.py','_tensor.py'],'two exact Python files')
  for row in pychange:
   before=(M/'python-delta/before'/row['path']).read_bytes();after=(M/'python-delta/after'/row['path']).read_bytes();need((len(before),sha(before))==(row['old']['bytes'],row['old']['sha256'])and(len(after),sha(after))==(row['new']['bytes'],row['new']['sha256']),'Python complete pins')
   text=after.decode()
   for edit in reversed(row['edits']):
    if edit['after']:need(text.count(edit['after'])==edit['count'],'exact Python inverse span');text=text.replace(edit['after'],edit['before'])
    else:
     anchor='    if requires_grad and dtype not in (float32, float64):\n';need(text.count(anchor)==1,'exact removal anchor');text=text.replace(anchor,edit['before']+anchor)
   need(text.encode()==before and (M/'bindings/python/heptatorch'/row['path']).read_bytes()==after,'whole Python inverse and delivered file')
  old75=json.loads((C/'baseline-native-v1/report.json').read_bytes());new75=json.loads((C/'candidate-native-v1/report.json').read_bytes());torch55=json.loads((C/'torch-v1/report.json').read_bytes());comparison=json.loads((C/'comparison-v2/report.json').read_bytes())
  need((old75['cases'],old75['passed'],old75['failed'])==(75,22,53),'original75 failed baseline retained')
  need(new75['cases']==new75['passed']==75 and new75['failed']==0 and torch55['cases']==torch55['passed']==55,'new canonical75 and actual Torch55')
  need(comparison['status']=='PASS_CONSTRUCTION_TORCH55_AND_NATIVE75_WHOLE_WIRE'and comparison['frames']==1326 and comparison['exact_metadata_and_word_fields']==1650 and comparison['paired_observed_bytes']==6593808,'complete constructor comparison')
  expected_image=dict(bytes=13950976,sha256='ff86bbe333432d374c66caf54db42d7d85a9a8f0e4a91e40d179979ffec8636d')
  need({k:new75['image'][k]for k in('bytes','sha256')}==expected_image and new75['source_sha256']==change['new_source']['sha256'],'actual constructor subject')
  build=json.loads((C/'cold-v1/native/build.json').read_bytes());cold=json.loads((C/'cold-readback-v1/report.json').read_bytes())
  need(build['status']=='PASS_NATIVE_BUILD_ONLY'and build['native_sha256']==expected_image['sha256']and build['source_sha256']==change['new_source']['sha256'],'complete cold receipt')
  need(len(build['processes'])==32 and len(build['units'])==31 and build['limits']==change['limits']and build['objects_reused']is False,'original cold limits and population')
  need(cold['products']==66 and cold['real_tool_processes']==32 and cold['external_calls']==31409 and cold['all_inputs_whole_bytes_and_physical_unchanged']and cold['native_sha256']==expected_image['sha256'],'complete actual cold readback')
  for row in build['processes']:need(row['started']and row['exit_code']==0 and row['stdout_EOF']and row['stderr_EOF']and row['stderr_bytes']==0,'each actual tool receipt')
  for prefix in('','new-bindings-'):
   t=C/(prefix+'regression-inputs')/'ieee640';report=json.loads((C/(prefix+'comparison640-v1')/'report.json').read_bytes())
   need(report['status']=='PASS_DIFFERENTIAL'and report['cases']==report['passed']==640 and report['failed']==0 and report['raw_frames']==20480 and report['finite_max_ulps']==4 and report['image']==expected_image,'unchanged640 complete result')
   for group in('forward32','reverse32'):
    folder=C/(prefix+group+'-v1');r=json.loads((folder/'report.json').read_bytes());need(r['status']=='PASS'and r['cases']==r['passed']==32 and r['image']==expected_image,'unchanged64 complete actual')
    terminals=json.loads((folder/'terminals.json').read_bytes());need(len(terminals)==32 and sum(x['frames']for x in terminals)==r['frames'],'64 complete terminal population')
    for terminal in terminals:
     f=folder/'cases'/terminal['id'];tr=json.loads((f/'transport.json').read_bytes());need(tr['exit_code']==0 and tr['clean_eof']and tr['process_stopped']and not tr['cleanup_errors']and tr['binary_before']==tr['binary_after']==expected_image,'64 each native clean terminal')
     q=(f/'requests.frames.bin').read_bytes();s=(f/'responses.frames.bin').read_bytes();framesraw=(f/'frames.jsonl').read_bytes();qo=so=0;frames=[json.loads(line)for line in framesraw.splitlines()]
     for name,raw in [('requests.frames.bin',q),('responses.frames.bin',s),('frames.jsonl',framesraw)]:need(dict(bytes=len(raw),sha256=sha(raw))==tr[name],'64 complete transport payload')
     need(len(frames)==tr['completed_frames']==terminal['frames'],'64 full frames')
     for i,row in enumerate(frames,1):
      need(row['frame']==i and row['status']==0,'64 original success frames')
      for raw,key in [(q,'request'),(s,'response')]:
       offset=qo if key=='request'else so;part=raw[offset:offset+row[key]['bytes']];need(dict(bytes=len(part),sha256=sha(part))==row[key],'64 exact framed bytes')
       if key=='request':qo+=len(part)
       else:so+=len(part)
     need(qo==len(q)and so==len(s)and(f/'stderr.bin').read_bytes()==(f/'stdout-after-responses.bin').read_bytes()==b'','64 complete EOF streams')
  T=C/'new-bindings-regression-inputs/ieee640';O=C/'regression-inputs/ieee640'
  for name in('run_native_subject.py','verify_new_subject.py'):
   inverse=json.loads((T/(name+'.inverse.json')).read_bytes());before=(T/(name+'.before')).read_bytes();after=(T/name).read_bytes();text=after.decode()
   need(before==(O/name).read_bytes()and(len(before),sha(before))==(inverse['before']['bytes'],inverse['before']['sha256'])and(len(after),sha(after))==(inverse['after']['bytes'],inverse['after']['sha256']),'whole binding-adaptation pins')
   for edit in reversed(inverse['changes']):need(text.count(edit['after'])==edit['count'],'whole binding-adaptation span');text=text.replace(edit['after'],edit['before'])
   need(text.encode()==before,'whole binding-adaptation inverse')
  subject=json.loads((T/'subject-binding.json').read_bytes());fixture=json.loads((T/'cases-v1.json').read_bytes());need(subject['parent_bindings']==fixture['bindings'],'old fixture binding identity retained')
  need({k for k in subject['bindings']if subject['bindings'][k]!=subject['parent_bindings'][k]}=={'_tensor.py','_rankn.py'},'exact two changed binding identities')
  for name,want in subject['bindings'].items():
   b=(T/'bindings/python/heptatorch'/name).read_bytes();need(dict(bytes=len(b),sha256=sha(b))==want and b==(M/'bindings/python/heptatorch'/name).read_bytes(),'new10 complete binding identities')
  def sdk(name):
   value=json.loads((C/'durable-sdk-v1'/(name+'.json')).read_bytes());need(not value.get('isError'),'successful SDK')
   return value.get('structuredContent')or json.loads(value['content'][0]['text'])
  for status,readname in [('ComplexTensor_cold_status1','ComplexTensor_cold_read1'),('ComplexTensor_actual_status1','ComplexTensor_actual_read1'),('ComplexTensor_regression_status1','ComplexTensor_regression_read1'),('ComplexTensor_newbindings_status1','ComplexTensor_newbindings_read1')]:
   st=sdk(status);rd=sdk(readname);need(st['state']=='succeeded'and st['exit_code']==0 and st['output_complete']and st['output_durable']and st['terminal_publication_confirmed'],'authoritative completed job')
   for stream in('stdout','stderr'):
    r=rd[stream];b=bytes.fromhex(r['bytes_hex']);need(r['offset']==0 and r['eof']and len(b)==r['size']==r['next_offset']==st['log_bytes'][stream]['stored']and b==r['text'].encode(),'whole exact SDK streams')
  def run(label,argv,seconds):
   save(a.output/(label+'.request.json'),dict(argv=[str(x)for x in argv],timeout_seconds=seconds));t=time.monotonic();p=subprocess.run([str(x)for x in argv],capture_output=True,timeout=seconds)
   (a.output/(label+'.stdout.bin')).write_bytes(p.stdout);(a.output/(label+'.stderr.bin')).write_bytes(p.stderr)
   row=dict(name=label,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(p.stdout),stderr_bytes=len(p.stderr),elapsed_seconds=time.monotonic()-t);save(a.output/(label+'.terminal.json'),row);replays.append(row);need(p.returncode==0 and not p.stderr,'actual source-only replay '+label)
  if a.replay_observations:
   observations=[('construction75',C/'comparison-source-v2/verify.py',['--root',C],C/'comparison-v2/report.json')]
   for prefix,label in[('','old-binding640'),('new-bindings-','new-binding640')]:
    observations.append((label,C/(prefix+'regression-inputs')/'ieee640/verify_new_subject.py',['--torch',restored/'reference640','--native',C/(prefix+'native640-v1')],C/(prefix+'comparison640-v1')/'report.json'))
   for label,script,args,expected in observations:
    out=a.output/(label+'-replay');run(label,[sys.executable,'-I','-S','-B',script,*args,'--output',out],120);actual=json.loads((out/'report.json').read_bytes());prior=json.loads(expected.read_bytes())
    need({k:v for k,v in actual.items()if k!='elapsed_seconds'}=={k:v for k,v in prior.items()if k!='elapsed_seconds'},'complete semantic replay report '+label)
  if a.basis:
   run('materialize',[sys.executable,'-I','-S','-B',C/'source-v1/generate.py','--basis',a.basis,'--toolchain',a.toolchain,'--bindings',C/'regression-inputs/ieee640/bindings/python','--output',a.output/'materialized-replay'],150)
   X=a.output/'materialized-replay';expected=json.loads((M/'source-report.json').read_bytes());actual=json.loads((X/'source-report.json').read_bytes());need(actual==expected,'whole materialization source report')
   source=X/'candidate/tools/current_runtime/source';need(digest(source/'runtime.hepta')==(change['new_source']['bytes'],change['new_source']['sha256']),'whole replay runtime')
   need((source/'manifest.json').read_bytes()==(D/'manifest.after.json').read_bytes(),'whole replay manifest')
   for entry,row in zip(am['units'],expected['units'],strict=True):need(entry['name']==row['name']and digest(source/entry['path'])==(row['new']['bytes'],row['new']['sha256']),'all31 replay unit products')
   for name in subject['bindings']:need((X/'bindings/python/heptatorch'/name).read_bytes()==(M/'bindings/python/heptatorch'/name).read_bytes(),'all10 replay Python source')
  save(a.output/'restored-identities.json',restored_rows)
 for path,row in bound.items():need(physical(pathlib.Path(path))==row['physical']and digest(pathlib.Path(path))==(row['bytes'],row['sha256']),'public inputs unchanged')
 save(a.output/'public-inputs.json',bound);report=dict(status='PASS_COMPLETE_COMPLEX_CONSTRUCTION_SOURCE_PACKET',selected_originals=len(members),logical_bytes=index['logical_bytes'],restored=a.restore,replays=replays,all_public_inputs_physically_unchanged=True,full_native_custody_included=False,native_executed=False,torch_executed=False,source33_qualified=False,original35_qualified=False,default_promoted=False,elapsed_seconds=time.monotonic()-start);save(a.output/'report.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
