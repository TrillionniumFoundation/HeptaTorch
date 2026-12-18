import base64,gzip,hashlib,sys
from pathlib import Path
root=Path(__file__).resolve().parent
b=(root/'aggregate.hepta.gz.b64').read_bytes()
assert len(b)==2391853 and hashlib.sha256(b).hexdigest()=='8a694a4c6611dd0a528cd91184a178bf017d9008da4073a273e2c18adccc0c3e'
z=base64.b64decode(b,validate=False)
assert len(z)==1793889 and hashlib.sha256(z).hexdigest()=='f566eb55d38dfe97f5aca8c7ba062341bd19bd602036d66c8e66b60d718950a6'
r=gzip.decompress(z)
assert len(r)==11133259 and hashlib.sha256(r).hexdigest()=='4dd9f91236c10f7fc6418cc479f9ac0bf5a1aa02a02e9efad74e853892d8f8dc'
out=Path(sys.argv[1]);assert not out.exists();out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(r)
print(str(out))
