import hashlib,sys
from pathlib import Path
p=Path("/dev/shm/heptatorch-ng6-singlediv3400-r155-v1/out-v1/aggregate.hepta.gz.b64");raw=p.read_bytes()
assert len(raw)==2395973 and hashlib.sha256(raw).hexdigest()=="44f7cf7081fd4627a3d438423c9218bb32618bf5097a29a8ef375fefb07984aa"
o=int(sys.argv[1]);n=int(sys.argv[2]);assert 0<=o<len(raw) and 0<n<=196608
sys.stdout.write(raw[o:o+n].decode("ascii"))
