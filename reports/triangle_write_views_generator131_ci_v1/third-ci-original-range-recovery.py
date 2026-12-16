import hashlib,io,json,re,subprocess,urllib.request,urllib.error,zipfile,zlib
from pathlib import Path
root=Path('/data/heptatorch-26f138-generator-third-failure-ranges-v3');root.mkdir(exist_ok=False)
artifact=16993319821;total=4025877243
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args):return None
token=subprocess.run(['gh','auth','token'],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout.decode().strip()
request=urllib.request.Request('https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/'+str(artifact)+'/zip',headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'})
try:
 urllib.request.build_opener(NoRedirect()).open(request,timeout=30)
 raise ValueError('required exact official redirect')
except urllib.error.HTTPError as e:
 assert e.code in (301,302,303,307,308),e.code
 url=e.headers['Location'];assert url.startswith('https://')
del token,request
class Remote(io.RawIOBase):
 def __init__(self):self.position=0;self.cache=[];self.transfers=[];self.etag=None;self.downloaded=0
 def readable(self):return True
 def seekable(self):return True
 def tell(self):return self.position
 def seek(self,n,whence=0):
  self.position=n if whence==0 else self.position+n if whence==1 else total+n
  assert 0<=self.position<=total
  return self.position
 def read(self,n=-1):
  if n<0:n=total-self.position
  n=min(n,total-self.position);assert n<=96<<20
  if n==0:return b''
  if n>(1<<20):
   pieces=[];remaining=n
   while remaining:
    size=min(1<<20,remaining);pieces.append(self.read(size));remaining-=size
   return b''.join(pieces)
  begin=self.position;end=begin+n
  for a,b,raw in self.cache:
   if a<=begin and b>=end:self.position=end;return raw[begin-a:end-a]
  start=max(0,begin-4096);stop=min(total,max(end,start+(256<<10)))
  headers={'Range':'bytes=%d-%d'%(start,stop-1)}
  if self.etag:headers['If-Match']=self.etag
  with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=60) as response:
   assert response.status==206
   assert response.headers.get('Content-Range')=='bytes %d-%d/%d'%(start,stop-1,total)
   tag=response.headers.get('ETag');assert tag
   if self.etag is None:self.etag=tag
   assert tag==self.etag
   raw=response.read(stop-start+1);assert len(raw)==stop-start and not response.read(1)
  self.downloaded+=len(raw);assert self.downloaded<=128<<20
  path=root/('range-%012d-%012d.bin'%(start,stop));path.write_bytes(raw)
  self.transfers.append(dict(path=str(path),start=start,end=stop,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),etag=tag))
  (root/'completed-ranges.json').write_text(json.dumps(self.transfers,sort_keys=True,indent=2)+'\n')
  print(json.dumps(dict(completed_range_start=start,completed_range_end=stop,downloaded_bytes=self.downloaded)),flush=True)
  self.cache.append((start,stop,raw));self.position=end
  return raw[begin-start:end-start]
remote=Remote();rows=[]
with zipfile.ZipFile(remote) as archive:
 names=archive.namelist()
 suffixes=['/evidence/independent-ci-qualification.json','/source-stage/repository/tests/triangle_write_views_generator131_default_ci_v1/complete-source-inverses.json']
 for suffix in suffixes:
  hits=[n for n in names if n == '_temp/hia-generator131-default2350'+suffix]
  if not hits and 'complete-source' in suffix:hits=[n for n in names if n.endswith('/triangle_write_views_generator131_default_ci_v1/complete-source-inverses.json')]
  assert len(hits)==1,(suffix,hits)
  info=archive.getinfo(hits[0]);raw=archive.read(info);assert len(raw)==info.file_size and zlib.crc32(raw)&0xffffffff==info.CRC
  path=root/Path(info.filename).name;path.write_bytes(raw)
  row=dict(member=info.filename,path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),crc32='%08x'%info.CRC);rows.append(row)
  if path.name=='independent-ci-qualification.json':
   d=json.loads(raw);print(json.dumps(dict(qualification=row,status=d.get('status'),error=d.get('error'),complete_bound_files=d.get('complete_bound_files'))),flush=True)
proof=dict(status='PASS_COMPLETE_SELECTED_ORIGINAL_MEMBERS_FROM_VERSION_PINNED_OFFICIAL_RANGES',artifact=artifact,original_archive_bytes=total,official_original_sha256='bf1c3400b1cf019e5481440eed8cb3a42af4b2d2d7fe867b5521cdee91c54d07',whole_original_archive_sha256_locally_verified=False,all_original_archive_members_read=False,archive_central_directory_members=len(names),members=rows,ranges=remote.transfers,downloaded_bytes=remote.downloaded,credential_sent_only_to_original_GitHub_API=True,native_or_Torch_executed=False)
(root/'verification.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(json.dumps(proof),flush=True)
