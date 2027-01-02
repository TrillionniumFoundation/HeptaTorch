"""Optimizer objects whose parameter updates execute in the HIA process.

Plain SGD retains its original F32 and F64 commands. Stateful SGD uses the
version-4 native command for F32/F64 and version 5 for Half/BFloat16,
including momentum, dampening, Nesterov, weight decay and maximization. Native semantic errors preserve completed updates in parameter
order; new momentum buffers are installed after their whole group succeeds.
Malformed native frames roll back. Tensor arithmetic never runs in Python.
"""
from collections.abc import Mapping
import math
import numbers
import struct

from .._native import NativeError, Payload, ProtocolError, Response
from .._tensor import Tensor, float16, bfloat16, float32, float64


__all__ = ["SGD"]


_OPTIONS = frozenset({
    "lr", "momentum", "dampening", "weight_decay", "nesterov", "maximize",
    "foreach", "differentiable", "fused",
})


def _real(value, name):
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise TypeError(name + " must be a real number")
    result = float(value)
    if result < 0 and name != "dampening":
        label = {"lr": "learning rate", "momentum": "momentum value",
                 "weight_decay": "weight_decay value"}[name]
        raise ValueError("Invalid " + label + ": " + str(value))
    return value if type(value) in (int, float) else result


def _learning_rate(value, *, allow_signed=False):
    if not isinstance(value, numbers.Real):
        raise TypeError("lr must be a real number")
    if value < 0 and not allow_signed:
        raise ValueError("Invalid learning rate: " + str(value))
    # Preserve built-in Python scalar type in groups/checkpoints. Conversion
    # to native binary64 belongs only to the wire payload.
    return value if type(value) in (int, float, bool) else float(value)


def _rate_bits(value):
    rate = _learning_rate(value, allow_signed=True)
    try:
        return struct.unpack("<I", struct.pack("<f", rate))[0]
    except OverflowError as error:
        raise ValueError("lr must fit a finite binary32 value") from error


def _rate64_bits(value):
    return struct.unpack("<Q", struct.pack("<d", _learning_rate(value, allow_signed=True)))[0]


def _options(values, *, allow_signed_lr=False):
    result = dict(values)
    result["lr"] = _learning_rate(result["lr"], allow_signed=allow_signed_lr)
    for name in ("momentum", "dampening", "weight_decay"):
        result[name] = _real(result[name], name)
    for name in ("nesterov", "maximize", "differentiable"):
        if type(result[name]) is not bool:
            raise TypeError(name + " must be bool")
    for name in ("foreach", "fused"):
        if result[name] is not None and type(result[name]) is not bool:
            raise TypeError(name + " must be bool or None")
    if result["nesterov"] and (result["momentum"] <= 0 or result["dampening"] != 0):
        raise ValueError("Nesterov momentum requires a momentum and zero dampening")
    if any(result[name] for name in ("differentiable", "foreach", "fused")):
        raise NotImplementedError("the requested SGD execution option is not exposed by this native optimizer object")
    return result


def _parameter_list(values):
    if isinstance(values, Tensor):
        return [values]
    if isinstance(values, (str, bytes, Mapping, set, frozenset)):
        raise TypeError("optimizer parameters must have a deterministic Tensor order")
    try:
        return list(values)
    except TypeError as error:
        raise TypeError("params must be an iterable of Tensors") from error


