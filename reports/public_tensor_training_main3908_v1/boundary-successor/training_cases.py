"""One-image public Linear, cumsum and optimizer training observations.
No Tensor numerical operation is computed by this observer.
"""
from collections.abc import Mapping
import struct
import traceback
import warnings

CASE_NAMES = ("training-f32-cumsum-sgd", "training-f64-linear-adamw",
              "training-mixed-module-state", "training-saved-version",
              "training-f64-view-clone")


def _scenario(B, name):
    if name not in CASE_NAMES:
        raise ValueError("unknown fixed training case")
    facts, assertions, errors, native_only = {}, [], [], {}
    B.training_partial = dict(id=name, facts=facts, assertions=assertions,
                              errors=errors, native_only=native_only)
    first_frame = B.frame_position() + 1 if B.kind == "native" else None
    def need(ok, label):
        if not ok:
            raise ValueError(name + ": " + label)
        assertions.append(dict(label=label, passed=True))
    def snap(label, x):
        value=B.snapshot(x);facts[label]=value;return value
    def portable(value):
        if B.is_tensor(value):return B.snapshot(value)
        if isinstance(value,Mapping):
            return dict(ordered_mapping=[[portable(k),portable(v)] for k,v in value.items()])
        if isinstance(value,(tuple,list)):return [portable(v) for v in value]
        if type(value) is float:return dict(scalar_binary64=struct.pack("<d",value).hex())
        if type(value) in (str,int,bool) or value is None:return value
        raise TypeError("finite state metadata type")
    def save(label,opt):
        state=opt.state_dict();facts[label]=portable(state);return state
    def layer(dtype):
        m=B.linear64(2,2) if dtype=="float64" else B.linear(2,2)
        B.copy_no_grad(m.weight,B.tensor([1.,-0.5,0.25,2.],(2,2),dtype))
        B.copy_no_grad(m.bias,B.tensor([0.125,-0.25],(2,),dtype))
        return m
    def inputs(dtype):
        return (B.tensor([0.5,-1.,2.,0.25],(2,2),dtype,requires_grad=True),
                B.tensor([1.,-0.5,0.25,-1.],(2,2),dtype))
    def optimizer(algorithm,params,**options):
        kw=dict(lr=0.125,foreach=False,fused=False)
        if algorithm=="AdamW":kw.update(betas=(0.5,0.25),eps=0.25,weight_decay=0.125)
        kw.update(options);return B.make_optimizer(algorithm,params,**kw)
    def grads(prefix,m,x):
        for key,p in (("input",x),("weight",m.weight),("bias",m.bias)):
            value=p.grad;need(value is not None,prefix+" "+key+" gradient exists");snap(prefix+"_"+key+"_grad",value)
    def same(a,b):
        need(a["tensor_identity"]==b["tensor_identity"] and a["storage_identity"]==b["storage_identity"],
             "Parameter and Storage identity survive native training")
    def shared(params,opt):
        if B.kind=="native":
            if len(B.runtimes)!=1 or any(p._live() is not B.runtime for p in params):
                raise ValueError("one admitted Runtime and Owner for every Parameter")
            for p in params:
                if any(B.is_tensor(v) and v._live() is not B.runtime for v in opt.state[p].values()):
                    raise ValueError("optimizer state cannot migrate to a second Owner")
            native_only["same_image"]=dict(source=dict(B.runtime._spec["source"]),
                native=dict(B.runtime._spec["native"]),owner_root=str(B.runtimes[0][1]),
                parameters=[str(p._handle) for p in params],config_opcode=60201,state_import_opcode=60202)
    B.seed(12345)
    with warnings.catch_warnings(record=True) as observed:
        warnings.simplefilter("always")
        if name=="training-f32-cumsum-sgd":
            m=layer("float32");x,seed=inputs("float32");params=list(m.parameters())
            opt=optimizer("SGD",params,momentum=0.5,dampening=0.25)
            before=[snap("before_"+str(i),p) for i,p in enumerate(params)]
            y=m(x);z=y.cumsum(-1);z.retain_grad()
            snap("linear",y);snap("cumsum",z);snap("seed",seed);z.backward(seed)
            grads("first",m,x);snap("cumsum_grad",z.grad);held=m.weight.grad
            opt.step();moment=opt.state[m.weight]["momentum_buffer"];checkpoint=save("state_first",opt)
            for i,(p,old) in enumerate(zip(params,before)):
                now=snap("after_"+str(i),p);same(old,now);facts["version_delta_"+str(i)]=now["version"]-old["version"]
            opt.param_groups[0]["lr"]=0.0625;opt.zero_grad(set_to_none=False)
            need(m.weight.grad is held,"zero_grad retains the canonical gradient Tensor");snap("held_zero",held)
            m(x).cumsum(-1).backward(seed);opt.step()
            need(opt.state[m.weight]["momentum_buffer"] is moment and checkpoint["state"][0]["momentum_buffer"] is moment,
                 "momentum aliases survive scheduler and second training step")
            snap("weight_second",m.weight);snap("bias_second",m.bias);save("state_second",opt);shared(params,opt)
        elif name=="training-f64-linear-adamw":
            m=layer("float64");x,seed=inputs("float64");params=list(m.parameters())
            opt=optimizer("AdamW",params,amsgrad=True)
            before=[snap("before_"+str(i),p) for i,p in enumerate(params)]
            y=m(x);y.retain_grad();snap("output",y);snap("seed",seed);y.backward(seed)
            grads("first",m,x);snap("retained_output_grad",y.grad);opt.step()
            held={p:dict(opt.state[p]) for p in params};save("state_first",opt)
            for i,(p,old) in enumerate(zip(params,before)):
                now=snap("after_"+str(i),p);same(old,now)
                need(all(B.snapshot(opt.state[p][k])["dtype"]=="float64" for k in ("exp_avg","exp_avg_sq","max_exp_avg_sq")),
                     "binary64 Linear parameters have binary64 moments")
                need(B.snapshot(opt.state[p]["step"])["dtype"]=="float32","Adam scalar step keeps independent default dtype")
            weights,checkpoint=m.state_dict(),opt.state_dict();weight=m.weight
            m.load_state_dict(weights);opt.load_state_dict(checkpoint)
            need(m.weight is weight,"Module load preserves the original optimizer Parameter")
            need(all(opt.state[p][k] is v for p in params for k,v in held[p].items()),
                 "same-owner state load preserves every live state Tensor alias")
            opt.zero_grad();m(x).backward(seed);opt.step()
            snap("weight_restored",m.weight);snap("bias_restored",m.bias);save("state_restored",opt);shared(params,opt)
        elif name=="training-mixed-module-state":
            m=B.nn.Module();m.branch64=layer("float64");m.branch32=layer("float32");m.alias=m.branch64.weight
            params=list(m.parameters())
            need(len(params)==4 and len({id(p) for p in params})==4,"shared mixed Module deduplicates tied Parameter")
            opt=optimizer("AdamW",params);xd,sd=inputs("float64");xs,ss=inputs("float32")
            before=[snap("before_"+str(i),p) for i,p in enumerate(params)]
            yd,ys=m.branch64(xd),m.branch32(xs);snap("double_output",yd);snap("single_output",ys)
            yd.backward(sd);ys.backward(ss);grads("double",m.branch64,xd);grads("single",m.branch32,xs);opt.step()
            for i,(p,old) in enumerate(zip(params,before)):
                now=snap("after_"+str(i),p);same(old,now)
                need(B.snapshot(opt.state[p]["exp_avg"])["dtype"]==now["dtype"]
                     and B.snapshot(opt.state[p]["exp_avg_sq"])["dtype"]==now["dtype"],
                     "mixed-group moments follow each destination Parameter dtype")
            save("state_first",opt);weights,checkpoint=m.state_dict(),opt.state_dict()
            m.load_state_dict(weights);opt.load_state_dict(checkpoint)
            need(m.alias is m.branch64.weight and list(m.parameters())==params,
                 "mixed Module and optimizer roundtrip keep all shared Parameters")
            opt.zero_grad();m.branch64(xd).backward(sd);m.branch32(xs).backward(ss);opt.step()
            for i,p in enumerate(params):snap("restored_"+str(i),p)
            save("state_restored",opt);shared(params,opt)
        elif name=="training-saved-version":
            m=layer("float64");x,seed=inputs("float64");params=list(m.parameters());opt=optimizer("AdamW",params)
            stale=m(x);snap("saved_output",stale);m(x).backward(seed);opt.step()
            before=[snap("before_refusal_"+str(i),p) for i,p in enumerate(params)];first=B.frame_position()
            try:stale.backward(seed)
            except Exception as error:
                errors.append(dict(label="optimizer invalidates Saved Version",type=type(error).__name__,
                    text=str(error),args=repr(error.args),complete_traceback=traceback.format_exc(),
                    notes=list(getattr(error,"__notes__",())),native_status=getattr(error,"status",None),
                    native_opcodes=list(getattr(error,"opcodes",()))))
                need(isinstance(error,RuntimeError),"Saved-Version refusal is an actual RuntimeError")
                if B.kind=="native":
                    if error.status!=6 or error.opcodes!=(57,):raise ValueError("exact native Saved-Version refusal")
                    native_only["refusal_window"]=dict(owner_root=str(B.runtimes[0][1]),first=first+1,last=B.frame_position(),status=6)
            else:raise ValueError("expected refusal of stale saved forward after optimizer step")
            for i,(p,old) in enumerate(zip(params,before)):
                now=snap("after_refusal_"+str(i),p)
                need(now["logical_hex"]==old["logical_hex"] and now["version"]==old["version"],
                     "failed backward keeps previously acknowledged parameter updates unchanged")
            save("state_after_refusal",opt);shared(params,opt)
        elif name=="training-f64-view-clone":
            m=layer("float64");params=list(m.parameters());opt=optimizer("AdamW",params)
            x=B.tensor([0.5,-1.,2.,0.25],(4,),"float64",requires_grad=True)
            view=x.view(2,2);copied=view.clone();copied.retain_grad()
            need(B.same_storage(x,view),"native view shares original typed Storage")
            need(not B.same_storage(view,copied),"native clone has independent typed Storage")
            snap("leaf",x);snap("view",view);snap("clone",copied)
            y=m(copied);seed=B.tensor([1.,-0.5,0.25,-1.],(2,2),"float64")
            snap("output",y);snap("seed",seed);y.backward(seed)
            need(x.grad is not None and copied.grad is not None,"view and clone propagate and retain original binary64 gradients")
            snap("leaf_gradient",x.grad);snap("clone_gradient",copied.grad)
            snap("weight_gradient",m.weight.grad);snap("bias_gradient",m.bias.grad)
            opt.step();snap("weight_after",m.weight);snap("bias_after",m.bias);save("optimizer_state",opt);shared(params,opt)
        else:raise AssertionError(name)
    complete_warnings=[dict(category=w.category.__name__,text=str(w.message),filename=w.filename,lineno=w.lineno) for w in observed]
    need(not complete_warnings,"joint training emits no unexpected warning")
    if B.kind == "native":
        native_only["case_window"] = dict(owner_root=str(B.runtimes[0][1]),
            first=first_frame, last=B.frame_position())
    B.training_partial["complete_warnings"] = complete_warnings
    return dict(schema="heptatorch.training-unified.actual-shared-scenario.v1",
        status="PASS_FINITE_ACTUAL_SHARED_TRAINING_SCENARIO",id=name,backend=B.kind,
        facts=facts,assertions=assertions,errors=errors,native_only=native_only,
        complete_warnings=complete_warnings,full_training_qualification=False)


