import base64,copy,hashlib,importlib.util,io,json,lzma,tarfile
from pathlib import Path
root=Path('/dev/shm/heptatorch-generator35-c10d-v2/deployment-v1')
source=root/'desktop.py';frozen=source.read_bytes()
assert hashlib.sha256(frozen).hexdigest()=='49ff7e29315181bb58ad41479e694f8f40fbded66709d26926afe88c0f6d75e7'
packed=(root/'source-and-readers.tar.xz').read_bytes()
manifest_raw=(root/'deploy-manifest.json').read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
def module():
 spec=importlib.util.spec_from_file_location('only_source_decode_control',source);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
envelope={'schema':'heptatorch.generator35.frozen-desktop-source-input.v1','bytes':len(packed),'sha256':sha(packed),'base64':base64.b64encode(packed).decode()}
payload=encoded(envelope)
m=module();observed,files,manifest=m.decode(payload)
assert observed==envelope and len(files)==16 and files['deploy-manifest.json']==manifest_raw and manifest['source_files']==15
controls=[]
def reject(name,value,needle,overrides=None):
 m=module()
 for k,v in (overrides or {}).items():setattr(m,k,v)
 try:m.decode(encoded(value))
 except (ValueError,lzma.LZMAError,tarfile.TarError) as e:
  assert needle in str(e),(name,str(e))
  controls.append({'name':name,'rejected':True,'error_type':type(e).__name__,'error':str(e),'archive_integrity_pins_bypassed_for_semantic_control':bool(overrides)})
 else:raise AssertionError(name)
x=copy.deepcopy(envelope);x['bytes']=True;reject('boolean archive byte count',x,'complete frozen transport declaration')
x=copy.deepcopy(envelope);x['extra']=True;reject('unrecognized transport field',x,'complete frozen transport declaration')
x=copy.deepcopy(envelope);x['sha256']='0'*64;reject('wrong complete archive pin',x,'complete frozen transport declaration')
x=copy.deepcopy(envelope);b=bytearray(packed);b[len(b)//2]^=1;x['base64']=base64.b64encode(b).decode();reject('complete archive byte corruption',x,'whole exact source transport')
x=copy.deepcopy(envelope);x['base64']=base64.b64encode(packed+b'junk').decode();reject('unconsumed suffix after original archive',x,'whole exact source transport')
def repack(name,change,needle):
 buffer=io.BytesIO()
 entries=[(p,b,'file') for p,b in sorted(files.items())]
 entries=change(entries)
 with tarfile.open(fileobj=buffer,mode='w',format=tarfile.USTAR_FORMAT) as t:
  for path,b,kind in entries:
   info=tarfile.TarInfo(path);info.mode=0o644;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=''
   if kind=='symlink':info.type=tarfile.SYMTYPE;info.linkname='/tmp/untrusted'
   else:info.size=len(b)
   t.addfile(info,None if kind=='symlink' else io.BytesIO(b))
 raw=buffer.getvalue();pack=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=6)
 e=dict(envelope,bytes=len(pack),sha256=sha(pack),base64=base64.b64encode(pack).decode())
 reject(name,e,needle,dict(ARCHIVE_BYTES=len(pack),ARCHIVE_SHA=sha(pack),TAR_BYTES=len(raw),TAR_SHA=sha(raw)))
repack('whole extra file population',lambda a:a+[('extra.py',b'pass\n','file')],'complete unique source member population')
repack('parent traversal after direct outer pin bypass',lambda a:[('../escape.py',b,k) if i==0 else (p,b,k) for i,(p,b,k) in enumerate(a)],'canonical ordinary source member')
repack('symlink member after direct outer pin bypass',lambda a:[(p,b,'symlink') if i==1 else (p,b,k) for i,(p,b,k) in enumerate(a)],'canonical ordinary source member')
repack('producer body corruption after direct outer pin bypass',lambda a:[(p,b+b'\n',k) if i==1 else (p,b,k) for i,(p,b,k) in enumerate(a)],'all complete source bytes and modes')
repack('manifest corruption after direct outer pin bypass',lambda a:[(p,b+b'\n',k) if p=='deploy-manifest.json' else (p,b,k) for p,b,k in a],'entire independent fixed source manifest')
assert len(controls)==10 and source.read_bytes()==frozen and (root/'source-and-readers.tar.xz').read_bytes()==packed
report={'schema':'heptatorch.generator35.desktop-payload-source-controls.v1','status':'PASS_COMPLETE_SOURCE_TRANSPORT_AND_TEN_REFUSALS','positive_controls':1,'rejected_controls':len(controls),'semantic_refusals_bypassing_only_outer_archive_pins':sum(r['archive_integrity_pins_bypassed_for_semantic_control'] for r in controls),'controls':controls,'all_producer_and_transport_inputs_unchanged':True,'source':{'bytes':len(frozen),'sha256':sha(frozen)},'native_executed':False,'Torch_executed':False,'desktop_bootstrap_executed':False}
(root/'payload-controls.json').write_bytes(encoded(report))
request={'host':'desktop','executable':'/usr/bin/python3.12','args':['-I','-S','-B','-c',frozen.decode()],'cwd':'/tmp','stdin':payload.decode(),'idempotency_key':'heptatorch-generator131-lookup-remaining35-c10d-v1','memory_max_bytes':4294967296,'cpu_quota_percent':200,'nice':10,'timeout_seconds':32400}
(root/'start-request.json').write_bytes(encoded(request))
assert len(payload)<1048576
print(json.dumps({'status':report['status'],'controls':10,'source_members':16,'stdin_bytes':len(payload),'new_job_started':False,'request_bytes':len(encoded(request)),'request_sha256':sha(encoded(request))},sort_keys=True))
