#!/usr/bin/env python3
"""Reconstruct seven complete historical reference files without Torch/native."""
import argparse,base64,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
FILES={"maps-after.txt":{"bytes":20668,"sha256":"a3399d0186c516ed42b87de188e09fb3854ae9b739f4f98e9dbed9dde0bee274","mode":384},"maps-before.txt":{"bytes":20668,"sha256":"b8151b7c16637159d08d5bed5830eff2662c64c302347a9a94f8c074c7b650d9","mode":384},"observations.jsonl.gz":{"bytes":212402,"sha256":"01828128a8af7db4cd59c755b2cb8ad517594310a257531214b535045a99b5c2","mode":384},"process.json":{"bytes":898,"sha256":"bf51f7320c60bc08d77bc93e13113da212457306e43f0d3c5cde0b66de355e97","mode":384},"process.stderr":{"bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","mode":384},"process.stdout":{"bytes":2969,"sha256":"cb332a9923043d49fb5ea3ea8717561c206363623b0026b6c967ea93fafaa8b9","mode":384},"report.json":{"bytes":2635,"sha256":"3e36870c0a9b948d3b49df39fa1ffa69e20f347342cc24754a7e46afdbaf7337","mode":384}}
def main():
 p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);done={}
 for name,w in FILES.items():
  source=HERE/"original"/(name+".base64"if name=="observations.jsonl.gz"else name)
  raw=base64.b64decode(source.read_bytes().strip(),validate=True)if name.endswith(".gz")else source.read_bytes()
  assert len(raw)==w["bytes"]and hashlib.sha256(raw).hexdigest()==w["sha256"]
  dest=a.output/name
  with dest.open("xb")as f:f.write(raw)
  dest.chmod(w["mode"]);assert dest.read_bytes()==raw;done[name]=w
 print(json.dumps(dict(status="PASS_COMPLETE_SEVEN_ORIGINAL_FILES",files=done,native_executed=False,Torch_executed=False,historical_physical_identity_transferred=False),sort_keys=True))
if __name__=="__main__":main()
