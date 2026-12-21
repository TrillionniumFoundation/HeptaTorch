"""Actual finite nonzero F64 opcode17 view observations, independent of scalar61.

Tensor arithmetic runs exclusively in the supplied native Runtime or fixed
Torch backend. No host arithmetic supplies forward or backward expectations.
The scalar61 population, inline constructor and all original gates stay fixed.
"""
import hashlib
import json
import types

POPULATION = json.loads("{\"schema\":\"heptatorch.f64-view.nonzero-five.population.v1\",\"fixed_Torch_git_commit\":\"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e\",\"case_count\":5,\"comparisons\":10,\"cases\":[{\"ordinal\":0,\"id\":\"scalar-to-one-independent-target-none-nonzero\",\"root\":{\"shape\":[],\"words\":[\"4000000000000000\"],\"requires_grad\":true},\"view_shape\":[1],\"clone_before_view\":false,\"reduction\":\"none\",\"public_entry\":\"runtime\",\"target\":{\"shape\":[1],\"words\":[\"bff0000000000000\"],\"requires_grad\":true},\"seed\":{\"shape\":[1],\"words\":[\"bfe8000000000000\"],\"requires_grad\":false},\"input\":{\"shape\":[1],\"words\":[\"4000000000000000\"],\"requires_grad\":true},\"retain_view_gradient\":true,\"retain_clone_gradient\":false,\"retain_output_gradient\":true,\"expected_outcome\":\"observe_forward_and_backward\",\"actual_reference_result_included\":false,\"actual_native_result_included\":false},{\"ordinal\":1,\"id\":\"scalar-to-scalar-view-broadcast-three-none-nonzero\",\"root\":{\"shape\":[],\"words\":[\"3ff8000000000000\"],\"requires_grad\":true},\"view_shape\":[],\"clone_before_view\":false,\"reduction\":\"none\",\"public_entry\":\"module\",\"target\":{\"shape\":[3],\"words\":[\"3fe0000000000000\",\"c000000000000000\",\"4010000000000000\"],\"requires_grad\":true},\"seed\":{\"shape\":[3],\"words\":[\"3ff4000000000000\",\"bfe0000000000000\",\"4000000000000000\"],\"requires_grad\":false},\"input\":{\"shape\":[],\"words\":[\"3ff8000000000000\"],\"requires_grad\":true},\"retain_view_gradient\":true,\"retain_clone_gradient\":false,\"retain_output_gradient\":true,\"expected_outcome\":\"observe_forward_and_backward\",\"actual_reference_result_included\":false,\"actual_native_result_included\":false},{\"ordinal\":2,\"id\":\"four-to-two-by-two-mean-nonzero\",\"root\":{\"shape\":[4],\"words\":[\"3ff0000000000000\",\"c000000000000000\",\"4008000000000000\",\"3fe0000000000000\"],\"requires_grad\":true},\"view_shape\":[2,2],\"clone_before_view\":false,\"reduction\":\"mean\",\"public_entry\":\"runtime\",\"target\":{\"shape\":[2,2],\"words\":[\"0000000000000000\",\"3ff0000000000000\",\"bff0000000000000\",\"4000000000000000\"],\"requires_grad\":true},\"seed\":{\"shape\":[],\"words\":[\"bfe8000000000000\"],\"requires_grad\":false},\"input\":{\"shape\":[2,2],\"words\":[\"3ff0000000000000\",\"c000000000000000\",\"4008000000000000\",\"3fe0000000000000\"],\"requires_grad\":true},\"retain_view_gradient\":true,\"retain_clone_gradient\":false,\"retain_output_gradient\":true,\"expected_outcome\":\"observe_forward_and_backward\",\"actual_reference_result_included\":false,\"actual_native_result_included\":false},{\"ordinal\":3,\"id\":\"clone17-four-to-two-by-two-sum-nonzero\",\"root\":{\"shape\":[4],\"words\":[\"bff0000000000000\",\"4000000000000000\",\"3fd0000000000000\",\"4008000000000000\"],\"requires_grad\":true},\"view_shape\":[2,2],\"clone_before_view\":true,\"reduction\":\"sum\",\"public_entry\":\"module\",\"target\":{\"shape\":[2,2],\"words\":[\"3ff0000000000000\",\"bff0000000000000\",\"4000000000000000\",\"bfe0000000000000\"],\"requires_grad\":true},\"seed\":{\"shape\":[],\"words\":[\"3ff4000000000000\"],\"requires_grad\":false},\"input\":{\"shape\":[2,2],\"words\":[\"bff0000000000000\",\"4000000000000000\",\"3fd0000000000000\",\"4008000000000000\"],\"requires_grad\":true},\"retain_view_gradient\":true,\"retain_clone_gradient\":true,\"retain_output_gradient\":true,\"expected_outcome\":\"observe_forward_and_backward\",\"actual_reference_result_included\":false,\"actual_native_result_included\":false},{\"ordinal\":4,\"id\":\"empty-zero-to-two-by-zero-sum\",\"root\":{\"shape\":[0],\"words\":[],\"requires_grad\":true},\"view_shape\":[2,0],\"clone_before_view\":false,\"reduction\":\"sum\",\"public_entry\":\"runtime\",\"target\":{\"shape\":[2,0],\"words\":[],\"requires_grad\":true},\"seed\":{\"shape\":[],\"words\":[\"bff4000000000000\"],\"requires_grad\":false},\"input\":{\"shape\":[2,0],\"words\":[],\"requires_grad\":true},\"retain_view_gradient\":true,\"retain_clone_gradient\":false,\"retain_output_gradient\":true,\"expected_outcome\":\"observe_forward_and_backward\",\"actual_reference_result_included\":false,\"actual_native_result_included\":false}],\"counts\":{\"reference_cases\":5,\"native_per_cold\":5,\"comparisons\":10,\"processes\":3,\"view_calls_per_cold\":5,\"clone_calls_per_cold\":1,\"MSE_calls_per_cold\":5,\"backward_calls_per_cold\":5,\"retain_calls_per_cold\":11},\"actual_reference_results_included\":false,\"actual_native_results_included\":false,\"old_populations_replaced\":false,\"scope\":\"Finite independent nonzero opcode17 view gradients; no full PyTorch derivative claim.\",\"excluded_boundary\":\"Shared-view multiple-loss repeated backward and arbitrary noncontiguous view differentiation remain separate.\"}")
POPULATION_CANONICAL_SHA256 = "6b488919a0e1982a0c883b124b33544a65b1525828660cb6f20c6b76252a0122"
COUNTS = POPULATION["counts"]


