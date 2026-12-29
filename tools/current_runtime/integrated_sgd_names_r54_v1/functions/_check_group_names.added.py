    @staticmethod
    def _check_group_names(previous, added):
        named = "param_names" in added
        if any(("param_names" in group) != named for group in previous):
            raise ValueError("all optimizer param groups should be with/without names")
