#!/usr/bin/env python3
"""Retain the whole original31 suite and derive an explicitly admitted successor."""
import ast,hashlib,json,shutil,stat
from pathlib import Path

ROOT=Path('/run/heptatorch-optimizer-storage-growth3845-v1')
OLD=Path('/run/heptatorch-optimizer-cumprod3844-controls-v1/source-package')
OLD_CONTROL=OLD.parent/'control-package'
OUT=ROOT/'original-controls-v1'
SOURCE=dict(bytes=12613081,sha256='096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6')
NATIVE=dict(bytes=13402112,sha256='033efae27a773e81c8e939431571ad4e92be5ac0e37767a89297a016ff463d67')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(obj):return(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw)
 path.chmod(0o644)
def derive(raw,edits):
 text=raw.decode()
 for item in edits:
  assert text.count(item['before'])==item['occurrences'],item['before']
  text=text.replace(item['before'],item['after'])
 restored=text
 for item in reversed(edits):
  assert restored.count(item['after'])==item['occurrences'],item['after']
  restored=restored.replace(item['after'],item['before'])
 assert restored.encode()==raw
 return text.encode()
def edit(before,after,occurrences=1):return dict(before=before,after=after,occurrences=occurrences)

ADDITION='''def successor_original_check():
    original=load(HERE/"basis3844-original/support.py","complete_original3844_support")
    original_gate=original.source_check()
    records=json.loads((HERE/"successor-whole-inverse.json").read_bytes())
    need(set(records)=={"support.py","run_join_controls.py","source_check.py","README.md"},"exact successor file set")
    for name,row in records.items():
        before=(HERE/"basis3844-original"/name).read_bytes();after=(HERE/name).read_bytes()
        need(pin(before)==row["original"] and pin(after)==row["current"],"whole original/current source pins")
        forward=before.decode();reverse=after.decode()
        for e in row["edits"]:
            need(forward.count(e["before"])==e["occurrences"],"whole successor forward occurrence")
            forward=forward.replace(e["before"],e["after"])
        for e in reversed(row["edits"]):
            need(reverse.count(e["after"])==e["occurrences"],"whole successor inverse occurrence")
            reverse=reverse.replace(e["after"],e["before"])
        need(forward.encode()==after and reverse.encode()==before,"both complete source directions")
    return dict(original_gate=original_gate,whole_file_inverses=sorted(records),
        original_resource_address_limit_bytes=24<<20,original_session_timeout_seconds=120,
        original_mathematical_and_transaction_functions_unchanged=True)
'''