def check_population(value):
    raw=json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("ascii")
    if hashlib.sha256(raw).hexdigest()!=POPULATION_CANONICAL_SHA256 or value!=POPULATION:
        raise ValueError("complete fixed five-case nonzero-view population")
    return value["cases"]


def _call(backend,backend_name,row,key,callback):
    if backend_name!="native":
        return callback()
    runtime=backend.runtime
    first=runtime._session.frames+1
    try:
        return callback()
    finally:
        row[key]=dict(owner_root=str(runtime._journal),first_frame=first,
                      last_frame=runtime._session.frames)


def _snap(backend,row,key,values):
    row[key]={}
    for name,value in values.items():
        row[key][name]=backend.observe(value)


def _retain(backend,backend_name,row,role,value):
    record=dict(role=role,returned=False)
    row["complete_retain_operations"].append(record)
    record["complete_before"]=backend.observe(value)
    _call(backend,backend_name,record,"complete_native_retain_window",value.retain_grad)
    record["returned"]=True


def _scenario(prepared):
    S=prepared.modules["scenario"]
    def collect(factory,population,provenance,retained,backend_name):
        S.need(type(retained) is dict and not retained,"fresh whole finite-view retention")
        retained.update(status="ENTERED",primary_present=False,secondary=[],cleanup=[],
                        complete_observations=[],progress={},complete_result=None)
        backend=primary=None
        try:
            cases=check_population(population)
            for case in cases:
                row=dict(ordinal=case["ordinal"],id=case["id"],reduction=case["reduction"],
                    public_entry=case["public_entry"],status="ENTERED",complete_retain_operations=[])
                retained["complete_observations"].append(row)
                progress=dict(ordinal=case["ordinal"],phase="BEFORE_BACKEND",row=row)
                retained["progress"]=progress
                backend=factory()
                row["default_before"]=backend.default()
                progress["phase"]="BEFORE_ROOT"
                root=backend.tensor(case["root"])
                row["complete_root_before_construction"]=backend.observe(root)
                source=root
                row["complete_clone"]=None
                if case["clone_before_view"]:
                    clone=dict(complete_before=backend.observe(root),returned=False)
                    row["complete_clone"]=clone
                    progress["phase"]="BEFORE_CLONE17"
                    source=_call(backend,backend_name,clone,"complete_native_clone_window",
                                 lambda:backend.clone(root))
                    clone["returned"]=True
                    clone["complete_after"]=backend.observe(source)
                    clone["complete_root_after"]=backend.observe(root)
                row["complete_source_before_view"]=backend.observe(source)
                progress["phase"]="BEFORE_VIEW17"
                view=_call(backend,backend_name,row,"complete_native_view_window",
                           lambda:backend.view(source,case["view_shape"]))
                row["complete_view_after_construction"]=backend.observe(view)
                row["complete_source_after_view"]=backend.observe(source)
                row["complete_root_after_construction"]=backend.observe(root)
                row["aliases"]=dict(source_is_root=source is root,view_is_source=view is source,
                    root_source_same_storage=backend.same_storage(root,source),
                    source_view_same_storage=backend.same_storage(source,view),
                    root_view_same_storage=backend.same_storage(root,view))
                S.need(row["aliases"]==dict(source_is_root=not case["clone_before_view"],
                    view_is_source=False,root_source_same_storage=not case["clone_before_view"],
                    source_view_same_storage=True,root_view_same_storage=not case["clone_before_view"]),
                    "actual clone independence and exact source/view Storage alias")
                S.need(S.source_snapshot_without_frame(row["complete_root_before_construction"])==
                       S.source_snapshot_without_frame(row["complete_root_after_construction"])
                       and S.source_snapshot_without_frame(row["complete_source_before_view"])==
                       S.source_snapshot_without_frame(row["complete_source_after_view"]),
                       "view construction preserves complete root/source data and Version")
                v=row["complete_view_after_construction"]
                S.need(v["dtype"]=="torch.float64" and v["shape"]==case["view_shape"]
                       and v["words"]==case["root"]["words"] and v["requires_grad"] is True
                       and v["is_leaf"] is False
                       and v["version_decimal"]==row["complete_source_before_view"]["version_decimal"],
                       "actual tracked F64 view geometry, data and observed Version")
                progress["phase"]="BEFORE_TARGET"
                target=backend.tensor(case["target"])
                row["view_target_same_storage"]=backend.same_storage(view,target)
                S.need(row["view_target_same_storage"] is False,
                       "different independently allocated target, including empty Storage")
                progress["phase"]="BEFORE_RETAIN_VIEW"
                _retain(backend,backend_name,row,"view",view)
                if case["clone_before_view"]:
                    progress["phase"]="BEFORE_RETAIN_CLONE"
                    _retain(backend,backend_name,row,"clone",source)
                progress["phase"]="BEFORE_MSE"
                S._snap_pair(backend,row,"complete_before",view,target)
                output=S._mse_with_warnings(backend,case,row,view,target)
                row["forward"]=backend.observe(output)
                S._snap_pair(backend,row,"complete_after",view,target)
                for role in ("input","target"):
                    S.need(S.source_snapshot_without_frame(row["complete_before"][role])==
                           S.source_snapshot_without_frame(row["complete_after"][role]),
                           "actual forward preserves all source words/layout/Version")
                wanted_shape=(case["target"]["shape"] if not case["view_shape"]
                              else case["view_shape"]) if case["reduction"]=="none" else []
                S.need(row["forward"]["shape"]==wanted_shape
                       and row["forward"]["dtype"]=="torch.float64"
                       and row["forward"]["requires_grad"] is True,"exact tracked reduction output")
                progress["phase"]="BEFORE_RETAIN_OUTPUT"
                _retain(backend,backend_name,row,"output",output)
                progress["phase"]="BEFORE_SEED"
                seed=backend.tensor(case["seed"])
                row["backward_root"]=backend.observe(output)
                row["seed"]=backend.observe(seed)
                progress["phase"]="BEFORE_BACKWARD"
                row["backward_error"]=None
                try:
                    backend.backward(output,seed,row)
                except BaseException as error:
                    row["backward_error"]=backend.backward_error(error,row)
                    raise
                progress["phase"]="BACKWARD_RETURNED_BEFORE_COMPLETE_GRADIENTS"
                row["root_gradient"]=backend.grad(root)
                row["source_gradient"]=backend.grad(source)
                row["view_gradient"]=backend.grad(view)
                row["target_gradient"]=backend.grad(target)
                row["retained_output_gradient"]=backend.grad(output)
                _snap(backend,row,"complete_after_backward",
                      dict(root=root,source=source,view=view,target=target,output=output))
                row["default_after"]=backend.default()
                S.need(row["default_before"]==row["default_after"]=="torch.float32",
                       "unchanged original scalar default")
                row["status"]="OBSERVED_COMPLETE_VIEW_FORWARD_BACKWARD"
                progress["phase"]="BEFORE_CLEANUP"
                closing,backend=backend,None
                cleanup=dict(ordinal=case["ordinal"],secondary=[])
                retained["cleanup"].append(cleanup)
                try:
                    cleanup["secondary"]=closing.close(None)
                except BaseException as error:
                    cleanup["secondary"]=list(getattr(closing,"cleanup_errors",[]))
                    cleanup["complete_cleanup_failure"]=S.error_record(error)
                    raise
                S.need(cleanup["secondary"]==[],"complete once-only original per-case cleanup")
                progress["phase"]="COMPLETE_CASE"
            result=dict(schema="heptatorch.f64-view.nonzero-five."+backend_name+"-observations.v1",
                status="COMPLETE_FINITE_VIEW_OBSERVATIONS_ONLY",complete=True,backend=backend_name,
                complete_population=population,complete_observations=retained["complete_observations"],
                cleanup=retained["cleanup"],fatal_error=None,
                complete_parent_environment_provenance=provenance,
                numeric_qualified=False,full_PyTorch_qualified=False,
                included_in_core61=False,old_populations_replaced=False)
            retained.update(status="COMPLETE",complete_result=result)
            return result
        except BaseException as error:
            primary=error
            retained.update(status="FAILED",primary_present=True,complete_primary=S.error_record(error))
            raise
        finally:
            if backend is not None:
                closing,backend=backend,None
                try:
                    retained["secondary"].extend(closing.close(primary))
                except BaseException as error:
                    retained["secondary"].extend(list(getattr(closing,"cleanup_errors",[])))
                    retained["secondary"].append(S.error_record(error))
                    if primary is not None:
                        try:
                            primary.add_note("view diagnostic cleanup also failed: "+repr(error))
                        except BaseException as note_error:
                            retained["secondary"].append(S.error_record(note_error))
                    else:
                        retained.update(status="FAILED_CLEANUP",primary_present=True,
                                        complete_primary=S.error_record(error))
                        raise
            if primary is not None:
                retained["complete_primary"]=S.error_record(primary)
    return types.SimpleNamespace(need=S.need,error_record=S.error_record,collect=collect,
                                 FIXED_GIT=S.FIXED_GIT)


