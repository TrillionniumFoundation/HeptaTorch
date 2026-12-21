"""Four explicit SOURCE-recovery-v2 binary-parent regressions; no tensor arithmetic in Python."""
from types import SimpleNamespace

LEFT=("3ff0000000000000","c000000000000000","3fd0000000000000",
      "8000000000000000","4008000000000000","bfe0000000000000")
RIGHT=("4000000000000000","3fd0000000000000","bff0000000000000",
       "3ff8000000000000","bfe0000000000000","0000000000000000")
SEED=("3ff0000000000000","bfe0000000000000","3fd0000000000000",
      "c000000000000000","3ff8000000000000","bff0000000000000")
IDS=("two-tracked-add-scan","two-tracked-mul-scan",
     "two-tracked-mul-left-Saved-mutation","two-tracked-mul-right-Saved-mutation")

def cases():
    rows=[]
    for index,name in enumerate(IDS):
        mutation=None if index<2 else "input" if index==2 else "right"
        rows.append(dict(id=name,dtype=4,shape=[2,3],words=list(LEFT),right_words=list(RIGHT),
            seed_words=list(SEED),parent="add" if index==0 else "mul",
            scans=[1 if index%2==0 else -1],input_stride=None,seed_stride=None,
            implicit_seed=False,retain_intermediates=True,release_intermediate_indexes=[],
            repeats=1,clear_after=True,sum_after=False,mutate_saved_output=False,
            mutation_destination=mutation,expected_reference_failure=mutation is not None,
            expected_native_status=5 if mutation is not None else None))
    return rows

def validate(C,P):
    rows=cases()
    C.need([row["id"] for row in rows]==list(IDS) and len(rows)==4,
           "separate four complete binary-parent cases never replace the original122")
    for row in rows:
        C.need(row["dtype"]==4 and row["shape"]==[2,3] and row["scans"] in ([1],[-1]),
               "exact finite F64 rank2 and signed dimension")
        for field in ("words","right_words","seed_words"):
            C.need(len(P.word_bytes(row[field],4))==48,"all six original binary64 words "+field)
        C.need(row["parent"] in ("add","mul"),
               "both actual leaves are explicitly made tracked by the program")
        C.need(row["expected_reference_failure"] is (row["mutation_destination"] is not None)
               and row["expected_native_status"]==(5 if row["expected_reference_failure"] else None),
               "two exact Saved-Version refusals and two valid complete backward cases")
    return dict(cases=4,names=list(IDS),dtype=4,positive=2,expected_Saved_refusals=2,
        tracked_parents_per_case=2,old122_unchanged=True,SOURCE_is_numeric_qualification=False)

def failure_contract(spec):
    return ("backward",5,"RuntimeError") if spec["expected_reference_failure"] else None

