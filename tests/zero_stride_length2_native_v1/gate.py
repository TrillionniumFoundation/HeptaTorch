"""Boundary recipes and protocol checks over the unchanged original capture/Owner helpers."""
import collections
import itertools
import support as B


def descriptor(state,dtype):
    B.need(state["storage_nbytes"]%2==0,"whole physical 16-bit seed/base storage")
    return dict(dtype=dtype,shape=state["shape"],strides=state["stride"],
        storage_offset_elements=state["storage_offset"],storage_elements=state["storage_nbytes"]//2,
        physical_hex=state["storage_raw"])


def image(state,role,geometry):
    # Native wire constructors represent independent noAD tensors. Their private
    # view/base fields are an explicit native contract, not invented Torch data.
    result=dict(shape=state["shape"],strides=state["stride"],numel=state["numel"],
        storage_offset=2*state["storage_offset"],storage_bytes=state["storage_nbytes"],
        version=state["version"] if role in ("base","view","seed") else 0,
        requires_grad=int(role in ("base","view")),is_leaf=role!="view",
        grad_fn="AsStridedBackward0" if role=="view" else None,
        physical_hex=state["storage_raw"],logical_hex=state["logical_raw"],
        contiguous=geometry.contiguous(state["shape"],state["stride"]),channels_last=False,
        dtype=state["dtype"],element_width=2,is_view=role=="view",base_is_none=role!="view")
    geometry.validate_snapshot(result,"boundary exact-word image and explicit native metadata")
    return result


def relations(names):
    return {a+"--"+b:dict(same_tensor=False,same_storage=(a,b)==("base","view"),
        left_version=0,right_version=0) for a,b in itertools.combinations(names,2)}


def recipe(raw,framework):
    actual=B.document(raw);index=actual["index"]
    B.need(actual["inputs_before"]==actual["inputs_after"],"complete actual reference input preservation")
    states=actual["inputs_before"];dtype=5 if actual["dtype"]=="Half" else 6
    original=framework.gate;geometry=original.geometry
    base=descriptor(states["base"],dtype);seed=descriptor(states["seed"],dtype)
    view=dict(shape=states["view"]["shape"],strides=states["view"]["stride"],
              storage_offset_elements=states["view"]["storage_offset"])
    for value in (base,seed):geometry.validate_descriptor(value,"boundary actual constructor")
    B.need(states["base"]["numel"]>=states["view"]["numel"]>0
        and states["view"]["numel"]==states["seed"]["numel"]
        and base["shape"]==actual["outputs"]["gradient"]["shape"],"all fixed215 element domains")
    spec=dict(index=index,kind="independent_length2_raw_boundary",operation="typed_view_seeded_vjp",
        implementation_domain="supported",base=base,view=view,seed=seed,seed_alias=False,
        release_order="base_then_view" if index%2==0 else "view_then_base")
    inputs={role:image(states[role],role,geometry) for role in ("base","view","seed")}
    output=image(actual["outputs"]["gradient"],"export_grad",geometry)
    B.need(output["shape"]==base["shape"] and output["strides"]==geometry.canonical_strides(base["shape"])
        and output["physical_hex"]==output["logical_hex"] and output["storage_offset"]==0,
        "actual complete gradient has the exact normalized output bytes and shape")
    # This constructor adapter contains only literal data from the new reference.
    # It is not an original24 record and carries no fabricated weakref history.
    setup=dict(spec=spec,before=inputs)
    return dict(index=index,spec=spec,original=setup,actual_reference=actual,
        reference_raw_identity=dict(bytes=len(raw),sha256=B.sha(raw)),
        inputs=inputs,output=output,all_images=dict(inputs,export_grad=output),
        before_relations=relations(("base","view","seed")),
        after_relations=relations(("base","view","seed","export_grad")))


