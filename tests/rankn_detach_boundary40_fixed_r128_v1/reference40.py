"""Actual fixed Torch observations for the eight frozen rank-N detach cases."""
def need(value, message):
    if not value:
        raise ValueError(message)

def strides(shape):
    value = 1
    result = []
    for dimension in reversed(shape):
        result.append(value)
        value *= max(dimension, 1)
    return result[::-1]

def tensor(torch, spec):
    dtype = {0: torch.float32, 4: torch.float64}[spec["dtype"]]
    storage = torch.tensor(spec["values"], dtype=dtype, device="cpu")
    result = storage.as_strided(spec["shape"], spec.get("strides", strides(spec["shape"])), spec.get("offset", 0)).detach()
    result.requires_grad_(bool(spec["requires"]))
    return result

def snapshot(torch, value):
    raw = bytes(value.detach().reshape(-1).clone(memory_format=torch.contiguous_format).view(torch.uint8).tolist())
    return dict(dtype={torch.float32: 0, torch.float64: 4}[value.dtype], element_size=value.element_size(),
        shape=list(value.shape), strides=list(value.stride()), numel=value.numel(), storage_offset=value.storage_offset(),
        storage_bytes=value.untyped_storage().nbytes(), version=value._version, requires_grad=bool(value.requires_grad),
        is_leaf=bool(value.is_leaf), is_view=bool(value._is_view()), retains_grad=bool(value.retains_grad),
        logical_hex=raw.hex(), storage_hex=bytes(value.untyped_storage()).hex())

def reference_case(torch,spec):
    snap={};row=dict(name=spec["name"],spec=spec,snapshots=snap,detach_operations=0,requires_grad_enables=0,fills=[],backward_results=[],source_release_groups=0)
    def shot(label,value):
        v=snapshot(torch,value);need(len(v)==14,"every complete public field");snap[label]=v;return v
    def detach(value):
        d=value.detach();need(d is not value and d.untyped_storage()._cdata==value.untyped_storage()._cdata and d.grad is None and d.is_leaf and not d._is_view(),"actual independent Tensor sharing Storage")
        row["detach_operations"]+=1;return d
    def enable(value):
        need(value.requires_grad_() is value,"same actual new leaf");row["requires_grad_enables"]+=1
    def fill(value,number):
        with torch.no_grad():value.fill_(number)
        row["fills"].append(dict(value=number,status=0))
    def backward(value,seed,expected,label):
        r=dict(label=label,status=expected)
        if expected==0:value.backward(seed,retain_graph=False)
        else:
            category="modified by an inplace operation" if expected==6 else "backward through the graph a second time"
            try:value.backward(seed,retain_graph=False)
            except RuntimeError as error:
                need(category in str(error),"exact actual saved Version/freed graph exception");r["exception"]=dict(type=type(error).__name__,message=str(error))
            else:raise ValueError("actual Torch accepted declared saved-state refusal")
        row["backward_results"].append(r)
    a=tensor(torch,spec["a"]);before=shot("a_initial",a)
    if spec["kind"]=="layout":
        d=detach(a);dv=shot("detached",d);need(dv==dict(before,requires_grad=False,is_leaf=True,is_view=False,retains_grad=False),"all actual detached metadata and bytes")
        fill(d,spec["fill_values"][0]);av=shot("a_after_first_fill",a);dv=shot("d_after_first_fill",d)
        need(av["version"]==dv["version"]==before["version"]+1 and av["storage_hex"]==dv["storage_hex"],"shared actual Version/data")
        enable(d);need(shot("d_enabled",d)==dict(dv,requires_grad=True),"only requires flag changes")
        d2=detach(d);shot("second_detached",d2);fill(a,spec["fill_values"][1])
        av=shot("a_after_second_fill",a);dv=shot("d_after_second_fill",d);d2v=shot("d2_after_second_fill",d2)
        need(av["version"]==dv["version"]==d2v["version"]==before["version"]+2 and av["storage_hex"]==dv["storage_hex"]==d2v["storage_hex"],"two-way alias mutation including zero numel")
        a=None;d=None;need(shot("second_alias_after_source_release",d2)==d2v,"complete alias geometry survives both sources")
    else:
        b=tensor(torch,spec["b"]);shot("b_initial",b);seed=tensor(torch,spec["seed"]);shot("seed",seed);ga=gd=z=None
        if spec["kind"]=="saved_plain_source":
            d=detach(a);y=torch.matmul(d,b);target=a
        else:
            y=torch.matmul(a,b);target=a if spec["kind"]=="saved_required_alias" else y
        shot("output_before",y)
        if spec["kind"]=="freed_output":
            backward(y,seed,0,"first_freeing_backward");ga=a.grad;need(ga is not None,"actual original leaf gradient");ga_before=shot("original_gradient_before_detach",ga)
        if spec["kind"]!="saved_plain_source":d=detach(target)
        shot("detached",d);fill(a if spec["kind"]=="saved_plain_source" else d,spec["fill_values"][0])
        shot("source_after_fill",target);shot("alias_after_fill",d)
        backward(y,seed,spec["expected_backward_status"],"after_shared_alias_mutation");shot("output_after_backward",y)
        if spec["kind"].startswith("saved_"):need(a.grad is None and b.grad is None and d.grad is None,"actual failure produces no partial gradients")
        elif spec["kind"]=="output_alias_mutation":
            ga=a.grad;need(ga is not None and b.grad is None and d.grad is None,"actual valid output-alias mutation backward");ga_before=shot("gradient_a",ga)
        else:
            need(shot("original_gradient_after_refused_backward",ga)==ga_before,"held gradient unchanged after actual freed refusal")
            enable(d);shot("alias_enabled",d);z=torch.matmul(d,b);shot("new_graph",z);backward(z,seed,0,"new_detached_leaf_backward");gd=d.grad;need(gd is not None,"actual new detached leaf gradient");gd_before=shot("new_gradient_d",gd)
            need(shot("original_gradient_after_new_backward",ga)==ga_before and ga.untyped_storage()._cdata!=gd.untyped_storage()._cdata,"independent actual old/new leaf gradients")
        surviving=shot("alias_before_source_release",d);y=None;a=None;b=None;seed=None;z=None;target=None
        need(shot("alias_after_source_release",d)==surviving,"actual alias survives complete original source release")
        if ga is not None:need(shot("held_original_gradient_after_release",ga)==ga_before,"original held gradient survives source release")
        if gd is not None:need(shot("held_new_gradient_after_release",gd)==gd_before,"new held gradient survives source release")
    row["source_release_groups"]=1;row["status"]="OBSERVED_COMPLETE_RANKN_DETACH_BOUNDARY40_CASE";return row
