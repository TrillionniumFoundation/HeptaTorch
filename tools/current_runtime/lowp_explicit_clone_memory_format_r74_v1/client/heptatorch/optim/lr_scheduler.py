"""Learning-rate scheduling through the HIA 61131 typed scalar protocol.

This initial native profile supports binary64 rates and signed64 integer rates,
gamma, epoch and periods. Integer power coefficients use 1024-bit HIA scratch
before conversion to binary64. Tensor rates and unbounded integer results are
not yet part of this profile. No update or power formula is evaluated here.
"""
from functools import wraps
from bisect import bisect_right
from collections import Counter
import struct
import warnings
from weakref import ref

from .._native import Payload, ProtocolError
from . import SGD, Adam, AdamW, RMSprop, Adagrad

__all__ = ["LRScheduler", "StepLR", "ExponentialLR", "LinearLR", "MultiStepLR", "ConstantLR", "PolynomialLR"]

EPOCH_DEPRECATION_WARNING = (
    "The epoch parameter in `scheduler.step()` was not necessary and is being "
    "deprecated where possible. Please use `scheduler.step()` to step the "
    "scheduler. During the deprecation, if epoch is different from None, the "
    "closed form is used instead of the new chainable form, where available. "
    "Please open an issue if you are unable to replicate your use case: "
    "https://github.com/pytorch/pytorch/issues/new/choose."
)

def _integer_word(value, label):
    if type(value) is not int:
        raise TypeError(label + " must be an integer in the native StepLR profile")
    try:
        return struct.unpack("<Q", struct.pack("<q", value))[0]
    except struct.error as error:
        raise OverflowError(label + " exceeds the signed64 native StepLR scope") from error

def _scalar_word(value):
    if type(value) is float:
        return 0, struct.unpack("<Q", struct.pack("<d", value))[0]
    if type(value) is bool:
        return 2, int(value)
    if type(value) is int:
        return 1, _integer_word(value, "scalar")
    raise NotImplementedError("native StepLR currently exposes float, int and bool scalar learning rates")

def _decode_scalar(kind, word):
    raw = struct.pack("<Q", word)
    if kind == 0:
        return struct.unpack("<d", raw)[0]
    if kind == 1:
        return struct.unpack("<q", raw)[0]
    if kind == 2 and word in (0, 1):
        return bool(word)
    raise ProtocolError("native StepLR returned an invalid scalar type")

def _semantic_error(code, mode):
    if code == 1:
        message = "integer modulo by zero" if mode == 0 else "integer division or modulo by zero"
        raise ZeroDivisionError(message)
    if code == 2:
        raise ZeroDivisionError("0.0 cannot be raised to a negative power")
    if code == 3:
        raise OverflowError(34, "Numerical result out of range")
    if code == 4:
        raise OverflowError("native StepLR counter exceeds its declared integer scope")
    if code == 5:
        raise OverflowError("int too large to convert to float")
    if code == 6:
        raise OverflowError("native StepLR integer result exceeds its signed64 scope")
    raise ProtocolError("native StepLR returned an unknown semantic error")