def scenario(B, name):
    if name not in CASE_NAMES:
        raise ValueError("unknown fixed training case")
    policy = dict(required="float32", before=None, configured=None, restored=None,
                  native_windows={}, restoration_failure=None)
    B.training_partial = dict(id=name, default_dtype_policy=policy)
    primary, result = None, None
    def default_call(label, dtype=None):
        first = B.frame_position() + 1 if B.kind == "native" else None
        try:
            return B.scalar_default(dtype)
        finally:
            if B.kind == "native":
                policy["native_windows"][label] = dict(
                    owner_root=str(B.runtimes[0][1]), first=first, last=B.frame_position())
    try:
        policy["before"] = default_call("observe")
        if policy["before"] not in ("float32", "float64"):
            raise ValueError("complete original scalar default dtype")
        policy["configured"] = default_call("configure", "float32")
        if policy["configured"] != "float32":
            raise ValueError("each shared training case requires an acknowledged F32 scalar default")
        result = _scenario(B, name)
        result["default_dtype_policy"] = policy
        result["facts"]["scalar_default_policy"] = dict(required="float32", configured=policy["configured"])
        result["assertions"].append(dict(label="actual scalar default is float32 for this complete case", passed=True))
        return result
    except BaseException as error:
        primary = error
        raise
    finally:
        try:
            if policy["before"] in ("float32", "float64"):
                policy["restored"] = default_call("restore", policy["before"])
                if policy["restored"] != policy["before"]:
                    raise ValueError("restore the exact pre-case scalar default dtype")
                if result is not None:
                    result["facts"]["scalar_default_policy"]["restored_to_before"] = True
                    result["assertions"].append(dict(label="the pre-case scalar default is restored", passed=True))
        except BaseException as cleanup:
            policy["restoration_failure"] = dict(type=type(cleanup).__name__, message=str(cleanup),
                args=repr(cleanup.args), complete_traceback=traceback.format_exc(),
                notes=list(getattr(cleanup, "__notes__", ())))
            if primary is None:
                raise
            primary.add_note("scalar default restoration also failed: " + repr(cleanup))
        finally:
            B.training_partial["default_dtype_policy"] = policy


def comparison_view(row):
    def visit(value):
        if isinstance(value, list):
            return [visit(child) for child in value]
        if isinstance(value, dict):
            if "logical_hex" in value:
                return {key:value[key] for key in ("dtype","shape","strides","numel",
                    "offset","requires_grad","leaf","logical_hex")}
            return {key:visit(child) for key,child in value.items()}
        return value
    return dict(id=row["id"],facts=visit(row["facts"]),
                assertions=[item["label"] for item in row["assertions"]],
                refusal_labels=[item["label"] for item in row["errors"]])
