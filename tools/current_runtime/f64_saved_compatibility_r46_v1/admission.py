"""Whole-source ancestry inversion and unchanged public cold50 verification."""
from common import *
def loadmod(name,path,raw):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def qualify(P,S,source6package,native,O,C,L,B):
 S=pathlib.Path(S);candidate=S/"candidate";client=S/"client14"
 dependency(source6package,"INPUTS.json",C["source6_dependency"]["inputs"],True)
 PC=json.loads(read(source6package/"CONTRACT.json",C["source6_dependency"]["contract"]));assert PC["counts"]==C["counts"]and PC["limits"]==C["limits"]and PC["image"]==C["image"]
 for index,stage in enumerate(L["stages"]):
  original=json.loads(B[stage["proof"]]);assert original["status"]=="PASS_SOURCE_ONLY"and original["functions"]==stage["functions"]and original["unit_count"]==stage["units"]and original["external_calls_after"]==stage["external_calls"]and original["after"]==stage["source"]and original["client_after"]==stage["client"]and original["limits"]==C["limits"]
  for flag in stage["required_original_flags"]:assert original[flag]is True,flag
 current=L["stages"][-1];tree(candidate,current["source"],67);tree(client,current["client"],14)
 proof=json.loads(read(S/"SOURCE_PROOF.json"));assert proof["schema"]=="heptatorch.f64-normalization.saved-messages-source.r46.v1"and proof["status"]=="PASS_SOURCE_ONLY"and proof["functions"]==4195 and proof["unit_count"]==49 and proof["source_count"]==67 and proof["external_calls_after"]==21866
 assert proof["after"]==current["source"]and proof["client_after"]==current["client"]and proof["before"]==L["stages"][-2]["source"]and proof["client_before"]==L["stages"][-2]["client"]and proof["limits"]==C["limits"]
 assert set(proof["changed_functions"])=={"runtime_saved_failure_command_v1"}and not proof["new_functions"]and not proof["moved_functions"]
 for flag in("complete67_parent_inverse","complete14_client_inverse","all_existing_ABIs_preserved","all_existing_owners_and_imports_preserved","all_other4194_function_bodies_unchanged","all_normalization_mathematical_bodies_unchanged","all14limits_unchanged"):assert proof[flag]is True,flag
 comp=loadmod("portable_saved_complete_composition",P/"composition.py",read(P/"composition.py",C["composition"]))
 roots=[None,None,None,(candidate,client)]
 layers=[]
 for i in (2,1,0):
  target=L["stages"][i];later=L["stages"][i+1];spec=L["layers"][i];after_root,after_client=roots[i+1]
  actual=tree(after_root,later["source"],later["source_count"]);active=tree(after_client,later["client"],14);a=comp.Composition(after_root)
  assert len(a.old)==later["functions"]and len(a.rows)==later["units"]and list(a.old)==later["function_order"]and a.builder.LIMITS==C["limits"]
  restored={n:b for n,b in a.old.items()if n not in spec["new"]}
  assert len(spec["changed"])==spec["changed_count"]and len(spec["new"])==spec["new_count"]and set(a.old)-set(restored)==set(spec["new"])
  for n,e in spec["changed"].items():assert a.old[n]==B[e["after"]];restored[n]=B[e["before"]]
  for n,e in spec["new"].items():assert a.old[n]==B[e]
  assert list(restored)==target["function_order"]and len(restored)==target["functions"]
  parent=O/("reverse-"+target["name"]);src=parent/"candidate";cl=parent/"client14"
  runtime=B[target["runtime_prefix"]]+b"".join(restored.values())
  source={target["runtime_path"]:runtime}
  for unit,u in target["units_layout"].items():
   if u["support"]:
    assert unit in a.builder.SUPPORT and list(a.rows[unit][2]["definitions"])==u["definitions"]
    raw=a.rows[unit][1];assert pin(raw)==u["whole"]
   else:raw=B[u["prefix"]]+b"".join(restored[n]for n in u["definitions"])
   source[u["path"]]=raw
  for n,e in target["source"].items():
   if n not in source:
    source[n]=B[target["source_objects"][n]]if n in target["source_objects"]else actual[n]
   assert pin(source[n])==e,n;put(src/n,source[n])
  for n,e in target["client"].items():
   b=B[target["client_objects"][n]]if n in target["client_objects"]else active[n];assert pin(b)=={k:e[k]for k in("bytes","sha256")},n;put(cl/n,b)
  tree(src,target["source"],target["source_count"]);tree(cl,target["client"],14);before=comp.Composition(src)
  assert list(before.old)==target["function_order"]and len(before.rows)==target["units"]and before.builder.LIMITS==C["limits"]
  assert set(before.old)<=set(a.old)and{n for n in before.old if before.old[n]!=a.old[n]}==set(spec["changed"])
  moves={n:dict(before_owner=before.ownership[n],after_owner=a.ownership[n])for n in before.old if before.ownership[n]!=a.ownership[n]};assert moves==spec["moves"]
  def abi(c,b):
   m=c.builder.HEADER.match(b);assert m is not None
   return(m[1],tuple(x.strip().rsplit(b":",1)[-1].strip()for x in m[2].split(b",")if x.strip()),tuple(x.strip()for x in m[3].split(b",")if x.strip()),m[4])
  for n in before.old:assert abi(before,before.old[n])==abi(a,a.old[n])
  for n in moves:assert before.old[n]==a.old[n]
  ext=sum(sum(t.decode()in p["imports"]for t in before.builder.CALL.findall(raw))for _,raw,p in before.rows.values());assert ext==target["external_calls"]
  for path,b in before.inputs.items():assert read(path)==b
  for path,b in a.inputs.items():assert read(path)==b
  assert before.runtime==runtime and before.ownership==target["ownership"]
  roots[i]=(src,cl);layers.append(dict(from_name=target["name"],to_name=later["name"],functions=target["functions"],units=target["units"],source_files=target["source_count"],external_calls=ext,changed=sorted(spec["changed"]),new=sorted(spec["new"]),moves=moves,complete_source_inverse=True,complete_client14_inverse=True,all_old_ABIs_preserved=True,all_other_functions_unchanged=True))
 c=comp.Composition(candidate);assert len(c.old)==4195 and len(c.rows)==49 and c.ownership==current["ownership"]and c.builder.LIMITS==C["limits"]
 ext=sum(sum(t.decode()in p["imports"]for t in c.builder.CALL.findall(raw))for _,raw,p in c.rows.values());assert ext==21866
 for path,b in c.inputs.items():assert read(path)==b
 raw=read(source6package/"build.py",PC["unchanged_public_build"]);at=ast.parse(raw);cut=next(n.lineno for n in at.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="ap"for t in n.targets));prefix=b"".join(raw.splitlines(keepends=True)[:cut-1])
 vm=loadmod("unchanged_source6_public_cold_verifier",source6package/"build.py",prefix);native=pathlib.Path(native)
 build=vm.verify_native(PC,native,candidate,client);vm.stable()
 for path,row in vm.watch.items():read(path,row)
 assert len(build["processes"])==50 and build["functions"]==4195 and build["units_planned"]==49 and len(PC["products"])==53
 desc=dict(status="PASS_PUBLIC_COLD50_REBOUND",native_compiler_and_linker_processes=50,actual_elf_external_calls=21866,all_input_and_output_bytes_and_nine_physical_fields_unchanged=True,products=dict(cold1=dict(directory=str(native.parent),whole_products=PC["products"])),native=dict(path=str(native),**C["image"]),functions=4195,units=49,source_files=67,client_files=14,limits=C["limits"],all50_child_processes_and53_whole_products_reread=True,actual_existing_public_cold_reused=True,new_build_executed=False)
 cold=put(O/"COLD_DESCRIPTOR.json",enc(desc))
 stable();report=dict(status="PASS_COMPLETE_SOURCE_LINEAGE_AND_PUBLIC_COLD50",native=dict(path=str(native),**C["image"]),source=dict(path=str(S/"SOURCE_PROOF.json"),**pin(read(S/"SOURCE_PROOF.json"))),candidate=str(candidate),client14=str(client),client_pins=current["client"],counts=C["counts"],layers=list(reversed(layers)),cold=cold,complete67_and_three_ancestor_whole_source_inverses=True,complete_four_client14_maps=True,all14_limits_unchanged=True,all_source_and_product_bytes_and9_stable=True,stopped_geometry_or_VM_proof_executed=False,source33_or_original35_qualification=False)
 put(O/"REPORT.json",enc(report));return report