class SGD:
    """Native SGD for rank-0..64 Half/BFloat16/F32/F64 leaves in one session.

    Parameters and momentum state use CPU tensors in the same session.
    Groups may override scalar options and mix the four floating dtypes.
    Repeated parameters within one group retain their occurrence order and
    share one state entry and checkpoint identifier.
    Absent gradients are skipped. Stateful updates execute in parameter order;
    native overlap or alpha-conversion errors retain earlier updates and follow
    Torch's group-level buffer installation. Plain SGD preserves its original
    wire protocol. Tensor arithmetic executes in native code.

    State dictionaries contain parameter-order identifiers, configuration
    and native momentum tensors. State tensors follow the session's explicit
    lifetime and require matching dtype, device and complete parameter shape.
    Model parameter values are saved separately from optimizer state.
    """

    def __init__(self, params, lr=1e-3, momentum=0, dampening=0,
                 weight_decay=0, nesterov=False, *, maximize=False,
                 foreach=None, differentiable=False, fused=None):
        self.defaults = _options(dict(
            lr=lr, momentum=momentum, dampening=dampening,
            weight_decay=weight_decay, nesterov=nesterov, maximize=maximize,
            foreach=foreach, differentiable=differentiable, fused=fused,
        ))
        if isinstance(params, Tensor):
            raise TypeError("pass an iterable of parameters, not a single Tensor")
        values = _parameter_list(params)
        if not values:
            raise ValueError("optimizer received an empty parameter list")
        if isinstance(values[0], Mapping):
            groups = values
        else:
            groups = [{"params": values}]
        normalized, session = self._prepare(groups, expected_session=None, warn_from=0)
        for index, group in enumerate(normalized):
            self._check_group_names(normalized[:index], group)
        if session is None:
            raise ValueError("optimizer requires at least one native parameter")
        self._session = session
        with session._gate:
            self._validate_parameters(normalized)
        self.param_groups = normalized
        self.state = {}

    def _prepare(self, groups, *, expected_session, warn_from=None):
        if not isinstance(groups, (list, tuple)):
            raise TypeError("param_groups must be an ordered list of dictionaries")
        defaults = _options(self.defaults, allow_signed_lr=True)
        prepared = []
        for group in groups:
            if not isinstance(group, Mapping):
                raise TypeError("each parameter group must be a dictionary")
            unknown = set(group) - _OPTIONS - {"params", "param_names", "initial_lr"}
            if unknown:
                raise TypeError("unsupported parameter-group option: " + ", ".join(sorted(map(str, unknown))))
            if "params" not in group:
                raise ValueError("each parameter group needs params")
            options = dict(defaults)
            options.update({name: value for name, value in group.items() if name in _OPTIONS})
            normalized = _options(options, allow_signed_lr=True)
            parameters, names = [], []
            for value in _parameter_list(group["params"]):
                if isinstance(value, tuple):
                    names.append(value[0])
                    parameters.append(value[1])
                else:
                    parameters.append(value)
            if names:
                if len(names) != len(parameters):
                    raise ValueError("all optimizer params should be with/without names")
                normalized["param_names"] = names
            elif "param_names" in group:
                normalized["param_names"] = group["param_names"]
            normalized["params"] = parameters
            if "initial_lr" in group:
                normalized["initial_lr"] = group["initial_lr"]
                ordered = {key: normalized[key] for key in group if key in normalized}
                ordered.update(normalized)
                normalized = ordered
            prepared.append(normalized)
        session = expected_session
        seen = set()
        for group_index, group in enumerate(prepared):
            group_seen = set()
            for parameter in group["params"]:
                if not isinstance(parameter, Tensor):
                    raise TypeError("optimizer parameters must be native Tensors")
                if session is None:
                    session = parameter._session
                if parameter._session is not session:
                    raise ValueError("all optimizer parameters must belong to one TensorSession")
                identity = parameter._handle
                group_seen.add(identity)
                session._handle(parameter)
            if (warn_from is not None and group_index >= warn_from
                    and len(group["params"]) != len(group_seen)):
                warnings.warn(
                    "optimizer contains a parameter group with duplicate parameters; "
                    "in future, this will cause an error; "
                    "see github.com/pytorch/pytorch/issues/40967 for more information",
                    UserWarning, stacklevel=3)
            if not seen.isdisjoint(group_seen):
                raise ValueError("some parameters appear in more than one parameter group")
            seen.update(group_seen)
        return prepared, session

    @staticmethod
    def _check_group_names(previous, added):
        named = "param_names" in added
        if any(("param_names" in group) != named for group in previous):
            raise ValueError("all optimizer param groups should be with/without names")

    @staticmethod
    def _validate_parameters(groups):
        for group in groups:
            for parameter in group["params"]:
                metadata = parameter.metadata()
                if metadata.dtype not in (float16, bfloat16, float32, float64):
                    raise TypeError("SGD requires native Half, BFloat16, F32 or F64 parameters")
                if not metadata.is_leaf:
                    raise ValueError("SGD parameters must be native leaf Tensors")
                if len(metadata.shape) > 64:
                    raise NotImplementedError("this native SGD command exposes rank-0..64 parameters")

    def _snapshot(self):
        # Public parameter groups support ordinary scheduler-style lr edits.
        # Revalidate them before any mutation so invalid edits cannot cause a
        # partial optimizer step.
        if not isinstance(self.state, Mapping):
            raise TypeError("SGD state must be a mapping")
        for group in self.param_groups:
            if isinstance(group, Mapping) and not isinstance(group.get("params"), (list, tuple)):
                raise TypeError("live parameter-group params must be a list or tuple")
        groups, _ = self._prepare(self.param_groups, expected_session=self._session)
        self._validate_parameters(groups)
        self._validate_state(groups, self.state)
        return groups

    def add_param_group(self, param_group):
        """Append a checked group, leaving the optimizer unchanged on error."""
        with self._session._gate:
            current = self._snapshot()
            groups, _ = self._prepare(current + [param_group], expected_session=self._session,
                                      warn_from=len(current))
            self._check_group_names(current, groups[-1])
            self._validate_parameters(groups[-1:])
            self.param_groups.append(groups[-1])

    def _mutate(self, commands):
        if not commands:
            return
        rows = self._session.native.request(commands)
        if any(row.value != 1 or row.payload for row in rows):
            raise ProtocolError("native SGD mutation returned an invalid acknowledgement")

    def _validate_state(self, groups, state):
        parameters = {parameter for group in groups for parameter in group["params"]}
        for parameter, values in state.items():
            if parameter not in parameters:
                raise ValueError("SGD state refers to an unknown parameter")
            if not isinstance(values, Mapping):
                raise TypeError("each SGD parameter state must be a mapping")
            if set(values) - {"momentum_buffer"}:
                raise ValueError("unsupported SGD state field")
            buffer = values.get("momentum_buffer")
            if buffer is None:
                continue
            if not isinstance(buffer, Tensor):
                raise TypeError("momentum_buffer must be a native Tensor")
            self._session._handle(buffer)
            parameter_meta = parameter.metadata()
            buffer_meta = buffer.metadata()
            if buffer_meta.dtype is not parameter_meta.dtype:
                raise TypeError("momentum_buffer dtype must match its parameter")
            if buffer_meta.shape != parameter_meta.shape:
                raise ValueError("momentum_buffer shape must match its parameter")
            if buffer.device != parameter.device:
                raise ValueError("momentum_buffer device must match its parameter")

    def _stateful_step(self, groups):
        if not isinstance(self.state, dict):
            raise TypeError("stateful SGD requires a mutable dict for native state")
        for group in groups:
            active = []
            for parameter in group["params"]:
                handle = self._session._handle(parameter)
                gradient = self._session.native.command(91, handle)
                if gradient.payload:
                    raise ProtocolError("native gradient query returned a payload")
                if not gradient.value:
                    continue
                self._session._release_owned_public_reference(
                    gradient.value, rankn=parameter._rankn)
                values = None
                buffer = None
                if group["momentum"]:
                    values = dict.setdefault(self.state, parameter, {})
                    if not isinstance(values, dict):
                        raise TypeError("stateful SGD requires mutable parameter-state dicts")
                    buffer = values.get("momentum_buffer")
                buffer_handle = 0 if buffer is None else self._session._handle(buffer)
                active.append((parameter, handle, values, buffer, buffer_handle))
            payload = Payload(struct.pack(
                "<4d2Q", group["lr"], group["momentum"], group["dampening"],
                group["weight_decay"], int(group["nesterov"]), int(group["maximize"])), 8)
            pending = []
            committed = 0
            try:
                for parameter, handle, values, buffer, buffer_handle in active:
                    dtype = parameter.dtype
                    command_version = 5 if dtype in (float16, bfloat16) else 4
                    rows = self._session.native.request([
                        (61130, command_version, handle, buffer_handle, payload)])
                    if len(rows) != 1:
                        raise ProtocolError("native SGD returned an incomplete acknowledgement")
                    row = rows[0]
                    if row.opcode != 61130 or len(row.payload) != 16:
                        raise ProtocolError("native SGD semantic reply has an invalid format")
                    version, semantic_error = struct.unpack("<2Q", row.payload)
                    if version != command_version or semantic_error not in (0, 611302, 611303, 611304):
                        raise ProtocolError("native SGD semantic reply has an invalid schema")
                    if semantic_error:
                        if row.value:
                            raise ProtocolError("native SGD error exposed a momentum handle")
                        if semantic_error == 611304:
                            raise RuntimeError(
                                "unsupported operation: more than one element of the written-to tensor refers "
                                "to a single memory location. Please clone() the tensor before performing "
                                "the operation.")
                        if semantic_error == 611302:
                            raise RuntimeError(
                                "unsupported operation: some elements of the input tensor and the written-to "
                                "tensor refer to a single memory location. Please clone() the tensor before "
                                "performing the operation.")
                        scalar_type = ("c10::Half" if dtype is float16 else
                                       "c10::BFloat16" if dtype is bfloat16 else "float")
                        raise RuntimeError(
                            "value cannot be converted to type " + scalar_type + " without overflow")
                    if buffer_handle:
                        if row.value != buffer_handle:
                            raise ProtocolError("native SGD changed an existing momentum handle")
                    elif group["momentum"]:
                        if not 0 < row.value < 1 << 64 or not row.value >> 32 or (row.value >> 24) & 255 != 1:
                            raise ProtocolError("native SGD returned an invalid momentum handle")
                        pending.append((values, self._session._wrap(
                            Response(row.opcode, row.value, b""), rankn=parameter._rankn)))
                    elif row.value:
                        raise ProtocolError("native SGD returned an unexpected momentum handle")
                # Torch installs newly created buffers only after the complete
                # parameter group succeeds. Existing buffer mutations are native.
                for values, buffer in pending:
                    dict.__setitem__(values, "momentum_buffer", buffer)
                    committed += 1
            finally:
                # A failed group's new buffers are temporary. Previous groups
                # and mutations of existing buffers remain committed.
                for _, buffer in pending[committed:]:
                    if not buffer._released:
                        buffer.release()

    def step(self, closure=None):
        """Evaluate an optional closure once and commit one native update frame."""
        if closure is not None and not callable(closure):
            raise TypeError("closure must be callable")
        with self._session._gate:
            loss = None
            if closure is not None:
                with enable_grad():
                    loss = closure()
            groups = self._snapshot()
            if any(group["momentum"] or group["weight_decay"] or group["maximize"] or group["lr"] < 0
                   or any(len(meta.shape) > 4 or meta.dtype in (float16, bfloat16)
                          for parameter in group["params"]
                          for meta in (parameter.metadata(),))
                   or not math.isfinite(group["lr"])
                   or (group["lr"] > 3.4028234663852886e38
                       and any(parameter.dtype is float32 for parameter in group["params"]))
                   for group in groups):
                self._stateful_step(groups)
                return loss
            commands = []
            for group in groups:
                for parameter in group["params"]:
                    handle = self._session._handle(parameter)
                    gradient = self._session.native.command(91, handle)
                    if gradient.payload:
                        raise ProtocolError("native gradient query returned a payload")
                    if gradient.value:
                        # A nonzero gradient query owns one public native reference.
                        self._session._release_owned_public_reference(
                    gradient.value, rankn=parameter._rankn)
                        if parameter.dtype is float64:
                            commands.append((61130, 1, handle, _rate64_bits(group["lr"])))
                        else:
                            commands.append((9, handle, _rate_bits(group["lr"])))
            self._mutate(commands)
            return loss

    def zero_grad(self, set_to_none=True):
        """Clear or zero all existing native gradients in one mutation frame."""
        if type(set_to_none) is not bool:
            raise TypeError("set_to_none must be bool")
        with self._session._gate:
            groups = self._snapshot()
            commands = []
            for group in groups:
                for parameter in group["params"]:
                    handle = self._session._handle(parameter)
                    gradient = self._session.native.command(91, handle)
                    if gradient.payload:
                        raise ProtocolError("native gradient query returned a payload")
                    if gradient.value:
                        # The gradient binding remains live after this temporary reference.
                        self._session._release_owned_public_reference(
                    gradient.value, rankn=parameter._rankn)
                        commands.append((92, handle, 0) if set_to_none else (8, handle))
            self._mutate(commands)

    def state_dict(self):
        """Return parameter identifiers, group configuration and native state tensors."""
        with self._session._gate:
            groups = self._snapshot()
            result = []
            identifiers = {}
            offset = 0
            for group in groups:
                row = {key: value for key, value in group.items() if key != "params"}
                count = len(group["params"])
                identifiers.update({parameter: index
                                    for index, parameter in enumerate(group["params"], offset)
                                    if parameter not in identifiers})
                row["params"] = [identifiers[parameter] for parameter in group["params"]]
                offset += count
                result.append(row)
            state = {identifiers[parameter]: dict(values)
                     for parameter, values in self.state.items()}
            return {"state": state, "param_groups": result}

    def load_state_dict(self, state_dict):
        """Restore checked native momentum tensors and configuration atomically.

        Momentum tensors use the owning TensorSession's ordinary explicit
        lifetime. Their dtype, device and complete shape must match the bound
        parameter. Values are never calculated or converted in Python.
        """
        if not isinstance(state_dict, Mapping) or set(state_dict) != {"state", "param_groups"}:
            raise ValueError("SGD state_dict must contain exactly state and param_groups")
        if not isinstance(state_dict["state"], Mapping):
            raise TypeError("SGD state must be a mapping")
        saved = state_dict["param_groups"]
        if not isinstance(saved, (list, tuple)):
            raise TypeError("saved param_groups must be an ordered sequence")
        with self._session._gate:
            current = self._snapshot()
            if len(saved) != len(current):
                raise ValueError("saved and current parameter-group counts differ")
            groups = []
            identifiers_to_parameters = {}
            for source, target in zip(saved, current):
                if not isinstance(source, Mapping) or "params" not in source:
                    raise ValueError("each saved parameter group needs params")
                identifiers = source["params"]
                if not isinstance(identifiers, (list, tuple)) or len(identifiers) != len(target["params"]):
                    raise ValueError("saved parameter-group sizes differ")
                for identity, parameter in zip(identifiers, target["params"]):
                    if type(identity) is not int or identity < 0:
                        raise ValueError("saved parameter identifiers must be nonnegative integers")
                    identifiers_to_parameters[identity] = parameter
                group = dict(source)
                if "param_names" in source:
                    group["param_names"] = copy.deepcopy(source["param_names"])
                elif "param_names" in target:
                    group["param_names"] = target["param_names"]
                group["params"] = target["params"]
                groups.append(group)
            restored, _ = self._prepare(groups, expected_session=self._session)
            self._validate_parameters(restored)
            restored_state = {}
            for identity, values in state_dict["state"].items():
                if type(identity) is not int or identity not in identifiers_to_parameters:
                    raise ValueError("saved SGD state refers to an unknown parameter identifier")
                if not isinstance(values, Mapping):
                    raise TypeError("each saved parameter state must be a mapping")
                restored_state[identifiers_to_parameters[identity]] = dict(values)
            self._validate_state(restored, restored_state)
            self.param_groups = restored
            self.state = restored_state

