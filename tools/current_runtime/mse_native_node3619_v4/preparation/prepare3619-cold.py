from pathlib import Path
import ast,hashlib,json,shutil
R=Path("/tmp/HeptaTorch-root-recovery-v1");BASE=R/"mse_loss3608_v2";OUT=R/"mse3619_native_cold_v4";OUT.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
shutil.copytree(R/"mse_native_node3619_v4",OUT/"source-package")
rows=[]
for filename in ("build.py","resource_build.py"):
 original=(BASE/filename).read_bytes();text=original.decode();edits=[]
 def edit(before,after):
  global text
  count=text.count(before);need(count>0,"whole builder replacement "+before[:80]);text=text.replace(before,after);edits.append(dict(before=before,after=after,count=count))
 edit("3608","3619")
 if filename=="build.py":
  old="FIXTURE={'bytes':11638206,'sha256':'99cef7bcb2abdc3a9c8d8886041512035ac727a8b478fedf516ed1d265ecfc8b'}"
  edit(old,"FIXTURE={'bytes':11677336,'sha256':'6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34'}")
  edit("phase('source',HERE/'compose.py'","phase('source',HERE/'source-package/compose.py'")
  start=text.index("        need(proof['status']=='PASS_COMPLETE_MSE_SOURCE_ONLY'")
  end=text.index("'complete MSE source and original public/math/graph preservation')",start)+len("'complete MSE source and original public/math/graph preservation')")
  edit(text[start:end],"""        need(proof['status']=='PASS_COMPLETE_MSE_DEDICATED_GRAPH_SOURCE_ONLY' and proof['source']==FIXTURE and
             proof['parent']==PARENT and proof['functions']==3619 and proof['whole_source_chain_byte_inverses'] and
             proof['same_parent_edges_preserved'] and proof['explicit_edge_slots']==[0,1] and
             proof['actual_reduced_scalar_data_capacity'] and proof['original_public_wire_and_numeric_rules_unchanged'] and
             proof['all_inputs_unchanged'] and proof['original_SSA_ceiling']==2047 and
             proof['original_max_block_arguments']==16 and proof['public_opcode']==60121 and
             proof['reductions']==dict(none=0,mean=1,sum=2) and len(proof['negative_controls'])==3 and
             all(p['status']=='REJECTED' for p in proof['negative_controls']) and
             len(proof['source_chain']['original3608']['negative_controls'])==3 and
             len(proof['source_chain']['core3617']['negative_controls'])==3 and
             len(proof['source_chain']['core3617']['capacity_source_proof']['negative_controls'])==4 and
             len(proof['source_chain']['contribution_hooks3619']['negative_controls'])==5 and
             not proof['numerical_qualification_transferred'],
             'complete dedicated MSE graph, incoming contracts, explicit edges and all inherited source gates')""")
 new=text.encode();ast.parse(new);(OUT/filename).write_bytes(new)
 back=text
 for e in reversed(edits):
  need(back.count(e["after"])==e["count"],"whole builder inverse count");back=back.replace(e["after"],e["before"])
 need(back.encode()==original,"every original builder byte restored")
 for var in ("BAD","LIMITS","RESOURCE","SUPERVISOR"):
  def value(raw):return [ast.dump(n.value,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==var for t in n.targets)]
  need(value(original)==value(new),"complete unchanged original "+var)
 rows.append(dict(basis="source-package/basis-mse3608/"+filename,target=filename,original=pin(original),derived=pin(new),changes=edits))
for name in ("native-builder-lock.json","native-basis-resource.py"):(OUT/name).write_bytes((BASE/name).read_bytes())
verify=(BASE/"verify_build.py").read_text();old="p=HERE/'basis-l1-v3/verify_build.py'";new="p=HERE/'source-package/basis-mse3608/verify_build.py'"
need(verify.count(old)==1,"whole original verifier parent");verify=verify.replace(old,new)
verify=verify.replace("inherited_records=5","inherited_records=7")
(OUT/"verify_build.py").write_text(verify)
(OUT/"build-controller-derivations.json").write_text(json.dumps(dict(schema="heptatorch.mse3619.whole-builder-inverses.v4",records=rows),sort_keys=True,indent=2)+"\n")
(OUT/"README.md").write_text("""# Complete dedicated MSE paired native build

The complete 3,619-function public MSE source is compiled twice with the original eight frozen builder files and original compiler/linker. The source stage retains every original MSE, dedicated-core, capacity and contribution-hook gate. The two new build controllers have complete forward and reverse byte derivations from the original 3,608 controllers; all seven inherited derivations remain checked.

The original 1,200-second phase gates, 3,600-second resource gate, 4-GiB output ceiling, 8-GiB startup free-disk gate and 3-GiB startup available-memory gate are unchanged. The complete product populations and modes must match between both fresh builds. Numerical qualification remains a separate fixed public-192 comparison.
""")
for p in OUT.rglob("*"):
 if p.is_file():p.chmod(0o644)
files={str(p.relative_to(OUT)):pin(p.read_bytes()) for p in sorted(OUT.rglob("*")) if p.is_file()}
manifest=dict(schema="heptatorch.mse3619.complete-native-source.v4",files=files,source=dict(bytes=11677336,sha256="6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"),production_parent=dict(bytes=11625678,sha256="7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00"),functions=3619,numerical_qualification=False,full_PyTorch_rewrite_complete=False)
(OUT/"native-source-manifest.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status="PREPARED_COMPLETE_MSE3619_COLD_SOURCE",files=len(files)+1,source=manifest["source"],manifest=pin((OUT/"native-source-manifest.json").read_bytes()))))

