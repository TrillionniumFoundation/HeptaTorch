from pathlib import Path
import hashlib,io,json,lzma,stat,tarfile
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d');R=B/'HeptaTorch';O=R/'tools/current_runtime/prelu_f32';E=O/'evidence/source-only-v1';P=B/'publication-github/prelu-source-only-v1'
E.mkdir(parents=True,exist_ok=False);P.mkdir(exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and p.resolve()==p
 b=p.read_bytes();z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 assert key(a)==key(z);return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 assert read(p)==b
def js(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
archive=read(B/'prelu-source-model-evidence-v1.tar.xz');assert len(archive)==542444 and sha(archive)=='06467489bd805bc135f7aa66cd4a249908f24e74ebb539d8d6a56658b8ac05f5'
d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);plain=d.decompress(archive);assert d.eof and not d.unused_data and sha(plain)=='6218c6fdea6329c4a5edadaf115d813cb8ec8238dcfef18fad174864c513989d'
with tarfile.open(fileobj=io.BytesIO(plain),mode='r:') as t:
 members=t.getmembers();assert len(members)==95 and all(m.isfile() for m in members) and len({m.name for m in members})==95
 payload={m.name:t.extractfile(m).read() for m in members};modes={m.name:m.mode for m in members}
manifest=json.loads(payload['manifest.json']);assert len(manifest['files'])==93 and sha(payload['manifest.json'])=='f17be42a54f61ce1fc6d8220ee85c89a18b6ce086403c6f7f97e004d75d1f308'
for f in manifest['files']:
 raw=payload[f['path']];assert len(raw)==f['bytes'] and sha(raw)==f['sha256'] and modes[f['path']]==f['mode']
for n in ('reduction-stress-source-0-None.json','unit-empty-reduction-source-report.json'):assert json.loads(payload['prelu-native-draft/'+n])['status']=='PASS'
cr=read(O/'source-contract.json');assert sha(cr)=='6b5c39592db95d271687f9d66faeaff08f0e717b38b9de636c873feb1f726d6d';c=json.loads(cr);assert c['candidate_source_sha256']=='5ad6d4dea63ee9176f7565310bc1e21e673833448510d07842a7b6b094013a67'
sources=[]
for group in ('local_inputs','kernel_files'):
 for n,h in c[group].items():
  p=O/n;raw=read(p);assert sha(raw)==h and raw==payload['prelu-native-draft/'+n];sources.append(p)
assert len(sources)==15 and cr==payload['prelu-native-draft/source-contract.json'];sources.append(O/'source-contract.json')
write(O/'README.md',payload['prelu-native-draft/README.md']);sources.append(O/'README.md')
write(E/'source-model-evidence.tar.xz',archive);write(E/'source-model-members.json',payload['manifest.json'])
containers=[dict(path='source-model-evidence.tar.xz',bytes=len(archive),sha256=sha(archive),tar_sha256=sha(plain),tar_bytes=len(plain),members=95,complete_member_bytes_and_modes_checked=True)]
def preserve(raw,dest,original):
 if len(raw)>65536:
  z=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=9);d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);x=d.decompress(z);assert d.eof and not d.unused_data and x==raw
  dest=dest.with_name(dest.name+'.xz');write(dest,z);containers.append(dict(path=str(dest.relative_to(E)),bytes=len(z),sha256=sha(z),original_path=original,original_bytes=len(raw),original_sha256=sha(raw),complete_decompression_checked=True))
 else:write(dest,raw)
S=B/'prelu-source-v1'
for p in sorted(S.rglob('*')):
 if p.is_file():preserve(read(p),E/'source-seal'/p.relative_to(S),str(p))
assert read(S/'sealed-v1/aggregate.hepta')==payload['prelu-native-draft/aggregate.local.hepta']
for remote,member in [('prelu-fixed-oracle-semantics-v1/report.json','report.json'),('prelu-fixed-oracle-phases-v2/report.json','phase-reference-v2.json'),('prelu-fixed-oracle-reduction-stress-v1/report.json','reduction-stress-reference-v1.json'),('prelu-fixed-oracle-reduction-unit-v1/report.json','reduction-unit-reference-v1.json')]:assert read(B/remote)==payload['prelu-source-study-v1/'+member]
names=('word-phase-model-report.json','three-operand-phase-v2-report.json','backward-model-report.json','reduction-stress-model-0-None.json','reduction-stress-source-0-None.json','unit-empty-reduction-source-report.json')
for n in names:preserve(payload['prelu-native-draft/'+n],E/'source-model-results'/n,'source-model-evidence.tar.xz:prelu-native-draft/'+n)
write(E/'containers.json',js(containers))
summary=dict(status='PASS_PRELU_SOURCE_SEAL_AND_SOURCE_INTERPRETATION_ONLY',source_sha256=c['candidate_source_sha256'],functions=1082,added_functions=19,changed_functions=6,source_input_files=711,corruptions=54,production_refusals=108,call_interfaces=253,word_phase=[1176,62916],three_operand_phase=[360,18960],backward=[126,1206,126],stress_reduction=[153,2603,153],unit_empty_reduction=[256,752,256],native_execution_performed=False,full_pytorch_rewrite_complete=False,initial_failed_observations_preserved=True)
write(E/'summary.json',js(summary));write(E/'publication-builder.py',read(Path(__file__)))
def row(p):
 b=read(p)
 try:b.decode('utf-8');encoding='utf-8'
 except UnicodeDecodeError:encoding='base64'
 return dict(path=str(p.relative_to(R)),remote_path=str(p),bytes=len(b),sha256=sha(b),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),encoding=encoding,mode='100644')
rows=[row(p) for p in sources+sorted(p for p in E.rglob('*') if p.is_file())];assert len({x['path'] for x in rows})==len(rows)
write(E/'submission-files.json',js(dict(status='READY_SOURCE_ONLY_PUBLICATION',files=rows,github_upload_performed=False,native_execution_performed=False)));rows.append(row(E/'submission-files.json'));upload=js(rows);write(P/'upload-rows.json',upload)
print(json.dumps(dict(status='READY_PRELU_SOURCE_ONLY_PUBLICATION',files=len(rows),bytes=sum(x['bytes'] for x in rows),manifest_sha256=sha(upload),manifest=str(P/'upload-rows.json'),source_sha256=c['candidate_source_sha256'],native_execution_performed=False,github_upload_performed=False)),flush=True)
