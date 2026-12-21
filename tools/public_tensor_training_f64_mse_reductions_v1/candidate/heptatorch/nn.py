"""Module trees whose parameters, buffers and numerical work live in HIA.

The Python objects provide registration, traversal and train/eval state.  They
do not implement tensor arithmetic or gradients. A state dictionary is a
shallow mapping of native tensor aliases. Loading retains registered order,
per-entry native copying and assignment side effects; it is not a module-wide
transaction. The explicit Runtime owns every native public capability.
"""
from collections import OrderedDict, namedtuple
from collections.abc import Mapping, MutableMapping
import math
import operator
import warnings
import weakref

from .tensors import Tensor, Runtime, _ACTIVE
from . import _initialization as init

__all__ = ["Parameter", "Module", "Sequential", "Identity", "ReLU", "Sigmoid",
           "Tanh", "MSELoss", "Linear", "init"]



class _IncompatibleKeys(namedtuple("_IncompatibleKeysBase", ["missing_keys", "unexpected_keys"])):
    __slots__ = ()

    def __repr__(self):
        if not self.missing_keys and not self.unexpected_keys:
            return "<All keys matched successfully>"
        return super().__repr__()


class _HookHandle:
    _next_id = 0

    def __init__(self, registry):
        self.id = type(self)._next_id
        type(self)._next_id += 1
        self._registry = weakref.ref(registry)

    def remove(self):
        registry = self._registry()
        if registry is not None:
            registry.pop(self.id, None)

    def __enter__(self):
        return self

    def __exit__(self, kind, error, traceback):
        self.remove()
        return False


def _flag(value, name):
    if type(value) is not bool:
        raise TypeError(name + " must be bool")
    return int(value)

class Parameter(Tensor):
    """A native leaf sharing the input Storage and Version through native19.

    Native detach and the requested leaf gradient flag are one original Owner
    frame. Registration and assign=True never replace the existing Runtime.
    """
    __slots__ = ()

    def __init__(self, data, requires_grad=True):
        if hasattr(self, "_runtime"):
            raise RuntimeError("a Parameter cannot be initialized twice")
        if not isinstance(data, Tensor):
            raise TypeError("Parameter data must be a native Tensor")
        data._live()._parameter_into(self, data, requires_grad)

    def __repr__(self):
        state = "closed" if self._closed or self._runtime.closed else "live"
        return f"heptatorch.nn.Parameter(handle={self._handle}, {state})"


def _name(name):
    if not isinstance(name, str):
        raise TypeError("registered names must be strings")
    if not name or "." in name:
        raise KeyError("registered names must be nonempty and cannot contain '.'")


def _prefix(prefix):
    if not isinstance(prefix, str):
        raise TypeError("prefix must be a string")


