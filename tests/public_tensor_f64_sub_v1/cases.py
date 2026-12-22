"""Independent exact-word F64 subtraction population; all arithmetic is actual backend work."""
import re
from types import SimpleNamespace

WIDTHS={4:8}
DTYPES={4:"float64"}
IDS=("00-scalar-implicit","01-positive-zero-seed","02-negative-zero-seed",
     "03-vector3-asymmetric-seed","04-matrix2x2-signed-zero","05-rank3-tail17",
     "06-rank4","07-empty-vector","08-empty-matrix","09-same-leaf-x-minus-x",
     "10-repeat-backward-accumulation","11-values-mutated-after-forward")

def need(value,message):
    if not value:
        raise ValueError("F64 sub12: "+message)

def count(shape):
    need(type(shape) is list and len(shape)<=4
         and all(type(x) is int and 0<=x<=256 for x in shape),"rank0..4 finite shape")
    n=1
    for x in shape:
        n*=x
    need(n<=256,"unchanged finite binary operand domain")
    return n

def word_bytes(words,code=4):
    need(code==4 and type(words) is list and all(
         type(x) is str and re.fullmatch("[0-9a-f]{16}",x) for x in words),
         "whole binary64 words without host floating conversion")
    return b"".join(int(x,16).to_bytes(8,"little") for x in words)

def physical_literal(words,shape,strides,code):
    raw=word_bytes(words,code)
    need(strides is None and len(raw)==count(shape)*8,"exact contiguous F64 literal")
    return raw,list(shape),None

def failure_contract(spec):
    return None

def specifications(plan):
    need(plan["schema"]=="heptatorch.f64-sub.finite-cases.v1"
        and plan["population"]==12 and plan["native_comparisons_planned"]==24
        and plan["actual_CPython"] is plan["actual_native"] is plan["actual_Torch"] is False
        and tuple(x["id"] for x in plan["cases"])==IDS,"complete fixed SOURCE fixture")
    rows=[]
    for index,original in enumerate(plan["cases"]):
        need(original["dtype"]=="float64" and original["operation"]=="sub"
            and original["wire_opcode"]==original["wire_binary_operation"]==2
            and original["requires_grad"]==[True,True]
            and original["retain_result_gradient"] is True,"exact tracked alpha-one subtraction")
        n=count(original["shape"])
        need(len(word_bytes(original["left_words"]))==8*n,"complete left input")
        shared=original["alias"]=="same-tensor-object"
        need(shared==(index==9),"one exact same-object alias case")
        if shared:
            need(original["right_words"] is None,"alias has no second constructor")
        else:
            need(original["alias"]=="distinct-leaves"
                 and len(word_bytes(original["right_words"]))==8*n,"complete right input")
        seeds=original["seed_words"]
        need(type(seeds) is list and len(seeds)==(2 if index==10 else 1),"complete backward sequence")
        for seed in seeds:
            need((seed is None and index==0 and n==1)
                 or (seed is not None and len(word_bytes(seed))==8*n),"whole seed, including empty")
        mutations=original.get("mutations_after_forward",[])
        need(len(mutations)==(2 if index==11 else 0),"fixed no-Saved mutation population")
        for row in mutations:
            need(row["operand"] in ("left","right") and len(word_bytes(row["words"]))==8*n,
                 "complete same-shape no-grad replacement")
        # Reversible API adaptation only: original fixture is unchanged and remains in the report.
        rows.append(dict(original,dtype=4,source_dtype=original["dtype"],
                         expected_reference_failure=False))
    return rows

