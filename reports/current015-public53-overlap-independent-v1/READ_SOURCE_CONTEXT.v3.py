#!/usr/bin/env python3
import hashlib,json,re
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
NEW=ROOT/"precision/lowprecision-rankn-sgd-v5/actual-source-v3/source/runtime.hepta"
OLD=ROOT/"precision/metadata-address-cache-v1/actual-package-v2/source/package/source82/tools/current_runtime/source/runtime.hepta"
OUT=ROOT/"owner/public53-lowp-overlap-independent-v1"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def read(p,sha):
 b=p.read_bytes();assert pin(b)["sha256"]==sha
 return b
new=read(NEW,"015469e59111b68db0315fe26f6502682addf93eafcec70f1f54f522bdbe1095")
old=read(OLD,"9f61ade1f6edbd4fac6da38f5afd55889e5717d413ba7c8b16be10642077604d")
def defs(b):
 a=list(re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",b,re.M));d={m[1].decode():m[0] for m in a};assert len(a)==len(d);return d
nf,of=defs(new),defs(old);assert len(nf)==4539 and len(of)==4525
names="""entry command rankn_command rankn_create_from_wire rankn_created_result rankn_strided60014_make rankn_half_arithmetic_previous_command u1524_rankn_leaf_command u1524_rankn_leaf_enable u1524_rankn_leaf_state_valid u1524_rankn_leaf_descriptor_valid u1524_rankn_leaf_geometry_valid gradient_object_command gradient_assign ranknshared3230_previous_gradient_assign rankngrad3227_previous_gradient_assign ranknmmad3128_previous_gradient_assign unifiedhalf2876_previous_gradient_assign rankn_half_gradient_operation_r54_v1 rankn_half_binding_census_r54_v1 gradient_leaf_state_r53_v1 gradient_query_state_r53_v1 scanad3845_basic scanad3845_geometry scanad3845_binding scanad3845_gradient scanad3845_leaf_strict gradient_audit dtype_audit half_dtype_audit f64_dtype_audit dtype_original_gradient_audit ua2071_dtype_original_gradient_audit native_half_cast_fill_audit_r47_v1 r45_ad_leaf_valid r45_leaf_view_state_mode retainedlayout_leaf_valid retainedlayout_gradient_valid retainedlayout_binding_valid typed_autograd217_gradient_structure typed_autograd217_gradient_valid tb220_gradient_valid tb220_grad_valid leaflayout2849_gradient_valid dtype_original_object_command so_audit graph_audit optimizer_audit rankn_half_binding_count_r54_v1 scanad3845_leaf_body scanad3845_plain scanad3845_plain_body ranknmmad3128_shape_equal ranknf64suffix_geometry getw so_uget object_address so_data_base dptr ranknshared3230_assign_finish ranknshared3230_census ranknmmad3128_gradient_public rankn_previous_so_audit rankn_i64_reduce_previous_command rankn_wire_range""".split()
missing=[n for n in names if n not in nf];assert not missing,missing
rows={}
for n in names:
 b=nf[n];s=b.decode();rows[n]={"content":pin(b),"original_content":pin(of[n]) if n in of else None,"identical_original_9f61":of.get(n)==b,"source":s,"callees":re.findall(r'"function":"(\w+)"',s),"callers":[x for x,y in nf.items() if ('"function":"'+n+'"').encode() in y]}
v={"schema":"heptatorch.public53.lowp-overlap.independent-source-context.v3","scope":"whole-source extraction and exact comparison only; no VM/native execution","inputs":{"new":{"path":str(NEW),"content":pin(new)},"old":{"path":str(OLD),"content":pin(old)}},"source_counts":{"new":len(nf),"old":len(of)},"functions":rows}
OUT.mkdir(exist_ok=True);raw=(json.dumps(v,sort_keys=True,indent=2)+"\n").encode();p=OUT/"CONTEXT.v3.json";p.write_bytes(raw);assert p.read_bytes()==raw
print(json.dumps({"status":"PASS_SOURCE_EXTRACTION_ONLY","functions":len(rows),"changed":[n for n,r in rows.items()if not r["identical_original_9f61"]],"context":pin(raw),"function_bytes":{n:r["content"]["bytes"]for n,r in rows.items()}}))
