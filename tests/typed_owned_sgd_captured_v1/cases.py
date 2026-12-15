"""Independent fixed populations for captured typed SGD exception side effects."""
import hashlib
import json
import struct
REVISION="typed-owned-sgd-captured-r1"
FROZEN_SHA256="cbffdc485f7550144b767974e33e8179b4f45470d913704e88dfc0485f1832b2"
LABELS=["initial","initial-none-step","bootstrap-bound","bootstrap-step","bootstrap-cleared",
        "attempt-bound","attempt-result","cleared","none-after-error","optimizer-dropped"]
def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def f32_bits(value):return struct.unpack("<I",struct.pack("<f",value))[0]
def f32_value(bits):return struct.unpack("<f",struct.pack("<I",bits))[0]
def raw16(pattern,count):
    return b"".join(pattern[i%len(pattern)].to_bytes(2,"little") for i in range(count)).hex()
def parameter(name,dtype,count):
    rank=64 if count in (0,33) else 5
    p=[0x3c00,0xb800,0x0000] if dtype==5 else [0x3f80,0xbf00,0x0000]
    g=[0x3400,0xb400,0x3800] if dtype==5 else [0x3e80,0xbe80,0x3f00]
    return dict(name=name,dtype=dtype,rank=rank,count=count,shape=[count]+[1]*(rank-1),
        strides=[1]*rank,offset=0,parameter_raw16=raw16(p,count),gradient_raw16=raw16(g,count))
def config(mu,kind=None,dtype=None):
    result=dict(lr_f32_bits=f32_bits(0.125),momentum_f32_bits=f32_bits(mu),
        dampening_f32_bits=0,weight_decay_f32_bits=0,nesterov=False,maximize=False)
    if kind is not None:
        result["weight_decay_f32_bits" if kind=="wd" else "lr_f32_bits"]={5:0x477fe001,6:0x7f7f0001}[dtype]
    return result
def row(family,dtype,count,mu,kind,bootstrap,active,params,groups,fault):
    return dict(id=f"{family}-d{dtype}-n{count}-mu{f32_bits(mu):08x}-{kind}-boot{int(bool(bootstrap))}-active{int(bool(active))}",
        family=family,failing_dtype=dtype,count=count,momentum_f32_bits=f32_bits(mu),
        failure_kind=kind,defaults=config(0.0),parameters=params,groups=groups,
        bootstrap_active=bootstrap,attempt_active=active,declared_fault=fault,events=LABELS,
        foreach=False,fused=False,differentiable=False,gradient_origin="identity_as_strided_backward")
def cases():
    rows=[]
    for dtype in (5,6):
        for count in (0,1,33):
            for mu in (0.0,0.1):
                for kind in ("wd","lr"):
                    for defined in (False,True):
                        p=parameter("bad",dtype,count)
                        rows.append(row("single",dtype,count,mu,kind,[],["bad"] if defined else [],[p],
                            [dict(parameters=["bad"],config=config(mu,kind,dtype))],
                            dict(group=0,occurrence=0,parameter="bad",kind=kind,dtype=dtype)))
    for count in (0,1,33):
        for mu in (0.0,0.1):
            for kind in ("wd","lr"):
                for bootstrap in (False,True):
                    params=[parameter("good",6,count),parameter("bad",5,count)]
                    rows.append(row("same-group-prefix",5,count,mu,kind,["good"] if bootstrap else [],
                        ["good","bad"],params,[dict(parameters=["good","bad"],config=config(mu,kind,5))],
                        dict(group=0,occurrence=1,parameter="bad",kind=kind,dtype=5)))
    for count in (0,33):
        for kind in ("wd","lr"):
            for bootstrap in (False,True):
                params=[parameter("good",6,count),parameter("bad",5,count)]
                rows.append(row("duplicate-prefix",5,count,0.1,kind,["good"] if bootstrap else [],
                    ["good","bad"],params,[dict(parameters=["good","good","bad"],config=config(0.1,kind,5))],
                    dict(group=0,occurrence=2,parameter="bad",kind=kind,dtype=5)))
    for dtype in (5,6):
        for count in (0,33):
            for mu in (0.0,0.1):
                for kind in ("wd","lr"):
                    params=[parameter("early",6,count),parameter("bad",dtype,count),
                            parameter("later",dtype,count),parameter("skipped",dtype,count),parameter("future",6,count)]
                    groups=[dict(parameters=["early"],config=config(mu)),
                            dict(parameters=["bad","later","skipped"],config=config(mu,kind,dtype)),
                            dict(parameters=["future"],config=config(mu))]
                    rows.append(row("multiple-groups",dtype,count,mu,kind,[],["early","bad","later","future"],
                        params,groups,dict(group=1,occurrence=0,parameter="bad",kind=kind,dtype=dtype)))
    assert len(rows)==96 and len({r["id"] for r in rows})==96
    if FROZEN_SHA256:assert digest(rows)==FROZEN_SHA256
    return rows
def coverage(rows):
    return dict(cases=len(rows),families={k:sum(r["family"]==k for r in rows) for k in sorted({r["family"] for r in rows})},
        counts=sorted({r["count"] for r in rows}),failing_dtypes=sorted({r["failing_dtype"] for r in rows}),
        momentums=sorted({r["momentum_f32_bits"] for r in rows}),failure_kinds=sorted({r["failure_kind"] for r in rows}),
        initial_none_controls=len(rows),attempt_none_controls=sum(not r["attempt_active"] for r in rows),
        existing_state_bootstrap_cases=sum(bool(r["bootstrap_active"]) for r in rows))
