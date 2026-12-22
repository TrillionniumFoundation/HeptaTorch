"""Actual MSE over finite leaf/view binary graphs. All numerical values come from HIA or fixed Torch."""
import re
from types import SimpleNamespace

WIDTHS={4:8}
DTYPES={4:"float64"}
IDS=["base-add-mean","base-add-sum","base-add-none","base-sub-mean","base-sub-sum","base-sub-none","base-mul-mean","base-mul-sum","base-mul-none","shared-x-minus-x","shared-x-times-x","one-sided-sub-left","one-sided-sub-right","noncontiguous-left-view","noncontiguous-right-view","retained-second-backward","empty-add-sum","boundary256-mul-mean","mul-Saved-left-changed","mul-Saved-right-changed"]
SAVED_PREFIX="one of the variables needed for gradient computation has been modified by an inplace operation: ["

def need(value,message):
    if not value:
        raise ValueError("MSE binary20: "+message)

def count(shape):
    need(type(shape) is list and len(shape)<=4 and all(type(x) is int and 0<=x<=256 for x in shape),
         "rank0..4 finite exact shape")
    n=1
    for size in shape:
        n*=size
    need(n<=256,"finite existing binary element bound")
    return n

def word_bytes(words,code=4):
    need(code==4 and type(words) is list and all(type(x) is str and re.fullmatch("[0-9a-f]{16}",x) for x in words),
         "complete physical little-endian F64 words")
    return bytes.fromhex("".join(words))

def physical_literal(words,shape,strides,code):
    raw=word_bytes(words,code)
    need(strides is None and len(raw)==8*count(shape),"complete contiguous literal has every original byte")
    return raw,list(shape),None

def failure_contract(spec):
    # Expected deep Saved errors are captured inside program before all leaf gradients are observed.
    return None

def specifications(plan):
    need(plan["schema"]=="heptatorch.mse-binary-queue.actual-diagnostic-case-plan.v1"
         and plan["status"]=="CODE_PLAN_UNEXECUTED_NO_EXECUTION_CONTRACT"
         and plan["population"]==dict(cases=20,successful_backward_cases=18,Saved_rejection_cases=2,
             reference_processes=1,native_cold_processes=2,planned_case_comparisons=40,
             case_semantics_unchanged_by_future_identity_binding=True)
         and plan["actual_CPython"] is plan["actual_native"] is plan["actual_Torch"] is False
         and [x["id"] for x in plan["cases"]]==IDS,"complete immutable twenty-case input plan")
    rows=[]
    for index,item in enumerate(plan["cases"]):
        n=count(item["shape"])
        need(item["operator"] in ("add","sub","mul") and item["reduction"] in ("mean","sum","none")
             and item["binary_position"] in ("prediction","target")
             and type(item["shared_binary_parent"]) is bool,"actual binary/MSE entry and real alias selector")
        flags=[]
        for role in ("left","right","opposite"):
            operand=item[role];flags.append(operand["requires_grad"])
            need(type(operand["requires_grad"]) is bool and operand["shape"]==item["shape"]
                 and len(word_bytes(operand["complete_f64_little_endian_words"]))==8*n,
                 "complete original operand shape, tracking and bytes "+role)
            if "transform" in operand:
                need(role in ("left","right") and item["shape"]==[2,2]
                     and operand["transform"]==dict(kind="permute",dims=[1,0],base_shape=[2,2],
                         required_actual_strides=[1,2],required_contiguous=False),
                     "only the two declared noncontiguous permutation views")
        need(flags[2] is True and any(flags[:2]) and (all(flags[:2]) or item["operator"]=="sub"),
             "tracked opposite and only independently supported one-sided subtraction")
        need(item["shared_binary_parent"] is (index in (9,10)),
             "shared x-x/x*x uses the same actual object only in its declared cases")
        need(flags==([True,False,True] if index==11 else [False,True,True] if index==12 else [True,True,True]),
             "complete fixed tracking population")
        transformed=[role for role in ("left","right") if "transform" in item[role]]
        need(transformed==(["left"] if index==13 else ["right"] if index==14 else []),
             "complete fixed view population")
        steps=item["steps"]
        need(type(steps) is list and len(steps)==(2 if index==15 else 1)
             and [s["retain_graph"] for s in steps]==([True,False] if index==15 else [False])
             and all(type(s["retain_graph"]) is bool for s in steps),"original retained graph then final release")
        for step in steps:
            seed=step["seed"]
            if item["reduction"]=="none":
                need(type(seed) is dict and seed["shape"]==item["shape"]
                     and len(word_bytes(seed["complete_f64_little_endian_words"]))==8*n,
                     "every unreduced backward uses its complete explicit seed")
            else:
                need(seed is None,"the frozen scalar losses use their original implicit seed")
        saved=index>=18
        need(item["expected_observation"]==("native_Saved_error6_and_reference_version_error_without_leaf_gradient_changes"
             if saved else "successful_forward_and_backward"),"original expected observation declaration retained")
        if saved:
            mutation=item["mutation"]
            need(item["operator"]=="mul" and item["reduction"]=="none"
                 and mutation["phase"]=="after_complete_loss_forward_before_first_backward"
                 and mutation["operand"]==("left" if index==18 else "right")
                 and mutation["no_grad"] is True and mutation["require_observed_Version_increment"] is True
                 and len(word_bytes(mutation["complete_replacement_f64_little_endian_words"]))==8*n,
                 "exact post-forward multiplication Saved mutation")
        else:
            need("mutation" not in item,"no undeclared graph mutation")
        rows.append(dict(item,dtype=4,saved_refusal=saved,expected_reference_failure=False))
    return rows

