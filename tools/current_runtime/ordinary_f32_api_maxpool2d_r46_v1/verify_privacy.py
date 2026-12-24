import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Scan the complete restored bundle, recursively decoding declared text and Owner extents."""
import argparse,ast,base64,hashlib,ipaddress,json,lzma,re
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
private_path=re.compile(rb"/(?:home|Users|tmp|mnt|opt|private)/[^\s\"'<>:,;\)\]\}]*")
ipv4=re.compile(rb"(?<![0-9])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![0-9])")
nets=tuple(ipaddress.ip_network(n)for n in((167772160,8),(2886729728,12),(3232235520,16),(1681915904,10)))
private_host=bytes((97,105,51,57,53))
counts={"bytes":0,"extents":0,"nested_json":0,"hex":0,"base64":0,"python_literals":0,"hia_attributes":0,"owner_extents":0,"owner_bytes":0};seen=set()
def scan(b,label):
 counts["bytes"]+=len(b);counts["extents"]+=1
 assert not private_path.search(b)and private_host not in b,(label,"private identity literal")
 for m in ipv4.finditer(b):
  try:a=ipaddress.ip_address(m.group().decode())
  except ValueError:continue
  assert not any(a in n for n in nets),(label,"private IPv4 address")
def walk(v,label,depth=0):
 assert depth<100
 if isinstance(v,dict):
  encoding=str(v.get("encoding","")).lower()
  for key,value in v.items():
   scan(key.encode(),label+"/key")
   if isinstance(value,str):
    raw=value.encode();scan(raw,label+"/"+key);low=key.lower()
    hx=low.endswith("_hex")or low=="hex"or(encoding=="hex"and low in("data","value","bytes","body"))
    b64="base64"in low or low.endswith("_b64")or(encoding in("base64","b64")and low in("data","value","bytes","body"))
    if hx:
     decoded=bytes.fromhex(value);counts["hex"]+=1;inspect(decoded,label+"/"+key+"/decoded",depth+1)
    elif b64:
     decoded=base64.b64decode(value,validate=True);counts["base64"]+=1;inspect(decoded,label+"/"+key+"/decoded",depth+1)
    elif raw.lstrip().startswith((b"{",b"[",b'"')):
     try:x=json.loads(raw)
     except(ValueError,UnicodeDecodeError):continue
     counts["nested_json"]+=1;walk(x,label+"/"+key+"/nested",depth+1)
   else:walk(value,label+"/"+key,depth+1)
 elif isinstance(v,list):
  for i,value in enumerate(v):walk(value,label+"/"+str(i),depth+1)
 elif isinstance(v,str):scan(v.encode(),label)
def inspect(b,label,depth=0):
 scan(b,label);digest=pin(b)["sha256"]
 if digest in seen:return
 seen.add(digest)
 try:text=b.decode()
 except UnicodeDecodeError:return
 if text.lstrip().startswith(("{","[",'"')):
  try:v=json.loads(text)
  except ValueError:pass
  else:counts["nested_json"]+=1;walk(v,label,depth+1)
 if label.endswith(".py"):
  try:a=ast.parse(text)
  except SyntaxError:a=None
  if a is not None:
   for node in ast.walk(a):
    if isinstance(node,ast.Constant)and isinstance(node.value,(str,bytes)):
     raw=node.value.encode()if isinstance(node.value,str)else node.value;scan(raw,label+"/python-literal");counts["python_literals"]+=1
 if label.endswith((".hepta",".diff")):
  for line in text.splitlines():
   at=line.find("{")
   if at<0:continue
   try:v=json.loads(line[at:])
   except ValueError:continue
   counts["hia_attributes"]+=1;walk(v,label+"/hia-attribute",depth+1)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);a=ap.parse_args();R=Path(a.package).resolve()
 inv=json.loads((R/"RESTORATION.json").read_bytes())["files"]
 for name,e in inv.items():
  b=(R/name).read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")};inspect(b,name)
 owner_seen=set()
 for name in inv:
  if not name.endswith("/native/owners/index.json"):continue
  root=(R/name).parent
  for item in json.loads((R/name).read_bytes()):
   compressed=(root/item["raw"]).read_bytes();digest=pin(compressed)["sha256"]
   if digest in owner_seen:continue
   owner_seen.add(digest);z=lzma.LZMADecompressor();body=z.decompress(compressed,max_length=item["length"]+1)
   assert z.eof and not z.unused_data and len(body)==item["length"]and pin(body)["sha256"]==item["sha256"]
   inspect(body,name+"/"+item["raw"]+"/decoded");counts["owner_extents"]+=1;counts["owner_bytes"]+=len(body)
 print(json.dumps({"status":"PASS_RECURSIVE_DECODED_PRIVATE_IDENTITY_SCAN","files":len(inv),"counts":counts,"issues":[],"all_declared_hex_base64_nested_JSON_and_Owner_extents_scanned":True},sort_keys=True))
if __name__=="__main__":main()