def execute_case(run,row,framework):
    original=framework.gate;retained=original.retained
    B.need(isinstance(run,framework.native.CapturedRun),"exact original capture class")
    before_counts=(len(run.frames),len(run.owners),len(run.events))
    run.view_counts=dict(tensors_created=0,tensors_released=0)
    run.vjp_counts=dict(snapshots=0,AD_base_snapshots=0,AD_view_snapshots=0,noAD_snapshots=0,
        readonly_query_packets=0,committed_views=0,exported_gradients=0,
        domain_refusals=0,late_vjp_rollbacks=0,base_first_orders=0,view_first_orders=0)
    handles,state=original.begin_case(run,row)
    original.observe_group(run,handles,state,row["inputs"],row["before_relations"],"boundary-before-VJP")
    before=run.owner("boundary-pre-VJP-complete-owner",True)
    memory=framework.observe.Memory(before["bytes"])
    owned,physical=retained.owned_roles(memory,handles,state)
    retained.audit_memory(memory,owned,physical)
    witnesses=retained.full_witnesses(memory,owned)
    request=(166,1,1,handles["input"],state["base"],handles["seed"],0,0)
    late=(166,1,99,handles["input"],state["base"],handles["seed"],0,0)
    run.call((request,late),label="boundary-valid-VJP-then-late-invalid-action",error=7)
    rollback=run.owner("boundary-post-late-rollback-complete-owner",True)
    B.need(rollback==before,"entire original Owner, pointer, length and bytes survive rollback")
    run.vjp_counts["late_vjp_rollbacks"]+=1
    result=run.call((request,),label="boundary-one-actual-seeded-VJP")
    after=run.owner("boundary-post-VJP-complete-owner",True)
    memory=framework.observe.Memory(after["bytes"])
    output=result[0]["value"]
    B.need(output not in (0,*owned.values()) and not result[0]["payload"],"one independent actual gradient Tensor")
    handles=dict(handles,export_grad=output)
    owned_after,physical_after=retained.owned_roles(memory,handles,state)
    retained.audit_memory(memory,owned_after,physical_after)
    B.need(retained.full_witnesses(memory,owned)==witnesses,"every input-owned byte and Version remains unchanged")
    exported=physical_after["export_grad"]
    B.need(all(exported["storage"]!=v["storage"] and exported["version_handle"]!=v["version_handle"]
        for role,v in physical_after.items() if role!="export_grad"),"independent physical output Storage and Version")
    decoded,_=original.capture(memory,output,"export_grad",state)
    retained.compare_capture(decoded,row["output"],"whole native output against actual independent reference words")
    B.need(decoded["logical_hex"]==row["actual_reference"]["outputs"]["gradient"]["logical_raw"],"all actual gradient lanes and untouched zero slots")
    run.view_counts["tensors_created"]+=1;run.vjp_counts["exported_gradients"]+=1
    run.structural.append(dict(label="boundary-reference-and-VJP",index=row["index"],
        reference_raw_identity=row["reference_raw_identity"],actual_input_storage_words_unchanged=True,
        original_input_witnesses=witnesses,actual_output=decoded,
        output_reference_scope="whole actual gradient bytes/shape; independent native noAD metadata contract",
        no_torch_weakref_release_history_claimed=True))
    original.observe_group(run,handles,state,row["all_images"],row["after_relations"],"boundary-after-VJP")
    order=["export_grad","seed"]+(["base","input"] if row["spec"]["release_order"]=="base_then_view" else ["input","base"])
    releases=[]
    for role in order:
        handles,state=retained.release_step(run,handles,state,role,"boundary-release-"+role)
        owner,_,_,_,_=original.observe_group(run,handles,state,row["all_images"],row["after_relations"],"boundary-after-release-"+role)
        releases.append(dict(role=role,base_alive=state["base_alive"],base_public=state["base_public"],
            public_handles=original.public_handles(handles,state),owner_bytes=owner["length"],owner_sha256=B.sha(owner["bytes"])))
    B.need(not handles and not state["base_alive"] and not state["base_public"],"all Tensor/Storage/Version/geometry/ViewInfo ownership reclaimed")
    run.vjp_counts["base_first_orders"]+=int(row["spec"]["release_order"]=="base_then_view")
    run.vjp_counts["view_first_orders"]+=int(row["spec"]["release_order"]=="view_then_base")
    counts=dict(run.vjp_counts,**run.view_counts)
    observed=dict(frames=len(run.frames)-before_counts[0],owners=len(run.owners)-before_counts[1],
        events=len(run.events)-before_counts[2])
    B.need(observed==dict(frames=15,owners=52,events=67),"all exact boundary packet/Owner/event positions")
    B.need(counts["snapshots"]==13 and counts["AD_base_snapshots"]+counts["AD_view_snapshots"]+counts["noAD_snapshots"]==13
        and counts["readonly_query_packets"]==5 and counts["committed_views"]==1
        and counts["exported_gradients"]==counts["late_vjp_rollbacks"]==1 and counts["domain_refusals"]==0
        and counts["tensors_created"]==counts["tensors_released"]==4,"complete per-case semantic denominators")
    return dict(index=row["index"],reference_raw_identity=row["reference_raw_identity"],counts=counts,
        **observed,releases=releases,actual_gradient_sha256=B.sha(bytes.fromhex(decoded["logical_hex"])),
        full_reference_words_and_input_preservation=True,complete_Owner_rollback_and_reclamation=True)


def execute_batch(run,rows,framework,batch):
    cases=[];counts=collections.Counter()
    for row in rows:
        result=execute_case(run,row,framework);cases.append(result);counts.update(result["counts"])
    n=len(rows)
    B.need([x["index"] for x in cases]==batch["indices"] and len(run.frames)==15*n
        and len(run.owners)==52*n and len(run.events)==67*n,"whole fixed batch population and complete live history")
    return dict(batch_index=batch["index"],case_indices=batch["indices"],cases=cases,
        actual_counts=dict(counts),frames=len(run.frames),owner_observations=len(run.owners),
        ordered_events=len(run.events),all_cases_passed=True)
