"""Actual fixed Torch observations for shared gradient and detached-alias interactions."""
def need(value,message):
    if not value:raise ValueError(message)

def tensor(torch,spec):
    dtype={0:torch.float32,4:torch.float64}[spec["dtype"]]
    storage=torch.tensor(spec["values"],dtype=dtype,device="cpu")
    value=storage.as_strided(spec["shape"],spec["strides"],spec["offset"]).detach()
    value.requires_grad_(bool(spec["requires"]))
    return value

def snapshot(torch,value):
    raw=bytes(value.detach().reshape(-1).clone(memory_format=torch.contiguous_format).view(torch.uint8).tolist())
    return dict(dtype={torch.float32:0,torch.float64:4}[value.dtype],element_size=value.element_size(),
        shape=list(value.shape),strides=list(value.stride()),numel=value.numel(),storage_offset=value.storage_offset(),
        storage_bytes=value.untyped_storage().nbytes(),version=value._version,requires_grad=bool(value.requires_grad),
        is_leaf=bool(value.is_leaf),is_view=bool(value._is_view()),retains_grad=bool(value.retains_grad),
        logical_hex=raw.hex(),storage_hex=bytes(value.untyped_storage()).hex())

def expected_snapshots(spec):
    labels={"a_initial","c_initial","G_initial","detached","alias_after_all_source_release"}
    for event in spec["release_order"]:labels.add("alias_after_"+event)
    if spec["kind"].startswith("saved_"):
        labels.update(("alias_enabled","b_initial","seed","original_graph","saved_alias_graph",
                       "alias_before_shared_backward","alias_after_shared_backward","saved_graph_after_refusal"))
    else:labels.add("alias_after_fill")
    return labels

def reference_case(torch,spec):
    row=dict(name=spec["name"],spec=spec,snapshots={},binding_assignments=0,clear_operations=0,
             detach_operations=0,requires_grad_enables=0,fills=0,backward_results=[],release_events=[],
             source_release_groups=0)
    values={name:tensor(torch,spec[name]) for name in ("a","c","G")}
    def shot(label,value):
        need(label not in row["snapshots"],"one exact snapshot label")
        result=snapshot(torch,value);need(len(result)==14,"all fourteen public fields")
        row["snapshots"][label]=result;return result
    for name in ("a","c","G"):shot(name+"_initial",values[name])
    for target in ("a","c"):
        values[target].grad=values["G"]
        need(values[target].grad is values["G"],"public assignment preserves exact Tensor object")
        row["binding_assignments"]+=1
    need(values["a"].grad is values["c"].grad and values["G"].grad is None,"two bindings to the one plain gradient")
    d=values["G"].detach();row["detach_operations"]+=1
    need(d is not values["G"] and d.untyped_storage()._cdata==values["G"].untyped_storage()._cdata
         and d.grad is None and d.is_leaf and not d._is_view(),"new detached Tensor shares exact gradient Storage")
    detached=shot("detached",d)
    need(detached==dict(row["snapshots"]["G_initial"],requires_grad=False,is_leaf=True,is_view=False,retains_grad=False),
         "all detached public fields before any shared mutation")
    def release_event(event):
        if event.startswith("clear_"):
            target=event[6:];need(target in values,"live leaf for explicit clear")
            values[target].grad=None;need(values[target].grad is None,"public clear produces absent gradient")
            row["clear_operations"]+=1
        else:
            need(event in values,"one actual source release");values.pop(event)
        row["release_events"].append(event);shot("alias_after_"+event,d)
    if spec["kind"].startswith("saved_"):
        need(d.requires_grad_() is d,"same detached alias becomes independent leaf");row["requires_grad_enables"]+=1
        shot("alias_enabled",d)
        values["b"]=tensor(torch,spec["b"]);values["seed"]=tensor(torch,spec["seed"])
        shot("b_initial",values["b"]);shot("seed",values["seed"])
        values["y"]=torch.matmul(values["a"],values["c"]);shot("original_graph",values["y"])
        values["z"]=torch.matmul(d,values["b"]);shot("saved_alias_graph",values["z"])
        if spec["kind"]=="saved_alias_after_public_release":release_event("G")
        before=shot("alias_before_shared_backward",d)
        values["y"].backward(values["seed"],retain_graph=False)
        row["backward_results"].append(dict(label="shared_gradient_write",status=0))
        after=shot("alias_after_shared_backward",d)
        need(after["version"]==before["version"]+2 and values["a"].grad is values["c"].grad,
             "two actual backward accumulations mutate shared gradient Version twice")
        need(values["a"].grad.untyped_storage()._cdata==d.untyped_storage()._cdata
             and values["a"].grad._version==d._version and d.grad is None and values["b"].grad is None,
             "detached leaf aliases gradient data but inherits no gradient binding")
        try:values["z"].backward(values["seed"],retain_graph=False)
        except RuntimeError as error:
            need("modified by an inplace operation" in str(error),"actual saved Version mismatch from shared-gradient write")
            row["backward_results"].append(dict(label="saved_alias_refusal",status=6,
                exception=dict(type=type(error).__name__,message=str(error))))
        else:raise ValueError("saved alias accepted mutated shared gradient")
        need(d.grad is None and values["b"].grad is None,"failed saved Version produces no partial leaf accumulation")
        need(snapshot(torch,d)==after,"failed backward leaves complete alias fields unchanged")
        shot("saved_graph_after_refusal",values["z"])
        for name in ("y","z","b","seed"):values.pop(name)
    for event in spec["release_order"]:
        if event=="G" and "G" not in values:continue
        release_event(event)
        if event=="G" and not spec["kind"].startswith("saved_"):
            before=d._version
            with torch.no_grad():d.fill_(spec["fill_value"])
            row["fills"]+=1;need(d._version==before+1,"alias fill increments shared Version")
            shot("alias_after_fill",d)
            active=[value.grad for name,value in values.items() if name in ("a","c")]
            need(active and all(value is not None and value.untyped_storage()._cdata==d.untyped_storage()._cdata
                 and value._version==d._version for value in active),"remaining gradient bindings share actual mutation")
            del active
    need(not values,"all original sources and bindings released in declared order")
    shot("alias_after_all_source_release",d)
    need(set(row["snapshots"])==expected_snapshots(spec),"complete exact cross-case snapshot population")
    row["source_release_groups"]=1;row["status"]="OBSERVED_COMPLETE_SHARED_GRAD_DETACH8_CASE"
    return row
