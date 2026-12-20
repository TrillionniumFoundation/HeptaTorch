"""A fresh pure analysis identity for the complete conditional source prefix."""
import hashlib,json,pathlib,sys
B=pathlib.Path('/run/heptatorch-generator131-resume-v1');S=B/'classification-v6';sys.path.insert(0,str(S));import resource_model_derivation
assert resource_model_derivation.verify((B/'classification-v5/entry_exclusion.py').read_bytes(),(S/'entry_exclusion.py').read_bytes())
files=[]
for p in sorted(S.glob('*.py')):
 raw=p.read_bytes();compile(raw,str(p),'exec',dont_inherit=True,optimize=0);files.append(dict(name=p.name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),text=raw.decode()))
ROOT='/var/tmp/HeptaTorch-original-generator131-resource-prefix-conditions-v1'
loader="""import hashlib,io,json,lzma,pathlib,stat,sys,tarfile,traceback
if not __debug__:raise RuntimeError('assertion-enabled conditional analysis required')
ROOT=pathlib.Path(ROOT_VALUE);ROOT.mkdir(exist_ok=False);SOURCE=ROOT/'source';SOURCE.mkdir()
FILES=json.loads(FILES_VALUE)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def stable(path):
 assert path.resolve(strict=True)==path
 a=path.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
 raw=path.read_bytes();b=path.lstat();keys=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink');before={k:getattr(a,k) for k in keys};assert before=={k:getattr(b,k) for k in keys};return raw,before
def save(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\\n')
try:
 for row in FILES:
  raw=row['text'].encode();assert identity(raw)=={k:row[k] for k in ('bytes','sha256')};path=SOURCE/row['name'];assert path.parent==SOURCE
  with path.open('xb') as f:f.write(raw)
  path.chmod(0o400);assert path.read_bytes()==raw
 save(ROOT/'source-manifest.json',dict(schema='heptatorch.generator131.resource-prefix-source.v1',files=[{k:v for k,v in row.items() if k!='text'} for row in FILES],classification_pending=True))
 previous=pathlib.Path('/var/tmp/HeptaTorch-original-generator131-source-zero-pair-analysis-v4')
 six=pathlib.Path('/var/tmp/HeptaTorch-generator131-six-original-input-domain-v1')
 manifest_raw,manifest_physical=stable(six/'manifest.json');assert identity(manifest_raw)==dict(bytes=27260,sha256='1151b7682f276cb59e9b0280bdd31cebeb2d769dcfecc85458a4483a65fdae6f');manifest=json.loads(manifest_raw)
 archive_raw,archive_physical=stable(six/'complete-six-input-domain.tar.xz');assert identity(archive_raw)==dict(bytes=8440,sha256='1635ef63439acb155f6f5e23bab71067fe170830d4a55561e13d62589b90d5c8')
 decoder=lzma.LZMADecompressor();expanded=decoder.decompress(archive_raw);assert decoder.eof and not decoder.unused_data
 target=ROOT/'input-domain';target.mkdir();expected={r['path']:r for r in manifest['members']};seen=set()
 with tarfile.open(fileobj=io.BytesIO(expanded),mode='r:') as tar:
  for item in tar.getmembers():
   name=pathlib.PurePosixPath(item.name);assert item.isfile() and not name.is_absolute() and '..' not in name.parts and item.name in expected and item.name not in seen
   row=expected[item.name];raw=tar.extractfile(item).read();assert identity(raw)=={k:row[k] for k in ('bytes','sha256')} and item.mode==row['mode'];path=target/item.name;path.parent.mkdir(parents=True,exist_ok=True)
   with path.open('xb') as f:f.write(raw)
   path.chmod(row['mode']);assert path.read_bytes()==raw;seen.add(item.name)
 assert len(seen)==35 and seen==set(expected)
 save(ROOT/'input-restoration.json',dict(status='PASS_ALL35_ORIGINAL_INPUT_MEMBERS',manifest=identity(manifest_raw),manifest_physical=manifest_physical,archive=identity(archive_raw),archive_physical=archive_physical,members=35,original_bytes=sum(r['bytes'] for r in expected.values()),historical_physical_identity_transferred=False))
 sys.path.insert(0,str(SOURCE));import run_conditions,entry_exclusion,resource_model_derivation
 assert resource_model_derivation.verify((previous/'source/entry_exclusion.py').read_bytes(),(SOURCE/'entry_exclusion.py').read_bytes())
 assert pathlib.Path(run_conditions.__file__)==SOURCE/'run_conditions.py' and pathlib.Path(entry_exclusion.__file__)==SOURCE/'entry_exclusion.py'
 run_conditions.main(['--source-dir','/var/tmp/HeptaTorch-original-generator131-current31-probe-preparation-v1/actual-v1/current-source','--source-manifest','/var/tmp/HeptaTorch-generator131-current31-and-admission-preserved-v1/manifest.json','--input-domain',str(target),'--prior-analysis',str(previous/'analysis.json'),'--previous-model',str(previous/'source/entry_exclusion.py'),'--output',str(ROOT/'actual-v1')])
 assert stable(six/'manifest.json')==(manifest_raw,manifest_physical) and stable(six/'complete-six-input-domain.tar.xz')==(archive_raw,archive_physical)
except BaseException:
 save(ROOT/'failure.json',dict(status='FAIL_NEW_CONDITIONAL_SOURCE_ANALYSIS',traceback=traceback.format_exc(),classification_pending=True));raise
""".replace('ROOT_VALUE',repr(ROOT)).replace('FILES_VALUE',repr(json.dumps(files,sort_keys=True)))
compile(loader,'resource-conditions-loader','exec',dont_inherit=True,optimize=0);digest=hashlib.sha256(loader.encode()).hexdigest();out=B/'resource-conditions-launch';out.mkdir(exist_ok=True)
(out/'loader.py').write_text(loader);request=dict(host='ai395',executable='/tmp/HeptaTorch-original35-ai395-cpython31216-v3/actual-v1/runtime/bin/python3.12',args=['-I','-S','-B','-'],cwd='/var/tmp',stdin=loader,idempotency_key='heptatorch-generator131-resource-prefix-conditions-v1-'+digest[:20],timeout_seconds=300)
(out/'request.json').write_text(json.dumps(request,sort_keys=True,indent=2)+'\n');(out/'source-bundle.json').write_text(json.dumps(dict(files=files),sort_keys=True)+'\n')
print(json.dumps(dict(status='PASS_WHOLE_INVERSE_AND_NEW_LOADER',source_files=len(files),loader=dict(bytes=len(loader.encode()),sha256=digest),root=ROOT),sort_keys=True))
