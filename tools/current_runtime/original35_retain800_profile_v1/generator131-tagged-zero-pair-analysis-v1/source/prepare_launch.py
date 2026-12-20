"""Prepare a separately identified pure analysis; never replay a native job."""
import hashlib,json,pathlib,sys

B=pathlib.Path('/run/heptatorch-generator131-resume-v1')
S=B/'classification-v5'
sys.path.insert(0,str(S))
import model_derivation,loop_derivation,driver_derivation
old=B/'classification'
assert loop_derivation.verify(model_derivation.derive((old/'entry_exclusion.py').read_bytes()),(S/'entry_exclusion.py').read_bytes())
assert driver_derivation.verify((old/'analysis_driver.py').read_bytes(),(S/'analysis_driver.py').read_bytes())
names=('source_graph.py','entry_exclusion.py','read_primitives.py','zero_pair_runs.py','loop_derivation.py','model_derivation.py','driver_derivation.py','analysis_derivation.py','analysis_driver.py','new_analysis_reader.py')
files=[]
for name in names:
 raw=(S/name).read_bytes();compile(raw,str(S/name),'exec',dont_inherit=True,optimize=0)
 files.append(dict(name=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),text=raw.decode()))
root='/var/tmp/HeptaTorch-original-generator131-source-zero-pair-analysis-v4'
loader="""import hashlib,json,pathlib,sys,traceback
if not __debug__:raise RuntimeError('assertion-enabled exact source analysis required')
ROOT=pathlib.Path(ROOT_VALUE)
ROOT.mkdir(exist_ok=False);SOURCE=ROOT/'source';SOURCE.mkdir()
FILES=json.loads(FILES_VALUE)
try:
 for row in FILES:
  raw=row['text'].encode();assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
  target=SOURCE/row['name'];assert target.parent==SOURCE and target.name==row['name']
  with target.open('xb') as f:f.write(raw)
  target.chmod(0o400);assert target.read_bytes()==raw
 (ROOT/'source-manifest.json').write_text(json.dumps({'schema':'heptatorch.generator131.source-zero-pair-analysis-source.v1','files':[{k:v for k,v in row.items() if k!='text'} for row in FILES],'classification_pending':True,'general_classifier_complete':False},sort_keys=True,indent=2)+'\\n')
 sys.path.insert(0,str(SOURCE))
 import model_derivation,loop_derivation,driver_derivation,analysis_driver,entry_exclusion,new_analysis_reader
 previous=pathlib.Path('/var/tmp/HeptaTorch-original-generator131-source-entry-exclusion-v1/source')
 intermediate=model_derivation.derive((previous/'entry_exclusion.py').read_bytes())
 assert loop_derivation.verify(intermediate,(SOURCE/'entry_exclusion.py').read_bytes())
 assert driver_derivation.verify((previous/'analysis_driver.py').read_bytes(),(SOURCE/'analysis_driver.py').read_bytes())
 assert pathlib.Path(analysis_driver.__file__)==SOURCE/'analysis_driver.py'
 assert pathlib.Path(entry_exclusion.__file__)==SOURCE/'entry_exclusion.py'
 assert pathlib.Path(new_analysis_reader.__file__)==SOURCE/'new_analysis_reader.py'
 analysis_driver.main()
except BaseException:
 (ROOT/'failure.json').write_text(json.dumps({'status':'FAIL_NEW_SOURCE_ZERO_PAIR_ANALYSIS','traceback':traceback.format_exc(),'classification_pending':True,'whole35_qualified':False,'full_pytorch_rewrite_complete':False},sort_keys=True,indent=2)+'\\n');raise
""".replace('ROOT_VALUE',repr(root)).replace('FILES_VALUE',repr(json.dumps(files,sort_keys=True)))
compile(loader,'zero-pair-v4-loader','exec',dont_inherit=True,optimize=0)
digest=hashlib.sha256(loader.encode()).hexdigest()
out=B/'zero-pair-analysis-v4-launch';out.mkdir(exist_ok=True)
(out/'loader.py').write_text(loader)
request=dict(args=['-I','-S','-B','-'],cwd='/var/tmp',executable='/tmp/HeptaTorch-original35-ai395-cpython31216-v3/actual-v1/runtime/bin/python3.12',host='ai395',idempotency_key='heptatorch-generator131-source-zero-pair-analysis-v4-'+digest[:20],stdin=loader,timeout_seconds=300)
(out/'request.json').write_text(json.dumps(request,sort_keys=True,indent=2)+'\n')
allfiles=[]
for p in sorted(S.glob('*.py')):
 raw=p.read_bytes();allfiles.append(dict(path=str(p.relative_to(B)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),text=raw.decode()))
(out/'source-bundle.json').write_text(json.dumps(dict(files=allfiles),sort_keys=True)+'\n')
print(json.dumps(dict(status='PASS_WHOLE_INVERSES_AND_FRESH_LOADER',root=root,source_files=len(files),all_python_sources=len(allfiles),loader_bytes=len(loader.encode()),loader_sha256=digest,request_path=str(out/'request.json')),sort_keys=True))
