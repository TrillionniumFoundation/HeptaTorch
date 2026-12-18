import base64,gzip,hashlib,sys
from pathlib import Path
encoded=sys.stdin.read();compressed=base64.b64decode(encoded,validate=True)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(compressed)=={'bytes': 102968, 'sha256': 'b86712b3617c3e206aca15b9770f50a47f84c46fda8d2520326a2ccc5a1d2f14'}
raw=gzip.decompress(compressed);assert pin(raw)=={'bytes': 469851, 'sha256': '1736a828d084f574eae482560bedfe4be29897acfe9c6de2b08450276eae076d'}
path=Path('/tmp/HeptaTorch-retained96-joint3368-source-request-v1.py')
compile(raw,str(path),'exec',dont_inherit=True,optimize=0)
with path.open('xb') as stream:stream.write(raw)
assert path.read_bytes()==raw
scope=dict(__name__='__main__',__file__=str(path))
exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),scope)
