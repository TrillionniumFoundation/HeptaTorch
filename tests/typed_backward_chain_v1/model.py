#!/usr/bin/env python3
"""Pure integer IEEE model and complete148 fresh-reference validation.
No Torch, native binary, generated HIA, or production arithmetic helper is used.
"""
import copy,itertools,json,math,struct
import cases,support
need=support.need
FIELDS={"shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"}
FORMATS={0:(23,8,127),5:(10,5,15),6:(7,8,127)}
NAMES={5:"torch.float16",6:"torch.bfloat16"}
def coordinates(shape):return itertools.product(*(range(n)for n in shape))
def contiguous(shape,strides):
    if math.prod(shape)==0:return True
    step=1
    for n,s in zip(reversed(shape),reversed(strides)):
        if n!=1:
            if s!=step:return False
            step*=n
    return True
def snapshot(g,role,version=0):
    shape=g["shape"];step=g["strides"];raw=bytes.fromhex(g["physical_hex"]);offset=g["storage_offset_elements"]
    need(len(raw)==2*g["storage_elements"],"all physical input bytes")
    logical=b""
    for ix in coordinates(shape):
        at=2*(offset+sum(i*s for i,s in zip(ix,step)))
        need(0<=at<=len(raw)-2,"bounded exact integer logical address")
        logical+=raw[at:at+2]
    return dict(shape=shape,strides=step,numel=math.prod(shape),storage_offset=2*offset,storage_bytes=len(raw),version=version,
        requires_grad=int(role=="base"or role.startswith("v")),is_leaf=not role.startswith("v"),grad_fn="AsStridedBackward0"if role.startswith("v")else None,
        physical_hex=raw.hex(),logical_hex=logical.hex(),contiguous=contiguous(shape,step),channels_last=False,
        dtype=NAMES[g["dtype"]],element_width=2,is_view=role.startswith("v"),base_is_none=not role.startswith("v"))
def decode(word,dtype):
    f,e,b=FORMATS[dtype];sign=word>>(f+e);exp=(word>>f)&((1<<e)-1);frac=word&((1<<f)-1)
    if exp==(1<<e)-1:
        need(frac==0,"no NaN in admitted accumulation")
        return None,sign
    magnitude=(frac if exp==0 else (1<<f)+frac) << (149+1-b-f if exp==0 else 149+exp-b-f)
    return -magnitude if sign else magnitude,sign
def encode(integer,dtype,zero_sign=0):
    f,e,b=FORMATS[dtype];sign=int(integer<0)if integer else zero_sign
    n=abs(integer)
    if not n:return sign<<(f+e)
    shift=max(149+1-b-f,n.bit_length()-1-f)
    q,r=divmod(n,1<<shift)
    half=1<<(shift-1)if shift else 0
    if shift and(r>half or(r==half and q&1)):q+=1
    if q.bit_length()>f+1:q>>=1;shift+=1
    exponent=q.bit_length()-1+shift-149
    if exponent>=(1<<e)-1-b:return(sign<<(f+e))|(((1<<e)-1)<<f)
    rounded=q<<shift
    if exponent<1-b:exp=0;frac=rounded>>(149+1-b-f)
    else:
        exp=exponent+b;frac=(rounded>>(149+exponent-f))-(1<<f)
    need(0<=frac<(1<<f)and 0<=exp<(1<<e)-1,"independent RNE field extent")
    return(sign<<(f+e))|(exp<<f)|frac
def add(left,right,dtype):
    a,sa=decode(left,dtype);b,sb=decode(right,dtype)
    if a is None:
        need(b is not None or sa==sb,"opposite infinities are outside this finite-seed scope")
        return left
    need(b is not None,"each contribution remains a finite seeded scatter")
    single=encode(a+b,0,int(a==b==0 and sa==sb==1))
    n,sign=decode(single,0)
    if n is None:
        f,e,_=FORMATS[dtype];return(sign<<(f+e))|(((1<<e)-1)<<f)
    return encode(n,dtype,sign)
