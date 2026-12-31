import os,sys,time,json,hashlib,urllib.request,zipfile,stat
from pathlib import Path,PurePosixPath
ROOT=Path('/tmp/scalar-formal-52972355076-local-transport-v1')
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def dump(p,x):
 b=(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 return pin(b)
start=time.monotonic();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated exact local Python transport')
python=Path(sys.executable).resolve();need(pin(python.read_bytes())=={'bytes':13363368,'sha256':'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'},'exact already restored Python image')
need(not ROOT.exists(),'fresh isolated complete artifact transport');ROOT.mkdir(parents=True)
controller=Path(__file__).read_bytes();(ROOT/'CONTROLLER.py').write_bytes(controller)
request=json.loads(sys.stdin.read());url=request['download_url'];need(url.startswith('https://'),'authorized HTTPS artifact reference')
partial=ROOT/'complete.partial';target=ROOT/'complete.zip';digest=hashlib.sha256();count=0
with urllib.request.urlopen(url,timeout=60)as response,partial.open('xb')as f:
 need(response.status==200,'whole HTTP200 artifact response');length=response.headers.get('Content-Length')
 while True:
  need(time.monotonic()-start<1500,'original1500 inner transport deadline')
  block=response.read(65536)
  if not block:break
  count+=len(block);need(count<=31513520,'exact declared artifact bound');f.write(block);digest.update(block)
 f.flush();os.fsync(f.fileno())
need(count==31513520 and digest.hexdigest()=='501f921e4ff9f14518dfe1e91efc75c8acb2b0bd1095942e7b46fe1e8f936eb3','complete official artifact bytes and digest');os.replace(partial,target)
print(json.dumps({'stage':'complete_official_artifact_downloaded','bytes':count,'sha256':digest.hexdigest()}),flush=True)
rows=[];seen=set();decoded=0;selected=[]
with zipfile.ZipFile(target)as z:
 need(len(z.infolist())<=4096 and sum(x.file_size for x in z.infolist())<=1073741824,'complete artifact census bounds')
 for i in z.infolist():
  need(time.monotonic()-start<1500,'original1500 inner census deadline')
  path=PurePosixPath(i.filename);need(not path.is_absolute()and'..'not in path.parts and i.filename not in seen,'unique complete contained member');seen.add(i.filename)
  h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(i.file_size).encode()+b'\0');n=0
  with z.open(i)as stream:
   while True:
    block=stream.read(65536)
    if not block:break
    n+=len(block);h.update(block);g.update(block)
  need(n==i.file_size,'entire original member EOF');decoded+=n;rows.append({'path':i.filename,'bytes':n,'sha256':h.hexdigest(),'git_blob_sha':g.hexdigest(),'CRC32':i.CRC,'compressed_bytes':i.compress_size,'directory':i.is_dir()})
  if path.name in('REPORT.json','PREPARATION_REPORT.json','COMPLETE_CONTROL_INVERSES.json','COMPLETE_WORKFLOW_RELATION.json','COMPLETE110_INPUT_BINDING.json','build.json','REQUEST.json','OBSERVED_LIMITS.json','CHILD.json'):
   need(n<=33554432,'complete selected report bound');raw=z.read(i);dest=ROOT/'selected'/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw);selected.append(rows[-1])
need(pin(python.read_bytes())=={'bytes':13363368,'sha256':'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'},'whole local Python image unchanged')
census={'schema':'heptatorch.scalar-result.complete-formal-artifact-census.v1','transport_scope':'independent local readback; H job terminal not yet recovered; no formal resource claim','head':'12faa3d153c694a0a2d277a34966b81cbbefbaff','run_id':52972355076,'job_id':164011171471,'artifact_id':18333865392,'archive':{'bytes':count,'sha256':digest.hexdigest()},'member_count':len(rows),'decoded_bytes':decoded,'members':rows,'all_member_CRC_SHA256_GitSHA_EOF_checked':True,'selected_complete_reports':selected,'controller':pin(controller),'transport_python':pin(python.read_bytes()),'whole_HTTP_EOF':True,'http_content_length':length,'elapsed_seconds':time.monotonic()-start,'native_executed':False,'Torch_executed':False,'formal_native_stage_qualification_inherited':False,'runtime_qualified':False,'signed_download_reference_published':False}
census_pin=dump(ROOT/'CENSUS.json',census);fd=os.open(ROOT,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
print(json.dumps({'status':'PASS_COMPLETE_OFFICIAL_ARTIFACT_CRC_SHA_EOF','archive':census['archive'],'members':len(rows),'decoded_bytes':decoded,'census':census_pin,'elapsed_seconds':census['elapsed_seconds'],'native_executed':False,'Torch_executed':False}),flush=True)
