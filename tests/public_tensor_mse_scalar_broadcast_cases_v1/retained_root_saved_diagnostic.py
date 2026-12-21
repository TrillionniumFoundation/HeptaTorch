"""Executable retained-root/Saved-failure diagnostic, separate from core61.

The fixed Torch retain hook precedes Saved unpack. Complete actual observations
are retained even when native transactional rollback differs. No difference
counts as passed numerical or training qualification.
"""
import json
import types

CASE = json.loads("{\"schema\":\"heptatorch.f64-mse.scalar-broadcast.retained-root-failure-supplement.v1\",\"ordinal\":0,\"id\":\"retained-root-before-Saved-error\",\"operation\":\"mse_loss\",\"reduction\":\"mean\",\"input\":{\"shape\":[],\"words\":[\"3ff8000000000000\"],\"requires_grad\":true},\"target\":{\"shape\":[3],\"words\":[\"3ff0000000000000\",\"4000000000000000\",\"4008000000000000\"],\"requires_grad\":false},\"seed\":{\"shape\":[],\"words\":[\"bfe8000000000000\"],\"requires_grad\":false},\"mutation\":{\"role\":\"target\",\"words\":[\"4010000000000000\",\"4014000000000000\",\"4018000000000000\"]},\"retain_output_grad\":true,\"public_entry\":\"runtime\",\"expected_outcome\":\"observe_saved_version_error\",\"qualification\":\"DIAGNOSTIC_ONLY_NOT_PART_OF_CORE61\"}")


def _scenario(prepared):
    S=prepared.modules["scenario"]
    def collect(factory,population,provenance,retained,backend_name):
        S.need(population==CASE and type(retained) is dict and not retained,
               "one fixed independent diagnostic and fresh complete retention")
        retained.update(status="ENTERED",primary_present=False,secondary=[],row={})
        row=retained["row"]
        backend=primary=None
        try:
            backend=factory()
            row["default_before"]=backend.default()
            progress=dict(phase="BEFORE_INPUT",row=row)
            retained["progress"]=progress
            left,right,leaves=S._prepare_pair(backend,CASE,row,progress)
            S._snap_pair(backend,row,"complete_before",left,right)
            output=S._mse_with_warnings(backend,CASE,row,left,right)
            row["forward"]=backend.observe(output)
            S._snap_pair(backend,row,"complete_after",left,right)
            progress["phase"]="BEFORE_RETAIN_ROOT"
            output.retain_grad()
            progress["phase"]="BEFORE_SAVED_MUTATION"
            replacement=backend.tensor(dict(shape=CASE["target"]["shape"],
                words=CASE["mutation"]["words"],requires_grad=False))
            mutation=dict(role="target",complete_replacement=backend.observe(replacement))
            row["mutation"]=mutation
            S._snap_pair(backend,mutation,"complete_before",left,right)
            backend.copy(right,replacement,mutation)
            S._snap_pair(backend,mutation,"complete_after",left,right)
            seed=backend.tensor(CASE["seed"])
            row["backward_root"]=backend.observe(output)
            row["seed"]=backend.observe(seed)
            progress["phase"]="BEFORE_BACKWARD"
            try:
                backend.backward(output,seed,row)
            except Exception as error:
                row["backward_error"]=backend.backward_error(error,row)
                S.need(backend.saved_error(error),"the exact original Saved refusal")
            else:
                raise ValueError("missing expected Saved refusal")
            progress["phase"]="BEFORE_COMPLETE_GRADIENT_OBSERVATIONS"
            row["input_gradient"]=backend.grad(left)
            row["target_gradient"]=backend.grad(right)
            row["retained_root_gradient"]=backend.grad(output)
            S.need(row["input_gradient"] is None and row["target_gradient"] is None,
                   "no leaf contribution before this Saved refusal")
            if backend_name=="reference":
                root=row["retained_root_gradient"]
                S.need(root is not None and root["words"]==CASE["seed"]["words"]
                       and root["shape"]==[] and root["dtype"]=="torch.float64",
                       "actual fixed-Torch root pre-hook retains the exact supplied seed")
            row["default_after"]=backend.default()
            S.need(row["default_before"]==row["default_after"]=="torch.float32",
                   "original scalar default")
            progress["phase"]="BEFORE_CLEANUP"
            closing,backend=backend,None
            try:
                row["cleanup"]=closing.close(None)
            except BaseException as error:
                row["complete_cleanup_failure"]=S.error_record(error)
                row["cleanup"]=list(getattr(closing,"cleanup_errors",[]))
                raise
            S.need(row["cleanup"]==[],"complete diagnostic cleanup")
            result=dict(schema="heptatorch.f64-mse.retained-root-Saved."+backend_name+".v1",
                status="COMPLETE_DIAGNOSTIC_OBSERVATION_ONLY",complete=True,
                backend=backend_name,complete_population=CASE,complete_observations=[row],
                complete_parent_environment_provenance=provenance,numeric_qualified=False,
                old_population_replaced=False,native_Torch_semantic_equivalence_claimed=False)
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
                        primary.add_note("diagnostic cleanup also failed: "+repr(error))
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
    S=prepared.modules["scenario"]
    S.need(runtime._proof["source"]==bound["source"]
           and runtime._proof["native"]==bound["native"]
           and runtime._spec["f64_mse_scalar_broadcast"]==bound["runtime_profile"],
           "exact admitted scalar image, never pending or inherited")
    M=prepared.modules
    return prepared._call(lambda keep:M["native_observer"].collect_native_scalar(
        api,runtime,CASE,provenance,M["base_native"],M["base_shared"],_scenario(prepared),
        keep,prepared.profile_template),retained)