def collect_native(prepared,api,runtime,provenance,binding,retained):
    bound=prepared._binding(binding)
    M=prepared.modules
    M["scenario"].need(runtime._proof["source"]==bound["source"]
        and runtime._proof["native"]==bound["native"]
        and runtime._spec["f64_mse_scalar_broadcast"]==bound["runtime_profile"],
        "actual separately admitted view image, never a pending declaration")
    return prepared._call(lambda keep:M["native_observer"].collect_native_scalar(
        api,runtime,POPULATION,provenance,M["base_native"],M["base_shared"],_scenario(prepared),
        keep,prepared.profile_template),retained)


def collect_reference(prepared,torch,provenance,retained,profile):
    M=prepared.modules
    def callback(keep):
        keep.update(observer={},profile={})
        def observe(t,p,v):
            return M["torch_reference"].collect_torch_scalar(t,p,v,M["base_reference"],
                M["base_shared"],_scenario(prepared),keep["observer"])
        return profile.collect_profiled_view(torch,POPULATION,provenance,observe,keep["profile"])
    return prepared._call(callback,retained)


def _terminal(prepared,value,backend):
    S=prepared.modules["scenario"]
    check_population(value["complete_population"])
    S.need(value["schema"]=="heptatorch.f64-view.nonzero-five."+backend+"-observations.v1"
        and value["status"]=="COMPLETE_FINITE_VIEW_OBSERVATIONS_ONLY"
        and value["complete"] is True and value["backend"]==backend
        and value["fatal_error"] is None and value["numeric_qualified"] is False
        and value["full_PyTorch_qualified"] is False and value["included_in_core61"] is False
        and value["old_populations_replaced"] is False,"complete finite actual observation")
    rows=value["complete_observations"]
    S.need(len(rows)==5 and [r["ordinal"] for r in rows]==list(range(5))
        and [r["id"] for r in rows]==[c["id"] for c in POPULATION["cases"]]
        and value["cleanup"]==[dict(ordinal=i,secondary=[]) for i in range(5)],
        "all exact cases and whole successful cleanup")
    for case,row in zip(POPULATION["cases"],rows):
        S.need(row["status"]=="OBSERVED_COMPLETE_VIEW_FORWARD_BACKWARD"
            and row["reduction"]==case["reduction"] and row["public_entry"]==case["public_entry"]
            and row["backward_error"] is None
            and row["default_before"]==row["default_after"]=="torch.float32"
            and row["view_target_same_storage"] is False,
            "whole successful finite result and original default")
        S.need(row["aliases"]==dict(source_is_root=not case["clone_before_view"],
            view_is_source=False,root_source_same_storage=not case["clone_before_view"],
            source_view_same_storage=True,root_view_same_storage=not case["clone_before_view"]),
            "exact observed alias topology")
        S.need(S.warning_projection(row["complete_forward_warnings"])==
            S.expected_size_warning(case["view_shape"],case["target"]["shape"]),
            "only the fixed differing-size UserWarning is locally captured")
        roles=["view"]+(["clone"] if case["clone_before_view"] else [])+["output"]
        S.need([r["role"] for r in row["complete_retain_operations"]]==roles
            and all(r["returned"] is True for r in row["complete_retain_operations"]),
            "every original retain call actually returned")
        shapes=dict(root_gradient=case["root"]["shape"],source_gradient=case["root"]["shape"],
            view_gradient=case["view_shape"],target_gradient=case["target"]["shape"],
            retained_output_gradient=row["forward"]["shape"])
        for role,shape in shapes.items():
            g=row[role]
            S.need(type(g) is dict and g["shape"]==shape and g["dtype"]=="torch.float64"
                and g["element_size"]==8,"complete F64 gradient of the original tensor shape")
        if backend=="reference" and case["ordinal"]<4:
            S.need(any(int(w,16)&0x7fffffffffffffff for w in row["root_gradient"]["words"])
                and any(int(w,16)&0x7fffffffffffffff for w in row["view_gradient"]["words"]),
                "the actual fixed reference confirms a nonzero root and view VJP")
        for role in ("input","target"):
            S.need(S.source_snapshot_without_frame(row["complete_before"][role])==
                S.source_snapshot_without_frame(row["complete_after"][role]),
                "complete sources remain fixed during forward")
        before=dict(root=row["complete_root_after_construction"],
                    source=row["complete_source_after_view"],
                    view=row["complete_after"]["input"],
                    target=row["complete_after"]["target"],output=row["forward"])
        for role,snapshot in before.items():
            S.need(S.source_snapshot_without_frame(snapshot)==
                   S.source_snapshot_without_frame(row["complete_after_backward"][role]),
                   "original tensor bytes/layout/Version preserved by backward")
    return rows


