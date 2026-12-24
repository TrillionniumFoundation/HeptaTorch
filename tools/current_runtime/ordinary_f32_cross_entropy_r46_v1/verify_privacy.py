import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Scan every restored payload and visible public file, recursively decoding declared text."""

import ast,base64,hashlib,ipaddress,json,re
COUNTS={"extents":0,"bytes":0,"json":0,"python_literals":0,"hex":0,"base64":0};ISSUES=[];SEEN=set()
PERSONAL=re.compile(rb"""/(?:home|Users)/[A-Za-z0-9_.-]+(?=/|[\s"']|$)""")
IPV4=re.compile(rb"(?<![0-9])(?:[0-9]{1,3}[.]){3}[0-9]{1,3}(?![0-9])")
NETS=tuple(ipaddress.ip_network(x)for x in((0x0a000000,8),(0xac100000,12),(0xc0a80000,16),(0x64400000,10)))
def scan_raw(raw,label):
 COUNTS["extents"]+=1;COUNTS["bytes"]+=len(raw)
 for m in PERSONAL.finditer(raw):ISSUES.append(dict(label=label,kind="personal_home",offset=m.start(),matched_sha256=hashlib.sha256(m.group()).hexdigest()))
 for m in IPV4.finditer(raw):
  try:value=ipaddress.ip_address(m.group().decode())
  except ValueError:continue
  if any(value in n for n in NETS):ISSUES.append(dict(label=label,kind="private_ipv4",offset=m.start(),matched_sha256=hashlib.sha256(m.group()).hexdigest()))
def inspect(raw,label,depth=0):
 assert depth<128,(label,"encoding recursion")
 scan_raw(raw,label);digest=hashlib.sha256(raw).hexdigest()
 if digest in SEEN:return
 SEEN.add(digest)
 try:text=raw.decode("utf-8")
 except UnicodeDecodeError:return
 stripped=text.lstrip()
 if stripped.startswith(("{","[",'"',"'","(","b'","b\"")):
  try:value=json.loads(text);COUNTS["json"]+=1
  except ValueError:
   try:value=ast.literal_eval(text);COUNTS["python_literals"]+=1
   except (ValueError,SyntaxError,MemoryError,RecursionError):value=None
  if isinstance(value,(dict,list,tuple,str,bytes)):walk(value,label+"/parsed",depth+1)
 if "\n"in text:
  for i,line in enumerate(text.splitlines()):
   line=line.strip()
   if line.startswith(("{","[")):
    try:value=json.loads(line)
    except ValueError:continue
    COUNTS["json"]+=1;walk(value,label+"/line"+str(i),depth+1)
 if label.endswith(".py")or stripped.startswith(("import ","from ","def ","class ")):
  try:tree=ast.parse(text)
  except (SyntaxError,ValueError):tree=None
  if tree is not None:
   for n in ast.walk(tree):
    if isinstance(n,ast.Constant)and isinstance(n.value,(str,bytes)):
     COUNTS["python_literals"]+=1;inspect(n.value.encode()if isinstance(n.value,str)else n.value,label+"/literal",depth+1)
def walk(value,label,depth=0):
 assert depth<128
 if isinstance(value,dict):
  encoding=str(value.get("encoding","")).lower()
  for key,v in value.items():
   inspect(str(key).encode(),label+"/key",depth+1);low=str(key).lower()
   ishex=low.endswith("_hex")or low=="hex"or(encoding=="hex"and low in("data","value","bytes","body"))
   isb64="base64"in low or low.endswith("_b64")or(encoding in("base64","b64")and low in("data","value","bytes","body"))
   if isinstance(v,str)and(ishex or isb64):
    b=bytes.fromhex(v)if ishex else base64.b64decode(v,validate=True);COUNTS["hex"if ishex else"base64"]+=1;inspect(b,label+"/"+str(key)+"/decoded",depth+1)
   walk(v,label+"/"+str(key),depth+1)
 elif isinstance(value,(list,tuple)):
  for i,v in enumerate(value):walk(v,label+"/"+str(i),depth+1)
 elif isinstance(value,str):inspect(value.encode(),label,depth+1)
 elif isinstance(value,bytes):inspect(value,label,depth+1)

import argparse
from pathlib import Path
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--namespace",required=True);a=ap.parse_args();R=Path(a.package).absolute();N=Path(a.namespace).absolute();inventory=json.loads((R/"RESTORATION.json").read_bytes())["files"]
 for name,e in inventory.items():
  p=R/name;assert not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();assert len(b)==e["bytes"]and hashlib.sha256(b).hexdigest()==e["sha256"];inspect(b,"payload/"+name)
 lock=json.loads((N/"NAMESPACE.json").read_bytes());assert {p.relative_to(N).as_posix()for p in N.rglob("*")if p.is_file()}==set(lock["files"])|{"NAMESPACE.json"}
 for name,e in lock["files"].items():
  p=N/name;assert not p.is_symlink();b=p.read_bytes();assert len(b)==e["bytes"]and hashlib.sha256(b).hexdigest()==e["sha256"];inspect(b,"namespace/"+name)
 assert not ISSUES,ISSUES
 print(json.dumps(dict(status="PASS_RECURSIVE_DECODED_PRIVACY_SCAN",counts=COUNTS,issues=ISSUES,all_restored_payloads_and_visible_members_scanned=True),sort_keys=True))
if __name__=="__main__":main()
