import hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-adam16-option-carrier-source-H-v2')
TRANSPORT=Path('/tmp/HeptaTorch-adam16-carrier-v2-transport.json')
EXPECTED={"bytes":586877,"sha256":"f95840217bf3d480d590ba108290ff4cee4b971788f1b69e1808a94ef6976cbe"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source materialization')
raw=TRANSPORT.read_bytes();need(pin(raw)==EXPECTED,'entire frozen transport');data=json.loads(raw)
need(data['schema']=='heptatorch.adam16.carrier-source-transport.v2' and len(data['files'])==18,'complete carrier source package')
need(not ROOT.exists(),'fresh carrier gate output');ROOT.mkdir();package=ROOT/'source';package.mkdir()
for row in data['files']:
 name=row['path'];need(Path(name).name==name,'flat normalized source');content=row['content'].encode();need(pin(content)=={k:row[k] for k in ('bytes','sha256')},'whole source row')
 target=package/name
 with target.open('xb') as stream:stream.write(content)
 target.chmod(0o644);need(target.read_bytes()==content and target.stat().st_nlink==1,'whole source materialization')
need(TRANSPORT.read_bytes()==raw,'whole transport unchanged')
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(package/'verify_carrier.py'),'--output',str(ROOT/'report.json')])
