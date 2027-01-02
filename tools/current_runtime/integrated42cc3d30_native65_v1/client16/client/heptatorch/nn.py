"""Module trees whose parameters, buffers and numerical work live in HIA.

The Python objects provide registration, traversal and train/eval state.  They
do not implement tensor arithmetic or gradients.  A state dictionary is a
shallow mapping of native tensor aliases; use the session lifetime to bound it.
"""
from collections import OrderedDict, namedtuple
from collections.abc import Iterable, Mapping, MutableMapping
from typing import Any
import functools
import operator
import math
import os
import struct
import sys
import warnings
import weakref

from ._native import ProtocolError, reference
from ._hooks import RemovableHandle
from ._tensor import Tensor, TensorSession, _TOKEN, _flag, float32, float64
from . import _functional as functional
sys.modules[__name__ + ".functional"] = functional

__all__ = ['Parameter', 'Module', 'ModuleList', 'ModuleDict', 'ParameterList', 'ParameterDict', 'Sequential', 'Flatten', 'Unflatten', 'Identity', 'ReLU', 'Sigmoid', 'Tanh', 'Tanhshrink', 'MSELoss', 'Linear', 'functional', 'Conv2d']


class Parameter(Tensor):
    """A separately tracked native leaf sharing its input's Storage and Version.

    ``data`` must be a live Tensor in an explicit TensorSession.  Detaching and
    enabling gradients happen in one atomic native request, so a refused leaf
    transition cannot leave a hidden detached allocation behind.
    """

    __slots__ = ()

    def __init__(self, data, requires_grad=True):
        if hasattr(self, "_session"):
            raise RuntimeError("a Parameter cannot be initialized twice")
        if not isinstance(data, Tensor):
            raise TypeError("Parameter data must be a native Tensor")
        requires = _flag(requires_grad, "requires_grad")
        session = data._session
        with session._gate:
            handle = session._handle(data)
            if requires and not data.is_floating_point():
                raise TypeError("only floating-point Parameters can require gradients")
            commands = [(19, handle)]
            if requires:
                commands.append((90, reference(1), 1))
            rows = session.native.request(commands)
            row = rows[0]
            owned = row.value
            if row.payload or not 0 < owned < 1 << 64 or not owned >> 32 \
                    or (owned >> 24) & 255 != 1 or owned in session._tensors \
                    or (requires and (rows[1].value != owned or rows[1].payload)):
                raise ProtocolError("Parameter creation did not return a fresh native Tensor")
            super().__init__(session, owned, _key=_TOKEN)
            self._rankn = data._rankn
            session._tensors[owned] = self

    def __repr__(self):
        state = "released" if self._released or self._session.closed else "live"
        return f"heptatorch.nn.Parameter(handle={self._handle}, {state})"


def _name(name):
    if not isinstance(name, str):
        raise TypeError("registered names must be strings")
    if not name or "." in name:
        raise KeyError("registered names must be nonempty and cannot contain '.'")


def _prefix(prefix):
    if not isinstance(prefix, str):
        raise TypeError("prefix must be a string")


def _forward_unimplemented(self, *input: Any) -> None:
    r"""Define the computation performed at every call.

    Should be overridden by all subclasses.

    .. note::
        Although the recipe for forward pass needs to be defined within
        this function, one should call the :class:`Module` instance afterwards
        instead of this since the former takes care of running the
        registered hooks while the latter silently ignores them.
    """
    raise NotImplementedError(
        f'Module [{type(self).__name__}] is missing the required "forward" function'
    )


class _IncompatibleKeys(namedtuple("IncompatibleKeys", ["missing_keys", "unexpected_keys"])):
    def __repr__(self):
        if not self.missing_keys and not self.unexpected_keys:
            return "<All keys matched successfully>"
        return super().__repr__()

    __str__ = __repr__


