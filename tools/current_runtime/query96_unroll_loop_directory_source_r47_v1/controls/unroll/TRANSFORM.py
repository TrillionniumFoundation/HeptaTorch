"""One-function HIA rewrite. This component does not execute SOURCE or native code."""
import hashlib,re
NAME="r43_local_getw_scan3920v1_27"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(e):return {k:e[k]for k in("bytes","sha256")}
def generated_body():
 lines=["fn "+NAME+"(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)","block b0(v0:mutbuf,v1:u64)",'  v2:u64 = call(v0,v1) {"function":"object_address"}','  v3:u64 = const() {"value":0}']
 accumulator=3
 for byte in range(8):
  j=4+8*byte
  lines += [
   '  v%d:u64 = const() {"value":%d}'%(j,byte),
   "  v%d:u64 = int.add.wrap(v2,v%d)"%(j+1,j),
   '  v%d:usize = int.cast(v%d) {"mode":"wrap"}'%(j+2,j+1),
   "  v%d:u8 = buffer.load(v0,v%d)"%(j+3,j+2),
   '  v%d:u64 = int.cast(v%d) {"mode":"wrap"}'%(j+4,j+3),
   '  v%d:u64 = const() {"value":%d}'%(j+5,8*byte),
   "  v%d:u64 = int.shl.checked(v%d,v%d)"%(j+6,j+4,j+5),
   "  v%d:u64 = bit.or(v%d,v%d)"%(j+7,accumulator,j+6)]
  accumulator=j+7
 lines += ["  ret(v%d)"%accumulator,"end",""]
 return "\n".join(lines)
def verify_spec(S):
 need(S["schema"]=="r47.query96.single-existing-getter-unroll.v1"and S["function"]==NAME and set(S["functions"])=={NAME},"one existing reader")
 row=S["functions"][NAME];before=row["before"]["whole_utf8"];after=row["after"]["whole_utf8"]
 need(pin(before.encode())==identity(row["before"])and pin(after.encode())==identity(row["after"]),"complete two bodies")
 expected="fn "+NAME+'(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {"function":"getw"}\n  ret(v2)\nend\n'
 need(before==expected and after==generated_body(),"complete fixed forwarding and expansion endpoints")
 need(before.splitlines()[0]==after.splitlines()[0],"complete original signature effects and entry")
 need(set(S["dependencies"])=={"object_address","so_uget","so_data_base"},"complete address closure")
 for n,e in S["dependencies"].items():need(pin(e["whole_utf8"].encode())==e["pin"]and e["whole_utf8"].startswith("fn "+n+"("),"whole unchanged dependency")
 need(pin(S["canonical"]["whole_utf8"].encode())==identity(S["canonical"]),"whole unchanged canonical getw")
 need(len(re.findall(r"(?m)^  \w+:\w+ = ",after))==66 and after.count("buffer.load(")==8 and after.count('{"function":"object_address"}')==1,"fixed original ordered eight loads")
 return dict(schema="r47.query96.getter-unroll-structural-relation.v1",functions=1,before=pin(before.encode()),after=pin(after.encode()),signature_effects_entry_identical=True,new_functions=0,new_imports=0,original_object_address_closure_unchanged=True,physical_load_order=list(range(8)),checked_shifts=list(range(0,64,8)),canonical_getw_unchanged=True,other31_forwarders_unchanged=True,full_HIA_model_required=True,native_qualification=None)
def apply(runtime,unit,S):
 relation=verify_spec(S)
 need(pin(runtime)==identity(S["parent_runtime"])and pin(unit)==identity(S["parent_unit"]),"whole fixed parent runtime and owner")
 before=S["functions"][NAME]["before"]["whole_utf8"].encode();after=S["functions"][NAME]["after"]["whole_utf8"].encode()
 for n,e in {"getw":S["canonical"],**S["dependencies"]}.items():
  raw=e["whole_utf8"].encode();need(runtime.count(raw)==1,"one complete actual unchanged dependency "+n)
 need(b"fn object_address(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) external()\n"in unit,"existing object_address import")
 result=[]
 for name,raw in [("runtime",runtime),("owner",unit)]:
  need(raw.count(before)==1 and after not in raw,"one original function and no applied candidate")
  changed=raw.replace(before,after,1)
  need(changed.count(after)==1 and changed.replace(after,before,1)==raw,"whole source inverse")
  need(len(re.findall(rb"(?m)^fn ",changed))==len(re.findall(rb"(?m)^fn ",raw)),"all function signatures retained")
  need(len(re.findall(rb"(?m)^block ",changed))==len(re.findall(rb"(?m)^block ",raw)),"all original block membership retained")
  result.append(changed)
 changed_runtime,changed_unit=result
 need(len(changed_unit)<=1048576 and len(re.findall(rb"(?m)^fn ",changed_unit))==256,"original source and function limits")
 need(len(re.findall(rb"(?m)^block ",changed_unit))==1626 and len(re.findall(rb"(?m)^  \w+:\w+ = ",unit))==8021 and len(re.findall(rb"(?m)^  \w+:\w+ = ",changed_unit))==8086<=8192,"original block and instruction limits")
 relation.update(parent_runtime=pin(runtime),runtime=pin(changed_runtime),parent_unit=pin(unit),unit=pin(changed_unit),all_other_source_bytes_identical=True,unit_signatures=256,unit_blocks=1626,unit_instructions=8086,remaining_instruction_slots=106,source_gate_executed=False,compiler_executed=False,native_executed=False)
 return changed_runtime,changed_unit,relation