def main():
 OUT.mkdir(parents=True,exist_ok=False);package=OUT/'source-package';package.mkdir()
 original_index=(OLD/'source-index.json').read_bytes()
 assert pin(original_index)==dict(bytes=4640,sha256='aa0196d0f83ff9f7bfcade4ae59005dbd669c2473cbb1ccedc95cd71b03495b1')
 original=json.loads(original_index)['files'];assert len(original)==30
 assert {p.relative_to(OLD).as_posix()for p in OLD.rglob('*')if p.is_file()}==set(original)|{'source-index.json'}
 allold={}
 for name in sorted(set(original)|{'source-index.json'}):
  p=OLD/name;s=p.lstat();raw=p.read_bytes()
  assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644
  if name in original:assert pin(raw)==original[name]
  allold[name]=raw;save(package/'basis3844-original'/name,raw)
 changes={}
 changes['support.py']=[
  edit('Complete immutable source/function and actual3844 admission bindings.','Complete immutable source/function and actual3845 admission bindings.'),
  edit('dict(bytes=12608599,sha256="7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb")','dict(bytes=12613081,sha256="096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6")'),
  edit('dict(bytes=13398016,sha256="918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f")','dict(bytes=13402112,sha256="033efae27a773e81c8e939431571ad4e92be5ac0e37767a89297a016ff463d67")'),
  edit('def source_check():\n',ADDITION+'def source_check():\n    successor=successor_original_check()\n'),
  edit('source_index=pin(raw),files=len(index["files"]),native_executed=False,Torch_executed=False)','source_index=pin(raw),files=len(index["files"]),successor=successor,native_executed=False,Torch_executed=False)'),
  edit('whole actual standalone3844 admission','whole actual standalone3845 admission'),
  edit('heptatorch.cumprod3844.complete-read-only-physical-admission.v1','heptatorch.storagegrowth3845.complete-read-only-physical-admission.v1'),
  edit('same whole3844 source and image','same whole3845 source and image'),
  edit('admission["external_call_sites"]==30931','admission["external_call_sites"]==30961'),
 ]
 changes['run_join_controls.py']=[
  edit('separately admitted3844 image','separately admitted3845 image'),
  edit('PASS_ORIGINAL3386_PUBLIC156_JOIN_REFERENCE_MATRIX_ON_CURRENT3844','PASS_ORIGINAL3386_PUBLIC156_JOIN_REFERENCE_MATRIX_ON_CURRENT3845'),
 ]
 changes['source_check.py']=[edit('heptatorch.cumprod3844.original-controls.source-gate.v1','heptatorch.storagegrowth3845.original-controls.source-gate.v1')]
 newreadme=allold['README.md'].decode().replace('runtime 3844','runtime 3845')
 newreadme+='\n## Storage-growth successor\n\nThe complete original 31-source package is preserved in `basis3844-original`. The successor changes only explicit current source/image/admission bindings and report labels. Four complete file inverses are executed before every consumer. All original resource, lifetime, transaction, integer and reference-observation functions remain unchanged. The original 24 MiB address-space limit, 120-second Session timeout, 1,200-second control/matrix phase and 7,200-second integer phase remain unchanged. No result from the failed original release or timed-out original matrix is transferred to this version.\n'
 changes['README.md']=[edit(allold['README.md'].decode(),newreadme)]
 inverses={}
 for name,raw in sorted(allold.items()):
  if name=='source-index.json':continue
  current=derive(raw,changes[name])if name in changes else raw
  save(package/name,current)
  if name in changes:inverses[name]=dict(original=pin(raw),current=pin(current),edits=changes[name],whole_file_inverse=True)
 save(package/'successor-whole-inverse.json',enc(inverses))
 index=enc(dict(files={p.relative_to(package).as_posix():pin(p.read_bytes())for p in sorted(package.rglob('*'))if p.is_file()}))
 save(package/'source-index.json',index)
 control=OUT/'control-package';control.mkdir()
 oldguard=(OLD_CONTROL/'guard.py').read_bytes();save(control/'basis-guard.py',oldguard)
 guardedits=[
  edit('dict(bytes=4640,sha256="aa0196d0f83ff9f7bfcade4ae59005dbd669c2473cbb1ccedc95cd71b03495b1")','dict(bytes=%d,sha256="%s")'%(len(index),pin(index)['sha256'])),
  edit('entire frozen31 source package','entire frozen63 source package'),
  edit('complete actual3844 admission before child','complete actual3845 admission before child'),
  edit('PASS_ORIGINAL3386_PUBLIC156_JOIN_REFERENCE_MATRIX_ON_CURRENT3844','PASS_ORIGINAL3386_PUBLIC156_JOIN_REFERENCE_MATRIX_ON_CURRENT3845'),
  edit('PASS_CURRENT3844_ORIGINAL_CONTROL_PHASE','PASS_CURRENT3845_ORIGINAL_CONTROL_PHASE'),
 ]
 currentguard=derive(oldguard,guardedits);save(control/'guard.py',currentguard)
 save(control/'guard-whole-inverse.json',enc(dict(original=pin(oldguard),current=pin(currentguard),edits=guardedits,whole_file_inverse=True)))
 supervisor=ROOT/'runtime-package/basis-process.py'
 if not supervisor.exists():supervisor=ROOT/'admission-package-v1/runtime/basis-process.py'
 raw=supervisor.read_bytes();assert pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523');save(control/'basis-process.py',raw)
 packagefiles=[p for p in package.rglob('*')if p.is_file()];assert len(packagefiles)==63
 for p in package.rglob('*.py'):ast.parse(p.read_bytes(),str(p))
 for p in control.rglob('*.py'):ast.parse(p.read_bytes(),str(p))
 report=dict(status='PREPARED_ORIGINAL63_SOURCE_AND_GUARD_WHOLE_INVERSES_ONLY',source=SOURCE,native=NATIVE,
  source_index=pin(index),source_files=63,control_files=4,source_inverses=4,guard_inverses=5,
  original_source_files=31,original_resource_address_limit_bytes=24<<20,original_session_timeout_seconds=120,
  original_control_timeout_seconds=1200,original_integer_timeout_seconds=7200,
  source_gate_pending=True,full_actual_admission_pending=True,native_executed=False,Torch_executed=False)
 save(OUT/'preparation.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