class _LoadStateDictPreHook:
    """Keep the optional Module argument weak while preserving hook metadata."""

    def __init__(self, hook, module=None):
        self.hook = hook
        functools.update_wrapper(self, hook)
        self.with_module = module is not None
        if self.with_module:
            self.module = weakref.ref(module)

    def __call__(self, *args, **kwargs):
        if self.with_module:
            module = self.module()
            if module is None:
                raise RuntimeError("You are trying to call the hook of a dead Module!")
            return self.hook(module, *args, **kwargs)
        return self.hook(*args, **kwargs)

    def __getstate__(self):
        state = {"hook": self.hook, "with_module": self.with_module}
        if self.with_module:
            state["module"] = self.module()
        return state

    def __setstate__(self, state):
        self.hook = state["hook"]
        self.with_module = state["with_module"]
        if self.with_module:
            if state["module"] is None:
                raise RuntimeError("You are trying to revive the hook of a dead Module!")
            self.module = weakref.ref(state["module"])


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
        object.__setattr__(self, "_forward_hooks", OrderedDict())
        object.__setattr__(self, "_forward_hooks_with_kwargs", OrderedDict())
        object.__setattr__(self, "_forward_hooks_always_called", OrderedDict())
        object.__setattr__(self, "_forward_pre_hooks", OrderedDict())
        object.__setattr__(self, "_forward_pre_hooks_with_kwargs", OrderedDict())
        object.__setattr__(self, "_state_dict_pre_hooks", OrderedDict())
        object.__setattr__(self, "_state_dict_hooks", OrderedDict())
        object.__setattr__(self, "_load_state_dict_pre_hooks", OrderedDict())
        object.__setattr__(self, "_load_state_dict_post_hooks", OrderedDict())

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
            with tensor._session._gate:
                tensor._session._handle(tensor)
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

    def __getattr__(self, name):
        for registry_name in ("_parameters", "_buffers", "_modules"):
            registry = self.__dict__.get(registry_name, {})
            if name in registry:
                return registry[name]
        raise AttributeError(f"{type(self).__name__!r} has no attribute {name!r}")

    def __setattr__(self, name, value):
        def remove_from(*registries):
            for registry in registries:
                if name in registry:
                    if isinstance(registry, dict):
                        del registry[name]
                    else:
                        registry.discard(name)

        parameters = self.__dict__.get("_parameters")
        if isinstance(value, Parameter):
            if parameters is None:
                raise AttributeError("cannot assign parameters before Module.__init__() call")
            remove_from(self.__dict__, self._buffers, self._modules,
                        self._non_persistent_buffers_set)
            self.register_parameter(name, value)
        elif parameters is not None and name in parameters:
            if value is not None:
                raise TypeError("a registered parameter accepts Parameter or None")
            self.register_parameter(name, value)
        else:
            children = self.__dict__.get("_modules")
            if isinstance(value, Module):
                if children is None:
                    raise AttributeError("cannot assign module before Module.__init__() call")
                self._check_child(value)
                remove_from(self.__dict__, self._parameters, self._buffers,
                            self._non_persistent_buffers_set)
                children[name] = value
            elif children is not None and name in children:
                if value is not None:
                    raise TypeError("a registered child accepts Module or None")
                children[name] = value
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

    forward = _forward_unimplemented

    def __call__(self, *args, **kwargs):
        return self._call_impl(*args, **kwargs)

    def register_forward_pre_hook(self, hook, *, prepend=False, with_kwargs=False):
        handle = RemovableHandle(self._forward_pre_hooks, extra_dict=self._forward_pre_hooks_with_kwargs)
        self._forward_pre_hooks[handle.id] = hook
        if with_kwargs:
            self._forward_pre_hooks_with_kwargs[handle.id] = True
        if prepend:
            self._forward_pre_hooks.move_to_end(handle.id, last=False)
        return handle

    def register_forward_hook(self, hook, *, prepend=False, with_kwargs=False, always_call=False):
        handle = RemovableHandle(self._forward_hooks, extra_dict=[self._forward_hooks_with_kwargs, self._forward_hooks_always_called])
        self._forward_hooks[handle.id] = hook
        if with_kwargs:
            self._forward_hooks_with_kwargs[handle.id] = True
        if always_call:
            self._forward_hooks_always_called[handle.id] = True
        if prepend:
            self._forward_hooks.move_to_end(handle.id, last=False)
        return handle

    def _call_impl(self, *args, **kwargs):
        forward_call = self.forward
        if not (self._forward_hooks or self._forward_pre_hooks):
            return forward_call(*args, **kwargs)
        result = None
        called_always_called_hooks = set()

        def inner():
            nonlocal result, args, kwargs
            if self._forward_pre_hooks:
                for hook_id, hook in (*self._forward_pre_hooks.items(),):
                    if hook_id in self._forward_pre_hooks_with_kwargs:
                        args_kwargs_result = hook(self, args, kwargs)
                        if args_kwargs_result is not None:
                            if isinstance(args_kwargs_result, tuple) and len(args_kwargs_result) == 2:
                                args, kwargs = args_kwargs_result
                            else:
                                raise RuntimeError(f'forward pre-hook must return None or a tuple of (new_args, new_kwargs), but got {args_kwargs_result}.')
                    else:
                        args_result = hook(self, args)
                        if args_result is not None:
                            if not isinstance(args_result, tuple):
                                args_result = (args_result,)
                            args = args_result
            result = forward_call(*args, **kwargs)
            if self._forward_hooks:
                for hook_id, hook in (*self._forward_hooks.items(),):
                    if hook_id in self._forward_hooks_always_called:
                        called_always_called_hooks.add(hook_id)
                    if hook_id in self._forward_hooks_with_kwargs:
                        hook_result = hook(self, args, kwargs, result)
                    else:
                        hook_result = hook(self, args, result)
                    if hook_result is not None:
                        result = hook_result
            return result
        try:
            return inner()
        except Exception:
            for hook_id, hook in self._forward_hooks.items():
                if hook_id in self._forward_hooks_always_called and hook_id not in called_always_called_hooks:
                    try:
                        if hook_id in self._forward_hooks_with_kwargs:
                            hook_result = hook(self, args, kwargs, result)
                        else:
                            hook_result = hook(self, args, result)
                        if hook_result is not None:
                            result = hook_result
                    except Exception as e:
                        warnings.warn(f'module forward hook with ``always_call=True`` raised an exception that was silenced as another error was raised in forward: {str(e)}', stacklevel=2)
                        continue
            raise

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

    def register_module(self, name, module):
        self.add_module(name, module)

    def _get_name(self):
        return self.__class__.__name__

    def set_submodule(self, target, module, strict=False):
        if target == '':
            raise ValueError('Cannot set the submodule without a target name!')
        atoms = target.split('.')
        if not isinstance(module, Module):
            raise ValueError('`' + 'module' + f'` is not an nn.Module, found {type(module)}')
        if len(atoms) == 1:
            parent = self
        else:
            parent_key = '.'.join(atoms[:-1])
            parent = self.get_submodule(parent_key)
        if strict and (not hasattr(parent, atoms[-1])):
            raise AttributeError(parent._get_name() + ' has no attribute `' + atoms[-1] + '`')
        if hasattr(parent, atoms[-1]):
            mod = getattr(parent, atoms[-1])
            if not isinstance(mod, Module):
                raise AttributeError('`' + atoms[-1] + '` is not an nn.Module')
        setattr(parent, atoms[-1], module)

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

    def apply(self, fn):
        """Apply a callback to each child recursively, then to this module."""
        for module in self.children():
            module.apply(fn)
        fn(self)
        return self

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
        if getattr(self, "_is_replica", False):
            warnings.warn(
                "Calling .zero_grad() from a module created with nn.DataParallel() has no effect. "
                "The parameters are copied (in a differentiable manner) from the original module. "
                "This means they are not leaf nodes in autograd and so don't accumulate gradients. "
                "If you need gradients in your forward method, consider using autograd.grad instead.",
                stacklevel=2,
            )
        for parameter in self.parameters():
            if parameter.grad is not None:
                parameter.zero_grad(set_to_none=bool(set_to_none))

    def register_state_dict_pre_hook(self, hook):
        """Call ``hook(module, prefix, keep_vars)`` before saving local state."""
        handle = RemovableHandle(self._state_dict_pre_hooks)
        self._state_dict_pre_hooks[handle.id] = hook
        return handle

    def register_state_dict_post_hook(self, hook):
        """Let a hook edit the state mapping after this module and its children."""
        hook._from_public_api = True
        handle = RemovableHandle(self._state_dict_hooks)
        self._state_dict_hooks[handle.id] = hook
        return handle

    def _register_state_dict_hook(self, hook):
        if getattr(hook, "_from_public_api", False):
            raise RuntimeError(
                "Cannot register the same function as the state dict post hook that was "
                "previously registered via register_state_dict_post_hook")
        handle = RemovableHandle(self._state_dict_hooks)
        self._state_dict_hooks[handle.id] = hook
        return handle

    def _register_load_state_dict_pre_hook(self, hook, with_module=False):
        handle = RemovableHandle(self._load_state_dict_pre_hooks)
        self._load_state_dict_pre_hooks[handle.id] = _LoadStateDictPreHook(
            hook, self if with_module else None)
        return handle

    def register_load_state_dict_pre_hook(self, hook):
        """Run a checkpoint migration hook before copying this module's state."""
        return self._register_load_state_dict_pre_hook(hook, with_module=True)

    def register_load_state_dict_post_hook(self, hook):
        """Call ``hook(module, incompatible_keys)`` after loading descendants."""
        handle = RemovableHandle(self._load_state_dict_post_hooks)
        self._load_state_dict_post_hooks[handle.id] = hook
        return handle

    def get_extra_state(self):
        """Override with ``set_extra_state`` to include custom checkpoint state."""
        raise RuntimeError(
            "Reached a code path in Module.get_extra_state() that should never be called. "
            "Please file an issue at https://github.com/pytorch/pytorch/issues/new?template=bug-report.yml "
            "to report this bug.")

    def set_extra_state(self, state):
        """Restore custom state supplied by a subclass's ``get_extra_state``."""
        raise RuntimeError(
            "Reached a code path in Module.set_extra_state() that should never be called. "
            "Please file an issue at https://github.com/pytorch/pytorch/issues/new?template=bug-report.yml "
            "to report this bug.")

    def _save_to_state_dict(self, destination, prefix, keep_vars):
        """Save this module's native aliases and optional non-Tensor state."""
        for name, parameter in self._parameters.items():
            if parameter is not None:
                destination[prefix + name] = parameter if keep_vars else parameter.detach()
        for name, buffer in self._buffers.items():
            if buffer is not None and name not in self._non_persistent_buffers_set:
                destination[prefix + name] = buffer if keep_vars else buffer.detach()
        if getattr(type(self), "get_extra_state", Module.get_extra_state) is not Module.get_extra_state:
            destination[prefix + "_extra_state"] = self.get_extra_state()

    def state_dict(self, destination=None, prefix="", keep_vars=False):
        """Save a module tree with native Tensor aliases and checkpoint hooks.

        Detached values share Storage and Version with registered state;
        ``keep_vars=True`` returns those registered objects directly. Hooks
        and subclass overrides observe the recursive insertion order, so a
        later failure preserves state already placed in a caller's mapping.
        The TensorSession continues to own every exported native handle.
        """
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
        for name, child in self._modules.items():
            if child is not None:
                child.state_dict(destination=destination, prefix=prefix + name + ".",
                                 keep_vars=keep_vars)
        for hook in self._state_dict_hooks.values():
            result = hook(self, destination, prefix, local_metadata)
            if getattr(hook, "_from_public_api", False):
                if result is not None:
                    raise RuntimeError("state_dict post-hook must return None")
            elif result is not None:
                destination = result
        return destination

    def _load_from_state_dict(self, state_dict, prefix, local_metadata, strict,
                              missing_keys, unexpected_keys, error_msgs):
        """Load this module's ordinary native parameters and persistent buffers."""
        for hook in self._load_state_dict_pre_hooks.values():
            hook(state_dict, prefix, local_metadata, strict,
                 missing_keys, unexpected_keys, error_msgs)
        assign_to_params_buffers = local_metadata.get("assign_to_params_buffers", False)
        persistent_buffers = {
            name: value for name, value in self._buffers.items()
            if name not in self._non_persistent_buffers_set
        }
        local_state = {
            name: value
            for name, value in list(self._parameters.items()) + list(persistent_buffers.items())
            if value is not None
        }
        for name, parameter in local_state.items():
            key = prefix + name
            if key in state_dict:
                source = state_dict[key]
                if not isinstance(source, Tensor):
                    error_msgs.append(
                        f'While copying the parameter named "{key}", '
                        "expected torch.Tensor or Tensor-like object from checkpoint but "
                        f"received {type(source)}"
                    )
                    continue
                temporary = None
                created_parameter = None
                try:
                    # Preserve the upstream scalar checkpoint compatibility
                    # rule using a native alias, never a host-readback tensor.
                    if len(parameter.shape) == 0 and len(source.shape) == 1 and source.shape[0] == 1:
                        temporary = source.select(0, 0)
                        source = temporary
                    if source.shape != parameter.shape:
                        error_msgs.append(
                            f"size mismatch for {key}: copying a param with shape torch.Size({list(source.shape)}) from checkpoint, "
                            f"the shape in current model is torch.Size({list(parameter.shape)})."
                        )
                        continue
                    try:
                        if assign_to_params_buffers:
                            from ._grad_mode import no_grad
                            with no_grad():
                                replacement = source
                                if isinstance(parameter, Parameter):
                                    requires = parameter.requires_grad
                                    if isinstance(source, Parameter):
                                        source.requires_grad_(requires)
                                    else:
                                        created_parameter = Parameter(
                                            source, requires_grad=requires)
                                        replacement = created_parameter
                                setattr(self, name, replacement)
                        else:
                            parameter._copy_state_no_grad_(source)
                    except Exception as error:
                        error_msgs.append(
                            f'While copying the parameter named "{key}", '
                            f"whose dimensions in the model are torch.Size({list(parameter.shape)}) and "
                            f"whose dimensions in the checkpoint are torch.Size({list(source.shape)}), "
                            f"an exception occurred : {error.args}."
                        )
                finally:
                    # A scalar checkpoint buffer can retain the selected
                    # native alias itself. Parameter wrapping owns a separate
                    # alias, so its temporary selection is released here.
                    for owned in (created_parameter, temporary):
                        if owned is not None and not owned._released and not owned._session.closed \
                                and self._parameters.get(name) is not owned \
                                and self._buffers.get(name) is not owned:
                            owned.release()
            elif strict:
                missing_keys.append(key)

        extra_state_key = prefix + "_extra_state"
        if getattr(type(self), "set_extra_state", Module.set_extra_state) is not Module.set_extra_state:
            if extra_state_key in state_dict:
                self.set_extra_state(state_dict[extra_state_key])
            elif strict:
                missing_keys.append(extra_state_key)
        elif strict and extra_state_key in state_dict:
            unexpected_keys.append(extra_state_key)
        if strict:
            for key in state_dict:
                if key.startswith(prefix) and key != extra_state_key:
                    input_name = key[len(prefix):].split(".", 1)
                    if len(input_name) > 1:
                        if input_name[0] not in self._modules:
                            unexpected_keys.append(key)
                    elif input_name[0] not in local_state:
                        unexpected_keys.append(key)

    def load_state_dict(self, state_dict, strict=True, assign=False):
        """Load an ordinary checkpoint through native Tensor ownership.

        Default loading preserves registered objects and their gradients. Its
        native copy accepts equal-shape F32/F64 tensors with rank at most four
        and at most 256 elements in one TensorSession. Targets are contiguous
        leaves; sources may use admitted strided layouts.

        With assign=True, Parameters and persistent buffers are replaced by
        checkpoint objects or native aliases. Parameter requires_grad comes
        from the registered target. Ordinary checkpoint Tensors receive a
        detached native Parameter wrapper sharing Storage and Version; an
        existing Parameter object is reused. Buffers retain checkpoint object
        identity. Native validation and explicit TensorSession lifetimes apply.
        A later error preserves successful replacements made by earlier keys.
        Lazy, meta, device conversion and Tensor subclass dispatch are outside
        this ordinary CPU interface.
        """
        if not isinstance(state_dict, Mapping):
            raise TypeError(f"Expected state_dict to be dict-like, got {type(state_dict)}.")
        missing_keys, unexpected_keys, error_msgs = [], [], []
        metadata = getattr(state_dict, "_metadata", None)
        state_dict = OrderedDict(state_dict)
        if metadata is not None:
            state_dict._metadata = metadata

        def load(module, local_state_dict, prefix=""):
            local_metadata = {} if metadata is None else metadata.get(prefix[:-1], {})
            if assign:
                local_metadata["assign_to_params_buffers"] = assign
            module._load_from_state_dict(local_state_dict, prefix, local_metadata, True,
                                         missing_keys, unexpected_keys, error_msgs)
            for name, child in module._modules.items():
                if child is not None:
                    child_prefix = prefix + name + "."
                    child_state_dict = {
                        key: value for key, value in local_state_dict.items()
                        if key.startswith(child_prefix)
                    }
                    load(child, child_state_dict, child_prefix)
            incompatible_keys = _IncompatibleKeys(missing_keys, unexpected_keys)
            for hook in module._load_state_dict_post_hooks.values():
                result = hook(module, incompatible_keys)
                if result is not None:
                    raise AssertionError(
                        "Hooks registered with ``register_load_state_dict_post_hook`` are not "
                        "expected to return new values, if incompatible_keys need to be modified, "
                        "it should be done inplace.")

        load(self, state_dict)
        del load
        if strict:
            if unexpected_keys:
                error_msgs.insert(0, "Unexpected key(s) in state_dict: {}. ".format(
                    ", ".join(f'"{key}"' for key in unexpected_keys)))
            if missing_keys:
                error_msgs.insert(0, "Missing key(s) in state_dict: {}. ".format(
                    ", ".join(f'"{key}"' for key in missing_keys)))
        if error_msgs:
            raise RuntimeError("Error(s) in loading state_dict for {}:\n\t{}".format(
                self.__class__.__name__, "\n\t".join(error_msgs)))
        return _IncompatibleKeys(missing_keys, unexpected_keys)


    def extra_repr(self):
        return ""

    def __repr__(self):
        detail = self.extra_repr()
        extra = detail.split("\n") if detail else []
        children = []
        for name, child in self._modules.items():
            rendered = repr(child).replace("\n", "\n  ")
            children.append(f"({name}): {rendered}")
        if len(extra) == 1 and not children:
            return type(self).__name__ + "(" + extra[0] + ")"
        parts = extra + children
        return type(self).__name__ + ("(\n  " + "\n  ".join(parts) + "\n)" if parts else "()")


