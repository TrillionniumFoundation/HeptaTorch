#!/usr/bin/env python3
"""Independent integer reverse-topological Add model and whole actual92 records.
No Torch, native image, production HIA or production arithmetic helper is used.
"""
import copy,itertools,json,math,struct
from pathlib import Path
import cases,support
need=support.need
path=Path(__file__).resolve().parent/"frozen/model221.py"
need(support.identity(path)["sha256"]=="b2f4fd370a2b9916535be493b9708cf20d3573e9dfe9eaf55d7cd7bf912db87c","whole frozen integer IEEE primitive")
old=support.load(path,"terminal_add92_integer_primitives")
FIELDS,NAMES,contiguous,compare_images=old.FIELDS,old.NAMES,old.contiguous,old.compare_images
def add(a,b,dtype):
    x,sx=old.decode(a,dtype);y,sy=old.decode(b,dtype)
    if x is None or y is None:
        need(x is not None or y is not None or sx==sy,"no opposite infinity input in finite native domain")
        return a if x is None else b
    single=old.encode(x+y,0,int(x==y==0 and sx==sy==1))
    value,sign=old.decode(single,0)
    if value is None:
        f,e,_=old.FORMATS[dtype];return(sign<<(f+e))|(((1<<e)-1)<<f)
    return old.encode(value,dtype,sign)
def tensor_snapshot(g,role,version=0):
    mapped="base"if role.startswith("leaf")else role
    value=old.snapshot(g,mapped,version)
    if role=="sum":value.update(requires_grad=1,is_leaf=False,grad_fn="AddBackward0")
    return value
def input_images(spec):
    result={}
    for role,g in zip(cases.leaf_roles(spec),spec["leaves"]):
        result[role]=tensor_snapshot(g,role,int(spec["refusal"]=="stale_left"and role=="leaf0"))
    for g in spec["views"]:
        leaf=cases.leaf_of(spec,g["role"]);index=int(leaf[4:])
        result[g["role"]]=tensor_snapshot(dict(spec["leaves"][index],**g),g["role"],result[leaf]["version"])
    left=list(struct.unpack("<4H",bytes.fromhex(result[spec["left"]]["logical_hex"])))
    right=list(struct.unpack("<4H",bytes.fromhex(result[spec["right"]]["logical_hex"])))
    words=[add(a,b,spec["dtype"])for a,b in zip(left,right)]
    result["sum"]=tensor_snapshot(cases.descriptor(spec["dtype"],spec["rank"],4,0,words),"sum")
    result["seed"]=tensor_snapshot(spec["seed"],"seed")
    return result
def parents(spec,role):
    if role=="sum":return[spec["left"],spec["right"]]
    views={x["role"]:x for x in spec["views"]}
    return[views[role]["parent"]]if role in views else[]
def graph(spec,role):
    order=[role];indices={role:0};nodes=[]
    for current in order:
        edges=[]
        for parent in parents(spec,current):
            if parent not in indices:indices[parent]=len(order);order.append(parent)
            edges.append(dict(node=indices[parent],output=0))
        leaf=current if current.startswith("leaf")else None
        name="AccumulateGrad"if leaf is not None else"AddBackward0"if current=="sum"else"AsStridedBackward0"
        nodes.append(dict(index=indices[current],name=name,edges=edges,leaf=leaf))
    return dict(root=0,nodes=nodes)
def geometry(spec,role):
    if role.startswith("leaf"):return spec["leaves"][int(role[4:])]
    return next(x for x in spec["views"]if x["role"]==role)
