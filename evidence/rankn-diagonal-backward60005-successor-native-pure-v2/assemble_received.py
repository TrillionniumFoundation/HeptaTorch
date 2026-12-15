#!/usr/bin/env python3
"""Restore exact received bytes in a new directory; execute no product."""
import argparse,base64,hashlib,json,os,pathlib
PINS={
 "native-original.tar.xz":(1533920,"fffd670bb93a7ce7b98efd122574554b8f267b3b8167c089d492a465d6d3047e"),
 "pure-original.tar.xz":(1119092,"8484fc45d4abc52d61903c4f0bb58daa875a818d8704d450d736e7d99896acdf"),
 "native-complete-manifest.original.json":(1526758,"470a255cec78f2bc95e25cdaa74f5c9a75914570a113daecd447fb30cbdd200c"),
 "pure-complete-manifest.original.json":(42657,"eefe3836b436b32fc15189a7e4a376c5c120a90ed83a51bd3b7b1b5e082b2edd"),
 "freezer-report.original.json":(124561,"6a859a5e6362bb5986f23e4ab390195cf0bb79b16fac487d35493add96a35c6e"),
 "native-authority.original.json":(122645,"6057aee04a2affe6fcdf6bb0376cacf05b57ab35c2afc946e24c4e35a26fb9bc"),
 "pure-authority.original.json":(10645,"dfec1e667fc860774434989278c5f70eaeae1fce68861553a20222764e7e3a6a"),
 "cold-report.original.json":(67843,"6fc97c4bb775ab04c6955d46ca836b3c31dec052ea033845045cf3c59a506859"),
 "build.original.json":(79976,"b1793663a96321c691396cca8278c599d0e860559f499d9ffff3d96dc83046bb")
}
def main():
 p=argparse.ArgumentParser();p.add_argument("--inputs",required=True);p.add_argument("--output",required=True);a=p.parse_args()
 src=pathlib.Path(a.inputs);dst=pathlib.Path(a.output);assert not dst.exists();dst.mkdir(mode=0o700)
 got={}
 for name,(size,sha) in PINS.items():
  if name.endswith(".tar.xz"):
   c=(src/(name+".base64")).read_bytes();assert c.endswith(b"\n") and c.count(b"\n")==1
   b=base64.b64decode(c[:-1],validate=True)
  else:b=(src/name).read_bytes()
  assert len(b)==size and hashlib.sha256(b).hexdigest()==sha
  with (dst/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
  (dst/name).chmod(0o600)
  got[name]={"bytes":len(b),"sha256":sha}
 print(json.dumps({"status":"PASS_EXACT_BYTE_RESTORATION","files":got,"product_executed":False},sort_keys=True))
if __name__=="__main__":main()