def grad_snapshot(spec,words,version):
    b=spec["base"];g=cases.descriptor(b["dtype"],b["shape"],b["strides"],0,words)
    return snapshot(g,"grad",version)

def input_images(spec):
    base=copy.deepcopy(spec["base"]);version=int(spec["refusal"]=="stale_view_version")
    if version:
        one=0x3c00 if base["dtype"]==5 else 0x3f80
        base["physical_hex"]=struct.pack("<H",one).hex()*base["storage_elements"]
    images={"base":snapshot(base,"base",version)}
    for i,g in enumerate(spec["views"]):images["v"+str(i)]=snapshot(dict(base,**g),"v"+str(i),version)
    seed=copy.deepcopy(spec["seed"])
    if spec["seed_alias"]:seed["physical_hex"]=base["physical_hex"]
    images["seed"]=snapshot(seed,"seed",version if spec["seed_alias"]else 0)
    return images

def scatter(spec):
    """Exact linear map composition for every injective C-contiguous parent edge."""
    base=spec["base"];parent=dict(base);views=spec["views"]
    need(len(views)>=1 and len(views)<=64 and base["storage_offset_elements"]==0,"bounded real chain")
    for child in views:
        for g in(parent,child):
            need(5<=len(g["shape"])<=64 and 0<math.prod(g["shape"])<=262144
                and contiguous(g["shape"],g["strides"])and all(0<s<(1<<63)for s in g["strides"]),"each full positive-stride C geometry")
        delta=child["storage_offset_elements"]-parent["storage_offset_elements"]
        need(0<=delta<=math.prod(parent["shape"])-math.prod(child["shape"]),"each immediate parent visible interval contains its child")
        parent=child
    raw=bytes.fromhex(snapshot(spec["seed"],"seed")["logical_hex"])
    contribution=list(struct.unpack("<"+"H"*(len(raw)//2),raw))
    # Inverse maps are applied in actual child-to-parent order. No edge sums two
    # values because all admitted geometries are injective contiguous intervals.
    for i in range(len(views)-1,-1,-1):
        child=views[i];parent=base if i==0 else views[i-1]
        target=[0]*math.prod(parent["shape"]);at=child["storage_offset_elements"]-parent["storage_offset_elements"]
        need(len(contribution)==math.prod(child["shape"]),"complete current parent-edge contribution")
        for word in contribution:decode(word,base["dtype"])
        target[at:at+len(contribution)]=contribution;contribution=target
    return contribution

def relation_map(images,seed_alias):
    def group(n):return 0 if n=="base"or n.startswith("v")or(n=="seed"and seed_alias)else 1 if n=="seed"else 2 if n=="grad0"else 3
    return {a+"--"+b:dict(same_tensor=False,same_storage=group(a)==group(b),left_version=images[a]["version"],right_version=images[b]["version"])
        for a,b in itertools.combinations([n for n in ("base",*("v"+str(i)for i in range(64)),"seed","grad0","grad1")if n in images],2)}

def compare_images(actual,expected,label):
    need(set(actual)==set(expected),(label,"whole role census",set(actual),set(expected)))
    for role in expected:
        need(set(actual[role])==set(expected[role])==FIELDS,(label,role,"all17 fields"))
        for field in sorted(FIELDS):need(actual[role][field]==expected[role][field],(label,role,field,actual[role][field],expected[role][field]))

def validate_record(row,spec):
    need(row["spec"]==spec,"exact whole canonical chain input")
    supported=spec["implementation_domain"]=="supported";before=input_images(spec)
    events=row["events"];plan=cases.plan(spec)
    if not supported and row["status"]=="torch_error_for_declared_native_refusal":plan=[x for x in plan if x[0]!="release-if-present"]
    need([(x["action"],x["label"])for x in events]==plan,"complete predetermined actual action/release order")
    compare_images(events[0]["images"],before,"actual-reference-before")
    need(events[0]["leaf_grad_role"]is None,"no initial real leaf gradient")
    for event in events:
        need(event["relations"]==relation_map(event["images"],spec["seed_alias"]),"all actual Tensor/Storage/Version relations")
        for role,img in event["images"].items():
            need(set(img)==FIELDS,"all actual17 fields")
            if role in before:need(img==before[role],"no backward mutates any complete source or seed image")
        live={n:(n in event["images"]or n=="base"and any(v.startswith("v")for v in event["images"]))for n in event["weak_liveness"]}
        need(event["weak_liveness"]==live,"exact actual public wrapper/leaf weak lifetimes; graph functions can outlive intermediate wrappers")
    need(not any(row["final_weak_liveness"].values()),"all actual Python Tensor roles end")
    if not supported:
        expected="torch_error_for_declared_native_refusal"if spec["refusal"]=="wrong_shape"else"torch_success_for_declared_native_refusal"
        need(row["status"]==expected,"actual Torch outcome is independent of bounded native admission")
        return dict(supported=False,mathematical_gradient_checked=False,full17_snapshots=sum(len(x["images"])for x in events))
    need(row["status"]=="ok","all supported actual multilevel backward calls succeeded")
    contribution=scatter(spec);dtype=spec["base"]["dtype"];images=copy.deepcopy(before);words={};versions={};active=None
    backwards=0;clears=0;private_edges=0
    for event in events:
        action,label=event["action"],event["label"]
        if action=="backward":
            if active is None:
                active="grad0"if"grad0"not in images else"grad1";words[active]=contribution.copy();versions[active]=1
            else:words[active]=[add(a,b,dtype)for a,b in zip(words[active],contribution)];versions[active]+=1
            images[active]=grad_snapshot(spec,words[active],versions[active]);backwards+=1
            private_edges+=int(label=="private-chain-backward"and len(spec["views"])>1)
        elif action=="clear":active=None;clears+=1
        elif action=="release":del images[label]
        compare_images(event["images"],images,label)
        leaf_alive="base"in images or any(n.startswith("v")for n in images)
        need(event["leaf_grad_role"]==(active if leaf_alive else None),"actual underlying leaf.grad identity throughout releases")
        need(event["graph_chains"]=={n:["AsStridedBackward0"]*(int(n[1:])+1)+["AccumulateGrad"]for n in images if n.startswith("v")},"every actual visible view retains all immediate function edges")
    need(not images and backwards==5+int(spec["clear_grad"])and clears==int(spec["clear_grad"]),"whole repeat/clear/private-chain/private-leaf denominator")
    return dict(supported=True,mathematical_gradient_checked=True,full17_snapshots=sum(len(x["images"])for x in events),
        backwards=backwards,clears=clears,private_intermediate_edges_checked=private_edges,first_gradient_Version=1)

def validate(raw,report,recipes):
    specs=cases.rows();need(recipes==b"".join(cases.canonical(x)+b"\n"for x in specs),"entire fixed148 recipes")
    lines=raw.splitlines(keepends=True);need(len(lines)==148,"complete148 actual records")
    checks=[];summary=[]
    for spec,line in zip(specs,lines):
        row=json.loads(line);need(line==cases.canonical(row)+b"\n","canonical complete actual observation")
        checks.append(validate_record(row,spec));summary.append(dict(index=spec["index"],status=row["status"],bytes=len(line),sha256=support.sha(line)))
    need(summary==report["rows"]and support.sha(raw)==report["observations"]["sha256"]and len(raw)==report["observations"]["bytes"],"all complete reference rows match report")
    snapshots=sum(x["full17_snapshots"]for x in checks)
    need(sum(x["supported"]for x in checks)==132 and snapshots==report["counts"]["snapshots"]and 17*snapshots==report["counts"]["fields"],"all132/16 reference snapshots")
    return dict(cases=148,supported=132,implementation_refusals=16,full17_snapshots=snapshots,fields=17*snapshots,
        pure_integer_IEEE_model=True,all_supported_actual_gradients_match=True,all_complete_input_images_unchanged=True,
        actual_parent_function_edges_checked=True,first_bound_grad_Version=1,checks=checks)
