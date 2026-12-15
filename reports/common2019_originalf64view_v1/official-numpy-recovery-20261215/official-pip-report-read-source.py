import hashlib,sys
from pathlib import Path
p=Path("/data/heptatorch-1b03-f64-reference-official-numpy-target-v3/official-numpy-install.json")
raw=p.read_bytes()
assert len(raw)==56699 and hashlib.sha256(raw).hexdigest()=="32b74c2a7c93f254cff9d252eaefbcfc96466b63691f6b08a843101efe39e742"
sys.stdout.buffer.write(raw)
