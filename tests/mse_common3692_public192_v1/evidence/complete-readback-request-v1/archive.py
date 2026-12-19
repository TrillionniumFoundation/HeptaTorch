from pathlib import Path
import base64,gzip,hashlib,json,stat,sys
OUT=Path('/tmp/HeptaTorch-common3692-mse192-complete-readback-H-v1')
NATIVE=Path('/tmp/HeptaTorch-common3692-mse-public192-native-H-v1')
PURE=Path('/tmp/HeptaTorch-common3692-mse-public192-pure-H-v2')
NPREP=Path('/tmp/HeptaTorch-common3692-mse-public192-preparation-H-v1')
PPREP=Path('/tmp/HeptaTorch-common3692-mse-public192-pure-preparation-H-v2')
BOUND=Path('/tmp/HeptaTorch-common3692-mse-public192-git-stage-H-v1/bound')
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary original')
 raw=path.read_bytes();z=path.lstat()
 need(len(raw)==a.st_size and len(raw)<2097152 and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'stable bounded complete original')
 return raw,stat.S_IMODE(a.st_mode)
def encoded(value):return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated archive')
OUT.mkdir(parents=True,exist_ok=False)
records=[];captured={}
def add(name,path,wanted=None):
 raw,mode=read(path);identity=pin(raw)
 if wanted is not None:need(identity==wanted,'exact original '+name)
 need(name not in captured,'unique archive label')
 captured[name]=(path,raw,mode);records.append(dict(name=name,path=str(path),mode=mode,**identity,content_base64=base64.b64encode(raw).decode()))
 return raw
manifest_raw=add('native/package/native-source-manifest.json',NATIVE/'package/native-source-manifest.json',dict(bytes=5233,sha256='72710592ffc040b6a2caa3987c9c6d52c780857c8334b042057c9497d3d2271d'))
manifest=json.loads(manifest_raw);need(len(manifest['files'])==31,'all32 source files')
for name,wanted in sorted(manifest['files'].items()):
 relative=Path(name);need(not relative.is_absolute() and '..' not in relative.parts,'complete relative source')
 add('native/package/'+name,NATIVE/'package'/relative,wanted)
outer=json.loads(add('native/report.json',NATIVE/'report.json',dict(bytes=3602,sha256='23fd6007e3d44e32a4f45ce48efe0a6e7722c3d8acc316e72e8bed8cb50e131f')))
sample=json.loads(add('native/sampled/report.json',NATIVE/'sampled/report.json',dict(bytes=10443,sha256='7332c9c6ad22dfdd83131a65c3ea7939f5a73bbe0daa54c4d6b306c4051ac5e0')))
add('native/sampled/native/report.json',NATIVE/'sampled/native/report.json',dict(bytes=1313702,sha256='46a31e54daea8560dff506c3395340aa8afaba43577e28cdc2e98818fbe8f1ae'))
add('native/sampled/control/resource-report.json',NATIVE/'sampled/control/resource-report.json',sample['resource_report'])
for folder in ('source-check','process','sampled/control'):
 for name in ('terminal.json','runner.stdout','runner.stderr'):add('native/'+folder+'/'+name,NATIVE/folder/name)
for name in ('report.json','source-admission.json','exact-request.json','process/terminal.json','process/runner.stdout','process/runner.stderr','package/compare.py','package/basis-compare.py','package/inverse.json'):
 add('pure/'+name,PURE/name)
add('pure/observed/report.json',PURE/'observed/report.json',dict(bytes=292303,sha256='182144dfcedbb2f8371e710e45cc228f049ec16f777f03a921411704c7e514a6'))
for name in ('preparation.json','controller-inverse.json','controller-template.py','controller.py'):add('native-preparation/'+name,NPREP/name)
for name in ('preparation.json','new-comparer-inverse.json','controller-inverse.json','controller-template.py','controller.py'):add('pure-preparation/'+name,PPREP/name)
for name in ('binding-inverses.json','pure-factory-v1/factory.py','pure-factory-v1/source-lock.json'):add('bound/'+name,BOUND/name)
need(sum(len(raw) for path,raw,mode in captured.values())<16777216,'bounded original archive')
for name,(path,raw,mode) in captured.items():need(read(path)==(raw,mode),'all original bytes and modes unchanged')
capsule=encoded(dict(schema='heptatorch.common3692.mse192.complete-original-capsule.v1',files=records,raw_wire_files_included=False,native_executed=False,Torch_executed=False))
compressed=gzip.compress(capsule,compresslevel=9,mtime=0)
need(gzip.decompress(compressed)==capsule,'lossless original archive')
target=OUT/'complete-original-reports.json.gz'
with target.open('xb') as f:f.write(compressed)
target.chmod(0o644);need(target.read_bytes()==compressed,'complete archive readback')
report=dict(status='PASS_COMPLETE_ORIGINAL_MSE192_REPORT_ARCHIVE_ONLY',files=len(records),original_report_bytes=sum(len(raw) for path,raw,mode in captured.values()),raw=pin(capsule),gzip=pin(compressed),all_original_inputs_unchanged=True,native_executed=False,Torch_executed=False,raw_wire_files_included=False)
with (OUT/'report.json').open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report,sort_keys=True,allow_nan=False))
