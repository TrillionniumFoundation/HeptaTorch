import hashlib,json,sys
from pathlib import Path
encoded=sys.stdin.read();compressed=encoded.encode("utf-8")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(compressed)=={'bytes': 917458, 'sha256': '8733ce08783dd2081b92926e9add0a0a378f2aea742caa947aab744db5d9a3fc'}
raw=json.loads(compressed).encode("utf-8");assert pin(raw)=={'bytes': 806357, 'sha256': '232c16996b5f126a1c8113461255979551bc9a7470759290bf8eddb279eb585f'}
path=Path('/tmp/HeptaTorch-retained96-f32-tanh-vjp-fma-source-request-v1.py')
compile(raw,str(path),'exec',dont_inherit=True,optimize=0)
with path.open('xb') as stream:stream.write(raw)
assert path.read_bytes()==raw
scope=dict(__name__='__main__',__file__=str(path))
exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),scope)
