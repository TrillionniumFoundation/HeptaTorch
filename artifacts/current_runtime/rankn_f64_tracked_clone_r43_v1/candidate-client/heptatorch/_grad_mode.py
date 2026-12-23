"""Thread-local gradient control for an HIA frontend integration candidate.

This module owns control state only. It is not exported by a Tensor client until
the native request boundary can apply that state to graph construction.
"""
import functools
import inspect
import sys
import threading
import warnings

_STATE = threading.local()


def is_grad_enabled():
    return getattr(_STATE, "enabled", True)


def _set_enabled(mode):
    if type(mode) is not bool:
        raise TypeError("gradient mode must be bool")
    _STATE.enabled = mode


def _name_frame(function, name):
    changes = {"co_name": name}
    if hasattr(function.__code__, "co_qualname"):
        changes["co_qualname"] = name
    function.__code__ = function.__code__.replace(**changes)
    return function


class _Decorator:
    def clone(self):
        return type(self)()

    def __call__(self, function):
        if inspect.isclass(function):
            warnings.warn(
                "Decorating classes is deprecated and will be disabled in "
                "future versions. You should only decorate functions or methods. "
                "To preserve the current behavior of class decoration, you can "
                "directly decorate the `__init__` method and nothing else.",
                FutureWarning, stacklevel=2)
            constructor = function

            @functools.wraps(constructor)
            def function(*args, **kwargs):
                return constructor(*args, **kwargs)
        if inspect.isgeneratorfunction(function):
            @functools.wraps(function)
            def generator(*args, **kwargs):
                iterator = function(*args, **kwargs)
                resume, parameters = iterator.send, (None,)
                while True:
                    try:
                        with self.clone():
                            response = resume(*parameters)
                    except StopIteration as completed:
                        return completed.value
                    try:
                        request = yield response
                    except GeneratorExit:
                        with self.clone():
                            iterator.close()
                        raise
                    except BaseException:
                        resume, parameters = iterator.throw, sys.exc_info()
                    else:
                        resume, parameters = iterator.send, (request,)
            return _name_frame(generator, type(self).__name__)

        @functools.wraps(function)
        def wrapped(*args, **kwargs):
            with self.clone():
                return function(*args, **kwargs)
        return _name_frame(wrapped, type(self).__name__)


class _NoArguments(_Decorator):
    def __new__(cls, function=None):
        if function is not None:
            return cls()(function)
        return object.__new__(cls)


class no_grad(_NoArguments):
    def __init__(self):
        self.prev = False

    def __enter__(self):
        self.prev = is_grad_enabled()
        _set_enabled(False)

    def __exit__(self, kind, error, traceback):
        _set_enabled(self.prev)


class enable_grad(_NoArguments):
    def __enter__(self):
        self.prev = is_grad_enabled()
        _set_enabled(True)

    def __exit__(self, kind, error, traceback):
        _set_enabled(self.prev)


class set_grad_enabled(_Decorator):
    def __init__(self, mode):
        self.prev = is_grad_enabled()
        self.mode = mode
        _set_enabled(mode)

    def __call__(self, function):
        _set_enabled(self.prev)
        return super().__call__(function)

    def __enter__(self):
        _set_enabled(self.mode)

    def __exit__(self, kind, error, traceback):
        _set_enabled(self.prev)

    def clone(self):
        return type(self)(self.mode)

    def __str__(self):
        cls = type(self)
        return f"{cls.__module__}.{cls.__qualname__}(mode={self.mode})"

    def __repr__(self):
        return str(self)
