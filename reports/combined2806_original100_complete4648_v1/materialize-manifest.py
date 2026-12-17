#!/usr/bin/env python3
import sys
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):raise RuntimeError("manifest materializer forbids processes")
sys.addaudithook(audit)
import argparse,base64,gzip,hashlib,json,pathlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest())
p=argparse.ArgumentParser();p.add_argument("--package",type=pathlib.Path,required=True);a=p.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
encoded=(a.package/"files.json.gz.b64").read_bytes()
assert pin(encoded)=={'bytes': 755749, 'sha256': '1b6eb4d1ebc72e1813dead444139c7112ff3aebf8e83d23e0dab3225faf42d35', 'blob': '0c8265b7f5fda91f99e2dd99651d74395f16b64a'}
decoded=gzip.decompress(base64.b64decode(b"".join(encoded.split()),validate=True))
assert pin(decoded)=={'bytes': 3099194, 'sha256': 'a4cede1a64cb8b254ad4b26abcc10735445f482c75b1bf484080782b47a7e554', 'blob': '9289f519a93b9375e63e49af4f414774b883ba9c'}
with (a.package/"files.json").open("xb") as f:f.write(decoded)
assert (a.package/"files.json").read_bytes()==decoded
print(json.dumps(dict(status="PASS_COMPLETE_ORIGINAL_MANIFEST_MATERIALIZED",original={'bytes': 3099194, 'sha256': 'a4cede1a64cb8b254ad4b26abcc10735445f482c75b1bf484080782b47a7e554', 'blob': '9289f519a93b9375e63e49af4f414774b883ba9c'},processes=0)),flush=True)