def collect_reference(prepared,torch,provenance,retained):
    M=prepared.modules
    def callback(keep):
        pin=prepared.contract["production_files"]["failure_reference_profile"]
        profile=types.ModuleType("scalar61_failure_reference_profile")
        profile.__file__=str(prepared.root/pin["path"])
        exec(compile(prepared.raw["failure_reference_profile"],profile.__file__,
                     "exec",dont_inherit=True,optimize=0),profile.__dict__)
        keep.update(observer={},profile={})
        def observe(t,p,v):
            return M["torch_reference"].collect_torch_scalar(t,p,v,M["base_reference"],
                M["base_shared"],_scenario(prepared),keep["observer"])
        return profile.collect_profiled_failure(torch,CASE,provenance,observe,keep["profile"])
    return prepared._call(callback,retained)


def read_native(prepared,C,inputs,J,W,owner_root,complete,binding):
    bound=prepared._binding(binding)
    M=prepared.modules
    S=M["scenario"]
    C.need(complete["schema"]=="heptatorch.f64-mse.retained-root-Saved.native.v1"
           and complete["status"]=="COMPLETE_DIAGNOSTIC_OBSERVATION_ONLY"
           and complete["complete"] is True and complete["complete_population"]==CASE
           and complete["native_source"]==bound["source"]
           and complete["native_image"]==bound["native"]
           and complete["complete_scalar_broadcast_profile"]==bound["runtime_profile"],
           "complete same-image diagnostic")
    owner=M["base_original_reader"].read_owner(C,inputs,J,W,owner_root,bound["native"],bound["source"])
    owners={owner["root"]:owner}
    snapshots=[]
    M["base_wire"]._walk(C,M["base_original_reader"],complete,owners,(),snapshots)
    row,=complete["complete_observations"]
    C.need(row["input_gradient"] is None and row["target_gradient"] is None and row["cleanup"]==[]
           and S.warning_projection(row["complete_forward_warnings"])==
               S.expected_size_warning(CASE["input"]["shape"],CASE["target"]["shape"]),
           "exact warning, leaf refusal and cleanup")
    for role in ("input","target"):
        C.need(S.source_snapshot_without_frame(row["complete_before"][role])==
               S.source_snapshot_without_frame(row["complete_after"][role]),
               "complete forward source preservation")
        mutation=row["mutation"]
        C.need(int(mutation["complete_after"][role]["version_decimal"])==
               int(mutation["complete_before"][role]["version_decimal"])+(1 if role=="target" else 0),
               "actual one-operand Saved Version increment")
    R=M["readback"]
    return dict(schema="heptatorch.f64-mse.retained-root-Saved.native-readback.v1",
        complete=True,source=bound["source"],native=bound["native"],complete_observation=complete,
        complete_snapshot_bindings=snapshots,complete_mse=R._bind_mse(C,row,"mean",owners),
        complete_backward=R._bind_backward(C,M["base_original_reader"],row,owners,True),
        complete_mutation=R._bind_mutation(C,row,owners),
        complete_original_Owner=M["base_wire"].portable(owner),numeric_qualified=False)


