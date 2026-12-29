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
                if "param_names" in source:
                    group["param_names"] = copy.deepcopy(source["param_names"])
                elif "param_names" in target:
                    group["param_names"] = target["param_names"]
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
