"""New deterministic Tensor/Tensor matrix; no historical case generator is used."""
import argparse,json,math,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import DTYPES,broadcast,encode,logical_words,pin,read,save

OPS=("add","sub","mul","div")
TYPES=("float32","float64","complex64","complex128")
PAIRS=[(a,b) for a in TYPES for b in TYPES if a.startswith("complex") or b.startswith("complex")]

def finite(dtype,count,salt=0):
    base=(1.25,-2.5,0.75,3.125,-0.5,2.25,-1.75,0.625)
    if dtype=="bool":return bytes((i+salt)%2 for i in range(count))
    if dtype=="int64":return struct.pack("<"+str(count)+"q",*[(3,-2,5,1)[(i+salt)%4] for i in range(count)])
    _,_,fmt,lanes=DTYPES[dtype];parts=[]
    for i in range(count):
        x=base[(i+salt)%len(base)];y=base[(3*i+salt+3)%len(base)]
        if fmt=="d":x+=(1+(i+salt)%3)*2.0**-40;y-=(1+(i+salt)%2)*2.0**-41
        parts.extend((x,y) if lanes==2 else (x,))
    return struct.pack("<"+str(len(parts))+fmt,*parts)

def literal(dtype,shape,salt=0,requires_grad=False,words=None):
    shape=list(shape);raw=finite(dtype,math.prod(shape),salt) if words is None else words
    assert len(raw)==math.prod(shape)*DTYPES[dtype][1]
    return dict(kind="literal",dtype=dtype,shape=shape,requires_grad=requires_grad,words=raw.hex(),expected_words=raw.hex())

def view(dtype,kind,salt=0):
    if kind=="transpose":shape=[3,2];strides=[1,3];offset=0;base=literal(dtype,[2,3],salt)
    elif kind=="offset":shape=[2,3];strides=[5,1];offset=1;base=literal(dtype,[14],salt)
    elif kind=="overlap":shape=[2,3];strides=[0,1];offset=0;base=literal(dtype,[3],salt)
    else:raise AssertionError(kind)
    spec=dict(kind="view",dtype=dtype,shape=shape,strides=strides,offset=offset,base=base,requires_grad=False,layout=kind)
    spec["expected_words"]=logical_words(spec).hex();return spec

def chain(dtype):
    real="float32" if dtype=="complex64" else "float64"
    seed=view(real,"transpose",2)
    # Exact dyadic values keep this existing scalar-add setup independent of new pair arithmetic.
    seed["base"]["words"]=struct.pack("<6"+DTYPES[real][2],1.25,-2.5,0.75,3.125,-0.5,2.25).hex()
    seed["base"]["expected_words"]=seed["base"]["words"];seed["expected_words"]=logical_words(seed).hex()
    fmt=DTYPES[real][2]
    spec=dict(kind="scalar_result",dtype=dtype,shape=seed["shape"],requires_grad=False,real=seed,
              scalar_operation="add",scalar_words=struct.pack("<2"+fmt,1.0,2.0).hex())
    spec["expected_words"]=logical_words(spec).hex();return spec

def token(name,fmt):
    width=4 if fmt=="f" else 8;frac=23 if fmt=="f" else 52;exp=8 if fmt=="f" else 11
    sign=1<<(width*8-1);maxexp=(1<<exp)-1
    words={"pz":0,"nz":sign,"inf":maxexp<<frac,"ninf":sign|(maxexp<<frac),
           "nan":(maxexp<<frac)|(1<<(frac-1))|1,"nnan":sign|(maxexp<<frac)|(1<<(frac-1))|2,
           "tiny":1,"ntiny":sign|1,"normal":1<<frac,"nnormal":sign|(1<<frac),
           "max":((maxexp-1)<<frac)|((1<<frac)-1),"nmax":sign|((maxexp-1)<<frac)|((1<<frac)-1)}
    if name in words:return words[name].to_bytes(width,"little")
    if name=="oneulp":
        word=int.from_bytes(struct.pack("<"+fmt,1.0),"little")+1;return word.to_bytes(width,"little")
    return struct.pack("<"+fmt,float(name))

