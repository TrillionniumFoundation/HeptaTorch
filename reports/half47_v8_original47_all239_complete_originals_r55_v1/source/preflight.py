#!/usr/bin/env python3
import sys
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
 if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp') or event.startswith(('os.exec','os.spawn')):
  AUDIT['process_attempts']+=1;raise RuntimeError('source gate creates no process')
 if event=='import' and args and (str(args[0])=='torch' or str(args[0]).startswith('torch.')):
  AUDIT['Torch_import_attempts']+=1;raise RuntimeError('source gate imports no Torch')
sys.addaudithook(audit)
import hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'true isolated source gate')
raw=(HERE/'common.py').read_bytes();need(pin(raw)==dict(bytes=4977,sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471',blob='4506d128fa6c1b01478c062271e738a2ee3fe442'),'whole original common')
spec=importlib.util.spec_from_file_location('half47_archive_publisher_original_common',HERE/'common.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
inputs=C.source_manifest(HERE,sys.argv[1]);record=json.loads(C.read(HERE/'complete-publisher-inverse.json'))
old=C.read(HERE/'basis-publish.py');new=C.read(HERE/'publish.py')
need(pin(old)==record['basis'] and pin(new)==record['derived'],'full publisher before/after pins')
value=old.decode()
for e in record['changes']:
 need(value.count(e['before'])==e['count'],'exact publisher forward');value=value.replace(e['before'],e['after'])
need(value.encode()==new,'every successor publisher byte')
for e in reversed(record['changes']):
 need(value.count(e['after'])==e['count'],'exact publisher inverse');value=value.replace(e['after'],e['before'])
need(value.encode()==old,'every original publisher byte')
need(pin(C.read(HERE/'original-gh-process.py'))==dict(bytes=9872,sha256='526436c84839698210ea0742a3614a533f89cd4e38b9d3fa7d39eb1faf6d9789',blob='5fa10bc59194115ca061e28276ec1e6fa6fd393a'),'full original environment-preserving GH supervisor')
for path in HERE.glob('*.py'):compile(C.read(path),str(path),'exec',dont_inherit=True)
C.unchanged(inputs);need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0),'no network/native/Torch source gate')
result=dict(status='PASS_COMPLETE1559_PUBLISHER_SOURCE_AND_WHOLE_INVERSE',files=len(inputs),source_manifest=pin(C.read(HERE/'source-manifest.json')),whole_inverse=True,network_executed=False,native_or_Torch_executed=False,main_ref_changed=False,audit=AUDIT)
C.save(Path(sys.argv[2]),result);print(json.dumps(result),flush=True)
