import hashlib,os,pathlib,sys,urllib.request
url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/f3aeabc4110d4e0ca2d734669350ea407f9203fb/tools/ci/public_protocol192_custody_v1/custody.py'
with urllib.request.urlopen(url,timeout=45) as stream:raw=stream.read(11189)
assert len(raw)==11188 and hashlib.sha256(raw).hexdigest()=='b1c24bc2b1aab746191dbe685f9966c128e6a12ee843287b14db73bc13db91c8'
path=pathlib.Path('/tmp/HeptaTorch-public192-complete-custody-source-v1.py')
with path.open('xb') as stream:stream.write(raw)
path.chmod(0o644);assert path.read_bytes()==raw
compile(raw,str(path),'exec')
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(path),'--pack','/tmp/HeptaTorch-public192-complete-readback-v1'])
