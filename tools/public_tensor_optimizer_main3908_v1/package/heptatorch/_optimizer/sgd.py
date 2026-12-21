"""SGD delegates all parameter and momentum arithmetic to owned HIA algorithm0."""
from .options import real, f32word, groups, switches
from .owned import _OwnedOptimizer

_OPTIONS = frozenset(("lr", "momentum", "dampening", "weight_decay", "nesterov",
                      "maximize", "foreach", "differentiable", "fused"))


def _options(values, constructor):
    if not _OPTIONS <= set(values):
        raise ValueError("SGD requires its complete declared option set")
    result = dict(values)
    for name in ("lr", "momentum", "dampening", "weight_decay"):
        real(result[name], name)
    switches(result, ("nesterov", "maximize", "differentiable"), ("foreach", "fused"))
    if constructor:
        if result["lr"] < 0 or result["momentum"] < 0 or result["weight_decay"] < 0:
            raise ValueError("negative SGD constructor scalar")
        if result["nesterov"] and (result["momentum"] <= 0 or result["dampening"] != 0):
            raise ValueError("Nesterov requires positive momentum and zero dampening")
    # Native constructor rechecks rounded binary32 words. Existing overrides
    # retain the original typed-word admission and signed-zero representation.
    return result


class SGD(_OwnedOptimizer):
    """Owned dense F32 SGD, including lazy momentum and scheduler updates."""
    _algorithm = 0
    _versioned = False
    _options = staticmethod(_options)
    _step_keys = ("weight_decay", "momentum", "lr", "dampening", "nesterov",
                  "maximize", "foreach", "fused")
    _field_layout = ((0, "momentum_buffer", False),)

    def __init__(self, params, lr=1e-3, momentum=0, dampening=0, weight_decay=0,
                 nesterov=False, *, maximize=False, foreach=None,
                 differentiable=False, fused=None):
        defaults = _options(dict(lr=lr, momentum=momentum, dampening=dampening,
            weight_decay=weight_decay, nesterov=nesterov, maximize=maximize,
            foreach=foreach, differentiable=differentiable, fused=fused), True)
        self._initialize(params, defaults)

    @staticmethod
    def _config_words(options):
        return tuple(f32word(options[name]) for name in
                     ("lr", "momentum", "dampening", "weight_decay")) + (
                         int(options["nesterov"]), int(options["maximize"]))

    @staticmethod
    def _build_groups(values, defaults, runtime=None, **kwargs):
        return groups(values, defaults, _options, _OPTIONS, runtime, **kwargs)

    def _group_words(self, group):
        return [len(group["params"]), 63, *self._config_words(group),
                *[parameter._handle for parameter in group["params"]]]

    def _check_state_dtype_locked(self):
        return None

    def _inventory_format(self, group):
        return 32, 1
