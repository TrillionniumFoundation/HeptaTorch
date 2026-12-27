ra=authority(q["reference_authority"]);assert ra["timeout_seconds"]==300 and ra["memory_max_bytes"]==4294967296
assert ra["args"]==["-I","-S","-B",q["reference_controller"]["path"]]
ref=json.loads(read(q["reference"]));assert ref["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"
assert ref["controller"]==q["reference_controller"]and ref["common"]==q["common"]and ref["plan"]==q["plan"]
assert len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values())and not ref["native_executed"]
plan=json.loads(read(q["plan"]));expected=json.loads(read(ref["observations"]))
assert len(plan["cases"])==len(expected)==plan["counts"]["cases"]==3043
assert [r["case_id"]for r in expected]==[c["id"]for c in plan["cases"]]==list(range(3043))
population=json.loads(read(q["half_subset_population"]))
selected_cases=[c for c in plan["cases"]if c["source"]in("float16","bfloat16")and len(c["base_shape"])<=4 and c["requires_grad"]is True]
selected_ids=[c["id"]for c in selected_cases]
assert len(selected_cases)==318 and selected_ids==population["original_case_ids"]
assert population["parent_plan"]==q["plan"]and population["parent_reference_report"]==q["reference"]
selected_expected=[expected[i]for i in selected_ids]
assert [r["case_id"]for r in selected_expected]==selected_ids
assert pin(enc(selected_cases))==population["selected_cases_identity"]and pin(enc(selected_expected))==population["selected_reference_identity"]
assert all(r["kind"]=="value"for r in selected_expected)