class LRScheduler:
    """A compatible scheduler object whose counters advance in HIA."""
    _get_lr_called_within_step = False
    _is_initial = False

    def __init__(self, optimizer, last_epoch=-1):
        if not isinstance(optimizer, (SGD, Adam, AdamW, RMSprop, Adagrad)):
            raise TypeError(f"{type(optimizer).__name__} is not an Optimizer")
        self.optimizer = optimizer
        if last_epoch == -1:
            for group in optimizer.param_groups:
                group.setdefault("initial_lr", group["lr"])
        else:
            for i, group in enumerate(optimizer.param_groups):
                if "initial_lr" not in group:
                    raise KeyError(
                        f"param 'initial_lr' is not specified in param_groups[{i}] when resuming scheduler with last_epoch >= 0.\n"
                        "This typically happens when:\n"
                        "1. You're trying to resume training from a checkpoint but haven't properly loaded the optimizer state\n"
                        "2. You're using last_epoch >= 0 for a fresh training run (not recommended)"
                    )
        self.base_lrs = [group["initial_lr"] for group in optimizer.param_groups]
        self.last_epoch = last_epoch
        if not hasattr(optimizer.step, "_wrapped_by_lr_sched"):
            opt_ref = ref(optimizer)
            function = optimizer.step.__func__

            @wraps(function)
            def wrapper(*args, **kwargs):
                opt = opt_ref()
                opt._opt_called = True
                return function.__get__(opt, opt.__class__)(*args, **kwargs)

            wrapper._wrapped_by_lr_sched = True
            optimizer.step = wrapper
        self._initial_step()

    def _initial_step(self):
        self._step_count = 0
        with _initial_mode(self):
            self.step()

    def state_dict(self):
        return {key: value for key, value in self.__dict__.items() if key != "optimizer"}

    def load_state_dict(self, state_dict):
        self.__dict__.update(state_dict)

    def get_last_lr(self):
        return self._last_lr

    def get_lr(self):
        raise NotImplementedError

    def _native(self, mode, epoch, period, gamma, pairs):
        epoch_word = _integer_word(epoch, "epoch")
        period_word = _integer_word(period, "step_size")
        if type(self._step_count) is not int or not 0 <= self._step_count <= 0xffffffffffffffff:
            raise OverflowError("native StepLR step count exceeds unsigned64 scope")
        gamma_kind, gamma_word = _scalar_word(gamma)
        words = [len(pairs), gamma_kind]
        for current, base in pairs:
            ck, cw = _scalar_word(current)
            bk, bw = _scalar_word(base)
            words.extend((ck, cw, bk, bw))
        payload = Payload(struct.pack("<" + "Q" * len(words), *words), 8)
        session = self.optimizer._session
        if session is None:
            raise RuntimeError("StepLR requires its optimizer's native session")
        with session._gate:
            rows = session.native.request([(61131, 2, mode, epoch_word, self._step_count,
                                            period_word, gamma_word, payload)])
        if len(rows) != 1 or rows[0].opcode != 61131 or rows[0].value != 2:
            raise ProtocolError("native StepLR returned the wrong command or protocol version")
        raw = rows[0].payload
        if len(raw) < 32:
            raise ProtocolError("native StepLR returned a truncated state")
        result_epoch, count, error, n = struct.unpack_from("<q3Q", raw)
        if error:
            if len(raw) != 32 or n != 0:
                raise ProtocolError("failed native StepLR returned partial group results")
            _semantic_error(error, mode)
        if n != len(pairs) or len(raw) != 32 + 16 * n:
            raise ProtocolError("native StepLR returned an incomplete group population")
        if mode != 2 and count != self._step_count:
            raise ProtocolError("native StepLR unexpectedly changed the step count")
        if mode != 3 and result_epoch != epoch:
            raise ProtocolError("native StepLR unexpectedly changed the epoch")
        values = [_decode_scalar(*struct.unpack_from("<2Q", raw, 32 + 16 * i)) for i in range(n)]
        return result_epoch, count, values

    def step(self, epoch=None):
        if self._step_count == 1:
            if not hasattr(self.optimizer.step, "_wrapped_by_lr_sched"):
                warnings.warn(
                    "Seems like `optimizer.step()` has been overridden after learning rate scheduler "
                    "initialization. Please, make sure to call `optimizer.step()` before "
                    "`lr_scheduler.step()`. See more details at "
                    "https://pytorch.org/docs/stable/optim.html#how-to-adjust-learning-rate",
                    UserWarning, stacklevel=2)
            elif not getattr(self.optimizer, "_opt_called", False):
                warnings.warn(
                    "Detected call of `lr_scheduler.step()` before `optimizer.step()`. "
                    "In PyTorch 1.1.0 and later, you should call them in the opposite order: "
                    "`optimizer.step()` before `lr_scheduler.step()`.  Failure to do this "
                    "will result in PyTorch skipping the first value of the learning rate schedule. "
                    "See more details at "
                    "https://pytorch.org/docs/stable/optim.html#how-to-adjust-learning-rate",
                    UserWarning, stacklevel=2)
        _, count, _ = self._native(2, self.last_epoch, 1, 1.0, [])
        self._step_count = count
        if epoch is not None:
            warnings.warn(EPOCH_DEPRECATION_WARNING, UserWarning, stacklevel=2)
        self._update_lr(epoch)

    def _update_lr(self, epoch=None):
        with _enable_get_lr_call(self):
            mode = 3 if epoch is None else 4
            supplied_epoch = self.last_epoch if epoch is None else epoch
            value, _, _ = self._native(mode, supplied_epoch, 1, 1.0, [])
            self.last_epoch = value
            if epoch is not None and hasattr(self, "_get_closed_form_lr"):
                values = self._get_closed_form_lr()
            else:
                values = self.get_lr()
        # Every native value and type is checked before any group assignment.
        if len(values) != len(self.optimizer.param_groups):
            raise ValueError("scheduler result and optimizer parameter-group counts differ")
        for group, value in zip(self.optimizer.param_groups, values, strict=True):
            group["lr"] = value
        self._last_lr = [group["lr"] for group in self.optimizer.param_groups]