def contributions(spec,root):
    seed=bytes.fromhex(tensor_snapshot(spec["seed"],"seed")["logical_hex"])
    words=list(struct.unpack("<"+"H"*(len(seed)//2),seed));pending={}
    def push(role,value):
        if role in pending:
            need(len(value)==len(pending[role]),"complete reverse-topological fan-in shape")
            pending[role]=[add(a,b,spec["dtype"])for a,b in zip(pending[role],value)]
        else:pending[role]=value.copy()
    if root=="sum":
        for parent in parents(spec,root):push(parent,words)
    else:push(root,words)
    for child in reversed(spec["views"]):
        name=child["role"]
        if name not in pending:continue
        value=pending.pop(name);parent=geometry(spec,child["parent"])
        need(len(value)==math.prod(child["shape"]),"complete child cotangent")
        delta=child["storage_offset_elements"]-parent["storage_offset_elements"]
        need(0<=delta<=math.prod(parent["shape"])-len(value),"each real parent visible interval")
        target=[0]*math.prod(parent["shape"]);target[delta:delta+len(value)]=value;push(child["parent"],target)
    need(set(pending)<=set(cases.leaf_roles(spec)),"all edges traversed once to unique actual leaves")
    return pending
def first_version(spec,root):
    if root!="sum":return 1
    left=cases.ancestors(spec,spec["left"]);right=cases.ancestors(spec,spec["right"])
    if left[-1]!=right[-1]:return 1
    common=next(n for n in left if n in right)
    return 0 if common.startswith("leaf")else 1
def grad_snapshot(spec,leaf,words,version):
    g=geometry(spec,leaf)
    return tensor_snapshot(cases.descriptor(spec["dtype"],spec["rank"],math.prod(g["shape"]),0,words),"grad",version)
def relation_map(spec,images):
    def group(role):return cases.leaf_of(spec,role)if role.startswith("v")else role
    return{a+"--"+b:dict(same_tensor=False,same_storage=group(a)==group(b),
        left_version=images[a]["version"],right_version=images[b]["version"])
        for a,b in itertools.combinations([n for n in [*cases.leaf_roles(spec),*[g["role"]for g in spec["views"]],"sum","seed",*[cases.gradient_role(i,leaf)for i in(0,1)for leaf in (list(reversed(cases.leaf_roles(spec)))if spec["refusal"]=="late_second_leaf_overflow"else cases.leaf_roles(spec))]]if n in images],2)}
def leaf_alive(spec,images,leaf):
    return leaf in images or"sum"in images or any(n.startswith("v")and cases.leaf_of(spec,n)==leaf for n in images)
def validate_record(row,spec):
    need(row["spec"]==spec,"all complete fixed92 input fields")
    plan=cases.plan(spec);events=row["events"]
    need(len(events)==len(plan)and[{k:e[k]for k in p}for e,p in zip(events,plan)]==plan,"entire predetermined event/root/release plan")
    supported=spec["implementation_domain"]=="supported"
    expected="ok"if supported else"torch_error_for_declared_native_refusal"if spec["refusal"]=="wrong_shape"else"torch_success_for_declared_native_refusal"
    need(row["status"]==expected,"actual Torch result remains independent of native-domain refusal")
    before=input_images(spec);compare_images(events[0]["images"],before,"complete actual input/forward snapshots")
    images=copy.deepcopy(before);active={n:None for n in cases.leaf_roles(spec)};words={};versions={};round_number=0
    backwards=0
    for event in events:
        action,label=event["action"],event["label"]
        for name,image in event["images"].items():
            need(set(image)==FIELDS,"complete17 actual image")
            if name in before:need(image==before[name],"no backward changes any full source/seed/Add image")
        need(event["relations"]==relation_map(spec,event["images"]),"all actual public identity and storage/version relationships")
        if supported:
            if action=="backward":
                contribution=contributions(spec,event["root"])
                for leaf,value in contribution.items():
                    if active[leaf]is None:
                        role=cases.gradient_role(round_number,leaf);need(role not in images,"new real gradient role")
                        active[leaf]=role;words[role]=value;versions[role]=first_version(spec,event["root"])
                    else:
                        role=active[leaf];words[role]=[add(a,b,spec["dtype"])for a,b in zip(words[role],value)];versions[role]+=1
                    images[role]=grad_snapshot(spec,leaf,words[role],versions[role])
                backwards+=1
            elif action=="clear":
                for leaf in active:active[leaf]=None
                round_number+=1
            elif action in("release","release-if-present"):
                need(label in images,"release one real expected public wrapper");del images[label]
            compare_images(event["images"],images,(spec["index"],label))
            need(event["leaf_grad_roles"]=={n:active[n]if leaf_alive(spec,images,n)else None for n in active},"actual unique leaf binding throughout retained graph lifetime")
            need(event["graphs"]=={n:graph(spec,n)for n in images if n=="sum"or n.startswith("v")},"entire actual Add and view DAG, including repeated edge identity")
        live={n:(leaf_alive(spec,event["images"],n)if n.startswith("leaf")else n in event["images"])for n in event["weak_liveness"]}
        need(live==event["weak_liveness"],"complete actual public wrappers and private leaf lifetimes")
    need(not events[-1]["images"]and not any(row["final_weak_liveness"].values()),"all actual objects finally released")
    need(not supported or backwards==7,"all seven actual backward stages per supported input")
    return dict(supported=supported,independent_integer_reverse_topology_math_checked=supported,
        full17_snapshots=sum(len(e["images"])for e in events),
        backwards=sum(e["action"]=="backward"for e in events),
        backward_attempts=sum(e["action"]in("backward","refused-backward")for e in events),
        native_boundary_Torch_gradient_math_not_claimed=not supported)
def validate(raw,report,recipes):
    specs=cases.rows();need(recipes==b"".join(cases.canonical(s)+b"\n"for s in specs),"complete frozen92 inputs")
    lines=raw.splitlines(keepends=True);need(len(lines)==92,"all actual92 records")
    checks=[];rows=[]
    for spec,line in zip(specs,lines):
        row=json.loads(line);need(line==cases.canonical(row)+b"\n","all actual reference record bytes canonical")
        checks.append(validate_record(row,spec));rows.append(dict(index=spec["index"],status=row["status"],bytes=len(line),sha256=support.sha(line)))
    need(rows==report["rows"]and dict(bytes=len(raw),sha256=support.sha(raw))==report["observations"],"all row and full raw hashes")
    snapshots=sum(x["full17_snapshots"]for x in checks);backwards=sum(x["backwards"]for x in checks);attempts=sum(x["backward_attempts"]for x in checks)
    need(sum(x["supported"]for x in checks)==64 and snapshots==report["full17_snapshots"]and 17*snapshots==report["fields"]
        and backwards==report["backwards"]==452 and attempts==report["backward_attempts"]==476,"entire64/28,452/476,full17 population")
    return dict(cases=92,supported=64,native_domain_refusals=28,backwards=backwards,backward_attempts=attempts,
        full17_snapshots=snapshots,fields=17*snapshots,all64_supported_math_independently_checked=True,
        reverse_topological_two_leaf_and_shared_tail_fan_in=True,checks=checks)
