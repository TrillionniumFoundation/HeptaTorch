import base64,hashlib,json,os,resource,signal,stat,time,zipfile,zlib
from pathlib import Path
Q=Path('/home/qq/HeptaTorch-work/precision-5af9-graph12-strict-r71-v1')
O=Q/'actual-native12-complete-custody-v1'
EXCLUDED={'actual-native12-core-custody-v1','actual-native12-complete-custody-v1'}
LIMITS={'CPU_seconds':30,'worker_seconds':45,'outer_seconds':50,'address_space_bytes':268435456,'nice':19,'max_original_files':4096,'max_decoded_bytes':268435456,'max_archive_bytes':67108864,'part_bytes':196608}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(s):return {k:str(getattr(s,k)) for k in ('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns','st_mode')}
def stable(p):
 need(not p.is_symlink(),'no symlink '+str(p));s=p.stat();need(stat.S_ISREG(s.st_mode),'regular original');b=p.read_bytes();t=p.stat()
 need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode) and len(b)==s.st_size,'stable complete original')
 need(len(b)<=67108864,'per-file cap');return b,s
def inventory():
 out=[]
 for p in Q.rglob('*'):
  rel=p.relative_to(Q)
  if rel.parts[0] in EXCLUDED:continue
  need(not p.is_symlink(),'no task symlinks')
  if p.is_file():out.append((str(rel),p))
 return sorted(out)
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)))
start=time.monotonic();cpu=time.process_time();O.mkdir(exist_ok=False)
rb,_=stable(Q/'REQUEST.json');need(pin(rb)=={'bytes':8681,'sha256':'084870e3ddca0ee950e0bf4c6fecea62fb0a82a2069fc07463e47e12160f6d92','git_blob_sha':'7ba09bb70078a84a9db2c45d883b496f4047bbdc'},'fixed original request')
request=json.loads(rb);report=json.loads((Q/'actual-native12-v1/result/REPORT.json').read_bytes());term=json.loads((Q/'actual-native12-v1/process/TERMINAL.json').read_bytes())
need(report['status']=='PASS_COMPLETE_NATIVE_GRAPH_COHORT' and [report['completed_cases'],report['passed_cases'],report['completed_stages']]==[12,12,36],'actual completed report')
need(term['exit_code']==0 and all(term[k] for k in ('stdout_EOF','stderr_EOF','cleanup_complete')),'actual terminal')
base=inventory();paths={name:p for name,p in base};roles=[]
for i,row in enumerate(request['control_inputs']):
 p=Path(row['path']);b,_=stable(p);need(pin(b)==row['content'],'whole declared control')
 try:name=str(p.relative_to(Q))
 except ValueError:name='external-inputs/control-%02d/'%i+p.name;paths[name]=p
 need(name in paths,'control census');roles.append({'role':'control-%02d'%i,'archive_path':'originals/'+name,'content':row['content']})
manifest=json.loads(Path(request['client_manifest']['path']).read_bytes());need(len(manifest)==16,'client16')
for rel,expected in sorted(manifest.items()):
 p=Path(request['client'])/'heptatorch'/rel;b,_=stable(p);need(pin(b)==expected,'fixed client '+rel);name='external-inputs/client/heptatorch/'+rel;need(name not in paths,'client archive collision');paths[name]=p
 roles.append({'role':'client/'+rel,'archive_path':'originals/'+name,'content':expected})
need(len(paths)<=LIMITS['max_original_files'],'file census cap')
rows=[];total=0
for name,p in sorted(paths.items()):
 b,s=stable(p);total+=len(b);need(total<=LIMITS['max_decoded_bytes'],'decoded cap')
 rows.append({'archive_path':'originals/'+name,'original_path':str(p),'content':pin(b),'physical_decimal_strings':physical(s),'CRC32':zlib.crc32(b)&0xffffffff})
