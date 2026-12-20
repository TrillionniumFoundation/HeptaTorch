function autograd3908CheckerEdits(P,T,ordinary){
 const begin=ordinary.indexOf('    public_root = package / "heptatorch"\n');
 const end=ordinary.indexOf('    api = c.whole(package / "heptatorch/tensors.py")[0]\n');
 if(begin<0||end<=begin)throw Error("complete current3908 dynamic helper block");
 return [
 ['tensor_f32_autograd_main3777_v1.json','tensor_f32_autograd_main3908_v1.json',true],
 ['len(spec["helper_sources"]) == 5','len(spec["helper_sources"]) == 9'],
 ['{"current", "catalog", "client", "protocol", "journal"}','{"current", "catalog", "client", "protocol", "journal",\n               "relocation_reader", "relocation_common", "native_contract", "source_plan"}'],
 ['"four original helpers and one complete source-bound journal"','"fixed public3908 launcher and all nine complete helper sources"'],
 ['b"current.verify_completed(SimpleNamespace(profile=selected, output=build))" in api','b"current.verify_completed(SimpleNamespace(profile=selected, output=build," in api\n           and b\'repository=_HERE / "_tensor_sources")\' in api\n           and b\'self._proof["actual_ELF_relocation_rows_per_cold"] == 32732\' in api'],
 ['spec["profile"] == "main3777-f32-autograd-v1"','spec["profile"] == "main3908-f32-autograd-v1"'],
 ['    derivations = c.decode(c.whole(ROOT / "'+P+'/source-derivations.json")[0])',
 '    current_api = api\n    current_tree = tree\n    binder = c.module(HERE / "source_lineage.py", "public_autograd3908_complete_lineage",\n        contract["production_files"]["'+T+'/source_lineage.py"])\n    lineage_proof = binder.bind(c, ROOT, package, contract, abi, api, spec)\n    derivations = lineage_proof["parent"]\n    integration = lineage_proof["integration"]\n    historical_abi = lineage_proof["original_abi"]\n    historical_profile_raw = lineage_proof["original_profile"].encode("utf-8")\n    # Replay the original21-source and journal gates on their exact complete before-images.\n    # source_lineage already bound each before-image to the current production file.\n    api = lineage_proof["original_api"].encode("utf-8")\n    tree = ast.parse(api)'],
 ['expected_bodies = {row["name"]: row["body"] for row in abi["complete_selected_functions"]}','expected_bodies = {row["name"]: row["body"] for row in historical_abi["complete_selected_functions"]}'],
 ['route = abi["canonical_matmul_route"]','route = historical_abi["canonical_matmul_route"]'],
 ['route["source"] == contract["source"]','route["source"] == historical_abi["source"]'],
 ['body_rows = {row["name"]: row for row in abi["complete_selected_functions"]}','body_rows = {row["name"]: row for row in historical_abi["complete_selected_functions"]}'],
 ['len(body_rows) == len(abi["complete_selected_functions"])','len(body_rows) == len(historical_abi["complete_selected_functions"])'],
 ['and c.whole(ROOT / path)[0] == current.encode("utf-8"),','and integration["complete_file_rebindings"][path]["complete_parent"] == current\n               and c.whole(ROOT / integration["complete_file_rebindings"][path]["path"])[0] ==\n                   integration["complete_file_rebindings"][path]["complete_current"].encode("utf-8"),'],
 ['journal_composition["current_profile"] == c.identity(\n               c.whole(package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json")[0])','journal_composition["current_profile"] == c.identity(historical_profile_raw)'],
 ['derivations["complete_current_profile"].encode("utf-8") ==\n               c.whole(package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json")[0]','derivations["complete_current_profile"].encode("utf-8") == historical_profile_raw'],
 ['complete_current_selected_interfaces=selected, complete_inputs=inputs,','complete_current_selected_interfaces=selected, complete_inputs=inputs,\n        complete_original_lineage_and_current3908_binding=lineage_proof["admission"],\n        complete_original_numerical_Runtime_retained=True,\n        source_lineage_actual_Tensor_execution=False,'],
 ['    api = c.whole(package / "heptatorch/tensors.py")[0]\n',ordinary.slice(begin,end)+'    api = c.whole(package / "heptatorch/tensors.py")[0]\n']
 ];
}