class ModuleList(Module):
    """Register an ordered collection of child modules.

    Indexing and slicing share the existing child objects.  Registration keeps
    the acyclic Module contract; numerical work still belongs to each child's
    native HIA tensor operations.
    """

    def __init__(self, modules=None):
        super().__init__()
        if modules is not None:
            self.extend(modules)

    def _index_key(self, index):
        index = operator.index(index)
        if not -len(self) <= index < len(self):
            raise IndexError(f"index {index} is out of range")
        return str(index + len(self) if index < 0 else index)

    def __getitem__(self, index):
        if isinstance(index, slice):
            return type(self)(tuple(self._modules.values())[index])
        return self._modules[self._index_key(index)]

    def __setitem__(self, index, module):
        setattr(self, self._index_key(index), module)

    def __delitem__(self, index):
        keys = tuple(str(i) for i in range(len(self))[index]) \
            if isinstance(index, slice) else (self._index_key(index),)
        for key in keys:
            delattr(self, key)
        self._modules = OrderedDict((str(i), child)
                                    for i, child in enumerate(self._modules.values()))

    def __len__(self):
        return len(self._modules)

    def __iter__(self):
        return iter(self._modules.values())

    def append(self, module):
        self.add_module(str(len(self)), module)
        return self

    def extend(self, modules):
        if not isinstance(modules, Iterable):
            raise TypeError("ModuleList.extend requires an iterable")
        offset = len(self)
        for i, module in enumerate(modules):
            self.add_module(str(offset + i), module)
        return self

    def insert(self, index, module):
        self._check_child(module)
        for slot in range(len(self._modules), index, -1):
            self._modules[str(slot)] = self._modules[str(slot - 1)]
        self._modules[str(index)] = module

    def pop(self, index):
        module = self[index]
        del self[index]
        return module

    def __iadd__(self, modules):
        return self.extend(modules)

    def __add__(self, modules):
        result = ModuleList()
        for module in self:
            result.add_module(str(len(result)), module)
        for module in modules:
            result.add_module(str(len(result)), module)
        return result

    def __dir__(self):
        return [name for name in super().__dir__() if not name.isdigit()]

    def __repr__(self):
        rendered = [repr(module) for module in self]
        if not rendered:
            return type(self).__name__ + "()"
        groups = []
        start = 0
        for end in range(1, len(rendered) + 1):
            if end < len(rendered) and rendered[end] == rendered[start]:
                continue
            label = f"({start}): " if end == start + 1 \
                else f"({start}-{end - 1}): {end - start} x "
            groups.append((label + rendered[start]).replace("\n", "\n  "))
            start = end
        return type(self).__name__ + "(\n  " + "\n  ".join(groups) + "\n)"


class ModuleDict(Module):
    """Register named child modules in insertion order.

    Updates retain their successful prefix when a later entry is invalid.
    Keys, items and values are live views of the child registry.  Shared
    children are supported; registration keeps Module's acyclic contract.
    """

    def __init__(self, modules=None):
        super().__init__()
        if modules is not None:
            self.update(modules)

    def __getitem__(self, key):
        return self._modules[key]

    def __setitem__(self, key, module):
        if module is not None and not isinstance(module, Module):
            raise TypeError("child modules must be Module objects or None")
        self.add_module(key, module)

    def __delitem__(self, key):
        del self._modules[key]

    def __len__(self):
        return len(self._modules)

    def __iter__(self):
        return iter(self._modules)

    def __contains__(self, key):
        return key in self._modules

    def clear(self):
        self._modules.clear()

    def pop(self, key):
        module = self[key]
        del self[key]
        return module

    def keys(self):
        return self._modules.keys()

    def items(self):
        return self._modules.items()

    def values(self):
        return self._modules.values()

    def update(self, modules):
        if not isinstance(modules, Iterable):
            raise TypeError("ModuleDict.update requires an iterable of key/value pairs")
        if isinstance(modules, (OrderedDict, ModuleDict, Mapping)):
            for key, module in modules.items():
                self[key] = module
        else:
            for index, pair in enumerate(modules):
                if not isinstance(pair, Iterable):
                    raise TypeError(f"ModuleDict update element #{index} is not iterable")
                if len(pair) != 2:
                    raise ValueError(f"ModuleDict update sequence element #{index} has length {len(pair)}; 2 is required")
                self[pair[0]] = pair[1]

    def __dir__(self):
        return [name for name in super().__dir__() if not name[0].isdigit()]


