"""One additional same-Parameter dual-Linear MSE case; original fixed21 is unchanged.

Call only in the existing admitted private reference or installed native worker.
Numeric operations occur exclusively in the supplied native Runtime or Torch.
The caller binds and retains the complete source modules, input and process IO.
"""
import traceback

FIXED_GIT="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"


def _capture_error(error):
    return dict(type_module=type(error).__module__,type_name=type(error).__qualname__,
        message=str(error),repr=repr(error),notes=list(getattr(error,"__notes__",[])),
        complete_traceback="".join(traceback.format_exception(type(error),error,error.__traceback__)))


def _need(value,message):
    if not value:
        raise ValueError(message)


def _options(helper,case):
    p=case["optimizer"]
    _need(p["kind"]=="AdamW","the fixed shared-Parameter optimizer")
    return dict(lr=helper._f64(p["lr_word"]),
        betas=(helper._f64(p["beta1_word"]),helper._f64(p["beta2_word"])),
        eps=helper._f64(p["epsilon_word"]),weight_decay=helper._f64(p["weight_decay_word"]),
        amsgrad=p["amsgrad"],maximize=p["maximize"],foreach=p["foreach"],
        capturable=p["capturable"],differentiable=p["differentiable"],fused=p["fused"])


class Native:
    def __init__(self,api,runtime,helper):
        _need(isinstance(runtime,api.Runtime),"the installed public Runtime")
        runtime._recheck()
        self.api,self.runtime,self.helper=api,runtime,helper
        self.owned=helper.Owned()

    def default(self):
        self.helper._default_f32(self.runtime)
        return "torch.float32"

    def tensor(self,spec):
        return self.helper._tensor(self.runtime,self.owned,spec)

    def parameter(self,spec):
        return self.owned.keep(self.api.nn.Parameter(self.tensor(spec)))

    def optimizer(self,weight,bias,case):
        result=self.api.optim.AdamW([weight,bias],**_options(self.helper,case))
        self.owned.optimizers.append(result)
        return result

    def linear(self,source,weight,bias):
        return self.owned.keep(self.runtime.linear(source,weight,bias))

    def mse(self,left,right):
        return self.owned.keep(self.runtime.mse_loss(left,right))

    def observe(self,value):
        return self.helper._observe(self.runtime,value)

    def grad(self,value):
        return self.helper._gradient(self.runtime,self.owned,value)

    def state(self,optimizer,parameter):
        return self.helper._state(self.runtime,self.owned,optimizer,parameter)

    def close(self,primary):
        return self.owned.close(primary)


class Torch:
    def __init__(self,torch,helper):
        _need(torch.version.git_version==FIXED_GIT,"fixed complete Torch source")
        _need(torch.get_num_threads()==1 and
              torch.get_default_dtype() is torch.float32,
              "parent establishes serial lane4 and F32 lazy-step profile")
        self.torch,self.helper=torch,helper

    def default(self):
        _need(self.torch.get_default_dtype() is self.torch.float32,"reference F32 scalar default")
        _need(self.torch.get_num_threads()==1,"reference remains single-threaded")
        return "torch.float32"

    def tensor(self,spec):
        return self.helper._tensor(self.torch,spec)

    def parameter(self,spec):
        return self.torch.nn.Parameter(self.tensor(spec))

    def optimizer(self,weight,bias,case):
        return self.torch.optim.AdamW([weight,bias],**_options(self.helper,case))

    def linear(self,source,weight,bias):
        return self.torch.nn.functional.linear(source,weight,bias)

    def mse(self,left,right):
        return self.torch.nn.functional.mse_loss(left,right,reduction="mean")

    def observe(self,value):
        return self.helper._observe(self.torch,value)

    def grad(self,value):
        return self.observe(value.grad)

    def state(self,optimizer,parameter):
        result=self.helper._optimizer_state(self.torch,optimizer,parameter)
        _need(result["step"]["dtype"]=="torch.float32" and result["step"]["shape"]==[],
              "independent F32 lazy scalar step")
        return result

    def close(self,primary):
        return []


