"""Optimizer objects whose parameter updates execute in the HIA process.

Plain SGD retains its original F32 and F64 commands. Stateful SGD uses the
version-3 native command for momentum, dampening, Nesterov, weight decay and
maximization. Native semantic errors preserve completed updates in parameter
order; new momentum buffers are installed after their whole group succeeds.
Malformed native frames roll back. Tensor arithmetic never runs in Python.
"""
from collections.abc import Mapping
import math
import numbers
import struct

from ._native import NativeError, Payload, ProtocolError, Response
from ._tensor import Tensor, float32, float64
from ._grad_mode import enable_grad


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
    return result


def _rate_bits(value):
    rate = _real(value, "lr")
    try:
        return struct.unpack("<I", struct.pack("<f", rate))[0]
    except OverflowError as error:
        raise ValueError("lr must fit a finite binary32 value") from error


def _rate64_bits(value):
    return struct.unpack("<Q", struct.pack("<d", _real(value, "lr")))[0]


def _options(values):
    result = dict(values)
    for name in ("lr", "momentum", "dampening", "weight_decay"):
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
    """Native SGD for rank-0..4 F32/F64 leaves in one TensorSession.

    Parameters and momentum state use CPU tensors in the same session.
    Groups may override the scalar options and contain both dtypes.
    Absent gradients are skipped. Stateful updates execute in parameter order;
    native overlap or alpha-conversion errors retain earlier updates and follow
    Torch's group-level buffer installation. Plain SGD preserves its original
    wire protocol. Tensor arithmetic executes in native code.

    State dictionaries contain parameter-order identifiers, configuration
    and native momentum tensors. State tensors follow the session's explicit
    lifetime and require matching dtype, device and complete parameter shape.
    Model parameter values are saved separately from optimizer state.
    """

    def __init__(self, params, lr=1e-3, momentum=0.0, dampening=0.0,
                 weight_decay=0.0, nesterov=False, *, maximize=False,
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
        normalized, session = self._prepare(groups, expected_session=None)
        if session is None:
            raise ValueError("optimizer requires at least one native parameter")
        self._session = session
        with session._gate:
            self._validate_parameters(normalized)
        self.param_groups = normalized
        self.state = {}

    def _prepare(self, groups, *, expected_session):
        if not isinstance(groups, (list, tuple)):
            raise TypeError("param_groups must be an ordered list of dictionaries")
        defaults = _options(self.defaults)
        prepared = []
        for group in groups:
            if not isinstance(group, Mapping):
                raise TypeError("each parameter group must be a dictionary")
            unknown = set(group) - _OPTIONS - {"params"}
            if unknown:
                raise TypeError("unsupported parameter-group option: " + ", ".join(sorted(map(str, unknown))))
            if "params" not in group:
                raise ValueError("each parameter group needs params")
            options = dict(defaults)
            options.update({name: value for name, value in group.items() if name != "params"})
            normalized = _options(options)
            normalized["params"] = _parameter_list(group["params"])
            prepared.append(normalized)
        session = expected_session
        seen = set()
        for group in prepared:
            for parameter in group["params"]:
                if not isinstance(parameter, Tensor):
                    raise TypeError("optimizer parameters must be native Tensors")
                if session is None:
                    session = parameter._session
                if parameter._session is not session:
                    raise ValueError("all optimizer parameters must belong to one TensorSession")
                identity = parameter._handle
                if identity in seen:
                    raise ValueError("a parameter occurs more than once in the optimizer")
                seen.add(identity)
                session._handle(parameter)
        return prepared, session

    @staticmethod
    def _validate_parameters(groups):
        for group in groups:
            for parameter in group["params"]:
                metadata = parameter.metadata()
                if metadata.dtype not in (float32, float64):
                    raise TypeError("SGD currently requires native F32 or F64 parameters")
                if not metadata.is_leaf:
                    raise ValueError("SGD parameters must be native leaf Tensors")
                if len(metadata.shape) > 4:
                    raise NotImplementedError("this native SGD command exposes rank-0..4 parameters")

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
            groups, _ = self._prepare(current + [param_group], expected_session=self._session)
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
                self._session._release_owned_public_reference(gradient.value)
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
                    rows = self._session.native.request([
                        (61130, 3, handle, buffer_handle, payload)])
                    if len(rows) != 1:
                        raise ProtocolError("native SGD returned an incomplete acknowledgement")
                    row = rows[0]
                    if row.opcode != 61130 or len(row.payload) != 16:
                        raise ProtocolError("native SGD semantic reply has an invalid format")
                    version, semantic_error = struct.unpack("<2Q", row.payload)
                    if version != 3 or semantic_error not in (0, 611302, 611303):
                        raise ProtocolError("native SGD semantic reply has an invalid schema")
                    if semantic_error:
                        if row.value:
                            raise ProtocolError("native SGD error exposed a momentum handle")
                        if semantic_error == 611302:
                            raise RuntimeError(
                                "unsupported operation: some elements of the input tensor and the written-to "
                                "tensor refer to a single memory location. Please clone() the tensor before "
                                "performing the operation.")
                        raise RuntimeError(
                            "value cannot be converted to type float without overflow")
                    if buffer_handle:
                        if row.value != buffer_handle:
                            raise ProtocolError("native SGD changed an existing momentum handle")
                    elif group["momentum"]:
                        if not 0 < row.value < 1 << 64 or not row.value >> 32 or (row.value >> 24) & 255 != 1:
                            raise ProtocolError("native SGD returned an invalid momentum handle")
                        pending.append((values, self._session._wrap(Response(row.opcode, row.value, b""))))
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
            if any(group["momentum"] or group["weight_decay"] or group["maximize"]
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
                        self._session._release_owned_public_reference(gradient.value)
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
                        self._session._release_owned_public_reference(gradient.value)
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
                row["params"] = list(range(offset, offset + count))
                identifiers.update(zip(group["params"], row["params"]))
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
                    if type(identity) is not int or identity < 0 or identity in identifiers_to_parameters:
                        raise ValueError("saved parameter identifiers must be distinct nonnegative integers")
                    identifiers_to_parameters[identity] = parameter
                group = dict(source)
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