raw_index=enc({'schema':'heptatorch.5af9.graph12.complete-originals-manifest.v1','root':str(Q),'excluded_custody_directories':sorted(EXCLUDED),'original_files':len(rows),'original_bytes':total,'files':rows,'declared_roles':roles,'source_native_image_and_machine_full_proof':'Bound by original REQUEST and prior source/native custody; no binary rebuild or duplicate native execution.'})
(O/'ORIGINALS_MANIFEST.json').write_bytes(raw_index)
zp=O/'COMPLETE_ORIGINALS.zip'
with zipfile.ZipFile(zp,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for r in rows:
  b,s=stable(Path(r['original_path']));need(pin(b)==r['content'] and physical(s)==r['physical_decimal_strings'],'prewrite original unchanged')
  zi=zipfile.ZipInfo(r['archive_path'],(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(int(r['physical_decimal_strings']['st_mode'])&0xffff)<<16;zi.create_system=3
  z.writestr(zi,b,compresslevel=9)
 zi=zipfile.ZipInfo('ORIGINALS_MANIFEST.json',(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=0o100644<<16;zi.create_system=3;z.writestr(zi,raw_index,compresslevel=9)
need(zp.stat().st_size<=LIMITS['max_archive_bytes'],'archive cap')
with zipfile.ZipFile(zp) as z:
 need(z.namelist()==[r['archive_path'] for r in rows]+['ORIGINALS_MANIFEST.json'],'exact zip population/order')
 need(z.read('ORIGINALS_MANIFEST.json')==raw_index,'manifest exact inverse')
 for r in rows:
  b=z.read(r['archive_path']);need(pin(b)==r['content'] and zlib.crc32(b)&0xffffffff==r['CRC32'],'full bytes/CRC inverse')
  b2,s=stable(Path(r['original_path']));need(b==b2 and physical(s)==r['physical_decimal_strings'],'whole original equality and identity')
need(inventory()==base,'whole task census unchanged')
zb,zstat=stable(zp);zpin=pin(zb);parts=[];pd=O/'transport';pd.mkdir()
for i,off in enumerate(range(0,len(zb),LIMITS['part_bytes'])):
 chunk=zb[off:off+LIMITS['part_bytes']]
 ob={'schema':'heptatorch.exact-base64-zip-part.v1','archive':zpin,'index':i,'offset':off,'last':off+len(chunk)==len(zb),'content':pin(chunk),'data_base64':base64.b64encode(chunk).decode()}
 raw=enc(ob);path=pd/('part-%03d.json'%i);path.write_bytes(raw);need(base64.b64decode(ob['data_base64'],validate=True)==chunk,'part inverse')
 parts.append({'index':i,'offset':off,'path':str(path),'content':pin(raw),'decoded_content':pin(chunk)})
idx={'schema':'heptatorch.5af9.graph12.complete-custody-index.v1','status':'PASS_ALL_ORIGINALS_AND_FULL_ZIP_REVERSE','limits':LIMITS,'archive':dict(path=str(zp),**zpin),'manifest':dict(path=str(O/'ORIGINALS_MANIFEST.json'),**pin(raw_index)),'archive_physical_decimal_strings':physical(zstat),'original_files':len(rows),'original_bytes':total,'zip_members':len(rows)+1,'declared_control_roles':len(request['control_inputs']),'complete_client_files':len(manifest),'parts':parts,'native_or_Torch_or_VM_executed':False,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start}
ir=enc(idx);(O/'INDEX.json').write_bytes(ir);need(time.process_time()-cpu<30 and time.monotonic()-start<45,'final original custody bounds')
print(json.dumps({'status':idx['status'],'index':dict(path=str(O/'INDEX.json'),**pin(ir)),'archive':idx['archive'],'manifest':idx['manifest'],'original_files':len(rows),'original_bytes':total,'zip_members':len(rows)+1,'part_count':len(parts),'CPU_seconds':idx['CPU_seconds'],'wall_seconds':idx['wall_seconds']},sort_keys=True))
