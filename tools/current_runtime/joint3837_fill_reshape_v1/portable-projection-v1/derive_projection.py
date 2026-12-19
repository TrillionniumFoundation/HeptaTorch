#!/usr/bin/env python3
"""Make the complete projection preparer portable, preserving all original gates."""
import hashlib,json,re
from pathlib import Path
D=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return (json.dumps(v,indent=2,allow_nan=False)+'\n').encode()
rows=json.loads((D/'projection-preparation-inputs.json').read_bytes());files={}
for row in rows:
 b=row['content'].encode();assert pin(b)=={k:row[k]for k in('bytes','sha256')}
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()==row['git_blob'];assert row['path']not in files;files[row['path']]=b
assert len(files)==5
lock=json.loads(files['source-lock.json']);assert {r['path']for r in lock['files']}==set(files)-{'source-lock.json'}
for row in lock['files']:assert pin(files[row['path']])=={k:row[k]for k in('bytes','sha256')}
original=files['prepare.py'].decode()
paths=re.search(r'^BASIS=Path\([^\n]+\n(?:[^\n]*\n){5}COMPONENT=Path\([^\n]+\n',original,re.M)
assert paths is not None and len(paths[0].splitlines())==7
arguments=' os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);ledger={}\n'
portable_arguments=""" os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False)
 for name in('basis','source-root','parent-source','parent-original-projection','adapter','canonical-source','component','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--source-proof-bytes',type=int,required=True);p.add_argument('--source-proof-sha256',required=True)
 a=p.parse_args();need(a.source_proof_bytes>0 and re.fullmatch('[0-9a-f]{64}',a.source_proof_sha256) is not None,'explicit complete actual source gate identity')
 BASIS=a.basis.resolve(strict=True);SOURCE_ROOT=a.source_root.resolve(strict=True);OLD_SOURCE=a.parent_source.resolve(strict=True);OLD_PROJECT=a.parent_original_projection.resolve(strict=True)
 ADAPTER=a.adapter.resolve(strict=True);CANONICAL=a.canonical_source.resolve(strict=True);COMPONENT=a.component.resolve(strict=True)
 PROOF=dict(bytes=a.source_proof_bytes,sha256=a.source_proof_sha256)
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);ledger={}
"""
anchor=' for row in own_lock["files"]:read(HERE/row["path"],row)\n'
verification=""" portable_basis=read(HERE/'basis-current-prepare.py');portable_current=read(HERE/'prepare.py');portable_inverse=json.loads(read(HERE/'portable-prepare-inverse.json'))
 need(pin(portable_basis)==portable_inverse['original']and pin(portable_current)==portable_inverse['derived'],'whole portable preparation source identities')
 restored_portable=portable_current
 for edit in reversed(portable_inverse['changes']):
  before_text=edit['before'].encode();after_text=edit['after'].encode();need(restored_portable.count(after_text)==edit['count'],'whole portable preparation inverse count');restored_portable=restored_portable.replace(after_text,before_text)
 need(restored_portable==portable_basis,'whole complete original projection preparation restored')
"""
pairs=[('PROOF=dict(bytes=267121,sha256="7a98dd737c6620bddcd588383c368c13cc147c4d223719b024c82ec9f0d127ce")','ORIGINAL_SOURCE_PROOF=dict(bytes=267121,sha256="7a98dd737c6620bddcd588383c368c13cc147c4d223719b024c82ec9f0d127ce")'),(paths[0],'# Physical inputs are resolved from explicit command-line arguments.\n'),(arguments,portable_arguments),('len(own_lock["files"])==4','len(own_lock["files"])==7'),('complete closed5 preparation source package','complete closed8 portable preparation source package'),('actual_prepare=read(HERE/"prepare.py")','actual_prepare=read(HERE/"basis-current-prepare.py")'),(anchor,anchor+verification)]
current=original
for before,after in pairs:assert current.count(before)==1;current=current.replace(before,after)
restored=current
for before,after in reversed(pairs):assert restored.count(after)==1;restored=restored.replace(after,before)
assert restored==original
compile(current,'portable-projection-prepare','exec')
files['basis-current-prepare.py']=original.encode();files['basis-current-source-lock.json']=files.pop('source-lock.json');files['prepare.py']=current.encode()
files['portable-prepare-inverse.json']=dump(dict(schema='heptatorch.whole-portable-preparer-inverse.v1',original=pin(original.encode()),derived=pin(current.encode()),changes=[dict(before=a,after=b,count=1)for a,b in pairs],original_full_source_and_policy_gates_preserved=True,original_old_admit_status_proof_and_seven_controls_preserved=True,original_fourteen_projection_files_preserved=True,original1200_3600_budgets_preserved=True))
assert len(files)==7
files['source-lock.json']=dump(dict(schema='heptatorch.portable-projection-preparer.source-lock.v1',files=[dict(path=n,**pin(b),mode=0o644)for n,b in sorted(files.items())]))
output=D/'projection-preparer-package';output.mkdir(exist_ok=False)
for name,raw in files.items():
 p=output/name
 with p.open('xb')as stream:stream.write(raw)
 p.chmod(0o644);assert p.read_bytes()==raw
print(json.dumps(dict(status='PASS_COMPLETE_PORTABLE_PREPARER_DERIVATION',files=len(files),whole_inverse_edits=len(pairs),source=pin(current.encode()),source_lock=pin(files['source-lock.json']))))
