import base64,gzip,hashlib,sys
from pathlib import Path
encoded=sys.stdin.read();compressed=base64.b64decode(encoded,validate=True)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(compressed)=={'bytes': 573696, 'sha256': 'b8503556c46cc237023b9dd7dbeb90c625d07dea07e075356f863ed80df44bc6'}
raw=gzip.decompress(compressed);assert pin(raw)=={'bytes': 573633, 'sha256': '4b73a5e5bc134a7682a258dee1fa1711957258fec0f8e895097d756a380db06b'}
path=Path('/tmp/HeptaTorch-retained96-f32-joint3395-source-request-v1.py')
compile(raw,str(path),'exec',dont_inherit=True,optimize=0)
with path.open('xb') as stream:stream.write(raw)
assert path.read_bytes()==raw
scope=dict(__name__='__main__',__file__=str(path))
exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),scope)
