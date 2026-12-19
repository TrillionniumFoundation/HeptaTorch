"""Compare every original Tensor field exactly; no tolerance, float conversion, or expected-value computation."""
FULL_FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","retains_grad","logical_hex")
def need(v,m):
    if not v:raise ValueError(m)
def compare(reference,native,plan):
    need(reference["cases"]==native["cases"]==plan["expected_case_count"]==96,"all frozen normal96 cases present")
    need(reference["original_tensor_fields"]==plan["original_tensor_fields"]==list(FULL_FIELDS),"exact original fourteen-field order")
    need(len(reference["rows"])==len(native["rows"])==96 and native["rejection_cases"]==0 and native["rejections"]==[] and not plan.get("native_rejections",[]),"entire separately frozen normal96 population")
    differences=[];snapshots=fields=0
    def eq(path,expected,actual):
        if expected!=actual or type(expected)!=type(actual):differences.append(dict(path=path,reference=expected,native=actual))
    def snap(path,expected,actual):
        nonlocal snapshots,fields
        if expected is None or actual is None:
            eq(path,expected,actual);return
        if type(expected) is not dict or type(actual) is not dict:
            eq(path,expected,actual);return
        need(set(expected)==set(FULL_FIELDS),"every reference snapshot retains all original fourteen fields")
        eq(path+"/public_field_population",sorted(FIELDS),sorted(actual))
        snapshots+=1
        for field in FIELDS:
            fields+=1;eq(path+"/"+field,expected[field],actual.get(field))
        # Only exposed public fields are compared; the original private qualification remains open.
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
        if a["status"]!="PASS_PUBLIC_NATIVE_OBSERVATION":failures.append(dict(name=name,error=a.get("error"),contract_failures=a.get("contract_failures"),cycles=len(a["cycles"]),frames=a["frames"]))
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
    # The unchanged original203/12 matrix remains a separate regression; this plan declares zero new error-lifecycle cases.
    need(native["rejections"]==[] and not plan.get("native_rejections",[]),"no undeclared rejection population")
    eq("whole_snapshot_population",reference["snapshots"],native["snapshots"])
    eq("whole_backward_cycle_population",reference["cycles"],native["backward_cycles"])
    need(reference["snapshots"]==1602 and reference["cycles"]==192,"full frozen actual reference population")
    return dict(schema="heptatorch.class-index-weighted.saved3595-public96-twelve-field-comparison.v1",
        status="PASS_ALL_PUBLIC_WEIGHTED96_FIELDS" if not differences+failures+rejects else "FAIL_PUBLIC_WEIGHTED96_FIELDS",
        cases=96,rejection_cases=0,reference_snapshots=1602,reference_cycles=192,compared_snapshots=snapshots,compared_fields=fields,
        differences=differences,failed_native_cases=failures,failed_native_rejections=rejects,
        all_twelve_public_fields=FIELDS,original_fourteen_field_qualification=False,numerical_tolerance_used=False,NaN_payloads_normalized=False,signed_zero_normalized=False,
        host_expected_numeric_values_computed=False,Torch_executed=False,native_executed=False,complete_public_traffic_replay_separately_required=True)