class Module:
    """Register native parameters, buffers and child modules around ``forward``.

    Shared children and tied parameters are supported.  Child registration
    rejects cycles so recursive traversal, state export and train/eval remain
    finite.  Tensor handles are released explicitly or with their session.
    """

    _version = 1

    def __init__(self):
        object.__setattr__(self, "training", True)
        object.__setattr__(self, "_parameters", OrderedDict())
        object.__setattr__(self, "_buffers", OrderedDict())
        object.__setattr__(self, "_non_persistent_buffers_set", set())
        object.__setattr__(self, "_modules", OrderedDict())
        for registry in ("_state_dict_pre_hooks", "_state_dict_hooks",
                         "_load_state_dict_pre_hooks", "_load_state_dict_post_hooks"):
            object.__setattr__(self, registry, OrderedDict())

    def _registry(self, name):
        try:
            return self.__dict__[name]
        except KeyError:
            raise AttributeError("call Module.__init__() before registering state") from None

    def register_parameter(self, name, parameter):
        registry = self._registry("_parameters")
        _name(name)
        if hasattr(self, name) and name not in registry:
            raise KeyError(f"attribute {name!r} already exists")
        if parameter is not None:
            if not isinstance(parameter, Parameter):
                raise TypeError("registered parameters must be Parameter objects or None")
            if not parameter.is_leaf:
                raise ValueError("registered parameters must be native leaves")
        registry[name] = parameter

    def register_buffer(self, name, tensor, persistent=True):
        registry = self._registry("_buffers")
        _name(name)
        _flag(persistent, "persistent")
        if hasattr(self, name) and name not in registry:
            raise KeyError(f"attribute {name!r} already exists")
        if tensor is not None:
            if not isinstance(tensor, Tensor):
                raise TypeError("registered buffers must be native Tensors or None")
            runtime = tensor._live()
            with runtime._lock:
                runtime._require_tensor(tensor)
        registry[name] = tensor
        if persistent:
            self._non_persistent_buffers_set.discard(name)
        else:
            self._non_persistent_buffers_set.add(name)

    def _check_child(self, module):
        if module is not None and not isinstance(module, Module):
            raise TypeError("child modules must be Module objects or None")
        if module is not None and any(child is self for child in module.modules()):
            raise ValueError("child module registration would create a cycle")

    def add_module(self, name, module):
        registry = self._registry("_modules")
        _name(name)
        self._check_child(module)
        if hasattr(self, name) and name not in registry:
            raise KeyError(f"attribute {name!r} already exists")
        registry[name] = module

    register_module = add_module

    def __getattr__(self, name):
        for registry_name in ("_parameters", "_buffers", "_modules"):
            registry = self.__dict__.get(registry_name, {})
            if name in registry:
                return registry[name]
        raise AttributeError(f"{type(self).__name__!r} has no attribute {name!r}")

    def __setattr__(self, name, value):
        parameters = self.__dict__.get("_parameters")
        if isinstance(value, Parameter):
            self._registry("_parameters")
            _name(name)
            if not value.is_leaf:
                raise ValueError("registered parameters must be native leaves")
            self.__dict__.pop(name, None)
            self._buffers.pop(name, None)
            self._modules.pop(name, None)
            self._non_persistent_buffers_set.discard(name)
            self.register_parameter(name, value)
        elif parameters is not None and name in parameters:
            if value is not None:
                raise TypeError("a registered parameter accepts Parameter or None")
            self.register_parameter(name, None)
        elif isinstance(value, Module):
            self._registry("_modules")
            _name(name)
            self._check_child(value)
            self.__dict__.pop(name, None)
            self._buffers.pop(name, None)
            self._non_persistent_buffers_set.discard(name)
            self.add_module(name, value)
        elif name in self.__dict__.get("_modules", {}):
            if value is not None:
                raise TypeError("a registered child accepts Module or None")
            self.add_module(name, None)
        elif name in self.__dict__.get("_buffers", {}):
            self.register_buffer(name, value, name not in self._non_persistent_buffers_set)
        else:
            object.__setattr__(self, name, value)

    def __delattr__(self, name):
        for registry_name in ("_parameters", "_buffers", "_modules"):
            registry = self.__dict__.get(registry_name, {})
            if name in registry:
                del registry[name]
                self.__dict__.get("_non_persistent_buffers_set", set()).discard(name)
                return
        object.__delattr__(self, name)

    def __dir__(self):
        names = set(super().__dir__())
        for registry in ("_parameters", "_buffers", "_modules"):
            names.update(self.__dict__.get(registry, {}))
        return sorted(names)

    def forward(self, *args, **kwargs):
        raise NotImplementedError(f"{type(self).__name__}.forward is not implemented")

    def __call__(self, *args, **kwargs):
        return self.forward(*args, **kwargs)

    def named_children(self):
        seen = set()
        for name, child in self._modules.items():
            if child is not None and id(child) not in seen:
                seen.add(id(child))
                yield name, child

    def children(self):
        for _, child in self.named_children():
            yield child

    def named_modules(self, memo=None, prefix="", remove_duplicate=True):
        _prefix(prefix)
        _flag(remove_duplicate, "remove_duplicate")
        if memo is None:
            memo = set()
        if self in memo:
            return
        if remove_duplicate:
            memo.add(self)
        yield prefix, self
        for name, module in self._modules.items():
            if module is not None:
                child_prefix = prefix + ("." if prefix else "") + name
                yield from module.named_modules(memo, child_prefix, remove_duplicate)

    def modules(self):
        for _, module in self.named_modules():
            yield module

    def _named_members(self, registry, prefix, recurse, remove_duplicate):
        _prefix(prefix)
        _flag(recurse, "recurse")
        _flag(remove_duplicate, "remove_duplicate")
        modules = self.named_modules(prefix=prefix, remove_duplicate=remove_duplicate) \
            if recurse else ((prefix, self),)
        seen = set()
        for path, module in modules:
            for name, value in getattr(module, registry).items():
                if value is None or remove_duplicate and id(value) in seen:
                    continue
                if remove_duplicate:
                    seen.add(id(value))
                yield path + ("." if path else "") + name, value

    def named_parameters(self, prefix="", recurse=True, remove_duplicate=True):
        yield from self._named_members("_parameters", prefix, recurse, remove_duplicate)

    def parameters(self, recurse=True):
        for _, parameter in self.named_parameters(recurse=recurse):
            yield parameter

    def named_buffers(self, prefix="", recurse=True, remove_duplicate=True):
        yield from self._named_members("_buffers", prefix, recurse, remove_duplicate)

    def buffers(self, recurse=True):
        for _, buffer in self.named_buffers(recurse=recurse):
            yield buffer

    def get_submodule(self, target):
        _prefix(target)
        module = self
        for name in target.split(".") if target else ():
            child = getattr(module, name)
            if not isinstance(child, Module):
                raise AttributeError(f"{target!r} does not identify a Module")
            module = child
        return module

    def _get_state(self, target, registry):
        _prefix(target)
        path, _, name = target.rpartition(".")
        module = self.get_submodule(path)
        value = getattr(module, registry).get(name)
        if value is None:
            raise AttributeError(f"{target!r} does not identify registered state")
        return value

    def get_parameter(self, target):
        return self._get_state(target, "_parameters")

    def get_buffer(self, target):
        return self._get_state(target, "_buffers")

    def train(self, mode=True):
        if type(mode) is not bool:
            raise ValueError("training mode must be bool")
        self.training = mode
        for child in self.children():
            child.train(mode)
        return self

    def eval(self):
        return self.train(False)

    def requires_grad_(self, requires_grad=True):
        _flag(requires_grad, "requires_grad")
        for parameter in self.parameters():
            parameter.requires_grad_(requires_grad)
        return self

    def zero_grad(self, set_to_none=True):
        _flag(set_to_none, "set_to_none")
        for parameter in self.parameters():
            if parameter.grad is not None:
                parameter.zero_grad(set_to_none=set_to_none)

    def get_extra_state(self):
        raise RuntimeError("get_extra_state must be implemented by a Module subclass")

    def set_extra_state(self, state):
        raise RuntimeError("set_extra_state must be implemented by a Module subclass")

    def _add_state_hook(self, registry_name, hook):
        if not callable(hook):
            raise TypeError("state hooks must be callable")
        registry = self._registry(registry_name)
        handle = _HookHandle(registry)
        registry[handle.id] = hook
        return handle

    def register_state_dict_pre_hook(self, hook):
        return self._add_state_hook("_state_dict_pre_hooks", hook)

    def register_state_dict_post_hook(self, hook):
        return self._add_state_hook("_state_dict_hooks", hook)

    def register_load_state_dict_pre_hook(self, hook):
        return self._add_state_hook("_load_state_dict_pre_hooks", hook)

    def register_load_state_dict_post_hook(self, hook):
        return self._add_state_hook("_load_state_dict_post_hooks", hook)

    def _save_to_state_dict(self, destination, prefix, keep_vars):
        for name, parameter in self._parameters.items():
            if parameter is not None:
                destination[prefix + name] = parameter if keep_vars else parameter.detach()
        for name, buffer in self._buffers.items():
            if buffer is not None and name not in self._non_persistent_buffers_set:
                destination[prefix + name] = buffer if keep_vars else buffer.detach()
        if type(self).get_extra_state is not Module.get_extra_state:
            destination[prefix + "_extra_state"] = self.get_extra_state()

    def state_dict(self, *args, destination=None, prefix="", keep_vars=False):
        """Export shallow native aliases in exact registered traversal order."""
        if args:
            warnings.warn("Positional args are being deprecated, use kwargs instead. Refer to "
                "https://pytorch.org/docs/main/generated/torch.nn.Module.html#torch.nn.Module.state_dict"
                " for details.", FutureWarning, stacklevel=2)
            if destination is None:
                destination = args[0]
            if len(args) > 1 and prefix == "":
                prefix = args[1]
            if len(args) > 2 and keep_vars is False:
                keep_vars = args[2]
        _prefix(prefix)
        _flag(keep_vars, "keep_vars")
        if destination is None:
            destination = OrderedDict()
            destination._metadata = OrderedDict()
        if not isinstance(destination, MutableMapping):
            raise TypeError("destination must be a mutable mapping")
        local_metadata = {"version": self._version}
        if hasattr(destination, "_metadata"):
            destination._metadata[prefix[:-1]] = local_metadata
        for hook in self._state_dict_pre_hooks.values():
            hook(self, prefix, keep_vars)
        self._save_to_state_dict(destination, prefix, keep_vars)
        for name, module in self._modules.items():
            if module is not None:
                module.state_dict(destination=destination, prefix=prefix + name + ".",
                                  keep_vars=keep_vars)
        for hook in self._state_dict_hooks.values():
            if hook(self, destination, prefix, local_metadata) is not None:
                raise RuntimeError("state_dict post-hook must return None")
        return destination

    def _load_from_state_dict(self, state_dict, prefix, local_metadata, strict,
                              missing_keys, unexpected_keys, error_msgs):
        for hook in self._load_state_dict_pre_hooks.values():
            hook(self, state_dict, prefix, local_metadata, strict,
                 missing_keys, unexpected_keys, error_msgs)
        state = list(self._parameters.items())
        state.extend((name, value) for name, value in self._buffers.items()
                     if name not in self._non_persistent_buffers_set)
        local_state = OrderedDict((name, value) for name, value in state if value is not None)
        assign = local_metadata.get("assign_to_params_buffers", False)
        for name, parameter in local_state.items():
            key = prefix + name
            if key not in state_dict:
                if strict:
                    missing_keys.append(key)
                continue
            incoming = state_dict[key]
            if not isinstance(incoming, Tensor):
                error_msgs.append(f'While copying the parameter named "{key}", '
                    "expected a native Tensor from checkpoint but "
                    f"received {type(incoming)}")
                continue
            temporary = None
            parameter_shape, incoming_shape = parameter.shape, incoming.shape
            # Preserve the pinned Torch legacy scalar checkpoint convention.
            if parameter_shape == () and incoming_shape == (1,):
                temporary = incoming.view(())
                incoming = temporary
                incoming_shape = ()
            if incoming_shape != parameter_shape:
                error_msgs.append(f"size mismatch for {key}: copying a param with shape "
                    f"{incoming_shape} from checkpoint, the shape in current model is "
                    f"{parameter_shape}.")
                if temporary is not None:
                    temporary.close()
                continue
            keep_temporary, primary = False, None
            try:
                if assign:
                    if isinstance(parameter, Parameter):
                        if isinstance(incoming, Parameter):
                            incoming.requires_grad_(parameter.requires_grad)
                        else:
                            incoming = Parameter(incoming, requires_grad=parameter.requires_grad)
                    setattr(self, name, incoming)
                    keep_temporary = incoming is temporary
                else:
                    parameter.copy_(incoming, no_grad=True)
            except Exception as error:
                primary = error
                error_msgs.append(f'While copying the parameter named "{key}", '
                    f"whose dimensions in the model are {parameter_shape} and "
                    f"whose dimensions in the checkpoint are {incoming_shape}, "
                    f"an exception occurred : {error.args}.")
            except BaseException as error:
                primary = error
                raise
            finally:
                if temporary is not None and not keep_temporary:
                    try:
                        temporary.close()
                    except BaseException as cleanup:
                        if primary is not None:
                            primary.add_note("scalar checkpoint alias cleanup also failed: " + repr(cleanup))
                        else:
                            raise
        extra_key = prefix + "_extra_state"
        if type(self).set_extra_state is not Module.set_extra_state:
            if extra_key in state_dict:
                self.set_extra_state(state_dict[extra_key])
            elif strict:
                missing_keys.append(extra_key)
        elif strict and extra_key in state_dict:
            unexpected_keys.append(extra_key)
        if strict:
            for key in state_dict:
                if key.startswith(prefix) and key != extra_key:
                    name = key[len(prefix):].split(".", 1)
                    if len(name) > 1:
                        if name[0] not in self._modules:
                            unexpected_keys.append(key)
                    elif name[0] not in local_state:
                        unexpected_keys.append(key)

    def load_state_dict(self, state_dict, strict=True, assign=False):
        """Load CPU state in registered order, retaining earlier successful writes.

        assign=False preserves destination objects and requires_grad, with all
        dtype conversion and copying in HIA. assign=True retains checkpoint
        properties except that Parameters retain the module's requires_grad.
        """
        if not isinstance(state_dict, Mapping):
            raise TypeError(f"Expected state_dict to be dict-like, got {type(state_dict)}.")
        missing_keys, unexpected_keys, error_msgs = [], [], []
        metadata = getattr(state_dict, "_metadata", None)
        state_dict = OrderedDict(state_dict)
        if metadata is not None:
            state_dict._metadata = metadata

        def load(module, local_state, prefix=""):
            local_metadata = {} if metadata is None else metadata.get(prefix[:-1], {})
            if assign:
                local_metadata["assign_to_params_buffers"] = assign
            module._load_from_state_dict(local_state, prefix, local_metadata, True,
                                         missing_keys, unexpected_keys, error_msgs)
            for name, child in module._modules.items():
                if child is not None:
                    child_prefix = prefix + name + "."
                    child_state = {key: value for key, value in local_state.items()
                                   if key.startswith(child_prefix)}
                    load(child, child_state, child_prefix)
            incompatible = _IncompatibleKeys(missing_keys, unexpected_keys)
            for hook in module._load_state_dict_post_hooks.values():
                if hook(module, incompatible) is not None:
                    raise AssertionError("load_state_dict post-hooks must return None; "
                                         "modify incompatible_keys in place")

        load(self, state_dict)
        del load
        if strict:
            if unexpected_keys:
                error_msgs.insert(0, "Unexpected key(s) in state_dict: "
                    + ", ".join(f'"{key}"' for key in unexpected_keys) + ". ")
            if missing_keys:
                error_msgs.insert(0, "Missing key(s) in state_dict: "
                    + ", ".join(f'"{key}"' for key in missing_keys) + ". ")
        if error_msgs:
            raise RuntimeError(f"Error(s) in loading state_dict for {type(self).__name__}:\n\t"
                               + "\n\t".join(error_msgs))
        return _IncompatibleKeys(missing_keys, unexpected_keys)

    def extra_repr(self):
        return ""

    def __repr__(self):
        detail = self.extra_repr()
        parts = [detail] if detail else []
        for name, child in self._modules.items():
            rendered = repr(child).replace("\n", "\n  ")
            parts.append(f"({name}): {rendered}")
        return type(self).__name__ + ("(\n  " + "\n  ".join(parts) + "\n)" if parts else "()")


