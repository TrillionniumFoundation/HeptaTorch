#!/usr/bin/env python3
"""Apply the fixed where scalar-promotion HIA source edit and full unit inverse."""
import hashlib,json,re,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
SOURCE=Path("/tmp/heptatorch-empty-sgd-zero-native-cp156-v1/source-preflight-v1/sgd-source")
EXPECTED="6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd"
NAME="u1524_rankn_where_promoted_dtype"
BEFORE='  w_exact:bool = compare.eq(w_result,w_target)\n  branch w_exact choose(w_s,w_left,w_right,w_left_dtype,w_target) rejected()\n'
AFTER='  w_exact:bool = compare.eq(w_result,w_target)\n  w_float:u64 = const() {"value":0}\n  w_narrow:bool = compare.eq(w_result,w_float)\n  w_supported:bool = bool.or(w_exact,w_narrow)\n  branch w_supported choose(w_s,w_left,w_right,w_left_dtype,w_result) rejected()\n'
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
raw=(SOURCE/"runtime.hepta").read_bytes();assert pin(raw)["sha256"]==EXPECTED
text=raw.decode();matches=list(re.finditer(r"^fn "+NAME+r"\([^\n]*\n.*?^end\n",text,re.M|re.S));assert len(matches)==1
before=matches[0][0];assert before.count(BEFORE)==1
after=before.replace(BEFORE,AFTER)
assert after.replace(AFTER,BEFORE)==before and text.count(before)==1
new=text.replace(before,after);assert new.replace(after,before)==text
out=ROOT/"candidate";out.mkdir(exist_ok=False);(out/"source").mkdir();(out/"source/units").mkdir()
for suffix,body in [("before",before),("after",after)]: (out/(NAME+"."+suffix+".hepta")).write_text(body)
unit_paths=[p for p in (SOURCE/"units").glob("*.hepta") if before.encode() in p.read_bytes()];assert len(unit_paths)==1
up=unit_paths[0];oldunit=up.read_bytes();newunit=oldunit.replace(before.encode(),after.encode());assert newunit.replace(after.encode(),before.encode())==oldunit
for suffix,body in [("before",oldunit),("after",newunit)]: (out/(up.name+"."+suffix)).write_bytes(body)
for p in sorted(SOURCE.rglob("*")):
 if p.is_file():
  q=out/"source"/p.relative_to(SOURCE);q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
(out/"source/runtime.hepta").write_text(new);(out/"source/units"/up.name).write_bytes(newunit)
report={"source_before":pin(raw),"source_after":pin(new.encode()),"unit_path":str(up.relative_to(SOURCE)),"unit_before":pin(oldunit),"unit_after":pin(newunit),"function_before":pin(before.encode()),"function_after":pin(after.encode()),"exact_edits":[{"old":BEFORE,"new":AFTER}],"full_function_unit_source_inverse":True,"functions_before":len(re.findall(r"^fn ",text,re.M)),"functions_after":len(re.findall(r"^fn ",new,re.M)),"unit_instructions_before":len(re.findall(r"^  ",oldunit.decode(),re.M)),"unit_instructions_after":len(re.findall(r"^  ",newunit.decode(),re.M)),"new_exports_or_functions":False,"main_registry_default_changed":False,"native_qualification":False}
(out/"SOURCE_RELATION.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
