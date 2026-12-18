"""Compare every original Tensor field exactly; no tolerance, float conversion, or expected-value computation."""
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
def need(v,m):
    if not v:raise ValueError(m)
def compare(reference,native,plan):
    need(reference["cases"]==native["cases"]==plan["expected_case_count"]==203,"all original203 cases present")
    need(reference["original_tensor_fields"]==plan["original_tensor_fields"]==list(FIELDS),"exact original fourteen-field order")
    need(len(reference["rows"])==len(native["rows"])==203 and len(native["rejections"])==len(plan["native_rejections"])==12,"entire frozen populations")
    differences=[];snapshots=fields=0
    def eq(path,expected,actual):
        if expected!=actual or type(expected)!=type(actual):differences.append(dict(path=path,reference=expected,native=actual))
    def snap(path,expected,actual):
        nonlocal snapshots,fields
        if expected is None or actual is None:
            eq(path,expected,actual);return
        if type(expected) is not dict or type(actual) is not dict:
            eq(path,expected,actual);return
        need(set(expected)==set(FIELDS),"every reference snapshot has all original fourteen fields")
        eq(path+"/native_field_population",sorted(set(FIELDS)|{"node_words"}),sorted(actual))
        snapshots+=1
        for field in FIELDS:
            fields+=1;eq(path+"/"+field,expected[field],actual.get(field))
        eq(path+"/complete_descriptor_word_count",84,len(actual.get("node_words",[])))
    def group(path,expected,actual,gradient=False):
        if type(expected) is not dict or type(actual) is not dict:
            eq(path,expected,actual);return
        eq(path+"/names",sorted(expected),sorted(actual))
        for name in expected:
            e,a=expected[name],actual.get(name);sub=path+"/"+name
            if not gradient:snap(sub,e,a)
            elif e is None or a is None:eq(sub,e,a)
            else:
                eq(sub+"/keys",["same_as_previous","snapshot"],sorted(a))
                eq(sub+"/same_as_previous",e["same_as_previous"],a.get("same_as_previous"));snap(sub+"/snapshot",e["snapshot"],a.get("snapshot"))
    failures=[]
    for spec,e,a in zip(plan["cases"],reference["rows"],native["rows"],strict=True):
        name=spec["name"];need(e["name"]==a["name"]==name and e["spec"]==a["spec"]==spec,"same entire original declared case")
        need(e["status"]=="PASS_COMPLETE_REFERENCE_OBSERVATION","actual complete reference case")
        if a["status"]!="PASS_COMPLETE_OBSERVATION_ONLY":failures.append(dict(name=name,error=a.get("error"),contract_failures=a.get("contract_failures"),cycles=len(a["cycles"]),frames=a["frames"]))
        eq(name+"/snapshot_count",e["snapshot_count"],a["snapshot_count"])
        eq(name+"/forward_exception",bool(e["forward_exception"]),bool(a["forward_exception"]))
        eq(name+"/after_free_exception",bool(e["after_free_exception"]),bool(a["after_free_exception"]))
        for key in ("inputs_before_forward","forward","held","inputs_after"):group(name+"/"+key,e.get(key,{}),a.get(key,{}))
        for key in ("gradients_before_backward","after_error_gradients"):group(name+"/"+key,e.get(key,{}),a.get(key,{}),gradient=True)
        if "seed_after" in e or "seed_after" in a:snap(name+"/seed_after",e.get("seed_after"),a.get("seed_after"))
        eq(name+"/cycle_count",len(e["cycles"]),len(a["cycles"]))
        for index,ec in enumerate(e["cycles"]):
            if index>=len(a["cycles"]):continue
            ac=a["cycles"][index];path=name+"/cycle/"+str(index)
            eq(path+"/index",ec["index"],ac["index"]);eq(path+"/exception",bool(ec["exception"]),bool(ac["exception"]))
            group(path+"/gradients",ec["gradients"],ac.get("gradients",{}),gradient=True)
    rejects=[]
    for spec,row in zip(plan["native_rejections"],native["rejections"],strict=True):
        need(row["name"]==spec["name"] and row["spec"]==spec,"all original malformed-wire cases")
        if row["status"]!="PASS_COMPLETE_REJECTION_AND_OWNER_ROLLBACK":rejects.append(dict(name=row["name"],error=row.get("error")))
    eq("whole_snapshot_population",reference["snapshots"],native["snapshots"])
    eq("whole_backward_cycle_population",reference["cycles"],native["backward_cycles"])
    need(reference["snapshots"]==2667 and reference["cycles"]==387,"full frozen actual reference population")
    return dict(schema="heptatorch.class-index-ce.original-fourteen-field-comparison.v1",
        status="PASS_ALL_ORIGINAL_FIELDS_AND_NATIVE_CONTRACTS" if not differences+failures+rejects else "FAIL_ORIGINAL_FIELDS_OR_NATIVE_CONTRACTS",
        cases=203,rejection_cases=12,reference_snapshots=2667,reference_cycles=387,compared_snapshots=snapshots,compared_fields=fields,
        differences=differences,failed_native_cases=failures,failed_native_rejections=rejects,
        all_fourteen_fields=FIELDS,numerical_tolerance_used=False,NaN_payloads_normalized=False,signed_zero_normalized=False,
        host_expected_numeric_values_computed=False,Torch_executed=False,native_executed=False,complete_physical_replay_separately_required=True)
