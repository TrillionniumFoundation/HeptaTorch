import ast,gzip,hashlib,json,os,stat,sys
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink() and stat.S_IMODE(a.st_mode)==0o600,'complete create-only transport0600')
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete source transport');return b
def write(p,b):
    with p.open('xb') as f:f.write(b)
    p.chmod(0o644);need(p.read_bytes()==b,'whole create-only staging output')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated flags')
p=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/pure-source-preparation-payload-v1.json.gz');b=read(p);need(pin(b)=={'bytes': 204885, 'sha256': 'dff798d449c46f6ae3075624e7bbe06805cfda5f0d0ae6acb94cff8e3dc23ea6'},'whole source preparation transport');raw=gzip.decompress(b);need(pin(raw)=={'bytes': 1136697, 'sha256': '3ce6a6d877a95ab94a86d1befa9cc511c536e25a5d29727bb3f5856909d31acf'},'whole source preparation payload')
v=json.loads(raw);old=v['basis_preparer'].encode();new=v['preparer'].encode();r=v['preparer_inverse'];need(pin(old)==r['original'] and pin(new)==r['derived'] and r['whole_original_inverse'] is True,'complete original preparer identity')
t=old.decode()
for e in r['edits']:
    need(t.count(e['before'])==e['count'],'whole original preparer forward occurrence');t=t.replace(e['before'],e['after'])
need(t.encode()==new,'whole current preparer')
for e in reversed(r['edits']):
    need(t.count(e['after'])==e['count'],'whole original preparer reverse occurrence');t=t.replace(e['after'],e['before'])
need(t.encode()==old,'every original preparer byte recovered');ast.parse(new)
root=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/pure-source-stage-v1');need(not root.exists(),'new source-only stage');root.mkdir()
write(root/'prepare.py',new);write(root/'basis-prepare.py',old);write(root/'preparer-inverse.json',(json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
data=(json.dumps(v['input'],sort_keys=True,indent=2,allow_nan=False)+'\n').encode();write(root/'input.json',data)
need(read(p)==b,'complete transport unchanged');fd=os.open(root/'input.json',os.O_RDONLY);os.dup2(fd,0);os.close(fd)
os.execv('/usr/bin/python3.12',['/usr/bin/python3.12','-I','-S','-B',str(root/'prepare.py')])
