    def _load_from_state_dict(self, state_dict, prefix, local_metadata, strict,
                              missing_keys, unexpected_keys, error_msgs):
        """Load this module's ordinary native parameters and persistent buffers."""
        for hook in self._load_state_dict_pre_hooks.values():
            hook(state_dict, prefix, local_metadata, strict,
                 missing_keys, unexpected_keys, error_msgs)
        assign_to_params_buffers = local_metadata.get("assign_to_params_buffers", False)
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
                created_parameter = None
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
                        if assign_to_params_buffers:
                            from ._grad_mode import no_grad
                            with no_grad():
                                replacement = source
                                if isinstance(parameter, Parameter):
                                    requires = parameter.requires_grad
                                    if isinstance(source, Parameter):
                                        source.requires_grad_(requires)
                                    else:
                                        created_parameter = Parameter(
                                            source, requires_grad=requires)
                                        replacement = created_parameter
                                setattr(self, name, replacement)
                        else:
                            parameter._copy_state_no_grad_(source)
                    except Exception as error:
                        error_msgs.append(
                            f'While copying the parameter named "{key}", '
                            f"whose dimensions in the model are torch.Size({list(parameter.shape)}) and "
                            f"whose dimensions in the checkpoint are torch.Size({list(source.shape)}), "
                            f"an exception occurred : {error.args}."
                        )
                finally:
                    # A scalar checkpoint buffer can retain the selected
                    # native alias itself. Parameter wrapping owns a separate
                    # alias, so its temporary selection is released here.
                    for owned in (created_parameter, temporary):
                        if owned is not None and not owned._released and not owned._session.closed \
                                and self._parameters.get(name) is not owned \
                                and self._buffers.get(name) is not owned:
                            owned.release()
            elif strict:
                missing_keys.append(key)

        extra_state_key = prefix + "_extra_state"
        if getattr(type(self), "set_extra_state", Module.set_extra_state) is not Module.set_extra_state:
            if extra_state_key in state_dict:
                self.set_extra_state(state_dict[extra_state_key])
            elif strict:
                missing_keys.append(extra_state_key)
        elif strict and extra_state_key in state_dict:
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
