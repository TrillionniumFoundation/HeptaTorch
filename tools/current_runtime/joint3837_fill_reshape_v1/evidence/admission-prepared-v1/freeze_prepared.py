from pathlib import Path
import base64,gzip,hashlib,json
HERE=Path(__file__).resolve().parent
PKG=HERE/'package'
NS='tools/current_runtime/joint3837_fill_reshape_v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
items=[]
for p in sorted(PKG.rglob('*')):
 if p.is_file():items.append(dict(path=p.relative_to(PKG).as_posix(),content=base64.b64encode(p.read_bytes()).decode(),**pin(p.read_bytes()),mode=0o644))
assert len(items)==16
root='/tmp/HeptaTorch-joint3837-complete-readonly-admission-H-v1'
argv=['/usr/bin/python3','-I','-S','-B',root+'/package/run_admission.py','--source-root','/tmp/HeptaTorch-joint3837-fill-reshape-source-H-v2/actual/source','--source-package','/tmp/HeptaTorch-joint3837-fill-reshape-source-H-v2/package','--build-root','/tmp/HeptaTorch-joint3837-fill-reshape-native-H-v2/native-sampled-v1/build','--basis','/tmp/HeptaTorch-primary-offline-recovery-v1/shared/build-basis','--output',root+'/actual/admission.json']
stage=('import base64,hashlib,json,os\nfrom pathlib import Path\nos.umask(0o022)\nROOT=Path('+repr(root)+')\nFILES='+repr(items)+'\nROOT.mkdir(exist_ok=False);package=ROOT/"package";package.mkdir()\nfor row in FILES:\n p=package/row["path"];p.parent.mkdir(parents=True,exist_ok=True);raw=base64.b64decode(row["content"],validate=True)\n assert len(raw)==row["bytes"]and hashlib.sha256(raw).hexdigest()==row["sha256"]\n with p.open("xb")as f:f.write(raw)\n p.chmod(row["mode"]);assert p.read_bytes()==raw and p.stat().st_nlink==1\nassert {p.relative_to(package).as_posix()for p in package.rglob("*")if p.is_file()}=={r["path"]for r in FILES}\nargv='+repr(argv)+'\nos.execv(argv[0],argv)\n').encode()
write(HERE/'stage-and-admit.py',stage);compressed=gzip.compress(stage,mtime=0);encoded=base64.b64encode(compressed).decode();write(HERE/'stdin-gzip.b64',encoded.encode())
meta=dict(stage=pin(stage),gzip=pin(compressed),stdin_ascii_bytes=len(encoded),host='desktop',root=root,argv=argv,original_timeout_seconds=1200,actual_admission_pending=True,native_execution_requested=False,Torch_execution_requested=False)
write(HERE/'transport.json',js(meta))
loader='import base64,hashlib,os,sys,zlib;from pathlib import Path;'+f'n={len(encoded)};raw_n={len(stage)};b=sys.stdin.buffer.read(n+1);assert len(b)==n;c=base64.b64decode(b,validate=True);assert len(c)=={len(compressed)}and hashlib.sha256(c).hexdigest()=="{pin(compressed)["sha256"]}";z=zlib.decompressobj(31);raw=z.decompress(c,raw_n+1);assert len(raw)==raw_n and z.eof and not z.unused_data and not z.unconsumed_tail and hashlib.sha256(raw).hexdigest()=="{pin(stage)["sha256"]}";os.umask(0o022);p=Path("{root}-bootstrap.py");f=p.open("xb");f.write(raw);f.close();p.chmod(0o644);assert p.read_bytes()==raw;os.execv("/usr/bin/python3",["/usr/bin/python3","-I","-S","-B",str(p)])'
request=dict(host='desktop',executable='/usr/bin/python3',args=['-I','-S','-B','-c',loader],cwd='/tmp',timeout_seconds=1200,idempotency_key='heptatorch-joint3837-complete-readonly-admission-v1',stdin=encoded)
write(HERE/'request.json',js(request))
rows=[]
for p in sorted(PKG.rglob('*')):
 if p.is_file():rows.append((NS+'/admission-package-v1/'+p.relative_to(PKG).as_posix(),p.read_bytes()))
for name in ['derive.py','finish_package.py','source-prefix.pyfrag','outer-extension.pyfrag','preflight-extension.pyfrag','run-admission-inverse.json','actual-local-source-check.json','actual-local-run-help.txt','stage-and-admit.py','transport.json','request.json','freeze_prepared.py']:
 rows.append((NS+'/evidence/admission-prepared-v1/'+name,(HERE/name).read_bytes()))
files=[dict(path=path,**pin(b),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())for path,b in rows]
manifest=dict(schema='heptatorch.immutable-publication.v1',description='Complete3837 source and native admission; whole original v4 still executed; actual read-only gate pending, no numeric qualification.',source=pin((PKG/'admission.py').read_bytes()),files=files)
rows.append((NS+'/evidence/admission-prepared-v1/publication-manifest.json',js(manifest)))
out=[dict(path=path,**pin(b),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),base64=base64.b64encode(b).decode())for path,b in rows]
write(HERE/'publication-rows.json',js(out))
print(json.dumps(dict(files=len(out),bytes=sum(r['bytes']for r in out),manifest=out[-1]|{'base64':'omitted'},transport=meta),sort_keys=True))
