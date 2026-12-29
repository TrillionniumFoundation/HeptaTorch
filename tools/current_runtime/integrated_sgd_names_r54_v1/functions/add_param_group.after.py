    def add_param_group(self, param_group):
        """Append a checked group, leaving the optimizer unchanged on error."""
        with self._session._gate:
            current = self._snapshot()
            groups, _ = self._prepare(current + [param_group], expected_session=self._session)
            self._check_group_names(current, groups[-1])
            self._validate_parameters(groups[-1:])
            self.param_groups.append(groups[-1])
