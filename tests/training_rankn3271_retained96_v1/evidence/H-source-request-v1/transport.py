import base64,gzip,hashlib,sys
from pathlib import Path
encoded=sys.stdin.read();compressed=base64.b64decode(encoded,validate=True)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(compressed)=={'bytes': 71538, 'sha256': '1d2a972dcec52f597092a24a03026d5b8898dfec47b9f44be3036a04f051a3f2'}
raw=gzip.decompress(compressed);assert pin(raw)=={'bytes': 311393, 'sha256': '0396bc8f31f0a97e66d2a1f56348bb585154401b7eda0e4037831cf91cdb93b8'}
path=Path('/tmp/HeptaTorch-retained96-rankn3271-source-request-v1.py')
compile(raw,str(path),'exec',dont_inherit=True,optimize=0)
with path.open('xb') as stream:stream.write(raw)
assert path.read_bytes()==raw
scope=dict(__name__='__main__',__file__=str(path))
exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),scope)
