"""Complete original geometry projection and readonly admission checks; no native execution."""
import hashlib,json,re
RR="tools/current_runtime/source/runtime.hepta"
MR="tools/current_runtime/source/manifest.json"
FULL="stridedretain60025_root_structure"
READONLY="stridedretain60025_readonly_root_structure"
HELPER="rankn_named_view_geometry_admit_r47_v1"
OLDREAD="r43_local_getw_scan3920v1_04"
NEWREAD="r45_leaf_view_getw"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def blocks(raw):
 text=raw.decode();ms=list(re.finditer(r"^block (\w+)\(",text,re.M));end=text.rindex("end\n")
 return {m[1]:text[m.start():ms[i+1].start()if i+1<len(ms)else end]for i,m in enumerate(ms)}
def verify(before,after,S,m):
 bp=m.parse_source(before[RR]);ap=m.parse_source(after[RR]);bd=bp["definitions"];ad=ap["definitions"]
 need(set(ad)-set(bd)=={HELPER}and set(bd)<=set(ad),"one new geometry helper")
 need({n for n,b in bd.items()if ad[n]!=b}=={FULL,READONLY},"only full/readonly root structure changed")
 need(all(ap["signatures"][n]==v for n,v in bp["signatures"].items()),"all original ABI signatures retained")
 need(bd[OLDREAD].replace(OLDREAD.encode(),NEWREAD.encode(),1)==bd[NEWREAD],"entire ordered opaque reader bodies identical")
 F=blocks(bd[FULL]);A=blocks(ad[FULL]);R=blocks(bd[READONLY]);N=blocks(ad[READONLY]);H=blocks(ad[HELPER])
 base={"start","ok0","ok1","ok2","ok3","bad"};geom=set(F)-base
 need(set(R)==set(A)==set(N)==base and len(geom)==15,"complete original block populations")
 need(set(H)==geom|{"start","saved_axes_header_no"},"complete extracted geometry block population")
 start='block start(av0:mutbuf,av1:u64)\n  av2:u64,p7_root_named:u64 = call(av0,av1) {"function":"'+HELPER+'"}\n  av3:u64 = const() {"value":1}\n  av4:bool = compare.eq(av2,av3)\n  branch av4 ok0(av0,av1,p7_root_named) bad()\n'
 need(A["start"]==N["start"]==start,"shared checked two-result return routing")
 need(H["start"]==F["start"].replace(" bad()\n"," saved_axes_header_no()\n"),"original first header check and branch retained")
 need(H["saved_axes_header_no"]=='block saved_axes_header_no()\n  saved_axes_header_zero:u64 = const() {"value":0}\n  ret(saved_axes_header_zero,saved_axes_header_zero)\n',"invalid header returns two zeros")
 for n in geom:
  expected=F[n].replace(OLDREAD,NEWREAD)
  if n=="cast_hpv_yes":expected=expected.replace("  jump ok0(cast_hpv_yes_s,cast_hpv_yes_n,cast_hpv_yes_v)\n","  ret(cast_hpv_yes_v,cast_hpv_yes_v)\n")
  if n=="cast_hpv_no":expected=expected.replace("  jump ok0(cast_hpv_no_s,cast_hpv_no_n,cast_hpv_no_v)\n",'  cast_hpv_no_header:u64 = const() {"value":1}\n  ret(cast_hpv_no_header,cast_hpv_no_v)\n')
  need(H[n]==expected,"full original geometry read/check/order projection "+n)
 for n in base-{"start"}:need(A[n]==F[n],"full root original continuation unchanged "+n)
 for n in base-{"start","ok0"}:need(N[n]==R[n],"readonly original continuation unchanged "+n)
 need(N["ok0"]==F["ok0"].replace(OLDREAD,NEWREAD),"readonly uses same strict named-origin and private-hold validation")
 old_reserved=R["ok0"];new_reserved=N["ok0"]
 changes=[
 ('block ok0(av5:mutbuf,av6:u64)','block ok0(av5:mutbuf,av6:u64,cast_hpv_allowed:u64)'),
 ('  r43_origin_remainder:u64 = bit.xor(av35,r43_origin_expected)\n','  cast_hpv_original_remainder:u64 = bit.xor(av35,r43_origin_expected)\n  cast_hpv_one:u64 = const() {"value":1}\n  cast_hpv_permutation:bool = compare.eq(cast_hpv_allowed,cast_hpv_one)\n  r43_origin_remainder:u64 = select(cast_hpv_permutation,av8,cast_hpv_original_remainder)\n'),
 ('  av40:u64 = bit.or(av36,av39)\n','  p7_root_axes:u64 = call(av5,av7,av39,av7) {"function":"rankn_saved_axes_hold_pointer_r47_v1"}\n  p7_root_known:bool = compare.ne(p7_root_axes,av8)\n  p7_root_remaining:u64 = select(p7_root_known,av8,av39)\n  av40:u64 = bit.or(av36,p7_root_remaining)\n')]
 f=old_reserved;r=new_reserved
 for b,a in changes:
  need(f.count(b)==1 and r.count(a)==1,"unique exact readonly span");f=f.replace(b,a,1);r=r.replace(a,b,1)
 need(f==new_reserved and r==old_reserved,"readonly entire reserve checks inverse, every other field retained")
 gate_calls=set(re.findall(r'"function":"([^"]+)"',ad[HELPER].decode()))
 need(gate_calls=={"r41_rankn_strided_header","dptr",NEWREAD,"rankn_shape_base","rankn_stride_base"},"only original pure geometry dependencies")
 need(not re.search(rb"= (?:buffer.store|buffer.fill|pointer.store|memory.store)\(",ad[HELPER]),"no new writes")
 reconstructed=bd[FULL].split(b"\nblock ",1)[0]+b"\n"
 for n in F:
  if n=="start":s=H["start"].replace(" saved_axes_header_no()\n"," bad()\n")
  elif n in geom:
   s=H[n].replace(NEWREAD,OLDREAD)
   if n=="cast_hpv_yes":s=s.replace("  ret(cast_hpv_yes_v,cast_hpv_yes_v)\n","  jump ok0(cast_hpv_yes_s,cast_hpv_yes_n,cast_hpv_yes_v)\n")
   if n=="cast_hpv_no":s=s.replace('  cast_hpv_no_header:u64 = const() {"value":1}\n  ret(cast_hpv_no_header,cast_hpv_no_v)\n',"  jump ok0(cast_hpv_no_s,cast_hpv_no_n,cast_hpv_no_v)\n")
  else:s=A[n]
  reconstructed+=s.encode()
 reconstructed+=b"end\n";need(reconstructed==bd[FULL],"complete extracted-helper inline inverse")
 owners=sorted({v["owner"]for v in S["functions"].values()})
 need(set(before)==set(after)and len(before)==82 and {k for k in after if after[k]!=before[k]}=={RR,MR,*owners},"exact complete source scope")
 ownercounts={}
 for owner in owners:
  b=m.parse_source(before[owner],unit=True);a=m.parse_source(after[owner],unit=True)
  need(a["instructions"]<=m.LIMITS["instructions"]and len(a["signatures"])<=m.LIMITS["functions"],"original unit budgets")
  for n,v in S["functions"].items():
   if v["owner"]==owner:need(a["definitions"][n]==ad[n]and b["definitions"][n]==bd[n],"whole owner/runtime function alignment")
  ownercounts[owner]=dict(before={k:b[k]for k in("functions","blocks","instructions")},after={k:a[k]for k in("functions","blocks","instructions")},signatures_before=len(b["signatures"]),signatures_after=len(a["signatures"]))
 need("r41_rankn_strided_header"not in re.findall(r'"function":"([^"]+)"',after[S["functions"][FULL]["owner"]].decode()),"removed header import has no remaining caller")
 need(ad["rankn_descriptor_valid"]==bd["rankn_descriptor_valid"],"original descriptor dispatcher untouched")
 need(ad["rankn_saved_axes_hold_pointer_r47_v1"]==bd["rankn_saved_axes_hold_pointer_r47_v1"],"full saved-axis owner/birth/private-slot checks untouched")
 need(ad["native_f32_owned_graph_query_r46_v1"]==bd["native_f32_owned_graph_query_r46_v1"],"root owned query unchanged")
 scope_names=set(S["functions"])|gate_calls|{OLDREAD,"rankn_saved_axes_hold_pointer_r47_v1","rankn_descriptor_valid","stridedretain60025_readonly_view_valid","stridedretain60025_readonly_chain_depth","stridedretain60025_readonly_root_valid","rankn_views_tensor","graph_node_release","history_transfer_role","history_route_new_edges","softmin_output_previous_route_new_edges","r41_rankn_strided_header","r45_physical_root_valid","r45_leaf_view_route","rankn_readonly_version_at_least"}
 return dict(schema="heptatorch.saved-axes-shared-geometry-readonly-proof.r47.v1",changed_functions=sorted(S["functions"]),added_helper=HELPER,full_geometry_inline_inverse=True,original15geometry_blocks_complete=True,original_readers_whole_equal=True,readonly3exact_spans=changes,readonly_other_blocks_unchanged=True,all_old_ABI_unchanged=True,owner_counts=ownercounts,functions_before={n:pin(bd[n])for n in sorted(scope_names)},functions_after={n:pin(ad[n])for n in sorted(scope_names|{HELPER})},complete_full_before=pin(bd[FULL]),complete_full_after=pin(ad[FULL]),complete_readonly_before=pin(bd[READONLY]),complete_readonly_after=pin(ad[READONLY]),helper=pin(ad[HELPER]),compiler_executed=False,native_executed=False)