from collections import defaultdict
from collections.abc import Iterable
import copy
import warnings

from .._grad_mode import enable_grad, is_grad_enabled, no_grad
from .._native import encode_packet


class Adam:
    """Adam with native floating state, group updates and explicit session ownership.

    Parameter groups, lazy state and checkpoints follow the public optimizer
    lifecycle. State tensors stay in their TensorSession; updates, moment
    initialization and all tensor arithmetic execute in the HIA process.
    This interface exposes CPU Half/BFloat16/F32/F64 rank-0..64 parameters
    with scalar hyperparameters and ordinary, nondifferentiable execution.
    """

    def __init__(self, params, lr=1e-3, betas=(0.9, 0.999), eps=1e-8,
                 weight_decay=0, amsgrad=False, *, foreach=None,
                 maximize=False, capturable=False, differentiable=False,
                 fused=None, decoupled_weight_decay=False):
        if not 0.0 <= lr:
            raise ValueError(f"Invalid learning rate: {lr}")
        if not 0.0 <= eps:
            raise ValueError(f"Invalid epsilon value: {eps}")
        if not 0.0 <= betas[0] < 1.0:
            raise ValueError(f"Invalid beta parameter at index 0: {betas[0]}")
        if not 0.0 <= betas[1] < 1.0:
            raise ValueError(f"Invalid beta parameter at index 1: {betas[1]}")
        if not 0.0 <= weight_decay:
            raise ValueError(f"Invalid weight_decay value: {weight_decay}")
        if not (isinstance(betas[0], float) and isinstance(betas[1], float)):
            raise ValueError("betas must be either both floats or both Tensors")
        if any(isinstance(x, Tensor) for x in (lr, eps, weight_decay, *betas)):
            raise NotImplementedError("native Adam exposes scalar hyperparameters")
        self.defaults = dict(lr=lr, betas=betas, eps=eps,
                            weight_decay=weight_decay, amsgrad=amsgrad,
                            maximize=maximize, foreach=foreach,
                            capturable=capturable, differentiable=differentiable,
                            fused=fused,
                            decoupled_weight_decay=decoupled_weight_decay)
        self.state = defaultdict(dict)
        self.param_groups = []
        self._session = None
        self._live_handles = set()
        self._closed = False
        if isinstance(params, Tensor):
            raise TypeError("params argument given to the optimizer should be "
                            "an iterable of Tensors or dicts, but got torch.FloatTensor")
        if isinstance(params, set):
            warnings.warn("optimizer parameters need to be organized in ordered collections, but "
                          "the ordering of tensors in sets will change between runs. Please use a "
                          "list instead. This will be an error in a future release.",
                          FutureWarning, stacklevel=2)
        groups = list(params)
        if not groups:
            raise ValueError("optimizer got an empty parameter list")
        if not isinstance(groups[0], dict):
            groups = [{"params": groups}]
        for group in groups:
            self.add_param_group(group)

    def __repr__(self):
        result = self.__class__.__name__ + " ("
        for index, group in enumerate(self.param_groups):
            result += f"\nParameter Group {index}\n"
            for key in sorted(group):
                if key != "params":
                    result += f"    {key}: {group[key]}\n"
        return result + ")"

    def _live(self):
        if self._closed:
            raise RuntimeError("native Adam optimizer is closed")

    def _parameter(self, parameter):
        if not isinstance(parameter, Tensor):
            raise TypeError("optimizer can only optimize Tensors, "
                            "but one of the params is " + type(parameter).__name__)
        if not self.defaults["differentiable"] and not (
                parameter.is_leaf or getattr(parameter, "retains_grad", False)):
            raise ValueError("can't optimize a non-leaf Tensor")
        session = parameter._session
        if self._session is not None and session is not self._session:
            raise ValueError("all Adam parameters must belong to one TensorSession")
        session._handle(parameter)
        metadata = parameter.metadata()
        if metadata.dtype not in (float16, bfloat16, float32, float64):
            raise NotImplementedError("native Adam currently exposes Half/BFloat16/F32/F64 parameters")
        if len(metadata.shape) > 64:
            raise NotImplementedError("native Adam currently exposes rank-0..64 parameters")
        self._session = session

    def add_param_group(self, param_group):
        self._live()
        if not isinstance(param_group, dict):
            raise TypeError(f"param_group must be a dict, but got {type(param_group)}")
        values = param_group["params"]
        if isinstance(values, Tensor):
            values = [values]
        elif isinstance(values, set):
            raise TypeError("optimizer parameters need to be organized in ordered "
                            "collections, but the ordering of tensors in sets will "
                            "change between runs. Please use a list instead.")
        else:
            values = list(values)
        names = []
        parameters = []
        for parameter in values:
            if isinstance(parameter, tuple):
                name, parameter = parameter
                names.append(name)
            parameters.append(parameter)
        param_group["params"] = parameters
        if names:
            if len(names) != len(parameters):
                raise ValueError("all optimizer params should be with/without names. "
                                 "Some param names are missing")
            param_group["param_names"] = names
        for parameter in parameters:
            self._parameter(parameter)
        for name, value in self.defaults.items():
            param_group.setdefault(name, value)
        if len(parameters) != len(set(parameters)):
            warnings.warn("optimizer contains a parameter group with duplicate parameters; "
                          "in future, this will cause an error; see "
                          "github.com/pytorch/pytorch/issues/40967 for more information",
                          UserWarning, stacklevel=2)
        previous = set()
        for group in self.param_groups:
            previous.update(group["params"])
            if ("param_names" in param_group) != ("param_names" in group):
                raise ValueError("all optimizer param groups should be with/without names. "
                                 f"cannot add param group "
                                 f"{'with' if 'param_names' in param_group else 'without'} names "
                                 f"to the optimizer")
        if not previous.isdisjoint(set(parameters)):
            raise ValueError("some parameters appear in more than one parameter group")
        self.param_groups.append(param_group)


    def _command(self, opcode, *fields):
        """Use the existing version-67 optimizer entry for this Adam object."""
        if not 71 <= opcode <= 79:
            raise ProtocolError("Adam requested a command outside its optimizer profile")
        native = self._session.native
        body = encode_packet([(opcode, *fields)])
        # The original encoder admits and places every field and Payload.
        # A single versioned frame keeps those literal offsets unchanged.
        body = b"HTOPT067" + body[8:24] + struct.pack("<Q", 1) + body[32:]
        expected = (opcode,)
        if is_grad_enabled():
            return native.exchange(body, expected_opcodes=expected)[0]

        def set_native_mode(enabled):
            rows = native.exchange(encode_packet([(60130, int(enabled))]),
                                   expected_opcodes=(60130,))
            if len(rows) != 1 or rows[0].payload or rows[0].value != int(enabled):
                native._abort()
                raise ProtocolError("invalid native gradient-mode response")

        with native._lock:
            try:
                set_native_mode(False)
                return native.exchange(body, expected_opcodes=expected)[0]
            finally:
                if not native._closed:
                    set_native_mode(True)

    def _new_handle(self, parameters, group):
        beta1, beta2 = group["betas"]
        if any(group[name] for name in ("capturable", "differentiable", "foreach", "fused")):
            raise NotImplementedError("the requested Adam execution option is not exposed "
                                      "by this native optimizer object")
        defaults = Payload(struct.pack("<5d3Q", group["lr"], beta1, beta2,
                                       group["eps"], group["weight_decay"],
                                       int(group["amsgrad"]), int(group["maximize"]), 0), 8)
        handles = [self._session._handle(p) for p in parameters]
        group_data = struct.pack("<11Q", 1, len(handles), 0, *([0] * 8))
        group_data += struct.pack("<" + "Q" * len(handles), *handles)
        row = self._command(
            71, 2 if group["decoupled_weight_decay"] else 1,
            defaults, Payload(group_data, 8))
        if not 0 < row.value < 1 << 64 or not row.value >> 32 or (row.value >> 24) & 255 != 8:
            raise ProtocolError("native Adam returned an invalid optimizer handle")
        self._live_handles.add(row.value)
        if len(row.payload) != 32:
            self._drop_handle(row.value)
            raise ProtocolError("native Adam creation returned an invalid inventory")
        return row.value

    def _drop_handle(self, handle):
        row = self._command(78, handle)
        if row.value != 1 or row.payload:
            raise ProtocolError("native Adam drop returned an invalid acknowledgement")
        self._live_handles.remove(handle)

    def _initialize(self, parameter, group, values):
        handle = self._new_handle([parameter], group)
        created = []
        try:
            row = self._command(77, handle, 0, 0, 6)
            if row.value != 1 or row.payload:
                raise ProtocolError("native Adam initialization returned an invalid acknowledgement")
            names = ["step", "exp_avg", "exp_avg_sq"]
            if group["amsgrad"]:
                names.append("max_exp_avg_sq")
            for index, name in enumerate(names, 1):
                row = self._command(77, handle, 0, 0, index)
                if row.payload or not row.value:
                    raise ProtocolError("native Adam state publication returned an invalid reply")
                value = self._session._wrap(Response(row.opcode, row.value, b""))
                created.append(value)
                values[name] = value
        except BaseException:
            for name, value in list(values.items()):
                if any(value is item for item in created):
                    del values[name]
            for value in reversed(created):
                if not value._released:
                    value.release()
            raise
        finally:
            self._drop_handle(handle)

    def _has_gradient(self, parameter):
        # A gradient query publishes one independent native reference. Only
        # balance that reference; Tensor.grad can return a caller's cached
        # Tensor, whose Python/native lifetime belongs to that caller.
        session = self._session
        row = session.native.command(91, session._handle(parameter))
        if row.payload:
            raise ProtocolError("native Adam gradient query returned a payload")
        if not row.value:
            return False
        session._release_owned_public_reference(row.value, rankn=parameter._rankn)
        return True

    def step(self, closure=None):
        self._live()
        loss = None
        if closure is not None:
            with enable_grad():
                loss = closure()
        with no_grad():
            for group in self.param_groups:
                beta1, beta2 = group["betas"]
                active = []
                for parameter in group["params"]:
                    with self._session._gate:
                        if not self._has_gradient(parameter):
                            continue
                        self._parameter(parameter)
                        values = self.state[parameter]
                        if not values:
                            self._initialize(parameter, group, values)
                        entry = [values["step"], values["exp_avg"], values["exp_avg_sq"]]
                        if group["amsgrad"]:
                            entry.append(values["max_exp_avg_sq"])
                        active.append((parameter, entry))
                if not active:
                    continue
                with self._session._gate:
                    handle = self._new_handle([p for p, _ in active], group)
                    try:
                        for index, (_, values) in enumerate(active):
                            slots = [self._session._handle(value) for value in values]
                            slots += [0] * (4 - len(slots))
                            row = self._command(
                                77, handle, 0, index, 5, Payload(struct.pack("<4Q", *slots), 8))
                            if row.value != 1 or row.payload:
                                raise ProtocolError("native Adam state binding returned an invalid acknowledgement")
                        row = self._command(72, handle)
                        if row.value != 1 or row.payload:
                            raise ProtocolError("native Adam step returned an invalid acknowledgement")
                    finally:
                        self._drop_handle(handle)
        return loss

    def zero_grad(self, set_to_none=True):
        self._live()
        for group in self.param_groups:
            for parameter in group["params"]:
                # Native zero_grad detaches a bound gradient in place before
                # zeroing it. No Python gradient wrapper is borrowed/released.
                with self._session._gate:
                    if self._has_gradient(parameter):
                        parameter.zero_grad(set_to_none=bool(set_to_none))

    def state_dict(self):
        mappings = {}
        start = 0
        groups = []
        for group in self.param_groups:
            packed = {key: value for key, value in group.items() if key != "params"}
            mappings.update({id(p): index for index, p in enumerate(group["params"], start)
                             if id(p) not in mappings})
            packed["params"] = [mappings[id(p)] for p in group["params"]]
            start += len(group["params"])
            groups.append(packed)
        state = {(mappings[id(key)] if isinstance(key, Tensor) else key): value
                 for key, value in self.state.items()}
        return {"state": state, "param_groups": groups}

    def load_state_dict(self, state_dict):
        self._live()
        state_dict = state_dict.copy()
        saved_groups = copy.deepcopy(state_dict["param_groups"])
        if len(self.param_groups) != len(saved_groups):
            raise ValueError("loaded state dict has a different number of parameter groups")
        if any(len(a["params"]) != len(b["params"])
               for a, b in zip(self.param_groups, saved_groups)):
            raise ValueError("loaded state dict contains a parameter group "
                             "that doesn't match the size of optimizer's group")
        mapping = dict(zip((p for g in saved_groups for p in g["params"]),
                           (p for g in self.param_groups for p in g["params"])))

        def cast(parameter, value, key=None):
            if isinstance(value, Tensor):
                self._session._handle(value)
                if key == "step":
                    return value
                if value.dtype is not parameter.dtype:
                    raise NotImplementedError("native Adam checkpoint moment dtype must match its parameter")
                return value
            if isinstance(value, dict):
                return {name: cast(parameter, item, name) for name, item in value.items()}
            if isinstance(value, Iterable):
                return type(value)(cast(parameter, item) for item in value)
            return value

        restored = defaultdict(dict)
        for key, value in state_dict["state"].items():
            if key in mapping:
                parameter = mapping[key]
                restored[parameter] = cast(parameter, value)
            else:
                restored[key] = value
        groups = []
        for current, saved in zip(self.param_groups, saved_groups):
            saved["params"] = current["params"]
            if "param_names" in current and "param_names" not in saved:
                saved["param_names"] = current["param_names"]
            groups.append(saved)
        self.state = restored
        self.param_groups = groups
        for group in self.param_groups:
            for key, value in (("amsgrad", False), ("maximize", False), ("foreach", None),
                               ("capturable", False), ("differentiable", False),
                               ("decoupled_weight_decay", False), ("fused", None)):
                group.setdefault(key, value)
            for parameter in group["params"]:
                values = self.state.get(parameter, [])
                if values and not isinstance(values["step"], Tensor):
                    values["step"] = self._session.from_bytes(
                        struct.pack("<f", float(values["step"])), (), dtype=float32)

    def close(self):
        if getattr(self, "_closed", True):
            return
        for handle in list(self._live_handles):
            self._drop_handle(handle)
        self._closed = True


