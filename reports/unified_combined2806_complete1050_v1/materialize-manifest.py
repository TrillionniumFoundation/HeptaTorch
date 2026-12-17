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
assert pin(encoded)=={'bytes': 127661, 'sha256': '696a29e49050813946ba2dfd2e3c5d5465c78cc911d250ac1867b5730b0e3f60', 'blob': '132c684becb443fe87f5ae06121494000bdaafa3'}
decoded=gzip.decompress(base64.b64decode(b"".join(encoded.split()),validate=True))
assert pin(decoded)=={'bytes': 596848, 'sha256': 'b07856fc4080280438e1e45206b753b2f9be60f107d37ffb6a00c790f03add54', 'blob': 'fb017c9184c8acfcaabb0fdbd2cc88be53cec6d4'}
with (a.package/"files.json").open("xb") as f:f.write(decoded)
assert (a.package/"files.json").read_bytes()==decoded
print(json.dumps(dict(status="PASS_COMPLETE_ORIGINAL_MANIFEST_MATERIALIZED",original={'bytes': 596848, 'sha256': 'b07856fc4080280438e1e45206b753b2f9be60f107d37ffb6a00c790f03add54', 'blob': 'fb017c9184c8acfcaabb0fdbd2cc88be53cec6d4'},processes=0)),flush=True)
