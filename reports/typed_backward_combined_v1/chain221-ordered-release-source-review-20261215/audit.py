import hashlib,json,re,stat
from pathlib import Path
oldp=Path("/data/heptatorch-1b03-backward221-layout-src/common2067-layout-v3-a/native/runtime.hepta")
newp=Path("/data/heptatorch-1b03-backward221-release-fixed-src/source2069/aggregate.hepta")
root=Path("/data/heptatorch-1b03-audit221-release-fixed-source")
root.mkdir(exist_ok=False)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,pin):
 a=path.lstat();raw=path.read_bytes();b=path.lstat()
 assert stat.S_ISREG(a.st_mode) and (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns)
 assert ident(raw)["sha256"]==pin
 return raw
old=read(oldp,"3b58cab4fad1793e15bbd62815c35ec44884972f6656598db9e404fa7b910604")
new=read(newp,"3ccf2f4fe3d65179213d76ce161c9f3be2df52baffc017bbac2ec763f18f5296")
pattern=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
def funcs(raw):
 rows=list(pattern.finditer(raw));d={m[1].decode():m[0] for m in rows}
 assert len(rows)==len(d)==len(re.findall(rb"^fn ",raw,re.M))
 return d
before,after=funcs(old),funcs(new)
assert len(before)==2067 and len(after)==2069
added=set(after)-set(before)
assert added=={"tb221_graph_node_release_ordered","tb221_previous_graph_node_release"}
assert {n for n in before if before[n]!=after[n]}=={"dtype_original_graph_node_release"}
inverse=new
for name in added:
 assert inverse.count(after[name])==1
 inverse=inverse.replace(after[name],b"",1)
assert inverse.count(after["dtype_original_graph_node_release"])==1
inverse=inverse.replace(after["dtype_original_graph_node_release"],before["dtype_original_graph_node_release"],1)
assert inverse==old
alias=after["tb221_previous_graph_node_release"].replace(b"fn tb221_previous_graph_node_release(",b"fn dtype_original_graph_node_release(",1)
assert alias==before["dtype_original_graph_node_release"]
ordered=after["tb221_graph_node_release_ordered"]
start=ordered.index(b"block b6(er0:")
end=ordered.index(b"block released_tensor_parent_edges_live(v37:mutbuf,v38:u64,v39:u64)\n")+len(b"block released_tensor_parent_edges_live(v37:mutbuf,v38:u64,v39:u64)\n")
early=ordered[start:end]
expected=b'''block b6(er0:mutbuf,er1:u64,er2:u64)
  er3:u64 = const() {"value":200}
  er4:u64 = int.add.wrap(er2,er3)
  er5:u64 = call(er0,er4) {"function":"getw"}
  er6:u64 = const() {"value":208}
  er7:u64 = int.add.wrap(er2,er6)
  er8:u64 = call(er0,er7) {"function":"getw"}
  er9:u64 = bit.or(er5,er8)
  er10:u64 = const() {"value":0}
  er11:bool = compare.eq(er9,er10)
  branch er11 release_tensor_before_parent(er0,er1,er2) release_order_error(er0)
block release_tensor_before_parent(er12:mutbuf,er13:u64,er14:u64)
  er15:u64 = call(er12,er13) {"function":"tensor_row_release"}
  er16:u64 = const() {"value":1}
  er17:bool = compare.eq(er15,er16)
  branch er17 released_tensor_parent_edges_live(er12,er13,er14) release_order_error(er12)
block release_order_error(er18:mutbuf)
  er19:u64 = const() {"value":9}
  er20:u64 = call(er18,er19) {"function":"terror"}
  ret(er20)
block released_tensor_parent_edges_live(v37:mutbuf,v38:u64,v39:u64)
'''
assert early==expected
recovered=ordered.replace(b"fn tb221_graph_node_release_ordered(",b"fn dtype_original_graph_node_release(",1)
recovered=recovered.replace(early,b"block b6(v37:mutbuf,v38:u64,v39:u64)\n",1)
later=b'  v99:u64 = const() {"value":1}\n'
assert recovered.count(later)==1
recovered=recovered.replace(later,b'  v99:u64 = call(v84,v85) {"function":"tensor_row_release"}\n',1)
assert recovered==before["dtype_original_graph_node_release"]
for n in ("tb221_metadata","tb221_tensor_release","tb221_chain_leaf","tb221_backward","gradient_parent_count","graph_parent_at","graph_edge_enabled","graph_collect_since"):
 assert before[n]==after[n]
unchanged={n:ident(before[n]) for n in before if before[n]==after[n]}
report=dict(schema="heptatorch.independent-chain221-ordered-release-source-review.v1",status="PASS_INDEPENDENT_EXACT_SOURCE_REVIEW_ONLY",
 old_source_path=str(oldp),new_source_path=str(newp),old_source=ident(old),new_source=ident(new),old_functions=2067,new_functions=2069,
 added_functions=sorted(added),changed_functions=["dtype_original_graph_node_release"],unchanged_prior_functions=2066,
 full_previous_source_inverse=True,complete_original_destructor_alias=True,complete_ordered_body_inverse=True,
 early_release_exact_guarded_body=ident(early),early_release_requires_public_zero=True,early_release_requires_incoming_zero=True,
 original_312_88_400_guards_unchanged=True,all_original_two_parent_edge_loop_saved_state_hold_releases_unchanged=True,
 every_prior_live_validator_and_numeric_body_unchanged=True,unchanged_population_identity=ident(json.dumps(unchanged,sort_keys=True,separators=(",",":")).encode()),
 critical_unchanged_functions={n:unchanged[n] for n in ("tb221_metadata","tb221_tensor_release","tb221_chain_leaf","tb221_backward","gradient_parent_count","graph_parent_at","graph_edge_enabled","graph_collect_since")},
 native_executed=False,runtime_qualified_here=False,full_pytorch_rewrite_complete=False)
assert read(oldp,ident(old)["sha256"])==old and read(newp,ident(new)["sha256"])==new
(root/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
for name in added|{"dtype_original_graph_node_release"}:
 (root/(name+".hepta")).write_bytes(after[name])
print(json.dumps({k:v for k,v in report.items() if k!="unchanged_population"},sort_keys=True))
