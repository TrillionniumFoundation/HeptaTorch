    def _prepare(self, groups, *, expected_session):
        if not isinstance(groups, (list, tuple)):
            raise TypeError("param_groups must be an ordered list of dictionaries")
        defaults = _options(self.defaults)
        prepared = []
        for group in groups:
            if not isinstance(group, Mapping):
                raise TypeError("each parameter group must be a dictionary")
            unknown = set(group) - _OPTIONS - {"params", "param_names"}
            if unknown:
                raise TypeError("unsupported parameter-group option: " + ", ".join(sorted(map(str, unknown))))
            if "params" not in group:
                raise ValueError("each parameter group needs params")
            options = dict(defaults)
            options.update({name: value for name, value in group.items() if name in _OPTIONS})
            normalized = _options(options)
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
