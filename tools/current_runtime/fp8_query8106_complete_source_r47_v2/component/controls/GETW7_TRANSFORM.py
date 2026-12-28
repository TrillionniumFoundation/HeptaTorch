"""Frozen seven-getter source transformation, separate from native resource admission.
Use the exact published SPEC.json; every edit has a complete byte inverse.
"""
import hashlib,json,re
SPEC_PIN={"bytes":21468,"sha256":"a14072187b59407da189a6c2e7cbd25e18e07888e3a0eb51d34e04067b2bd547"}
PARENT_INDEX={"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"}
EXPECTED_OWNERS={"f32_f64_fill_joint_partition_r40_v1_extra_1","f64_bcast_union_r38_v1","scan3920v1_04","scan3920v1_08","scan3920v1_15","scan3920v1_21","scan3920v1_23"}
DIRECT_OWNERS={"scan3920v1_08","scan3920v1_21","scan3920v1_23"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):
 need(type(raw)is bytes,"complete bytes required")
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def unique(rows):
 result={}
 for k,v in rows:need(k not in result,"duplicate specification key");result[k]=v
 return result
def validate_spec(raw):
 need(pin(raw)==SPEC_PIN,"exact published seven-getter specification")
 S=json.loads(raw,object_pairs_hook=unique)
 need(S["schema"]=="r47.getw7.signature-preserving-forwarders.v2"and S["parent_source_index"]==PARENT_INDEX,"fixed parent and schema")
 need(len(S["functions"])==7 and {e["owner"]for e in S["functions"].values()}==EXPECTED_OWNERS,"all seven owners")
 need(S["functions_delta"]==0 and S["instructions_delta"]==-79 and S["blocks_delta"]==-21 and S["additional_external_call_instructions"]==4 and S["imports_added"]==S["imports_removed"]==3,"exact complete source deltas")
 need(S["original_limits"]["functions"]==256 and len(S["original_limits"])==14,"original complete capacity")
 can=S["canonical"]["whole_utf8"].encode();need(pin(can)==ident(S["canonical"]),"complete canonical getter")
 for name,e in S["functions"].items():
  need(name=="r43_local_getw_"+e["owner"]and e["signatures_before"]==e["signatures_after"]==256,"exact owner symbol and signatures")
  old=e["before"]["whole_utf8"].encode();new=e["after"]["whole_utf8"].encode()
  need(pin(old)==ident(e["before"])and pin(new)==ident(e["after"]),"whole original/candidate bodies")
  need(old.replace(("fn "+name+"(").encode(),b"fn getw(",1)==can,"old complete alpha-equivalent getter")
  if e["owner"]in DIRECT_OWNERS:
   expected=("fn "+name+"(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {\"function\":\"getw\"}\n  ret(v2)\nend\n").encode()
   removed="rankn_minmax_command"if e["owner"]=="scan3920v1_23"else"object_address"
   need(e["kind"]=="canonical_getw_forwarder"and e["removed_import"]["whole_utf8"].startswith("fn "+removed+"("),"exact unused import")
   need(e["added_import"]["whole_utf8"]=='fn getw(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) external()\n',"exact typed canonical import")
  else:
   expected=("fn "+name+"(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {\"function\":\"object_address\"}\n  v3:u64 = const() {\"value\":139264}\n  v4:u64 = int.sub.wrap(v2,v3)\n  v5:u64 = call(v0,v4) {\"function\":\"so_uget\"}\n  ret(v5)\nend\n").encode()
   need(e["kind"]=="existing_owner_reader_offset_forwarder"and e["removed_import"]is None and e["added_import"]is None,"existing imports only")
  need(new==expected,"exact complete candidate HIA body")
 for e in S["dependencies"].values():need(pin(e["whole_utf8"].encode())==e["pin"],"complete immutable dependency")
 need(set(S["dependencies"])=={"object_address","so_uget","so_data_base"},"complete fixed address/read dependency closure")
 return S
def replace_once(raw,before,after,label):
 need(raw.count(before)==1,"unique complete edit "+label)
 result=raw.replace(before,after,1)
 need(result.count(after)==1 and result.replace(after,before,1)==raw,"complete byte inverse "+label)
 return result
def apply_runtime(raw,S,reverse=False):
 need(type(reverse)is bool,"explicit direction");before=raw;events=[]
 for name,e in S["functions"].items():
  left,right=(e["after"],e["before"])if reverse else(e["before"],e["after"])
  raw=replace_once(raw,left["whole_utf8"].encode(),right["whole_utf8"].encode(),name)
  events.append(dict(function=name,owner=e["owner"],before=ident(left),after=ident(right),kind=e["kind"]))
 for name,e in S["dependencies"].items():
  body=e["whole_utf8"].encode();need(raw.count(body)==1,"complete dependency unchanged "+name)
 need(raw.count(S["canonical"]["whole_utf8"].encode())==1,"canonical getter unchanged")
 return raw,dict(schema="r47.getw7.runtime-whole-edit.v1",before=pin(before),after=pin(raw),reverse=reverse,functions=events)
def apply_unit(raw,owner,S,reverse=False):
 need(owner in EXPECTED_OWNERS and type(reverse)is bool,"exact selected owner/direction")
 name="r43_local_getw_"+owner;e=S["functions"][name]
 expected_before=e["after_owner"]if reverse else e["before_owner"];expected_after=e["before_owner"]if reverse else e["after_owner"]
 need(pin(raw)==expected_before,"complete frozen owner input "+owner)
 left,right=(e["after"],e["before"])if reverse else(e["before"],e["after"])
 out=replace_once(raw,left["whole_utf8"].encode(),right["whole_utf8"].encode(),name)
 if e["removed_import"]is not None:
  leftimp,rightimp=(e["added_import"],e["removed_import"])if reverse else(e["removed_import"],e["added_import"])
  out=replace_once(out,leftimp["whole_utf8"].encode(),rightimp["whole_utf8"].encode(),owner+" import")
  if not reverse:
   removed=re.match(r"fn (\w+)\(",e["removed_import"]["whole_utf8"])[1]
   need(re.search(rb"(?<![A-Za-z_0-9])"+removed.encode()+rb"(?![A-Za-z_0-9])",out)is None,"removed import has no remaining lexical use")
 need(pin(out)==expected_after,"complete frozen owner output "+owner)
 return out
def model_projection(native_runtime,S):
 restored,proof=apply_runtime(native_runtime,S,reverse=True)
 proof.update(projection_only=True,native_source_replaced=False,original_VM_read_primitives_apply_to_restored_bodies_only=True,full_1302_body_model_commit="28895a1c6deec402eba8c06002f5e501c47fa7ff",native_stack_image_and_resource_admission_pending=True)
 return restored,proof
