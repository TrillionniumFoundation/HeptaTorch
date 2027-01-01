#!/usr/bin/env python3
"""Whole ELF size comparison only; no native execution or image-cap change."""
import hashlib,json,struct
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/owner")
BEFORE=ROOT/"nativeaf72-final96-local-v1/cold";AFTER=ROOT/"native9c943e5a-totalconstants-local-v1/cold"
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def elf(b):
 assert b[:6]==b"\x7fELF\x02\x01"and len(b)>=64
 phoff,shoff=struct.unpack_from("<QQ",b,32);phents,phnum,shents,shnum,shstr=struct.unpack_from("<5H",b,54)
 assert phents in(0,56)and shents in(0,64)
 assert phoff+phents*phnum<=len(b)and shoff+shents*shnum<=len(b)
 ph=[dict(zip(("type","flags","offset","vaddr","paddr","filesz","memsz","align"),struct.unpack_from("<II6Q",b,phoff+i*phents)))for i in range(phnum)]
 sections=[]
 if shnum:
  assert shstr<shnum
  raw=[struct.unpack_from("<II4QII2Q",b,shoff+i*shents)for i in range(shnum)]
  names=raw[shstr];strings=b[names[4]:names[4]+names[5]];assert names[4]+names[5]<=len(b)
  for h in raw:
   assert h[0]<len(strings);end=strings.index(b"\0",h[0]);name=strings[h[0]:end].decode("ascii")
   if h[1]!=8:assert h[4]+h[5]<=len(b)
   sections.append({"name":name,"type":h[1],"flags":h[2],"offset":h[4],"bytes":h[5],"alignment":h[8],"entry_size":h[9]})
 assert len({s["name"]for s in sections})==len(sections)
 return{"program_headers":ph,"sections":sections}
def load(root):
 raw=(root/"build.json").read_bytes();build=json.loads(raw);assert build["status"]=="PASS_NATIVE_BUILD_ONLY"and len(build["units"])==64
 rows={}
 for x in build["units"]:
  body=(root/(x["name"]+".o")).read_bytes();assert len(body)==x["object_bytes"]and hashlib.sha256(body).hexdigest()==x["object_sha256"]
  rows[x["name"]]={"pin":pin(body),**elf(body)}
 image=(root/"heptatorch").read_bytes();assert len(image)==build["native_bytes"]and hashlib.sha256(image).hexdigest()==build["native_sha256"]
 return{"build":pin(raw),"image":pin(image),"image_ELF":elf(image),"units":rows}
a=load(BEFORE);b=load(AFTER);assert set(a["units"])==set(b["units"])
rows=[]
for name in a["units"]:
 x=a["units"][name];y=b["units"][name]
 old={s["name"]:s["bytes"]for s in x["sections"]};new={s["name"]:s["bytes"]for s in y["sections"]};assert set(old)==set(new)
 diffs={k:new[k]-old[k]for k in old if new[k]!=old[k]}
 if diffs or x["pin"]!=y["pin"]:rows.append({"name":name,"old":x,"new":y,"object_byte_delta":y["pin"]["bytes"]-x["pin"]["bytes"],"section_byte_deltas":diffs})
result={"status":"PASS_EXACT64_OBJECT_AND_IMAGE_ELF_SIZE_COMPARISON_ONLY","before_build":a["build"],"after_build":b["build"],"before_image":a["image"],"after_image":b["image"],"before_image_ELF":a["image_ELF"],"after_image_ELF":b["image_ELF"],"changed_objects":rows,"changed_object_count":len(rows),"total_object_byte_delta":sum(x["object_byte_delta"]for x in rows),"summed_section_byte_deltas":{k:sum(x["section_byte_deltas"].get(k,0)for x in rows)for k in sorted({k for x in rows for k in x["section_byte_deltas"]})},"allocated_image_byte_delta":b["image"]["bytes"]-a["image"]["bytes"],"allocated_image_remaining_under_original_cap":16777216-b["image"]["bytes"],"HIA_native_executed":False,"machine_code_semantics_audited":False,"allocation_reduction_claimed":False}
raw=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();out=AFTER.parent/"COMPLETE_IMAGE_SIZE_COMPARISON.json";assert not out.exists();out.write_bytes(raw)
print(json.dumps({"status":result["status"],"report":pin(raw),"changed_objects":len(rows),"object_delta":result["total_object_byte_delta"],"sections":result["summed_section_byte_deltas"],"allocated_image_delta":result["allocated_image_byte_delta"],"remaining":result["allocated_image_remaining_under_original_cap"]},sort_keys=True))
