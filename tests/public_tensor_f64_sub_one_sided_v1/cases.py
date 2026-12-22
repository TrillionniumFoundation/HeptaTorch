"""Independent one-tracked-parent F64 subtraction. Every numeric result comes from a real backend."""
import re
from types import SimpleNamespace

WIDTHS={4:8}
DTYPES={4:"float64"}
IDS=("00-left-only-scalar","01-right-only-scalar","02-left-only-signed-zero-vector","03-right-only-signed-zero-vector","04-left-only-rank2","05-right-only-rank2","06-left-only-rank3","07-right-only-rank3","08-left-only-rank4","09-right-only-rank4","10-left-only-empty","11-right-only-empty","12-left-only-repeat-backward","13-right-only-repeat-backward","14-left-only-mutation-after-forward","15-right-only-mutation-after-forward","16-left-only-detach-alias","17-right-only-detach-alias",)
KINDS=("scalar","signed-zero-vector","rank2","rank3","rank4","empty",
       "repeat-backward","mutation-after-forward","detach-alias")
SHAPES=([],[4],[2,3],[1,2,5],[1,2,1,17],[2,0],[3],[3],[3])

def need(value,message):
    if not value:
        raise ValueError("F64 one-sided sub18: "+message)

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
    need(plan["schema"]=="heptatorch.f64-sub-one-sided.finite-cases.v1"
         and plan["population"]==18 and plan["native_comparisons_planned"]==36
         and plan["supervised_processes_planned"]==4
         and plan["actual_CPython"] is plan["actual_native"] is plan["actual_Torch"] is False
         and tuple(x["id"] for x in plan["cases"])==IDS,"complete fixed SOURCE fixture")
    need(plan["per_backend"]==dict(subtractions=18,backwards=20,root_retain_calls=18,
         detach_calls=2,no_grad_copies=4,explicit_seeds=20),"complete fixed operation population")
    rows=[]
    for index,original in enumerate(plan["cases"]):
        tracked="left" if index%2==0 else "right"
        kind=KINDS[index//2]
        need(original["dtype"]=="float64" and original["operation"]=="sub"
             and original["wire_opcode"]==original["wire_binary_operation"]==2
             and type(original["requires_grad"]) is list
             and all(type(x) is bool for x in original["requires_grad"])
             and original["requires_grad"]==[tracked=="left",tracked=="right"]
             and original["tracked_operand"]==tracked
             and original["retain_result_gradient"] is True,
             "exactly one actual tracked parent and retained output")
        need(original["case_kind"]==kind and original["shape"]==SHAPES[index//2],
             "each direction keeps the complete declared geometry")
        n=count(original["shape"])
        alias=kind=="detach-alias"
        need(original["alias"]==("detached-shared-storage-distinct-node" if alias else "distinct-leaves"),
             "exact independent or detached-leaf construction")
        for side in ("left","right"):
            words=original[side+"_words"]
            if alias and side!=tracked:
                need(words is None,"detached constant has no second value constructor")
            else:
                need(len(word_bytes(words))==8*n,"whole original operand words "+side)
        repeat=kind=="repeat-backward"
        seeds=original["seed_words"]
        need(type(seeds) is list and len(seeds)==(2 if repeat else 1)
             and all(seed is not None and len(word_bytes(seed))==8*n for seed in seeds),
             "every backward uses one exact explicit seed, including scalar and empty")
        retain=original["retain_graph_sequence"]
        need(type(retain) is list and all(type(x) is bool for x in retain)
             and retain==([True,False] if repeat else [False]),
             "complete first-retain/final-release sequence")
        mutations=original["mutations_after_forward"]
        need(type(mutations) is list and len(mutations)==(2 if kind=="mutation-after-forward" else 0),
             "only the two declared post-forward mutation cases")
        if mutations:
            need([x["operand"] for x in mutations]==["left","right"]
                 and all(len(word_bytes(x["words"]))==8*n for x in mutations),
                 "both tracked and constant values are replaced through original no-grad copy")
        rows.append(dict(original,dtype=4,source_dtype=original["dtype"],
                         expected_reference_failure=False))
    return rows

def case_class(T):
    class OneSidedSubCase(T.Case):
        def program(self):
            s=self.spec
            tracked="input" if s["tracked_operand"]=="left" else "right"
            constant="right" if tracked=="input" else "input"
            alias=s["alias"]=="detached-shared-storage-distinct-node"
            if alias:
                words=s[s["tracked_operand"]+"_words"]
                self.literal(tracked,words,s["shape"],None,True)
                self.call("detach",dict(input=tracked),
                          lambda:self.objects[tracked].detach(),constant)
            else:
                self.literal("input",s["left_words"],s["shape"],None,s["requires_grad"][0])
                self.literal("right",s["right_words"],s["shape"],None,s["requires_grad"][1])
            left_before=self.snapshot("left-before","input")
            right_before=self.snapshot("right-before","right")
            before={"input":left_before,"right":right_before}
            for i,name in enumerate(("input","right")):
                self.check(before[name]["leaf"]
                    and before[name]["requires_grad"] is s["requires_grad"][i],
                    "actual original operand has its exact leaf and tracking flags "+name)
            distinct=self.objects["input"] is not self.objects["right"]
            shared=left_before["storage_identity"]==right_before["storage_identity"]
            self.scalar_fact("distinct-operand-objects",distinct)
            self.check(distinct,"the two operand nodes remain distinct")
            if alias:
                self.scalar_fact("shared-parent-storage",shared)
                self.check(shared,"detached constant shares the original Storage")
                self.check(left_before["version"]==right_before["version"],
                           "detached leaves expose the same observed version value")
                if self.native:
                    self.check(left_before["version_identity"]==right_before["version_identity"],
                               "native detach preserves the original Version identity")
            self.stage="sub"
            self.call("sub",dict(left="input",right="right"),
                      lambda:self.objects["input"].sub(self.objects["right"]),"output")
            self.call("retain",dict(input="output"),lambda:self.objects["output"].retain_grad())
            output=self.snapshot("output-before","output")
            self.check(output["shape"]==s["shape"] and output["dtype"]=="float64"
                       and output["requires_grad"] and not output["leaf"],
                       "same-shape original F64 subtraction output is tracked")
            current=dict(before)
            for i,mutation in enumerate(s["mutations_after_forward"]):
                self.stage="mutation"
                destination="input" if mutation["operand"]=="left" else "right"
                name="mutation-"+str(i)
                self.literal(name,mutation["words"],s["shape"],None,False)
                self.snapshot(name+"-literal",name)
                old=self.snapshot(name+"-before",destination)
                self.call("copy_no_grad",dict(destination=destination,source=name),
                    lambda d=destination,n=name:self.backend.copy_no_grad(self.objects[d],self.objects[n]))
                after=self.snapshot(name+"-after",destination)
                self.check(after["version"]==old["version"]+1
                    and after["storage_identity"]==old["storage_identity"]
                    and after["version_identity"]==old["version_identity"]
                    and after["logical_hex"]==word_bytes(mutation["words"]).hex()
                    and after["requires_grad"] is old["requires_grad"],
                    "real no-grad replacement preserves tracking/Storage/Version and bumps once")
                current[destination]=after
            previous={}
            for index,(words,retain) in enumerate(zip(s["seed_words"],s["retain_graph_sequence"])):
                self.stage="seed"
                seed="seed-"+str(index)
                self.literal(seed,words,s["shape"],None,False)
                seed_before=self.snapshot(seed+"-before",seed)
                self.stage="backward"
                self.backward(seed,retain)
                for role,name in (("left","input"),("right","right"),("retained-result","output")):
                    label="step-"+str(index)+"/"+role
                    grad=self.gradient(name,label+"-gradient")
                    canonical=self.gradient(name,label+"-canonical")
                    absent=name==constant
                    self.scalar_fact(label+"/is-none",grad is None)
                    self.scalar_fact(label+"/canonical",canonical is grad)
                    self.check((grad is None)==absent and canonical is grad,
                               "only the constant parent lacks its canonical gradient "+label)
                    if absent:
                        self.check(canonical is None and label+"-gradient" not in self.objects
                                   and label+"-canonical" not in self.objects,
                                   "both constant grad getters return None without a Tensor capability")
                    else:
                        snap=self.snapshot(label+"/gradient",label+"-gradient")
                        self.check(snap["shape"]==s["shape"] and snap["dtype"]=="float64",
                                   "actual VJP retains complete parent geometry "+label)
                        if role in previous:
                            self.scalar_fact(label+"/same-existing-binding",previous[role] is grad)
                        previous[role]=grad
                seed_after=self.snapshot(seed+"-after",seed)
                self.check(T.semantic(seed_before)==T.semantic(seed_after),
                           "complete incoming explicit seed is unchanged")
            self.stage="readback"
            for label,name in (("left","input"),("right","right")):
                after=self.snapshot(label+"-after",name)
                self.check(T.semantic(after)==T.semantic(current[name]),
                           "backward preserves complete current operand bytes and metadata "+label)
            self.check(T.semantic(self.snapshot("output-after","output"))==T.semantic(output),
                       "backward preserves the complete actual forward result")
            self.result["status"]="OBSERVED_COMPLETE_TYPED_CUMSUM_ACTIONS"
    return OneSidedSubCase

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
            "entire one-sided case is durable before its successor")
        row.update(status="COMPLETE_CASE_SAVED",complete_durable_case_receipt=fact)
        backend.collect()
    C.need(len(rows)==18 and all(x["status"]=="COMPLETE_CASE_SAVED" for x in rows),
           "all eighteen independent actual cases")
    return dict(population="sub18",cases=18,complete_original_cases=rows,
        actual_native=backend.kind=="native",actual_Torch=backend.kind=="pinned-Torch",
        original126_replaced=False,original_sub12_replaced=False,full_PyTorch_qualification=False)

def expected_case(C,P,spec,case,counts,handles):
    """Bind the finite program to whole original Owner commands, including absent gradients."""
    tracked="input" if spec["tracked_operand"]=="left" else "right"
    constant="right" if tracked=="input" else "input"
    alias=spec["alias"]=="detached-shared-storage-distinct-node"
    literals={}
    for name,side,flag in (("input","left",spec["requires_grad"][0]),("right","right",spec["requires_grad"][1])):
        if not(alias and name==constant):
            literals[name]=(spec[side+"_words"],flag)
    for i,seed in enumerate(spec["seed_words"]):
        literals["seed-"+str(i)]=(seed,False)
    for i,row in enumerate(spec["mutations_after_forward"]):
        literals["mutation-"+str(i)]=(row["words"],False)
    expected={name:dict(dtype=4,shape=spec["shape"],logical_shape=spec["shape"],
                       storage_hex=word_bytes(words).hex(),requires_grad=flag)
              for name,(words,flag) in literals.items()}
    operations=case["complete_operations"]
    actual={row["output"]:row["arguments"] for row in operations if row["operation"]=="literal"}
    C.need(actual==expected and len(actual)==counts.get(97,0),"every complete fixed literal reaches HIA")
    detached=[(row["arguments"],row["output"]) for row in operations if row["operation"]=="detach"]
    C.need(detached==([(dict(input=tracked),constant)] if alias else [])
           and counts.get(19,0)==int(alias),"exactly the declared detached constant constructor")
    binary=[row for row in operations if row["operation"]=="sub"]
    C.need(len(binary)==1 and binary[0]["arguments"]==dict(left="input",right="right")
           and binary[0]["output"]=="output" and counts.get(2,0)==1,
           "one direct subtraction without composite arithmetic")
    backwards=[row["arguments"] for row in operations if row["operation"]=="backward"]
    C.need(backwards==[dict(output="output",seed="seed-"+str(i),retain_graph=retain)
                       for i,retain in enumerate(spec["retain_graph_sequence"])],
           "all exact explicit seed choices and first-retain/final-release flags")
    copies=[row["arguments"] for row in operations if row["operation"]=="copy_no_grad"]
    C.need(copies==[dict(destination="input" if row["operand"]=="left" else "right",
                        source="mutation-"+str(i))
                   for i,row in enumerate(spec["mutations_after_forward"])],
           "all and only declared tracked/constant post-forward replacements")
    C.need(set(counts)<={97,19,2,93,91,57,60200,41}
           and counts.get(93,0)==1 and counts.get(91,0)==6*len(backwards)
           and counts.get(57,0)==len(backwards) and counts.get(60200,0)==len(copies),
           "complete original wire census, including both absent-gradient getters")
    C.need([row["arguments"] for row in operations if row["operation"]=="retain"]==[dict(input="output")],
           "root retention is applied to the actual subtraction output")
    expected_grad=[]
    scalars={"distinct-operand-objects":handles["input"]!=handles["right"]}
    complete_snapshots={x["label"]:x["complete_snapshot"] for x in case["complete_snapshots"]}
    a,b=complete_snapshots["left-before"],complete_snapshots["right-before"]
    C.need(scalars["distinct-operand-objects"] is True,
           "whole original capabilities bind two distinct operand nodes")
    if alias:
        scalars["shared-parent-storage"]=a["storage_identity"]==b["storage_identity"]
        C.need(scalars["shared-parent-storage"] is True,"detached constant shares its actual Storage")
        C.need(a["version_identity"]==b["version_identity"] and a["version"]==b["version"],
               "actual native detach shares the original Version object and value")
    for i in range(len(backwards)):
        for role,name in (("left","input"),("right","right"),("retained-result","output")):
            label="step-"+str(i)+"/"+role
            expected_grad.extend([(dict(input=name),label+"-gradient"),
                                  (dict(input=name),label+"-canonical")])
            absent=name==constant
            if absent:
                C.need(label+"-gradient" not in handles and label+"-canonical" not in handles,
                       "constant grad readback binds zero return, never an omitted nonzero gradient")
                scalars[label+"/is-none"]=True
                scalars[label+"/canonical"]=True
            else:
                C.need(label+"-gradient" in handles and label+"-canonical" in handles,
                       "tracked and retained-root gradients have actual nonzero capabilities")
                scalars[label+"/is-none"]=False
                scalars[label+"/canonical"]=handles[label+"-gradient"]==handles[label+"-canonical"]
                if i:
                    old="step-"+str(i-1)+"/"+role
                    scalars[label+"/same-existing-binding"]=handles[old+"-gradient"]==handles[label+"-gradient"]
    C.need([(row["arguments"],row["output"]) for row in operations if row["operation"]=="grad"]==expected_grad,
           "all parent and retained-root gradients pass twice through the original getter")
    facts=case["complete_semantic_observations"]
    C.need(len({x["label"] for x in facts})==len(facts)
           and {x["label"]:x["value"] for x in facts
                if not(type(x["value"]) is dict and "logical_hex" in x["value"])}==scalars,
           "every compared identity/absence fact comes from complete actual wire capabilities")
    snapshots={x["label"]:x["value"] for x in facts
               if type(x["value"]) is dict and "logical_hex" in x["value"]}
    labels=[x["label"] for x in case["complete_snapshots"]]
    expected_labels=["left-before","right-before","output-before"]
    for i in range(len(copies)):
        expected_labels.extend(["mutation-"+str(i)+"-literal","mutation-"+str(i)+"-before","mutation-"+str(i)+"-after"])
    for i in range(len(backwards)):
        expected_labels.append("seed-"+str(i)+"-before")
        expected_labels.extend("step-"+str(i)+"/"+role+"/gradient"
                               for role,name in (("left","input"),("right","right"),("retained-result","output"))
                               if name!=constant)
        expected_labels.append("seed-"+str(i)+"-after")
    expected_labels.extend(["left-after","right-after","output-after"])
    C.need(labels==expected_labels and len(labels)==6+4*len(backwards)+3*len(copies),
           "all forward, VJP, retained-root, seed, mutation and final snapshots have exact order")
    for label,side,flag in (("left-before","left",spec["requires_grad"][0]),
                            ("right-before","right",spec["requires_grad"][1])):
        words=spec[spec["tracked_operand"]+"_words"] if alias else spec[side+"_words"]
        value=snapshots[label]
        C.need(value["dtype"]==4 and value["shape"]==spec["shape"] and value["is_leaf"]
               and value["requires_grad"] is flag and value["logical_hex"]==word_bytes(words).hex(),
               "complete original tracked/constant operand "+label)
