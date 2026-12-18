#!/usr/bin/env python3
"""Recover the complete fixed HIA parent source; no compiler or native execution."""
import base64,hashlib,pathlib,zlib
r=pathlib.Path("/dev/shm/heptatorch-ng6-singlemul3400-r157-v1/basis")
encoded=(r/"aggregate.hepta.gz.b64").read_bytes()
assert len(encoded)==2396701 and hashlib.sha256(encoded).hexdigest()=="b2309e8fde08630fe7eaad1f989fbba9b861115fd8a7e7ced58510dbcc34dd6d"
compressed=base64.b64decode(encoded.strip(),validate=True)
assert len(compressed)==1797523 and hashlib.sha256(compressed).hexdigest()=="2aeba98c828cea82e51db2f4b29ad958720af8a4bb3f97789625a2ab1daf14e83c"
z=zlib.decompressobj(31);raw=z.decompress(compressed,11157159)
assert len(raw)==11157158 and z.eof and not z.unconsumed_tail and not z.unused_data and not z.flush()
assert hashlib.sha256(raw).hexdigest()=="b753218da1294f561fe1f30659121ac32884c63bbe20d7a73185bbf3d0e3f05e"
p=r/"aggregate.hepta"
with p.open("xb") as f:f.write(raw)
assert p.read_bytes()==raw
print("PASS_COMPLETE_FIXED_B753_PARENT_SOURCE_RECOVERED")
