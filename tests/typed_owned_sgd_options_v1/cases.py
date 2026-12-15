"""Frozen independent actual-Torch trajectories for typed SGD dampening/Nesterov."""
import hashlib,json,struct
REVISION="typed-owned-sgd-options-r1"
FROZEN_SHA256="aa6f04cdc268072a88c1de5f96acfe8782f208e6a0674efbe0c3e9ffce3242f0"
LABELS=["initial","initial-none-step","bound-0","step-0","zero-values","zero-step",
        "middle-clear","middle-none-step","bound-1","step-1","clear-2","bound-2","step-2",
        "clear-3","bound-3","step-3","final-clear","final-none-step","optimizer-dropped"]
FINITE={
 5:[0x3555,0xb555,0x3c01,0xbbff,0x0401,0x8401,0x0001,0x8001,10686,46735,45693,46105,42354,10597,14737,42265],
 6:[0x3eab,0xbeab,0x3f81,0xbf7f,0x0081,0x8081,0x0001,0x8001,48689,16176,16223,16142,15990,15940,16050,15874]}
GRADIENT={
 5:[13121,50393,49221,49625,49264,15032,49199,47600,15415,48275,13235,49513,13831,17826,51058,47876],
 6:[49227,16573,16370,16544,16295,48823,16336,16332,16178,16077,16054,16505,16569,15868,48576,49336]}
SPECIAL={
 5:[0x7c35,0xfc35,0x7e35,0xfe76,0x7c00,0xfc00,0,0x8000,0x3c00,0xbc00,0x7bff,0xfbff,1,0x8001,0x7fff,0xffff],
 6:[0x7f95,0xff95,0x7fd5,0xffe6,0x7f80,0xff80,0,0x8000,0x3f80,0xbf80,0x7f7f,0xff7f,1,0x8001,0x7fff,0xffff]}
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def f32_bits(value):return struct.unpack("<I",struct.pack("<f",value))[0]
def f32_value(bits):return struct.unpack("<f",struct.pack("<I",bits))[0]
def raw16(pattern,count,phase=0):
    return b"".join(pattern[(i+phase)%len(pattern)].to_bytes(2,"little") for i in range(count)).hex()
def config(mu,damp,wd,nesterov=False,maximize=False,lr=.1):
    return dict(lr_f32_bits=f32_bits(lr),momentum_f32_bits=f32_bits(mu),
        dampening_f32_bits=f32_bits(damp),weight_decay_f32_bits=f32_bits(wd),
        nesterov=nesterov,maximize=maximize)
PROFILES=[
 ("damp-quarter",config(.9,.25,0)),
 ("damp-decimal-decay",config(.1,.1,.1)),
 ("damp-one-maximize",config(.9,1,.1,maximize=True)),
 ("damp-negative",config(.9,-.5,0)),
 ("damp-over-one-maximize",config(.1,2,.1,maximize=True)),
 ("no-momentum-damp-ignored",config(0,2,0)),
 ("nesterov",config(.9,0,0,nesterov=True)),
 ("nesterov-negative-zero-decay-maximize",config(.1,-0.0,.1,nesterov=True,maximize=True))]

def parameter(name,dtype,rank,count,category="normal",phase=0):
    pp=FINITE[dtype];gg=GRADIENT[dtype]
    if category=="ieee-gradient":gg=SPECIAL[dtype]
    if category=="ieee-both":pp=SPECIAL[dtype];gg=list(reversed(SPECIAL[dtype]))
    return dict(name=name,dtype=dtype,rank=rank,count=count,shape=[count]+[1]*(rank-1),
        strides=[1]*rank,offset=0,parameter_raw16=raw16(pp,count,phase),
        gradient_raw16=[raw16(gg,count,phase+x) for x in (0,3,8,1)])
def trajectory(name,category,params,groups,active,profile,metadata=None):
    return dict(id=name,category=category,profile=profile,parameters=params,groups=groups,
        defaults=config(0,0,0),active_rounds=active,events=LABELS,
        foreach=False,fused=False,differentiable=False,gradient_origin="identity_as_strided_backward",
        defined_step_attempts=5,none_steps=3,zero_false_steps=1,metadata=metadata or {})
def single(name,category,p,cfg,profile,metadata=None):
    return trajectory(name,category,[p],[dict(parameters=[p["name"]],config=cfg)],
        [[p["name"]] for _ in range(4)],profile,metadata)
