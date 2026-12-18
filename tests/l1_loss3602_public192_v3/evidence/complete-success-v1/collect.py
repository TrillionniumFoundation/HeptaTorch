from pathlib import Path
import os,stat,json,hashlib,tarfile,io,gzip,zlib
OUT=Path('/tmp/HeptaTorch-root-l1-success192-complete-v1')
ROOTS={'native':Path('/tmp/HeptaTorch-l1-loss3602-public192-native-H-v4'),'pure':Path('/tmp/HeptaTorch-root-l1-public192-pure-H-v3')}
COLD=Path('/tmp/HeptaTorch-l1-loss3602-native-H-v3')
COLD_FILES=['report.json','native-sampled-v1/report.json','native-sampled-v1/build/report.json','native-sampled-v1/build/source/source-admission.json','native-sampled-v1/build/native-first/build.json','native-sampled-v1/build/native-second/build.json','native-sampled-v1/build/native-first-products.json','native-sampled-v1/build/native-second-products.json']
EXPECTED={'native/observed/native/report.json':(1313476,'39942efc72bd08d4549e3be4ec9641fd56d9fa5e1cc553255edb91347da93af6'),'pure/observed/report.json':(283671,'377348ba87ba4d87b30ff11e713d8e29f7e3d13ed58e98b00bc9601947988473'),'cold/native-sampled-v1/build/native-first/build.json':(48183,'390a91bb39f3b6e70ebabfbe0af48145da98ce5cd34402160d7127f535230daf'),'cold/native-sampled-v1/build/native-second/build.json':(48180,'c92e182a2d266b9119ba70e8709ca7017de5d8c075dbfedad09a98d8f2e679fd')}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def need(v,m):
 if not v:raise ValueError(m)
def stable(p):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=os.fstat(fd);need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,'ordinary single-link file '+str(p))
  with os.fdopen(os.dup(fd),'rb') as f:b=f.read()
  after=os.fstat(fd);need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'file changed during read '+str(p))
  need(len(b)==after.st_size and len(b)<=67108864,'complete bounded read')
  return b,{'device':after.st_dev,'inode':after.st_ino,'mtime_ns':after.st_mtime_ns,'ctime_ns':after.st_ctime_ns,'mode':stat.S_IMODE(after.st_mode)}
 finally:os.close(fd)
def population():
 out={}
 for label,root in ROOTS.items():
  need(root.is_dir() and not root.is_symlink(),'root directory')
  for directory,dirs,files in os.walk(root,followlinks=False):
   for name in dirs:need(not (Path(directory)/name).is_symlink(),'no directory symlinks')
   for name in files:
    p=Path(directory)/name;out[label+'/'+str(p.relative_to(root))]=p
 for name in COLD_FILES:out['cold/'+name]=COLD/name
 return out
OUT.mkdir(exist_ok=False)
paths=population();need(len(paths)>=1390,'complete native and pure population')
objects={};rows=[];total=0
for name,p in sorted(paths.items()):
 b,meta=stable(p);v=pin(b);total+=len(b);need(total<=134217728,'capture size bound')
 if name in EXPECTED:need((len(b),v['sha256'])==EXPECTED[name],'original exact observation '+name)
 objects.setdefault(v['sha256'],b);rows.append(dict(path=name,original_path=str(p),**v,**meta))
need(set(EXPECTED)<=set(paths),'all pinned originals present')
for q in rows:
 b,meta=stable(paths[q['path']]);need(pin(b)=={'bytes':q['bytes'],'sha256':q['sha256']} and all(meta[k]==q[k] for k in meta),'complete before-after file identity')
need(population()==paths,'complete population unchanged')
index={'schema':'heptatorch.complete-l1-public192-success-capture.v1','files':rows,'root_paths':{k:str(v) for k,v in ROOTS.items()},'cold_selected_files':COLD_FILES,'status':'PASS_COMPLETE_READ_ONLY_CAPTURE','native_executed_here':False,'Torch_executed_here':False}
index_b=(json.dumps(index,sort_keys=True,indent=2)+'\n').encode()
rawio=io.BytesIO()
with tarfile.open(fileobj=rawio,mode='w',format=tarfile.USTAR_FORMAT) as tf:
 for name,b in [('index.json',index_b)]+[('objects/'+k,objects[k]) for k in sorted(objects)]:
  ti=tarfile.TarInfo(name);ti.size=len(b);ti.mode=0o644;ti.mtime=0;ti.uid=ti.gid=0;ti.uname=ti.gname='';tf.addfile(ti,io.BytesIO(b))
raw=rawio.getvalue();packed=gzip.compress(raw,compresslevel=9,mtime=0)
de=zlib.decompressobj(31);again=de.decompress(packed)+de.flush();need(de.eof and not de.unused_data and not de.unconsumed_tail and again==raw,'whole gzip CRC and EOF')
for name,b in [('index.json',index_b),('complete.tar.gz',packed)]:
 with (OUT/name).open('xb') as f:f.write(b)
 need((OUT/name).read_bytes()==b,'complete publication readback')
proof={'schema':'heptatorch.complete-l1-public192-success-capture-proof.v1','status':'PASS_COMPLETE_READ_ONLY_CAPTURE','files':len(rows),'distinct_objects':len(objects),'logical_bytes':total,'archive':pin(packed),'tar':pin(raw),'index':pin(index_b),'source_unchanged':True,'all_original_file_bytes_modes_and_64bit_words_preserved':True,'native_executed_here':False,'Torch_executed_here':False,'native_source_sha256':'7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00','native_image_sha256':'a5689d0de599d205497080c032c0493129971f77a54b8996ef6b13e1350187c6','complete_strict_comparison_sha256':'377348ba87ba4d87b30ff11e713d8e29f7e3d13ed58e98b00bc9601947988473'}
with (OUT/'report.json').open('x') as f:f.write(json.dumps(proof,sort_keys=True,indent=2)+'\n')
print(json.dumps(proof,sort_keys=True),flush=True)