class _LRScheduler(LRScheduler):
    pass

class _enable_get_lr_call:
    def __init__(self, scheduler):
        self.scheduler = scheduler
    def __enter__(self):
        self.scheduler._get_lr_called_within_step = True
        return self
    def __exit__(self, kind, value, traceback):
        self.scheduler._get_lr_called_within_step = False

class _initial_mode:
    def __init__(self, scheduler):
        self.scheduler = scheduler
    def __enter__(self):
        self.scheduler._is_initial = True
    def __exit__(self, kind, value, traceback):
        self.scheduler._is_initial = False

class StepLR(LRScheduler):
    """Multiply learning rates at periodic epochs, using the native HIA path."""
    def __init__(self, optimizer, step_size, gamma=0.1, last_epoch=-1):
        self.step_size = step_size
        self.gamma = gamma
        super().__init__(optimizer, last_epoch)

    def get_lr(self):
        if not self._get_lr_called_within_step:
            warnings.warn("To get the last learning rate computed by the scheduler, "
                          "please use `get_last_lr()`.", UserWarning, stacklevel=2)
        pairs = [(group["lr"], group["lr"]) for group in self.optimizer.param_groups]
        return self._native(0, self.last_epoch, self.step_size, self.gamma, pairs)[2]

    def _get_closed_form_lr(self):
        pairs = [(value, value) for value in self.base_lrs]
        return self._native(1, self.last_epoch, self.step_size, self.gamma, pairs)[2]

class ExponentialLR(LRScheduler):
    """Multiply rates each step through HIA, preserving construction semantics."""
    def __init__(self, optimizer, gamma, last_epoch=-1):
        self.gamma = gamma
        super().__init__(optimizer, last_epoch)

    def get_lr(self):
        if not self._get_lr_called_within_step:
            warnings.warn("To get the last learning rate computed by the scheduler, "
                          "please use `get_last_lr()`.", UserWarning, stacklevel=2)
        pairs = [(group["lr"], group["lr"]) for group in self.optimizer.param_groups]
        # Native periodic mode supplies both operations. The initialization flag
        # selects preservation; every later call selects native multiplication,
        # including calls made when the real last_epoch happens to equal zero.
        operation_epoch = 0 if self._is_initial else 1
        return self._native(0, operation_epoch, 1, self.gamma, pairs)[2]

    def _get_closed_form_lr(self):
        pairs = [(value, value) for value in self.base_lrs]
        return self._native(1, self.last_epoch, 1, self.gamma, pairs)[2]

class LinearLR(LRScheduler):
    """Linear learning-rate factors evaluated by the native HIA scheduler."""
    def __init__(self, optimizer, start_factor=0.3333333333333333,
                 end_factor=1.0, total_iters=5, last_epoch=-1):
        if start_factor > 1.0 or start_factor <= 0:
            raise ValueError("Starting multiplicative factor expected to be greater than 0 and less or equal to 1.")
        if end_factor > 1.0 or end_factor < 0:
            raise ValueError("Ending multiplicative factor expected to be between 0 and 1.")
        self.start_factor = start_factor
        self.end_factor = end_factor
        self.total_iters = total_iters
        super().__init__(optimizer, last_epoch)

    def _native_linear(self, mode, pairs):
        epoch_word = _integer_word(self.last_epoch, "epoch")
        if type(self._step_count) is not int or not 0 <= self._step_count <= 0xffffffffffffffff:
            raise OverflowError("native LinearLR step count exceeds unsigned64 scope")
        start_kind, start_word = _scalar_word(self.start_factor)
        end_kind, end_word = _scalar_word(self.end_factor)
        iter_kind, iter_word = _scalar_word(self.total_iters)
        words = [len(pairs), start_kind, start_word, end_kind, end_word, iter_kind]
        for current, base in pairs:
            ck, cw = _scalar_word(current)
            bk, bw = _scalar_word(base)
            words.extend((ck, cw, bk, bw))
        payload = Payload(struct.pack("<" + "Q" * len(words), *words), 8)
        session = self.optimizer._session
        if session is None:
            raise RuntimeError("LinearLR requires its optimizer's native session")
        with session._gate:
            rows = session.native.request([(61131, 3, mode, epoch_word, self._step_count,
                                            iter_word, int(bool(self._is_initial)), payload)])
        if len(rows) != 1 or rows[0].opcode != 61131 or rows[0].value != 3:
            raise ProtocolError("native LinearLR returned the wrong command or protocol version")
        raw = rows[0].payload
        if len(raw) < 32:
            raise ProtocolError("native LinearLR returned a truncated state")
        result_epoch, count, error, n = struct.unpack_from("<q3Q", raw)
        if error:
            if len(raw) != 32 or n != 0:
                raise ProtocolError("failed native LinearLR returned partial group results")
            if error == 7:
                raise ZeroDivisionError("float division by zero")
            if error == 8:
                raise ZeroDivisionError("division by zero")
            _semantic_error(error, mode)
        if n != len(pairs) or len(raw) != 32 + 16 * n:
            raise ProtocolError("native LinearLR returned an incomplete group population")
        if count != self._step_count or result_epoch != self.last_epoch:
            raise ProtocolError("native LinearLR unexpectedly changed scheduler counters")
        return [_decode_scalar(*struct.unpack_from("<2Q", raw, 32 + 16 * i)) for i in range(n)]

    def get_lr(self):
        if not self._get_lr_called_within_step:
            warnings.warn("To get the last learning rate computed by the scheduler, "
                          "please use `get_last_lr()`.", UserWarning, stacklevel=2)
        pairs = [(group["lr"], group["lr"]) for group in self.optimizer.param_groups]
        return self._native_linear(0, pairs)

    def _get_closed_form_lr(self):
        pairs = [(value, value) for value in self.base_lrs]
        return self._native_linear(1, pairs)