def _parameter_container_extra(items, dictionary):
    lines = []
    tensor_names = {"float32": "FloatTensor", "float64": "DoubleTensor", "int64": "LongTensor",
                    "bool": "BoolTensor", "complex64": "ComplexFloatTensor", "complex128": "ComplexDoubleTensor"}
    for key, value in items:
        if isinstance(value, Tensor):
            dtype = value.dtype.name
            name = "torch." + (tensor_names[dtype] if dictionary else dtype)
            shape = "x".join(str(size) for size in value.size())
            kind = "Parameter" if isinstance(value, Parameter) else "Tensor"
            detail = f"{kind} containing: [{name} of size {shape}]"
        else:
            detail = "Object of type: " + type(value).__name__
        lines.append(f"  ({key}): {detail}")
    return "\n".join(lines)


def _parameter_container_repr(module):
    extra = module.extra_repr()
    extra_lines = extra.split("\n") if extra else []
    children = ["(" + name + "): " + repr(child).replace("\n", "\n  ")
                for name, child in module._modules.items()]
    lines = extra_lines + children
    result = type(module).__name__ + "("
    if lines:
        result += extra_lines[0] if len(extra_lines) == 1 and not children \
            else "\n  " + "\n  ".join(lines) + "\n"
    return result + ")"


class ParameterList(Module):
    """An indexed registry that converts native Tensors into Parameters.

    Ordinary objects are retained as ordinary attributes. Append increases
    the size before conversion and registration. Slices share entries.
    """

    def __init__(self, values=None):
        super().__init__()
        self._size = 0
        if values is not None:
            self += values

    def _get_abs_string_index(self, index):
        index = operator.index(index)
        if not -len(self) <= index < len(self):
            raise IndexError(f"index {index} is out of range")
        if index < 0:
            index += len(self)
        return str(index)

    def __getitem__(self, index):
        if isinstance(index, slice):
            start, stop, step = index.indices(len(self))
            result = self.__class__()
            for position in range(start, stop, step):
                result.append(self[position])
            return result
        return getattr(self, self._get_abs_string_index(index))

    def __setitem__(self, index, value):
        name = self._get_abs_string_index(index)
        if isinstance(value, Tensor) and not isinstance(value, Parameter):
            value = Parameter(value)
        return setattr(self, name, value)

    def __len__(self):
        return self._size

    def __iter__(self):
        return iter(self[index] for index in range(len(self)))

    def __iadd__(self, values):
        return self.extend(values)

    def __dir__(self):
        return [name for name in super().__dir__() if not name[0].isdigit()]

    def append(self, value):
        index = len(self)
        self._size += 1
        self[index] = value
        return self

    def extend(self, values):
        if not isinstance(values, Iterable) or isinstance(values, Tensor):
            raise TypeError("ParameterList.extend should be called with an iterable, but got " + type(values).__name__)
        for value in values:
            self.append(value)
        return self

    def extra_repr(self):
        return _parameter_container_extra(enumerate(self), False)

    def __repr__(self):
        return _parameter_container_repr(self)

    def __call__(self, *args, **kwargs):
        raise RuntimeError("ParameterList should not be called.")


class ParameterDict(Module):
    """An ordered named registry with Tensor-to-Parameter conversion.

    Plain mappings are merged in sorted key order. Ordered mappings and pair
    iterables retain their order. Keys are recorded before value validation.
    """

    def __init__(self, parameters=None):
        super().__init__()
        self._keys = {}
        if parameters is not None:
            self.update(parameters)

    def _key_to_attr(self, key):
        if not isinstance(key, str):
            raise TypeError("Index given to ParameterDict cannot be used as a key as it is "
                            f"not a string (type is '{type(key).__name__}'). Open an issue on "
                            "github if you need non-string keys.")
        return key

    def __getitem__(self, key):
        return getattr(self, self._key_to_attr(key))

    def __setitem__(self, key, value):
        self._keys[key] = None
        name = self._key_to_attr(key)
        if isinstance(value, Tensor) and not isinstance(value, Parameter):
            value = Parameter(value)
        setattr(self, name, value)

    def __delitem__(self, key):
        del self._keys[key]
        delattr(self, self._key_to_attr(key))

    def __len__(self):
        return len(self._keys)

    def __iter__(self):
        return iter(self._keys)

    def __reversed__(self):
        return reversed(self._keys)

    def __contains__(self, key):
        return key in self._keys

    def copy(self):
        return ParameterDict(OrderedDict((key, self[key]) for key in self._keys))

    def setdefault(self, key, default=None):
        if key not in self:
            self[key] = default
        return self[key]

    def clear(self):
        for key in self._keys.copy():
            del self[key]

    def pop(self, key):
        value = self[key]
        del self[key]
        return value

    def popitem(self):
        key, _ = self._keys.popitem()
        self._keys[key] = None
        value = self[key]
        del self[key]
        return key, value

    def get(self, key, default=None):
        return self[key] if key in self else default

    def fromkeys(self, keys, default=None):
        return ParameterDict((key, default) for key in keys)

    def keys(self):
        return self._keys.keys()

    def items(self):
        return ((key, self[key]) for key in self._keys)

    def values(self):
        return (self[key] for key in self._keys)

    def update(self, parameters):
        if not isinstance(parameters, Iterable):
            raise TypeError("ParametersDict.update should be called with an iterable of key/value pairs, but got "
                            + type(parameters).__name__)
        if isinstance(parameters, (OrderedDict, ParameterDict)):
            for key, value in parameters.items():
                self[key] = value
        elif isinstance(parameters, Mapping):
            for key, value in sorted(parameters.items()):
                self[key] = value
        else:
            for index, pair in enumerate(parameters):
                if not isinstance(pair, Iterable):
                    raise TypeError("ParameterDict update sequence element "
                                    f"#{index} should be Iterable; is{type(pair).__name__}")
                if len(pair) != 2:
                    raise ValueError(f"ParameterDict update sequence element #{index} has length {len(pair)}; 2 is required")
                self[pair[0]] = pair[1]

    def extra_repr(self):
        return _parameter_container_extra(self.items(), True)

    def __repr__(self):
        return _parameter_container_repr(self)

    def __dir__(self):
        return [name for name in super().__dir__() if not name[0].isdigit()]

    def __call__(self, input):
        raise RuntimeError("ParameterDict should not be called.")

    def __or__(self, other):
        result = self.copy()
        result.update(other)
        return result

    def __ror__(self, other):
        result = other.copy()
        result.update(self)
        return result

    def __ior__(self, other):
        self.update(other)
        return self


def _linear_native_generator(session):
    """Keep one native default RNG object per explicit TensorSession."""
    handle = getattr(session, "_nn_default_generator", None)
    if handle is None:
        seed = int.from_bytes(os.urandom(8), "little")
        row = session.native.command(60, seed)
        handle = row.value
        if row.payload or not 0 < handle < 1 << 64 or not handle >> 32 \
                or (handle >> 24) & 255 != 7:
            raise ProtocolError("native generator creation returned an invalid handle")
        session._nn_default_generator = handle
    return handle


def _linear_uniform(parameter, lower, upper):
    session = parameter._session
    with session._gate:
        handle = session._handle(parameter)
        generator = _linear_native_generator(session)
        word_format, value_format = ("<Q", "<d") if parameter.dtype == float64 else ("<I", "<f")
        lower_word = struct.unpack(word_format, struct.pack(value_format, lower))[0]
        upper_word = struct.unpack(word_format, struct.pack(value_format, upper))[0]
        row = session.native.command(68, handle, generator, lower_word, upper_word, 1)
        if row.value != handle or row.payload:
            raise ProtocolError("native uniform initialization changed the Tensor handle")


def _linear_parameter(session, shape, dtype):
    data = session.zeros(shape, dtype=dtype)
    try:
        return Parameter(data)
    finally:
        data.release()