def cases():
    rows=[]
    for dtype in (5,6):
        for rank in (5,64):
            for count in (0,1,31,32,33,65):
                for profile,cfg in PROFILES:
                    rows.append(single(f"normal-d{dtype}-r{rank}-n{count}-{profile}","normal",
                        parameter("p",dtype,rank,count),dict(cfg),profile))
    for dtype in (5,6):
        for pi,(profile,cfg) in enumerate(PROFILES):
            for count in (1,31,32,33):
                rank=64 if count in (1,33) else 5
                category="ieee-both" if pi in (2,5,7) else "ieee-gradient"
                rows.append(single(f"ieee-d{dtype}-r{rank}-n{count}-{profile}","ieee",
                    parameter("p",dtype,rank,count,category,pi),dict(cfg),profile,
                    dict(data_kind=category,phase=pi)))
    damp_bits={5:(0xc77fdf00,0xc77fdf01,0x477fe100,0x477fe101),
               6:(0xff7f0000,0xff7f0001,0x7f7f0000,0x7f7f0001)}
    maxima={5:0x477fe000,6:0x7f7f0000}
    for dtype in (5,6):
        for count in (0,1,33):
            for index,bits in enumerate(damp_bits[dtype]):
                cfg=config(.1,0,0);cfg["dampening_f32_bits"]=bits
                rows.append(single(f"alpha-damp-d{dtype}-r64-n{count}-{bits:08x}","alpha",
                    parameter("p",dtype,64,count),cfg,"dampening-alpha-boundary",
                    dict(stage="momentum-add",boundary="at-max" if index%2==0 else "above-max",
                        derived_alpha_sign=1 if index<2 else -1)))
            for stage in ("nesterov-add","parameter-add"):
                for extra in (0,1):
                    bits=maxima[dtype]+extra;cfg=config(.1,0,.1,nesterov=True,maximize=True)
                    cfg["momentum_f32_bits" if stage=="nesterov-add" else "lr_f32_bits"]=bits
                    rows.append(single(f"alpha-{stage}-d{dtype}-r64-n{count}-{bits:08x}","alpha",
                        parameter("p",dtype,64,count),cfg,stage+"-boundary",
                        dict(stage=stage,boundary="at-max" if extra==0 else "above-max")))

    for dtype in (5,6):
        for count in (0,33):
            for stage in ("dampening","nesterov"):
                for duplicate in (False,True):
                    rank=64 if count==0 else 5
                    params=[parameter("early",5,rank,count,phase=1),
                            parameter("bad",dtype,rank,count,phase=3),
                            parameter("later",dtype,rank,count,phase=5),
                            parameter("skipped",dtype,rank,count,phase=7),
                            parameter("future",6,rank,count,phase=9)]
                    cfg=config(.1,0,.1,maximize=duplicate)
                    if stage=="dampening":cfg["dampening_f32_bits"]=damp_bits[dtype][1]
                    else:cfg.update(momentum_f32_bits=maxima[dtype]+1,nesterov=True)
                    fail_names=["bad","later","skipped"]
                    first=["early"]
                    if dtype==5:
                        params.append(parameter("good",6,rank,count,phase=11))
                        fail_names=["good"]*(2 if duplicate else 1)+fail_names
                        first.append("good")
                    elif duplicate:fail_names=["bad"]+fail_names
                    if stage=="dampening":first.append("bad")
                    later=["early"]+(["good"] if dtype==5 else [])+["bad","later","future"]
                    groups=[
                        dict(parameters=["early"]*(2 if duplicate else 1),config=dict(PROFILES[0][1])),
                        dict(parameters=fail_names,config=cfg),
                        dict(parameters=["future"],config=dict(PROFILES[7][1]))]
                    rows.append(trajectory(
                        f"mixed-{stage}-d{dtype}-r{rank}-n{count}-duplicate{int(duplicate)}",
                        "mixed",params,groups,[first,later,later,later],
                        "mixed-prefix-"+stage,
                        dict(failing_dtype=dtype,duplicate_occurrences=duplicate,
                             same_group_lower_precision_prefix=(dtype==5),
                             earlier_group_updates=True,later_group_not_entered_on_error=True,
                             skipped_parameter_always_none=True,
                             declared_stage=stage)))
    assert len(rows)==320 and len({r["id"] for r in rows})==320
    return rows
def coverage(rows):
    return dict(trajectories=len(rows),
        categories={k:sum(r["category"]==k for r in rows) for k in ("normal","ieee","alpha","mixed")},
        dtypes=sorted({p["dtype"] for r in rows for p in r["parameters"]}),
        ranks=sorted({p["rank"] for r in rows for p in r["parameters"]}),
        counts=sorted({p["count"] for r in rows for p in r["parameters"]}),
        profiles=[name for name,_ in PROFILES],defined_step_attempts=sum(r["defined_step_attempts"] for r in rows),
        none_steps=sum(r["none_steps"] for r in rows),zero_false_steps=sum(r["zero_false_steps"] for r in rows),
        population_sha256=digest(rows))