def case_class(T):
    class MSEBinaryCase(T.Case):
        def leaf_gradients(self,phase,leaf_names,require_present=False):
            result={}
            for role in ("left","right","opposite"):
                name=leaf_names[role]
                label=phase+"/"+role
                value=self.gradient(name,label+"-gradient")
                canonical=self.gradient(name,label+"-canonical")
                self.scalar_fact(label+"/is-none",value is None)
                self.scalar_fact(label+"/canonical",canonical is value)
                self.check(canonical is value,"complete canonical leaf gradient wrapper "+label)
                tracked=self.spec[role]["requires_grad"]
                if not tracked:
                    self.check(value is None,"constant parent never acquires a gradient "+label)
                elif require_present:
                    self.check(value is not None,"successful tracked leaf has its real gradient "+label)
                if value is not None:
                    snapshot=self.snapshot(label+"/gradient",label+"-gradient")
                    self.check(snapshot["dtype"]=="float64" and snapshot["shape"]==self.spec[role]["shape"],
                               "complete VJP keeps actual leaf geometry "+label)
                    result[role]=T.semantic(snapshot)
                else:
                    result[role]=None
            return result

        def program(self):
            s=self.spec;leaves={};current={}
            for role in ("left","right","opposite"):
                operand=s[role]
                if role=="right" and s["shared_binary_parent"]:
                    self.hold(role,self.objects["left"]);leaves[role]=leaves["left"]
                else:
                    transform=operand.get("transform")
                    base=role+"-base" if transform else role
                    shape=transform["base_shape"] if transform else operand["shape"]
                    self.literal(base,operand["complete_f64_little_endian_words"],shape,None,
                                 operand["requires_grad"])
                    leaves[role]=base
                    if transform:
                        before=self.snapshot(role+"-base-before",base)
                        dims=transform["dims"]
                        selected_shape=[before["shape"][i] for i in dims]
                        selected_strides=[before["strides"][i] for i in dims]
                        self.check(selected_shape==s["shape"]
                            and selected_strides==transform["required_actual_strides"]
                            and before["offset"]==0,"exact declared permutation of the actual base")
                        self.call("permute",dict(input=base,dims=dims,shape=selected_shape,
                                  strides=selected_strides,offset=0,native_entry="as_strided",
                                  reference_entry="permute"),
                            lambda b=base,d=dims,sh=selected_shape,st=selected_strides:
                                self.objects[b].as_strided(tuple(sh),tuple(st),0) if self.native
                                else self.objects[b].permute(tuple(d)),role)
                snapshot=self.snapshot(role+"-before",role)
                current[role]=snapshot
                self.check(snapshot["dtype"]=="float64" and snapshot["shape"]==s["shape"]
                           and snapshot["requires_grad"] is operand["requires_grad"],
                           "real original operand dtype, shape and tracking "+role)
                if "transform" in operand:
                    before=next(x["complete_snapshot"] for x in self.snapshots if x["label"]==role+"-base-before")
                    self.check(snapshot["strides"]==operand["transform"]["required_actual_strides"]
                        and not snapshot["leaf"] and snapshot["storage_identity"]==before["storage_identity"]
                        and snapshot["version"]==before["version"] and snapshot["offset"]==0,
                        "actual tracked permutation is noncontiguous and shares its base Storage")
                    if self.native:
                        self.check(snapshot["version_identity"]==before["version_identity"],
                                   "native permutation preserves the exact Version object")
                else:
                    self.check(snapshot["leaf"],"original untransformed operand is a leaf "+role)
            same=self.objects["left"] is self.objects["right"]
            self.scalar_fact("shared-left-right-node",same)
            self.check(same is s["shared_binary_parent"],"real shared parent is one object with two graph edges")
            if same:
                self.check(current["left"]["storage_identity"]==current["right"]["storage_identity"]
                    and current["left"]["version"]==current["right"]["version"],
                    "shared binary parent has identical actual Storage and Version")
            self.stage="binary"
            self.call(s["operator"],dict(left="left",right="right"),
                lambda:getattr(self.objects["left"],s["operator"])(self.objects["right"]),"binary")
            binary=self.snapshot("binary-before","binary")
            self.check(binary["dtype"]=="float64" and binary["shape"]==s["shape"]
                       and binary["requires_grad"] and not binary["leaf"],
                       "one actual finite binary result is a tracked MSE parent")
            prediction,target=(("binary","opposite") if s["binary_position"]=="prediction"
                               else ("opposite","binary"))
            self.snapshot("prediction-before",prediction)
            self.snapshot("target-before",target)
            self.stage="mse"
            self.call("mse",dict(prediction=prediction,target=target,reduction=s["reduction"]),
                lambda:self.backend.runtime.mse_loss(self.objects[prediction],self.objects[target],
                                                      reduction=s["reduction"]) if self.native
                    else self.backend.torch.nn.functional.mse_loss(
                        self.objects[prediction],self.objects[target],reduction=s["reduction"]),"output")
            output=self.snapshot("loss-before","output")
            expected_shape=s["shape"] if s["reduction"]=="none" else []
            self.check(output["dtype"]=="float64" and output["shape"]==expected_shape
                       and output["requires_grad"] and not output["leaf"],
                       "complete actual loss has the declared reduction geometry")
            self.result["complete_leaf_objects"]=dict(leaves)
            self.result["complete_gradient_phases"]=[]
            mutation=s.get("mutation")
            if mutation:
                self.stage="mutation"
                role=mutation["operand"]
                self.literal("mutation",mutation["complete_replacement_f64_little_endian_words"],
                             s["shape"],None,False)
                self.snapshot("mutation-literal","mutation")
                before=self.snapshot("mutation-before",role)
                self.call("copy_no_grad",dict(destination=role,source="mutation"),
                    lambda:self.backend.copy_no_grad(self.objects[role],self.objects["mutation"]))
                after=self.snapshot("mutation-after",role)
                self.check(after["version"]==before["version"]+1
                    and after["storage_identity"]==before["storage_identity"]
                    and after["version_identity"]==before["version_identity"]
                    and after["logical_hex"]==word_bytes(mutation["complete_replacement_f64_little_endian_words"]).hex()
                    and after["requires_grad"] is before["requires_grad"],
                    "actual post-forward copy keeps Storage/Version identity and increments the saved version")
                current[role]=after
            for index,step in enumerate(s["steps"]):
                self.stage="seed";seed=None;seed_before=None
                if step["seed"] is not None:
                    seed="seed-"+str(index)
                    self.literal(seed,step["seed"]["complete_f64_little_endian_words"],
                                 step["seed"]["shape"],None,False)
                    seed_before=self.snapshot(seed+"-before",seed)
                before=self.leaf_gradients("before-step-"+str(index),leaves)
                phase=dict(index=index,complete_before=before,complete_after=None,
                           expected_refusal=s["saved_refusal"])
                self.result["complete_gradient_phases"].append(phase)
                if index==0:
                    self.check(all(value is None for value in before.values()),
                               "every fresh actual leaf starts without a gradient")
                self.stage="backward"
                try:
                    self.backward(seed,step["retain_graph"])
                except BaseException as error:
                    if not s["saved_refusal"]:
                        raise
                    failed=self.trace[-1]
                    self.check(failed["operation"]=="backward" and failed["status"]=="THREW",
                               "Saved exception belongs to the actual backward call")
                    if self.native:
                        self.check(isinstance(error,RuntimeError) and type(getattr(error,"status",None)) is int
                            and error.status==6 and list(error.opcodes)==[57],
                            "complete exact native backward opcode57 Saved status6")
                    else:
                        message=str(error)
                        self.check(type(error) is RuntimeError and message.startswith(SAVED_PREFIX)
                            and " is at version " in message and "; expected version " in message,
                            "fixed Torch Saved-variable version exception, not an arbitrary RuntimeError")
                    self.result["expected_refusal"]=dict(stage="backward",native_status=6,
                        reference_exception="RuntimeError",complete_exception=self.C.error(error),
                        actual_native_status=getattr(error,"status",None),
                        actual_native_opcodes=list(error.opcodes) if hasattr(error,"opcodes") else None)
                    self.scalar_fact("expected-refusal",dict(stage="backward",native_status=6,
                                                            reference_exception="RuntimeError"))
                else:
                    self.check(not s["saved_refusal"],"an expected Saved refusal cannot become success")
                self.stage="post-backward"
                after=self.leaf_gradients("after-step-"+str(index),leaves,
                                          require_present=not s["saved_refusal"])
                phase["complete_after"]=after
                if s["saved_refusal"]:
                    # Keep the measured side effect even when it contradicts the frozen expectation.
                    # The complete two-cold/reference observations are persisted before the reader judges it.
                    self.scalar_fact("saved-all-leaf-gradients-unchanged",before==after)
                if seed is not None:
                    seed_after=self.snapshot(seed+"-after",seed)
                    self.check(T.semantic(seed_before)==T.semantic(seed_after),
                               "every full incoming explicit seed remains unchanged")
            self.stage="readback"
            for role in ("left","right","opposite"):
                after=self.snapshot(role+"-after",role)
                self.check(T.semantic(after)==T.semantic(current[role]),
                           "backward preserves each complete current operand "+role)
                if "transform" in s[role]:
                    base_after=self.snapshot(role+"-base-after",leaves[role])
                    base_before=next(x["complete_snapshot"] for x in self.snapshots if x["label"]==role+"-base-before")
                    self.check(T.semantic(base_after)==T.semantic(base_before),
                               "backward preserves the complete permutation base "+role)
            self.check(T.semantic(self.snapshot("binary-after","binary"))==T.semantic(binary),
                       "backward preserves the complete binary result")
            self.check(T.semantic(self.snapshot("loss-after","output"))==T.semantic(output),
                       "backward preserves the complete loss result")
            self.result["status"]=("OBSERVED_EXPECTED_TYPED_CUMSUM_REFUSAL" if s["saved_refusal"]
                                  else "OBSERVED_COMPLETE_TYPED_CUMSUM_ACTIONS")
    return MSEBinaryCase

