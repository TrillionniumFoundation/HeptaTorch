from pathlib import Path
import base64,hashlib,importlib.util,json,zipfile,zlib
R=Path(__file__).parent
p=R/'prepared/current110_capacity_ci.py'
spec=importlib.util.spec_from_file_location('_capacity_driver_fixture',p);D=importlib.util.module_from_spec(spec);spec.loader.exec_module(D)
archive=Path('/workspace/heptatorch-r55-durable-evidence/heptatorch-r55-applications-52867414311.zip')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
with zipfile.ZipFile(archive)as z:
 native=json.loads(z.read('native/result/REPORT.json'));root=Path(native['native']['path']).parents[3]
 head=json.loads(z.read('native/REPORT.json'))['head'];files={}
 def read(path,expected=None):
  relative=Path(path).relative_to(root).as_posix();raw=z.read(relative)
  if expected is not None:assert(pin(raw)['bytes'],pin(raw)['sha256'])==expected,relative
  files[relative]={'base64':base64.b64encode(raw).decode(),**pin(raw)};return raw
 actual=D.cap_baseline(root,head,'52867414311','1',read)
fixture={'schema':'heptatorch.capacity-ci.genuine-ci4-field-fixture.v2','source_archive':{'bytes':51289021,'sha256':'6f86e089728acf8748689437cee64cb37537622325c4608b9400fa07fb87e195'},'original_root':str(root),'head':head,'run_id':'52867414311','run_attempt':'1','files':files,'actual_field_check':{'all_units':actual['proof']['all_units'],'all_function_paths':actual['proof']['all_function_paths'],'all_original_processes':actual['proof']['all_original_processes']},'new_candidate_qualification':None,'source_origin':'exact original complete CI4 ZIP bytes; no values or raw reports rewritten'}
raw=enc(fixture);packed=zlib.compress(raw,9);envelope=enc({'schema':'heptatorch.strict-single-zlib-base64.v1','decoded':pin(raw),'compressed':pin(packed),'base64':base64.b64encode(packed).decode()})
(R/'prepared/CI4_BASELINE_FIELDS.zlib-base64.json').write_bytes(envelope)
print(json.dumps({'status':'PASS_GENUINE_CI4_BASELINE_FIELD_REPLAY','files':len(files),'original_bytes':sum(r['bytes']for r in files.values()),'fixture':pin(envelope),'field_check':fixture['actual_field_check']},sort_keys=True))
