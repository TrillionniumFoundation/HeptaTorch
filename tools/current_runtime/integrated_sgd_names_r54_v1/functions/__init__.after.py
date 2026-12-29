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
        for index, group in enumerate(normalized):
            self._check_group_names(normalized[:index], group)
        if session is None:
            raise ValueError("optimizer requires at least one native parameter")
        self._session = session
        with session._gate:
            self._validate_parameters(normalized)
        self.param_groups = normalized
        self.state = {}
