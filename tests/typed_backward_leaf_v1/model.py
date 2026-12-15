#!/usr/bin/env python3
"""Pure integer IEEE model and complete136 fresh-reference validation.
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
        requires_grad=int(role in("base","view")),is_leaf=role!="view",grad_fn="AsStridedBackward0"if role=="view"else None,
        physical_hex=raw.hex(),logical_hex=logical.hex(),contiguous=contiguous(shape,step),channels_last=False,
        dtype=NAMES[g["dtype"]],element_width=2,is_view=role=="view",base_is_none=role!="view")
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
def scatter(spec):
    base=spec["base"];v=spec["view"];seed=snapshot(spec["seed"],"seed")
    words=list(struct.unpack("<"+"H"*(len(seed["logical_hex"])//4),bytes.fromhex(seed["logical_hex"])))
    out=[0]*math.prod(base["shape"]);seen=set()
    for ix,value in zip(coordinates(v["shape"]),words):
        at=v["storage_offset_elements"]-base["storage_offset_elements"]+sum(i*s for i,s in zip(ix,v["strides"]))
        need(0<=at<len(out)and at not in seen,"declared injective positive-stride scatter")
        seen.add(at);decode(value,base["dtype"]);out[at]=value
    need(len(seen)==math.prod(v["shape"]),"whole seeded view denominator")
    return out
def grad_snapshot(spec,words,version):
    b=spec["base"];g=cases.descriptor(b["dtype"],b["shape"],cases.strides(b["shape"]),0,words)
    return snapshot(g,"grad",version)
def input_images(spec):
    b=copy.deepcopy(spec["base"]);version=int(spec["refusal"]=="stale_view_version")
    if version:
        data=bytearray.fromhex(b["physical_hex"]);word=0x3c00 if b["dtype"]==5 else 0x3f80
        for ix in coordinates(b["shape"]):
            at=2*(b["storage_offset_elements"]+sum(i*s for i,s in zip(ix,b["strides"])))
            data[at:at+2]=struct.pack("<H",word)
        b["physical_hex"]=data.hex()
    v=dict(b,**spec["view"]);g=copy.deepcopy(spec["seed"])
    if spec["seed_alias"]:g["physical_hex"]=b["physical_hex"]
    return dict(base=snapshot(b,"base",version),view=snapshot(v,"view",version),
        seed=snapshot(g,"seed",version if spec["seed_alias"]else 0))
def relation_map(images,seed_alias):
    groups={"base":0,"view":0,"seed":0 if seed_alias else 1,"grad0":2,"grad1":3}
    return {a+"--"+b:dict(same_tensor=False,same_storage=groups[a]==groups[b],left_version=images[a]["version"],right_version=images[b]["version"])
        for a,b in itertools.combinations([n for n in("base","view","seed","grad0","grad1")if n in images],2)}
def compare_images(actual,expected,label):
    need(set(actual)==set(expected),(label,"complete role census",set(actual),set(expected)))
    for role in expected:
        need(set(actual[role])==set(expected[role])==FIELDS,(label,role,"all17 fields"))
        for field in sorted(FIELDS):need(actual[role][field]==expected[role][field],(label,role,field,actual[role][field],expected[role][field]))
def validate_record(row,spec):
    need(row["spec"]==spec,"exact unchanged canonical136 recipe")
    before=input_images(spec);compare_images(row["stages"][0]["images"],before,"reference-before")
    need(row["stages"][0]["label"]=="before"and row["stages"][0]["leaf_grad_role"]is None,"no initial leaf gradient")
    for record in row["stages"]+row["release"]:
        need(record["relations"]==relation_map(record["images"],spec["seed_alias"]),"complete actual pair identities/Versions")
        for role,img in record["images"].items():
            need(set(img)==FIELDS and img["dtype"]==NAMES[spec["base"]["dtype"]],"complete actual public17")
            if role in before:need(img==before[role],"actual backward never mutates any complete input image")
    if spec["implementation_domain"]!="supported":
        expected="torch_error_for_declared_native_refusal"if spec["refusal"]=="wrong_shape"else"torch_success_for_declared_native_refusal"
        need(row["status"]==expected and len(row["stages"])==2,"Torch result remains independent of native scope")
        need(not any(row["final_weak_liveness"].values()),"all actual refused-scope Torch objects released")
        return dict(supported=False,full17_snapshots=sum(len(s["images"])for s in row["stages"]+row["release"]),mathematical_gradient_checked=False)
    need(row["status"]=="ok","supported actual backward succeeded")
    contribution=scatter(spec);dtype=spec["base"]["dtype"];images=copy.deepcopy(before);gradwords={};versions={};active=None;position=0
    def check(label):
        nonlocal position
        stage=row["stages"][position];position+=1
        need(stage["label"]==label and stage["leaf_grad_role"]==active,"exact actual backward/clear binding schedule")
        compare_images(stage["images"],images,label)
        need(all(stage["weak_liveness"].values()),"all created objects still privately or publicly alive at stage")
    check("before")
    def backward(role,label):
        if role not in gradwords:gradwords[role]=contribution.copy();versions[role]=1
        else:gradwords[role]=[add(a,b,dtype)for a,b in zip(gradwords[role],contribution)];versions[role]+=1
        images[role]=grad_snapshot(spec,gradwords[role],versions[role]);check(label)
    active="grad0"
    for turn in range(1,4):backward("grad0","backward"+str(turn))
    if spec["clear_grad"]:
        active=None;check("cleared");active="grad1";backward("grad1","backward4")
    order=(["base","view"]if spec["release_order"]=="base_then_view"else["view","base"])+["seed"]+(["grad1"]if spec["clear_grad"]else[])+["grad0"]
    need([s["released"]for s in row["release"]]==order,"complete literal public release order")
    for record in row["release"]:
        role=record["released"];del images[role]
        if role=="base"and"view"in images and spec["private_leaf_backward"]:backward(active,"private-leaf-backward")
        compare_images(record["images"],images,"after-release-"+role)
        live={name:(name in images or name=="base"and"view"in images)for name in record["weak_liveness"]}
        need(record["weak_liveness"]==live,"actual public/private Tensor lifetime")
    need(position==len(row["stages"])and not images and not any(row["final_weak_liveness"].values()),"complete actual stages and final reclamation")
    return dict(supported=True,full17_snapshots=sum(len(s["images"])for s in row["stages"]+row["release"]),mathematical_gradient_checked=True,
        backwards=3+int(spec["clear_grad"])+int(spec["private_leaf_backward"]),first_gradient_Version=1)
def validate(raw,report,recipes):
    specs=cases.rows();need(recipes==b"".join(cases.canonical(x)+b"\n"for x in specs),"whole independent recipes136")
    lines=raw.splitlines(keepends=True);need(len(lines)==136,"complete136 actual reference rows")
    checks=[];summary=[]
    for spec,line in zip(specs,lines):
        row=json.loads(line);need(line==cases.canonical(row)+b"\n","complete canonical raw observation")
        checks.append(validate_record(row,spec))
        summary.append(dict(index=spec["index"],status=row["status"],bytes=len(line),sha256=support.sha(line)))
    need(summary==report["rows"]and support.sha(raw)==report["observations"]["sha256"]and len(raw)==report["observations"]["bytes"],"complete136 report binds every full actual row")
    need(sum(x["supported"]for x in checks)==120 and sum(x["full17_snapshots"]for x in checks)==3440==report["counts"]["snapshots"],"fixed120/16 and all3440 actual snapshots")
    return dict(cases=136,supported=120,implementation_refusals=16,full17_snapshots=3440,fields=58480,
        pure_integer_IEEE_model=True,all_supported_actual_gradients_match=True,all_complete_input_images_unchanged=True,
        first_bound_grad_Version=1,checks=checks)
