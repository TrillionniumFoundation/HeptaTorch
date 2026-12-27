import base64,collections,hashlib,json,os,pathlib,stat,sys,zlib
q=json.load(sys.stdin)
def need(v,m):
 if not v:raise ValueError(m)
def digest(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def stable(path):
 p=pathlib.Path(path);s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink(),'regular '+str(p))
 with p.open('rb') as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 fields=lambda t:(t.st_dev,t.st_ino,t.st_mode,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_nlink,t.st_uid,t.st_gid)
 need(fields(s)==fields(a)==fields(z)==fields(p.lstat()),'changed '+str(p));need(len(b)==s.st_size,'length '+str(p))
 return b
def read(pin):
 b=stable(pin['path']);need(digest(b)=={k:pin[k] for k in ('bytes','sha256')},'pin '+pin['path']);return b
def emit(path,v):
 b=(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 with open(path,'xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 return {'path':str(path),**digest(b)}
I=json.loads(read(q['inventory']));T=json.loads(read(q['transport_index']));A=json.loads(read(q['six_artifacts']))
out=pathlib.Path(q['output']);out.mkdir(parents=True,exist_ok=False)
expected={};groups=collections.defaultdict(set)
def add(path,group,pin=None):
 need(path.startswith('/home/qq/'),'unexpected source root')
 groups[path].add(group)
 if pin:
  v={k:pin[k] for k in ('bytes','sha256')}
  need(path not in expected or expected[path]==v,'conflicting pin '+path);expected[path]=v
for r in I['roots']:
 base=pathlib.Path(r['root']['path']);current=[]
 for d,ds,fs in os.walk(base,followlinks=False):
  ds.sort();fs.sort()
  for name in ds:need(not pathlib.Path(d,name).is_symlink(),'symlink dir')
  for name in fs:
   p=pathlib.Path(d,name);s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink(),'regular')
   current.append((str(p),s.st_size))
 need(sorted(current)==sorted((x['path'],x['bytes']) for x in r['files']),'root membership '+str(base))
 for x in r['files']:add(x['path'],r['root']['group']+'/'+r['root']['name'])
for path in I['top_files']:add(path,'final_metadata')
for pin in q['small_pins']:add(pin['path'],'final_metadata',pin)
add(q['transport_index']['path'],'original_transport_index',q['transport_index'])
for row in T['files']:
 p=row['logical'];b=read(p);add(p['path'],'original219',p)
 parts=b''.join(read(x) for x in row['parts'])
 for part in row['parts']:add(part['path'],'original610_transport_parts',part)
 need(len(parts)==row['base64_bytes'],'base64 size')
 packed=base64.b64decode(parts,validate=True);need(digest(packed)==row['compressed'],'compressed pin')
 d=zlib.decompressobj();restored=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and restored==b,'transport inverse '+p['path'])
 need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob_sha1'],'old Git identity')
for label,files in A.items():
 for rel,p in files.items():add(p['path'],'six_original_artifact_index/'+label,p)
M=json.loads(read(q['metadata_index']));add(q['metadata_index']['path'],'metadata_index',q['metadata_index'])
for label,p in M.items():
 v=json.loads(read(p));add(p['path'],'preparation_and_collection_authority',p)
 for name,sp in v['six'].items():add(sp['path'],'outer_six/'+label,sp)
for row in q['raw_jobs']:
 for name in ('request.json','stdin.bin','stdout.log','stderr.log','exit.json','exit.witness.json'):add(row['root']+'/'+name,'outer_six/'+row['name'])
need(len(T['files'])==219 and sum(len(x['parts']) for x in T['files'])==610,'original population')
rows=[];objects={};categories=collections.defaultdict(lambda:{'files':0,'bytes':0})
for count,(path,gg) in enumerate(sorted(groups.items()),1):
 b=stable(path);p=digest(b)
 if path in expected:need(p==expected[path],'expected '+path)
 need(not b.startswith(b'\x7fELF'),'base/native ELF excluded '+path)
 gs=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();key=(p['sha256'],p['bytes'])
 if key not in objects:objects[key]={'bytes':p['bytes'],'sha256':p['sha256'],'git_blob_sha1':gs,'source_path':path}
 else:need(objects[key]['git_blob_sha1']==gs,'dedup identity')
 row={'original_path':path,**p,'git_blob_sha1':gs,'groups':sorted(gg)};rows.append(row)
 for g in gg:categories[g]['files']+=1;categories[g]['bytes']+=len(b)
 if count%25000==0:print(json.dumps({'hashed_files':count,'unique_objects':len(objects)}),flush=True)
obj=sorted(objects.values(),key=lambda x:x['source_path'])
lookup={(x['sha256'],x['bytes']):i for i,x in enumerate(obj)}
for r in rows:r['object']=lookup[(r['sha256'],r['bytes'])]
for i,r in enumerate(obj):r['object']=i
index={'schema':'heptatorch.af97.lossless.original-files.v1','native_identity_only':q['native'],'record_verification_only':True,'original219_count':219,'original_transport_parts_count':610,'source_roots':[r['root'] for r in I['roots']],'files':rows,'objects':[{k:v for k,v in x.items() if k!='source_path'} for x in obj]}
IP=emit(out/'ORIGINAL_FILES_INDEX.json',index);OP=emit(out/'OBJECT_SOURCES.json',obj)
R={'status':'EXACT_CLOSURE_HASHED','files':len(rows),'logical_bytes':sum(x['bytes'] for x in rows),'unique_objects':len(obj),'unique_bytes':sum(x['bytes'] for x in obj),'categories':dict(categories),'all219_and610_transport_inverse_verified':True,'all_six_artifact_index_pins_verified':True,'all_current37_outer_six_included':True,'original_native_or_base_not_republished':True,'index':IP,'object_sources':OP,'input_inventory':q['inventory'],'transport_index':q['transport_index'],'six_artifacts':q['six_artifacts']}
RP=emit(out/'REPORT.json',R)
print(json.dumps({'status':R['status'],'files':R['files'],'logical_bytes':R['logical_bytes'],'unique_objects':R['unique_objects'],'unique_bytes':R['unique_bytes'],'index':IP,'objects':OP,'report':RP},sort_keys=True),flush=True)
