"""Verify the complete portable directory-reader component package."""
import base64,hashlib,json,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def exact(b,e):assert pin(b)=={k:e[k]for k in("bytes","sha256")}
def main():
 root=Path(__file__).resolve().parent;mr=(root/"MANIFEST.json").read_bytes();exact(mr,json.loads((root/"LOCK.json").read_bytes())["manifest"]);manifest=json.loads(mr);data={}
 for name,e in manifest["files"].items():
  p=Path(name);assert not p.is_absolute()and".."not in p.parts
  b=(root/p).read_bytes();exact(b,e);data[name]=b
 r=json.loads(data["records/REPORT.json"]);assert r["status"]=="PASS_DIRECTORY_FULL_HIA_AND_ORIGINAL_SOURCE_RELATIONS"and r["exit_code"]==0
 packed=base64.b64decode(data["records/COMPLETE_PROOF.json.zlib.b64"].strip(),validate=True);exact(packed,r["proof"]["file"])
 d=zlib.decompressobj();plain=d.decompress(packed,r["proof"]["decoded"]["bytes"]+1);assert d.eof and not d.unused_data and not d.unconsumed_tail;exact(plain,r["proof"]["decoded"]);p=json.loads(plain)
 s=json.loads(data["source/SPEC.json"])
 for field,file in(("before","before.hepta"),("after","after.hepta"),("direct_loop_after","combined.hepta"),("directory_function","dptr.original.hepta")):assert s[field]["whole_utf8"].encode()==data["source/"+file];exact(data["source/"+file],s[field])
 t=s["before"]["whole_utf8"]
 for e in s["exact_edits"]:assert t.count(e["before_utf8"])==1;t=t.replace(e["before_utf8"],e["after_utf8"],1)
 assert t==s["after"]["whole_utf8"]
 for e in reversed(s["exact_edits"]):assert t.count(e["after_utf8"])==1;t=t.replace(e["after_utf8"],e["before_utf8"],1)
 assert t==s["before"]["whole_utf8"]
 exact(data["source/UNROLL_SPEC.original.json"],s["reader_specification"]);exact(data["source/DIRECT_LOOP_SPEC.original.json"],s["direct_loop_specification"])
 m=p["directory"];assert m["cases"]==r["directory_cases"]==len(m["controls"])==338 and len(m["negative_controls"])==6
 assert m["successful"]==192 and m["trapping"]==146 and m["actual_original_dptr_and_read_bodies_executed"]and m["original_VM_methods_and_primitive_whitelist_unchanged"]
 for c in m["controls"]:
  i=int(c["index_decimal"]);at=4096+8*(i>>8);length=180000 if c["memory_limit"]is None else c["memory_limit"];trace=[at+j for j in range(8)if at+j<length]
  assert c["directory_address_decimal"]==str(at)and c["read_addresses"]==trace and c["reads"]==len(trace)
  assert c["before_steps"]-c["after_steps"]==c["removed_blocks"]==(19 if len(trace)==8 else 2*len(trace)+3)
  if len(trace)==8:assert c["outcome"]=={"value":str((int(c["directory_word_decimal"])+672*(i&255))&((1<<64)-1))}
  else:assert"error"in c["outcome"]
 original=p["original202"];assert len(original["controls"])==202 and len(original["mutation_controls"])==5 and original["original_VM_methods_unchanged"]and original["primitive_whitelist_unchanged"]
 for side,rows in m["namespace_projections"].items():
  prefix="baseline_"if side=="before"else"candidate_"
  for name,e in rows.items():
   a=e["before"]["whole_utf8"];b=e["after"]["whole_utf8"];exact(a.encode(),e["before"]);exact(b.encode(),e["after"]);changed=a.replace("fn "+name+"(","fn "+prefix+name+"(",1)
   for target in rows:changed=changed.replace('"function":"'+target+'"','"function":"'+prefix+target+'"')
   assert changed==b
 assert r["variants"]==p["source_relation"]["variants"]and r["all_original_inputs_unchanged"]and p["source_relation"]["all_four_full_source_inverses"]
 for name,n in(("unroll",8105),("unroll_direct_loop",8106)):
  v=r["variants"][name];assert v["instructions_after"]==n and v["instructions_before"]==n-10 and v["blocks"]==1626 and v["signatures"]==256 and v["unchanged_other_runtime_functions"]==4458 and v["all_ABI_equal"]
 assert all(r[k]is None for k in("full_SOURCE_qualification","cold_qualification","native_qualification","performance_qualification"))
 print(json.dumps(dict(status="PASS_COMPLETE_DIRECTORY_COMPONENT_PACKAGE",files=len(data),directory_controls=338,directory_negative_controls=6,original_reader_controls=202,original_reader_negative_controls=5,packed=pin(packed),decoded=pin(plain),source_instructions=[8105,8106],native_executed=False,model_reexecuted=False),sort_keys=True))
if __name__=="__main__":main()