class MultiStepLR(LRScheduler):
    """Use milestone multiplicities to select native HIA power updates."""
    def __init__(self, optimizer, milestones, gamma=0.1, last_epoch=-1):
        self.milestones = Counter(milestones)
        self.gamma = gamma
        super().__init__(optimizer, last_epoch)

    def get_lr(self):
        if not self._get_lr_called_within_step:
            warnings.warn("To get the last learning rate computed by the scheduler, "
                          "please use `get_last_lr()`.", UserWarning, stacklevel=2)
        pairs = [(group["lr"], group["lr"]) for group in self.optimizer.param_groups]
        if self.last_epoch not in self.milestones:
            # The compatibility container selects the event. HIA preserves all
            # rate types and bits; no multiplication is evaluated in Python.
            return self._native(0, 0, 1, 1.0, pairs)[2]
        count = self.milestones[self.last_epoch]
        return self._native(1, count, 1, self.gamma, pairs)[2]

    def _get_closed_form_lr(self):
        milestones = sorted(self.milestones.elements())
        count = bisect_right(milestones, self.last_epoch)
        pairs = [(value, value) for value in self.base_lrs]
        return self._native(1, count, 1, self.gamma, pairs)[2]

class ConstantLR(LRScheduler):
    """Constant factors and restoration evaluated by the native HIA path."""
    def __init__(self, optimizer, factor=0.3333333333333333,
                 total_iters=5, last_epoch=-1):
        if factor > 1.0 or factor < 0:
            raise ValueError("Constant multiplicative factor expected to be between 0 and 1.")
        self.factor = factor
        self.total_iters = total_iters
        super().__init__(optimizer, last_epoch)

    def _native_constant(self, mode, pairs):
        epoch_word = _integer_word(self.last_epoch, "epoch")
        if type(self._step_count) is not int or not 0 <= self._step_count <= 0xffffffffffffffff:
            raise OverflowError("native ConstantLR step count exceeds unsigned64 scope")
        start_kind, start_word = _scalar_word(self.factor)
        end_kind, end_word = _scalar_word(1)
        iter_kind, iter_word = _scalar_word(self.total_iters)
        words = [len(pairs), start_kind, start_word, end_kind, end_word, iter_kind]
        for current, base in pairs:
            ck, cw = _scalar_word(current)
            bk, bw = _scalar_word(base)
            words.extend((ck, cw, bk, bw))
        payload = Payload(struct.pack("<" + "Q" * len(words), *words), 8)
        session = self.optimizer._session
        if session is None:
            raise RuntimeError("ConstantLR requires its optimizer's native session")
        with session._gate:
            rows = session.native.request([(61131, 3, mode, epoch_word, self._step_count,
                                            iter_word, int(bool(self._is_initial)), payload)])
        if len(rows) != 1 or rows[0].opcode != 61131 or rows[0].value != 3:
            raise ProtocolError("native ConstantLR returned the wrong command or protocol version")
        raw = rows[0].payload
        if len(raw) < 32:
            raise ProtocolError("native ConstantLR returned a truncated state")
        result_epoch, count, error, n = struct.unpack_from("<q3Q", raw)
        if error:
            if len(raw) != 32 or n != 0:
                raise ProtocolError("failed native ConstantLR returned partial group results")
            if error == 7:
                raise ZeroDivisionError("float division by zero")
            if error == 8:
                raise ZeroDivisionError("division by zero")
            _semantic_error(error, mode)
        if n != len(pairs) or len(raw) != 32 + 16 * n:
            raise ProtocolError("native ConstantLR returned an incomplete group population")
        if count != self._step_count or result_epoch != self.last_epoch:
            raise ProtocolError("native ConstantLR unexpectedly changed scheduler counters")
        return [_decode_scalar(*struct.unpack_from("<2Q", raw, 32 + 16 * i)) for i in range(n)]

    def get_lr(self):
        if not self._get_lr_called_within_step:
            warnings.warn("To get the last learning rate computed by the scheduler, "
                          "please use `get_last_lr()`.", UserWarning, stacklevel=2)
        pairs = [(group["lr"], group["lr"]) for group in self.optimizer.param_groups]
        return self._native_constant(2, pairs)

    def _get_closed_form_lr(self):
        pairs = [(value, value) for value in self.base_lrs]
        return self._native_constant(3, pairs)

