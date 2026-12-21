"""Owned AdamW uses HTOPT067 and native binary64 scalar bias correction."""
from .options import real, f64word, groups, switches
from .owned import _OwnedOptimizer

_OPTIONS = frozenset(("lr", "betas", "eps", "weight_decay", "amsgrad", "maximize",
                      "foreach", "capturable", "differentiable", "fused", "decoupled_weight_decay"))


def _options(values, constructor):
    if not _OPTIONS <= set(values):
        raise ValueError("AdamW requires its complete declared option set")
    result = dict(values)
    for name in ("lr", "eps", "weight_decay"):
        number = real(result[name], name)
        if constructor and not number >= 0:
            raise ValueError(name + " must be nonnegative and ordered")
    betas = result["betas"]
    if not isinstance(betas, (tuple, list)) or len(betas) != 2:
        raise TypeError("betas must contain two real scalars")
    if constructor and not all(isinstance(value, float) for value in betas):
        raise ValueError("betas must be both floats in this scalar native profile")
    if constructor:
        result["betas"] = tuple(betas)
    numeric_betas = tuple(real(value, "beta") for value in betas)
    if constructor and any(not 0 <= value < 1 for value in numeric_betas):
        raise ValueError("AdamW beta must be ordered in [0, 1)")
    switches(result, ("amsgrad", "maximize", "capturable", "differentiable"),
             ("foreach", "fused"))
    if result["decoupled_weight_decay"] is not True:
        raise ValueError("this native object is AdamW; decoupled_weight_decay must remain True")
    return result


class AdamW(_OwnedOptimizer):
    """Owned F32/F64 and mixed-parameter AdamW in one qualified native image."""
    _algorithm = 2
    _versioned = True
    _options = staticmethod(_options)
    _step_keys = ("amsgrad", "betas", "lr", "weight_decay", "eps", "maximize",
                  "foreach", "capturable", "differentiable", "fused",
                  "decoupled_weight_decay")
    _field_layout = ((1, "step", True), (2, "exp_avg", False),
                     (3, "exp_avg_sq", False), (4, "max_exp_avg_sq", False))

    def __init__(self, params, lr=1e-3, betas=(0.9, 0.999), eps=1e-8,
                 weight_decay=1e-2, amsgrad=False, *, maximize=False,
                 foreach=None, capturable=False, differentiable=False, fused=None):
        defaults = _options(dict(lr=lr, betas=betas, eps=eps,
            weight_decay=weight_decay, amsgrad=amsgrad, maximize=maximize,
            foreach=foreach, capturable=capturable, differentiable=differentiable,
            fused=fused, decoupled_weight_decay=True), True)
        self._initialize(params, defaults)

    @staticmethod
    def _config_words(options):
        return tuple(f64word(value) for value in
                     (options["lr"], *options["betas"], options["eps"],
                      options["weight_decay"])) + (
                          int(options["amsgrad"]), int(options["maximize"]), 0)

    @staticmethod
    def _build_groups(values, defaults, runtime=None, **kwargs):
        return groups(values, defaults, _options, _OPTIONS, runtime, **kwargs)

    def _group_words(self, group):
        return [len(group["params"]), 127, *self._config_words(group),
                *[parameter._handle for parameter in group["params"]]]

    def _check_state_dtype_locked(self):
        self._backend.default_scalar_dtype_locked()

    def _inventory_format(self, group):
        return (80, 30) if group["amsgrad"] else (64, 14)
