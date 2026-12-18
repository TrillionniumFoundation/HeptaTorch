import gzip,hashlib,importlib.util,json,lzma,re,stat,sys,time
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw)
O=Path('/tmp/heptatorch-typed-empty-overlap2962-source-c10d-v1')
P=Path('/tmp/heptatorch-typed-overlap2960-cold-c10d-v1/cold-v1/aggregate.hepta')
B=Path('/tmp/heptatorch-typed-overlap2960-cold-c10d-v1/repository/tools/current_runtime/typed_leaf_overlap2960_v1')
D=Path('/tmp/heptatorch-native2960-full216-empty-original-owner-diagnostic-c10d-v1/report.json')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 a=path.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not path.is_symlink()
 raw=path.read_bytes();b=path.lstat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
 assert all(getattr(a,k)==getattr(b,k)for k in fields)and len(raw)==a.st_size
 return raw
def put(path,raw):
 with path.open('xb')as f:f.write(raw)
 path.chmod(0o644);assert read(path)==raw
def dump(path,obj):put(path,(json.dumps(obj,sort_keys=True,indent=2)+'\n').encode())
def load(path,raw,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);exec(compile(raw,str(path),'exec'),m.__dict__);return m
t0=time.monotonic();parent=read(P);assert pin(parent)==dict(bytes=9798409,sha256='2215f496575c2779cba9fd7831c769d68aa5daf392435ddf2d85fb217b6036f6')
composer=read(B/'compose.py');assert pin(composer)==dict(bytes=6351,sha256='81d50900719972f08ec15f7b4a628ffc63a09bd90756a7a1292058609dd3adea')
diagnosis=read(D);assert pin(diagnosis)==dict(bytes=5016,sha256='fc6c47d50e4b15b0694c6dcf8277aa1f64a9b1215c914b95b022728c428bf27c')
dj=json.loads(diagnosis);assert dj['only_version_differs']is True and dj['actual_version']==0 and dj['expected_version']==1 and not dj['native_executed']and not dj['Torch_executed']and not dj['original_failed_native_rerun']
basis=load(B/'compose.py',composer,'original2960_source_composer')
before=basis.functions(parent);assert len(before)==2960
old=before['typed_autograd217_backward']
old_line=b'  version_updated:u64 = call(s_bump,base_bump,contribution_bump) {"function":"leafversion2873_initial"}\n'
new_line=b'  version_updated:u64 = call(s_bump,root_bump,base_bump,contribution_bump) {"function":"leafempty2962_initial"}\n'
assert old.count(old_line)==1
assert re.search(rb'^block \w+\([^\n]*root_bump:u64[^\n]*\)\n(?:(?!^block )[\s\S])*?'+re.escape(old_line),old,re.M)
new=old.replace(old_line,new_line,1);assert new.replace(new_line,old_line,1)==old
helper=payload['helper'].encode();kernels=new+helper
preserved=old.replace(b'fn typed_autograd217_backward(',b'fn leafempty2962_old_typed_autograd217_backward(',1)
assert preserved.replace(b'fn leafempty2962_old_typed_autograd217_backward(',b'fn typed_autograd217_backward(',1)==old
assert parent.count(old)==1
candidate=parent.replace(old,preserved+new,1)+helper
template=payload['composer_template'].encode()
inverse=template
for edit in reversed(payload['composer_edits']):
 at=edit['offset'];a=edit['old'].encode();b=edit['new'].encode()
 assert inverse[at:at+len(b)]==b
 inverse=inverse[:at]+a+inverse[at+len(b):]
assert inverse==composer
target=pin(candidate)
assert template.count(b'FROZEN_TARGET_PLACEHOLDER')==1 and template.count(b'FROZEN_KERNEL_SHA_PLACEHOLDER')==1
final=template.replace(b'FROZEN_TARGET_PLACEHOLDER',repr(target).encode(),1).replace(b'FROZEN_KERNEL_SHA_PLACEHOLDER',repr(pin(kernels)['sha256']).encode(),1)
assert final.replace(repr(target).encode(),b'FROZEN_TARGET_PLACEHOLDER',1).replace(repr(pin(kernels)['sha256']).encode(),b'FROZEN_KERNEL_SHA_PLACEHOLDER',1)==template
support={}
for name,digest in [('basis-source-checker.py','9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'),('basis-full-parser.py','6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead')]:
 raw=read(B/name);assert pin(raw)['sha256']==digest;support[name]=raw
O.mkdir(exist_ok=False);M=O/'module';M.mkdir()
put(O/'executed.py',payload['program'].encode());put(O/'request-payload.json',payload_raw)
put(O/'original-empty-diagnostic.json',diagnosis)
put(O/'composer-template.py',template);dump(O/'composer-template-edits.json',payload['composer_edits'])
put(M/'compose.py',final);put(M/'kernels.hepta',kernels);put(M/'basis-2960-compose.py',composer)
for name,raw in support.items():put(M/name,raw)
put(O/'original-typed_autograd217_backward.hepta',old)
put(O/'original-leafversion2873_initial.hepta',before['leafversion2873_initial'])
put(O/'original-leaflayout2849_tensor.hepta',before['leaflayout2849_tensor'])
put(O/'original-leafov1_old_leaflayout2849_geometry.hepta',before['leafov1_old_leaflayout2849_geometry'])
module=load(M/'compose.py',final,'empty2962_frozen_composer')
source,report=module.compose(P);assert source==candidate and report['functions']==2962 and report['complete2960_byte_inverse']
put(O/'aggregate.hepta',source)
dump(O/'source-admission.json',report)
raw=read(O/'source-admission.json');put(O/'source-admission.json.gz',gzip.compress(raw,mtime=0))
put(O/'aggregate.hepta.xz',lzma.compress(source,format=lzma.FORMAT_XZ,preset=6))
assert read(P)==parent and read(B/'compose.py')==composer and read(D)==diagnosis
for name,raw in support.items():assert read(B/name)==raw
proof=dict(schema='heptatorch.empty-overlap2962.source-generation.v1',status='PASS_COMPLETE_2960_BYTE_INVERSE_AND_ALL2962_SOURCE_ONLY',parent=pin(parent),source=pin(source),functions=2962,changed=['typed_autograd217_backward'],preserved_alias='leafempty2962_old_typed_autograd217_backward',helper='leafempty2962_initial',unchanged_parent_functions=2959,backward_call_edits=1,composer_template_exact_inverse=True,complete2960_byte_inverse=True,all2962_source_parser_ssa_call_arity_dag=True,diagnostic=pin(diagnosis),native_executed=False,Torch_executed=False,runtime_qualified=False,elapsed_seconds=time.monotonic()-t0,files={str(p.relative_to(O)):{**pin(read(p)),'mode':stat.S_IMODE(p.stat().st_mode)}for p in sorted(O.rglob('*'))if p.is_file()})
dump(O/'receipt.json',proof)
print(json.dumps({k:proof[k]for k in('status','parent','source','functions','complete2960_byte_inverse','native_executed','Torch_executed','runtime_qualified','elapsed_seconds')},sort_keys=True),flush=True)