def case_class(T):
    class SubCase(T.Case):
        def program(self):
            s=self.spec
            self.literal("input",s["left_words"],s["shape"],None,True)
            shared=s["alias"]=="same-tensor-object"
            right="input" if shared else "right"
            if not shared:
                self.literal(right,s["right_words"],s["shape"],None,True)
            left_before=self.snapshot("left-before","input")
            right_before=self.snapshot("right-before",right)
            self.check(left_before["requires_grad"] and left_before["leaf"]
                and right_before["requires_grad"] and right_before["leaf"],
                "both actual subtraction operands are tracked leaves")
            self.scalar_fact("same-operand-object",self.objects["input"] is self.objects[right])
            self.check((self.objects["input"] is self.objects[right])==shared,"exact intended alias")
            if shared:
                self.check(left_before["storage_identity"]==right_before["storage_identity"]
                    and left_before["version_identity"]==right_before["version_identity"],
                    "same operand retains actual Storage and Version identity")
            self.stage="sub"
            self.call("sub",dict(left="input",right=right),
                      lambda:self.objects["input"].sub(self.objects[right]),"output")
            self.call("retain",dict(input="output"),lambda:self.objects["output"].retain_grad())
            output=self.snapshot("output-before","output")
            self.check(output["shape"]==s["shape"] and output["requires_grad"] and not output["leaf"],
                       "actual F64 same-shape tracked subtraction output")
            current={"input":left_before,right:right_before}
            for i,mutation in enumerate(s.get("mutations_after_forward",[])):
                self.stage="mutation"
                destination="input" if mutation["operand"]=="left" else right
                name="mutation-"+str(i)
                self.literal(name,mutation["words"],s["shape"],None,False)
                self.snapshot(name+"-literal",name)
                before=self.snapshot(name+"-before",destination)
                self.call("copy_no_grad",dict(destination=destination,source=name),
                    lambda d=destination,n=name:self.backend.copy_no_grad(self.objects[d],self.objects[n]))
                after=self.snapshot(name+"-after",destination)
                self.check(after["version"]==before["version"]+1
                    and after["storage_identity"]==before["storage_identity"]
                    and after["version_identity"]==before["version_identity"]
                    and after["logical_hex"]==word_bytes(mutation["words"]).hex(),
                    "actual no-grad copy keeps storage and bumps the existing Version once")
                current[destination]=after
            previous={}
            for index,words in enumerate(s["seed_words"]):
                self.stage="seed";seed=None;seed_before=None
                if words is not None:
                    seed="seed-"+str(index)
                    self.literal(seed,words,s["shape"],None,False)
                    seed_before=self.snapshot(seed+"-before",seed)
                self.stage="backward"
                self.backward(seed,s.get("retain_graph",False))
                for role,name in (("left","input"),("right",right),("retained-result","output")):
                    label="step-"+str(index)+"/"+role
                    grad=self.gradient(name,label+"-gradient")
                    self.check(grad is not None,"complete actual gradient "+label)
                    canonical=self.gradient(name,label+"-canonical")
                    self.scalar_fact(label+"/canonical",canonical is grad)
                    self.check(canonical is grad,"original canonical gradient getter "+label)
                    snap=self.snapshot(label+"/gradient",label+"-gradient")
                    self.check(snap["shape"]==s["shape"] and snap["dtype"]=="float64",
                               "gradient preserves the actual parent geometry "+label)
                    if role in previous:
                        self.scalar_fact(label+"/same-existing-binding",previous[role] is grad)
                    previous[role]=grad
                self.scalar_fact("step-"+str(index)+"/same-parent-gradient",
                                 previous["left"] is previous["right"])
                self.check((previous["left"] is previous["right"])==shared,
                           "same-object alias has one canonical parent gradient")
                if seed is not None:
                    after=self.snapshot(seed+"-after",seed)
                    self.check(T.semantic(seed_before)==T.semantic(after),
                               "complete incoming seed remains unchanged")
            self.stage="readback"
            for label,name in (("left","input"),("right",right)):
                after=self.snapshot(label+"-after",name)
                self.check(T.semantic(after)==T.semantic(current[name]),
                           "backward preserves complete current operand bytes and metadata "+label)
            self.check(T.semantic(self.snapshot("output-after","output"))==T.semantic(output),
                       "backward preserves the complete forward result")
            self.result["status"]="OBSERVED_COMPLETE_TYPED_CUMSUM_ACTIONS"
    return SubCase

def observe(C,T,backend,plan,persist,report):
    specs=specifications(plan);rows=[]
    report["complete_population_progress"]=rows
    report["complete_fixed_subtraction_plan"]=plan
    P=SimpleNamespace(WIDTHS=WIDTHS,DTYPES=DTYPES,physical_literal=physical_literal,
                      word_bytes=word_bytes,failure_contract=failure_contract)
    K=case_class(T)
    for ordinal,spec in enumerate(specs):
        case=K(C,P,backend,spec)
        try:
            value=case.execute()
        except BaseException:
            report["complete_failed_typed_case"]=case.result
            raise
        row=dict(ordinal=ordinal,id=spec["id"],status="RETURNED_STORAGE_PENDING",
                 complete_result=value,complete_durable_case_receipt=None)
        rows.append(row)
        fact=persist(ordinal,spec["id"],value)
        C.need(fact["identity"]==C.identity(C.encode(value))
            and C.whole(fact["path"],fact["identity"])[1]==fact,
            "entire sub case durable before any next case")
        row.update(status="COMPLETE_CASE_SAVED",complete_durable_case_receipt=fact)
        backend.collect()
    C.need(len(rows)==12 and all(x["status"]=="COMPLETE_CASE_SAVED" for x in rows),
           "all twelve independent actual cases")
    return dict(population="sub12",cases=12,complete_original_cases=rows,
        actual_native=backend.kind=="native",actual_Torch=backend.kind=="pinned-Torch",
        original126_replaced=False,full_PyTorch_qualification=False)

