import hashlib,json,os,pathlib,sys,urllib.request
p=json.load(sys.stdin)
for old in ('/tmp/HeptaTorch-fma3395-public-protocol192-source-v1','/tmp/HeptaTorch-fma3395-public-protocol192-source-admission-v1'):
 assert not pathlib.Path(old).exists() and not pathlib.Path(old).is_symlink()
root=pathlib.Path(p['source_root']);assert root.is_absolute() and not root.exists();root.mkdir()
repo=root/'repository';repo.mkdir()
for row in p['files']:
 rel=pathlib.PurePosixPath(row['path']);assert not rel.is_absolute() and '..' not in rel.parts
 url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/'+p['ref']+'/'+row['path']
 with urllib.request.urlopen(url,timeout=45) as response: raw=response.read(row['bytes']+1)
 assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
 if rel.suffix=='.py':compile(raw,str(rel),'exec')
 target=repo/rel;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open('xb') as stream:stream.write(raw)
 target.chmod(row['mode']);assert target.read_bytes()==raw and target.stat().st_mode&0o777==row['mode']
with (root/'bootstrap-input.json').open('x') as stream:stream.write(json.dumps(p,sort_keys=True,indent=2)+chr(10))
script=repo/p['package']/'wrapper.py'
argv=[p['python'],'-I','-S','-B',str(script),'--phase','source','--repository',p['repository'],'--source-lock-sha256',p['source_lock_sha256'],'--output',p['output']]
os.execv(p['python'],argv)
