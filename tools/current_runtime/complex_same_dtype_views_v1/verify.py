"""Restore all originals and replay source/stack/offline checks; --cold/--native are explicit."""
import argparse,base64,collections,hashlib,json,lzma,os,shutil,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
ATTRS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--restore',type=Path,required=True);p.add_argument('--replay',action='store_true');p.add_argument('--cold',action='store_true');p.add_argument('--native',action='store_true');a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 U=Path(__file__).resolve().parent;O=a.restore.resolve();O.mkdir(parents=True,exist_ok=False);started=time.monotonic();ledger={};children=[]
 def read(q,expected=None):
  q=q.resolve(strict=True);s=q.lstat();assert stat.S_ISREG(s.st_mode) and not q.is_symlink();ph={k:getattr(s,k) for k in ATTRS};b=q.read_bytes();assert {k:getattr(q.lstat(),k) for k in ATTRS}==ph
  if expected is not None:assert pin(b)=={k:expected[k] for k in ('bytes','sha256')},str(q)
  r={**pin(b),'physical':ph};assert str(q) not in ledger or ledger[str(q)]==r;ledger[str(q)]=r;return b
 def save(name,x):
  q=O/name;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open('xb') as f:f.write(enc(x));f.flush();os.fsync(f.fileno())
 manifest=json.loads(read(U/'manifest.json'));assert manifest['schema']=='heptatorch.complex-same-dtype-views.publication.v1'
 for name,expected in manifest['files'].items():read(U/name,expected)
 actual={q.relative_to(U).as_posix() for q in U.rglob('*') if q.is_file()};assert actual==set(manifest['files'])|{'manifest.json'}
 archive=json.loads(read(U/'archive.json'));need=archive['original_bytes']+archive['tar']['bytes']+40000000+150000000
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
 def run(label,argv,timeout=120):
  d=O/label;d.mkdir();save(label+'/request.json',{'argv':argv,'timeout_seconds':timeout,'stdin_bytes':0});start=time.monotonic()
  with (d/'stdout.bin').open('xb') as so,(d/'stderr.bin').open('xb') as se:
   child=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=so,stderr=se,cwd='/tmp',timeout=timeout)
  r={'label':label,'exit_code':child.returncode,'elapsed_seconds':time.monotonic()-start,'stdout':pin((d/'stdout.bin').read_bytes()),'stderr':pin((d/'stderr.bin').read_bytes()),'stdout_EOF':True,'stderr_EOF':True};save(label+'/terminal.json',r);children.append(r);assert child.returncode==0,r
 W=restored/'task';basis=restored/'basis';py=[sys.executable,'-I','-S','-B'];audit=py+[str(W/'verify_evidence_v1.py'),'--task',str(W),'--basis',str(basis),'--output',str(O/'evidence')]
 if a.replay:audit.append('--replay')
 run('evidence-controller',audit)
 C=W/'materialized-v2/candidate';S=C/'tools/current_runtime/source';T=W/'materialized-v2/toolchain';native=W/'cold-v2/native'
 if a.cold:
  native=O/'new-cold/native'
  run('cold-controller',py+[str(C/'tools/current_runtime/build.py'),'--manifest',str(S/'manifest.json'),'--source-root',str(S),'--compiler',str(T/'stack-module-compiler'),'--linker',str(T/'stack-linker-session'),'--output',str(native)],180)
  old=json.loads((W/'cold-v2/native/build.json').read_bytes());new=json.loads((native/'build.json').read_bytes());assert new['status']=='PASS_NATIVE_BUILD_ONLY' and not new['objects_reused'] and len(new['processes'])==32
  assert new['native_sha256']==old['native_sha256'] and read(native/'heptatorch')==read(W/'cold-v2/native/heptatorch')
  for row in old['units']:assert read(native/(row['name']+'.o'))==read(W/'cold-v2/native'/(row['name']+'.o'))
 if a.native:
  F=W/'frozen-tests-v1';image=native/'heptatorch';expected=json.loads((W/'completion.json').read_bytes())['image'];read(image,expected)
  run('new-native64-capture',py+[str(F/'source/capture_torch_reference.py'),'--bindings',str(F/'bindings/python/heptatorch'),'--image',str(image),'--image-sha256',expected['sha256'],'--frozen',str(F/'fixed64'),'--output',str(O/'new-native64')])
  run('new-native64-compare',py+[str(F/'source/verify_torch_v3.py'),'--frozen',str(F/'fixed64'),'--capture',str(O/'new-native64'),'--torch-report',str(F/'torch64-originals/actual-v1/report.json'),'--policy',str(W/'tests-v2/torch-policy64.json'),'--output',str(O/'new-native64-comparison')])
  run('new-lifecycle',py+[str(W/'run_lifecycle_v2.py'),'--bindings',str(F/'bindings/python/heptatorch'),'--image',str(image),'--source',str(S/'runtime.hepta'),'--build',str(native/'build.json'),'--matrix',str(W/'lifecycle-frozen-v1/matrix.json'),'--output',str(O/'new-lifecycle')])
 for q,expected in list(ledger.items()):assert pin(read(Path(q)))=={k:expected[k] for k in ('bytes','sha256')}
 report={'schema':'heptatorch.complex-same-dtype-views.public-reader.v1','status':'PASS','original_files_restored':len(fresh),'original_bytes_restored':archive['original_bytes'],'unique_complete_blobs':archive['unique_blobs'],'original_modes_recovered':True,'new_physical_identities_recorded':True,'public_and_restored_inputs_unchanged':True,'source_and_cold_products_checked':True,'offline_readers_replayed':a.replay,'new_cold_compilation':a.cold,'new_native_execution':a.native,'new_torch_capture':False,'children':children,'elapsed_seconds':time.monotonic()-started,'source33_qualified':False,'original35_qualified':False,'default_changed':False,'cross_dtype_ad_or_complex_write_qualified':False}
 save('report.json',report);save('read-inputs.json',ledger);print(json.dumps(report))
if __name__=='__main__':main()
