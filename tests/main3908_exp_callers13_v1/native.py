"""Bounded public native observations; reuse the complete original transport and comparators."""
import math
import struct

def make_observer(base,forward,activation,model,Memory):
    class Observer(base.Observer):
        def __init__(self,*args):
            super().__init__(*args)
            self.numerical=dict(values=0,exact_words=0,finite_words=0,nan_words=0,infinity_words=0,
                max_absolute_error=0.0,max_relative_error_scaled_by_atol=0.0)
            self.activation_numerical=dict(words=0,NaN_classification=0,infinity=0,zero_sign=0,finite=0,
                max_absolute_error=0.0,max_relative_error=0.0)
            self.half_words=0

        def values(self,label,actual,expected,case):
            if case["comparison"]=="exact_half_words":
                self.check(label+" complete Half byte alignment",len(actual)%2,0)
                self.check(label+" all original Half word bytes",actual,expected)
                self.half_words+=len(actual)//2
            elif case["comparison"]=="original_activation_F32":
                activation.compare(actual,expected,label,self.activation_numerical)
            else:
                self.check(label+" original log-softmax policy",
                           case["comparison"],"original_forward_nograd_F32")
                forward.Observer.values(self,label,actual,expected,
                    {"comparison":"float32","rtol":1e-5,"atol":1e-6})

        def result(self,label,actual,observed,case):
            expected=self.expected(observed)
            self.check(label+" complete dtype/shape/strides/storage/version/AD metadata",
                {key:value for key,value in actual.items() if key not in ("logical","storage")},
                {key:value for key,value in expected.items() if key not in ("logical","storage")})
            for field in ("logical","storage"):
                self.values(label+" "+field,actual[field],expected[field],case)

        def setup_literal(self,case):
            spec=case["source"];raw=bytes.fromhex(spec["storage_hex"])
            if spec["strides"] is None:
                source=self.create(spec["dtype"],spec["shape"],raw,spec["requires_grad"])
                return source,[source],source
            backing=self.create(spec["dtype"],[spec["storage_count"]],raw,spec["requires_grad"])
            shape,strides=spec["shape"],spec["strides"]
            cfg=struct.pack("<10Q",len(shape),*shape,*([0]*(4-len(shape))),
                            *strides,*([0]*(4-len(shape))),spec["offset"])
            source=self.one(111,backing,self.wire.Payload(cfg),80)["value"]
            return source,[source,backing],backing
    return Observer

def execute_case(n,row,model,Memory):
    case=row["spec"]
    n.check("actual independent reference accepted the complete literal case",row["accepted"],True)
    generator,rng=n.begin()
    baseline=Memory(n.s.owner()["bytes"]).live_counts()
    source,handles,root=n.setup_literal(case)
    original,source_node=n.tensor(source)
    n.check("all literal input bytes and metadata equal actual pinned Torch",original,n.expected(row["input"]))
    command=model.command(case,source)
    status,records,before,after=n.issue(n.wire.packet([command]))
    n.check("actual public command status",status,0)
    n.check("complete matching public response",[r["opcode"] for r in records],[command[0]])
    result=records[0]["value"];actual,node=n.tensor(result)
    n.result("complete actual result",actual,row["result"],case)
    n.check("fresh result Tensor/Storage/Version",
        [result!=source,node[27]!=source_node[27],node[28]!=source_node[28]],[True,True,True])
    n.check("original input unchanged after public forward",n.tensor(source)[0],original)
    if not case["source"]["requires_grad"]:
        n.check("untracked forward preserves all84 input descriptor words",
            Memory(after["bytes"]).node(source),Memory(before["bytes"]).node(source))
    if case["source"]["requires_grad"]:
        seed_raw=bytes.fromhex(case["seed_hex"])
        seed=n.create(0,case["source"]["shape"],seed_raw,False)
        n.check("complete literal upstream gradient",n.tensor(seed)[0],n.expected(row["seed"]))
        n.check("original explicit-seed backward completed",n.one(29,result,seed)["value"],1)
        gradient=n.one(11,root);expected=row["gradient"]
        n.check("whole backing VJP count including view gaps",gradient["value"],expected["numel"])
        n.values("actual independent nonuniform VJP",gradient["payload"],
                 n.reference["blob"](expected["logical"]),case)
        n.check("seed unchanged after backward",n.tensor(seed)[0],n.expected(row["seed"]))
        n.one(41,seed)
    n.check("complete input unchanged after AD",n.tensor(source)[0],original)
    for token in handles:
        n.one(41,token)
    n.check("complete result survives releasing all public input capabilities",n.tensor(result)[0],actual)
    n.one(41,result)
    n.check("all8 Owner kinds return to original per-case baseline",
            Memory(n.s.owner()["bytes"]).live_counts(),baseline)
    n.end(generator,rng)
    return dict(index=case["index"],name=case["name"],family=case["family"],operation=case["operation"],
        accepted=True,explicit_seed_backward=case["source"]["requires_grad"],elements=math.prod(case["source"]["shape"]),
        original_full_Owner_and_frame_replay=True,actual_branch_instrumentation=False,
        complete_Half_words=n.half_words,original_activation_counters=n.activation_numerical,
        original_forward_nograd_counters=n.numerical,observer_checks=n.checks)
