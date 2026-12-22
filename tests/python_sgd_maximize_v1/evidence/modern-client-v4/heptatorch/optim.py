"""Optimizer objects whose parameter updates execute in the HIA process.

The SGD object exposes native F32 and F64 plain SGD, including maximization.
F32 keeps its binary32 learning-rate protocol; F64 passes the complete scalar.
One step (and one zero_grad call) is a single native mutation frame, including
every parameter group. Tensor arithmetic never runs in Python.
"""
from collections.abc import Mapping
import math
import numbers
import struct

from ._native import ProtocolError
from ._tensor import Tensor, float32, float64
from . import _sgd


__all__ = ["SGD"]


_OPTIONS = frozenset({
    "lr", "momentum", "dampening", "weight_decay", "nesterov", "maximize",
    "foreach", "differentiable", "fused",
})


def _real(value, name):
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise TypeError(name + " must be a real number")
    result = float(value)
    if not math.isfinite(result) or result < 0:
        raise ValueError(name + " must be finite and nonnegative")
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
    if any(result[name] != 0 for name in ("momentum", "dampening", "weight_decay")):
        raise NotImplementedError("SGD currently exposes native plain SGD; momentum, dampening and weight_decay require a separately qualified native optimizer profile")
    if any(result[name] for name in ("nesterov", "differentiable", "foreach", "fused")):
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
    """Plain SGD for live rank-0..4 F32/F64 leaves in one TensorSession.

    ``params`` is an ordered Tensor iterable or an iterable of parameter-group
    dictionaries. Each group may override ``lr`` and ``maximize``. ``step`` skips parameters
    with a native ``grad=None`` binding and commits all remaining updates in
    one HIA transaction. F32 rates use binary32 conversion and F64 rates keep
    their complete Python binary64 value. Groups may contain both dtypes.
    Maximization negates a detached native gradient temporarily and restores
    its original binding within the same transaction, preserving gradient
    identity and its autograd graph.

    The state dictionary contains parameter-order identifiers and optimizer
    configuration. Plain SGD has no momentum tensors or per-parameter step
    state. Model parameter values belong to the model's state dictionary.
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
                if metadata.dtype is float32:
                    _rate_bits(group["lr"])
                else:
                    _sgd.f64_step_opcode(parameter._session)
                if not metadata.is_leaf:
                    raise ValueError("SGD parameters must be native leaf Tensors")
                if len(metadata.shape) > 4:
                    raise NotImplementedError("this native SGD command exposes rank-0..4 parameters")
                if group["maximize"]:
                    _sgd.require_maximize_runtime(parameter._session, metadata.dtype.name)

    def _snapshot(self):
        # Public parameter groups support ordinary scheduler-style lr edits.
        # Revalidate them before any mutation so invalid edits cannot cause a
        # partial optimizer step.
        if not isinstance(self.state, Mapping):
            raise TypeError("SGD state must be a mapping")
        if self.state:
            raise NotImplementedError("plain native SGD has no per-parameter optimizer state")
        for group in self.param_groups:
            if isinstance(group, Mapping) and not isinstance(group.get("params"), (list, tuple)):
                raise TypeError("live parameter-group params must be a list or tuple")
        groups, _ = self._prepare(self.param_groups, expected_session=self._session)
        self._validate_parameters(groups)
        return groups

    def add_param_group(self, param_group):
        """Append a checked group, leaving the optimizer unchanged on error."""
        with self._session._gate:
            current = self._snapshot()
            groups, _ = self._prepare(current + [param_group], expected_session=self._session)
            self._validate_parameters(groups[-1:])
            self.param_groups.append(groups[-1])

    def _mutate(self, commands, tensor_results=frozenset(), gradient_leases=None):
        if not commands:
            return
        if gradient_leases:
            commands.extend((41, handle) for handle in gradient_leases)
        rows = self._session.native.request(commands)
        # The native frame has committed all updates and all lease drops.
        # Clear before validating acknowledgements to avoid a second drop if
        # a malformed successful response raises a protocol error.
        if gradient_leases is not None:
            gradient_leases.clear()
        _sgd.validate_results(rows, tensor_results)

    def step(self, closure=None):
        """Evaluate an optional closure once and commit one native update frame."""
        if closure is not None and not callable(closure):
            raise TypeError("closure must be callable")
        # User code may wait for another thread that uses this session. Keep
        # the callback outside its gate, then validate its resulting state.
        loss = None
        if closure is not None:
            from ._grad_mode import enable_grad
            with enable_grad():
                loss = closure()
        with self._session._gate:
            groups = self._snapshot()
            with _sgd.gradient_leases(self._session) as (owned, leases):
                commands = []
                tensor_results = set()
                for group in groups:
                    for parameter in group["params"]:
                        handle = self._session._handle(parameter)
                        gradient = self._session.native.command(91, handle)
                        if owned and gradient.value:
                            leases.append(gradient.value)
                        if gradient.payload:
                            raise ProtocolError("native gradient query returned a payload")
                        if gradient.value:
                            if parameter.dtype is float64:
                                update = (_sgd.f64_step_opcode(self._session), 1, handle,
                                          _rate64_bits(group["lr"]))
                            else:
                                update = (9, handle, _rate_bits(group["lr"]))
                            _sgd.append_step(commands, tensor_results, handle, gradient.value,
                                             update, group["maximize"])
                self._mutate(commands, tensor_results, leases)
            return loss

    def zero_grad(self, set_to_none=True):
        """Clear or zero all existing native gradients in one mutation frame."""
        if type(set_to_none) is not bool:
            raise TypeError("set_to_none must be bool")
        with self._session._gate:
            groups = self._snapshot()
            with _sgd.gradient_leases(self._session) as (owned, leases):
                commands = []
                for group in groups:
                    for parameter in group["params"]:
                        handle = self._session._handle(parameter)
                        gradient = self._session.native.command(91, handle)
                        if owned and gradient.value:
                            leases.append(gradient.value)
                        if gradient.payload:
                            raise ProtocolError("native gradient query returned a payload")
                        if gradient.value:
                            commands.append((92, handle, 0) if set_to_none else (8, handle))
                self._mutate(commands, gradient_leases=leases)

    def state_dict(self):
        """Return an independent, serializable plain-SGD configuration snapshot."""
        with self._session._gate:
            groups = self._snapshot()
            result = []
            offset = 0
            for group in groups:
                row = {key: value for key, value in group.items() if key != "params"}
                count = len(group["params"])
                row["params"] = list(range(offset, offset + count))
                offset += count
                result.append(row)
            return {"state": {}, "param_groups": result}

    def load_state_dict(self, state_dict):
        """Restore checked group configuration without replacing native parameters."""
        if not isinstance(state_dict, Mapping) or set(state_dict) != {"state", "param_groups"}:
            raise ValueError("SGD state_dict must contain exactly state and param_groups")
        if not isinstance(state_dict["state"], Mapping):
            raise TypeError("SGD state must be a mapping")
        if state_dict["state"]:
            raise NotImplementedError("plain native SGD has no per-parameter optimizer state")
        saved = state_dict["param_groups"]
        if not isinstance(saved, (list, tuple)):
            raise TypeError("saved param_groups must be an ordered sequence")
        with self._session._gate:
            current = self._snapshot()
            if len(saved) != len(current):
                raise ValueError("saved and current parameter-group counts differ")
            groups = []
            seen = set()
            for source, target in zip(saved, current):
                if not isinstance(source, Mapping) or "params" not in source:
                    raise ValueError("each saved parameter group needs params")
                identifiers = source["params"]
                if not isinstance(identifiers, (list, tuple)) or len(identifiers) != len(target["params"]):
                    raise ValueError("saved parameter-group sizes differ")
                for identity in identifiers:
                    if type(identity) is not int or identity < 0 or identity in seen:
                        raise ValueError("saved parameter identifiers must be distinct nonnegative integers")
                    seen.add(identity)
                group = dict(source)
                group["params"] = target["params"]
                groups.append(group)
            restored, _ = self._prepare(groups, expected_session=self._session)
            self._validate_parameters(restored)
            # All parsing and validation finish before replacing any group.
            self.param_groups = restored
