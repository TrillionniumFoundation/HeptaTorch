"""Restore complete integration originals and replay source/stack/offline checks only."""
import argparse,base64,collections,hashlib,json,lzma,os,shutil,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
ATTRS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--restore',type=Path,required=True);p.add_argument('--replay',action='store_true');p.add_argument('--archive',choices=['archive.json','reader-records.json'],default='archive.json');a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 U=Path(__file__).resolve().parent;O=a.restore.resolve();O.mkdir(parents=True,exist_ok=False);started=time.monotonic();ledger={};children=[]
 def read(q,expected=None):
  q=q.resolve(strict=True);s=q.lstat();assert stat.S_ISREG(s.st_mode) and not q.is_symlink();ph={k:getattr(s,k) for k in ATTRS};b=q.read_bytes();assert {k:getattr(q.lstat(),k) for k in ATTRS}==ph
  if expected is not None:assert pin(b)=={k:expected[k] for k in ('bytes','sha256')},str(q)
  r={**pin(b),'physical':ph};assert str(q) not in ledger or ledger[str(q)]==r;ledger[str(q)]=r;return b
 def save(name,x):
  q=O/name;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open('xb') as f:f.write(enc(x));f.flush();os.fsync(f.fileno())
 manifest=json.loads(read(U/'manifest.json'));assert manifest['schema']=='heptatorch.component-dag-integration.publication.v1'
 for name,expected in manifest['files'].items():read(U/name,expected)
 actual={q.relative_to(U).as_posix() for q in U.rglob('*') if q.is_file()};assert actual==set(manifest['files'])|{'manifest.json'}
 archive=json.loads(read(U/a.archive));need=archive['original_bytes']+archive['tar']['bytes']+150000000
 assert shutil.disk_usage(O).free>=need,(shutil.disk_usage(O).free,need)
 compressed=O/'archive.tar.xz';ch=hashlib.sha256();cn=0
 with compressed.open('xb') as f:
  for item in archive['parts']:
   b=read(U/item['path'],item);data=base64.b64decode(b.strip(),validate=True);assert pin(data)==item['decoded'];f.write(data);ch.update(data);cn+=len(data)
 assert {'bytes':cn,'sha256':ch.hexdigest()}==archive['archive']
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);tar=O/'archive.tar';th=hashlib.sha256();tn=0
 with compressed.open('rb') as fi,tar.open('xb') as fo:
  while True:
   incoming=fi.read(65536)
   if not incoming:break
   assert not decoder.eof,'unexpected concatenated/trailing compressed data'
   data=decoder.decompress(incoming,max_length=1048576)
   while True:
    fo.write(data);th.update(data);tn+=len(data);assert tn<=archive['tar']['bytes']
    if decoder.eof or decoder.needs_input:break
    data=decoder.decompress(b'',max_length=1048576)
   assert not decoder.unused_data
 assert decoder.eof and decoder.check==lzma.CHECK_CRC64 and not decoder.unused_data
 assert {'bytes':tn,'sha256':th.hexdigest()}==archive['tar']
 restored=O/'originals';restored.mkdir();fresh=[]
 with tarfile.open(tar,'r:') as tf:
  members=iter(tf);first=next(members);assert first.name=='index.json' and first.isfile();indexraw=tf.extractfile(first).read();assert pin(indexraw)==archive['index'];index=json.loads(indexraw);assert index['count']==archive['original_files'] and index['bytes']==archive['original_bytes']
  grouped=collections.defaultdict(list)
  for row in index['files']:
   pp=PurePosixPath(row['logical']);assert not pp.is_absolute() and '..' not in pp.parts and pp.as_posix()==row['logical'];grouped[row['sha256']].append(row)
  assert len(grouped)==archive['unique_blobs'];seen=set()
  for m in members:
   assert m.isfile() and m.name.startswith('blobs/');sha=m.name[6:];assert sha in grouped and sha not in seen;seen.add(sha);data=tf.extractfile(m).read();assert pin(data)=={k:grouped[sha][0][k] for k in ('bytes','sha256')}
   for row in grouped[sha]:
    assert len(data)==row['bytes'];q=restored/row['logical'];q.parent.mkdir(parents=True,exist_ok=True)
    with q.open('xb') as f:assert f.write(data)==len(data)
    q.chmod(row['mode']);st=q.lstat();fresh.append({'logical':row['logical'],'bytes':len(data),'sha256':sha,'mode':stat.S_IMODE(st.st_mode),'physical':{k:getattr(st,k) for k in ATTRS}})
  assert seen==set(grouped)
 for name in index['empty_directories']:
  pp=PurePosixPath(name);assert not pp.is_absolute() and '..' not in pp.parts;(restored/name).mkdir(parents=True,exist_ok=True)
 for row in fresh:
  q=restored/row['logical'];assert pin(read(q))=={k:row[k] for k in ('bytes','sha256')};assert {k:getattr(q.lstat(),k) for k in ATTRS}==row['physical'] and stat.S_IMODE(q.stat().st_mode)==row['mode']
 assert len(fresh)==archive['original_files'];save('restored-physical.json',fresh);save('originals-index.json',index)
 if a.archive=='reader-records.json':
  report={'status':'PASS_COMPLETE_FIRST_PUBLIC_REPLAY_CUSTODY','files':len(fresh),'bytes':archive['original_bytes'],'new_physical_identities':True,'all_inputs_unchanged':True,'native_executed':False,'Torch_executed':False}
  save('report.json',report);save('read-inputs.json',ledger);print(json.dumps(report));return
 def run(label,argv):
  d=O/label;d.mkdir();save(label+'/request.json',{'argv':argv,'timeout_seconds':180,'stdin_bytes':0,'cwd':'/tmp'});start=time.monotonic();rc=None;error=None
  with (d/'stdout.bin').open('xb')as so,(d/'stderr.bin').open('xb')as se:
   try:
    child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=so,stderr=se,cwd='/tmp');save(label+'/started.json',{'pid':child.pid})
    try:rc=child.wait(timeout=180)
    except subprocess.TimeoutExpired:child.kill();rc=child.wait();error='timeout'
   except Exception as ex:error=repr(ex)
   so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
  r={'label':label,'exit_code':rc,'error':error,'elapsed_seconds':time.monotonic()-start,'stdout':pin(read(d/'stdout.bin')),'stderr':pin(read(d/'stderr.bin')),'stdout_EOF':True,'stderr_EOF':True};save(label+'/terminal.json',r);children.append(r);assert rc==0 and error is None,r
 run('first-public-replay-records-controller',[sys.executable,'-I','-S','-B',str(U/'verify.py'),'--archive','reader-records.json','--restore',str(O/'first-public-replay-custody')])
 audit=[sys.executable,'-I','-S','-B',str(U/'source/verify_integration.py'),'--originals',str(restored),'--index',str(O/'originals-index.json'),'--output',str(O/'evidence')]
 if a.replay:audit.append('--replay')
 run('evidence-controller',audit)
 for q,expected in list(ledger.items()):assert pin(read(Path(q)))=={k:expected[k]for k in ('bytes','sha256')}
 report={'schema':'heptatorch.component-dag-integration.public-reader.v1','status':'PASS','original_files_restored':len(fresh),'original_bytes_restored':archive['original_bytes'],'unique_complete_blobs':archive['unique_blobs'],'original_modes_recovered':True,'new_physical_identities_recorded':True,'public_and_restored_inputs_unchanged':True,'source_and_cold_products_checked':True,'offline_readers_replayed':a.replay,'fixed_sessions':259,'fixed_frames':16161,'new_cold_compilation':False,'new_native_execution':False,'new_Torch_capture':False,'component_as_AD_constant_supported':False,'linear42_fully_passed':False,'source33_qualified':False,'original35_qualified':False,'default_changed':False,'children':children,'elapsed_seconds':time.monotonic()-started}
 save('report.json',report);save('read-inputs.json',ledger);print(json.dumps(report))
if __name__=='__main__':main()