def _run(backend,population,progress):
    _need(population["schema"]=="heptatorch.f64-mse.shared-linear-addendum.v1"
          and population["case_count"]==1 and len(population["cases"])==1,
          "one separately bound addendum, not a modified fixed21")
    case,=population["cases"]
    _need(case["ordinal"]==0 and case["operation"]=="shared_linear_mse_adamw_two_steps"
          and len(case["steps"])==2 and case["same_weight_object_both_branches"] is True
          and case["same_bias_object_both_branches"] is True
          and case["old21_population_replaced"] is False,"exact two-step shared-Parameter case")
    steps=[]
    progress.update(phase="BEFORE_DEFAULT",case_ordinal=case["ordinal"],case_id=case["id"],
                    completed_steps=steps,current_step=None)
    before_default=backend.default()
    progress["default_before"]=before_default
    progress["phase"]="BEFORE_PARAMETER_CONSTRUCTION"
    weight,bias=backend.parameter(case["weight"]),backend.parameter(case["bias"])
    progress["phase"]="BEFORE_OPTIMIZER_CONSTRUCTION"
    optimizer=backend.optimizer(weight,bias,case)
    for ordinal,step in enumerate(case["steps"]):
        row=dict(ordinal=ordinal)
        current=dict(ordinal=ordinal,fixed_step=step,phase="BEFORE_ZERO_GRAD",
                     optimizer_step_returned=False,complete_row_so_far=row)
        progress.update(phase="STEP_IN_PROGRESS",current_step=current)
        optimizer.zero_grad(set_to_none=True)
        current["phase"]="BEFORE_INPUT_CREATION"
        left_input,right_input=backend.tensor(step["left"]),backend.tensor(step["right"])
        row["parameters_before"]={}
        current["phase"]="BEFORE_WEIGHT_SNAPSHOT"
        row["parameters_before"]["weight"]=backend.observe(weight)
        current["phase"]="BEFORE_BIAS_SNAPSHOT"
        row["parameters_before"]["bias"]=backend.observe(bias)
        current["phase"]="BEFORE_LEFT_LINEAR"
        left=backend.linear(left_input,weight,bias)
        current["phase"]="BEFORE_RIGHT_LINEAR"
        right=backend.linear(right_input,weight,bias)
        _need(left is not right,"two distinct nonleaf parent Tensors")
        current["phase"]="BEFORE_LEFT_RETAIN"
        left.retain_grad()
        current["phase"]="BEFORE_RIGHT_RETAIN"
        right.retain_grad()
        current["phase"]="BEFORE_MSE"
        loss=backend.mse(left,right)
        current["phase"]="BEFORE_BACKWARD"
        loss.backward()
        current["phase"]="BACKWARD_RETURNED_BEFORE_OBSERVATIONS"
        row["left_input"]=backend.observe(left_input)
        row["right_input"]=backend.observe(right_input)
        row["left_prediction"]=backend.observe(left)
        row["right_prediction"]=backend.observe(right)
        row["loss"]=backend.observe(loss)
        row["left_input_gradient"]=backend.grad(left_input)
        row["right_input_gradient"]=backend.grad(right_input)
        row["retained_left_gradient"]=backend.grad(left)
        row["retained_right_gradient"]=backend.grad(right)
        row["shared_weight_gradient"]=backend.grad(weight)
        row["shared_bias_gradient"]=backend.grad(bias)
        current["phase"]="BEFORE_OPTIMIZER_STEP"
        optimizer.step()
        current.update(optimizer_step_returned=True,phase="STEP_RETURNED_BEFORE_PARAMETER_READBACK")
        row["parameters_after"]={}
        row["parameters_after"]["weight"]=backend.observe(weight)
        row["parameters_after"]["bias"]=backend.observe(bias)
        current["phase"]="BEFORE_OPTIMIZER_STATE_READBACK"
        row["optimizer_state_after"]={}
        row["optimizer_state_after"]["weight"]=backend.state(optimizer,weight)
        row["optimizer_state_after"]["bias"]=backend.state(optimizer,bias)
        steps.append(row)
        current["phase"]="STEP_COMPLETE"
        progress["current_step"]=None
    progress["phase"]="BEFORE_FINAL_DEFAULT_CHECK"
    after_default=backend.default()
    progress.update(phase="COMPLETE_STEPS_AND_DEFAULTS",default_after=after_default)
    return dict(ordinal=case["ordinal"],id=case["id"],
        status="OBSERVED_TWO_SHARED_PARAMETER_TRAINING_STEPS",
        complete_steps=steps,default_before=before_default,default_after=after_default)


def _collect(backend,population,provenance,retained):
    _need(type(retained) is dict and not retained,"fresh caller-owned retained result")
    retained.update(status="ENTERED",complete_result=None,primary_present=False,secondary=[],progress={})
    primary=None
    try:
        result=_run(backend,population,retained["progress"])
        retained["complete_result"]=result
    except BaseException as error:
        primary=error
        retained.update(status="FAILED",primary_present=True,
                        complete_primary=_capture_error(error))
    finally:
        try:
            retained["secondary"]=backend.close(primary)
        except BaseException as cleanup:
            retained["secondary"].append(_capture_error(cleanup))
            if primary is None:
                primary=cleanup
                retained.update(status="FAILED_CLEANUP",primary_present=True,
                                complete_primary=_capture_error(cleanup))
    if primary is not None:
        retained["complete_primary"]=_capture_error(primary)
        raise primary.with_traceback(primary.__traceback__)
    retained["status"]="COMPLETE_SOURCE_BOUND_OBSERVATION_ONLY"
    return dict(schema="heptatorch.f64-mse.shared-linear-observation.v1",
        complete=True,complete_population=population,
        complete_observation=retained["complete_result"],cleanup=retained["secondary"],
        complete_parent_environment_provenance=provenance,
        numeric_qualified=False,image_admitted=False,original_fixed21_changed=False)


def collect_native_shared_linear(api,runtime,population,provenance,helper,retained):
    result=_collect(Native(api,runtime,helper),population,provenance,retained)
    runtime._recheck()
    result.update(native_source=runtime._proof["source"],native_image=runtime._proof["native"])
    return result


def collect_torch_shared_linear(torch,population,provenance,helper,retained):
    return _collect(Torch(torch,helper),population,provenance,retained)
