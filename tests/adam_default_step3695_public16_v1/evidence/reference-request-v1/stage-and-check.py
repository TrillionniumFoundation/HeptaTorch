import hashlib,json,os,stat,sys
from pathlib import Path,PurePosixPath
ROOT=Path("/tmp/HeptaTorch-adam-default-step3695-public16-H-v1")
TRANSPORT=Path('/tmp/HeptaTorch-adam-default-step3695-reference-transport-v1.json')
EXPECTED={"bytes":140548,"sha256":"5418a16c4b50efb18ae70a7aa509c23d514fb0e77a02902af4f4332b2d6ffe21"}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),'ordinary complete source')
 raw=path.read_bytes();after=path.lstat();need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'complete stable source');return raw
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only staging')
data=read(TRANSPORT);need(pin(data)==EXPECTED,'whole frozen reference transport')
payload=json.loads(data);need(payload['schema']=='heptatorch.adam16.reference-transport.v1' and len(payload['files'])==16 and len({r['path'] for r in payload['files']})==16,'all16 independent reference source files')
need(not ROOT.exists(),'fresh Adam16 reference root');ROOT.mkdir(mode=0o700);source=ROOT/'reference-source';source.mkdir()
for row in payload['files']:
 n=PurePosixPath(row['path']);need(len(n.parts)==1 and n.name==row['path'] and not n.is_absolute(),'flat ordinary source')
 raw=row['content'].encode();need(pin(raw)=={k:row[k] for k in ('bytes','sha256')},'whole declared source input')
 target=source/row['path']
 with target.open('xb') as stream:stream.write(raw)
 target.chmod(0o644);need(read(target)==raw,'whole written source')
need(read(TRANSPORT)==data,'whole immutable source transport unchanged')
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(source/'check_source.py'),'--output',str(ROOT/'reference-source-admission.json')])
