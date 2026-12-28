"""Exact whole-function FP8 source component; no filesystem or process operations."""
import hashlib,re
NAMES=("typed_descriptor","scalar_previous_typed_from_wire","cast_public_to_copy_r48_v1","native_half_complex_owned_graph_type_admit_r47_v1","native_half_cast_fill_audit_r47_v1","normalization_cast_assign_r46_v1","normalization_cast_capture_r46_v1")
FRESH="normalization_cast_fp8_leaf_r47_v1"
OWNERS=("scan3920v1_04","f32_f64_fill_joint_partition_r40_v1_extra_1","normalization_cast_forward_r46_v1","normalization_cast_low_r46_v1","scan3920v1_11","normalization_cast_high_r46_v1","normalization_cast_high_r46_v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(row):return {k:row[k]for k in("bytes","sha256")}
def body(text,name):
 need(type(text)is str,"whole UTF-8 HIA body")
 raw=text.encode()
 header=re.match(rb"fn "+re.escape(name.encode())+rb"\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n",raw)
 need(header is not None and raw.endswith(b"\nend\n")and raw.count(b"\nend\n")==1,"one complete declared function")
 return raw,header[0]
def once(raw,old,new):
 need(type(raw)is bytes and old and old!=new and raw.count(old)==1,"one complete exact preimage")
 need(new not in raw,"new complete span absent from original container")
 result=raw.replace(old,new,1)
 need(result.count(new)==1 and result.replace(new,old,1)==raw,"one complete reverse image")
 return result
def verify(spec):
 need(spec["schema"]=="r47.fp8-lowrank-f32.exact-source-component.v1","explicit component schema")
 need(tuple(x["name"]for x in spec["functions"])==NAMES,"all seven fixed functions")
 need(tuple(x["owner"]for x in spec["functions"])==OWNERS,"all six fixed owners")
 need(len(spec["new_functions"])==1 and spec["new_functions"][0]["name"]==FRESH and spec["new_functions"][0]["owner"]=="normalization_cast_low_r46_v1","one exact helper owner")
 scope=spec["scope"]
 need(scope=={"source_dtypes":[14,15,16,17],"rank_min":0,"rank_max":4,"kind":0,"view_flags":0,"requires_grad":1,"target_dtype":0,"memory_format_modes":[0,1],"grad_mode":0,"own":1},"exact narrow domain")
 rows=[]
 for r in spec["functions"]:
  old,oh=body(r["whole_before"],r["name"]);new,nh=body(r["whole_after"],r["name"])
  need(pin(old)==identity(r["before"])and pin(new)==identity(r["after"]),"complete function identities")
  need(oh==nh,"original whole ABI and effects unchanged")
  value=old
  for edit in r["edits"]:value=once(value,edit["before"].encode(),edit["after"].encode())
  need(value==new,"all exact edits produce whole new function")
  for edit in reversed(r["edits"]):value=once(value,edit["after"].encode(),edit["before"].encode())
  need(value==old,"all exact edits reverse to whole original function")
  rows.append(dict(name=r["name"],owner=r["owner"],before=pin(old),after=pin(new),unchanged_header_utf8=oh.decode(),unique_forward_reverse=True))
 fresh=spec["new_functions"][0];raw,head=body(fresh["whole_after"],FRESH);need(pin(raw)==identity(fresh["after"]),"whole new helper pin")
 need(head==b"fn normalization_cast_fp8_leaf_r47_v1(fs:mutbuf,fp8_node:u64,fq:u64) -> (u64) effects(read,write,trap) entry(fp8_bound)\n","fixed full helper ABI")
 return dict(schema="r47.fp8-lowrank-f32.exact-function-proof.v1",functions=rows,new_helper=dict(name=FRESH,owner=fresh["owner"],source=pin(raw),header_utf8=head.decode()),original_function_count_preserved=True,source_gate_executed=False,native_executed=False)
def transform_function(raw,spec,name,reverse=False):
 need(name in NAMES,"explicit changed function")
 row=next(x for x in spec["functions"]if x["name"]==name)
 old=row["whole_after"if reverse else"whole_before"].encode()
 new=row["whole_before"if reverse else"whole_after"].encode()
 need(raw==old and pin(raw)==identity(row["after"if reverse else"before"]),"exact complete input function")
 result=raw
 edits=list(reversed(row["edits"]))if reverse else row["edits"]
 for e in edits:result=once(result,e["after"if reverse else"before"].encode(),e["before"if reverse else"after"].encode())
 need(result==new and pin(result)==identity(row["before"if reverse else"after"]),"exact complete output function")
 return result
def transform_container(raw,spec,names,add_helper=False,reverse=False):
 need(type(raw)is bytes and isinstance(names,(list,tuple))and len(names)==len(set(names))and set(names)<=set(NAMES),"explicit distinct body selection")
 result=raw
 helper=spec["new_functions"][0]["whole_after"].encode()
 if reverse and add_helper:
  need(result.endswith(helper)and result.count(helper)==1,"exact sole appended helper")
  result=result[:-len(helper)]
 for name in (list(reversed(names))if reverse else names):
  row=next(x for x in spec["functions"]if x["name"]==name)
  old=row["whole_after"if reverse else"whole_before"].encode();new=transform_function(old,spec,name,reverse)
  result=once(result,old,new)
 if add_helper and not reverse:
  need(result.endswith(b"\n")and b"fn "+FRESH.encode()+b"("not in result,"fresh helper name and complete source end")
  result+=helper
 return result
