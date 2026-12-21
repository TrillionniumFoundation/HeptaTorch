"""Actual public operations only. IEEE words are never converted through host float."""
import gc
import traceback
import warnings

def semantic(snapshot):
    code={"float32":0,"float64":4}[snapshot["dtype"]]
    width=4 if code==0 else 8
    storage_bytes=(snapshot["complete_native_metadata"]["storage_numel"]*width
        if "complete_native_metadata" in snapshot else snapshot["complete_reference_storage_bytes"])
    return dict(dtype=code,element_size=width,shape=snapshot["shape"],strides=snapshot["strides"],
        numel=snapshot["numel"],storage_offset=snapshot["offset"],storage_bytes=storage_bytes,
        version=snapshot["version"],requires_grad=snapshot["requires_grad"],
        is_leaf=snapshot["leaf"],logical_hex=snapshot["logical_hex"])

class Case:
    def __init__(self,C,P,backend,spec):
        self.C,self.P,self.backend,self.spec=C,P,backend,spec
        self.objects={};self.order=[];self.trace=[];self.snapshots=[];self.facts=[]
        self.assertions=[];self.cleanup=[];self.stage="setup"
        self.native=backend.kind=="native"
        self.first=backend.frame_position() if self.native else None
        self.result=dict(schema="heptatorch.cumsum-typed.complete-case.v1",status="FAIL",
            id=spec["id"],spec=spec,backend=backend.kind,first_frame=self.first,last_frame=None,
            complete_operations=self.trace,complete_snapshots=self.snapshots,
            complete_semantic_observations=self.facts,assertions=self.assertions,
            expected_refusal=None,complete_warnings=[],cleanup_errors=self.cleanup)
        backend.typed_cumsum_partial=self.result

    def check(self,value,label):
        self.C.need(value,label)
        self.assertions.append(dict(name=label,passed=True))

    def frame(self):
        return self.backend.frame_position() if self.native else None

    def hold(self,name,value):
        self.check(name not in self.objects,"unique live label "+name)
        if value is not None:
            self.objects[name]=value;self.order.append(name)
        return value

    def call(self,operation,arguments,function,output=None):
        row=dict(ordinal=len(self.trace),stage=self.stage,operation=operation,
            arguments=arguments,first_frame=self.frame(),last_frame=None,status="ENTERED",
            output=output,result_handle=None,complete_error=None,native_status=None,native_opcodes=None)
        self.trace.append(row)
        try:
            value=function()
            if output is not None and value is not None:
                self.hold(output,value)
                row["result_handle"]=str(value._handle) if self.native else str(value._cdata)
            row["status"]="RETURNED";return value
        except BaseException as error:
            row.update(status="THREW",complete_error=self.C.error(error))
            if self.native and hasattr(error,"status") and hasattr(error,"opcodes"):
                row.update(native_status=error.status,native_opcodes=list(error.opcodes))
            raise
        finally:
            row["last_frame"]=self.frame()

    def literal(self,name,words,shape,strides=None,requires_grad=False):
        raw,physical_shape,actual_stride=self.P.physical_literal(words,shape,strides,self.spec["dtype"])
        code=self.spec["dtype"];dtype=self.P.DTYPES[code]
        args=dict(dtype=code,shape=physical_shape,logical_shape=shape,storage_hex=raw.hex(),
                  requires_grad=requires_grad if actual_stride is None else False)
        def create():
            if self.native:
                return self.backend.runtime.from_bytes(raw,physical_shape,
                    dtype=getattr(self.backend.runtime.dtypes,dtype),
                    requires_grad=args["requires_grad"])
            torch=self.backend.torch
            if not raw:
                value=torch.empty(tuple(physical_shape),dtype=getattr(torch,dtype))
            else:
                value=torch.frombuffer(bytearray(raw),dtype=getattr(torch,dtype)).clone().reshape(physical_shape)
            return value.requires_grad_(args["requires_grad"])
        initial=name if actual_stride is None else name+"-storage"
        value=self.call("literal",args,create,initial)
        if actual_stride is not None:
            value=self.call("as_strided",dict(input=initial,shape=shape,strides=actual_stride,offset=0),
                lambda:self.objects[initial].as_strided(tuple(shape),tuple(actual_stride),0),name)
            if requires_grad:
                self.call("requires_grad",dict(input=name,value=True),
                          lambda:self.objects[name].requires_grad_(True))
        return value

    def snapshot(self,label,name):
        value=self.objects[name]
        row=self.backend.snapshot(value)
        if self.native:
            self.check(row["dtype"]==self.P.DTYPES[self.spec["dtype"]],"real native snapshot retains original dtype")
        else:
            self.check(row["dtype"]==self.P.DTYPES[self.spec["dtype"]],"actual Torch snapshot retains original dtype")
        self.snapshots.append(dict(label=label,object=name,complete_snapshot=row))
        projected=semantic(row)
        self.facts.append(dict(label=label,value=projected))
        return row

    def scalar_fact(self,label,value):
        self.facts.append(dict(label=label,value=value))
        return value

    def release(self,name):
        if name not in self.objects:
            return
        value=self.objects.pop(name)
        if any(other is value for other in self.objects.values()):
            return
        def close():
            if self.native:
                value.close()
        self.call("release",dict(input=name),close)
        del value
        self.backend.collect()

    def gradient(self,name,output):
        return self.call("grad",dict(input=name),lambda:self.objects[name].grad,output)

    def clear(self,name):
        return self.call("clear",dict(input=name),
            lambda:self.objects[name].zero_grad(set_to_none=True) if self.native
            else setattr(self.objects[name],"grad",None))

    def backward(self,seed,retain):
        args=dict(output="output",seed=seed,retain_graph=retain)
        return self.call("backward",args,
            lambda:self.objects["output"].backward(
                self.objects[seed] if seed is not None else None,retain_graph=retain))

    def grad_observation(self,phase):
        grad=self.gradient("input",phase+"-leaf-gradient")
        self.check(grad is not None,"tracked leaf gradient exists "+phase)
        same=self.gradient("input",phase+"-canonical-gradient")
        self.scalar_fact(phase+"/canonical",same is grad)
        self.check(same is grad,"canonical getter reuses the live gradient wrapper "+phase)
        snap=self.snapshot(phase+"/leaf-gradient",phase+"-leaf-gradient")
        for i in range(len(self.spec["scans"])):
            name="scan-"+str(i)
            if name in self.objects:
                value=self.gradient(name,phase+"-retained-"+str(i))
                self.scalar_fact(phase+"/retained-present-"+str(i),value is not None)
                self.check(value is not None,"original retained scan binding exists "+phase+"/"+str(i))
                self.snapshot(phase+"/retained-"+str(i),phase+"-retained-"+str(i))
        if self.spec.get("required_raw_incoming_passthrough",False) and phase in ("first-0","clear-rebound"):
            self.check(snap["logical_hex"]==self.P.word_bytes(
                self.spec["seed_words"],self.spec["dtype"]).hex(),
                "trivial scan preserves every incoming raw word "+phase)
        return grad,snap

    def program(self):
        s=self.spec
        self.literal("input",s["words"],s["shape"],s["input_stride"],True)
        source_before=self.snapshot("source-before","input")
        self.source_before=source_before
        self.check(source_before["leaf"] and source_before["requires_grad"],
                   "explicit original tracked leaf, including noncontiguous input")
        parent="input"
        if s["parent"]!="leaf":
            parent="parent"
            self.call(s["parent"],dict(input="input"),
                      lambda:getattr(self.objects["input"],s["parent"])(),parent)
        self.snapshot("parent-before",parent)
        for i,dim in enumerate(s["scans"]):
            self.stage="scan";previous=parent if i==0 else "scan-"+str(i-1)
            name="scan-"+str(i)
            self.call("cumsum",dict(input=previous,dim=dim),
                      lambda p=previous,d=dim:self.objects[p].cumsum(d),name)
            if s["retain_intermediates"]:
                self.call("retain",dict(input=name),lambda n=name:self.objects[n].retain_grad())
            self.snapshot("scan-"+str(i),name)
        last="scan-"+str(len(s["scans"])-1)
        if s["sum_after"]:
            self.call("sum",dict(input=last),lambda:self.objects[last].sum(),"output")
        else:
            self.hold("output",self.objects[last])
        output=self.snapshot("output-before","output")
        for i in s["release_intermediate_indexes"]:
            self.release("scan-"+str(i))
        self.stage="seed"
        seed=None
        if not s["implicit_seed"]:
            seed="seed"
            self.literal(seed,s["seed_words"],output["shape"],s["seed_stride"],False)
            self.snapshot("seed-before",seed)
        if s["mutate_saved_output"]:
            self.stage="mutate-saved-output"
            self.call("detach",dict(input=parent),lambda:self.objects[parent].detach(),"mutation-alias")
            before=self.snapshot("mutation-alias-before","mutation-alias")
            self.call("copy_no_grad",dict(destination="mutation-alias",source="input"),
                lambda:self.backend.copy_no_grad(self.objects["mutation-alias"],self.objects["input"]))
            after=self.snapshot("mutation-alias-after","mutation-alias")
            changed=self.snapshot("saved-parent-after-copy",parent)
            self.check(after["version"]==before["version"]+1 and changed["version"]==after["version"]
                and after["storage_identity"]==before["storage_identity"]==changed["storage_identity"],
                "explicit no-grad alias copy bumps the saved output shared Version exactly once")
        self.stage="backward"
        previous=None
        for index in range(s["repeats"]):
            self.backward(seed,True)
            grad,snap=self.grad_observation("first-"+str(index))
            if previous is not None:
                self.scalar_fact("first-"+str(index)+"/same-existing-binding",grad is previous)
            previous=grad
        held_name="first-"+str(s["repeats"]-1)+"-leaf-gradient"
        held_before=self.snapshot("held-before-clear",held_name)
        self.stage="clear"
        self.clear("input")
        absent=self.gradient("input","absent-gradient")
        self.scalar_fact("gradient-cleared",absent is None)
        self.check(absent is None,"clear removes only the leaf binding")
        held_after=self.snapshot("held-after-clear",held_name)
        self.check(held_before["logical_hex"]==held_after["logical_hex"]
            and held_before["version"]==held_after["version"],"held old gradient survives binding clear")
        singleton=s.get("required_raw_incoming_passthrough",False)
        self.stage="backward"
        self.backward(seed,singleton)
        rebound,unused=self.grad_observation("clear-rebound")
        self.scalar_fact("clear-rebound/new-binding",rebound is not self.objects[held_name])
        self.check(rebound is not self.objects[held_name],"held old gradient is not the new canonical binding")
        if singleton:
            self.stage="clear"
            self.clear("input")
            self.check(self.gradient("input","second-absent") is None,"second binding clear is explicit")
            zeros=["0"*(2*self.P.WIDTHS[s["dtype"]]) for unused in range(output["numel"])]
            self.literal("zero-seed",zeros,output["shape"],None,False)
            self.snapshot("existing-zero/seed","zero-seed")
            self.stage="backward"
            self.backward("zero-seed",True)
            self.grad_observation("existing-zero")
            self.backward(seed,False)
            self.grad_observation("existing-zero-plus-incoming")
        self.stage="source-readback"
        source_after=self.snapshot("source-after","input")
        self.check(semantic(source_before)==semantic(source_after),
                   "all original input bytes, layout, dtype, leaf flags and Version remain unchanged")
        if seed is not None:
            self.snapshot("seed-after",seed)
        self.result["status"]="OBSERVED_COMPLETE_TYPED_CUMSUM_ACTIONS"

    def execute(self):
        primary=None
        try:
            with warnings.catch_warnings(record=True) as observed:
                warnings.simplefilter("always")
                try:
                    self.program()
                except BaseException as error:
                    expected=self.P.failure_contract(self.spec)
                    if expected is None:
                        raise
                    stage,status,reference_type=expected
                    row=self.trace[-1]
                    self.check(self.stage==stage and row["status"]=="THREW",
                               "expected refusal occurred at its exact operation")
                    if self.native:
                        self.check(isinstance(error,RuntimeError) and type(getattr(error,"status",None)) is int
                            and error.status==status and list(error.opcodes)==([193] if stage=="scan" else [57]),
                            "original full native status and opcode are retained")
                    else:
                        self.check(type(error).__name__==reference_type,
                                   "actual fixed Torch refusal category")
                    self.result["expected_refusal"]=dict(stage=stage,native_status=status,
                        reference_exception=reference_type,complete_exception=self.C.error(error),
                        actual_native_status=getattr(error,"status",None),
                        actual_native_opcodes=list(error.opcodes) if hasattr(error,"opcodes") else None)
                    self.scalar_fact("expected-refusal",dict(stage=stage,native_status=status,
                                                            reference_exception=reference_type))
                    if "input" in self.objects:
                        after=self.snapshot("source-after-expected-refusal","input")
                        self.check(semantic(after)==semantic(self.source_before),
                                   "expected refusal preserves the complete original input")
                    self.result["status"]="OBSERVED_EXPECTED_TYPED_CUMSUM_REFUSAL"
                else:
                    self.check(not self.spec["expected_reference_failure"],
                               "an expected refusal cannot become a fabricated success")
                finally:
                    self.result["complete_warnings"]=[
                        dict(category=w.category.__name__,message=str(w.message)) for w in observed]
                self.check(self.result["complete_warnings"]==[],"no unadmitted warnings")
        except BaseException as error:
            primary=error;self.result["status"]="FAIL";self.result["failure"]=self.C.error(error)
            raise
        finally:
            for name in reversed(self.order):
                try:
                    self.release(name)
                except BaseException as error:
                    self.cleanup.append(dict(object=name,complete_error=self.C.error(error)))
                    if primary is not None:
                        primary.add_note("typed cumsum cleanup also failed: "+repr(error))
                    else:
                        primary=error
            self.result["last_frame"]=self.frame()
            if self.cleanup:
                self.result["status"]="FAIL"
                if primary is not None and __import__("sys").exception() is None:
                    raise primary
        return self.result

def observe(C,P,backend,plan,persist,report):
    census=P.validate(plan);rows=[];report["complete_population_progress"]=rows
    for ordinal,spec in enumerate(plan["cases"]):
        case=Case(C,P,backend,spec)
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
            "entire typed case is durably read back before the next actual case")
        step.update(status="COMPLETE_CASE_SAVED",complete_durable_case_receipt=fact)
        backend.collect()
    C.need(len(rows)==92 and all(row["status"]=="COMPLETE_CASE_SAVED" for row in rows),
           "all fixed typed cases complete and individually durable")
    return dict(population="typed92",cases=92,census=census,complete_original_cases=rows,
        actual_native=backend.kind=="native",actual_Torch=backend.kind=="pinned-Torch",
        full_cumsum_qualification=False,original224_qualification_transferred=False)

def comparison_view(result):
    return dict(id=result["id"],spec=result["spec"],status=result["status"],
        complete_semantic_observations=result["complete_semantic_observations"],
        expected_refusal=(None if result["expected_refusal"] is None else {
            key:result["expected_refusal"][key] for key in ("stage","native_status","reference_exception")}),
        complete_warnings=result["complete_warnings"],cleanup_errors=result["cleanup_errors"])