class Linear(Module):
    """F32/F64 affine layer using native initialization, forward, and gradients.

    An explicit ``session`` owns the native parameters and default RNG.
    Runtime limits and supported graph domains are checked by HIA.
    """

    __constants__ = ["in_features", "out_features"]

    def __init__(self, in_features, out_features, bias=True, device=None,
                 dtype=None, *, session):
        super().__init__()
        self.in_features = in_features
        self.out_features = out_features
        if not isinstance(session, TensorSession):
            raise TypeError("Linear requires an explicit TensorSession")
        if device not in (None, "cpu"):
            raise ValueError("this native Linear implementation exposes CPU parameters")
        if dtype not in (None, float32, float64):
            raise NotImplementedError("native Linear initialization supports float32 and float64")
        dtype = float32 if dtype is None else dtype
        dimensions = (operator.index(out_features), operator.index(in_features))
        if min(dimensions) < 0:
            raise RuntimeError("Linear cannot create a Tensor with a negative dimension")
        if max(dimensions) > 262144 or math.prod(dimensions) > 1000000:
            raise ValueError("Linear parameters exceed the native uniform initialization bound")
        self._linear_session = session
        created = []
        try:
            weight = _linear_parameter(session, dimensions, dtype)
            created.append(weight)
            self.weight = weight
            if bias:
                bias_parameter = _linear_parameter(session, (dimensions[0],), dtype)
                created.append(bias_parameter)
                self.bias = bias_parameter
            else:
                self.register_parameter("bias", None)
            self.reset_parameters()
        except BaseException:
            for parameter in reversed(created):
                if not parameter._released and not session.closed:
                    parameter.release()
            raise

    def reset_parameters(self):
        weight = self.weight
        shape = weight.shape
        if 0 in shape:
            warnings.warn("Initializing zero-element tensors is a no-op", stacklevel=2)
        else:
            if len(shape) < 2:
                raise ValueError("Fan in and fan out can not be computed for tensor with fewer than 2 dimensions")
            fan_in = shape[1] * math.prod(shape[2:])
            slope = math.sqrt(5)
            gain = math.sqrt(2.0 / (1 + slope ** 2))
            bound = math.sqrt(3.0) * (gain / math.sqrt(fan_in))
            _linear_uniform(weight, -bound, bound)
        if self.bias is not None:
            if len(shape) < 2:
                raise ValueError("Fan in and fan out can not be computed for tensor with fewer than 2 dimensions")
            fan_in = shape[1] * math.prod(shape[2:])
            bound = 1 / math.sqrt(fan_in) if fan_in > 0 else 0
            _linear_uniform(self.bias, -bound, bound)

    def forward(self, input):
        return functional.linear(input, self.weight, self.bias)

    def extra_repr(self):
        return f"in_features={self.in_features}, out_features={self.out_features}, bias={self.bias is not None}"

    def __repr__(self):
        return _parameter_container_repr(self)


class Sequential(Module):
    """Apply registered child modules in insertion order."""

    def __init__(self, *modules):
        super().__init__()
        items = modules[0].items() if len(modules) == 1 and isinstance(modules[0], OrderedDict) \
            else ((str(index), module) for index, module in enumerate(modules))
        for name, module in items:
            self.add_module(name, module)

    def _get_item_by_idx(self, iterator, index):
        index = operator.index(index)
        size = len(self)
        if not -size <= index < size:
            raise IndexError(f"index {index} is out of range")
        return tuple(iterator)[index % size]

    def __len__(self):
        return len(self._modules)

    def __iter__(self):
        return iter(self._modules.values())

    def __getitem__(self, index):
        if isinstance(index, slice):
            return type(self)(OrderedDict(list(self._modules.items())[index]))
        return self._get_item_by_idx(self._modules.values(), index)

    def __setitem__(self, index, module):
        name = self._get_item_by_idx(self._modules.keys(), index)
        setattr(self, name, module)

    def __delitem__(self, index):
        names = list(self._modules)[index] if isinstance(index, slice) \
            else [self._get_item_by_idx(self._modules.keys(), index)]
        for name in names:
            delattr(self, name)
        self._modules = OrderedDict((str(i), module) for i, module in enumerate(self._modules.values()))

    def append(self, module):
        self.add_module(str(len(self)), module)
        return self

    def insert(self, index, module):
        if not isinstance(module, Module):
            raise AssertionError(f"module should be of type: {Module}")
        self._check_child(module)
        size = len(self)
        if not -size <= index <= size:
            raise IndexError(f"Index out of range: {index}")
        if index < 0:
            index += size
        for i in range(size, index, -1):
            self._modules[str(i)] = self._modules[str(i - 1)]
        self._modules[str(index)] = module
        return self

    def extend(self, modules):
        for module in modules:
            self.append(module)
        return self

    def pop(self, index):
        result = self[index]
        del self[index]
        return result

    def __add__(self, other):
        if not isinstance(other, Sequential):
            raise ValueError(f"add operator supports only objects of Sequential class, but {type(other)} is given.")
        result = Sequential()
        result.extend(self)
        result.extend(other)
        return result

    def __iadd__(self, other):
        if not isinstance(other, Sequential):
            raise ValueError(f"add operator supports only objects of Sequential class, but {type(other)} is given.")
        offset = len(self)
        for index, module in enumerate(other):
            self.add_module(str(offset + index), module)
        return self

    def __mul__(self, factor):
        if not isinstance(factor, int):
            raise TypeError(f"unsupported operand type(s) for *: {type(self)} and {type(factor)}")
        if factor <= 0:
            raise ValueError(f"Non-positive multiplication factor {factor} for {type(self)}")
        result = Sequential()
        for _ in range(factor):
            result.extend(self)
        return result

    def __rmul__(self, factor):
        return self.__mul__(factor)

    def __imul__(self, factor):
        if not isinstance(factor, int):
            raise TypeError(f"unsupported operand type(s) for *: {type(self)} and {type(factor)}")
        if factor <= 0:
            raise ValueError(f"Non-positive multiplication factor {factor} for {type(self)}")
        size = len(self)
        for repeat in range(1, factor):
            for index in range(size):
                self.add_module(str(repeat * size + index), self._modules[str(index)])
        return self

    def __dir__(self):
        return [name for name in super().__dir__() if not name.isdigit()]

    def forward(self, input):
        for module in self:
            input = module(input)
        return input


class Flatten(Module):
    """Collapse an axis range through the native Tensor view/copy rules."""

    __constants__ = ["start_dim", "end_dim"]

    def __init__(self, start_dim=1, end_dim=-1):
        super().__init__()
        self.start_dim = start_dim
        self.end_dim = end_dim

    def forward(self, input):
        return input.flatten(self.start_dim, self.end_dim)

    def extra_repr(self):
        return f"start_dim={self.start_dim}, end_dim={self.end_dim}"

    def __repr__(self):
        return _parameter_container_repr(self)


class Unflatten(Module):
    """Split one axis while retaining native storage and autograd ownership."""

    __constants__ = ["dim", "unflattened_size"]

    def __init__(self, dim, unflattened_size):
        super().__init__()
        self._require_tuple_int(unflattened_size)
        self.dim = dim
        self.unflattened_size = unflattened_size

    def _require_tuple_int(self, input):
        if isinstance(input, (tuple, list)):
            for idx, elem in enumerate(input):
                if not isinstance(elem, int):
                    raise TypeError(
                        "unflattened_size must be tuple of ints, "
                        + f"but found element of type {type(elem).__name__} at pos {idx}"
                    )
            return
        raise TypeError(
            f"unflattened_size must be a tuple of ints, but found type {type(input).__name__}"
        )

    def forward(self, input):
        return input.unflatten(self.dim, self.unflattened_size)

    def extra_repr(self):
        return f"dim={self.dim}, unflattened_size={self.unflattened_size}"

    def __repr__(self):
        return _parameter_container_repr(self)


class Identity(Module):
    def __init__(self, *args, **kwargs):
        super().__init__()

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
    def __init__(self, size_average=None, reduce=None, reduction="mean"):
        super().__init__()
        if size_average is not None or reduce is not None:
            self.reduction = functional._mse_legacy_reduction(size_average, reduce)
        else:
            self.reduction = reduction

    def forward(self, input, target):
        return functional.mse_loss(input, target, reduction=self.reduction)


class L1Loss(Module):
    __constants__ = ["reduction"]

    def __init__(self, size_average=None, reduce=None, reduction="mean"):
        super().__init__()
        if size_average is not None or reduce is not None:
            self.reduction = functional._mse_legacy_reduction(size_average, reduce)
        else:
            self.reduction = reduction

    def forward(self, input, target):
        return functional.l1_loss(input, target, reduction=self.reduction)


class Tanhshrink(Module):
    """Apply the native F32 Tanhshrink operation."""

    def __init__(self):
        super().__init__()

    def forward(self, input):
        return functional.tanhshrink(input)


class Softsign(Module):
    """Apply the native Softsign activation to an owned tensor."""

    def forward(self, input):
        return functional.softsign(input)


__all__ += ["L1Loss", "Softsign"]


