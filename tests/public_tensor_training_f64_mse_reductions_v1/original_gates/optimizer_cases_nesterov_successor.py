"""Shared actual Module/Parameter/SGD/AdamW training and state observations.

This file performs no alternate optimizer or Tensor arithmetic. Every update
uses the selected original HIA public entry or the fixed Torch reference.
"""
from collections.abc import Mapping
import struct
import traceback
import warnings

CASE_NAMES = (
    "sgd-module-tied-plain",
    "sgd-momentum-config-retains-state",
    "sgd-nesterov-maximize",
    "same-group-duplicates-warning",
    "zero-grad-held-storage",
    "defined-grad-requires-false",
    "state-read-does-not-sync-config",
    "sgd-writable-state-alias",
    "sgd-load-foreign-cast",
    "adamw-config-retains-state",
    "adamw-amsgrad",
    "adamw-amsgrad-transition",
    "adamw-load-numeric-step",
    "ordered-groups-after-missing-lr",
    "Module-and-optimizer-roundtrip",
)


def scenario(B, name):
    if name not in CASE_NAMES:
        raise ValueError("unknown fixed optimizer scenario")
    facts, assertions, errors, native_only = {}, [], [], {}
    def need(value, label):
        if not value:
            raise ValueError(name + ": " + label)
        assertions.append(dict(label=label, passed=True))
    def snap(label, value):
        result = B.snapshot(value)
        facts[label] = result
        return result
    def parameter(values=(1., -2.)):
        return B.nn.Parameter(B.tensor(list(values), (len(values),), "float32"), requires_grad=True)
    def module():
        m = B.nn.Module()
        m.p = parameter()
        return m
    def backward(p, square=True):
        loss = (p.square() if square else p).sum()
        loss.backward()
        return loss
    def optimizer(algorithm, params, **options):
        defaults = dict(lr=0.125, foreach=False, fused=False)
        if algorithm == "AdamW":
            defaults.update(betas=(0.5, 0.25), eps=0.25, weight_decay=0.125)
        defaults.update(options)
        return B.make_optimizer(algorithm, params, **defaults)
    def portable(value):
        if B.is_tensor(value):
            return B.snapshot(value)
        if isinstance(value, Mapping):
            return dict(ordered_mapping=[[portable(key), portable(child)]
                                         for key, child in value.items()])
        if isinstance(value, (tuple, list)):
            return [portable(child) for child in value]
        if type(value) is float:
            return dict(scalar_binary64=struct.pack("<d", value).hex())
        if type(value) in (str, int, bool) or value is None:
            return value
        raise TypeError("explicit finite metadata type: " + type(value).__name__)
    def saved(label, opt):
        state = opt.state_dict()
        facts[label] = dict(state_keys=list(state["state"]),
                            state=portable(state["state"]),
                            param_groups=portable(state["param_groups"]))
        return state
    def identity(before, after):
        need(before["tensor_identity"] == after["tensor_identity"]
             and before["storage_identity"] == after["storage_identity"],
             "optimizer preserves public Parameter and Storage identity")
    def failure(call, label, expected_type):
        try:
            call()
        except Exception as error:
            errors.append(dict(label=label, type=type(error).__name__, text=str(error),
                args=repr(error.args), complete_traceback=traceback.format_exc(),
                notes=list(getattr(error, "__notes__", ()))))
            need(isinstance(error, expected_type), label + " preserves exception class")
            return error
        raise ValueError("expected finite failure: " + label)

    m = module()
    if name == "sgd-module-tied-plain":
        m.tied = m.p
        params = list(m.parameters())
        need(len(params) == 1 and params[0] is m.p, "Module deduplicates one shared Parameter")
        opt = optimizer("SGD", m.parameters())
        before = snap("before", m.p)
        backward(m.p)
        snap("gradient", m.p.grad)
        need(opt.step() is None, "step without closure returns None")
        after = snap("after", m.p)
        identity(before, after)
        facts["parameter_version_delta"] = after["version"] - before["version"]
        need(facts["parameter_version_delta"] == 1, "one SGD update increments one Version")
        need(m.p is m.tied, "Module aliases retain the same Parameter")
        saved("optimizer_state", opt)
    elif name == "sgd-momentum-config-retains-state":
        opt = optimizer("SGD", [m.p], momentum=0.5, dampening=0.25, weight_decay=0.125)
        backward(m.p); opt.step(); opt.zero_grad()
        held = opt.state[m.p]["momentum_buffer"]
        before = snap("state_before", held)
        opt.param_groups[0]["lr"] = 0.0625
        opt.param_groups[0]["momentum"] = 0.25
        backward(m.p); opt.step()
        after = snap("state_after", opt.state[m.p]["momentum_buffer"])
        need(opt.state[m.p]["momentum_buffer"] is held, "scheduler update retains the exact momentum Tensor")
        facts["momentum_version_delta"] = after["version"] - before["version"]
        snap("parameter_after", m.p)
        saved("optimizer_state", opt)
    elif name == "sgd-nesterov-maximize":
        opt = optimizer("SGD", [m.p], momentum=0.5, nesterov=True,
                        maximize=True, weight_decay=0.125)
        for unused in range(2):
            opt.zero_grad()
            backward(m.p, False)
            need(opt.step() is None,
                 "Nesterov maximize step without closure returns None")
        snap("parameter_after", m.p); saved("optimizer_state", opt)
    elif name == "same-group-duplicates-warning":
        with warnings.catch_warnings(record=True) as observed:
            warnings.simplefilter("always")
            opt = optimizer("SGD", [m.p, m.p], momentum=0.5)
        facts["warnings"] = [dict(category=row.category.__name__, text=str(row.message))
                             for row in observed]
        need(len(observed) == 1 and issubclass(observed[0].category, UserWarning),
             "same-group duplicate warns and remains executable")
        before = snap("before", m.p)
        backward(m.p, False); opt.step()
        after = snap("after", m.p); identity(before, after)
        facts["parameter_version_delta"] = after["version"] - before["version"]
        state = saved("optimizer_state", opt)
        need(state["param_groups"][0]["params"] == [1, 1], "duplicate serialization uses last occurrence id")
        need(facts["parameter_version_delta"] == 2, "both ordered duplicate occurrences update the parameter")
    elif name == "zero-grad-held-storage":
        opt = optimizer("SGD", [m.p])
        backward(m.p)
        held = m.p.grad
        before = snap("gradient_before", held)
        opt.zero_grad(set_to_none=False)
        after = snap("gradient_after", m.p.grad)
        need(m.p.grad is held and B.same_storage(m.p.grad, held),
             "zero_grad False preserves the canonical held gradient")
        facts["gradient_version_delta"] = after["version"] - before["version"]
        opt.zero_grad(set_to_none=True)
        need(m.p.grad is None, "zero_grad True clears the native gradient binding")
        snap("held_after_clear", held)
    elif name == "defined-grad-requires-false":
        backward(m.p)
        m.p.requires_grad_(False)
        opt = optimizer("SGD", [m.p])
        before = snap("before", m.p)
        opt.step()
        after = snap("after", m.p)
        identity(before, after)
        need(not m.p.requires_grad and before["logical_hex"] != after["logical_hex"],
             "defined gradient participates even after requires_grad becomes False")
        facts["parameter_version_delta"] = after["version"] - before["version"]
    elif name == "state-read-does-not-sync-config":
        opt = optimizer("SGD", [m.p], momentum=0.5)
        backward(m.p); opt.step()
        held = opt.state[m.p]["momentum_buffer"]
        before = snap("parameter_before", m.p)
        snap("state_before", held)
        opt.param_groups[0]["lr"] = 0.0625
        start = B.frame_position()
        entry = opt.state[m.p]
        state = opt.state_dict()
        end = B.frame_position()
        need(entry["momentum_buffer"] is held and state["state"][0]["momentum_buffer"] is held,
             "pure state reads retain live Tensor aliases")
        if B.kind == "native":
            native_only["state_read_interval"] = dict(first=start + 1, last=end,
                owner_root=str(B.runtimes[0][1]),
                forbidden_opcodes=[71, 72, 73, 79, 60201, 60202])
        after = snap("parameter_after", m.p)
        state_after = snap("state_after", held)
        need(before["logical_hex"] == after["logical_hex"]
             and before["version"] == after["version"],
             "state read does not update parameters or Version")
        need(facts["state_before"]["logical_hex"] == state_after["logical_hex"]
             and facts["state_before"]["version"] == state_after["version"],
             "state read does not update momentum or Version")
        saved("optimizer_state", opt)
    elif name == "sgd-writable-state-alias":
        opt = optimizer("SGD", [m.p], momentum=0.5)
        backward(m.p); opt.step(); opt.zero_grad()
        state = opt.state_dict()
        old = opt.state[m.p]
        replacement = B.tensor([0.5, -0.5], (2,), "float32")
        opt.state[m.p]["momentum_buffer"] = replacement
        opt.state[m.p]["user_metadata"] = {"label": "retained", "step": 7}
        need(old["momentum_buffer"] is replacement
             and state["state"][0]["momentum_buffer"] is replacement,
             "state assignment writes through all existing mapping aliases")
        backward(m.p, False); opt.step()
        need(opt.state[m.p]["momentum_buffer"] is replacement
             and opt.state[m.p]["user_metadata"] == {"label": "retained", "step": 7},
             "native next step uses imported Tensor and retains unknown metadata")
        snap("parameter_after", m.p); saved("optimizer_state", opt)
    elif name == "sgd-load-foreign-cast":
        opt = optimizer("SGD", [m.p], momentum=0.5)
        state = opt.state_dict()
        incoming = B.foreign_tensor([0.5, -0.5], (2,), "float64")
        incoming_before = snap("foreign_before", incoming)
        state["state"] = {0: {"momentum_buffer": incoming, "user_metadata": {"seed": 3}},
                          "global_metadata": {"epoch": 2}}
        need(opt.load_state_dict(state) is None, "load_state_dict returns None")
        need(opt.state[m.p]["momentum_buffer"] is not incoming,
             "loaded foreign double state is cast into destination F32")
        snap("loaded_momentum", opt.state[m.p]["momentum_buffer"])
        backward(m.p, False); opt.step()
        incoming_after = snap("foreign_after", incoming)
        need(incoming_before["logical_hex"] == incoming_after["logical_hex"]
             and incoming_before["version"] == incoming_after["version"],
             "load and update leave the original foreign state unchanged")
        snap("parameter_after", m.p); saved("optimizer_state", opt)
    elif name in ("adamw-config-retains-state", "adamw-amsgrad", "adamw-amsgrad-transition"):
        opt = optimizer("AdamW", [m.p], amsgrad=name == "adamw-amsgrad")
        backward(m.p); opt.step(); opt.zero_grad()
        fields = dict(opt.state[m.p])
        saved("state_before", opt)
        if name == "adamw-config-retains-state":
            opt.param_groups[0]["lr"] = 0.0625
            opt.param_groups[0]["betas"] = (0.25, 0.5)
            opt.param_groups[0]["weight_decay"] = 0.0625
        elif name == "adamw-amsgrad-transition":
            opt.state[m.p]["max_exp_avg_sq"] = B.tensor([8., 16.], (2,), "float32")
            opt.param_groups[0]["amsgrad"] = True
        backward(m.p); opt.step()
        need(all(opt.state[m.p][key] is value for key, value in fields.items()),
             "configuration changes preserve all existing moment and step Tensors")
        snap("parameter_after", m.p); saved("optimizer_state", opt)
    elif name == "adamw-load-numeric-step":
        opt = optimizer("AdamW", [m.p])
        backward(m.p); opt.step(); opt.zero_grad()
        state = opt.state_dict()
        replacement = dict(state["state"][0])
        replacement["step"] = 3.0
        replacement["exp_avg"] = B.tensor([0.25, -0.5], (2,), "float32")
        replacement["user_metadata"] = {"loaded": True}
        state["state"] = {0: replacement, "global_metadata": {"epoch": 4}}
        opt.load_state_dict(state)
        need(B.is_tensor(opt.state[m.p]["step"]), "numeric legacy step becomes an actual scalar Tensor")
        saved("loaded_state", opt)
        backward(m.p, False); opt.step()
        snap("parameter_after", m.p); saved("optimizer_state", opt)
    elif name == "ordered-groups-after-missing-lr":
        m.q = parameter((2., 4.))
        opt = optimizer("SGD", [{"params": [m.p]}, {"params": [m.q]}])
        backward(m.p, False); backward(m.q, False)
        before_p, before_q = snap("p_before", m.p), snap("q_before", m.q)
        del opt.param_groups[1]["lr"]
        failure(opt.step, "later group missing lr", KeyError)
        after_p, after_q = snap("p_after", m.p), snap("q_after", m.q)
        facts["p_version_delta"] = after_p["version"] - before_p["version"]
        facts["q_version_delta"] = after_q["version"] - before_q["version"]
        need(facts["p_version_delta"] == 1 and facts["q_version_delta"] == 0
             and after_p["logical_hex"] != before_p["logical_hex"]
             and after_q["logical_hex"] == before_q["logical_hex"],
             "earlier group remains committed after a later group error")
    elif name == "Module-and-optimizer-roundtrip":
        opt = optimizer("AdamW", m.parameters())
        backward(m.p); opt.step(); opt.zero_grad()
        weights, checkpoint = m.state_dict(), opt.state_dict()
        before = snap("before", m.p)
        old_parameter = m.p
        m.load_state_dict(weights)
        opt.load_state_dict(checkpoint)
        after_load = snap("after_load", m.p)
        need(m.p is old_parameter and after_load["version"] == before["version"] + 1,
             "Module load preserves Parameter identity and invalidates its shared Version")
        need(list(m.parameters()) == [m.p], "optimizer and Module retain the same Parameter")
        backward(m.p); opt.step()
        snap("parameter_after", m.p); saved("optimizer_state", opt)
    else:
        raise AssertionError(name)
    return dict(schema="heptatorch.optimizer3924.actual-shared-scenario.v1",
        status="PASS_FINITE_ACTUAL_MODULE_OPTIMIZER_SCENARIO",id=name,
        backend=B.kind,facts=facts,assertions=assertions,errors=errors,native_only=native_only,
        full_Optimizer_qualified=False)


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


