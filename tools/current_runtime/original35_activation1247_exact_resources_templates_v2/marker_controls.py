#!/usr/bin/env python3
"""Source-only controls for the narrowed original-resource marker admission."""
import copy


def run(marker, actual, historical):
    proof = marker.verify_source(actual,historical)
    controls = []
    def deny(name, function):
        try:
            function()
        except (ValueError,KeyError):
            controls.append(dict(name=name,status="REFUSED"))
        else:
            raise AssertionError("invalid marker source/domain admitted: "+name)
    for name in sorted(marker.SOURCE_PINS):
        changed = dict(actual);changed[name] = changed[name]+b"\n"
        deny("complete-helper-byte-"+name,lambda changed=changed:marker.verify_source(changed,historical))
    changed = dict(actual);changed[marker.INNER] = changed[marker.INNER].replace(b'{"value":544}',b'{"value":552}',1)
    marker.need(changed[marker.INNER] != actual[marker.INNER],"real inner wrapper mutation")
    deny("renamed-old-wrapper-write",lambda:marker.verify_source(changed,historical))
    changed_outer = dict(actual)
    changed_outer[marker.WRAPPER] = changed_outer[marker.WRAPPER].replace(marker.MERGE.encode(),marker.MUL.encode(),1)
    deny("new-outer-call-target",lambda:marker.verify_source(changed_outer,historical))
    def fact(n,op,count,order,parent=0,scalar=0,dtype=0,rank=1,active=True):
        w=[0]*84;w[0]=rank;w[1]=count;w[5]=op;w[6]=parent;w[7]=scalar
        w[9]=int(op!=0);w[21]=2;w[38]=1;w[40]=order;w[72]=dtype
        return dict(node=n,op=op,dtype=dtype,epoch=2,numel=count,reachable=active,raw84Q=w)
    base=dict(epoch=2,max_id=4,errno=0,pending=0,root=2)
    view=[fact(1,0,4,1),fact(2,44,4,2,parent=1),fact(3,0,8,3,active=False)]
    backward=[fact(1,0,65536,1),fact(2,3,65536,2,parent=1,scalar=3),
        fact(3,0,1,3,dtype=3,rank=0,active=False),fact(4,0,65536,4,active=False)]
    bctx=dict(base,leaf=1,scalar=3,count=65536)
    positives=[marker.validate_domain(view,"r3",{1,2},base),marker.validate_domain(backward,"backward",{1,2},bctx)]
    mutations=[("empty-active-view",1,1,0),("empty-target",0,1,0),
        ("second-gradient-edge",1,10,1),("missing-first-edge",1,9,0),("foreign-target",1,6,4),
        ("future-epoch",2,21,3),("preexisting-transient-two",0,68,2),("unknown-marker",0,68,3),
        ("pending-node-link",1,52,1),("pending-node-next",1,55,1),("nondecreasing-parent-order",0,40,2),
        ("R3-nonzero-disabled-parent",1,7,3),("R3-oversized-active-node",1,1,5),
        ("R3-non-F32-active-node",1,72,3),("unsupported-active-operation",1,5,77),("nonlive-active-target",0,38,0)]
    for name,index,word,value in mutations:
        changed=copy.deepcopy(view);changed[index]["raw84Q"][word]=value
        for k,q in (("op",5),("dtype",72),("epoch",21),("numel",1)):
            changed[index][k]=changed[index]["raw84Q"][q]
        deny(name,lambda changed=changed:marker.validate_domain(changed,"r3",{1,2},base))
    for name,key,value in (("epoch-overflow","epoch",marker.U64),("errno-present","errno",9),
        ("pending-global-list","pending",1),("too-small-descriptor-bound","max_id",1),("wrong-command-root","root",1)):
        deny(name,lambda key=key,value=value:marker.validate_domain(view,"r3",{1,2},dict(base,**{key:value})))
    for name,word,value in (("F32-opposite-operand",72,0),("non-scalar-opposite-operand",0,1),("wrong-scalar-numel",1,2)):
        changed=copy.deepcopy(backward);changed[2]["raw84Q"][word]=value
        changed[2]["dtype"]=changed[2]["raw84Q"][72];changed[2]["numel"]=changed[2]["raw84Q"][1]
        deny(name,lambda changed=changed:marker.validate_domain(changed,"backward",{1,2},bctx))
    deny("absent-reachable-member",lambda:marker.validate_domain(view,"r3",{1,2,4},base))
    deny("duplicate-live-descriptor",lambda:marker.validate_domain(view+[view[0]],"r3",{1,2},base))
    deny("truncated-84Q",lambda:marker.validate_domain([dict(view[0],raw84Q=[0])]+view[1:],"r3",{1,2},base))
    # Static counterexample to the discarded op-only domain, not a native run.
    mark=0
    for _ in range(2):mark=1 if mark in (1,2) else 2
    mark=0 if mark==2 else mark
    marker.need(mark==1,"two empty-source edges can preserve a nonempty shared target")
    return dict(status="PASS_CONDITIONAL_SOURCE_AND_DOMAIN_CONTROLS_ONLY",source=proof,
        positive_model_domains=[{k:v for k,v in p.items() if k!="actual_live_descriptors"} for p in positives],
        controls=controls,refusal_count=len(controls),
        empty_view_counterexample=dict(previous_mark=0,new_merge_mark=mark,static_only=True),
        native_executed=False,Torch_executed=False,changed_original_budget=False,native_or_resource_PASS_granted=False)
