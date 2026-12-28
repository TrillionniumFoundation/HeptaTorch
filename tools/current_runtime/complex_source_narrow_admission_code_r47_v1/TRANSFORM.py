"""Exact reversible composition of published complex dispatch and live Owner selectors.

This module edits complete frozen HIA function bodies. It does not execute the
source builder, compiler, native image, numerical kernels, or reference suite.
"""
import hashlib,json,re

CAST_BEFORE="e35fae10c2a93750f876a6b2a16cff4f090a3ade39cb24f48b1531fc9ad80e88"
CAST_AFTER="a2d2255eb00e495d55ff5142648854f14126990773d7d303100e8ea2367f0bac"
AUDIT_PINS={
 "base":"abeffab95b11238932dc68918e1150f261d1402d8965d38640b781c9e08a8340",
 "wide":"ad3c09e085d2a591b829db27fecced2c050f479272616f7277b354e77eb8426a",
 "high":"929f86b4f885fa091994d4cfdc35cdaac1fb06cf3ca61e4cb0638539e9018408",
 "combined":"8de6843f0af2ca8c7ac09f902a7c575cefdd6cb987d5512f81ccfc7c57ec7853"}

def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def identity(row):return {k:row[k]for k in("bytes","sha256")}
def exact(raw,row):
 need(isinstance(raw,bytes),"explicit UTF-8 bytes")
 need(pin(raw)==identity(row)and raw==row["text"].encode(),"whole function identity")
 return raw
def replace(text,before,after):
 need(before and after and text.count(before)==1,"one exact edit preimage")
 return text.replace(before,after,1)
def changes(text,edits,reverse=False):
 for edit in reversed(edits)if reverse else edits:
  text=replace(text,edit["after"]if reverse else edit["before"],edit["before"]if reverse else edit["after"])
 return text
def declarations(body):
 lines=body.splitlines()
 header=re.fullmatch(r"fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)",lines[0])
 need(header is not None and lines[-1]=="end","whole HIA function")
 def typed(raw):
  result=[]
  for item in raw.split(","):
   if not item:continue
   found=re.fullmatch(r"([A-Za-z_]\w*):([A-Za-z_]\w*)",item)
   need(found is not None,"typed declaration")
   result.append(found.groups())
  return result
 formal=typed(header[2]);seen={};blocks=[];instructions=0;entry_bound=False
 need(len(formal)==len({n for n,t in formal}),"unique function formals")
 for line in lines[1:-1]:
  block=re.fullmatch(r"block (\w+)\(([^)]*)\)",line)
  if block:
   need(block[1]not in blocks,"unique block label");blocks.append(block[1]);rows=typed(block[2])
   if block[1]==header[5]:
    need(rows==formal,"formal/entry exact shared binding");entry_bound=True
  elif re.match(r"  \S.* = ",line):
   instructions+=1;left=line.split(" = ",1)[0].strip();rows=typed(left)
  else:continue
  for name,kind in rows:
   need(name not in seen,"duplicate function-wide declaration "+name);seen[name]=kind
 need(entry_bound,"entry binding exists")
 calls=re.findall(r' = call\([^)]*\) (\{[^\n]*\})',body)
 return dict(function=header[1],header=lines[0],blocks=len(blocks),instructions=instructions,
  declarations=len(seen),calls=[json.loads(x)["function"]for x in calls],block_labels=blocks)

def verify(spec):
 need(spec["schema"]=="r47.complex-source-narrow-admission.v1","fixed schema")
 c=spec["cast"];a=spec["audit"]
 need(c["name"]=="cast_public_to_copy_r48_v1"and a["name"]=="native_half_cast_fill_audit_r47_v1","two fixed functions")
 need((c["before"]["sha256"],c["after"]["sha256"])==(CAST_BEFORE,CAST_AFTER),"published real224/R49 endpoints")
 for row in(c["original41fa"],c["before"],c["after"],*a["corners"].values()):
  exact(row["text"].encode(),row)
 need(changes(c["original41fa"]["text"],c["real224_edits"])==c["before"]["text"],"whole41fa-to-real224 forward")
 need(changes(c["before"]["text"],c["real224_edits"],True)==c["original41fa"]["text"],"whole41fa-to-real224 inverse")
 need(changes(c["before"]["text"],c["edits"])==c["after"]["text"],"whole real224-to-complex49 forward")
 need(changes(c["after"]["text"],c["edits"],True)==c["before"]["text"],"whole complex49 inverse")
 corners=a["corners"]
 for key,row in corners.items():need(row["sha256"]==AUDIT_PINS[key],"fixed audit corner "+key)
 edit=[a["edit"]]
 need(changes(corners["base"]["text"],edit)==corners["wide"]["text"],"low audit forward")
 need(changes(corners["wide"]["text"],edit,True)==corners["base"]["text"],"low audit inverse")
 need(changes(corners["high"]["text"],edit)==corners["combined"]["text"],"HIGH196 audit forward")
 need(changes(corners["combined"]["text"],edit,True)==corners["high"]["text"],"HIGH196 audit inverse")
 for before,after in(("base","high"),("wide","combined")):
  need(changes(corners[before]["text"],a["high196_edits"])==corners[after]["text"],"whole high projection forward")
  need(changes(corners[after]["text"],a["high196_edits"],True)==corners[before]["text"],"whole high projection inverse")
 metrics={}
 for label,before,after,delta in(
  ("cast",c["before"]["text"],c["after"]["text"],10),
  ("audit_base",corners["base"]["text"],corners["wide"]["text"],6),
  ("audit_high",corners["high"]["text"],corners["combined"]["text"],6)):
  b,n=declarations(before),declarations(after)
  need(b["header"]==n["header"]and b["block_labels"]==n["block_labels"]and b["calls"]==n["calls"],"unchanged whole ABI, blocks and call sequence")
  need(n["instructions"]-b["instructions"]==delta,"exact pure instruction delta")
  need(n["declarations"]-b["declarations"]==delta and n["declarations"]<=2048,"exact declaration delta and original slot ceiling")
  metrics[label]=dict(before=b,after=n)
 return dict(status="PASS_EXACT_FUNCTION_COMPOSITION_ONLY",metrics=metrics,
  high196_four_corners_complete=True,all_whole_function_inverses=True,
  compiler_executed=False,native_executed=False,full64_source_gate_executed=False)

def transform_function(raw,spec,family,profile="base",reverse=False):
 need(family in("cast","audit")and profile in("base","high"),"explicit function/profile")
 if family=="cast":row=spec["cast"];before,after=row["before"],row["after"];edits=row["edits"]
 else:
  row=spec["audit"];before=row["corners"]["base"if profile=="base"else"high"]
  after=row["corners"]["wide"if profile=="base"else"combined"];edits=[row["edit"]]
 source,destination=(after,before)if reverse else(before,after);exact(raw,source)
 result=changes(raw.decode("utf-8"),edits,reverse).encode();exact(result,destination)
 return result

def transform_container(raw,spec,family,profile="base",reverse=False):
 need(isinstance(raw,bytes),"whole container bytes")
 row=spec[family]
 if family=="cast":before,after=row["before"],row["after"]
 else:before,after=(row["corners"]["base"],row["corners"]["wide"])if profile=="base"else(row["corners"]["high"],row["corners"]["combined"])
 source=after if reverse else before
 old=source["text"].encode();new=transform_function(old,spec,family,profile,reverse)
 need(raw.count(old)==1,"exactly one complete function in container")
 return raw.replace(old,new,1)