__all__ += ["Adam"]


class AdamW(Adam):
    """AdamW using native floating moment state and decoupled parameter updates."""

    def __init__(self, params, lr=1e-3, betas=(0.9, 0.999), eps=1e-8,
                 weight_decay=1e-2, amsgrad=False, *, maximize=False,
                 foreach=None, capturable=False, differentiable=False,
                 fused=None):
        super().__init__(
            params,
            lr,
            betas,
            eps,
            weight_decay,
            amsgrad,
            foreach=foreach,
            maximize=maximize,
            capturable=capturable,
            differentiable=differentiable,
            fused=fused,
            decoupled_weight_decay=True,
        )

    def load_state_dict(self, state_dict):
        result = super().load_state_dict(state_dict)
        for group in self.param_groups:
            group["decoupled_weight_decay"] = True
        return result


__all__ += ["AdamW"]


class RMSprop:
    """Native CPU F32/F64 RMSprop with rank-0..64 tensors and public state.

    Centered statistics, momentum and all updates run in HIA. Public state
    supports lazy initialization, zero_grad and checkpoint restoration within
    one TensorSession. Scalar hyperparameters and ordinary nondifferentiable
    execution are supported; tensor hyperparameters, foreach, capturable and
    differentiable execution are outside this implementation.
    """

    def __init__(self, params, lr=1e-2, alpha=0.99, eps=1e-8,
                 weight_decay=0, momentum=0, centered=False,
                 capturable=False, foreach=None, maximize=False,
                 differentiable=False):
        if any(isinstance(x, Tensor) for x in (lr, alpha, eps, weight_decay, momentum)):
            raise NotImplementedError("native RMSprop exposes scalar hyperparameters")
        for value, label in ((lr, "learning rate"), (eps, "epsilon value"),
                             (momentum, "momentum value"),
                             (weight_decay, "weight_decay value"), (alpha, "alpha value")):
            if not 0.0 <= value:
                raise ValueError(f"Invalid {label}: {value}")
        self.defaults = dict(lr=lr, momentum=momentum, alpha=alpha, eps=eps,
                             centered=centered, weight_decay=weight_decay,
                             capturable=capturable, foreach=foreach,
                             maximize=maximize, differentiable=differentiable)
        self.state = defaultdict(dict)
        self.param_groups = []
        self._session = None
        self._live_handles = set()
        self._closed = False
        if isinstance(params, Tensor):
            raise TypeError("params argument given to the optimizer should be "
                            "an iterable of Tensors or dicts, but got torch.FloatTensor")
        if isinstance(params, set):
            warnings.warn("optimizer parameters need to be organized in ordered collections, but "
                          "the ordering of tensors in sets will change between runs. Please use a "
                          "list instead. This will be an error in a future release.",
                          FutureWarning, stacklevel=2)
        groups = list(params)
        if not groups:
            raise ValueError("optimizer got an empty parameter list")
        if not isinstance(groups[0], dict):
            groups = [{"params": groups}]
        for group in groups:
            self.add_param_group(group)

    def __repr__(self):
        result = self.__class__.__name__ + " ("
        for index, group in enumerate(self.param_groups):
            result += f"\nParameter Group {index}\n"
            for key in sorted(group):
                if key != "params":
                    result += f"    {key}: {group[key]}\n"
        return result + ")"

    def _live(self):
        if self._closed:
            raise RuntimeError("native RMSprop optimizer is closed")

    def _parameter(self, parameter):
        if not isinstance(parameter, Tensor):
            raise TypeError("optimizer can only optimize Tensors, "
                            "but one of the params is " + type(parameter).__name__)
        if not self.defaults["differentiable"] and not (
                parameter.is_leaf or getattr(parameter, "retains_grad", False)):
            raise ValueError("can't optimize a non-leaf Tensor")
        session = parameter._session
        if self._session is not None and session is not self._session:
            raise ValueError("all RMSprop parameters must belong to one TensorSession")
        session._handle(parameter)
        metadata = parameter.metadata()
        if metadata.dtype not in (float32, float64):
            raise NotImplementedError("native RMSprop currently exposes F32/F64 parameters")
        if len(metadata.shape) > 64:
            raise NotImplementedError("native RMSprop currently exposes rank-0..64 parameters")
        self._session = session

    def add_param_group(self, param_group):
        self._live()
        if not isinstance(param_group, dict):
            raise TypeError(f"param_group must be a dict, but got {type(param_group)}")
        values = param_group["params"]
        if isinstance(values, Tensor):
            values = [values]
        elif isinstance(values, set):
            raise TypeError("optimizer parameters need to be organized in ordered "
                            "collections, but the ordering of tensors in sets will "
                            "change between runs. Please use a list instead.")
        else:
            values = list(values)
        names = []
        parameters = []
        for parameter in values:
            if isinstance(parameter, tuple):
                name, parameter = parameter
                names.append(name)
            parameters.append(parameter)
        param_group["params"] = parameters
        if names:
            if len(names) != len(parameters):
                raise ValueError("all optimizer params should be with/without names. "
                                 "Some param names are missing")
            param_group["param_names"] = names
        for parameter in parameters:
            self._parameter(parameter)
        for name, value in self.defaults.items():
            param_group.setdefault(name, value)
        if len(parameters) != len(set(parameters)):
            warnings.warn("optimizer contains a parameter group with duplicate parameters; "
                          "in future, this will cause an error; see "
                          "github.com/pytorch/pytorch/issues/40967 for more information",
                          UserWarning, stacklevel=2)
        previous = set()
        for group in self.param_groups:
            previous.update(group["params"])
            if ("param_names" in param_group) != ("param_names" in group):
                raise ValueError("all optimizer param groups should be with/without names. "
                                 f"cannot add param group "
                                 f"{'with' if 'param_names' in param_group else 'without'} names "
                                 f"to the optimizer")
        if not previous.isdisjoint(set(parameters)):
            raise ValueError("some parameters appear in more than one parameter group")
        self.param_groups.append(param_group)


    def _command(self, opcode, *fields):
        """Use the ordinary type-4 RMSprop route, without the Adam-wide profile."""
        if not 71 <= opcode <= 79:
            raise ProtocolError("RMSprop requested a command outside its optimizer profile")
        native = self._session.native
        body = encode_packet([(opcode, *fields)])
        # The shared encoder chooses HTOPT066 for 71/72/79. RMSprop uses
        # the original ordinary optimizer type-4 route and its state bridge.
        body = b"HTORCH03" + body[8:24] + struct.pack("<Q", 0) + body[32:]
        expected = (opcode,)
        if is_grad_enabled():
            return native.exchange(body, expected_opcodes=expected)[0]

        def set_native_mode(enabled):
            rows = native.exchange(encode_packet([(60130, int(enabled))]),
                                   expected_opcodes=(60130,))
            if len(rows) != 1 or rows[0].payload or rows[0].value != int(enabled):
                native._abort()
                raise ProtocolError("invalid native gradient-mode response")

        with native._lock:
            try:
                set_native_mode(False)
                return native.exchange(body, expected_opcodes=expected)[0]
            finally:
                if not native._closed:
                    set_native_mode(True)

    def _new_handle(self, parameters, group):
        if any(group[name] for name in ("capturable", "differentiable", "foreach")):
            raise NotImplementedError("the requested RMSprop execution option is not exposed "
                                      "by this native optimizer object")
        defaults = Payload(struct.pack("<5d3Q", group["lr"], group["alpha"],
                                       group["eps"], group["weight_decay"], group["momentum"],
                                       int(group["centered"]), int(group["maximize"]), 0), 8)
        handles = [self._session._handle(p) for p in parameters]
        group_data = struct.pack("<11Q", 1, len(handles), 0, *([0] * 8))
        group_data += struct.pack("<" + "Q" * len(handles), *handles)
        row = self._command(71, 4, defaults, Payload(group_data, 8))
        if not 0 < row.value < 1 << 64 or not row.value >> 32 or (row.value >> 24) & 255 != 8:
            raise ProtocolError("native RMSprop returned an invalid optimizer handle")
        self._live_handles.add(row.value)
        if len(row.payload) != 32:
            self._drop_handle(row.value)
            raise ProtocolError("native RMSprop creation returned an invalid inventory")
        return row.value

    def _drop_handle(self, handle):
        row = self._command(78, handle)
        if row.value != 1 or row.payload:
            raise ProtocolError("native RMSprop drop returned an invalid acknowledgement")
        self._live_handles.remove(handle)

    def _initialize(self, parameter, group, values):
        handle = self._new_handle([parameter], group)
        created = []
        try:
            row = self._command(77, handle, 0, 0, 6)
            if row.value != 1 or row.payload:
                raise ProtocolError("native RMSprop initialization returned an invalid acknowledgement")
            fields = [(1, "step"), (2, "square_avg")]
            if group["momentum"] > 0:
                fields.append((4, "momentum_buffer"))
            if group["centered"]:
                fields.append((3, "grad_avg"))
            for index, name in fields:
                row = self._command(77, handle, 0, 0, index)
                if row.payload or not row.value:
                    raise ProtocolError("native RMSprop state publication returned an invalid reply")
                value = self._session._wrap(Response(row.opcode, row.value, b""))
                created.append(value)
                values[name] = value
        except BaseException:
            for name, value in list(values.items()):
                if any(value is item for item in created):
                    del values[name]
            for value in reversed(created):
                if not value._released:
                    value.release()
            raise
        finally:
            self._drop_handle(handle)

    def _has_gradient(self, parameter):
        # A gradient query publishes one independent native reference. Only
        # balance that reference; Tensor.grad can return a caller's cached
        # Tensor, whose Python/native lifetime belongs to that caller.
        session = self._session
        row = session.native.command(91, session._handle(parameter))
        if row.payload:
            raise ProtocolError("native RMSprop gradient query returned a payload")
        if not row.value:
            return False
        session._release_owned_public_reference(row.value, rankn=parameter._rankn)
        return True

    def step(self, closure=None):
        self._live()
        loss = None
        if closure is not None:
            with enable_grad():
                loss = closure()
        with no_grad():
            for group in self.param_groups:
                active = []
                for parameter in group["params"]:
                    with self._session._gate:
                        if not self._has_gradient(parameter):
                            continue
                        self._parameter(parameter)
                        values = self.state[parameter]
                        if not values:
                            self._initialize(parameter, group, values)
                        entry = [values["step"], values["square_avg"],
                                 values["grad_avg"] if group["centered"] else None,
                                 values["momentum_buffer"] if group["momentum"] > 0 else None]
                        active.append((parameter, entry))
                if not active:
                    continue
                with self._session._gate:
                    handle = self._new_handle([p for p, _ in active], group)
                    try:
                        for index, (_, values) in enumerate(active):
                            slots = [self._session._handle(value) if value is not None else 0
                                     for value in values]
                            row = self._command(
                                77, handle, 0, index, 5, Payload(struct.pack("<4Q", *slots), 8))
                            if row.value != 1 or row.payload:
                                raise ProtocolError("native RMSprop state binding returned an invalid acknowledgement")
                        row = self._command(72, handle)
                        if row.value != 1 or row.payload:
                            raise ProtocolError("native RMSprop step returned an invalid acknowledgement")
                    finally:
                        self._drop_handle(handle)
        return loss

    def zero_grad(self, set_to_none=True):
        self._live()
        for group in self.param_groups:
            for parameter in group["params"]:
                # Native zero_grad detaches a bound gradient in place before
                # zeroing it. No Python gradient wrapper is borrowed/released.
                with self._session._gate:
                    if self._has_gradient(parameter):
                        parameter.zero_grad(set_to_none=bool(set_to_none))

    def state_dict(self):
        mappings = {}
        start = 0
        groups = []
        for group in self.param_groups:
            packed = {key: value for key, value in group.items() if key != "params"}
            mappings.update({id(p): index for index, p in enumerate(group["params"], start)
                             if id(p) not in mappings})
            packed["params"] = [mappings[id(p)] for p in group["params"]]
            start += len(group["params"])
            groups.append(packed)
        state = {(mappings[id(key)] if isinstance(key, Tensor) else key): value
                 for key, value in self.state.items()}
        return {"state": state, "param_groups": groups}

    def load_state_dict(self, state_dict):
        self._live()
        state_dict = state_dict.copy()
        saved_groups = copy.deepcopy(state_dict["param_groups"])
        if len(self.param_groups) != len(saved_groups):
            raise ValueError("loaded state dict has a different number of parameter groups")
        if any(len(a["params"]) != len(b["params"])
               for a, b in zip(self.param_groups, saved_groups)):
            raise ValueError("loaded state dict contains a parameter group "
                             "that doesn't match the size of optimizer's group")
        mapping = dict(zip((p for g in saved_groups for p in g["params"]),
                           (p for g in self.param_groups for p in g["params"])))

        def cast(parameter, value, key=None):
            if isinstance(value, Tensor):
                self._session._handle(value)
                if key == "step":
                    return value
                if value.dtype is not parameter.dtype:
                    raise NotImplementedError("native RMSprop checkpoint moment dtype must match its parameter")
                return value
            if isinstance(value, dict):
                return {name: cast(parameter, item, name) for name, item in value.items()}
            if isinstance(value, Iterable):
                return type(value)(cast(parameter, item) for item in value)
            return value

        restored = defaultdict(dict)
        for key, value in state_dict["state"].items():
            if key in mapping:
                parameter = mapping[key]
                restored[parameter] = cast(parameter, value)
            else:
                restored[key] = value
        groups = []
        for current, saved in zip(self.param_groups, saved_groups):
            saved["params"] = current["params"]
            if "param_names" in current and "param_names" not in saved:
                saved["param_names"] = current["param_names"]
            groups.append(saved)
        self.state = restored
        self.param_groups = groups
        for group in self.param_groups:
            for key, value in (("momentum", 0), ("centered", False), ("foreach", None),
                               ("maximize", False), ("differentiable", False),
                               ("capturable", False)):
                group.setdefault(key, value)
            for parameter in group["params"]:
                values = self.state.get(parameter, [])
                if values and not isinstance(values["step"], Tensor):
                    values["step"] = self._session.from_bytes(
                        struct.pack("<f", float(values["step"])), (), dtype=float32)

    def close(self):
        if getattr(self, "_closed", True):
            return
        for handle in list(self._live_handles):
            self._drop_handle(handle)
        self._closed = True