def case_class(T):
    class BinaryCase(T.Case):
        def __init__(self,C,P,backend,spec):
            proxy=SimpleNamespace(WIDTHS=P.WIDTHS,DTYPES=P.DTYPES,
                physical_literal=P.physical_literal,word_bytes=P.word_bytes,
                failure_contract=failure_contract)
            super().__init__(C,proxy,backend,spec)

        def snapshot(self,label,name):
            value=super().snapshot(label,name)
            if label=="source-after-expected-refusal":
                right=super().snapshot("right-after-expected-refusal","right")
                self.check(T.semantic(right)==T.semantic(self.right_before),
                    "Saved refusal preserves the complete right leaf after the explicit mutation")
                for leaf in ("input","right"):
                    gradient=self.gradient(leaf,"failure-"+leaf+"-gradient")
                    self.scalar_fact("failure/"+leaf+"-gradient-absent",gradient is None)
                    self.check(gradient is None,"Saved validation publishes no "+leaf+" gradient")
            return value

        def both_gradients(self,phase):
            found={}
            for leaf in ("input","right"):
                label=phase+"-"+leaf+"-gradient"
                value=self.gradient(leaf,label)
                self.check(value is not None,"both captured leaf gradients exist "+phase+"/"+leaf)
                second=self.gradient(leaf,phase+"-"+leaf+"-canonical")
                self.scalar_fact(phase+"/"+leaf+"/canonical",value is second)
                self.check(value is second,"canonical getter retains its live gradient "+phase+"/"+leaf)
                found[leaf]=value
                self.snapshot(phase+"/"+leaf+"/gradient",label)
            retained=self.gradient("scan-0",phase+"-retained")
            self.scalar_fact(phase+"/retained-present",retained is not None)
            self.check(retained is not None,"retained binary scan gradient exists "+phase)
            self.snapshot(phase+"/retained",phase+"-retained")
            return found

        def program(self):
            s=self.spec
            self.literal("input",s["words"],s["shape"],None,True)
            self.literal("right",s["right_words"],s["shape"],None,True)
            initial_left=self.snapshot("source-before","input")
            initial_right=self.snapshot("right-before","right")
            self.source_before=initial_left;self.right_before=initial_right
            self.check(all(x["leaf"] and x["requires_grad"] for x in (initial_left,initial_right)),
                       "both original F64 binary parents are tracked leaves")
            self.check(initial_left["storage_identity"]!=initial_right["storage_identity"],
                       "binary parents own distinct original Storage")
            self.call(s["parent"],dict(left="input",right="right"),
                lambda:getattr(self.objects["input"],s["parent"])(self.objects["right"]),"parent")
            self.snapshot("parent-before","parent")
            self.stage="scan"
            self.call("cumsum",dict(input="parent",dim=s["scans"][0]),
                lambda:self.objects["parent"].cumsum(s["scans"][0]),"scan-0")
            self.call("retain",dict(input="scan-0"),lambda:self.objects["scan-0"].retain_grad())
            self.snapshot("scan-0","scan-0")
            self.hold("output",self.objects["scan-0"])
            output=self.snapshot("output-before","output")
            self.stage="seed"
            self.literal("seed",s["seed_words"],output["shape"],None,False)
            seed_before=self.snapshot("seed-before","seed")
            destination=s["mutation_destination"]
            if destination is not None:
                self.stage="mutate-Saved-parent"
                source="right" if destination=="input" else "input"
                before=self.snapshot("mutation-before",destination)
                self.call("copy_no_grad",dict(destination=destination,source=source),
                    lambda:self.backend.copy_no_grad(self.objects[destination],self.objects[source]))
                after=self.snapshot("mutation-after",destination)
                expected=T.semantic(before)
                expected["logical_hex"]=self.P.word_bytes(
                    s["right_words"] if destination=="input" else s["words"],4).hex()
                expected["version"]+=1
                self.check(T.semantic(after)==expected
                    and after["storage_identity"]==before["storage_identity"],
                    "explicit no-grad copy changes only destination bytes and shared Version")
                self.source_before=self.snapshot("source-before-expected-refusal","input")
                self.right_before=self.snapshot("right-before-expected-refusal","right")
                self.stage="backward"
                self.backward("seed",False)
                raise ValueError("expected original Saved-Version refusal did not occur")
            self.stage="backward"
            self.backward("seed",True)
            first=self.both_gradients("first")
            held={leaf:self.snapshot("held-"+leaf+"-before-clear","first-"+leaf+"-gradient")
                  for leaf in ("input","right")}
            self.stage="clear"
            for leaf in ("input","right"):
                self.clear(leaf)
                value=self.gradient(leaf,"absent-"+leaf)
                self.scalar_fact("clear/"+leaf+"/absent",value is None)
                self.check(value is None,"explicit clear removes only "+leaf+" gradient binding")
                after=self.snapshot("held-"+leaf+"-after-clear","first-"+leaf+"-gradient")
                self.check(T.semantic(after)==T.semantic(held[leaf]),
                           "held "+leaf+" gradient survives its binding clear")
            self.stage="backward"
            self.backward("seed",False)
            rebound=self.both_gradients("rebound")
            for leaf in ("input","right"):
                fresh=rebound[leaf] is not first[leaf]
                self.scalar_fact("rebound/"+leaf+"/new-binding",fresh)
                self.check(fresh,"clear creates a distinct canonical "+leaf+" gradient binding")
            self.stage="source-readback"
            left_after=self.snapshot("source-after","input")
            right_after=self.snapshot("right-after","right")
            seed_after=self.snapshot("seed-after","seed")
            self.check(T.semantic(left_after)==T.semantic(initial_left)
                and T.semantic(right_after)==T.semantic(initial_right)
                and T.semantic(seed_after)==T.semantic(seed_before),
                "both original parents and the complete raw seed retain all bytes and metadata")
            self.result["status"]="OBSERVED_COMPLETE_TYPED_CUMSUM_ACTIONS"
    return BinaryCase

def observe(C,P,T,backend,persist,report):
    census=validate(C,P);rows=[];report["complete_population_progress"]=rows
    Kind=case_class(T)
    for ordinal,spec in enumerate(cases()):
        case=Kind(C,P,backend,spec)
        try:
            value=case.execute()
        except BaseException:
            report["complete_failed_typed_case"]=case.result
            raise
        step=dict(ordinal=ordinal,id=spec["id"],status="RETURNED_STORAGE_PENDING",
                  complete_result=value,complete_durable_case_receipt=None)
        rows.append(step)
        fact=persist(ordinal,spec["id"],value)
        C.need(fact["identity"]==C.identity(C.encode(value))
            and C.whole(fact["path"],fact["identity"])[1]==fact,
            "whole binary regression stored before the next actual case")
        step.update(status="COMPLETE_CASE_SAVED",complete_durable_case_receipt=fact)
        backend.collect()
    return dict(population="binary4",cases=4,census=census,complete_original_cases=rows,
        actual_native=backend.kind=="native",actual_Torch=backend.kind=="pinned-Torch",
        full_cumsum_qualification=False,original224_qualification_transferred=False)

