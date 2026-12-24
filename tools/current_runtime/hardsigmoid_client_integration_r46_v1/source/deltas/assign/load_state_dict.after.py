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
