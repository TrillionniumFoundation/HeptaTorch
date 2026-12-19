import hashlib,json,os,sys
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-adam-default-step3695-public16-H-v2')
TRANSPORT=Path('/tmp/HeptaTorch-adam3695-reference-transport-v2.json')
EXPECTED={"bytes":214418,"sha256":"60db855ce32f0c73a4ad6d9a5a8f482934e082ded3a17bb60ee7225b802538a8"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated reference source materialization')
raw=TRANSPORT.read_bytes();need(pin(raw)==EXPECTED,'entire frozen source transport');data=json.loads(raw)
need(data['schema']=='heptatorch.adam3695.reference-source-transport.v2' and len(data['files'])==20,'all20 complete source files')
need(not ROOT.exists(),'fresh reference source output');ROOT.mkdir();package=ROOT/'reference-source';package.mkdir()
for row in data['files']:
 name=row['path'];need(Path(name).name==name,'flat source member');content=row['content'].encode();need(pin(content)=={k:row[k] for k in ('bytes','sha256')},'whole complete source row')
 target=package/name
 with target.open('xb') as stream:stream.write(content)
 target.chmod(0o644);need(target.read_bytes()==content and target.stat().st_nlink==1,'full source materialization')
need(TRANSPORT.read_bytes()==raw,'whole source transport unchanged')
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(package/'check_source.py'),'--output',str(ROOT/'reference-source-admission.json')])
