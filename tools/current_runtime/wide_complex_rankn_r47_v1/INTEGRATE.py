#!/usr/bin/env python3
"""Compose bounded rank-N complex64/128 leaf and cast admission.

The complete110 driver preserves the original64 units,14 limits and all8950
SSA/CFG bodies. Geometry, generation, graph and Owner validation stay active.
This candidate does not claim native semantic qualification until separately run.
"""
import argparse,ast,hashlib,json,sys,types
from pathlib import Path
ASM_SHA="541110990f78ad847baea8279940e896c60b47cbe6caa5dc597c1f1175ca3e50"
PARENT_SHA="1d958c1f5d98b3b77058932f42fe13a04c61c5371972a1bb7a9e2b4e50e08481"
def replacement(raw,before,after):
 a,b=before.encode(),after.encode();assert raw.count(a)==1,before
 i=raw.index(a);v=raw[:i]+b+raw[i+len(a):];assert v[:i]+a+v[i+len(b):]==raw
 return v
def native_edits(definitions):
 out={}
 def edit(n,a,b):out[n]=replacement(out.get(n,definitions[n]),a,b)
 def half_range(n,lo,hi,left,right,var,prior):
  edit(n,f'  {hi}:u64 = const() {{"value":6}}\n',f'  {hi}:u64 = const() {{"value":8}}\n')
  edit(n,f"  {left}:bool = compare.eq({var},{lo})\n",f"  {left}:bool = compare.ge({var},{lo})\n")
  edit(n,f"  {right}:bool = compare.eq({var},{hi})\n",f"  {right}:bool = compare.le({var},{hi})\n")
  edit(n,f"  {prior}:bool = bool.or({left},{right})\n",f"  {prior}:bool = bool.and({left},{right})\n")
 half_range("leaf_requires_grad","hho_leaf_five","hho_leaf_six","hho_leaf_f16","hho_leaf_bf16","a7","c32_leaf_prior")
 edit("leaf_requires_grad",
  "  branch cx90_is_complex complex_requires_flag(select_s,select_handle,select_flag,select_node) original_select(select_s,select_handle,select_flag,select_node,a16)\n",
  "  wide_leaf_inline:bool = compare.le(a8,a9)\n"
  "  wide_leaf_low_complex:bool = bool.and(cx90_is_complex,wide_leaf_inline)\n"
  "  branch wide_leaf_low_complex complex_requires_flag(select_s,select_handle,select_flag,select_node) original_select(select_s,select_handle,select_flag,select_node,a16)\n")
 # New complex types are added only to existing high-rank plain-leaf admission.
 # The caller still checks every field, native kind, geometry hold and binding.
 for n,var,flag,thirteen,prefix in [
  ("scanad3845_basic","v8","c32_basic_type","c32_basic_thirteen","wide_basic"),
  ("ranknf64suffix_geometry","v359","c32_geometry_type","c32_geometry_thirteen","wide_geometry")]:
  edit(n,f"  {flag}:bool = compare.eq({var},{thirteen})\n",
   f"  {prefix}_prior:bool = compare.eq({var},{thirteen})\n"
   f'  {prefix}_seven:u64 = const() {{"value":7}}\n'
   f'  {prefix}_eight:u64 = const() {{"value":8}}\n'
   f"  {prefix}_low:bool = compare.ge({var},{prefix}_seven)\n"
   f"  {prefix}_high:bool = compare.le({var},{prefix}_eight)\n"
   f"  {prefix}_pair:bool = bool.and({prefix}_low,{prefix}_high)\n"
   f"  {flag}:bool = bool.or({prefix}_prior,{prefix}_pair)\n")
 edit("retainedlayout_leaf_valid",'  hh196_leaf_last:u64 = const() {"value":6}\n',
  '  hh196_leaf_last:u64 = const() {"value":8}\n')
 for lo,hi,left,right,var,prior in [
  ("hho_cs_five","hho_cs_six","hho_cs_f16","hho_cs_bf16","castad_cs_dtype","c32_cast_source_prior"),
  ("hho_co_source_five","hho_co_source_six","hho_co_source_f16","hho_co_source_bf16","hho_co_dtype","c32_cast_options_prior"),
  ("hho_rg_source_five","hho_rg_source_six","hho_rg_source_f16","hho_rg_source_bf16","hho_rg_source_dtype","c32_cast_record_prior")]:
  half_range("rankn_to_copy_tensor",lo,hi,left,right,var,prior)
 half_range("rankn_cast_ad_header_r46_v1","hho_cp_five","hho_cp_six","hho_cp_f16","hho_cp_bf16","cp_dtype","c32_cast_parent_prior")
 edit("native_half_owned_graph_type_admit_r47_v1",
  "  c32_high_leaf_type:bool = bool.or(half,high_complex_half)\n",
  "  c32_high_leaf_type:bool = bool.or(half,high_complex)\n")
 half_range("native_half_cast_fill_audit_r47_v1","ht_five","ht_six","ht_half_a","ht_half_b","htd","ht_half")
 assert len(out)==8,sorted(out)
 return out
