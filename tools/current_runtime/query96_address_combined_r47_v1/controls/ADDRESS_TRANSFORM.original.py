"""One existing reader: inline the exact pooled-address path and fixed byte loops."""
import hashlib,re
NAME="r43_local_getw_scan3920v1_27"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(e):return {k:e[k]for k in("bytes","sha256")}
def generated_body():
 lines=["fn "+NAME+"(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)",
 "block b0(v0:mutbuf,v1:u64)",'  v2:u64 = const() {"value":9223372036854775808}',
 "  v3:bool = compare.ge(v1,v2)","  branch v3 b1(v0,v1) b2(v0,v1)",
 "block b1(v4:mutbuf,v5:u64)",'  v6:u64 = const() {"value":139280}','  v7:u64 = const() {"value":0}']
 def emit(start,acc,mem,addr):
  for byte in range(8):
   j=start+8*byte
   lines.extend([
    '  v%d:u64 = const() {"value":%d}'%(j,byte),
    "  v%d:u64 = int.add.wrap(v%d,v%d)"%(j+1,addr,j),
    '  v%d:usize = int.cast(v%d) {"mode":"wrap"}'%(j+2,j+1),
    "  v%d:u8 = buffer.load(v%d,v%d)"%(j+3,mem,j+2),
    '  v%d:u64 = int.cast(v%d) {"mode":"wrap"}'%(j+4,j+3),
    '  v%d:u64 = const() {"value":%d}'%(j+5,8*byte),
    "  v%d:u64 = int.shl.checked(v%d,v%d)"%(j+6,j+4,j+5),
    "  v%d:u64 = bit.or(v%d,v%d)"%(j+7,acc,j+6)])
   acc=j+7
  return acc
 need(emit(8,7,4,6)==71,"complete header SSA")
 lines.extend(['  v72:u64 = const() {"value":552}',"  v73:u64 = int.mul.wrap(v71,v72)",
 '  v74:u64 = const() {"value":144}',"  v75:u64 = int.add.wrap(v73,v74)",
 '  v76:u64 = const() {"value":139264}',"  v77:u64 = int.add.wrap(v76,v75)",
 '  v78:u64 = const() {"value":9223372036854775807}',"  v79:u64 = bit.and(v5,v78)",
 "  v80:u64 = int.add.wrap(v77,v79)","  jump b2(v4,v80)",
 "block b2(v81:mutbuf,v82:u64)",'  v83:u64 = const() {"value":0}'])
 need(emit(84,83,81,82)==147,"complete payload SSA")
 lines.extend(["  ret(v147)","end",""]);return "\n".join(lines)
def verify_spec(S):
 need(S["schema"]=="r47.query96.single-existing-getter-address-inline.v1"and S["function"]==NAME and set(S["functions"])=={NAME},"one existing reader")
 e=S["functions"][NAME];old=e["before"]["whole_utf8"];new=e["after"]["whole_utf8"]
 expected="fn "+NAME+'(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {"function":"getw"}\n  ret(v2)\nend\n'
 need(old==expected and new==generated_body(),"complete fixed forwarding and inlining endpoints")
 for side in("before","after"):need(pin(e[side]["whole_utf8"].encode())==identity(e[side]),"whole function identity")
 need(old.splitlines()[0]==new.splitlines()[0],"complete original ABI effects entry")
 need(set(S["dependencies"])=={"object_address","so_uget","so_data_base"},"complete original address closure")
 expected_pins={
  "object_address":dict(bytes=594,sha256="d81b2dd7c3659a804836ea9980d4bc10faece869f2234872076b748082e6212c"),
  "so_uget":dict(bytes=813,sha256="a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4"),
  "so_data_base":dict(bytes=227,sha256="e01481f439eb4446995d12b0948145b7832d7ecaf870333bd5b50565761e57d5")}
 for n,p in expected_pins.items():need(S["dependencies"][n]["pin"]==p and pin(S["dependencies"][n]["whole_utf8"].encode())==p,"unchanged original address dependency "+n)
 need(pin(S["canonical"]["whole_utf8"].encode())==dict(bytes=795,sha256="2f6a7b7f74b8c36a49e439d4760e03c9bdae8cd0e150471bb8a2bea945a4c317"),"unchanged original canonical reader")
 need(len(re.findall(r"(?m)^  \w+:\w+ = ",new))==142 and len(re.findall(r"(?m)^block ",new))==3 and new.count("buffer.load(")==16 and " = call("not in new,"fixed two ordered eight-byte read sequences without helper calls")
 return dict(schema="r47.query96.address-inline-structural-relation.v1",functions=1,before=pin(old.encode()),after=pin(new.encode()),signature_effects_entry_identical=True,new_functions=0,new_imports=0,original_address_dependencies_unchanged=True,physical_header_load_order=list(range(139280,139288)),physical_payload_load_offsets=list(range(8)),checked_shifts=list(range(0,64,8)),plain_branch_has_no_header_reads=True,canonical_getw_unchanged=True,other31_forwarders_unchanged=True,full_HIA_model_required=True,native_qualification=None)
def apply(runtime,unit,S):
 relation=verify_spec(S)
 need(pin(runtime)==identity(S["parent_runtime"])and pin(unit)==identity(S["parent_unit"]),"whole fixed parent runtime and owner")
 old=S["functions"][NAME]["before"]["whole_utf8"].encode();new=S["functions"][NAME]["after"]["whole_utf8"].encode()
 for n,e in {"getw":S["canonical"],**S["dependencies"]}.items():need(runtime.count(e["whole_utf8"].encode())==1,"one whole original dependency "+n)
 result=[]
 for label,raw in(("runtime",runtime),("owner",unit)):
  need(raw.count(old)==1 and new not in raw,"one exact original target")
  changed=raw.replace(old,new,1)
  need(changed.count(new)==1 and changed.replace(new,old,1)==raw,"whole container inverse")
  need(len(re.findall(rb"(?m)^fn ",changed))==len(re.findall(rb"(?m)^fn ",raw)),"all original signature and import lines retained")
  need(len(re.findall(rb"(?m)^block ",changed))==len(re.findall(rb"(?m)^block ",raw))+2,"exact two added blocks")
  result.append(changed)
 cr,cu=result
 need(len(cu)<=1048576 and len(re.findall(rb"(?m)^fn ",cu))==256,"original source and signature capacities")
 need(len(re.findall(rb"(?m)^block ",cu))==1628 and len(re.findall(rb"(?m)^  \w+:\w+ = ",unit))==8021 and len(re.findall(rb"(?m)^  \w+:\w+ = ",cu))==8162<=8192,"exact original block and instruction budgets")
 relation.update(parent_runtime=pin(runtime),runtime=pin(cr),parent_unit=pin(unit),unit=pin(cu),all_other_source_bytes_identical=True,unit_signatures=256,unit_blocks=1628,unit_instructions=8162,remaining_instruction_slots=30,source_gate_executed=False,compiler_executed=False,native_executed=False)
 return cr,cu,relation