def expected_case(C,P,spec,case,counts,handles):
    C.need(spec in cases(),"one of the four separate complete fixed regression specifications")
    literals={}
    for name,field,tracked in (("input","words",True),("right","right_words",True),
                              ("seed","seed_words",False)):
        raw,shape,stride=P.physical_literal(spec[field],spec["shape"],None,4)
        literals[name]=dict(dtype=4,shape=shape,logical_shape=spec["shape"],
                            storage_hex=raw.hex(),requires_grad=tracked)
    operations=case["complete_operations"]
    C.need({row["output"]:row["arguments"] for row in operations
            if row["operation"]=="literal"}==literals,
           "complete binary parent/seed raw words are fixed independently of recorded intents")
    binary=[row for row in operations if row["operation"] in ("add","mul")]
    C.need(len(binary)==1 and binary[0]["operation"]==spec["parent"]
        and binary[0]["arguments"]==dict(left="input",right="right") and binary[0]["output"]=="parent",
        "one complete native binary operation with both captured parents")
    scans=[row for row in operations if row["operation"]=="cumsum"]
    C.need(len(scans)==1 and scans[0]["arguments"]==dict(input="parent",dim=spec["scans"][0])
        and scans[0]["output"]=="scan-0","exact signed dimension consumes the actual binary result")
    failure=spec["expected_reference_failure"]
    expected={97:3,2:1,193:1,93:1,57:1 if failure else 2,91:2 if failure else 12}
    if failure:expected[60200]=1
    else:expected[92]=2
    C.need({k:v for k,v in counts.items() if k!=41}==expected,
           "all complete binary backward, retained, canonical and clear commands")
    scalar={}
    if failure:
        scalar["expected-refusal"]=dict(stage="backward",native_status=5,reference_exception="RuntimeError")
        for leaf in ("input","right"):
            result=next(row for row in operations if row["output"]=="failure-"+leaf+"-gradient")
            scalar["failure/"+leaf+"-gradient-absent"]=result["result_handle"] is None
    else:
        for phase in ("first","rebound"):
            for leaf in ("input","right"):
                scalar[phase+"/"+leaf+"/canonical"]=(handles[phase+"-"+leaf+"-gradient"]==
                                                     handles[phase+"-"+leaf+"-canonical"])
            scalar[phase+"/retained-present"]=handles[phase+"-retained"]>0
        for leaf in ("input","right"):
            result=next(row for row in operations if row["output"]=="absent-"+leaf)
            scalar["clear/"+leaf+"/absent"]=result["result_handle"] is None
            scalar["rebound/"+leaf+"/new-binding"]=(handles["rebound-"+leaf+"-gradient"]!=
                                                  handles["first-"+leaf+"-gradient"])
    facts=case["complete_semantic_observations"]
    C.need({row["label"]:row["value"] for row in facts
            if not(type(row["value"]) is dict and "logical_hex" in row["value"])}==scalar,
           "all comparison identity facts follow full actual returned capabilities")
    snapshots={row["label"]:row["value"] for row in facts
               if type(row["value"]) is dict and "logical_hex" in row["value"]}
    for label,field in (("source-before","words"),("right-before","right_words")):
        value=snapshots[label]
        C.need(value["dtype"]==4 and value["shape"]==[2,3] and value["is_leaf"]
            and value["requires_grad"] and value["logical_hex"]==P.word_bytes(spec[field],4).hex(),
            "complete original binary64 tracked parent snapshot "+label)
    if failure:
        target=spec["mutation_destination"]
        copy=[row for row in operations if row["operation"]=="copy_no_grad"]
        C.need(len(copy)==1 and copy[0]["arguments"]==dict(destination=target,
            source="right" if target=="input" else "input"),"exact independent Saved operand mutation")
        expected=dict(snapshots["mutation-before"])
        expected["version"]+=1
        expected["logical_hex"]=P.word_bytes(spec["right_words"] if target=="input" else spec["words"],4).hex()
        C.need(snapshots["mutation-after"]==expected
            and snapshots["source-after-expected-refusal"]==snapshots["source-before-expected-refusal"]
            and snapshots["right-after-expected-refusal"]==snapshots["right-before-expected-refusal"],
            "committed explicit mutation is retained; refused backward has no further leaf changes")
    else:
        C.need(snapshots["source-after"]==snapshots["source-before"]
            and snapshots["right-after"]==snapshots["right-before"]
            and snapshots["seed-after"]==snapshots["seed-before"],
            "full original binary parents and seed unchanged after successful gradients")