def _bind_operation(prepared,C,row,key,owners,opcode,arguments,before,after):
    R=prepared.modules["readback"]
    window=row[key]
    frames=R._interval(C,owners,window)
    C.need(all(f["status"]==0 for f in frames),"complete successful view/clone/retain window")
    selected=[(f,c,r) for f in frames for c,r in zip(f["commands"],f["records"]) if c[0]==opcode]
    C.need(len(selected)==1,"one exact native operation in the declared window")
    frame,command,response=selected[0]
    b=before["complete_native_wire"]
    C.need(b["owner_root"]==window["owner_root"]
        and b["query_last_frame"]<window["first_frame"],"complete bound source precedes operation")
    wanted=(opcode,int(b["tensor_identity"]),*arguments)
    wanted=wanted+(0,)*(8-len(wanted))
    C.need(tuple(command)==wanted and not response["payload"],"all original operation words")
    if after is None:
        C.need(response["value"]==1,"original retain93 acknowledgement")
    else:
        a=after["complete_native_wire"]
        C.need(a["owner_root"]==window["owner_root"]
            and a["query_first_frame"]>window["last_frame"]
            and response["value"]==int(a["tensor_identity"]),"actual returned capability and following snapshot")
    return dict(window=window,complete_command=list(wanted),
                request=frame["request"],response=frame["response"])


