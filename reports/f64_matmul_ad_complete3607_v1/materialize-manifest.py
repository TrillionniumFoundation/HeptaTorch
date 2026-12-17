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
assert pin(encoded)=={'bytes': 528597, 'sha256': '4821a01f083fc2343ceccc661d041e2a6b78fdc3c86c03ec7be22fef4312f81a', 'blob': 'df695a5e7a78b9458add391b55e55c0b1e707bbe'}
decoded=gzip.decompress(base64.b64decode(b"".join(encoded.split()),validate=True))
assert pin(decoded)=={'bytes': 2094376, 'sha256': '9e0f213f9c969fa0abec09e7ddf6838b08d9d2a1eaec5c718c138cd1f50b6150', 'blob': 'e3bb5d80c9847e3b4bfd82e7a71570856d5fe039'}
with (a.package/"files.json").open("xb") as f:f.write(decoded)
assert (a.package/"files.json").read_bytes()==decoded
print(json.dumps(dict(status="PASS_COMPLETE_ORIGINAL_MANIFEST_MATERIALIZED",original={'bytes': 2094376, 'sha256': '9e0f213f9c969fa0abec09e7ddf6838b08d9d2a1eaec5c718c138cd1f50b6150', 'blob': 'e3bb5d80c9847e3b4bfd82e7a71570856d5fe039'},processes=0)),flush=True)