class Hardshrink(Module):
    """Apply native F32 Hardshrink to an owned tensor."""

    __constants__ = ["lambd"]

    def __init__(self, lambd=0.5):
        super().__init__()
        self.lambd = lambd

    def forward(self, input):
        return functional.hardshrink(input, self.lambd)

    def extra_repr(self):
        return f"{self.lambd}"

    def __repr__(self):
        if self._modules:
            return super().__repr__()
        return f"{self._get_name()}({self.extra_repr()})"


class Softshrink(Module):
    """Apply native F32 Softshrink to an owned tensor."""

    __constants__ = ["lambd"]

    def __init__(self, lambd=0.5):
        super().__init__()
        self.lambd = lambd

    def forward(self, input):
        return functional.softshrink(input, self.lambd)

    def extra_repr(self):
        return str(self.lambd)

    def __repr__(self):
        if self._modules:
            return super().__repr__()
        return f"{self._get_name()}({self.extra_repr()})"


__all__ += ["Hardshrink", "Softshrink"]


class Softplus(Module):
    """Apply native F32 Softplus to an owned tensor."""

    __constants__ = ["beta", "threshold"]

    def __init__(self, beta=1.0, threshold=20.0):
        super().__init__()
        self.beta = beta
        self.threshold = threshold

    def forward(self, input):
        return functional.softplus(input, self.beta, self.threshold)

    def extra_repr(self):
        return f"beta={self.beta}, threshold={self.threshold}"

    def __repr__(self):
        detail = self.extra_repr()
        if not self._modules and "\n" not in detail:
            return f"{self._get_name()}({detail})"
        return super().__repr__()


__all__ += ["Softplus"]


class LogSigmoid(Module):
    """Apply native F32 LogSigmoid to an owned tensor."""

    def forward(self, input):
        return functional.logsigmoid(input)


__all__ += ["LogSigmoid"]


class SiLU(Module):
    """Apply SiLU to an owned F32 tensor."""

    __constants__ = ["inplace"]

    def __init__(self, inplace=False):
        super().__init__()
        self.inplace = inplace

    def forward(self, input):
        return functional.silu(input, inplace=self.inplace)

    def extra_repr(self):
        return "inplace=True" if self.inplace else ""


__all__ += ["SiLU"]


class Hardsigmoid(Module):
    """Apply native CPU Hardsigmoid."""

    __constants__ = ["inplace"]

    def __init__(self, inplace=False):
        super().__init__()
        self.inplace = inplace

    def forward(self, input):
        return functional.hardsigmoid(input, inplace=self.inplace)

    def extra_repr(self):
        return ""


class Hardswish(Module):
    """Apply native CPU Hardswish."""

    __constants__ = ["inplace"]

    def __init__(self, inplace=False):
        super().__init__()
        self.inplace = inplace

    def forward(self, input):
        return functional.hardswish(input, inplace=self.inplace)

    def extra_repr(self):
        return ""


__all__ += ["Hardsigmoid", "Hardswish"]


class Mish(Module):
    """Apply native F32 Mish to an owned tensor."""

    __constants__ = ["inplace"]

    def __init__(self, inplace=False):
        super().__init__()
        self.inplace = inplace

    def forward(self, input):
        return functional.mish(input, inplace=self.inplace)

    def extra_repr(self):
        return "inplace=True" if self.inplace else ""

    def __repr__(self):
        if self._modules:
            return super().__repr__()
        return f"{self._get_name()}({self.extra_repr()})"


__all__ += ["Mish"]


class SELU(Module):
    """Apply native F32 SELU to an owned tensor."""

    __constants__ = ["inplace"]

    def __init__(self, inplace=False):
        super().__init__()
        self.inplace = inplace

    def forward(self, input):
        return functional.selu(input, inplace=self.inplace)

    def extra_repr(self):
        return "inplace=True" if self.inplace else ""

    def __repr__(self):
        if self._modules:
            return super().__repr__()
        return f"{self._get_name()}({self.extra_repr()})"


__all__ += ["SELU"]


class ELU(Module):
    """Apply native F32 ELU with a configurable alpha."""

    __constants__ = ["alpha", "inplace"]

    def __init__(self, alpha=1.0, inplace=False):
        super().__init__()
        self.alpha = alpha
        self.inplace = inplace

    def forward(self, input):
        return functional.elu(input, self.alpha, self.inplace)

    def extra_repr(self):
        return f"alpha={self.alpha}" + (", inplace=True" if self.inplace else "")

    def __repr__(self):
        if self._modules:
            return super().__repr__()
        return f"{self._get_name()}({self.extra_repr()})"


class CELU(Module):
    """Apply native F32 CELU with a configurable alpha."""

    __constants__ = ["alpha", "inplace"]

    def __init__(self, alpha=1.0, inplace=False):
        super().__init__()
        self.alpha = alpha
        self.inplace = inplace

    def forward(self, input):
        return functional.celu(input, self.alpha, self.inplace)

    def extra_repr(self):
        return f"alpha={self.alpha}" + (", inplace=True" if self.inplace else "")

    def __repr__(self):
        if self._modules:
            return super().__repr__()
        return f"{self._get_name()}({self.extra_repr()})"


class GELU(Module):
    """Apply native F32 GELU in exact or tanh approximation mode."""

    __constants__ = ["approximate"]

    def __init__(self, approximate="none"):
        super().__init__()
        self.approximate = approximate

    def forward(self, input):
        return functional.gelu(input, approximate=self.approximate)

    def extra_repr(self):
        return f"approximate={self.approximate!r}"


__all__ += ["ELU", "CELU", "GELU"]


def _normalization_module_repr(module):
    if module._modules:
        return Module.__repr__(module)
    return type(module).__name__ + "(" + module.extra_repr() + ")"


def _normalization_module_restore(module, state):
    Module.__init__(module)
    module.__dict__.update(state)
    if not hasattr(module, "dim"):
        module.dim = None


class Softmax(Module):
    """Apply the native F32 softmax operator along a selected dimension."""

    __constants__ = ["dim"]

    def __init__(self, dim=None):
        if dim is not None and (not isinstance(dim, int) or isinstance(dim, bool)):
            raise TypeError(f"dim must be an int or None, got {type(dim)}")
        super().__init__()
        self.dim = dim

    def __setstate__(self, state):
        _normalization_module_restore(self, state)

    def forward(self, input):
        return functional.softmax(input, self.dim, _stacklevel=5)

    def extra_repr(self):
        return f"dim={self.dim}"

    def __repr__(self):
        return _normalization_module_repr(self)


class LogSoftmax(Module):
    """Apply the native F32 log-softmax operator along a selected dimension."""

    __constants__ = ["dim"]

    def __init__(self, dim=None):
        if dim is not None and (not isinstance(dim, int) or isinstance(dim, bool)):
            raise TypeError(f"dim must be an int or None, got {type(dim)}")
        super().__init__()
        self.dim = dim

    def __setstate__(self, state):
        _normalization_module_restore(self, state)

    def forward(self, input):
        return functional.log_softmax(input, self.dim, _stacklevel=5)

    def extra_repr(self):
        return f"dim={self.dim}"

    def __repr__(self):
        return _normalization_module_repr(self)


class Softmin(Module):
    """Apply the native F32 softmin operator along a selected dimension."""

    __constants__ = ["dim"]

    def __init__(self, dim=None):
        super().__init__()
        self.dim = dim

    def __setstate__(self, state):
        _normalization_module_restore(self, state)

    def forward(self, input):
        return functional.softmin(input, self.dim, _stacklevel=5)

    def extra_repr(self):
        return f"dim={self.dim}"

    def __repr__(self):
        return _normalization_module_repr(self)


class Softmax2d(Module):
    """Apply native softmax over channels of a 3D or 4D image tensor."""

    def forward(self, input):
        if input.dim() not in (3, 4):
            raise ValueError(
                f"Softmax2d: expected input to be 3D or 4D, got {input.dim()}D instead"
            )
        return functional.softmax(input, -3, _stacklevel=5)


__all__ += ["Softmax", "LogSoftmax", "Softmin", "Softmax2d"]


