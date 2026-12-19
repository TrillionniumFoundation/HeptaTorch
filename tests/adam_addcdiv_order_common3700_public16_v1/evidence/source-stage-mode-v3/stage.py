import hashlib,json,os,stat,sys,zlib
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-adam-addcdiv-order-common3700-public16-H-v3')
TRANSPORT=Path('/tmp/HeptaTorch-adam-addcdiv-order-common3700-public16-source-v2.json.gz')
GZIP={'bytes':575563,'sha256':'6d0ed87c56406c38b2b6bcfe6543d112bef8f9aa7ffbd7ecbc6012eb6a9fd64a'}
RAW={'bytes':2043454,'sha256':'717c2efbe3b79fc4b315c61dff0eb690fd1f1397b754429d403512af2c9d87cd'}
MANIFEST={'bytes':19054,'sha256':'8322e1f5b08a3c1526ca9e2bc827891346f4ee3ae0477113372835c4b030beb5'}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary whole source')
 raw=path.read_bytes();z=path.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole source')
 return raw
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source stage')
os.umask(0o022)
packed=read(TRANSPORT);need(pin(packed)==GZIP,'complete frozen compressed123 source transport')
d=zlib.decompressobj(16+zlib.MAX_WBITS);raw=d.decompress(packed,RAW['bytes']+1)+d.flush()
need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==RAW,'one complete original gzip member CRC EOF and SHA')
data=json.loads(raw);need(data['schema']=='heptatorch.adam-order-common3700.original16-source-transport.v2' and len(data['files'])==123,'all123 whole sources')
need(not ROOT.exists(),'fresh immutable successor source output');ROOT.mkdir();package=ROOT/'source';package.mkdir();seen=set()
for row in data['files']:
 name=row['path'];path=Path(name)
 need(not path.is_absolute() and '..' not in path.parts and path.as_posix()==name and name not in seen and row['mode']==0o644,'unique canonical whole source member')
 seen.add(name);body=row['content'].encode();need(pin(body)=={k:row[k] for k in ('bytes','sha256')},'complete source transport row')
 target=package/path;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open('xb') as f:f.write(body)
 target.chmod(0o644);need(read(target)==body and stat.S_IMODE(target.stat().st_mode)==0o644,'every materialized complete source byte and mode')
index=read(package/'source-manifest.json');need(pin(index)==MANIFEST,'entire immutable123 index')
manifest=json.loads(index)
need(set(manifest['files'])|{'source-manifest.json'}==seen and {p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}==seen,'closed whole123 source tree')
for name,wanted in manifest['files'].items():need(pin(read(package/name))==wanted,'every manifested complete source input')
need(read(TRANSPORT)==packed,'whole immutable source transport unchanged')
output=ROOT/'source-preflight-v3/report.json'
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(package/'check_source.py'),'--output',str(output)])