class PolynomialLR(LRScheduler):
    """Polynomial factors evaluated by the native HIA scalar scheduler."""
    def __init__(self, optimizer, total_iters=5, power=1.0, last_epoch=-1):
        self.total_iters = total_iters
        self.power = power
        super().__init__(optimizer, last_epoch)

    def _native_polynomial(self, mode, pairs):
        epoch_word = _integer_word(self.last_epoch, "epoch")
        if type(self._step_count) is not int or not 0 <= self._step_count <= 0xffffffffffffffff:
            raise OverflowError("native PolynomialLR step count exceeds unsigned64 scope")
        power_kind, power_word = _scalar_word(self.power)
        iter_kind, iter_word = _scalar_word(self.total_iters)
        words = [len(pairs), power_kind, power_word, 1, 1, iter_kind]
        for current, base in pairs:
            ck, cw = _scalar_word(current)
            bk, bw = _scalar_word(base)
            words.extend((ck, cw, bk, bw))
        payload = Payload(struct.pack("<" + "Q" * len(words), *words), 8)
        session = self.optimizer._session
        if session is None:
            raise RuntimeError("PolynomialLR requires its optimizer's native session")
        with session._gate:
            rows = session.native.request([(61131, 3, mode, epoch_word, self._step_count,
                                            iter_word, int(bool(self._is_initial)), payload)])
        if len(rows) != 1 or rows[0].opcode != 61131 or rows[0].value != 3:
            raise ProtocolError("native PolynomialLR returned the wrong command or protocol version")
        raw = rows[0].payload
        if len(raw) < 32:
            raise ProtocolError("native PolynomialLR returned a truncated state")
        result_epoch, count, error, n = struct.unpack_from("<q3Q", raw)
        if error:
            if len(raw) != 32 or n != 0:
                raise ProtocolError("failed native PolynomialLR returned partial group results")
            if error == 7:
                raise ZeroDivisionError("float division by zero")
            if error == 8:
                raise ZeroDivisionError("division by zero")
            if error == 9:
                raise NotImplementedError("complex-valued PolynomialLR results are outside this native scalar profile")
            _semantic_error(error, mode)
        if n != len(pairs) or len(raw) != 32 + 16 * n:
            raise ProtocolError("native PolynomialLR returned an incomplete group population")
        if count != self._step_count or result_epoch != self.last_epoch:
            raise ProtocolError("native PolynomialLR unexpectedly changed scheduler counters")
        return [_decode_scalar(*struct.unpack_from("<2Q", raw, 32 + 16 * i)) for i in range(n)]

    def get_lr(self):
        if not self._get_lr_called_within_step:
            warnings.warn("To get the last learning rate computed by the scheduler, "
                          "please use `get_last_lr()`.", UserWarning, stacklevel=2)
        pairs = [(group["lr"], group["lr"]) for group in self.optimizer.param_groups]
        return self._native_polynomial(4, pairs)

    def _get_closed_form_lr(self):
        pairs = [(value, value) for value in self.base_lrs]
        return self._native_polynomial(5, pairs)