class LayerNorm(Module):
    """Layer normalization with native parameters, forward and gradients."""

    __constants__ = ["normalized_shape", "eps", "elementwise_affine"]

    def __init__(self, normalized_shape, eps=1e-5, elementwise_affine=True,
                 bias=True, device=None, dtype=None, *, session):
        super().__init__()
        if isinstance(normalized_shape, int):
            normalized_shape = (normalized_shape,)
        self.normalized_shape = tuple(normalized_shape)
        self.eps = eps
        self.elementwise_affine = elementwise_affine
        if not isinstance(session, TensorSession):
            raise TypeError("LayerNorm requires an explicit TensorSession")
        if device not in (None, "cpu"):
            raise ValueError("this native LayerNorm implementation exposes CPU parameters")
        if dtype not in (None, float32, float64):
            raise NotImplementedError("native LayerNorm supports float32 and float64")
        dtype = float32 if dtype is None else dtype
        self._layernorm_session = session
        created = []
        try:
            if self.elementwise_affine:
                dimensions = []
                for i, value in enumerate(self.normalized_shape):
                    if isinstance(value, bool) or isinstance(value, str):
                        raise TypeError(
                            "empty(): argument 'size' (position 1) must be tuple of ints, "
                            f"but found element of type {type(value).__name__} at pos {i}")
                    try:
                        dimensions.append(operator.index(value))
                    except TypeError:
                        raise TypeError(
                            f"empty(): argument 'size' failed to unpack the object at pos {i + 1} "
                            f'with error "type must be tuple of ints,but got {type(value).__name__}"') from None
                for dimension in dimensions:
                    if dimension < 0:
                        raise RuntimeError(
                            f"Trying to create tensor with negative dimension {dimension}: {dimensions}")
                if len(dimensions) > 4:
                    raise NotImplementedError("native LayerNorm parameters support rank 0..4")
                weight = _linear_parameter(session, tuple(dimensions), dtype)
                created.append(weight)
                self.weight = weight
                if bias:
                    parameter = _linear_parameter(session, tuple(dimensions), dtype)
                    created.append(parameter)
                    self.bias = parameter
                else:
                    self.register_parameter("bias", None)
            else:
                self.register_parameter("weight", None)
                self.register_parameter("bias", None)
            self.reset_parameters()
        except BaseException:
            for parameter in reversed(created):
                if not parameter._released and not session.closed:
                    parameter.release()
            raise

    def reset_parameters(self):
        if self.elementwise_affine:
            from ._grad_mode import no_grad
            with no_grad():
                self.weight.fill_(1.0)
                if self.bias is not None:
                    self.bias.fill_(0.0)

    def forward(self, input):
        return functional.layer_norm(
            input, self.normalized_shape, self.weight, self.bias, self.eps)

    def extra_repr(self):
        return (f"{self.normalized_shape}, eps={self.eps}, "
                f"elementwise_affine={self.elementwise_affine}, bias={self.bias is not None}")

    def __repr__(self):
        return _parameter_container_repr(self)


__all__ += ["LayerNorm"]


class Hardtanh(Module):
    """Apply native F32 Hardtanh with configurable lower and upper bounds."""

    __constants__ = ["min_val", "max_val", "inplace"]

    def __init__(self, min_val=-1.0, max_val=1.0, inplace=False,
                 min_value=None, max_value=None):
        super().__init__()
        if min_value is not None:
            warnings.warn(
                "keyword argument `min_value` is deprecated and renamed to `min_val`",
                FutureWarning, stacklevel=2)
            min_val = min_value
        if max_value is not None:
            warnings.warn(
                "keyword argument `max_value` is deprecated and renamed to `max_val`",
                FutureWarning, stacklevel=2)
            max_val = max_value
        self.min_val = min_val
        self.max_val = max_val
        self.inplace = inplace
        if self.max_val <= self.min_val:
            raise AssertionError(
                f"max_val ({self.max_val}) must be greater than min_val ({self.min_val})")

    def forward(self, input):
        return functional.hardtanh(
            input, self.min_val, self.max_val, self.inplace)

    def extra_repr(self):
        suffix = ", inplace=True" if self.inplace else ""
        return f"min_val={self.min_val}, max_val={self.max_val}{suffix}"

    def __repr__(self):
        detail = self.extra_repr()
        if not self._modules and "\n" not in detail:
            return f"{self._get_name()}({detail})"
        return super().__repr__()


class ReLU6(Hardtanh):
    """Apply native F32 Hardtanh with bounds zero and six."""

    def __init__(self, inplace=False):
        super().__init__(0.0, 6.0, inplace)

    def extra_repr(self):
        return "inplace=True" if self.inplace else ""


__all__ += ["Hardtanh", "ReLU6"]



class LeakyReLU(Module):
    """Apply the native F32 LeakyReLU graph."""

    __constants__ = ["inplace", "negative_slope"]

    def __init__(self, negative_slope=0.01, inplace=False):
        super().__init__()
        self.negative_slope = negative_slope
        self.inplace = inplace

    def forward(self, input):
        return functional.leaky_relu(input, self.negative_slope, self.inplace)

    def extra_repr(self):
        suffix = ", inplace=True" if self.inplace else ""
        return f"negative_slope={self.negative_slope}{suffix}"

    def __repr__(self):
        detail = self.extra_repr()
        if not self._modules and "\n" not in detail:
            return f"{self._get_name()}({detail})"
        return super().__repr__()


class Threshold(Module):
    """Apply the native F32 threshold graph."""

    __constants__ = ["threshold", "value", "inplace"]

    def __init__(self, threshold, value, inplace=False):
        super().__init__()
        self.threshold = threshold
        self.value = value
        self.inplace = inplace

    def forward(self, input):
        return functional.threshold(input, self.threshold, self.value, self.inplace)

    def extra_repr(self):
        suffix = ", inplace=True" if self.inplace else ""
        return f"threshold={self.threshold}, value={self.value}{suffix}"

    def __repr__(self):
        detail = self.extra_repr()
        if not self._modules and "\n" not in detail:
            return f"{self._get_name()}({detail})"
        return super().__repr__()


__all__ += ["LeakyReLU", "Threshold"]


class PReLU(Module):
    """PReLU with native F32 parameters and input and weight gradients."""

    __constants__ = ["num_parameters"]

    def __init__(self, num_parameters=1, init=0.25, device=None, dtype=None, *, session):
        super().__init__()
        self.num_parameters = num_parameters
        self.init = init
        if not isinstance(session, TensorSession):
            raise TypeError("PReLU requires an explicit TensorSession")
        if device not in (None, "cpu"):
            raise ValueError("this native PReLU implementation exposes CPU parameters")
        if dtype not in (None, float32):
            raise NotImplementedError("native PReLU supports float32 parameters")
        sizes = num_parameters if isinstance(num_parameters, (tuple, list)) else (num_parameters,)
        dimensions = []
        for i, value in enumerate(sizes):
            if isinstance(value, (bool, str)):
                raise TypeError(
                    "empty(): argument 'size' (position 1) must be tuple of ints, "
                    f"but found element of type {type(value).__name__} at pos {i}")
            try:
                dimensions.append(operator.index(value))
            except TypeError:
                raise TypeError(
                    f"empty(): argument 'size' failed to unpack the object at pos {i + 1} "
                    f'with error "type must be tuple of ints,but got {type(value).__name__}"') from None
        for dimension in dimensions:
            if dimension < 0:
                raise RuntimeError(
                    f"Trying to create tensor with negative dimension {dimension}: {dimensions}")
        if len(dimensions) > 4:
            raise NotImplementedError("native PReLU parameters support rank 0..4")
        created = []
        try:
            weight = _linear_parameter(session, tuple(dimensions), float32)
            created.append(weight)
            self.weight = weight
            self.reset_parameters()
        except BaseException:
            for parameter in reversed(created):
                if not parameter._released and not session.closed:
                    parameter.release()
            raise

    def reset_parameters(self):
        from ._grad_mode import no_grad
        with no_grad():
            self.weight.fill_(self.init)

    def forward(self, input):
        return functional.prelu(input, self.weight)

    def extra_repr(self):
        return f"num_parameters={self.num_parameters}"

    def __repr__(self):
        return _parameter_container_repr(self)


__all__.append("PReLU")


