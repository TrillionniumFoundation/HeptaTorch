"""One complete current FMA3395 function replacement, with full parent inverse."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
PARENT=dict(bytes=11117679,sha256="b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9")
NAME="ranknmm_restore_v1_previous_argument"
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def functions(raw):
 need(raw.startswith(HEADER),"whole unchanged HIA header")
 result={};offset=len(HEADER)
 for match in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S):
  name=match[1].decode("ascii")
  need(match.start()==offset and name not in result,"whole unique contiguous HIA functions")
  result[name]=match[0];offset=match.end()
 need(offset==len(raw) and HEADER+b"".join(result.values())==raw,"entire original source reconstruction")
 return result
def bodies():
 change=json.loads((HERE/"basis-r150-derivation.json").read_bytes())
 before=(HERE/"before.hepta").read_bytes();after=(HERE/"argument.hepta").read_bytes()
 need(change["function"]==NAME and pin(before)==change["before"] and pin(after)==change["after"],"complete original two function bodies")
 old,new=change["from"].encode(),change["to"].encode()
 need(before.count(old)==1 and after.count(new)==1 and before.replace(old,new,1)==after and after.replace(new,old,1)==before,"whole original one-region forward and inverse")
 return before,after
def validate(original,candidate):
 need(pin(original)==PARENT,"complete actual FMA3395 parent")
 before,after=bodies();old,new=functions(original),functions(candidate)
 need(len(old)==len(new)==3395 and list(old)==list(new),"all3395 declarations and exact order")
 need(old[NAME]==before and new[NAME]==after,"whole actual target and replacement")
 need([name for name in old if old[name]!=new[name]]==[NAME],"all3394 other whole function bodies unchanged")
 need(original.count(before)==1 and candidate.count(after)==1 and candidate.replace(after,before,1)==original,"every parent source byte recovered")
 need(len(candidate)==11118177,"exact498-byte source change")
 return dict(status="PASS_COMPLETE_PARENT_AND_TARGET_INVERSE",parent=pin(original),source=pin(candidate),target=NAME,before=pin(before),after=pin(after),functions=3395,unchanged_function_bodies=3394,entire_parent_recovered=True,original_region_inverse=True)
def generate(original):
 before,after=bodies()
 need(original.count(before)==1,"unique original complete target body")
 candidate=original.replace(before,after,1)
 return candidate,validate(original,candidate)
