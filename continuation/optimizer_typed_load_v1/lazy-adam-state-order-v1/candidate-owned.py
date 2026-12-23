"""Public SGD/AdamW orchestrate original kind8 optimizers in one 3924 Owner.

Each Python group has one original native optimizer. A step processes groups in
order and preserves acknowledged earlier groups if a later group fails. Each
native group step retains the original ordinary Owner frame rollback contract.
AdamW materializes real native lazy state before its later public option reads.
"""
from collections.abc import Mapping
import struct
import weakref

from heptatorch.tensors import Tensor
from .protocol import Payload, qwords
from .options import parameter_list
from .runtime import Backend, _queue_optimizer_release
from .state import _StateMap, raw_state
from .stateio import _StateOperations
from .loading import _StateLoading


class _OwnedOptimizer(_StateOperations, _StateLoading):
    def _initialize(self, params, defaults):
        self.defaults = dict(defaults)
        if isinstance(params, Tensor):
            raise TypeError("pass an iterable of parameters, not a single Tensor")
        values = parameter_list(params)
        if not values:
            raise ValueError("optimizer received an empty parameter list")
        sources = values if isinstance(values[0], Mapping) else [{"params": values}]
        groups, runtime = self._build_groups(sources, self.defaults)
        if runtime is None:
            raise ValueError("at least one native parameter establishes the Runtime/Owner")
        self._runtime, self._backend = runtime, Backend(runtime)
        self._closed, self._closing, self._busy = True, False, False
        self._handles, self._finalizers, self._closed_groups = [], [], []
        self.param_groups = groups
        self._state, self._native_states, self._locations = _StateMap(self), {}, {}
        self._members, self._unique_groups, self._configs, self._native_groups = [], [], [], []
        self._last_step = None
        with runtime._lock:
            self._backend.begin_locked()
            try:
                for index, group in enumerate(groups):
                    members = self._bind_group_locked(group)
                    unique = tuple(dict.fromkeys(group["params"]))
                    for occurrence, parameter in enumerate(group["params"]):
                        self._locations.setdefault(parameter, (index, occurrence))
                    self._members.append(members)
                    self._unique_groups.append(unique)
                    options = self._options(group, False)
                    self._configs.append(self._config_words(options))
                    self._native_groups.append(dict(options))
                    self._create_group_locked(index)
                for handle in self._handles:
                    self._finalizers.append(weakref.finalize(
                        self, _queue_optimizer_release, weakref.ref(runtime), handle
                    ))
                self._closed = False
            except BaseException as primary:
                for handle in reversed(self._handles):
                    if runtime._broken:
                        break
                    try:
                        record, = self._native_locked([(78, handle)])
                        self._ack(record, "constructor cleanup")
                    except BaseException as secondary:
                        self._note(primary, "optimizer constructor cleanup", secondary)
                for finalizer in self._finalizers:
                    finalizer.detach()
                raise

    @staticmethod
    def _note(primary, stage, secondary):
        try:
            primary.add_note(stage + " also failed: " + repr(secondary))
        except BaseException:
            # The original exception remains the active exception in every caller.
            pass

    def _native_locked(self, commands):
        wide = self._versioned and any(command[0] in (71, 72, 79) for command in commands)
        return self._backend.optimizer_locked(commands, versioned=wide)

    def _create_group_locked(self, index):
        group = self._native_groups[index]
        record, = self._native_locked([(
            71, self._algorithm, Payload(qwords(self._config_words(self.defaults))),
            Payload(qwords((1, *self._group_words(group))))
        )])
        handle = record["value"]
        if (type(handle) is not int or not 0 < handle < (1 << 64)
                or not handle >> 32 or (handle >> 24) & 255 != 8 or not handle & 0xffffff):
            self._backend.protocol_failure("actual kind8 optimizer capability required")
        self._handles.append(handle)
        self._closed_groups.append(False)
        self._check_counts(record, index)
        self._verify_group_locked(index)
        for parameter in self._unique_groups[index]:
            self._native_states[parameter] = (0, (0, 0, 0, 0))

    def _check_counts(self, record, index):
        count, keys = len(self._members[index]), len(self._unique_groups[index])
        expected = (1, count, keys, count - keys)
        if len(record["payload"]) != 32 or struct.unpack("<4Q", record["payload"]) != expected:
            self._backend.protocol_failure("native groups/occurrences/unique keys/duplicates")

    def _bind_group_locked(self, group):
        if not isinstance(group, dict) or not isinstance(group.get("params"), (tuple, list)):
            raise TypeError("live group params must be an ordered list or tuple")
        members = []
        for parameter in group["params"]:
            facts = self._backend.parameter_locked(parameter, self._algorithm)
            members.append((parameter._handle, facts["incarnation"], tuple(facts["shape"]),
                            facts["dtype_code"], facts["dtype_width"]))
        return tuple(members)

    def _membership_locked(self):
        if self._closed or self._closing:
            raise RuntimeError("optimizer is closed or completing close")
        self._backend.begin_locked()
        if not isinstance(self.param_groups, list) or len(self.param_groups) != len(self._members):
            raise ValueError("native membership is fixed; use add_param_group")
        for index, group in enumerate(self.param_groups):
            if self._bind_group_locked(group) != self._members[index]:
                raise ValueError("native membership/order changed; use add_param_group")
        return self.param_groups

    def _verify_group_locked(self, index):
        record, = self._native_locked([(74, self._handles[index], 0)])
        expected = [0, len(self._members[index]), *self._configs[index]]
        for handle, incarnation, shape, dtype, width in self._members[index]:
            expected.extend((incarnation, handle))
        if record["value"] != len(self._members[index]) or record["payload"] != qwords(expected):
            self._backend.protocol_failure("whole native group configuration/membership readback")

    def _ack(self, record, label):
        if record["value"] != 1 or record["payload"]:
            self._backend.protocol_failure("invalid native optimizer " + label + " acknowledgement")

    def _guard_committed_readback(self, action, stage):
        try:
            return action()
        except BaseException as primary:
            self._runtime._broken = True
            try:
                self._runtime._errors.append(dict(
                    stage="optimizer-acknowledged-" + stage,
                    type=type(primary).__name__, message=str(primary)
                ))
                self._runtime._save_failure("FAILED_OPTIMIZER_ACKNOWLEDGED_FOLLOWUP", primary)
            except BaseException as secondary:
                self._note(primary, "acknowledged optimizer evidence", secondary)
            raise

    @property
    def state(self):
        return self._state

    @state.setter
    def state(self, value):
        self._replace_all_state(value, None)

    @staticmethod
    def _adam_state_strides(shape, strides):
        # Fixed Torch preserve_format geometry only. All values are allocated
        # and initialized by the original native full/cast/view operators.
        if 0 in shape:
            return tuple(strides)
        dense = True
        expected = 1
        order = sorted(range(len(shape)), key=lambda axis:
                       (shape[axis] < 2, strides[axis]))
        for axis in order:
            if shape[axis] < 2:
                break
            if strides[axis] != expected:
                dense = False
                break
            expected *= shape[axis]
        if dense:
            return tuple(strides)
        order = list(reversed(range(len(shape))))
        for index in range(1, len(order)):
            right = index
            for left in range(index - 1, -1, -1):
                a, b = order[left], order[right]
                sa, sb = strides[a], strides[b]
                if sa == 0 or sb == 0:
                    continue
                if sa < sb:
                    break
                if sa > sb or shape[a] > shape[b]:
                    order[left], order[right] = order[right], order[left]
                    right = left
        result, current = [0] * len(shape), 1
        for axis in order:
            result[axis] = current
            if shape[axis] > 1:
                current *= shape[axis]
        return tuple(result)

    def _initialize_adam_state_locked(self, group, participating):
        # Keep unsupported foreach/fused/capturable/differentiable profiles on
        # their original option-validation route. This is the admitted CPU
        # nonfused profile, including the original missing-lr failure case.
        foreach, fused = group.get("foreach"), group.get("fused")
        if ((foreach is not None and foreach is not False)
                or (fused is not None and fused is not False)
                or group.get("capturable") is not False
                or group.get("differentiable") is not False):
            return
        beta1, beta2 = group["betas"]
        runtime = self._runtime

        def publish_zero(state, name, shape, code, strides=None):
            value = stage = None
            try:
                stage = runtime._allocate_stage_locked(shape, code)
                value = stage
                if strides is not None:
                    fact = runtime._metadata_locked(stage)
                    if fact["strides"] != strides:
                        value = runtime._as_strided(stage, shape, strides, 0)
                        stage.close()
                        stage = None
                fact = runtime._metadata_locked(value)
                runtime._postcondition(
                    fact["shape"] == shape and fact["dtype_code"] == code
                    and not fact["requires_grad"] and fact["is_leaf"]
                    and fact["version"] == 0 and fact["storage_offset"] == 0
                    and (strides is None or fact["strides"] == strides),
                    "Adam lazy state uses native typed zero Storage at Version0")
                # Original persistent state assignment performs native60202
                # import as soon as the original required field set is complete.
                state[name] = value
                value = stage = None
            except BaseException as primary:
                data = raw_state(state)
                retained = (isinstance(data, Mapping)
                            and data.get(name) is value)
                for item in (value, stage if stage is not value else None):
                    if item is None or (retained and item is value):
                        continue
                    try:
                        item.close()
                    except BaseException as secondary:
                        self._note(primary, "Adam lazy state allocation cleanup", secondary)
                raise

        for parameter in participating:
            state = self._state[parameter]
            if len(state) != 0:
                continue
            before = runtime._metadata_locked(parameter)
            shape = tuple(before["shape"])
            strides = self._adam_state_strides(shape, tuple(before["strides"]))
            step_code = self._backend.default_scalar_dtype_locked()
            publish_zero(state, "step", (), step_code)
            publish_zero(state, "exp_avg", shape, before["dtype_code"], strides)
            publish_zero(state, "exp_avg_sq", shape, before["dtype_code"], strides)
            if group["amsgrad"]:
                publish_zero(state, "max_exp_avg_sq", shape,
                             before["dtype_code"], strides)
            runtime._postcondition(runtime._metadata_locked(parameter) == before,
                "Adam lazy initialization leaves the parameter and Version unchanged")

    def step(self, closure=None):
        if closure is not None and not callable(closure):
            raise TypeError("closure must be callable")
        with self._runtime._lock:
            self._membership_locked()
            if self._busy:
                raise RuntimeError("recursive optimizer.step is outside this profile")
            self._busy = True
            progress = dict(status="ENTERED", completed_groups=[], current_group=None)
            self._last_step = progress
            try:
                loss = None if closure is None else closure()
                groups = self._membership_locked()
                for index, group in enumerate(groups):
                    progress["current_group"] = index
                    # Only defined gradients participate, regardless of requires_grad.
                    gradients = [self._runtime._grad(parameter) for parameter in group["params"]]
                    participating = [parameter for parameter, gradient in
                                     zip(group["params"], gradients) if gradient is not None]
                    if self._algorithm == 2:
                        self._initialize_adam_state_locked(group, participating)
                    # Key lookup follows the real public group even when there are no gradients.
                    for key in self._step_keys:
                        group[key]
                    if not participating:
                        progress["completed_groups"].append(index)
                        continue
                    options = self._options(group, False)
                    transaction = self._group_transaction_locked(
                        index, options, strict_parameters=participating
                    )
                    if any(transaction["states"][parameter]["mask"] == 0
                           for parameter in participating):
                        self._check_state_dtype_locked()
                    self._run_transactions_locked([transaction])
                    record, = self._native_locked([(72, self._handles[index])])
                    self._ack(record, "step")
                    progress["completed_groups"].append(index)
                    self._guard_committed_readback(
                        lambda: self._refresh_group_locked(index), "step state publication"
                    )
                progress.update(status="COMPLETE", current_group=None)
                return loss
            except BaseException as primary:
                progress["status"] = "FAILED"
                progress["primary"] = primary
                try:
                    primary.add_note("optimizer completed group ordinals: "
                                     + repr(progress["completed_groups"]))
                except BaseException:
                    pass
                raise
            finally:
                self._busy = False

    def zero_grad(self, set_to_none=True):
        if type(set_to_none) is not bool:
            raise TypeError("set_to_none must be bool")
        with self._runtime._lock:
            self._membership_locked()
            for handle in self._handles:
                record, = self._native_locked([(73, handle, int(set_to_none))])
                self._ack(record, "zero_grad")

    def add_param_group(self, group):
        with self._runtime._lock:
            current = self._membership_locked()
            # Normalize only the new group: old scheduler values stay untouched.
            added, runtime = self._build_groups([group], self.defaults, self._runtime)
            new = added[0]
            if len(current) == 1024 or sum(len(g["params"]) for g in current) + len(new["params"]) > 4096:
                raise ValueError("optimizer group or occurrence bound exceeded")
            seen = {id(parameter) for old in current for parameter in old["params"]}
            if seen.intersection(map(id, new["params"])):
                raise ValueError("some parameters appear in more than one parameter group")
            if any(("param_names" in new) != ("param_names" in old) for old in current):
                raise ValueError("all optimizer param groups should be with/without names")
            combined = current + [new]
            index = len(self._handles)
            members = self._bind_group_locked(new)
            unique = tuple(dict.fromkeys(new["params"]))
            options = self._options(new, False)
            self._members.append(members)
            self._unique_groups.append(unique)
            self._configs.append(self._config_words(options))
            self._native_groups.append(dict(options))
            handle, finalizer = None, None
            try:
                self._create_group_locked(index)
                handle = self._handles[index]
                finalizer = weakref.finalize(
                    self, _queue_optimizer_release, weakref.ref(self._runtime), handle
                )
                self._finalizers.append(finalizer)
                for occurrence, parameter in enumerate(new["params"]):
                    self._locations.setdefault(parameter, (index, occurrence))
                self.param_groups = list(combined)
            except BaseException as primary:
                if finalizer is not None:
                    finalizer.detach()
                if len(self._finalizers) > index:
                    self._finalizers.pop()
                for parameter in unique:
                    self._locations.pop(parameter, None)
                if len(self._handles) > index:
                    handle = self._handles[index]
                    if not self._runtime._broken:
                        try:
                            record, = self._native_locked([(78, handle)])
                            self._ack(record, "add-group cleanup")
                        except BaseException as secondary:
                            self._note(primary, "add-group cleanup", secondary)
                    self._handles.pop()
                    self._closed_groups.pop()
                for sequence in (self._members, self._unique_groups, self._configs, self._native_groups):
                    sequence.pop()
                for parameter in unique:
                    self._native_states.pop(parameter, None)
                raise

    def state_dict(self):
        with self._runtime._lock:
            groups = self._membership_locked()
            mapping, saved, start = {}, [], 0
            for group in groups:
                packed = {key: value for key, value in group.items() if key != "params"}
                # Match the pinned dict-comprehension: duplicate IDs use the last
                # occurrence in this group, while earlier groups remain fixed.
                mapping.update({id(parameter): ordinal for ordinal, parameter in
                    enumerate(group["params"], start) if id(parameter) not in mapping})
                packed["params"] = [mapping[id(parameter)] for parameter in group["params"]]
                start += len(packed["params"])
                saved.append(packed)
            packed_state = {
                (mapping[id(key)] if isinstance(key, Tensor) else key): value
                for key, value in self._state._data.items()
            }
            return {"state": packed_state, "param_groups": saved}

    def close(self):
        with self._runtime._lock:
            if self._closed:
                return
            self._closing = True
            if self._runtime._closed:
                self._closed = True
                for finalizer in self._finalizers:
                    finalizer.detach()
                return
            self._backend.begin_locked()
            for index, handle in enumerate(self._handles):
                if self._closed_groups[index]:
                    continue
                record, = self._native_locked([(78, handle)])
                self._ack(record, "close")
                self._closed_groups[index] = True
                self._finalizers[index].detach()
            self._closed = True

    def __enter__(self):
        with self._runtime._lock:
            self._membership_locked()
        return self

    def __exit__(self, kind, error, traceback):
        if error is None:
            self.close()
        else:
            try:
                self.close()
            except BaseException as secondary:
                self._note(error, "optimizer close", secondary)
        return False
