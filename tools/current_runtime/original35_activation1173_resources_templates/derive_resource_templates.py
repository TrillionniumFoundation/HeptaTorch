from pathlib import Path
import ast,hashlib,json
P=Path(__file__).resolve().parent
allproof={}
def sha(b):return hashlib.sha256(b).hexdigest()
def derive(name,original,changes):
 raw=(P/original).read_bytes();text=raw.decode();edits=[]
 for label,before,after,count in changes:
  assert text.count(before)==count,(name,label,text.count(before),count)
  text=text.replace(before,after,count);edits.append(dict(label=label,before=before,after=after,count=count))
 out=text.encode();ast.parse(out);back=text
 for e in reversed(edits):
  assert back.count(e['after'])==e['count'],(name,e['label'],'inverse')
  back=back.replace(e['after'],e['before'],e['count'])
 assert back.encode()==raw
 with (P/name).open('xb') as f:f.write(out)
 allproof[name]=dict(original=original,before_sha256=sha(raw),after_sha256=sha(out),edits=edits,whole_file_inverse_exact=True,template_requires_real_cold_and206_baseline=True)
 return text

insertion='''    before = method(raw, "r3_driver")
    old_call = "resource7_budget_proof(functions,budget,c,state,nodes)"
    new_call = "resource7_budget_proof(functions,budget,c,state,nodes,root,q)"
    need(before.count(old_call) == 2, "only source-hook call and its complete recipe inverse")
    replace_method("r3_driver", before.replace(old_call, new_call, 2))

'''
old_new='''    new = (
        "            require(sha(body)==wrapper_pin, 'reviewed actual outer wrapper changed: '+name)\\n"
        "            proof_only_alias, specialization = self.resource_marker.r3_alias(\\n"
        "                parsed, alias, alias_pin, case, state, nodes)\\n"
        "            original = proof_only_alias.replace(('fn '+alias+'(').encode(),('fn '+name+'(').encode(),1)\\n"
    )'''
new_new='''    new = (
        "            outer_relation = self.resource_marker.r3_outer(parsed, name, wrapper_pin)\\n"
        "            proof_only_alias, specialization = self.resource_marker.r3_alias(\\n"
        "                parsed, alias, alias_pin, case, state, nodes, root, root_tensor)\\n"
        "            original = proof_only_alias.replace(('fn '+alias+'(').encode(),('fn '+name+'(').encode(),1)\\n"
    )'''
old='''    after = before.replace(old, new, 1)
    old = "                alias=alias,alias_sha256=alias_pin,exact_function_name_inverse=True)\\n"
'''
new='''    after = before.replace(old, new, 1)
    signature = "def r3_budget_proof(self, parsed, budget, case, state, nodes):"
    need(after.count(signature) == 1, "one original resource source-admission signature")
    after = after.replace(signature, "def r3_budget_proof(self, parsed, budget, case, state, nodes, root, root_tensor):", 1)
    old = "                alias=alias,alias_sha256=alias_pin,exact_function_name_inverse=True)\\n"
'''
extra='''    old_description = (
        "                row.update(relation='original marker executes first; op3-only new marker is unreachable for actual op0/op44 nodes',\\n"
        "                    extra_scan_writes_or_allocations_on_actual_path=False)\\n"
    )
    new_description = (
        "                row.update(relation='complete previous marker executes first; actual covered nonempty targets remain one through the added merge',\\n"
        "                    complete_outer_wrapper_source_relation=outer_relation,\\n"
        "                    extra_scan_has_no_allocations_on_actual_path=True,\\n"
        "                    extra_scan_success_net_owner_bytes_unchanged=True,\\n"
        "                    conditional_on_actual_original_marker_success=True)\\n"
    )
    need(after.count(old_description) == 1, "one original marker source-relation description")
    after = after.replace(old_description, new_description, 1)
'''
derive('patch_adapter1173.template.py','original-patch_adapter.py',[
 ('actual base adapter must await fresh206 inverse','b266ce2263b1f24ee3f80f14da8c31ff107cc45c783e966e28e037c3a66d5b9d','__ACTUAL1173_BASE_ADAPTER_REQUIRED__',1),
 ('actual source identity description','actual1009','actual1173',2),
 ('bind actual original R3 request operands','    before = method(raw, "r3_budget_proof")\n',insertion+'    before = method(raw, "r3_budget_proof")\n',1),
 ('full nested outer-wrapper source proof',old_new,new_new,1),
 ('receive original root and public Tensor request',old,new,1),
 ('correct complete added merge relation','    replace_method("r3_budget_proof", after)\n',extra+'    replace_method("r3_budget_proof", after)\n',1),
 ('declare only new source-hook derivation','"Adapter", "Adapter.__init__", "Adapter.backward_driver", "Adapter.r3_budget_proof", "Adapter.finish",','"Adapter", "Adapter.__init__", "Adapter.backward_driver", "Adapter.r3_driver", "Adapter.r3_budget_proof", "Adapter.finish",',1)
])
load_new='''    added_controls = load(HERE / "marker_controls.py", "resource7_additional_marker_controls", contract["inputs"]["marker_controls.py"])
    physical_controls = load(HERE / "physical_controls.py", "resource7_same_owner_controls", contract["inputs"]["physical_controls.py"])
'''
run_new='''    complete_marker_composition = marker.verify_source(actual_functions, historical_functions)
    added_source_controls = added_controls.run(marker, actual_functions, historical_functions)
    actual_owner_control_source = base_inputs.bind(ROOT / "tests/differentiable_view_preserve_resource_review/owner_state.py",
        "e6459b9545b416a95a42b894094754d617c9b6abf5c20c4e4693fc2351674fb1")
    added_physical_controls = physical_controls.run(marker, actual_owner_control_source)
'''
derive('prepare_resources1173.template.py','original-prepare.py',[
 ('actual source description','actual1009','actual1173',2),
 ('actual full function count','baseline["functions"] == 1009','baseline["functions"] == 1173',1),
 ('actual physical unit count','baseline["units"] == 21','baseline["units"] == 24',1),
 ('additional original-domain and full physical Owner refusals','    common = load(ROOT / "tools/current_runtime/successor_admission/profile.py", "resource7_preparation_inputs", PROFILE)\n',load_new+'    common = load(ROOT / "tools/current_runtime/successor_admission/profile.py", "resource7_preparation_inputs", PROFILE)\n',1),
 ('same full actual source and actual request-bound Owner','    base_domain = runtime.resource_original_domain(base_inputs.bind)\n',run_new+'    base_domain = runtime.resource_original_domain(base_inputs.bind)\n',1),
 ('report added source evidence separately from original10','        source_refusal_controls=source_controls, final_inputs=final_inputs.records,\n','        source_refusal_controls=source_controls, additional_marker_source_controls=added_source_controls,\n        same_owner_physical_controls=added_physical_controls, complete_marker_source_composition=complete_marker_composition,\n        final_inputs=final_inputs.records,\n',1)
])
with (P/'resource-template-derivations.json').open('x') as f:f.write(json.dumps(allproof,sort_keys=True,indent=2)+'\n')
assert allproof['patch_adapter1173.template.py']['after_sha256']=='2354d425d1ea004e5e62a605c26efadecdfae1bec990f406a2419ac7b07e9de8'
assert allproof['prepare_resources1173.template.py']['after_sha256']=='f6457bc209b03d5bb9e8b93ffbbbd049e6628a226fecb63c44ebff010fcb789d'
print(json.dumps({k:dict(bytes=(P/k).stat().st_size,sha256=v['after_sha256'],edits=len(v['edits'])) for k,v in allproof.items()}))
