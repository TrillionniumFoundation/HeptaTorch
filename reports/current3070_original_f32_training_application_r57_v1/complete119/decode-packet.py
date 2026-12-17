#!/usr/bin/env python3
import argparse,base64,hashlib,json,sys
from pathlib import Path
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--packet',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 text=(a.packet/'payload.tar.xz.b64').read_bytes()
 assert len(text)==249549 and hashlib.sha256(text).hexdigest()=="28374194b48e0fd030df9fd256f706186c2ef67709689e7bb2f7e873b65cb44f"
 data=base64.b64decode(text.strip(),validate=True)
 assert len(data)==187160 and hashlib.sha256(data).hexdigest()=='ffa09ae640237a0288a29ba0ea5783c149d09b74fd91c6d7d516119b88c17c98'
 manifest=(a.packet/'manifest.json').read_bytes()
 assert len(manifest)==65479 and hashlib.sha256(manifest).hexdigest()=='1651c3400ef1c50197ab2b8b2efdeecf6bc6bc28550cf18262f769e052ef2826'
 a.output.mkdir(parents=True,exist_ok=False)
 for name,b in [('payload.tar.xz',data),('manifest.json',manifest)]:
  with (a.output/name).open('xb') as f:f.write(b)
  (a.output/name).chmod(0o644)
 print(json.dumps(dict(status='PASS_EXACT_COMPLETE119_GIT_PACKET_DECODE',archive_bytes=len(data),original_native_executed=False,Torch_executed=False)))
if __name__=='__main__':main()
