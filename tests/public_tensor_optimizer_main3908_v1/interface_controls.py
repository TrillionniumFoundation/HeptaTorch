"""Real public Python bodies against explicit NON_NATIVE protocol models.

No compiler, Tensor image, Torch, subprocess, network or production Owner is
opened. These controls test orchestration/encoding/state semantics only.
"""
import struct
import sys
import threading
import types
import warnings


class ModelTensor:
    def __init__(self, runtime, shape=(), *, gradient=False, code=0):
        self._runtime = runtime
        self._handle = runtime._next_tensor
        runtime._next_tensor += 1
        self._closed = False
        self._incarnation = self._handle + 1000
        self._shape, self._code = tuple(shape), code
        self._requires_grad = int(gradient)
        self._is_leaf, self._version, self._gradient = True, 0, None
        runtime.tensors[self._handle] = self

    def close(self):
        self._closed = True


class ModelNativeError(RuntimeError):
    pass


class ModelRuntime:
    def __init__(self):
        self._lock = threading.RLock()
        self._closed = self._broken = False
        self._next_tensor, self._next_optimizer = 1, 1
        self.tensors, self.optimizers, self.events, self._errors = {}, {}, [], []
        self.fail_step = None
        self._spec = {}
        self.default_dtype = 0

    def _check_open(self):
        if self._closed or self._broken:
            raise RuntimeError("model Runtime unavailable")

    def _require_tensor(self, value):
        if not isinstance(value, ModelTensor) or value._runtime is not self or value._closed:
            raise ValueError("model Tensor capability")

    def _metadata_locked(self, value):
        self._require_tensor(value)
        return dict(dtype_code=value._code, dtype_width={0:4,4:8}[value._code],
            shape=value._shape, requires_grad=value._requires_grad,
            incarnation=value._incarnation, is_leaf=value._is_leaf,
            version=value._version)

    def _grad(self, value):
        self._require_tensor(value)
        return value._gradient

    def _from_bytes_locked(self, raw, shape, code, requires_grad):
        self.events.append(dict(op="NATIVE_LITERAL_MODEL", raw=raw.hex(), code=code))
        return ModelTensor(self, shape, gradient=requires_grad, code=code)

    def _save_failure(self, status, primary):
        self.events.append(dict(op="FAILURE_MODEL", status=status, primary_type=type(primary).__name__))


