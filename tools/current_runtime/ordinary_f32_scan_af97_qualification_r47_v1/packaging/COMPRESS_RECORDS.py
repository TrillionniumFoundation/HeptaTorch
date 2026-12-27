import base64,hashlib,json,lzma,os,pathlib,stat,struct,sys
q=json.load(sys.stdin)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p):
 b=pathlib.Path(p['path']).read_bytes();need(pin(b)=={k:p[k] for k in ('bytes','sha256')},'input pin '+p['path']);return b
def save(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==b,'write readback')
 return {'path':str(path),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def js(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
O=pathlib.Path(q['output']);O.mkdir(parents=True,exist_ok=False)
I=json.loads(read(q['closure']['index']));S=json.loads(read(q['closure']['objects']))
need([{k:v for k,v in x.items() if k!='source_path'} for x in S]==I['objects'],'object source map')
class Sink:
 def __init__(self,name):
  self.name=name;self.buf=bytearray();self.rows=[];self.total=0;self.sha=hashlib.sha256();self.raw_total=0;self.raw_sha=hashlib.sha256()
  self.z=lzma.LZMACompressor(format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,filters=[{'id':lzma.FILTER_LZMA2,'preset':6,'dict_size':33554432}])
 def compressed(self,b):
  self.total+=len(b);self.sha.update(b);self.buf.extend(b)
  while len(self.buf)>=675000:self.part(bytes(self.buf[:675000]));del self.buf[:675000]
 def part(self,b):
  content=base64.b64encode(b);need(len(content)<=q['maximum_utf8_chunk_bytes'],'part limit')
  rel='data/'+self.name+'.%05d.xz.b64'%len(self.rows)
  p=save(O/rel,content);self.rows.append({**p,'path':rel,'decoded_bytes':len(b),'decoded_sha256':hashlib.sha256(b).hexdigest()})
 def feed(self,b):
  self.raw_total+=len(b);self.raw_sha.update(b);self.compressed(self.z.compress(b))
 def finish(self):
  self.compressed(self.z.flush())
  if self.buf:self.part(bytes(self.buf));self.buf.clear()
  return {'encoding':'base64-consecutive-chunks-of-one-xz-stream','lzma2_dictionary_bytes':33554432,'xz_check':'CRC64','compressed':{'bytes':self.total,'sha256':self.sha.hexdigest()},'uncompressed':{'bytes':self.raw_total,'sha256':self.raw_sha.hexdigest()},'parts':self.rows}
ix=Sink('original-files-index')
with open(q['closure']['index']['path'],'rb') as f:
 for b in iter(lambda:f.read(1048576),b''):ix.feed(b)
ixd=ix.finish();need(ixd['uncompressed']=={k:q['closure']['index'][k] for k in ('bytes','sha256')},'index stream')
ds=Sink('record-objects');ds.feed(b'AF97-RECORDS-v1\n');ds.feed(struct.pack('<Q',len(S)))
for i,r in enumerate(S):
 need(r['object']==i,'ordinal')
 p=pathlib.Path(r['source_path']);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'regular object')
 fields=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
 ds.feed(struct.pack('<QQ',i,r['bytes'])+bytes.fromhex(r['sha256']))
 h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(r['bytes']).encode()+b'\0');nb=0
 with p.open('rb') as f:
  need(fields(os.fstat(f.fileno()))==fields(a),'open identity')
  for b in iter(lambda:f.read(1048576),b''):h.update(b);g.update(b);nb+=len(b);ds.feed(b)
  need(fields(os.fstat(f.fileno()))==fields(a),'read identity')
 need(fields(p.lstat())==fields(a) and nb==r['bytes'] and h.hexdigest()==r['sha256'] and g.hexdigest()==r['git_blob_sha1'],'full object '+str(i))
 if (i+1)%10000==0:print(json.dumps({'objects_compressed':i+1,'uncompressed_bytes':ds.raw_total,'compressed_bytes':ds.total}),flush=True)
ds.feed(b'END-AF97-RECORDS\n');dd=ds.finish()
streams={'schema':'heptatorch.af97.lossless.xz-streams.v1','maximum_chunk_utf8_bytes':900000,'original_files_index':ixd,'record_objects':dd,'files':len(I['files']),'logical_bytes':sum(x['bytes'] for x in I['files']),'objects':len(S),'unique_object_bytes':sum(x['bytes'] for x in S),'native_identity_only':I['native_identity_only'],'record_verification_only':True,'native_execution':False,'scope':'original219 and original610 transport parts, all 37 current test-output roots, five preparation/collection authorities, exact original outer records'}
SP=save(O/'STREAMS.json',js(streams))
report={'status':'LOSSLESS_ARCHIVES_WRITTEN_NOT_YET_CLI_VERIFIED','namespace':q['namespace'],'package_root':str(O),'streams':SP,'data_chunks':len(ixd['parts'])+len(dd['parts']),'files':streams['files'],'logical_bytes':streams['logical_bytes'],'unique_objects':streams['objects'],'compressed_bytes':ixd['compressed']['bytes']+dd['compressed']['bytes'],'utf8_archive_bytes':sum(x['bytes'] for x in ixd['parts']+dd['parts']),'closure':q['closure'],'native_execution':False}
RP=save(pathlib.Path(q['metadata_output'])/'ARCHIVE_BUILD_REPORT.json',js(report))
print(json.dumps({'status':report['status'],'report':RP,'streams':SP,'data_chunks':report['data_chunks'],'compressed_bytes':report['compressed_bytes'],'utf8_archive_bytes':report['utf8_archive_bytes']},sort_keys=True),flush=True)