def read_native(prepared,C,inputs,J,W,owner_root,complete,binding):
    bound=prepared._binding(binding)
    M=prepared.modules
    rows=_terminal(prepared,complete,"native")
    C.need(complete["native_source"]==bound["source"] and complete["native_image"]==bound["native"]
        and complete["complete_scalar_broadcast_profile"]==bound["runtime_profile"],
        "this exact new admitted source/image/profile")
    owner=M["base_original_reader"].read_owner(C,inputs,J,W,owner_root,bound["native"],bound["source"])
    owners={owner["root"]:owner}
    snapshots=[]
    M["base_wire"]._walk(C,M["base_original_reader"],complete,owners,(),snapshots)
    C.need(snapshots,"all whole snapshots use the original Owner parser")
    views=[];clones=[];retains=[];mses=[];backwards=[]
    for case,row in zip(POPULATION["cases"],rows):
        views.append(_bind_operation(prepared,C,row,"complete_native_view_window",owners,17,
            (len(case["view_shape"]),*case["view_shape"]),
            row["complete_source_before_view"],row["complete_view_after_construction"]))
        clone=row["complete_clone"]
        if case["clone_before_view"]:
            C.need(type(clone) is dict and clone["returned"] is True,"whole clone precursor")
            clones.append(_bind_operation(prepared,C,clone,"complete_native_clone_window",owners,18,(),
                clone["complete_before"],clone["complete_after"]))
        else:
            C.need(clone is None,"no undeclared clone precursor")
        root=row["complete_root_after_construction"]["complete_native_metadata"]
        source=row["complete_source_after_view"]["complete_native_metadata"]
        view=row["complete_view_after_construction"]["complete_native_metadata"]
        target=row["complete_before"]["target"]["complete_native_metadata"]
        C.need(source["storage"]==view["storage"] and source["version_handle"]==view["version_handle"]
            and source["version"]==view["version"]
            and (root["storage"]==source["storage"]) is (not case["clone_before_view"])
            and (root["version_handle"]==source["version_handle"]) is (not case["clone_before_view"])
            and target["storage"]!=view["storage"] and target["version_handle"]!=view["version_handle"],
            "complete original typed Storage/Version identities prove the declared alias relationships")
        for r in row["complete_retain_operations"]:
            retains.append(_bind_operation(prepared,C,r,"complete_native_retain_window",owners,93,(),
                                           r["complete_before"],None))
        mses.append(M["readback"]._bind_mse(C,row,case["reduction"],owners))
        backwards.append(M["readback"]._bind_backward(C,M["base_original_reader"],row,owners,False))
    C.need((len(views),len(clones),len(retains),len(mses),len(backwards))==(5,1,11,5,5),
           "the complete finite native operation population")
    defaults=[]
    for ordinal,frame in enumerate(owner["rows"],1):
        for command,response in zip(frame["commands"],frame["records"]):
            if command[0] in (60080,60081):
                C.need(frame["status"]==0 and not response["payload"]
                    and (command[0]==60081 and response["value"]==0
                         or command[0]==60080 and command[1]==0 and response["value"]==1),
                    "all original scalar default operations remain F32")
                if command[0]==60081:
                    defaults.append(dict(frame=ordinal,request=frame["request"],response=frame["response"]))
    C.need(len(defaults)>=10,"complete before/after scalar-default observations")
    return dict(schema="heptatorch.f64-view.nonzero-five.native-readback.v1",complete=True,
        source=bound["source"],native=bound["native"],complete_observation=complete,
        complete_snapshot_bindings=snapshots,complete_view_bindings=views,complete_clone_bindings=clones,
        complete_retain_bindings=retains,complete_mse_bindings=mses,complete_backward_bindings=backwards,
        complete_default_bindings=defaults,complete_original_Owner=M["base_wire"].portable(owner),
        numeric_qualified=False,full_PyTorch_qualified=False,included_in_core61=False)