class ModelBackend:
    def __init__(self, runtime):
        self.runtime = runtime

    def begin_locked(self):
        self.runtime._check_open()

    def check_locked(self):
        self.runtime._check_open()

    def parameter_locked(self, value):
        fact = self.tensor_locked(value)
        if not fact["is_leaf"]:
            raise ValueError("model leaf parameter")
        return fact

    def tensor_locked(self, value):
        fact = self.runtime._metadata_locked(value)
        if fact["dtype_code"] != 0:
            raise TypeError("model F32 parameter")
        return fact

    def default_f32_locked(self):
        if self.runtime.default_dtype != 0:
            raise NotImplementedError("model default F32 required")

    def protocol_failure(self, message):
        raise AssertionError(message)

    def published_state_locked(self, record, incarnation, expected_shape):
        value = self.runtime.tensors[record["value"]]
        if value._incarnation != incarnation or value._shape != expected_shape:
            raise AssertionError("model complete state publication")
        return value

    @staticmethod
    def _qwords(raw):
        if len(raw) % 8:
            raise AssertionError("model qword extent")
        return struct.unpack("<" + "Q" * (len(raw)//8), raw)

    @staticmethod
    def _payload(words):
        return struct.pack("<" + "Q" * len(words), *words)

    def configure_locked(self, handle, algorithm, configurations):
        obj = self.runtime.optimizers[handle]
        if len(configurations) != 1:
            raise AssertionError("model one group")
        obj["config"] = tuple(configurations[0])
        self.runtime.events.append(dict(op=60201, handle=handle, model=True))
        return [dict(opcode=60201, value=1, payload=b"")]

    def optimizer_locked(self, commands, *, versioned=False):
        result = []
        for command in commands:
            opcode = command[0]
            event = dict(op=opcode, model=True, versioned=versioned)
            self.runtime.events.append(event)
            payload, value = b"", 1
            if opcode == 71:
                algorithm = command[1]
                words = self._qwords(command[3].data)
                width = 6 if algorithm == 0 else 8
                if words[0] != 1:
                    raise AssertionError("model complete one-group construction")
                count = words[1]
                config = tuple(words[3:3+width])
                handles = words[3+width:]
                if count != len(handles):
                    raise AssertionError("model complete occurrence count")
                parameters = [self.runtime.tensors[handle] for handle in handles]
                unique = list(dict.fromkeys(parameters))
                value = (1 << 32) | (8 << 24) | self.runtime._next_optimizer
                self.runtime._next_optimizer += 1
                self.runtime.optimizers[value] = dict(algorithm=algorithm, config=config,
                    parameters=parameters, unique=unique, states={})
                payload = self._payload((1, count, len(unique), count-len(unique)))
            else:
                obj = self.runtime.optimizers[command[1]]
                event["handle"] = command[1]
                parameters = obj["parameters"]
                algorithm = obj["algorithm"]
                if opcode == 74:
                    words = [0, len(parameters), *obj["config"]]
                    for parameter in parameters:
                        words.extend((parameter._incarnation, parameter._handle))
                    payload, value = self._payload(words), len(parameters)
                elif opcode == 76:
                    parameter = parameters[command[3]]
                    mask, handles = obj["states"].get(parameter, (0, (0,0,0,0)))
                    words = [parameter._incarnation, mask]
                    slots = 1 if algorithm == 0 else (4 if mask == 30 else 3)
                    for handle in handles[:slots]:
                        value_tensor = self.runtime.tensors.get(handle)
                        words.extend((0,0) if value_tensor is None else
                                     (value_tensor._incarnation, value_tensor._handle))
                    payload, value = self._payload(words), int(mask != 0)
                elif opcode == 77:
                    parameter = parameters[command[3]]
                    mask, handles = obj["states"][parameter]
                    value = handles[0 if algorithm == 0 else command[4]-1]
                elif opcode == 60201:
                    if command[3] != 1:
                        raise AssertionError("model exact group count")
                    words = self._qwords(command[4].data)
                    if words[0] != 0:
                        raise AssertionError("model original group ordinal")
                    wanted = tuple(words[1:])
                    if algorithm == 2 and bool(wanted[5]) != bool(obj["config"][5]):
                        if any(mask for mask, handles in obj["states"].values()):
                            raise AssertionError("model structural change needs every key clear")
                    obj["config"] = wanted
                elif opcode == 60202:
                    parameter = parameters[command[4]]
                    mask, handles = command[5], self._qwords(command[6].data)
                    if len(handles) != 4 or command[2] != algorithm or command[3] != 0:
                        raise AssertionError("model exact60202 shape")
                    obj["states"][parameter] = (mask, handles)
                    event.update(mask=mask, slots=list(handles), occurrence=command[4])
                elif opcode == 72:
                    if self.runtime.fail_step == command[1]:
                        raise ModelNativeError("model group step refused")
                    for parameter in parameters:
                        if parameter._gradient is None:
                            continue
                        parameter._version += 1
                        mask, handles = obj["states"].get(parameter, (0,(0,0,0,0)))
                        if not mask:
                            if algorithm == 0 and obj["config"][1] != 0:
                                fields = [ModelTensor(self.runtime, parameter._shape)]
                                mask = 1
                            elif algorithm == 2:
                                fields = [ModelTensor(self.runtime, ()),
                                          ModelTensor(self.runtime, parameter._shape),
                                          ModelTensor(self.runtime, parameter._shape)]
                                if obj["config"][5]:
                                    fields.append(ModelTensor(self.runtime, parameter._shape))
                                mask = 30 if obj["config"][5] else 14
                            else:
                                fields = []
                            handles = tuple([field._handle for field in fields] + [0]*(4-len(fields)))
                            obj["states"][parameter] = mask, handles
                elif opcode == 73:
                    for parameter in parameters:
                        if command[2]:
                            parameter._gradient = None
                elif opcode == 78:
                    del self.runtime.optimizers[command[1]]
                else:
                    raise AssertionError("unexpected NON_NATIVE model opcode " + str(opcode))
            result.append(dict(opcode=opcode, value=value, payload=payload))
        return result


def _package(sources, name):
    parent = types.ModuleType(name)
    parent.__path__ = []
    sys.modules[name] = parent
    bridge = types.ModuleType(name + ".runtime")
    bridge.Backend = ModelBackend
    bridge._queue_optimizer_release = lambda reference, handle: None
    sys.modules[bridge.__name__] = bridge
    for module_name in ("protocol","options","state","stateio","loading","owned","sgd","adamw"):
        filename = module_name + ".py"
        if filename not in sources:
            continue
        module = types.ModuleType(name + "." + module_name)
        module.__package__ = name
        module.__file__ = "<NON_NATIVE_SOURCE:" + filename + ">"
        sys.modules[module.__name__] = module
        exec(compile(sources[filename], module.__file__, "exec", dont_inherit=True, optimize=0),
             module.__dict__)
        setattr(parent, module_name, module)
    return parent

def run(sources, before_sources):
    saved = {name: sys.modules.get(name) for name in ("heptatorch", "heptatorch.tensors")}
    package = types.ModuleType("heptatorch")
    package.__path__ = []
    tensor_module = types.ModuleType("heptatorch.tensors")
    tensor_module.Tensor = ModelTensor
    package.tensors = tensor_module
    sys.modules["heptatorch"], sys.modules["heptatorch.tensors"] = package, tensor_module
    results, held = [], []
    def check(label, ok):
        if not ok:
            raise AssertionError(label)
        results.append(dict(label=label, classification="NON_NATIVE_PYTHON_INTERFACE_CONTROL", passed=True))
    def mutated(runtime):
        return [row for row in runtime.events if row["op"] in (71,72,73,78,60201,60202)]
    try:
        new = _package(sources, "_optimizer3924_controls")
        old = _package(before_sources, "_optimizer3923_archived_controls")
        for name, raw in sources.items():
            compile(raw, "<complete-source:" + name + ">", "exec", dont_inherit=True, optimize=0)
        runtime = ModelRuntime()
        p = ModelTensor(runtime, (2,), gradient=True)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            opt = new.sgd.SGD([p,p], lr=0.25, momentum=0.5)
            held.append(opt)
        check("same-group duplicates emit one exact pinned warning", len(caught)==1
              and str(caught[0].message)==new.options.DUPLICATE_WARNING)
        check("duplicate occurrence order/native distinct-key count retained",
              len(opt.param_groups[0]["params"])==2 and len(opt._unique_groups[0])==1)
        try:
            new.sgd.SGD([{"params":[p]},{"params":[p]}])
        except ValueError:
            check("cross-group duplicate rejected", True)
        else:
            check("cross-group duplicate rejected", False)
        try:
            old.sgd.SGD([p,p])
        except ValueError:
            check("archived duplicate refusal reproduced", True)
        else:
            check("archived duplicate refusal reproduced", False)
        rt_old = ModelRuntime()
        old_p = ModelTensor(rt_old)
        old_opt = old.sgd.SGD([old_p])
        held.append(old_opt)
        old_opt.state[old_p]["lost"] = "original defect"
        check("archived writable-state loss reproduced", "lost" not in old_opt.state[old_p])
        old_opt.param_groups[0]["lr"] = 0.5
        count = sum(row["op"] == 60201 for row in rt_old.events)
        old_opt.state_dict()
        check("archived state-read configuration write reproduced",
              sum(row["op"] == 60201 for row in rt_old.events) == count + 1)
        entry = opt.state[p]
        entry["tag"] = {"kept": [1,2]}
        entry.update(extra="metadata")
        check("persistent nested state writes are retained", opt.state[p] is entry
              and entry["extra"]=="metadata" and entry["tag"]=={"kept":[1,2]})
        buffer = ModelTensor(runtime, (2,))
        entry["momentum_buffer"] = buffer
        check("state write uses exact60202 and retains its native Tensor",
              opt._native_states[p] == (1,(buffer._handle,0,0,0)))
        prior = list(mutated(runtime))
        opt.param_groups[0]["lr"] = 0.125
        packed = opt.state_dict()
        check("state_dict does not synchronize configuration",
              mutated(runtime)==prior and packed["param_groups"][0]["lr"]==0.125)
        check("duplicate state_dict IDs follow pinned last-occurrence rule",
              packed["param_groups"][0]["params"] == [1,1] and list(packed["state"]) == [1])
        packed["state"][1]["through_snapshot"] = 7
        check("returned state remains a writable live view", opt.state[p]["through_snapshot"] == 7)
        before_zero = sum(row["op"]==60201 for row in runtime.events)
        opt.zero_grad()
        check("zero_grad preserves pending scheduler configuration",
              sum(row["op"]==60201 for row in runtime.events)==before_zero)
        p._requires_grad = 0
        p._gradient = ModelTensor(runtime, (2,))
        opt.step()
        check("defined gradient participates with requires_grad false",
              p._version==2 and opt._last_step["completed_groups"]==[0])
        check("scheduler update did not replace imported momentum",
              opt.state[p]["momentum_buffer"] is buffer)
        check("unknown metadata survived native step", opt.state[p]["through_snapshot"]==7)
        snapshot = opt.state_dict()
        replacement = ModelTensor(runtime, (2,))
        opt.state[p]["momentum_buffer"] = replacement
        opt.load_state_dict(snapshot)
        check("load_state_dict keeps live-state semantics and group IDs",
              opt.state[p]["momentum_buffer"] is replacement
              and opt.state_dict()["param_groups"][0]["params"]==[1,1])
        external = {"momentum_buffer": buffer, "unknown": ["x"]}
        opt.state[p] = external
        opt.state[p]["unknown2"] = "kept"
        check("plain dictionary assignment retains its backing alias", external["unknown2"]=="kept")
        try:
            opt.state[p].pop("absent")
        except KeyError:
            check("state pop preserves missing-key semantics", True)
        else:
            check("state pop preserves missing-key semantics", False)

        rt = ModelRuntime()
        a,b = ModelTensor(rt,(2,),gradient=True),ModelTensor(rt,(2,),gradient=True)
        a._gradient,b._gradient = ModelTensor(rt,(2,)),ModelTensor(rt,(2,))
        adam = new.adamw.AdamW([{"params":[a]},{"params":[b]}], lr=0.01)
        held.append(adam)
        adam.step()
        original_step = adam.state[a]["step"]
        maximum = ModelTensor(rt,(2,))
        adam.param_groups[0]["amsgrad"] = True
        adam.state[a]["max_exp_avg_sq"] = maximum
        events_at = len(rt.events)
        adam.step()
        selected = [row["op"] for row in rt.events[events_at:] if row["op"] in (60201,60202,72)]
        check("AMSGrad clear/config/rebind ordering is explicit", selected[:4]==[60202,60201,60202,72])
        check("AMSGrad preserves step/moments and adds exact maximum state",
              adam.state[a]["step"] is original_step
              and adam.state[a]["max_exp_avg_sq"] is maximum)
        adam.state[b] = {"step":ModelTensor(rt,()),"exp_avg":ModelTensor(rt,(2,))}
        before_version = a._version
        try:
            adam.step()
        except KeyError as error:
            check("later-group missing state reports exact field", error.args==("exp_avg_sq",))
            check("earlier group remains acknowledged on later-group failure",
                  a._version==before_version+1 and adam._last_step["completed_groups"]==[0])
        else:
            check("later-group missing state rejects", False)
        check("incomplete user dictionary remains visible", set(adam.state[b])=={"step","exp_avg"})
        valid = {"step":ModelTensor(rt,()), "exp_avg":ModelTensor(rt,(2,)),
                 "exp_avg_sq":ModelTensor(rt,(2,)), "metadata":{"key":3}}
        adam.state[b] = valid
        sd = adam.state_dict()
        serialized = {"state":{key:dict(value) for key,value in sd["state"].items()},
                      "param_groups":[dict(group) for group in sd["param_groups"]]}
        serialized["state"][1]["step"] = 3.0
        adam.load_state_dict(serialized)
        check("numeric imported step is a native literal Tensor",
              isinstance(adam.state[b]["step"],ModelTensor)
              and any(row["op"]=="NATIVE_LITERAL_MODEL" for row in rt.events))
        check("unrecognized state metadata is retained", adam.state[b]["metadata"]=={"key":3})
        bad = {"state":{0:{"exp_avg":ModelTensor(rt,(2,))}},
               "param_groups":[dict(group) for group in adam.state_dict()["param_groups"]]}
        bad["param_groups"][0]["lr"] = 0.75
        try:
            adam.load_state_dict(bad)
        except KeyError as error:
            check("loaded __setstate__ missing-step progression is retained",
                  error.args==("step",) and adam.param_groups[0]["lr"]==0.75
                  and "exp_avg" in adam.state[a])
        else:
            check("loaded missing-step rejection", False)
        return dict(schema="heptatorch.optimizer3924.python-interface-controls.v1",
                    status="PASS_NON_NATIVE_INTERFACE_CONTROLS", complete_results=results,
                    cases=len(results), actual_Python=True, actual_native=False,
                    actual_Torch=False, actual_math_qualification=False,
                    full_HIA_compatibility_qualified=False)
    finally:
        for name,value in saved.items():
            if value is None:
                sys.modules.pop(name,None)
            else:
                sys.modules[name] = value