class Sequential(Module):
    """Apply registered child modules in insertion order."""

    def __init__(self, *modules):
        super().__init__()
        items = modules[0].items() if len(modules) == 1 and isinstance(modules[0], OrderedDict) \
            else ((str(index), module) for index, module in enumerate(modules))
        for name, module in items:
            if not isinstance(module, Module):
                raise TypeError("Sequential entries must be Modules")
            self.add_module(name, module)

    def __len__(self):
        return len(self._modules)

    def __iter__(self):
        return iter(self._modules.values())

    def __getitem__(self, index):
        items = tuple(self._modules.items())
        if isinstance(index, slice):
            return type(self)(OrderedDict(items[index]))
        return items[operator.index(index)][1]

    def append(self, module):
        if not isinstance(module, Module):
            raise TypeError("Sequential entries must be Modules")
        self.add_module(str(len(self)), module)
        return self

    def forward(self, input):
        for module in self:
            input = module(input)
        return input


class Identity(Module):
    def forward(self, input):
        return input


class ReLU(Module):
    def forward(self, input):
        return input.relu()


class Sigmoid(Module):
    def forward(self, input):
        return input.sigmoid()


class Tanh(Module):
    def forward(self, input):
        return input.tanh()


class MSELoss(Module):
    def __init__(self, reduction="mean"):
        super().__init__()
        if type(reduction) is not str:
            raise TypeError("MSE reduction must be a string")
        if reduction not in ("none", "mean", "sum"):
            raise ValueError("MSE reduction must be 'none', 'mean' or 'sum'")
        self.reduction = reduction

    def forward(self, input, target):
        if not isinstance(input, Tensor) or not isinstance(target, Tensor):
            raise TypeError("MSELoss operands must be native Tensors")
        return input._live().mse_loss(input, target, reduction=self.reduction)