IEEE=(
 ("signed_zero",(("pz","pz"),("nz","nz")),(("1","nz"),("-1","pz"))),
 ("zero_denominator",(("1","-1"),("-1","1")),(("pz","nz"),("nz","pz"))),
 ("infinite_left",(("inf","1"),("ninf","-1")),(("1","2"),("-2","1"))),
 ("infinite_right",(("1","2"),("-1","-2")),(("inf","1"),("1","ninf"))),
 ("both_infinite",(("inf","ninf"),("ninf","inf")),(("inf","inf"),("ninf","inf"))),
 ("nan_real",(("nan","1"),("2","nnan")),(("1","1"),("nan","2"))),
 ("nan_imaginary",(("1","nnan"),("nan","2")),(("nnan","1"),("2","3"))),
 ("subnormal",(("tiny","ntiny"),("normal","tiny")),(("1","2"),("0.5","-1"))),
 ("extreme_finite",(("max","max"),("nmax","normal")),(("2","-1"),("-2","1"))),
 ("tiny_denominator",(("1","-1"),("-1","1")),(("normal","tiny"),("nnormal","tiny"))),
 ("cancellation",(("oneulp","1"),("1","-1")),(("1","-1"),("oneulp","1"))),
 ("quotient_rounding",(("2.5","-0.75"),("-1.25","3.5")),(("0.25","1.5"),("-2.5","0.125"))),
)

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--oracle-profile",type=Path,required=True)
    args=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    assert not args.output.exists()
    profile_raw,profile_identity=read(args.oracle_profile);profile=json.loads(profile_raw)
    cases=[];negative=[]
    def add(family,a,b,op,detail=None):
        shape=broadcast(a["shape"],b["shape"])
        assert len(shape)<=4 and (math.prod(shape)<=256 or math.prod(shape)==0)
        assert not a["requires_grad"] and not b["requires_grad"]
        assert a["dtype"].startswith("complex") or b["dtype"].startswith("complex")
        cases.append(dict(id="p"+str(len(cases)).zfill(4),family=family,detail=detail,op=op,left=a,right=b,expected_shape=shape))
    core=(("scalar_scalar",[],[]),("scalar_matrix",[],[2,3]),("matrix_scalar",[2,3],[]),
          ("equal_matrix",[2,3],[2,3]),("two_way_broadcast",[1,3],[2,1]))
    for a,b in PAIRS:
        for detail,sa,sb in core:
            for op in OPS:add("dtype_and_promotion",literal(a,sa,1),literal(b,sb,4),op,detail)
    for a,b in (("complex64","complex64"),("complex128","complex128"),("complex64","float64"),("float64","complex64")):
        for detail,sa,sb in (("rank3",[2,1,3],[1,4,1]),("rank4",[2,1,2,3],[1,3,1,1]),("output256",[16,1],[1,16])):
            for op in OPS:add("rank_and_capacity",literal(a,sa,2),literal(b,sb,5),op,detail)
    for a,b in PAIRS:
        for detail,sa,sb in (("empty01",[0,3],[1,3]),("empty_large_rank4",[2,0,1,262144],[1,1,3,1])):
            for op in OPS:add("empty_broadcast",literal(a,sa,1),literal(b,sb,3),op,detail)
    for cd in ("complex64","complex128"):
        for rd in ("float32","float64"):
            for layout in ("transpose","offset","overlap"):
                for reverse in (False,True):
                    for op in OPS:
                        r=view(rd,layout,1);c=literal(cd,r["shape"],4);a,b=(r,c) if reverse else (c,r)
                        add("real_view",a,b,op,dict(layout=layout,real_on_left=reverse))
    for cd in ("complex64","complex128"):
        for other in TYPES:
            for reverse in (False,True):
                for op in OPS:
                    c=chain(cd);o=literal(other,c["shape"],3);a,b=(o,c) if reverse else (c,o)
                    add("complex_result_chain",a,b,op,dict(chain_on_left=not reverse,existing_scalar_kind=1))
    for dtype in ("complex64","complex128"):
        fmt=DTYPES[dtype][2]
        for family,left,right in IEEE:
            a=literal(dtype,[2],words=b"".join(token(x,fmt) for pair in left for x in pair))
            b=literal(dtype,[2],words=b"".join(token(x,fmt) for pair in right for x in pair))
            for op in OPS:add("ieee_components",a,b,op,dict(tokens=family,left=left,right=right))
    def reject(family,a,b,op,torch_expectation):
        negative.append(dict(id="n"+str(len(negative)).zfill(3),family=family,op=op,left=a,right=b,
                             expected_native_status=5,torch_expectation=torch_expectation))
    for cd in ("complex64","complex128"):
        rd="float32" if cd=="complex64" else "float64"
        for op in OPS:
            reject("incompatible_broadcast",literal(cd,[2,3],1),literal(cd,[2,2],4),op,"reject")
            reject("output272",literal(cd,[16,1],1),literal(cd,[1,17],4),op,"accept")
            reject("rank5_real",literal(cd,[],1),literal(rd,[1,1,1,1,2],4),op,"accept")
        for reverse in (False,True):
            for op in OPS:
                c=literal(cd,[2,3],1);r=literal(rd,[2,3],4,requires_grad=True);a,b=(r,c) if reverse else (c,r)
                reject("requires_grad",a,b,op,"accept")
    for dtype in ("bool","int64"):
        for op in OPS:reject("unsupported_tensor_dtype",literal("complex64",[2],1),literal(dtype,[2],4),op,"observe")
    assert len(cases)==640 and len(negative)==48
    for row in cases+negative:
        for spec in (row["left"],row["right"]):assert logical_words(spec).hex()==spec["expected_words"]
    fixture=dict(schema="heptatorch.complex-tensor-pair.frozen.v1",cases=cases,negative_cases=negative,
        reference=profile["reference"],comparison_policy=profile["comparison_policy"],
        native_contract=dict(tensor_kind_bias=256,legacy_scalar_kind_bias=0,no_autograd=True,rank_max=4,
            nonempty_output_max=256,empty_large_legal_dimensions=True,right_aligned_broadcast=True,
            complex_inputs="dense constructors and legal binary results, including transposed dense order",
            real_inputs="existing valid transpose, offset and overlapping views",ordinary_rejection_status=5),
        provenance=dict(generator="new explicit deterministic test specification",historical_screened_generator_used=False,
                        ieee_policy_source=profile["source_fixture"],qualification_transfer=False))
    args.output.mkdir(parents=True,exist_ok=False);raw=encode(fixture);save(args.output/"cases-v1.json",raw)
    source=Path(__file__).resolve().parent
    files={name:pin(read(source/name)[0]) for name in ("common.py","make_fixture.py","capture.py","verify.py")}
    plan=dict(schema="heptatorch.complex-tensor-pair.plan.v1",status="FROZEN_BEFORE_ANY_PAIR_REFERENCE_OR_NATIVE_OBSERVATION",
              fixture=pin(raw),positive_cases=640,negative_cases=48,source_files=files,oracle_profile=profile_identity,
              native_image=None,bindings=None,original35_qualified=False,source33_qualified=False,default_promoted=False)
    save(args.output/"frozen-plan.json",encode(plan));assert read(args.oracle_profile)[1]==profile_identity
    print(json.dumps(dict(status=plan["status"],fixture=pin(raw),positive_cases=640,negative_cases=48),sort_keys=True),flush=True)
if __name__=="__main__":main()