def expected_case(C,P,spec,case,counts,handles):
    """Fixed-fixture admission in addition to the complete unchanged Owner/frame reader."""
    right="input" if spec["alias"]=="same-tensor-object" else "right"
    literals={"input":(spec["left_words"],True)}
    if right=="right":
        literals[right]=(spec["right_words"],True)
    for i,seed in enumerate(spec["seed_words"]):
        if seed is not None:
            literals["seed-"+str(i)]=(seed,False)
    for i,row in enumerate(spec.get("mutations_after_forward",[])):
        literals["mutation-"+str(i)]=(row["words"],False)
    actual={row["output"]:row["arguments"] for row in case["complete_operations"]
            if row["operation"]=="literal"}
    expected={}
    for name,(words,tracked) in literals.items():
        expected[name]=dict(dtype=4,shape=spec["shape"],logical_shape=spec["shape"],
                            storage_hex=word_bytes(words).hex(),requires_grad=tracked)
    C.need(actual==expected and len(actual)==counts.get(97,0),"every exact fixture word reaches HIA")
    operations=case["complete_operations"]
    binary=[row for row in operations if row["operation"]=="sub"]
    C.need(len(binary)==1 and binary[0]["arguments"]==dict(left="input",right=right)
        and binary[0]["output"]=="output" and counts.get(2,0)==1,
        "the actual operation is exactly one direct subtraction, without a composite substitute")
    backwards=[row["arguments"] for row in operations if row["operation"]=="backward"]
    C.need(backwards==[dict(output="output",seed=None if seed is None else "seed-"+str(i),
        retain_graph=spec.get("retain_graph",False)) for i,seed in enumerate(spec["seed_words"])],
        "all exact seed choices and repeated backward calls")
    copies=[row["arguments"] for row in operations if row["operation"]=="copy_no_grad"]
    C.need(copies==[dict(destination="input" if row["operand"]=="left" else right,
        source="mutation-"+str(i)) for i,row in enumerate(spec.get("mutations_after_forward",[]))],
        "all and only original no-grad mutations")
    allowed={97,2,93,91,57,60200,41}
    C.need(set(counts)<=allowed and counts.get(93,0)==1
        and counts.get(91,0)==6*len(spec["seed_words"])
        and counts.get(57,0)==len(spec["seed_words"])
        and counts.get(60200,0)==len(copies),"complete independent sub wire census")
    labels=[row["label"] for row in case["complete_snapshots"]]
    required=["left-before","right-before","output-before","left-after","right-after","output-after"]
    required += ["step-"+str(i)+"/"+role+"/gradient"
                 for i in range(len(spec["seed_words"])) for role in ("left","right","retained-result")]
    C.need(len(labels)==len(set(labels)) and all(x in labels for x in required),
           "complete forward, both VJP, retained root and final operands are observed")

    scalars={"same-operand-object":handles["input"]==handles[right]}
    for i in range(len(spec["seed_words"])):
        for role in ("left","right","retained-result"):
            label="step-"+str(i)+"/"+role
            scalars[label+"/canonical"]=handles[label+"-gradient"]==handles[label+"-canonical"]
            if i:
                old="step-"+str(i-1)+"/"+role
                scalars[label+"/same-existing-binding"]=handles[old+"-gradient"]==handles[label+"-gradient"]
        scalars["step-"+str(i)+"/same-parent-gradient"]=(
            handles["step-"+str(i)+"/left-gradient"]==handles["step-"+str(i)+"/right-gradient"])
    facts=case["complete_semantic_observations"]
    C.need(len({x["label"] for x in facts})==len(facts)
        and {x["label"]:x["value"] for x in facts
             if not(type(x["value"]) is dict and "logical_hex" in x["value"])}==scalars,
        "all comparison identity facts come from complete actual capabilities")
    snapshots={x["label"]:x["value"] for x in facts
               if type(x["value"]) is dict and "logical_hex" in x["value"]}
    for label,words in (("left-before",spec["left_words"]),
                         ("right-before",spec["left_words"] if right=="input" else spec["right_words"])):
        value=snapshots[label]
        C.need(value["dtype"]==4 and value["shape"]==spec["shape"]
            and value["is_leaf"] and value["requires_grad"]
            and value["logical_hex"]==word_bytes(words).hex(),"complete original tracked leaf "+label)
    C.need(len(labels)==6+3*len(spec["seed_words"])
        +2*sum(seed is not None for seed in spec["seed_words"])
        +3*len(spec.get("mutations_after_forward",[])),
        "no missing or additional numerical snapshot in the independent comparison")

    C.need([row["arguments"] for row in operations if row["operation"]=="retain"]==[dict(input="output")],
           "retention applies to the actual subtraction result")
    expected_grad=[]
    for i in range(len(spec["seed_words"])):
        for role,name in (("left","input"),("right",right),("retained-result","output")):
            label="step-"+str(i)+"/"+role
            expected_grad.extend([(dict(input=name),label+"-gradient"),
                                  (dict(input=name),label+"-canonical")])
    C.need([(row["arguments"],row["output"]) for row in operations if row["operation"]=="grad"]==expected_grad,
           "both actual parent gradients and retained root are read through original getters")
