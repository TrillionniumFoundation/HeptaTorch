#!/usr/bin/env python3
"""Independent integer IEEE and complete mixed-parent reference88 validation."""
import copy,hashlib,itertools,json,math,struct,sys
from pathlib import Path
import cases,support
need=support.need
HERE=Path(__file__).resolve().parent
OLD_PATH=HERE/"frozen/model221.py"
OLD_SHA="b2f4fd370a2b9916535be493b9708cf20d3573e9dfe9eaf55d7cd7bf912db87c"
raw=OLD_PATH.read_bytes();need(hashlib.sha256(raw).hexdigest()==OLD_SHA,"whole original221 independent model")
old=support.load(OLD_PATH,"cross_original221_integer_model")
FIELDS,NAMES,contiguous=old.FIELDS,old.NAMES,old.contiguous
snapshot,input_images,compare_images=old.snapshot,old.input_images,old.compare_images
relation_map,grad_snapshot=old.relation_map,old.grad_snapshot
def is_nan(word,dtype):
    exponent,fraction=(0x7c00,0x3ff)if dtype==5 else(0x7f80,0x7f)
    return word&exponent==exponent and word&fraction!=0
def add(left,right,dtype,index,count):
    vector=index<(count//32)*32
    if is_nan(left,dtype)or is_nan(right,dtype):
        if dtype==6:return 0xffff if vector else 0x7fc0
        return next(w for w in ((right,left)if vector else(left,right))if is_nan(w,dtype))|0x200
    a,sa=old.decode(left,dtype);b,sb=old.decode(right,dtype)
    if a is None or b is None:
        if a is None and b is None and sa!=sb:return 0xfe00 if dtype==5 else 0xffff if vector else 0x7fc0
        return left if a is None else right
    single=old.encode(a+b,0,int(a==b==0 and sa==sb==1));integer,sign=old.decode(single,0)
    if integer is None:
        f,e,_=old.FORMATS[dtype];return(sign<<(f+e))|(((1<<e)-1)<<f)
    return old.encode(integer,dtype,sign)
def canonical(g):
    need(5<=len(g["shape"])<=64 and 1<math.prod(g["shape"])<=262144,"declared rank/count")
    need(g["strides"]==cases.strides(g["shape"]),"every canonical singleton and nonsingleton stride")
def scatter(spec,root):
    chain=cases.ancestors(spec,root);need(1<=len(chain)-1<=8,"bounded complete actual parent chain")
    seed=snapshot(spec["seed"],"seed");raw=bytes.fromhex(seed["logical_hex"])
    contribution=list(struct.unpack("<"+"H"*(len(raw)//2),raw));base=spec["base"]
    for role in chain[:-1]:
        child=spec["views"][int(role[1:])];parent=base if child["parent"]<0 else spec["views"][child["parent"]]
        canonical(child);canonical(parent);delta=child["storage_offset_elements"]-parent["storage_offset_elements"]
        need(0<=delta<=math.prod(parent["shape"])-math.prod(child["shape"]),"each immediate edge fits visible parent interval")
        need(len(contribution)==math.prod(child["shape"]),"complete child cotangent")
        target=[0]*math.prod(parent["shape"]);target[delta:delta+len(contribution)]=contribution;contribution=target
    need(len(contribution)==64,"entire common leaf scatter")
    return contribution
def validate_record(row,spec):
    need(row["spec"]==spec,"exact whole frozen mixed-parent input")
    supported=spec["implementation_domain"]=="supported";before=input_images(spec)
    events=row["events"];expected_plan=cases.plan(spec)
    if spec["refusal"]=="wrong_shape":expected_plan=[e for e in expected_plan if e["action"]!="release-if-present"]
    need([{k:e[k]for k in p}for e,p in zip(events,expected_plan)]==expected_plan and len(events)==len(expected_plan),
         "complete exact predetermined action/root/release plan")
    expected_status="ok"if supported else"torch_error_for_declared_native_refusal"if spec["refusal"]=="wrong_shape"else"torch_success_for_declared_native_refusal"
    need(row["status"]==expected_status,"actual Torch outcome independent of native bounded refusal")
    images=copy.deepcopy(before);words={};versions={};active=None;backwards=clears=0
    for event in events:
        action,label=event["action"],event["label"]
        if action=="backward"or action=="refused-backward"and spec["refusal"]=="stale_view_version":
            contribution=scatter(spec,event["root"]);dtype=spec["base"]["dtype"]
            if active is None:
                active="grad0"if"grad0"not in images else"grad1";words[active]=contribution.copy();versions[active]=1
            else:
                words[active]=[add(a,b,dtype,i,len(contribution))for i,(a,b)in enumerate(zip(words[active],contribution))]
                versions[active]+=1
            images[active]=grad_snapshot(spec,words[active],versions[active]);backwards+=int(action=="backward")
        elif action=="clear":active=None;clears+=1
        elif action in("release","release-if-present"):
            need(label in images,"release exact actual role");del images[label]
        compare_images(event["images"],images,(spec["index"],label))
        need(event["relations"]==relation_map(images,False),"all Tensor/Storage/Version relations")
        leaf_alive="base"in images or any(n.startswith("v")for n in images)
        need(event["leaf_grad_role"]==(active if leaf_alive else None),"real common leaf.grad identity throughout all public releases")
        live={n:(n in images or n=="base"and any(v.startswith("v")for v in images))for n in event["weak_liveness"]}
        need(event["weak_liveness"]==live,"complete actual Python wrapper/private-leaf lifetimes")
        if supported:need(event["graph_chains"]=={n:["AsStridedBackward0"]*cases.depth(spec,n)+["AccumulateGrad"]for n in images if n.startswith("v")},
            "every actual function-parent path follows declared immediate edges")
    need(not images and not any(row["final_weak_liveness"].values()),"all actual tensors and weak wrappers released")
    need(backwards==sum(e["action"]=="backward"for e in cases.plan(spec))and clears==int(supported),"whole backward/clear denominator")
    return dict(supported=supported,mathematical_gradient_checked=spec["refusal"]!="wrong_shape",
        full17_snapshots=sum(len(e["images"])for e in events),backwards=backwards,clears=clears,
        mixed_creator_labels_are_reference_inputs_only=True)
def validate(raw,report,recipes):
    specs=cases.rows();need(recipes==b"".join(cases.canonical(x)+b"\n"for x in specs),"all original88 canonical recipes")
    lines=raw.splitlines(keepends=True);need(len(lines)==88,"all88 whole actual reference records")
    checks=[];summary=[]
    for spec,line in zip(specs,lines):
        row=json.loads(line);need(line==cases.canonical(row)+b"\n","whole canonical actual observation")
        checks.append(validate_record(row,spec));summary.append(dict(index=spec["index"],status=row["status"],bytes=len(line),sha256=support.sha(line)))
    need(summary==report["rows"]and dict(bytes=len(raw),sha256=support.sha(raw))==report["observations"],"all reference row and whole-file bindings")
    snapshots=sum(x["full17_snapshots"]for x in checks);backs=sum(x["backwards"]for x in checks)
    need(sum(x["supported"]for x in checks)==80 and snapshots==report["full17_snapshots"]==6924 and 17*snapshots==report["fields"]==117708 and backs==report["backwards"]==500,
        "whole80/8,500-backward,6924-full17 population")
    return dict(cases=88,supported=80,native_domain_refusals=8,backwards=backs,full17_snapshots=snapshots,fields=17*snapshots,
        independent_integer_IEEE_model=True,AVX2_two_vector_accumulation_policy=True,checks=checks)