def client_edit(raw):
 after=replacement(raw,"    if requires_grad and dtype.value not in (0, 4, 5, 6, 13):\n",
  "    if requires_grad and dtype.value not in (0, 4, 5, 6, 7, 8, 13):\n")
 ast.parse(after)
 return after,dict(scope="rank-N literal_commands dtype whitelist only",before_sha256=hashlib.sha256(raw).hexdigest(),
  after_sha256=hashlib.sha256(after).hexdigest(),whole_before_utf8=raw.decode(),whole_after_utf8=after.decode())
def main():
 p=argparse.ArgumentParser(add_help=False);p.add_argument("--assembler",required=True,type=Path);a,rest=p.parse_known_args()
 raw=a.assembler.read_bytes();assert len(raw)==17870 and hashlib.sha256(raw).hexdigest()==ASM_SHA
 t=raw.decode()
 for before,after in [
  ('(4461, 44278, 211471), "exact source-v3"','(4461, 44289, 211694), "exact immutable joint source-v1"'),
  ('"complex32_complete_native_routes_r47_v1"','"wide_complex_rankn_r47_v1"'),
  ('"r47.complex32-native-integration.index.v3"','"r47.wide-complex-rankn.index.v1"'),
  ('"exact seven function changes"','"exact eight rank-N wide complex admission changes"'),
  ('"PASS_C32_COMPLETE110_ROUTES_ORIGINAL64_14_SSA2047_DECLARATIONS_CFG_STRUCTURE_ONLY"',
   '"PASS_WIDE_COMPLEX_RANKN_COMPLETE110_ORIGINAL64_14_SSA2047_DECLARATIONS_CFG_STRUCTURE_ONLY"')]:
  assert t.count(before)==1,before;t=t.replace(before,after,1)
 assert t.count('"heptatorch/_tensor.py"')==2
 t=t.replace('"heptatorch/_tensor.py"','"heptatorch/_rankn.py"')
 d=types.ModuleType("complete_original_wide_complex_rankn_driver");d.__file__=str(a.assembler)
 exec(compile(t,str(a.assembler),"exec"),d.__dict__);d.PARENT_SHA=PARENT_SHA;d.native_edits=native_edits;d.client_edit=client_edit
 sys.argv=[sys.argv[0]]+rest;d.main()
 o=Path(rest[rest.index("--output")+1]);r=Path(__file__).read_bytes()
 with (o/"INTEGRATION_BINDING.json").open("x") as f:json.dump(dict(parent_index_sha256=PARENT_SHA,
  generator=dict(path=str(Path(__file__).absolute()),bytes=len(r),sha256=hashlib.sha256(r).hexdigest()),
  native_qualification=None),f,sort_keys=True,indent=2);f.write("\n")
if __name__=="__main__":main()