def compare(prepared,reference,cold_a,cold_b,binding,retained):
    S=prepared.modules["scenario"]
    bound=prepared._binding(binding)
    S.need(type(retained) is dict and not retained,"fresh diagnostic comparison retention")
    retained.update(status="ENTERED",complete_checks=[])
    try:
        S.need(reference["schema"]=="heptatorch.f64-mse.scalar-broadcast.failure-profiled-reference.v1"
               and reference["complete"] is True and reference["defaults_restored"] is True,
               "actual fixed profile and complete restoration")
        profile=reference["profile"]
        S.need(profile["effective_sum_lanes"]==4 and profile["num_threads"]==1
               and profile["reported_CPU_capability"]=="AVX2"
               and profile["original_custody_ATEN_CPU_CAPABILITY"]=="avx2"
               and profile["complete_original_provenance_requirements"]==11
               and profile["fixed_source_git"]==S.FIXED_GIT,"unchanged original reference profile")
        original=reference["complete_observations"]
        S.need(original["complete_population"]==CASE and original["torch_git_version"]==S.FIXED_GIT
               and original["torch_version"]=="2.15.0+cpu" and original["num_threads"]==1
               and original["CPU_capability"]=="AVX2","complete fixed-wheel diagnostic")
        provenance=original["complete_parent_environment_provenance"]
        S.need(provenance["status"]=="PASS" and len(provenance["checks"])==11
               and all(type(v) is bool and v for v in provenance["checks"].values()),
               "all original eleven wheel requirements")
        expected,=original["complete_observations"]
        S.need(expected["retained_root_gradient"] is not None
               and expected["retained_root_gradient"]["words"]==CASE["seed"]["words"],
               "actual fixed-Torch retained seed after Saved failure")
        roots=[]
        for side,value in (("a",cold_a),("b",cold_b)):
            S.need(value["schema"]=="heptatorch.f64-mse.retained-root-Saved.native-readback.v1"
                   and value["complete"] is True and value["source"]==bound["source"]
                   and value["native"]==bound["native"],"same new image")
            roots.append(value["complete_original_Owner"]["root"])
            actual,=value["complete_observation"]["complete_observations"]
            a=S.semantic_snapshot(actual["retained_root_gradient"])
            e=S.semantic_snapshot(expected["retained_root_gradient"])
            retained["complete_checks"].append(dict(side=side,equal=a==e,
                complete_native_root_gradient=a,complete_Torch_root_gradient=e,
                complete_native_observation=actual,complete_Torch_observation=expected))
        S.need(len(set(roots))==2,"two distinct diagnostic Owners")
        same=all(row["equal"] for row in retained["complete_checks"])
        result=dict(schema="heptatorch.f64-mse.retained-root-Saved.diagnostic-comparison.v1",
            status="MATCH_OBSERVED_DIAGNOSTIC_ONLY" if same else "SEMANTIC_DIFFERENCE_OBSERVED",
            complete=True,complete_checks=retained["complete_checks"],source=bound["source"],
            native=bound["native"],numeric_qualified=False,included_in_core61=False,
            full_PyTorch_qualified=False,boundary="retained root before Saved failure; leaves unpublished")
        retained.update(status="COMPLETE",complete_return=result)
        return result
    except BaseException as error:
        retained.update(status="FAILED",complete_primary=S.error_record(error))
        raise