class Conv2d(Module):
    """CPU float32 convolution backed by the native HIA autograd runtime."""
    __constants__ = ["stride", "padding", "dilation", "groups", "padding_mode",
                     "output_padding", "in_channels", "out_channels", "kernel_size"]

    def __init__(self, in_channels, out_channels, kernel_size, stride=1, padding=0,
                 dilation=1, groups=1, bias=True, padding_mode="zeros",
                 device=None, dtype=None, *, session):
        super().__init__()
        if not isinstance(session, TensorSession):
            raise TypeError("Conv2d requires an explicit TensorSession")
        groups = operator.index(groups)
        if groups <= 0:
            raise ValueError("groups must be a positive integer")
        in_channels = operator.index(in_channels)
        out_channels = operator.index(out_channels)
        if in_channels % groups:
            raise ValueError("in_channels must be divisible by groups")
        if out_channels % groups:
            raise ValueError("out_channels must be divisible by groups")
        def pair(v):
            if isinstance(v, str):
                raise TypeError("convolution dimensions must be integers")
            try:
                items = tuple(v)
            except TypeError:
                items = (v, v)
            if len(items) != 2:
                raise ValueError("Conv2d dimensions require two values")
            return tuple(operator.index(x) for x in items)
        self.in_channels = in_channels
        self.out_channels = out_channels
        self.kernel_size = pair(kernel_size)
        self.stride = pair(stride)
        self.dilation = pair(dilation)
        if isinstance(padding, str):
            if padding not in ("same", "valid"):
                raise ValueError("Invalid padding string: " + padding)
            if padding == "same" and self.stride != (1, 1):
                raise ValueError("padding='same' is not supported for strided convolutions")
            self.padding = padding
        else:
            self.padding = pair(padding)
        if padding_mode not in ("zeros", "reflect", "replicate", "circular"):
            raise ValueError("Invalid padding_mode: " + str(padding_mode))
        self.padding_mode = padding_mode
        self.groups = groups
        self.transposed = False
        self.output_padding = (0, 0)
        if device not in (None, "cpu"):
            raise RuntimeError("native Conv2d parameters require a CPU device")
        if dtype not in (None, float32):
            if isinstance(dtype, str):
                raise TypeError("Conv2d dtype must be a native dtype")
            raise NotImplementedError("native Conv2d initialization currently exposes float32")
        dimensions = (out_channels, in_channels // groups, *self.kernel_size)
        if min(dimensions) < 0:
            raise RuntimeError("Conv2d cannot create a Tensor with a negative dimension")
        if max(dimensions) > 262144 or math.prod(dimensions) > 1000000:
            raise ValueError("Conv2d parameters exceed the native initialization bound")
        self._conv_session = session
        created = []
        try:
            self.weight = _linear_parameter(session, dimensions, float32)
            created.append(self.weight)
            if bias:
                self.bias = _linear_parameter(session, (out_channels,), float32)
                created.append(self.bias)
            else:
                self.register_parameter("bias", None)
            self.reset_parameters()
        except BaseException:
            for parameter in reversed(created):
                if not parameter._released and not session.closed:
                    parameter.release()
            raise

    def reset_parameters(self):
        Linear.reset_parameters(self)

    def forward(self, input):
        if self.padding_mode != "zeros":
            raise NotImplementedError("native Conv2d non-zero padding modes are not yet exposed")
        return functional.conv2d(input, self.weight, self.bias, self.stride,
                                 self.padding, self.dilation, self.groups)

    def extra_repr(self):
        result = (f"{self.in_channels}, {self.out_channels}, "
                  f"kernel_size={self.kernel_size}, stride={self.stride}")
        if self.padding != (0, 0):
            result += f", padding={self.padding}"
        if self.dilation != (1, 1):
            result += f", dilation={self.dilation}"
        if self.groups != 1:
            result += f", groups={self.groups}"
        if self.bias is None:
            result += ", bias=False"
        if self.padding_mode != "zeros":
            result += f", padding_mode={self.padding_mode}"
        return result

    def __repr__(self):
        return _parameter_container_repr(self)


class NLLLoss(Module):
    __constants__ = ["ignore_index", "reduction"]

    def __init__(self, weight=None, size_average=None, ignore_index=-100,
                 reduce=None, reduction="mean"):
        super().__init__()
        self.reduction = (functional._mse_legacy_reduction(size_average, reduce)
                          if size_average is not None or reduce is not None else reduction)
        if weight is not None and not isinstance(weight, Tensor):
            raise TypeError(
                f"cannot assign '{type(weight).__name__}' object to buffer 'weight' "
                "(torch Tensor or None required)")
        self.register_buffer("weight", weight)
        self.ignore_index = ignore_index

    def forward(self, input, target):
        return functional.nll_loss(input, target, weight=self.weight,
                                   ignore_index=self.ignore_index, reduction=self.reduction)


__all__.append("NLLLoss")


class CrossEntropyLoss(Module):
    __constants__ = ["ignore_index", "reduction", "label_smoothing"]

    def __init__(self, weight=None, size_average=None, ignore_index=-100,
                 reduce=None, reduction="mean", label_smoothing=0.0):
        super().__init__()
        self.reduction = (functional._mse_legacy_reduction(size_average, reduce)
                          if size_average is not None or reduce is not None else reduction)
        if weight is not None and not isinstance(weight, Tensor):
            raise TypeError(
                f"cannot assign '{type(weight).__name__}' object to buffer 'weight' "
                "(torch Tensor or None required)")
        self.register_buffer("weight", weight)
        self.ignore_index = ignore_index
        self.label_smoothing = label_smoothing

    def forward(self, input, target):
        return functional.cross_entropy(
            input, target, weight=self.weight, ignore_index=self.ignore_index,
            reduction=self.reduction, label_smoothing=self.label_smoothing)


class Dropout(Module):
    """Apply native CPU dropout using the input tensor's explicit session."""

    __constants__ = ["p", "inplace"]

    def __init__(self, p=0.5, inplace=False, *, session=None):
        super().__init__()
        if p < 0 or p > 1:
            raise ValueError(f"dropout probability has to be between 0 and 1, but got {p}")
        if session is not None and not isinstance(session, TensorSession):
            raise TypeError("session must be a TensorSession")
        self.p = p
        self.inplace = inplace
        self._dropout_session = session

    def forward(self, input):
        if self._dropout_session is not None and isinstance(input, Tensor) and input._session is not self._dropout_session:
            raise ValueError("Dropout input must belong to its TensorSession")
        return functional.dropout(input, self.p, self.training, self.inplace)

    def extra_repr(self):
        return f"p={self.p}, inplace={self.inplace}"

    def __repr__(self):
        detail = self.extra_repr()
        if not self._modules and "\n" not in detail:
            return f"{self._get_name()}({detail})"
        return super().__repr__()


__all__ += ["Dropout"]

class AvgPool2d(Module):
    """Average pooling backed by the native CPU tensor graph."""

    __constants__ = ["kernel_size", "stride", "padding", "ceil_mode",
                     "count_include_pad", "divisor_override"]

    def __init__(self, kernel_size, stride=None, padding=0, ceil_mode=False,
                 count_include_pad=True, divisor_override=None, *, session=None):
        super().__init__()
        if session is not None and not isinstance(session, TensorSession):
            raise TypeError("session must be a TensorSession")
        self.kernel_size = kernel_size
        self.stride = kernel_size if stride is None else stride
        self.padding = padding
        self.ceil_mode = ceil_mode
        self.count_include_pad = count_include_pad
        self.divisor_override = divisor_override
        self._avg_pool2d_session = session

    def forward(self, input):
        if self._avg_pool2d_session is not None and isinstance(input, Tensor) and input._session is not self._avg_pool2d_session:
            raise ValueError("AvgPool2d input must belong to its TensorSession")
        return functional.avg_pool2d(input, self.kernel_size, self.stride,
                                     self.padding, self.ceil_mode,
                                     self.count_include_pad, self.divisor_override)

    def extra_repr(self):
        return f"kernel_size={self.kernel_size}, stride={self.stride}, padding={self.padding}"

    def __repr__(self):
        detail = self.extra_repr()
        if not self._modules and "\n" not in detail:
            return f"{self._get_name()}({detail})"
        return super().__repr__()

class MaxPool2d(Module):
    """Max pooling backed by the native CPU graph and saved indices."""

    __constants__ = ["kernel_size", "stride", "padding", "dilation",
                     "return_indices", "ceil_mode"]

    def __init__(self, kernel_size, stride=None, padding=0, dilation=1,
                 return_indices=False, ceil_mode=False, *, session=None):
        super().__init__()
        if session is not None and not isinstance(session, TensorSession):
            raise TypeError("session must be a TensorSession")
        self.kernel_size = kernel_size
        self.stride = kernel_size if stride is None else stride
        self.padding = padding
        self.dilation = dilation
        self.return_indices = return_indices
        self.ceil_mode = ceil_mode
        self._max_pool2d_session = session

    def forward(self, input):
        if self._max_pool2d_session is not None and isinstance(input, Tensor) and input._session is not self._max_pool2d_session:
            raise ValueError("MaxPool2d input must belong to its TensorSession")
        return functional.max_pool2d(input, self.kernel_size, self.stride,
                                     self.padding, self.dilation, self.ceil_mode,
                                     self.return_indices)

    def extra_repr(self):
        return (f"kernel_size={self.kernel_size}, stride={self.stride}, "
                f"padding={self.padding}, dilation={self.dilation}, ceil_mode={self.ceil_mode}")

    def __repr__(self):
        detail = self.extra_repr()
        if not self._modules and "\n" not in detail:
            return f"{self._get_name()}({detail})"
        return super().__repr__()


class RReLU(Module):
    """Randomized leaky ReLU evaluated by the native HIA kernel."""

    __constants__ = ["lower", "upper", "inplace"]

    def __init__(self, lower=1.0 / 8, upper=1.0 / 3, inplace=False):
        super().__init__()
        self.lower = lower
        self.upper = upper
        self.inplace = inplace

    def forward(self, input):
        return functional.rrelu(
            input, self.lower, self.upper, self.training, self.inplace)

    def extra_repr(self):
        inplace_str = ", inplace=True" if self.inplace else ""
        return f"lower={self.lower}, upper={self.upper}{inplace_str}"


__all__.append("RReLU")
