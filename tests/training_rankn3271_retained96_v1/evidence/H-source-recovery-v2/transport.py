import base64,gzip,hashlib,sys
from pathlib import Path
encoded=sys.stdin.read();compressed=base64.b64decode(encoded,validate=True)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(compressed)=={'bytes': 71542, 'sha256': 'f114f7a86835cb0f086a0de3b0646f02ef8a91ca09cbab1092e47baf091280b4'}
raw=gzip.decompress(compressed);assert pin(raw)=={'bytes': 311393, 'sha256': '8651acefcb43de4a7be687bbe18fcb84b8a30458f38130ec1f149210a928dc9c'}
path=Path('/tmp/HeptaTorch-retained96-rankn3271-source-request-v2.py')
compile(raw,str(path),'exec',dont_inherit=True,optimize=0)
with path.open('xb') as stream:stream.write(raw)
assert path.read_bytes()==raw
scope=dict(__name__='__main__',__file__=str(path))
exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),scope)