def _project(prepared,value):
    S=prepared.modules["scenario"]
    excluded=prepared.modules["readback"].TRANSPORT_KEYS|{
        "complete_native_view_window","complete_native_clone_window","complete_native_retain_window"}
    if type(value) is dict:
        return {k:(S.warning_projection(v) if k=="complete_forward_warnings" else _project(prepared,v))
                for k,v in value.items() if k not in excluded}
    if type(value) is list:
        return [_project(prepared,v) for v in value]
    return value


def compare(prepared,reference,cold_a,cold_b,binding,retained):
    S=prepared.modules["scenario"]
    bound=prepared._binding(binding)
    S.need(type(retained) is dict and not retained,"fresh complete finite-view comparison retention")
    retained.update(status="ENTERED",primary_present=False,complete_checks=[])
    try:
        S.need(reference["schema"]=="heptatorch.f64-view.nonzero-five.profiled-reference.v1"
            and reference["complete"] is True and reference["defaults_restored"] is True,
            "complete actual fixed reference and verified restoration")
        p=reference["profile"]
        S.need(p["profile_id"]=="x86-avx2-f64-sum-ilp4-serial-v1"
            and p["reported_CPU_capability"]=="AVX2" and p["effective_sum_lanes"]==4
            and p["num_threads"]==1 and p["scalar_step_default"]=="torch.float32"
            and p["original_custody_ATEN_CPU_CAPABILITY"]=="avx2"
            and p["complete_original_provenance_requirements"]==11
            and p["fixed_source_git"]==S.FIXED_GIT,"all original fixed reference profile fields")
        original=reference["complete_observations"]
        expected=_terminal(prepared,original,"reference")
        S.need(original["torch_git_version"]==S.FIXED_GIT and original["torch_version"]=="2.15.0+cpu"
            and original["num_threads"]==1 and original["CPU_capability"]=="AVX2",
            "complete actual fixed-wheel observations")
        provenance=original["complete_parent_environment_provenance"]
        S.need(provenance["status"]=="PASS" and len(provenance["checks"])==11
            and all(type(x) is bool and x for x in provenance["checks"].values()),
            "all eleven original provenance requirements")
        roots=[]
        for side,value in (("a",cold_a),("b",cold_b)):
            S.need(value["schema"]=="heptatorch.f64-view.nonzero-five.native-readback.v1"
                and value["complete"] is True and value["source"]==bound["source"]
                and value["native"]==bound["native"],"same exact newly admitted view image")
            roots.append(value["complete_original_Owner"]["root"])
            actual=_terminal(prepared,value["complete_observation"],"native")
            S.need(tuple(len(value[k]) for k in ("complete_view_bindings","complete_clone_bindings",
                "complete_retain_bindings","complete_mse_bindings","complete_backward_bindings"))==(5,1,11,5,5),
                "all complete native operation bindings precede comparisons")
            for case,a,e in zip(POPULATION["cases"],actual,expected):
                ap,ep=_project(prepared,a),_project(prepared,e)
                retained["complete_checks"].append(dict(side=side,ordinal=case["ordinal"],id=case["id"],
                    equal=ap==ep,complete_native=ap,complete_Torch=ep,
                    complete_native_original=a,complete_Torch_original=e))
        S.need(len(set(roots))==2 and len(retained["complete_checks"])==10,
               "five exact comparisons in each independent cold Owner")
        equal=all(row["equal"] for row in retained["complete_checks"])
        result=dict(schema="heptatorch.f64-view.nonzero-five.diagnostic-comparison.v1",
            status="MATCH_OBSERVED_DIAGNOSTIC_ONLY" if equal else "SEMANTIC_DIFFERENCE_OBSERVED",
            complete=True,complete_checks=retained["complete_checks"],counts=dict(COUNTS),
            source=bound["source"],native=bound["native"],numeric_qualified=False,
            included_in_core61=False,old_populations_replaced=False,full_PyTorch_qualified=False,
            boundary="five finite opcode17 view forward/VJP cases, not full PyTorch derivative qualification")
        retained.update(status="COMPLETE",complete_return=result)
        return result
    except BaseException as error:
        retained.update(status="FAILED",primary_present=True,complete_primary=S.error_record(error))
        raise
