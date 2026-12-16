"""Recover the exact complete original qualification report using Python stdlib."""
import base64,gzip,hashlib
from pathlib import Path
source=Path(__file__).with_name('qualification.json.gz.b64')
encoded=source.read_bytes()
assert len(encoded)==500668 and hashlib.sha256(encoded).hexdigest()=='8f0ae346bdc0bb735b3b678af98716b1ae532208344e713e17b18c46b4356034'
packed=base64.b64decode(encoded,validate=True)
assert len(packed)==375499 and hashlib.sha256(packed).hexdigest()=='60707d6789617f24a7e5c32d50ebd531fb28be3b9a1e9fd86f06dbd7919d3e2f'
raw=gzip.decompress(packed)
assert len(raw)==2055371 and hashlib.sha256(raw).hexdigest()=='dd17908e8fdc84e0f6a1aac7a1938062a0dfdcd231d16f8b7ad637470e50d6d3'
with source.with_name('qualification.decoded.json').open('xb') as stream:stream.write(raw)
print('Recovered all 2055371 original bytes with exact SHA256.')
