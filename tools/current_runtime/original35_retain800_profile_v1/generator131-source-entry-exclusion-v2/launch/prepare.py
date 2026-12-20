import hashlib,json
from pathlib import Path
B=Path('/run/heptatorch-generator131-resume-v1');V=B/'classification-v2'
names=['source_graph.py','entry_exclusion.py','read_primitives.py','model_derivation.py','driver_derivation.py','analysis_derivation.py','analysis_driver.py','new_analysis_reader.py']
files=[]
for name in names:
 raw=(V/name).read_bytes();files.append({'name':name,'text':raw.decode(),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
code="""import hashlib,json,pathlib,sys,traceback
if not __debug__:raise RuntimeError('assertion-enabled exact source analysis required')
ROOT=pathlib.Path('/var/tmp/HeptaTorch-original-generator131-source-entry-exclusion-v2')
ROOT.mkdir(exist_ok=False);SOURCE=ROOT/'source';SOURCE.mkdir()
FILES=json.loads(PAYLOAD_LITERAL)
try:
 for row in FILES:
  raw=row['text'].encode();assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
  target=SOURCE/row['name'];assert target.parent==SOURCE and target.name==row['name']
  with target.open('xb') as f:f.write(raw)
  target.chmod(0o400);assert target.read_bytes()==raw
 (ROOT/'source-manifest.json').write_text(json.dumps({'schema':'heptatorch.generator131.source-read-summary-analysis-source.v2','files':[{k:v for k,v in row.items() if k!='text'} for row in FILES],'classification_pending':True,'general_classifier_complete':False},sort_keys=True,indent=2)+'\\n')
 sys.path.insert(0,str(SOURCE))
 import model_derivation,driver_derivation,analysis_driver,entry_exclusion,new_analysis_reader
 previous=pathlib.Path('/var/tmp/HeptaTorch-original-generator131-source-entry-exclusion-v1/source')
 assert model_derivation.verify((previous/'entry_exclusion.py').read_bytes(),(SOURCE/'entry_exclusion.py').read_bytes())
 assert driver_derivation.verify((previous/'analysis_driver.py').read_bytes(),(SOURCE/'analysis_driver.py').read_bytes())
 assert pathlib.Path(analysis_driver.__file__)==SOURCE/'analysis_driver.py'
 assert pathlib.Path(entry_exclusion.__file__)==SOURCE/'entry_exclusion.py'
 assert pathlib.Path(new_analysis_reader.__file__)==SOURCE/'new_analysis_reader.py'
 analysis_driver.main()
except BaseException:
 (ROOT/'failure.json').write_text(json.dumps({'status':'FAIL_NEW_SOURCE_READ_SUMMARY_ANALYSIS','traceback':traceback.format_exc(),'classification_pending':True,'whole35_qualified':False,'full_pytorch_rewrite_complete':False},sort_keys=True,indent=2)+'\\n');raise
""".replace('PAYLOAD_LITERAL',repr(json.dumps(files,sort_keys=True)))
raw=code.encode();sha=hashlib.sha256(raw).hexdigest();(B/'launch-source-entry-exclusion-v2.py').write_bytes(raw)
request={'host':'ai395','executable':'/tmp/HeptaTorch-original35-ai395-cpython31216-v3/actual-v1/runtime/bin/python3.12','args':['-I','-S','-B','-'],'stdin':code,'cwd':'/var/tmp','idempotency_key':'heptatorch-generator131-source-read-summary-analysis-v2-'+sha[:20],'timeout_seconds':300}
(B/'launch-source-entry-exclusion-v2-request.json').write_text(json.dumps(request,sort_keys=True,indent=2)+'\n')
(V/'launch-source-index.json').write_text(json.dumps({'files':[{k:v for k,v in row.items() if k!='text'} for row in files],'launcher':{'bytes':len(raw),'sha256':sha}},sort_keys=True,indent=2)+'\n')
print(json.dumps({'launcher':{'bytes':len(raw),'sha256':sha},'source_files':len(files),'source_bytes':sum(row['bytes'] for row in files),'idempotency_key':request['idempotency_key']},sort_keys=True))
