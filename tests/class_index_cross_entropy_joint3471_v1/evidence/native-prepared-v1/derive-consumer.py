import ast,hashlib,json,shutil
from pathlib import Path
BASE=Path("/tmp/heptatorch-class-index-ce-v3");OLD=BASE/"native-v5";OUT=BASE/"joint3471-native-v1"
def pin(s):
 if isinstance(s,str):s=s.encode()
 return dict(bytes=len(s),sha256=hashlib.sha256(s).hexdigest())
def dump(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n"
F={p.name:p.read_text() for p in OLD.iterdir()};F.update({n:(OUT/n).read_text() for n in ("paired_admission.py","basis-paired-admission3432.py","paired-inverse-joint3471.json","joint3471-complete-physical-lock.json","private_source_bridge.py","complete-private-closure.json.gz.base64")})
def derive(name,basis,rule,edits):
 old=F[name];new=old
 for e in edits:
  assert new.count(e["before"])==e["count"],(name,e["before"],new.count(e["before"]))
  new=new.replace(e["before"],e["after"])
 back=new
 for e in reversed(edits):
  assert back.count(e["after"])==e["count"],(name,e["after"],back.count(e["after"]))
  back=back.replace(e["after"],e["before"])
 assert back==old
 F[basis]=old;F[name]=new;F[rule]=dump(dict(schema="heptatorch.class-index-ce.joint3471.consumer-whole-inverse.v1",original=pin(old),derived=pin(new),edits=edits,whole_original_inverse=True))
def e(before,after,count=1):return dict(before=before,after=after,count=count)
oldsource='dict(bytes=11225915,sha256="1377ada407c286f3d6057166dd2ec35c89e61dfdde56a180715821ba6ded1e3c")'
newsource='dict(bytes=11316532,sha256="5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f")'
derive("ownership_source.py","basis-ownership-source3432.py","ownership-source-inverse-joint3471.json",[
 e(oldsource,newsource),e("len(actual)==len(matches)==3432","len(actual)==len(matches)==3471")])
graphold='    for name,body in graph_bodies().items():need(actual[name]==body.encode(),"whole graph ownership source: "+name)\n'
graphnew='''    for name,body in graph_bodies().items():
        if name=="private_tensor":
            alias=actual["owned_rankn_adam_previous_private_tensor"]
            before=b"fn owned_rankn_adam_previous_private_tensor(";after=b"fn private_tensor("
            need(alias.count(before)==1 and alias.replace(before,after,1)==body.encode(),"whole graph private predecessor declaration inverse")
        else:need(actual[name]==body.encode(),"whole graph ownership source: "+name)
    spec=importlib.util.spec_from_file_location("ce_joint3471_full_private_source",HERE/"private_source_bridge.py")
    bridge=importlib.util.module_from_spec(spec);spec.loader.exec_module(bridge)
    private_proof=bridge.verify(raw)
'''
derive("protocol_contract.py","basis-protocol-contract3432.py","protocol-contract-inverse-joint3471.json",[
 e(oldsource,newsource),e('"entire admitted current3432 source"','"entire admitted current3471 source"'),
 e("len(actual)==len(matches)==3432","len(actual)==len(matches)==3471"),e(graphold,graphnew),
 e('        complete_graph_ownership_bodies={n:pin(actual[n]) for n in graph_bodies()},',
   '        complete_graph_ownership_bodies={n:pin(actual[n]) for n in graph_bodies()},\n        complete_private_source_successor=private_proof,')])
def function(raw,name):
 t=ast.parse(raw);nodes=[n for n in ast.walk(t) if isinstance(n,ast.FunctionDef) and n.name==name];assert len(nodes)==1
 return ast.get_source_segment(raw,nodes[0])
assert function(F["protocol_contract.py"],"predict")==function(F["basis-protocol-contract3432.py"],"predict")
derive("run.py","basis-run3432.py","run-inverse-joint3471.json",[
 e('prior["functions"]==3432','prior["functions"]==3471'),
 e('read(Path(config["paired"])/"build/composed/aggregate.hepta")','read(Path(config["aggregate"]))',2)])
C=json.loads(F["config.json"]);C.update(paired="/tmp/HeptaTorch-joint-training3471-H-v1/native-sampled-v1",aggregate="/tmp/HeptaTorch-joint-training3471-H-v1/source-v1/aggregate.hepta",
 binary="/tmp/HeptaTorch-joint-training3471-H-v1/native-sampled-v1/build/native-first/heptatorch",
 source=dict(bytes=11316532,sha256="5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f"),
 native=dict(bytes=12734464,sha256="06c37b7cd5300cbd17e0b13b734ee9f2d98c6b367a11b93a650c093fbd745f6f"),
 pair=dict(bytes=35298,sha256="5587640030643d50ce8296951293ea7dc0ce2443c13477ba2d9b62b3c18770e5"))
F["config.json"]=dump(C)
source_edits=[]
for before,after in (
 ('inverse(files["basis-paired-admission-v2.py"],files["paired_admission.py"],json.loads(files["paired-inverse-v3.json"]),12)',
  'inverse(files["basis-paired-admission-v2.py"],files["basis-paired-admission3432.py"],json.loads(files["paired-inverse-v3.json"]),12)'),
 ('inverse(files["basis-ownership-source-v2.py"],files["ownership_source.py"],json.loads(files["ownership-source-inverse-v3.json"]),2)',
  'inverse(files["basis-ownership-source-v2.py"],files["basis-ownership-source3432.py"],json.loads(files["ownership-source-inverse-v3.json"]),2)'),
 ('inverse(files["basis-run-v2.py"],files["run.py"],json.loads(files["run-inverse-v3.json"]),2)',
  'inverse(files["basis-run-v2.py"],files["basis-run3432.py"],json.loads(files["run-inverse-v3.json"]),2)'),
 ('inverse(files["basis-protocol-contract-v3.py"],files["protocol_contract.py"],json.loads(files["protocol-contract-inverse-v4.json"]),8)',
  'inverse(files["basis-protocol-contract-v3.py"],files["basis-protocol-contract3432.py"],json.loads(files["protocol-contract-inverse-v4.json"]),8)'),
 ('inverse(files["basis-source-check-v4.py"],files["source_check.py"],json.loads(files["source-check-inverse-v5.json"]),4)',
  'inverse(files["basis-source-check-v4.py"],files["basis-source-check-v5.py"],json.loads(files["source-check-inverse-v5.json"]),4)')):
 source_edits.append(e(before,after))
anchor='    original_driver=files["basis-driver-v4.py"].decode();current_driver=files["driver.py"].decode()\n'
add='''    paired_rule=json.loads(files["paired-inverse-joint3471.json"])
    original_pair=files["basis-paired-admission3432.py"];new_pair=files["paired_admission.py"];append=paired_rule["append"].encode()
    need(pin(original_pair)==paired_rule["original"] and pin(new_pair)==paired_rule["derived"] and pin(append)==paired_rule["append_pin"] and
         new_pair==original_pair+append and paired_rule["complete_original_reader_prefix"] is True and
         paired_rule["complete_original_reader_executed"] is True and paired_rule["old_numerical_qualification_transferred"] is False,
         "entire original3432 reader retained and really invoked before current3471")
    basis=original_pair.decode();block=basis[basis.index('    partition_dir = paired / "partition"'):basis.index("    # Bind the actual outer resource controller")]
    current_block=block
    need(len(paired_rule["native_product_gate_edits"])==11 and pin(block.encode())==paired_rule["original_native_product_gate"],
         "all original complete compiler/linker/product/stack/process predicates")
    for edit in paired_rule["native_product_gate_edits"]:
        need(current_block.count(edit["before"])==edit["count"],"whole paired gate forward cardinality")
        current_block=current_block.replace(edit["before"],edit["after"])
    back=current_block
    for edit in reversed(paired_rule["native_product_gate_edits"]):
        need(back.count(edit["after"])==edit["count"],"whole paired gate inverse cardinality")
        back=back.replace(edit["after"],edit["before"])
    need(back==block and pin(current_block.encode())==paired_rule["derived_native_product_gate"] and
         append.decode().count(current_block.rstrip())==1 and paired_rule["whole_native_product_gate_inverse"] is True and
         paired_rule["whole_original_physical_helpers"] is True and
         paired_rule["original3432_phase_budget_seconds"]==2400 and paired_rule["current3471_actual_original_phase_budget_seconds"]==1200 and
         paired_rule["both_original_resource_and_process_contracts_preserved"] is True,
         "whole original gates restored with exact distinct actual producer budgets")
    inverse(files["basis-ownership-source3432.py"],files["ownership_source.py"],json.loads(files["ownership-source-inverse-joint3471.json"]),2)
    inverse(files["basis-protocol-contract3432.py"],files["protocol_contract.py"],json.loads(files["protocol-contract-inverse-joint3471.json"]),5)
    inverse(files["basis-run3432.py"],files["run.py"],json.loads(files["run-inverse-joint3471.json"]),2)
    inverse(files["basis-source-check-v5.py"],files["source_check.py"],json.loads(files["source-check-inverse-joint3471.json"]),7)
    need(functions(files["protocol_contract.py"])["predict"]==functions(files["basis-protocol-contract3432.py"])["predict"],
         "entire original pre-backward graph prediction unchanged")
    config=json.loads(files["config.json"])
    need(config["source"]==dict(bytes=11316532,sha256="5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f") and
         config["native"]==dict(bytes=12734464,sha256="06c37b7cd5300cbd17e0b13b734ee9f2d98c6b367a11b93a650c093fbd745f6f") and
         config["pair"]==dict(bytes=35298,sha256="5587640030643d50ce8296951293ea7dc0ce2443c13477ba2d9b62b3c18770e5") and
         config["aggregate"]=="/tmp/HeptaTorch-joint-training3471-H-v1/source-v1/aggregate.hepta" and
         config["paired"]=="/tmp/HeptaTorch-joint-training3471-H-v1/native-sampled-v1" and
         config["binary"]==config["paired"]+"/build/native-first/heptatorch" and
         config["full_case_count"]==203 and config["full_rejection_count"]==12 and config["no_reference_values_consumed_by_native_observer"] is True,
         "only the complete actual current3471 source/image/pair and unchanged whole population")
    import importlib.util
    sp=importlib.util.spec_from_file_location("ce_complete_joint_private_source_fixture",root/"private_source_bridge.py")
    private_module=importlib.util.module_from_spec(sp);sp.loader.exec_module(private_module)
    private_controls=private_module.verify_fixture()
    need(private_controls["complete_proof"]["current_closure_count"]==124 and
         private_controls["complete_proof"]["original_return_closure_count"]==109 and len(private_controls["negative_controls"])==6,
         "entire current private closure and unchanged complete original successful-return path")
    joint_controls=[]
    for name in ("private_source_bridge.py","complete-private-closure.json.gz.base64","paired-inverse-joint3471.json",
                 "joint3471-complete-physical-lock.json","config.json","basis-paired-admission3432.py"):
        broken=dict(files);broken[name]+=b"\\n"
        try:locked(broken)
        except ValueError:joint_controls.append(dict(name=name,complete_source_mutation_rejected=True))
        else:raise ValueError("corrupted current paired source admitted: "+name)
'''
source_edits.append(e(anchor,add+anchor))
source_edits.append(e('        graph_retention_controls=graph_controls,deterministic_original_watched_iterations=3,whole_original_driver_inverse=True,',
 '        graph_retention_controls=graph_controls,deterministic_original_watched_iterations=3,whole_original_driver_inverse=True,\n        joint_source_corruption_controls=joint_controls,private_source_bridge_controls=private_controls,whole_original_paired_reader_inverse=True,'))
derive("source_check.py","basis-source-check-v5.py","source-check-inverse-joint3471.json",source_edits)
index=json.loads(F.pop("source-index.json"));index["files"]={n:pin(raw) for n,raw in sorted(F.items())};F["source-index.json"]=dump(index)
for name,raw in F.items():
 if name.endswith(".py"):ast.parse(raw)
 (OUT/name).write_text(raw)
for name in ("driver.py","observer.py","owner_client.py","lifetime.py","memory.py","cases.json","protocol_owner_controls.py","pre-backward-owner-fixture-v4.json","resource.py","current_runtime_process.py"):
 assert F[name]==(OLD/name).read_text(),name
print(json.dumps(dict(files=len(F),sourcecheck=pin(F["source_check.py"]),driver=pin(F["driver.py"]),all_original_numeric_and_Owner_sources_unchanged=True)))