# The original15 source above is retained byte for byte. New cases exercise
# the same installed Runtime/Owner; no host numerical optimizer is provided.
LEGACY_CASE_NAMES = CASE_NAMES
LEGACY_SCENARIO = scenario
TYPED_CASE_NAMES = (
    "typed-f64-adamw-step",
    "typed-mixed-same-group",
    "typed-mixed-ordered-groups",
    "typed-f64-amsgrad",
    "typed-f64-scheduler-retains-state",
    "typed-f64-state-alias-write-through",
    "typed-load-f32-moments-to-f64",
    "typed-load-f64-moments-to-f32",
    "typed-f64-parameter-f32-step",
    "typed-f32-parameter-f64-step",
    "typed-default-f64-numeric-step",
    "typed-f64-zero-grad-held",
    "typed-mixed-ordered-failure",
    "typed-f64-duplicate-warning",
    "typed-mixed-module-state-roundtrip",
)
CASE_NAMES = LEGACY_CASE_NAMES + TYPED_CASE_NAMES


def scenario(B, name):
    if name in LEGACY_CASE_NAMES:
        return LEGACY_SCENARIO(B, name)
    if name not in TYPED_CASE_NAMES:
        raise ValueError("unknown exact typed optimizer scenario")
    facts, assertions, errors, native_only = {}, [], [], {}
    def need(value, label):
        if not value:
            raise ValueError(name + ": " + label)
        assertions.append(dict(label=label, passed=True))
    def snap(label, value):
        row = B.snapshot(value)
        facts[label] = row
        return row
    def parameter(dtype="float64", values=(1., -2.)):
        return B.nn.Parameter(B.tensor(list(values), (len(values),), dtype), requires_grad=True)
    def optimizer(params, **options):
        config = dict(lr=0.125, betas=(0.5, 0.25), eps=0.25,
                      weight_decay=0.125, foreach=False, fused=False)
        config.update(options)
        return B.make_optimizer("AdamW", params, **config)
    def backward(p):
        # Explicit typed seed uses public backward on the original leaf.
        # This does not depend on any new F64 reduction or arithmetic API.
        seed = B.tensor([1., -2.], (2,), B.snapshot(p)["dtype"])
        p.backward(seed)
        return seed
    def portable(value):
        if B.is_tensor(value):
            return B.snapshot(value)
        if isinstance(value, Mapping):
            return dict(ordered_mapping=[[portable(k), portable(v)] for k, v in value.items()])
        if isinstance(value, (tuple, list)):
            return [portable(v) for v in value]
        if type(value) is float:
            return dict(scalar_binary64=struct.pack("<d", value).hex())
        if type(value) in (str, int, bool) or value is None:
            return value
        raise TypeError("explicit finite state metadata type: " + type(value).__name__)
    def saved(label, opt):
        state = opt.state_dict()
        facts[label] = dict(state_keys=list(state["state"]), state=portable(state["state"]),
                            param_groups=portable(state["param_groups"]))
        return state
    def same(before, after):
        need(before["tensor_identity"] == after["tensor_identity"]
             and before["storage_identity"] == after["storage_identity"],
             "native updates retain Parameter and Storage identities")
    def state_types(opt, p, dtype, step=None):
        state = opt.state[p]
        need(B.snapshot(state["exp_avg"])["dtype"] == dtype
             and B.snapshot(state["exp_avg_sq"])["dtype"] == dtype,
             "each moment has its own parameter dtype")
        if "max_exp_avg_sq" in state:
            need(B.snapshot(state["max_exp_avg_sq"])["dtype"] == dtype,
                 "AMSGrad maximum has the same parameter dtype")
        if step is not None:
            need(B.snapshot(state["step"])["dtype"] == step,
                 "scalar step follows its independent dtype policy")
    def failure(call, label, kind):
        try:
            call()
        except Exception as error:
            errors.append(dict(label=label, type=type(error).__name__, text=str(error),
                args=repr(error.args), complete_traceback=traceback.format_exc(),
                notes=list(getattr(error, "__notes__", ()))))
            need(isinstance(error, kind), label + " preserves exception class")
            return error
        raise ValueError("expected finite failure: " + label)

    m = B.nn.Module()
    m.p = parameter()
    if name in ("typed-f64-adamw-step", "typed-f64-amsgrad"):
        opt = optimizer(m.parameters(), amsgrad=name == "typed-f64-amsgrad")
        before = snap("before", m.p)
        backward(m.p); snap("gradient", m.p.grad); opt.step()
        after = snap("after", m.p); same(before, after)
        state_types(opt, m.p, "float64", "float32")
        facts["parameter_version_delta"] = after["version"] - before["version"]
        saved("optimizer_state", opt)
        if name == "typed-f64-amsgrad":
            opt.zero_grad()
            held = dict(opt.state[m.p])
            maximum = snap("maximum_before_disabled", held["max_exp_avg_sq"])
            opt.param_groups[0]["amsgrad"] = False
            backward(m.p); opt.step()
            need(all(opt.state[m.p][key] is value for key,value in held.items()),
                 "disabling typed AMSGrad preserves every live state Tensor")
            need(B.snapshot(held["max_exp_avg_sq"])["logical_hex"] == maximum["logical_hex"],
                 "disabled AMSGrad leaves the existing maximum bytes unchanged")
            opt.zero_grad()
            opt.param_groups[0]["amsgrad"] = True
            backward(m.p); opt.step()
            need(all(opt.state[m.p][key] is value for key,value in held.items()),
                 "reenabling typed AMSGrad reuses the same step and moment Tensors")
            snap("parameter_after_reenabled",m.p)
            saved("optimizer_state_reenabled",opt)
    elif name in ("typed-mixed-same-group", "typed-mixed-ordered-groups"):
        m.q = parameter("float32", (2., 4.))
        params = [m.p, m.q] if name == "typed-mixed-same-group" else [
            {"params": [m.p]}, {"params": [m.q], "lr": 0.0625}]
        opt = optimizer(params)
        before = [snap("p_before", m.p), snap("q_before", m.q)]
        backward(m.p); backward(m.q); opt.step()
        for p, dtype, key, old in zip((m.p,m.q),("float64","float32"),("p_after","q_after"),before):
            same(old, snap(key,p)); state_types(opt,p,dtype,"float32")
        saved("optimizer_state", opt)
    elif name == "typed-f64-scheduler-retains-state":
        opt = optimizer([m.p])
        backward(m.p); opt.step(); opt.zero_grad()
        held = dict(opt.state[m.p])
        opt.param_groups[0]["lr"] = 0.0625
        opt.param_groups[0]["betas"] = (0.25,0.5)
        start = B.frame_position()
        view = opt.state[m.p]
        checkpoint = opt.state_dict()
        end = B.frame_position()
        need(all(view[k] is v and checkpoint["state"][0][k] is v for k,v in held.items()),
             "typed pure state reads retain live aliases")
        if B.kind == "native":
            native_only["state_read_interval"] = dict(first=start+1,last=end,
                owner_root=str(B.runtimes[0][1]),forbidden_opcodes=[71,72,73,79,60201,60202])
        backward(m.p); opt.step()
        need(all(opt.state[m.p][k] is v for k,v in held.items()),
             "typed scheduler update preserves moments and scalar step")
        snap("parameter_after",m.p); saved("optimizer_state",opt)
    elif name == "typed-f64-state-alias-write-through":
        opt = optimizer([m.p])
        backward(m.p); opt.step(); opt.zero_grad()
        entry = opt.state[m.p]; checkpoint = opt.state_dict()
        replacement = B.tensor([0.25,-0.5],(2,),"float64")
        entry["exp_avg"] = replacement
        entry["user_metadata"] = {"label":"typed-retained","epoch":7}
        need(entry["exp_avg"] is replacement and checkpoint["state"][0]["exp_avg"] is replacement,
             "typed state write updates preexisting mapping aliases")
        backward(m.p); opt.step()
        need(opt.state[m.p]["exp_avg"] is replacement
             and entry["user_metadata"] == {"label":"typed-retained","epoch":7},
             "native state replacement and unknown metadata survive the next update")
        snap("parameter_after",m.p); saved("optimizer_state",opt)
    elif name in ("typed-load-f32-moments-to-f64","typed-load-f64-moments-to-f32"):
        target = "float64" if name == "typed-load-f32-moments-to-f64" else "float32"
        source = "float32" if target == "float64" else "float64"
        if target == "float32":
            m.p = parameter(target)
        opt = optimizer([m.p])
        incoming = B.foreign_tensor([0.25,-0.5],(2,),source)
        original = snap("foreign_before",incoming)
        checkpoint = opt.state_dict()
        checkpoint["state"] = {0:dict(
            step=B.tensor(3.,(),"float64"),
            exp_avg=incoming,
            exp_avg_sq=B.tensor([0.5,0.25],(2,),source),
            metadata={"nested":B.tensor([0.125,0.25],(2,),source),"name":"keep"}),
            "global_metadata":{"epoch":4}}
        opt.load_state_dict(checkpoint)
        state_types(opt,m.p,target,"float64")
        need(opt.state[m.p]["exp_avg"] is not incoming,
             "foreign moment is imported into the destination Owner")
        need(B.snapshot(opt.state[m.p]["metadata"]["nested"])["dtype"] == target,
             "nested tensor metadata follows the pinned parameter-directed cast policy")
        snap("loaded_moment",opt.state[m.p]["exp_avg"])
        backward(m.p); opt.step()
        after = snap("foreign_after",incoming)
        need(original["logical_hex"] == after["logical_hex"] and original["version"] == after["version"],
             "native import leaves the foreign Tensor and Version unchanged")
        snap("parameter_after",m.p); saved("optimizer_state",opt)
    elif name in ("typed-f64-parameter-f32-step","typed-f32-parameter-f64-step"):
        dtype = "float64" if name == "typed-f64-parameter-f32-step" else "float32"
        step_dtype = "float32" if dtype == "float64" else "float64"
        if dtype == "float32":
            m.p = parameter(dtype)
        opt = optimizer([m.p])
        step = B.tensor(3.,(),step_dtype)
        opt.state[m.p] = dict(step=step,exp_avg=B.tensor([0.25,-0.5],(2,),dtype),
                             exp_avg_sq=B.tensor([0.5,0.25],(2,),dtype))
        backward(m.p); opt.step()
        state_types(opt,m.p,dtype,step_dtype)
        need(opt.state[m.p]["step"] is step,"native update preserves the separately typed step Tensor")
        snap("parameter_after",m.p); saved("optimizer_state",opt)
    elif name == "typed-default-f64-numeric-step":
        prior = B.scalar_default()
        primary = None
        try:
            B.scalar_default("float32")
            m.p = parameter("float32")
            lazy = optimizer([m.p])
            B.scalar_default("float64")
            backward(m.p); lazy.step()
            state_types(lazy,m.p,"float32","float64")
            snap("parameter_after_lazy_step",m.p)
            saved("lazy_optimizer_state",lazy)
            lazy.zero_grad()
            opt = optimizer([m.p])
            checkpoint = opt.state_dict()
            checkpoint["state"] = {0:dict(step=3.0,
                exp_avg=B.tensor([0.25,-0.5],(2,),"float32"),
                exp_avg_sq=B.tensor([0.5,0.25],(2,),"float32"))}
            opt.load_state_dict(checkpoint)
            state_types(opt,m.p,"float32","float64")
            backward(m.p); opt.step()
            snap("parameter_after",m.p); saved("optimizer_state",opt)
        except BaseException as error:
            primary = error
            raise
        finally:
            try:
                B.scalar_default(prior)
            except BaseException as secondary:
                if primary is not None:
                    primary.add_note("scalar default restoration also failed: "+repr(secondary))
                else:
                    raise
    elif name == "typed-f64-zero-grad-held":
        opt = optimizer([m.p])
        backward(m.p)
        held = m.p.grad
        before = snap("gradient_before",held)
        opt.zero_grad(set_to_none=False)
        after = snap("gradient_after",m.p.grad)
        need(m.p.grad is held and B.same_storage(m.p.grad,held),
             "typed zero_grad False retains canonical gradient and Storage")
        facts["gradient_version_delta"] = after["version"] - before["version"]
        opt.zero_grad(set_to_none=True)
        need(m.p.grad is None,"typed zero_grad True clears only the binding")
        snap("held_after_clear",held)
    elif name == "typed-mixed-ordered-failure":
        m.q = parameter("float32",(2.,4.))
        opt = optimizer([{"params":[m.p]},{"params":[m.q]}])
        backward(m.p); backward(m.q)
        before_p,before_q = snap("p_before",m.p),snap("q_before",m.q)
        del opt.param_groups[1]["lr"]
        failure(opt.step,"later typed group missing lr",KeyError)
        after_p,after_q = snap("p_after",m.p),snap("q_after",m.q)
        need(before_p["logical_hex"] != after_p["logical_hex"]
             and before_q["logical_hex"] == after_q["logical_hex"]
             and after_q["version"] == before_q["version"],
             "earlier typed group remains acknowledged while later group fails")
        facts["p_version_delta"] = after_p["version"] - before_p["version"]
        facts["q_version_delta"] = after_q["version"] - before_q["version"]
        saved("optimizer_state",opt)
    elif name == "typed-f64-duplicate-warning":
        with warnings.catch_warnings(record=True) as observed:
            warnings.simplefilter("always")
            opt = optimizer([m.p,m.p])
        facts["warnings"] = [dict(category=r.category.__name__,text=str(r.message)) for r in observed]
        need(len(observed)==1 and issubclass(observed[0].category,UserWarning),
             "same typed Parameter occurrence warns and remains executable")
        before = snap("before",m.p)
        backward(m.p); opt.step()
        after = snap("after",m.p); same(before,after)
        facts["parameter_version_delta"] = after["version"] - before["version"]
        checkpoint = saved("optimizer_state",opt)
        need(checkpoint["param_groups"][0]["params"]==[1,1],
             "duplicate typed occurrence serialization retains the original last id")
    elif name == "typed-mixed-module-state-roundtrip":
        m.q = parameter("float32",(2.,4.)); m.tied = m.p
        need(list(m.parameters())==[m.p,m.q],"mixed Module deduplicates tied Parameter identity")
        opt = optimizer(m.parameters())
        backward(m.p); backward(m.q); opt.step(); opt.zero_grad()
        weights,checkpoint = m.state_dict(),opt.state_dict()
        original_p,original_q = m.p,m.q
        before_p,before_q = snap("p_before",m.p),snap("q_before",m.q)
        m.load_state_dict(weights); opt.load_state_dict(checkpoint)
        after_p,after_q = snap("p_after_load",m.p),snap("q_after_load",m.q)
        need(m.p is original_p and m.q is original_q and m.tied is m.p,
             "mixed Module load and optimizer state share the same original Parameters")
        facts["p_load_version_delta"] = after_p["version"] - before_p["version"]
        facts["q_load_version_delta"] = after_q["version"] - before_q["version"]
        backward(m.p); backward(m.q); opt.step()
        state_types(opt,m.p,"float64","float32"); state_types(opt,m.q,"float32","float32")
        snap("p_after",m.p); snap("q_after",m.q); saved("optimizer_state",opt)
    else:
        raise AssertionError(name)
    return dict(schema="heptatorch.optimizer3924.typed-state.actual-shared-scenario.v1",
        status="PASS_FINITE_ACTUAL_MODULE_OPTIMIZER_SCENARIO",id=name,backend=B.kind,
        facts=facts,assertions=assertions,errors=errors,native_only=native_only,
        full_Optimizer_qualified=False)