def _linear_new_parameter(runtime, shape, dtype):
    data = runtime.empty(shape, dtype=dtype)
    result = None
    try:
        result = Parameter(data)
        data.close()
        return result
    except BaseException as primary:
        for value in (result, data):
            if value is not None:
                try:
                    value.close()
                except BaseException as cleanup:
                    primary.add_note("Linear Parameter construction cleanup also failed: " + repr(cleanup))
        raise


class Linear(Module):
    """F32 or binary64 affine using native15 and same-Owner typed initialization."""

    __constants__ = ["in_features", "out_features"]

    def __init__(self, in_features, out_features, bias=True, device=None, dtype=None, *, runtime=None):
        owner = _ACTIVE.get() if runtime is None else runtime
        if not isinstance(owner, Runtime):
            raise RuntimeError("Linear requires an explicit or active Runtime")
        owner._check_open()
        if device is not None and device != "cpu":
            raise NotImplementedError("this Linear uses the existing CPU Owner")
        if dtype is not None and dtype is not owner.dtypes.float32 and dtype is not owner.dtypes.float64:
            raise NotImplementedError("this image provides native F32 and Float64 Linear; F16/BF16 remain pending")
        in_features, out_features = operator.index(in_features), operator.index(out_features)
        owner._shape_words((out_features, in_features))
        owner._shape_words((out_features,))
        use_bias = bool(bias)
        super().__init__()
        self.in_features, self.out_features = in_features, out_features
        created = []
        try:
            weight = _linear_new_parameter(owner, (out_features, in_features), dtype)
            created.append(weight)
            self.weight = weight
            if use_bias:
                value = _linear_new_parameter(owner, (out_features,), dtype)
                created.append(value)
                self.bias = value
            else:
                self.register_parameter("bias", None)
            self.reset_parameters()
        except BaseException as primary:
            # Only handles created by this failed constructor are released.
            # Earlier successful native RNG draws are not rolled back or hidden.
            for value in reversed(created):
                try:
                    value.close()
                except BaseException as cleanup:
                    primary.add_note("Linear constructor cleanup also failed: " + repr(cleanup))
            raise

    def reset_parameters(self):
        owner = self.weight._live()
        if self.bias is not None and self.bias._live() is not owner:
            raise ValueError("Linear weight and bias must share one native Owner")
        init.kaiming_uniform_(self.weight, a=math.sqrt(5))
        if self.bias is not None:
            fan_in, unused = init._calculate_fan_in_and_fan_out(self.weight)
            bound = 1 / math.sqrt(fan_in) if fan_in > 0 else 0
            init.uniform_(self.bias, -bound, bound)

    def forward(self, input):
        return self.weight._live().linear(input, self.weight, self.bias)

    def extra_repr(self):
        return f"in_features={self.in_features}, out_features={self.out_features}, bias={self.bias is not None}"
