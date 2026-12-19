import base64,gzip,hashlib,json,os,sys,zlib
from pathlib import Path,PurePosixPath
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw=sys.stdin.buffer.read(1048577)
assert len(raw)==145061 and hashlib.sha256(raw).hexdigest()=='37312bcff58c024c621916458eb3bc4a2851c46c7a4cd0fb7796562cb13647d9'
j=json.loads(raw);gz=base64.b64decode(j['base64'],validate=True)
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(gz)==j['gzip']
z=zlib.decompressobj(31);body=z.decompress(gz)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(body)==j['raw']
d=json.loads(body);assert d['schema']=='heptatorch.saved3840.immutable-stdin-production.v1'
root=Path(d['root']);assert root.is_absolute()and str(root)=='/tmp/HeptaTorch-f32-saved-binary-retains3840-H-v1'
os.umask(0o022);root.mkdir(exist_ok=False);package=root/'package';package.mkdir()
names=set()
for row in d['files']:
 n=PurePosixPath(row['path']);assert not n.is_absolute()and '..'not in n.parts and n.as_posix()==row['path']and row['path']not in names and row['mode']==420
 names.add(row['path']);b=base64.b64decode(row['base64'],validate=True);assert pin(b)=={k:row[k]for k in('bytes','sha256')}
 p=package/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(row['mode']);assert p.read_bytes()==b
assert len(names)==30
with (root/'transport.json').open('x')as f:json.dump(dict(stdin=pin(raw),payload=pin(body),gzip=pin(gz),files=len(names),argv=d['argv'],source_package_lock=pin((package/'package-lock.json').read_bytes())),f,sort_keys=True,indent=2);f.write('\n')
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(package/'guard.py'),*d['argv']])
