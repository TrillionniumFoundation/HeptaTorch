from pathlib import Path
import base64,gzip,hashlib,importlib.util,json,warnings
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'joint3837-native84-stage-v1';OLD=ROOT/'retain800-native84-stage-v1/package'
OBS=ROOT/'package-v8-joint3837';ADMIT=ROOT/'joint3837-admission-preparation-v1/package'
NS='tests/f64_leaf_view_ad_public84_v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
OUT.mkdir(exist_ok=False);pkg=OUT/'package';pkg.mkdir()
for name,origin in [('observer',OBS),('admission',ADMIT),('comparison',OLD/'comparison')]:
 for p in sorted(origin.rglob('*')):
  if p.is_file():save(pkg/name/p.relative_to(origin),p.read_bytes())
for name in ('guard.py','basis-process.py'):save(pkg/name,(OLD/name).read_bytes())
for name in ('guard.py','basis-process.py','comparison/compare.py','comparison/raw_replay.py','observer/cases.json'):
 assert (pkg/name).read_bytes()==(OLD/name).read_bytes(),name
files=[dict(path=p.relative_to(pkg).as_posix(),**pin(p.read_bytes()),mode=0o644)for p in sorted(pkg.rglob('*'))if p.is_file()];assert len(files)==47
save(pkg/'stage-lock.json',js(dict(schema='heptatorch.ad84.joint3837-complete-native-stage.v1',files=files,original_reference_reexecuted=False,original_all84_cases_504_snapshots_7056_fields_72_backward_12_Saved_errors=True,original_phase_seconds=1200,original_outer_seconds=3600)))
spec=importlib.util.spec_from_file_location('new84_source_only',pkg/'observer/run.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.source()
save(OUT/'source-preflight.json',js(dict(status='PASS_COMPLETE_NEW3837_OBSERVER_AND_UNCHANGED_STRICT_SOURCE_ONLY',files=48,original_observe_and_factory_whole_bytes_unchanged=True,original_comparator_and_raw_reader_whole_bytes_unchanged=True,original_cases_and_expected_values_unchanged=True,original_full_supervisor_whole_bytes_unchanged=True,native_executed=False,Torch_executed=False)))
HROOT='/tmp/HeptaTorch-leaf-view-ad84-joint3837-native-H-v1';HOLD='/tmp/HeptaTorch-leaf-view-ad84-retain800-native-H-v1/package';HJ='/tmp/HeptaTorch-joint3837-complete-readonly-admission-H-v1/package'
payload=[]
for p in sorted(pkg.rglob('*')):
 if not p.is_file():continue
 name=p.relative_to(pkg).as_posix();b=p.read_bytes();row=dict(path=name,**pin(b),mode=0o644)
 if name.startswith('admission/'):row['source_path']=HJ+'/'+name[len('admission/'):]
 elif (OLD/name).is_file()and (OLD/name).read_bytes()==b:row['source_path']=HOLD+'/'+name
 else:row['base64']=base64.b64encode(b).decode()
 payload.append(row)
assert len(payload)==48
argv=['/usr/bin/python3','-I','-S','-B',HROOT+'/package/guard.py','--source-root','/tmp/HeptaTorch-joint3837-fill-reshape-source-H-v2/actual/source','--source-package','/tmp/HeptaTorch-joint3837-fill-reshape-source-H-v2/package','--build-root','/tmp/HeptaTorch-joint3837-fill-reshape-native-H-v2/native-sampled-v1/build','--basis','/tmp/HeptaTorch-primary-offline-recovery-v1/shared/build-basis','--reference-archive',HROOT+'/fixed-reference-originals.tar.gz','--output',HROOT+'/actual']
template=(ROOT/'joint3837-native84-stage-template.py').read_text()
assert template.count('ROOT_TOKEN')==template.count('FILES_TOKEN')==template.count('ARGV_TOKEN')==1
stage=template.replace('ROOT_TOKEN',repr(HROOT)).replace('FILES_TOKEN',repr(payload)).replace('ARGV_TOKEN',repr(argv)).encode()
with warnings.catch_warnings():warnings.simplefilter('error');compile(stage,'<frozen-public84-stager>','exec')
save(OUT/'stage-and-run.py',stage);compressed=gzip.compress(stage,mtime=0);encoded=base64.b64encode(compressed).decode();save(OUT/'stdin-gzip.b64',encoded.encode())
meta=dict(stage=pin(stage),gzip=pin(compressed),stdin_ascii_bytes=len(encoded),source_members=48,original_reference_archive=dict(bytes=1928520,sha256='95836d4713d8719e01547fee9816183fd037822d47b8aa35cd7fad86d5f17382'),argv=argv)
save(OUT/'transport.json',js(meta))
loader='import base64,hashlib,os,sys,zlib;from pathlib import Path;'+f'n={len(encoded)};raw_n={len(stage)};b=sys.stdin.buffer.read(n+1);assert len(b)==n;c=base64.b64decode(b,validate=True);assert len(c)=={len(compressed)} and hashlib.sha256(c).hexdigest()=="{pin(compressed)["sha256"]}";z=zlib.decompressobj(31);raw=z.decompress(c,raw_n+1);assert len(raw)==raw_n and z.eof and not z.unused_data and not z.unconsumed_tail and hashlib.sha256(raw).hexdigest()=="{pin(stage)["sha256"]}";os.umask(0o022);p=Path("{HROOT}-bootstrap.py");f=p.open("xb");f.write(raw);f.close();p.chmod(0o644);assert p.read_bytes()==raw;os.execv("/usr/bin/python3",["/usr/bin/python3","-I","-S","-B",str(p)])'
with warnings.catch_warnings():warnings.simplefilter('error');compile(loader,'<frozen-bounded-transport>','exec')
request=dict(host='desktop',executable='/usr/bin/python3',args=['-I','-S','-B','-c',loader],cwd='/tmp',timeout_seconds=3600,idempotency_key='heptatorch-leaf-view-ad84-joint3837-native-strict-v1',stdin=encoded);save(OUT/'request.json',js(request))
rows=[]
for p in sorted(pkg.rglob('*')):
 if p.is_file():rows.append((NS+'/joint3837-native-package-v1/'+p.relative_to(pkg).as_posix(),p.read_bytes()))
for name in ('source-preflight.json','stage-and-run.py','transport.json','request.json'):rows.append((NS+'/evidence/joint3837-native-prepared-v1/'+name,(OUT/name).read_bytes()))
for name in ('derive_joint3837_observer_v8.py','prepare_joint3837_native84_stage_v1.py','joint3837-native84-stage-template.py'):rows.append((NS+'/evidence/joint3837-native-prepared-v1/'+name,(ROOT/name).read_bytes()))
files=[dict(path=p,**pin(b),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())for p,b in rows]
manifest=dict(schema='heptatorch.immutable-publication.v1',description='Same fixed84/504/7056 and complete raw reader on actual3837; ordinary observer and entire comparator unchanged; actual native pending.',files=files)
rows.append((NS+'/evidence/joint3837-native-prepared-v1/publication-manifest.json',js(manifest)))
published=[dict(path=p,**pin(b),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),base64=base64.b64encode(b).decode())for p,b in rows];save(OUT/'publication-rows.json',js(published))
print(json.dumps(dict(files=len(published),bytes=sum(r['bytes']for r in published),manifest=published[-1]|{'base64':'omitted'},transport=meta),sort_keys=True))
