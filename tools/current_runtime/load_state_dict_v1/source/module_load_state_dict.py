    def _load_from_state_dict(self, state_dict, prefix, local_metadata, strict,
                              missing_keys, unexpected_keys, error_msgs):
        """Load this module's ordinary native parameters and persistent buffers."""
        if local_metadata.get("assign_to_params_buffers", False):
            raise NotImplementedError("assigning checkpoint Tensor objects is not supported")
        persistent_buffers = {
            name: value for name, value in self._buffers.items()
            if name not in self._non_persistent_buffers_set
        }
        local_state = {
            name: value
            for name, value in list(self._parameters.items()) + list(persistent_buffers.items())
            if value is not None
        }
        for name, parameter in local_state.items():
            key = prefix + name
            if key in state_dict:
                source = state_dict[key]
                if not isinstance(source, Tensor):
                    error_msgs.append(
                        f'While copying the parameter named "{key}", '
                        "expected torch.Tensor or Tensor-like object from checkpoint but "
                        f"received {type(source)}"
                    )
                    continue
                temporary = None
                try:
                    # Preserve the upstream scalar checkpoint compatibility
                    # rule using a native alias, never a host-readback tensor.
                    if len(parameter.shape) == 0 and len(source.shape) == 1 and source.shape[0] == 1:
                        temporary = source.select(0, 0)
                        source = temporary
                    if source.shape != parameter.shape:
                        error_msgs.append(
                            f"size mismatch for {key}: copying a param with shape torch.Size({list(source.shape)}) from checkpoint, "
                            f"the shape in current model is torch.Size({list(parameter.shape)})."
                        )
                        continue
                    try:
                        parameter._copy_state_no_grad_(source)
                    except Exception as error:
                        error_msgs.append(
                            f'While copying the parameter named "{key}", '
                            f"whose dimensions in the model are torch.Size({list(parameter.shape)}) and "
                            f"whose dimensions in the checkpoint are torch.Size({list(source.shape)}), "
                            f"an exception occurred : {error.args}."
                        )
                finally:
                    if temporary is not None and not temporary._released and not temporary._session.closed:
                        temporary.release()
            elif strict:
                missing_keys.append(key)

        extra_state_key = prefix + "_extra_state"
        if strict and extra_state_key in state_dict:
            unexpected_keys.append(extra_state_key)
        if strict:
            for key in state_dict:
                if key.startswith(prefix) and key != extra_state_key:
                    input_name = key[len(prefix):].split(".", 1)
                    if len(input_name) > 1:
                        if input_name[0] not in self._modules:
                            unexpected_keys.append(key)
                    elif input_name[0] not in local_state:
                        unexpected_keys.append(key)

    def load_state_dict(self, state_dict, strict=True, assign=False):
        """Copy an ordinary checkpoint into existing native state tensors.

        Default loading preserves registered objects and their gradients. The
        bounded native copy accepts equal-shape F32/F64 tensors with rank at
        most four and at most 256 elements, in the same TensorSession. Targets
        are contiguous leaves; sources may use admitted strided layouts.
        Assign-mode replacement, casts, devices and lazy or meta state are not
        implemented. A later error preserves earlier successful key copies.
        """
        if not isinstance(state_dict, Mapping):
            raise TypeError(f"Expected state_dict to be dict-like, got {type(state_dict)}.")
        if assign:
            raise NotImplementedError("load_state_dict(assign=True) is not supported")
        missing_keys, unexpected_keys, error_msgs = [], [], []
        metadata = getattr(state_dict, "_metadata", None)
        state_dict = OrderedDict(state_dict)
        if metadata is not None:
            state_dict._metadata = metadata

        def load(module, local_state_dict, prefix=""):
            local_metadata = {} if metadata is None else metadata.get(prefix[:-1], {})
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