__all__ += ["RMSprop"]


class Adagrad:
    """Native CPU F32/F64 Adagrad with eager public step/sum state.

    All tensor arithmetic runs in HIA. The public parameter domain is F32
    rank-0..64 and F64 rank-0..4. Scalar hyperparameters, zero_grad and
    checkpoint state use the existing native optimizer paths.
    """

    def __init__(self, params, lr=1e-2, lr_decay=0, weight_decay=0,
                 initial_accumulator_value=0, eps=1e-10, foreach=None, *,
                 maximize=False, differentiable=False, fused=None):
        if any(isinstance(x, Tensor) for x in
               (lr, lr_decay, weight_decay, initial_accumulator_value, eps)):
            raise NotImplementedError("native Adagrad exposes scalar hyperparameters")
        for value, label in ((lr, "learning rate"), (lr_decay, "lr_decay value"),
                             (weight_decay, "weight_decay value"),
                             (initial_accumulator_value, "initial_accumulator_value value"),
                             (eps, "epsilon value")):
            if not 0.0 <= value:
                raise ValueError(f"Invalid {label}: {value}")
        self.defaults = dict(lr=lr, lr_decay=lr_decay, eps=eps,
                             weight_decay=weight_decay,
                             initial_accumulator_value=initial_accumulator_value,
                             foreach=foreach, maximize=maximize,
                             differentiable=differentiable, fused=fused)
        self.state = defaultdict(dict)
        self.param_groups = []
        self._session = None
        self._live_handles = set()
        self._closed = False
        if isinstance(params, Tensor):
            raise TypeError("params argument given to the optimizer should be "
                            "an iterable of Tensors or dicts, but got torch.FloatTensor")
        if isinstance(params, set):
            warnings.warn("optimizer parameters need to be organized in ordered collections, but "
                          "the ordering of tensors in sets will change between runs. Please use a "
                          "list instead. This will be an error in a future release.",
                          FutureWarning, stacklevel=2)
        groups = list(params)
        if not groups:
            raise ValueError("optimizer got an empty parameter list")
        if not isinstance(groups[0], dict):
            groups = [{"params": groups}]
        for group in groups:
            self.add_param_group(group)
        # Match Adagrad's eager initialization and its constructor-level
        # initial_accumulator_value, including group overrides in the dictionary.
        with no_grad():
            for group in self.param_groups:
                for parameter in group["params"]:
                    with self._session._gate:
                        self._initialize(parameter, group, self.state[parameter])

    def __repr__(self):
        result = self.__class__.__name__ + " ("
        for index, group in enumerate(self.param_groups):
            result += f"\nParameter Group {index}\n"
            for key in sorted(group):
                if key != "params":
                    result += f"    {key}: {group[key]}\n"
        return result + ")"

    def _live(self):
        if self._closed:
            raise RuntimeError("native Adagrad optimizer is closed")

    def _parameter(self, parameter):
        if not isinstance(parameter, Tensor):
            raise TypeError("optimizer can only optimize Tensors, "
                            "but one of the params is " + type(parameter).__name__)
        if not self.defaults["differentiable"] and not (
                parameter.is_leaf or getattr(parameter, "retains_grad", False)):
            raise ValueError("can't optimize a non-leaf Tensor")
        session = parameter._session
        if self._session is not None and session is not self._session:
            raise ValueError("all Adagrad parameters must belong to one TensorSession")
        session._handle(parameter)
        metadata = parameter.metadata()
        if metadata.dtype is not float32:
            if metadata.dtype is not float64 or len(metadata.shape) > 4:
                raise NotImplementedError("native Adagrad exposes F32 rank-0..64 or F64 rank-0..4 parameters")
        if len(metadata.shape) > 64:
            raise NotImplementedError("native Adagrad currently exposes rank-0..64 parameters")
        self._session = session

    def add_param_group(self, param_group):
        self._live()
        if not isinstance(param_group, dict):
            raise TypeError(f"param_group must be a dict, but got {type(param_group)}")
        values = param_group["params"]
        if isinstance(values, Tensor):
            values = [values]
        elif isinstance(values, set):
            raise TypeError("optimizer parameters need to be organized in ordered "
                            "collections, but the ordering of tensors in sets will "
                            "change between runs. Please use a list instead.")
        else:
            values = list(values)
        names = []
        parameters = []
        for parameter in values:
            if isinstance(parameter, tuple):
                name, parameter = parameter
                names.append(name)
            parameters.append(parameter)
        param_group["params"] = parameters
        if names:
            if len(names) != len(parameters):
                raise ValueError("all optimizer params should be with/without names. "
                                 "Some param names are missing")
            param_group["param_names"] = names
        for parameter in parameters:
            self._parameter(parameter)
        for name, value in self.defaults.items():
            param_group.setdefault(name, value)
        if len(parameters) != len(set(parameters)):
            warnings.warn("optimizer contains a parameter group with duplicate parameters; "
                          "in future, this will cause an error; see "
                          "github.com/pytorch/pytorch/issues/40967 for more information",
                          UserWarning, stacklevel=2)
        previous = set()
        for group in self.param_groups:
            previous.update(group["params"])
            if ("param_names" in param_group) != ("param_names" in group):
                raise ValueError("all optimizer param groups should be with/without names. "
                                 f"cannot add param group "
                                 f"{'with' if 'param_names' in param_group else 'without'} names "
                                 f"to the optimizer")
        if not previous.isdisjoint(set(parameters)):
            raise ValueError("some parameters appear in more than one parameter group")
        self.param_groups.append(param_group)


    def _command(self, opcode, *fields):
        """Use the ordinary type-5 Adagrad route, without the Adam-wide profile."""
        if not 71 <= opcode <= 79:
            raise ProtocolError("Adagrad requested a command outside its optimizer profile")
        native = self._session.native
        body = encode_packet([(opcode, *fields)])
        # The shared encoder chooses HTOPT066 for 71/72/79. Adagrad uses
        # the original ordinary optimizer type-5 route and its state bridge.
        body = b"HTORCH03" + body[8:24] + struct.pack("<Q", 0) + body[32:]
        expected = (opcode,)
        if is_grad_enabled():
            return native.exchange(body, expected_opcodes=expected)[0]

        def set_native_mode(enabled):
            rows = native.exchange(encode_packet([(60130, int(enabled))]),
                                   expected_opcodes=(60130,))
            if len(rows) != 1 or rows[0].payload or rows[0].value != int(enabled):
                native._abort()
                raise ProtocolError("invalid native gradient-mode response")

        with native._lock:
            try:
                set_native_mode(False)
                return native.exchange(body, expected_opcodes=expected)[0]
            finally:
                if not native._closed:
                    set_native_mode(True)

    def _new_handle(self, parameters, group):
        if any(group[name] for name in ("differentiable", "foreach", "fused")):
            raise NotImplementedError("the requested Adagrad execution option is not exposed "
                                      "by this native optimizer object")
        defaults = Payload(struct.pack(
            "<5d3Q", group["lr"], group["lr_decay"], group["weight_decay"],
            group["initial_accumulator_value"], group["eps"],
            int(group["maximize"]), 0, 0), 8)
        handles = [self._session._handle(p) for p in parameters]
        group_data = struct.pack("<11Q", 1, len(handles), 0, *([0] * 8))
        group_data += struct.pack("<" + "Q" * len(handles), *handles)
        row = self._command(71, 5, defaults, Payload(group_data, 8))
        if not 0 < row.value < 1 << 64 or not row.value >> 32 or (row.value >> 24) & 255 != 8:
            raise ProtocolError("native Adagrad returned an invalid optimizer handle")
        self._live_handles.add(row.value)
        if len(row.payload) != 32:
            self._drop_handle(row.value)
            raise ProtocolError("native Adagrad creation returned an invalid inventory")
        return row.value

    def _drop_handle(self, handle):
        row = self._command(78, handle)
        if row.value != 1 or row.payload:
            raise ProtocolError("native Adagrad drop returned an invalid acknowledgement")
        self._live_handles.remove(handle)

    def _initialize(self, parameter, group, values):
        initial = dict(group, initial_accumulator_value=self.defaults["initial_accumulator_value"])
        handle = self._new_handle([parameter], initial)
        created = []
        try:
            # The original type-5 creation eagerly owns these two tensors.
            for index, name in ((1, "step"), (2, "sum")):
                row = self._command(77, handle, 0, 0, index)
                if row.payload or not row.value:
                    raise ProtocolError("native Adagrad state publication returned an invalid reply")
                value = self._session._wrap(Response(row.opcode, row.value, b""))
                created.append(value)
                values[name] = value
        except BaseException:
            for name, value in list(values.items()):
                if any(value is item for item in created):
                    del values[name]
            for value in reversed(created):
                if not value._released:
                    value.release()
            raise
        finally:
            self._drop_handle(handle)

    def _has_gradient(self, parameter):
        # A gradient query publishes one independent native reference. Only
        # balance that reference; Tensor.grad can return a caller's cached
        # Tensor, whose Python/native lifetime belongs to that caller.
        session = self._session
        row = session.native.command(91, session._handle(parameter))
        if row.payload:
            raise ProtocolError("native Adagrad gradient query returned a payload")
        if not row.value:
            return False
        session._release_owned_public_reference(row.value, rankn=parameter._rankn)
        return True

    def step(self, closure=None):
        self._live()
        loss = None
        if closure is not None:
            with enable_grad():
                loss = closure()
        with no_grad():
            for group in self.param_groups:
                active = []
                for parameter in group["params"]:
                    with self._session._gate:
                        if not self._has_gradient(parameter):
                            continue
                        self._parameter(parameter)
                        values = self.state[parameter]
                        if not values:
                            self._initialize(parameter, group, values)
                        entry = [values["step"], values["sum"], None, None]
                        active.append((parameter, entry))
                if not active:
                    continue
                with self._session._gate:
                    handle = self._new_handle([p for p, _ in active], group)
                    try:
                        for index, (_, values) in enumerate(active):
                            slots = [self._session._handle(value) if value is not None else 0
                                     for value in values]
                            row = self._command(
                                77, handle, 0, index, 5, Payload(struct.pack("<4Q", *slots), 8))
                            if row.value != 1 or row.payload:
                                raise ProtocolError("native Adagrad state binding returned an invalid acknowledgement")
                        row = self._command(72, handle)
                        if row.value != 1 or row.payload:
                            raise ProtocolError("native Adagrad step returned an invalid acknowledgement")
                    finally:
                        self._drop_handle(handle)
        return loss

    def zero_grad(self, set_to_none=True):
        self._live()
        for group in self.param_groups:
            for parameter in group["params"]:
                # Native zero_grad detaches a bound gradient in place before
                # zeroing it. No Python gradient wrapper is borrowed/released.
                with self._session._gate:
                    if self._has_gradient(parameter):
                        parameter.zero_grad(set_to_none=bool(set_to_none))

    def state_dict(self):
        mappings = {}
        start = 0
        groups = []
        for group in self.param_groups:
            packed = {key: value for key, value in group.items() if key != "params"}
            mappings.update({id(p): index for index, p in enumerate(group["params"], start)
                             if id(p) not in mappings})
            packed["params"] = [mappings[id(p)] for p in group["params"]]
            start += len(group["params"])
            groups.append(packed)
        state = {(mappings[id(key)] if isinstance(key, Tensor) else key): value
                 for key, value in self.state.items()}
        return {"state": state, "param_groups": groups}

    def load_state_dict(self, state_dict):
        self._live()
        state_dict = state_dict.copy()
        saved_groups = copy.deepcopy(state_dict["param_groups"])
        if len(self.param_groups) != len(saved_groups):
            raise ValueError("loaded state dict has a different number of parameter groups")
        if any(len(a["params"]) != len(b["params"])
               for a, b in zip(self.param_groups, saved_groups)):
            raise ValueError("loaded state dict contains a parameter group "
                             "that doesn't match the size of optimizer's group")
        mapping = dict(zip((p for g in saved_groups for p in g["params"]),
                           (p for g in self.param_groups for p in g["params"])))

        def cast(parameter, value, key=None):
            if isinstance(value, Tensor):
                self._session._handle(value)
                if key == "step":
                    return value
                if value.dtype is not parameter.dtype:
                    raise NotImplementedError("native Adagrad checkpoint moment dtype must match its parameter")
                return value
            if isinstance(value, dict):
                return {name: cast(parameter, item, name) for name, item in value.items()}
            if isinstance(value, Iterable):
                return type(value)(cast(parameter, item) for item in value)
            return value

        restored = defaultdict(dict)
        for key, value in state_dict["state"].items():
            if key in mapping:
                parameter = mapping[key]
                restored[parameter] = cast(parameter, value)
            else:
                restored[key] = value
        groups = []
        for current, saved in zip(self.param_groups, saved_groups):
            saved["params"] = current["params"]
            if "param_names" in current and "param_names" not in saved:
                saved["param_names"] = current["param_names"]
            groups.append(saved)
        self.state = restored
        self.param_groups = groups
        for group in self.param_groups:
            for key, value in (("foreach", None), ("maximize", False),
                               ("differentiable", False), ("fused", None)):
                group.setdefault(key, value)
            for parameter in group["params"]:
                values = self.state.get(parameter, [])
                if values and not isinstance(values["step"], Tensor):
                    values["step"] = self._session.from_bytes(
                        struct.pack("<f", float(values["step"])), (), dtype=float32)

    def close(self):
        if getattr(self, "_closed", True):
            return
        for handle in list(self._live_handles):
            self._drop_handle(handle)
        self._closed = True



__all__ += ["Adagrad"]

from . import lr_scheduler
__all__ += ["lr_scheduler"]