def observe(C,T,backend,plan,persist,report):
    specs=specifications(plan);rows=[]
    report["complete_population_progress"]=rows
    report["complete_fixed_mse_binary_plan"]=plan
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
            "the complete actual case is durable before its successor")
        row.update(status="COMPLETE_CASE_SAVED",complete_durable_case_receipt=fact)
        backend.collect()
    C.need(len(rows)==20 and all(x["status"]=="COMPLETE_CASE_SAVED" for x in rows),
           "all twenty complete actual observations, including all Saved leaf gradients")
    return dict(population="mse-binary20",cases=20,complete_original_cases=rows,
        actual_native=backend.kind=="native",actual_Torch=backend.kind=="pinned-Torch",
        original126_replaced=False,original_sub12_replaced=False,original_sub18_replaced=False,
        full_PyTorch_qualification=False)

def expected_case(C,P,spec,case,counts,handles):
    """Derive every allowed command and compared fact from fixed inputs and whole wire receipts."""
    leaves={role:(role+"-base" if "transform" in spec[role] else role)
            for role in ("left","right","opposite")}
    if spec["shared_binary_parent"]:
        leaves["right"]=leaves["left"]
    C.need(case["complete_leaf_objects"]==leaves,"all gradient getters use the actual original leaves")
    expected_literals={}
    for role in ("left","right","opposite"):
        if role=="right" and spec["shared_binary_parent"]:
            continue
        operand=spec[role];transform=operand.get("transform")
        shape=transform["base_shape"] if transform else operand["shape"]
        expected_literals[leaves[role]]=dict(dtype=4,shape=shape,logical_shape=shape,
            storage_hex=word_bytes(operand["complete_f64_little_endian_words"]).hex(),
            requires_grad=operand["requires_grad"])
    if spec.get("mutation"):
        expected_literals["mutation"]=dict(dtype=4,shape=spec["shape"],logical_shape=spec["shape"],
            storage_hex=word_bytes(spec["mutation"]["complete_replacement_f64_little_endian_words"]).hex(),
            requires_grad=False)
    for index,step in enumerate(spec["steps"]):
        if step["seed"] is not None:
            seed=step["seed"]
            expected_literals["seed-"+str(index)]=dict(dtype=4,shape=seed["shape"],logical_shape=seed["shape"],
                storage_hex=word_bytes(seed["complete_f64_little_endian_words"]).hex(),requires_grad=False)
    operations=case["complete_operations"]
    literals=[(row["output"],row["arguments"]) for row in operations if row["operation"]=="literal"]
    C.need(dict(literals)==expected_literals and len(literals)==len(expected_literals)==counts.get(97,0),
           "every complete fixed physical little-endian literal reaches the native request")
    expected_views=[]
    for role in ("left","right"):
        if "transform" in spec[role]:
            expected_views.append((dict(input=role+"-base",dims=[1,0],shape=[2,2],strides=[1,2],
                offset=0,native_entry="as_strided",reference_entry="permute"),role))
    C.need([(row["arguments"],row["output"]) for row in operations if row["operation"]=="permute"]==expected_views
        and counts.get(111,0)==len(expected_views),"actual native permutation geometry uses only public111")
    binary=[row for row in operations if row["operation"] in ("add","sub","mul")]
    C.need(len(binary)==1 and binary[0]["operation"]==spec["operator"]
        and binary[0]["arguments"]==dict(left="left",right="right")
        and binary[0]["output"]=="binary" and counts.get(2,0)==1,
        "one original binary node, never a nested substitute")
    prediction,target=(("binary","opposite") if spec["binary_position"]=="prediction" else ("opposite","binary"))
    mse=[row for row in operations if row["operation"]=="mse"]
    C.need(len(mse)==1 and mse[0]["arguments"]==dict(prediction=prediction,target=target,reduction=spec["reduction"])
        and mse[0]["output"]=="output"
        and counts.get(16,0)==int(spec["reduction"]=="mean")
        and counts.get(60121,0)==int(spec["reduction"]!="mean"),
        "complete public MSE opcode and reduction are bound to the intended binary side")
    expected_backwards=[dict(output="output",seed=None if step["seed"] is None else "seed-"+str(i),
                            retain_graph=step["retain_graph"]) for i,step in enumerate(spec["steps"])]
    C.need([row["arguments"] for row in operations if row["operation"]=="backward"]==expected_backwards
        and counts.get(57,0)==len(expected_backwards),"every exact seed and retained-graph flag")
    expected_copies=([dict(destination=spec["mutation"]["operand"],source="mutation")]
                     if spec.get("mutation") else [])
    C.need([row["arguments"] for row in operations if row["operation"]=="copy_no_grad"]==expected_copies
        and counts.get(60200,0)==len(expected_copies),"only the declared actual Saved mutation")
    C.need(set(counts)<={97,111,2,16,60121,91,57,60200,41}
        and counts.get(91,0)==12*len(spec["steps"]),"no hidden operators or unobserved leaf getter")
    expected_grad=[]
    scalars={"shared-left-right-node":handles["left"]==handles["right"]}
    C.need(scalars["shared-left-right-node"] is spec["shared_binary_parent"],
           "same-node obligation is bound to actual returned capabilities")
    snapshots={row["label"]:row["value"] for row in case["complete_semantic_observations"]
               if type(row["value"]) is dict and "logical_hex" in row["value"]}
    expected_labels=[]
    for role in ("left","right","opposite"):
        if "transform" in spec[role]:
            expected_labels.append(role+"-base-before")
        expected_labels.append(role+"-before")
    expected_labels+=["binary-before","prediction-before","target-before","loss-before"]
    if expected_copies:
        expected_labels+=["mutation-literal","mutation-before","mutation-after"]
    phases=[]
    for index,step in enumerate(spec["steps"]):
        if step["seed"] is not None:
            expected_labels.append("seed-"+str(index)+"-before")
        values={}
        for phase in ("before","after"):
            phase_values={}
            for role in ("left","right","opposite"):
                label=phase+"-step-"+str(index)+"/"+role
                expected_grad.extend([(dict(input=leaves[role]),label+"-gradient"),
                                      (dict(input=leaves[role]),label+"-canonical")])
                exists=label+"-gradient" in handles
                C.need((label+"-canonical" in handles)==exists,"two actual gradient getter return populations")
                scalars[label+"/is-none"]=not exists
                scalars[label+"/canonical"]=(not exists or handles[label+"-gradient"]==handles[label+"-canonical"])
                C.need(scalars[label+"/canonical"],"canonical wrapper is bound to the same actual gradient")
                if not spec[role]["requires_grad"]:
                    C.need(not exists,"constant gradient is the actual zero return")
                if phase=="before" and index==0:
                    C.need(not exists,"fresh actual leaf gradients are absent")
                if phase=="after" and not spec["saved_refusal"] and spec[role]["requires_grad"]:
                    C.need(exists,"successful tracked leaf VJP is actually present")
                if exists:
                    expected_labels.append(label+"/gradient")
                    value=snapshots[label+"/gradient"]
                    C.need(value["dtype"]==4 and value["shape"]==spec[role]["shape"],
                           "complete actual leaf gradient geometry")
                    phase_values[role]=value
                else:
                    phase_values[role]=None
            values[phase]=phase_values
        phases.append(dict(index=index,complete_before=values["before"],complete_after=values["after"],
                           expected_refusal=spec["saved_refusal"]))
        if spec["saved_refusal"]:
            scalars["expected-refusal"]=dict(stage="backward",native_status=6,reference_exception="RuntimeError")
            scalars["saved-all-leaf-gradients-unchanged"]=values["before"]==values["after"]
        if step["seed"] is not None:
            expected_labels.append("seed-"+str(index)+"-after")
    C.need(case["complete_gradient_phases"]==phases,"complete leaf side-effect observations are bound to raw snapshots")
    C.need([(row["arguments"],row["output"]) for row in operations if row["operation"]=="grad"]==expected_grad,
           "every before/after leaf gradient was observed twice through the original getter")
    for role in ("left","right","opposite"):
        expected_labels.append(role+"-after")
        if "transform" in spec[role]:
            expected_labels.append(role+"-base-after")
    expected_labels+=["binary-after","loss-after"]
    C.need([x["label"] for x in case["complete_snapshots"]]==expected_labels,
           "all original, seed, output and gradient snapshots have the complete finite order")
    facts=case["complete_semantic_observations"]
    C.need(len({x["label"] for x in facts})==len(facts)
        and {x["label"]:x["value"] for x in facts
             if not(type(x["value"]) is dict and "logical_hex" in x["value"])}==scalars,
        "every compared identity, absence and Saved side effect is derived from actual raw wire")
    for role in ("left","right","opposite"):
        value=snapshots[role+"-before"]
        C.need(value["dtype"]==4 and value["shape"]==spec["shape"]
            and value["requires_grad"] is spec[role]["requires_grad"],
            "complete actual binary/MSE operand geometry "+role)
        if "transform" in spec[role]:
            C.need(value["strides"]==[1,2] and not value["is_leaf"],"real noncontiguous tracked view")
        else:
            selected="left" if role=="right" and spec["shared_binary_parent"] else role
            C.need(value["is_leaf"]
                and value["logical_hex"]==word_bytes(spec[selected]["complete_f64_little_endian_words"]).hex(),
                "original unchanged leaf bytes including a truly shared parent "+role)
